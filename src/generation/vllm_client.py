import atexit
import logging
import time
import uuid
import math
from contextlib import contextmanager
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from typing import Iterator

import torch.nn as nn
import torch
from transformers.utils import get_json_schema
from generation.async_vllm_client import is_requests_available
from generation.import_utils import is_vllm_available
if is_requests_available():
    import requests
    from requests import ConnectionError
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry

if is_vllm_available():
    from vllm.utils.network_utils import get_ip


logger = logging.getLogger(__name__)

__all__ = []

# vLLM 0.28.0 (vllm-project/vllm#50902) replaced the static `NCCLWeightTransferEngine.trainer_init` /
# `trainer_send_weights` with a stateful trainer engine and moved `packed` from the per-update info to the init info.
# The rendezvous and packed-broadcast helpers the statics were built on are still exposed, so they are called directly.
_HAS_STATEFUL_TRAINER_ENGINE = is_vllm_available(min_version="0.28.0")
if _HAS_STATEFUL_TRAINER_ENGINE:
    from vllm.distributed.weight_transfer.nccl_common import trainer_init as open_trainer_endpoint
    from vllm.distributed.weight_transfer.packed_tensor import packed_nccl_broadcast_producer
elif is_vllm_available():
    from vllm.distributed.weight_transfer.nccl_engine import NCCLTrainerSendWeightsArgs, NCCLWeightTransferEngine

# vLLM 0.32.0 (vllm-project/vllm#58181) gave `/inference/v1/generate` its own logprob wire shape with integer token
# IDs; before that it used the OpenAI shape with "token_id:<id>" placeholder strings.
_HAS_GENERATE_LOGPROBS = is_vllm_available(min_version="0.32.0")

# vLLM 0.26.0 (vllm-project/vllm#46893) made `/reset_prefix_cache` return `{"success": bool}`. Before that, it answered
# with an empty body.
_HAS_RESET_PREFIX_CACHE_SUCCESS = is_vllm_available(min_version="0.26.0")

_DEFAULT_GENERATION_CONCURRENCY = 64

def to_openai_messages(messages: list[dict]) -> list[dict]:
    return messages

def parse_logprobs(choices_logprobs: list[dict | None]) -> tuple[list | None, list | None]:
    if choices_logprobs[0] is None:
        return None, None

    all_logprobs = []
    all_token_ids = []
    for logprobs in choices_logprobs:
        if "content" in logprobs:  # chat completions
            positions = [
                (entry["token"], entry["logprob"], {top["token"]: top["logprob"] for top in entry["top_logprobs"]})
                for entry in logprobs["content"]
            ]
        else:  # completions
            positions = list(
                zip(logprobs["tokens"], logprobs["token_logprobs"], logprobs["top_logprobs"], strict=True)
            )

        seq_logprobs = []
        seq_token_ids = []
        for token, logprob, top_logprobs in positions:
            # The sampled token is always included, even when it falls outside the top-N.
            top_logprobs = {token: logprob, **(top_logprobs or {})}
            items = sorted(top_logprobs.items(), key=lambda item: -item[1])
            seq_token_ids.append([int(token.removeprefix("token_id:")) for token, _ in items])
            seq_logprobs.append([None if math.isnan(logprob) else logprob for _, logprob in items])
        all_logprobs.append(seq_logprobs)
        all_token_ids.append(seq_token_ids)
    return all_logprobs, all_token_ids


def parse_generate_logprobs(choices_logprobs: list[dict | None]) -> tuple[list | None, list | None]:
    if choices_logprobs[0] is None:
        return None, None

    all_logprobs = []
    all_token_ids = []
    for logprobs in choices_logprobs:
        seq_logprobs = []
        seq_token_ids = []
        for entry in logprobs["content"]:
            # The sampled token is always included, even when it falls outside the top-N.
            top_logprobs = {top["token_id"]: top["logprob"] for top in entry["top_logprobs"]}
            top_logprobs = {entry["token_id"]: entry["logprob"], **top_logprobs}
            items = sorted(top_logprobs.items(), key=lambda item: -item[1])
            seq_token_ids.append([token_id for token_id, _ in items])
            seq_logprobs.append([None if math.isnan(logprob) else logprob for _, logprob in items])
        all_logprobs.append(seq_logprobs)
        all_token_ids.append(seq_token_ids)
    return all_logprobs, all_token_ids

class VLLMClient:
    def __init__(
            self,
            base_url: str | None = None,
            host: str = "0.0.0.0",
            server_port: int = 8000,
            group_port: int = 51216,
            connection_timeout: float = 0.0,
    ):
        if not is_requests_available():
            raise ImportError("requests is not installed. Please install it with `pip install requests`.")
        if not is_vllm_available():
            raise ImportError("vLLM is not installed. Please install it with `pip install trl[vllm]`.")

        self.session = requests.Session()

        # Configure retries for HTTP requests made through this session.
        # This is not strictly required for correctness, but it helps make training more robust to rare, transient
        # failures (network hiccups, temporary 5xx errors, overloaded servers). Without this, such failures could cause
        # an otherwise healthy training run to fail.
        retry_strategy = Retry(
            total=5,  # global cap on the total number of retries across all failure types
            connect=5,  # retry connection-level failures (DNS issues, refused connections, etc)
            read=5,  # retry failures while reading the response after the connection was successfully established
            status=3,  # retry a limited number of times when we receive certain HTTP error responses from the server
            status_forcelist=[500, 502, 503],  # only retry on server-side errors that are usually temporary
            backoff_factor=2,  # exponential backoff between retries (2s, 4s, 8s, ...)
            allowed_methods=["POST", "GET"],  # allow POST as well, even though we're not sure it's safe here
        )

        # Match the default generation concurrency so connections can be reused across batches.
        adapter = HTTPAdapter(max_retries=retry_strategy, pool_maxsize=_DEFAULT_GENERATION_CONCURRENCY)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

        if base_url is not None:
            # Parse the base_url to extract host and port
            parsed_url = urlparse(base_url)
            self.host = parsed_url.hostname
            scheme = parsed_url.scheme or "http"
            self.base_url = f"{scheme}://{parsed_url.netloc}{parsed_url.path}"
        else:
            self.host = host
            self.server_port = server_port
            self.base_url = f"http://{self.host}:{self.server_port}"
        self.group_port = group_port
        self.communicator = None
        self._updating_weights = False  # set while inside `weight_update`
        self.check_server(connection_timeout)  # check server and fail after timeout
        self.model = self._get(f"{self.base_url}/v1/models")["data"][0]["id"]

    def _get(self, url: str, **kwargs) -> dict:
        response = self.session.get(url, **kwargs)
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code}, {response.text}")
        return response.json()

    def _post(self, url: str, **kwargs) -> dict:
        response = self.session.post(url, **kwargs)
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code}, {response.text}")
        return response.json()

    def check_server(self, total_timeout: float = 0.0, retry_interval: float = 2.0):
        url = f"{self.base_url}/health"
        start_time = time.time()  # Record the start time

        while True:
            try:
                response = requests.get(url)
            except requests.exceptions.RequestException as exc:
                # Check if the total timeout duration has passed
                elapsed_time = time.time() - start_time
                if elapsed_time >= total_timeout:
                    raise ConnectionError(
                        f"The vLLM server can't be reached at {self.base_url} after {total_timeout} seconds. Make "
                        "sure the server is running by running `vllm serve`."
                    ) from exc
            else:
                if response.status_code == 200:
                    if "X-Forwarded-For" in response.headers:
                        self.host = response.headers["X-Forwarded-For"]
                    logger.info("Server is up!")
                    return

            # Retry logic: wait before trying again
            logger.info(f"Server is not up yet. Retrying in {retry_interval} seconds...")
            time.sleep(retry_interval)

    def get_server_info(self):
        response = self.session.get(f"{self.base_url}server_info",params={"config_format":"json"})
        if response.status_code == 404:
            raise RuntimeError(  f"The vLLM server at {self.base_url} does not expose its development endpoints, which TRL uses to "
                "synchronize weights. Restart it with `VLLM_SERVER_DEV_MODE=1` in its environment.")
        if response.status_code != 200:
            raise Exception(f"requests failed:{response.status_code},{response.text}")
        return response.json()["vllm_config"]

    def get_world_size(self) -> int:
        return self._get(f"{self.base_url}/get_world_size")["world_size"]

    def generate(
            self,
            prompts: list[str] | list[list[int]],
            n: int = 1,
            repetition_penalty: float = 1.0,
            temperature: float = 1.0,
            top_p: float = 1.0,
            top_k: int = 0,
            min_p: float = 0.0,
            max_tokens: int = 16,
            logprobs: int | None = 0,
            structured_outputs_regex: str | None = None,
            generation_kwargs: dict | None = None,
            return_sampling_mask: bool = False,
    ) -> dict[str, list[list[int]]]:
        sampling_params = {
            "n":n,
            "repetition_penalty":repetition_penalty,
            "temperature":temperature,
            "top_p":top_p,
            "top_k":top_k,
            "min_p":min_p,
            "max_tokens":max_tokens,
            "logprobs":logprobs,
        }
        if return_sampling_mask:
            return self._generate_from_token_ids(prompts,sampling_params,return_sampling_mask)

        payload = {
            "model":self.model,
            "prompts":prompts,
            "return_token_ids":True,
            "return_tokens_as_token_ids":True,
            **sampling_params,
        }
        if structured_outputs_regex is not None:
            payload["structured_outputs"] = {"regex": structured_outputs_regex}
        payload.update(generation_kwargs or {})
        choices = self._post(f"{self.base_url}/v1/completions", json=payload)["choices"]
        prompt_ids = [choice["prompt_token_ids"] for choice in choices[::n]]
        completion_ids = [choice["token_ids"] for choice in choices]
        logprobs, logprob_token_ids = parse_logprobs([choice["logprobs"] for choice in choices])
        return {
            "prompt_ids": prompt_ids,
            "completion_ids": completion_ids,
            "logprobs": logprobs,
            "logprob_token_ids": logprob_token_ids,
        }

    def _generate_from_token_ids(
            self,
            prompts: list[list[int]],
            sampling_params: dict,
            return_sampling_mask: bool,
            max_concurrent_requests: int = _DEFAULT_GENERATION_CONCURRENCY,
    ) -> dict[str, list[list[int]]]:
        """Generate from token IDs, one request per prompt."""
        # The server leaves the default output kind on non-streaming requests, under which it returns only the
        # sequences that finished last, silently dropping the others when n > 1. See vLLM PR #52399.
        sampling_params = {**sampling_params, "output_kind": 2}  # FINAL_ONLY

        def send(index):
            return self._post(
                f"{self.base_url}/inference/v1/generate",
                json={
                    "request_id": f"trl-{uuid.uuid4().hex}",
                    "model": self.model,
                    "token_ids": prompts[index],
                    "sampling_params": sampling_params,
                },
            )

        with ThreadPoolExecutor(max_workers=min(max_concurrent_requests, len(prompts))) as executor:
            responses = list(executor.map(send, range(len(prompts))))

        choices = [choice for response in responses for choice in response["choices"]]
        if _HAS_GENERATE_LOGPROBS:
            logprobs, logprob_token_ids = parse_generate_logprobs([choice["logprobs"] for choice in choices])
        else:
            logprobs, logprob_token_ids = parse_logprobs([choice["logprobs"] for choice in choices])
        output = {
            "prompt_ids": list(prompts),  # the server generates from what it was given, so it echoes back unchanged
            "completion_ids": [choice["token_ids"] for choice in choices],
            "logprobs": logprobs,
            "logprob_token_ids": logprob_token_ids,
        }
        if return_sampling_mask:
            output["sampling_mask"] = [choice["sampling_mask"] for choice in choices]
        return output

    def chat(
        self,
        messages: list[list[dict]],
        n: int = 1,
        repetition_penalty: float = 1.0,
        temperature: float = 1.0,
        top_p: float = 1.0,
        top_k: int = 0,
        min_p: float = 0.0,
        max_tokens: int = 16,
        logprobs: int | None = 0,
        structured_outputs_regex: str | None = None,
        generation_kwargs: dict | None = None,
        chat_template_kwargs: dict | None = None,
        tools: list | None = None,
        chat_template: str | None = None,
        max_concurrent_requests: int = _DEFAULT_GENERATION_CONCURRENCY,
    ) -> dict[str, list[list[int]]]:
        payload = {
            "model": self.model,
            "n": n,
            "repetition_penalty": repetition_penalty,
            "temperature": temperature,
            "top_p": top_p,
            "top_k": top_k,
            "min_p": min_p,
            "max_tokens": max_tokens,
            "logprobs": logprobs is not None,
            "top_logprobs": logprobs,
            "return_token_ids": True,
            "return_tokens_as_token_ids": True,
        }
        if tools:  # the server rejects an empty list, so only send it when there is something to send
            payload["tools"] = [get_json_schema(tool) if callable(tool) else tool for tool in tools]
            # Tool calls are parsed from the completion by the caller, so the server only has to render the tools into
            # the prompt. Without this, it defaults to `"auto"` and refuses the request unless it was started with
            # `--enable-auto-tool-choice --tool-call-parser`.
            payload["tool_choice"] = "none"
        if chat_template is not None:
            payload["chat_template"] = chat_template
        if chat_template_kwargs:
            payload["chat_template_kwargs"] = chat_template_kwargs
        if structured_outputs_regex is not None:
            payload["structured_outputs"] = {"regex": structured_outputs_regex}
        payload.update(generation_kwargs or {})

        def send(conversation):
            return self._post(
                f"{self.base_url}/v1/chat/completions", json={**payload, "messages": to_openai_messages(conversation)}
            )

        with ThreadPoolExecutor(max_workers=min(max_concurrent_requests, len(messages))) as executor:
            responses = list(executor.map(send, messages))

        prompt_ids = [response["prompt_token_ids"] for response in responses]
        choices = [choice for response in responses for choice in response["choices"]]
        completion_ids = [choice["token_ids"] for choice in choices]
        logprobs, logprob_token_ids = parse_logprobs([choice["logprobs"] for choice in choices])
        return {
            "prompt_ids": prompt_ids,
            "completion_ids": completion_ids,
            "logprobs": logprobs,
            "logprob_token_ids": logprob_token_ids,
        }

    def get_sequence_logprobs(
            self,
            sequences: list[list[int]],
            prompt_lengths: list[int],
            top_logprobs: int = 100,
            temperature: float = 1.0,
            chunk_size: int = 0,
            max_concurrent_requests: int = 4,
    ) -> dict[str, list]:

        if temperature <= 0:
            raise ValueError(f"temperature must be positive, got {temperature}")

        chunk_size = chunk_size if chunk_size > 0 else len(sequences)
        chunks = [
            (sequences[idx: idx + chunk_size], prompt_lengths[idx: idx + chunk_size])
            for idx in range(0, len(sequences), chunk_size)
        ]

        def send(chunk):
            chunk_sequences, chunk_prompt_lengths = chunk
            payload = {
                "model": self.model,
                "prompt": chunk_sequences,
                "max_tokens": 1,
                "temperature": temperature,
                "prompt_logprobs": top_logprobs,
            }
            choices = self._post(f"{self.base_url}/v1/completions", json=payload)["choices"]
            return [
                self._format_sequence_logprobs(choice, sequence, prompt_length, top_logprobs)
                for choice, sequence, prompt_length in zip(choices, chunk_sequences, chunk_prompt_lengths, strict=True)
            ]

        with ThreadPoolExecutor(max_workers=min(max_concurrent_requests, len(chunks))) as executor:
            results = [result for chunk_results in executor.map(send, chunks) for result in chunk_results]

        return {key: [result[key] for result in results] for key in results[0]}

    @staticmethod
    def _format_sequence_logprobs(choice: dict, sequence: list[int], prompt_length: int, top_logprobs: int) -> dict:
        """Slice the completion region out of a choice's prompt logprobs, sort it by rank and pad it to `top_logprobs`."""
        logprobs, logprob_token_ids, actual_logprobs, actual_token_ids = [], [], [], []
        for position in range(prompt_length, len(choice["prompt_logprobs"])):
            position_logprobs = choice["prompt_logprobs"][position] or {}
            items = sorted(position_logprobs.items(), key=lambda item: item[1]["rank"])[:top_logprobs]
            values = [-math.inf if math.isnan(item["logprob"]) else item["logprob"] for _, item in items]
            token_ids = [int(token_id) for token_id, _ in items]
            # Pad so that every position has exactly `top_logprobs` entries, as callers index it as an array.
            logprobs.append(values + [-math.inf] * (top_logprobs - len(values)))
            logprob_token_ids.append(token_ids + [0] * (top_logprobs - len(token_ids)))
            actual = position_logprobs.get(str(sequence[position]))
            actual_logprobs.append(
                [-math.inf if actual is None or math.isnan(actual["logprob"]) else actual["logprob"]]
            )
            actual_token_ids.append([sequence[position]])
        return {
            "logprobs": logprobs,
            "logprob_token_ids": logprob_token_ids,
            "actual_logprobs": actual_logprobs,
            "actual_token_ids": actual_token_ids,
        }

    def init_communicator(self, device: torch.device | str | int = 0):

        # Weight synchronization needs a weight-transfer engine, so name the missing setting instead of failing later.
        if self.get_server_info()["weight_transfer_config"] is None:
            raise RuntimeError(
                f"The vLLM server at {self.base_url} has no weight-transfer engine. Restart it with "
                """`--weight-transfer-config '{"backend": "nccl"}'`."""
            )

        # The trainer joins the vLLM workers as an extra rank; it is rank 0, so the workers are offset by one.
        world_size = self.get_world_size() + 1
        init_info = {
            "master_address": get_ip(),
            "master_port": self.group_port,
            "rank_offset": 1,
            "world_size": world_size,
        }
        if _HAS_STATEFUL_TRAINER_ENGINE:
            init_info["packed"] = True

        # vLLM builds the trainer side of the group on the current device, so point it at the requested one. A device
        # without an index (e.g. `torch.device("cuda")`) means the current device, which is already the right one.
        device = torch.device("cuda", device) if isinstance(device, int) else torch.device(device)
        if device.type != "cuda":
            raise NotImplementedError(
                f"Weight synchronization runs on vLLM's NCCL weight-transfer engine, which needs a CUDA device, got "
                f"'{device}'. Generation through the server is unaffected."
            )
        if device.index is not None:
            torch.cuda.set_device(device)

        # The server blocks in the NCCL rendezvous while handling the request, so it must run concurrently with the
        # trainer joining the same rendezvous.
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(
                self._post, f"{self.base_url}/init_weight_transfer_engine", json={"init_info": init_info}
            )
            if _HAS_STATEFUL_TRAINER_ENGINE:
                self.communicator = open_trainer_endpoint(init_info)
            else:
                self.communicator = NCCLWeightTransferEngine.trainer_init(init_info)
            future.result()

        # When the client object is deleted, close the weight update group
        atexit.register(self.close_communicator)

    @contextmanager
    def weight_update(self):
        self._start_weight_update()
        self._updating_weights = True
        try:
            yield
        finally:
            self._updating_weights = False
            self._finish_weight_update()

    def _start_weight_update(self):
        self._post(f"{self.base_url}/start_weight_update", json={})

    def _finish_weight_update(self):
        self._post(f"{self.base_url}/finish_weight_update", json={})

    def update_named_param(self, name: str, weights: torch.Tensor):

        metadata = [(name, str(weights.dtype).removeprefix("torch."), list(weights.shape))]
        self.update_named_params(metadata, iter([(name, weights)]))

    def update_named_params(
            self, metadata: list[tuple[str, str, list[int]]], named_params: Iterator[tuple[str, torch.Tensor]]
    ):

        names, dtype_names, shapes = (list(field) for field in zip(*metadata, strict=True))
        update_info = {"names": names, "dtype_names": dtype_names, "shapes": shapes}
        if not _HAS_STATEFUL_TRAINER_ENGINE:
            update_info["packed"] = True
        # The server sizes its receive buffers from the metadata, so each tensor is sent in the dtype it declares: a
        # tensor's dtype can change after its metadata is collected (bitsandbytes casts the biases of a 4-bit layer to
        # the compute dtype in the first forward pass)
        dtypes = [getattr(torch, dtype_name) for dtype_name in dtype_names]
        named_params = ((name, tensor.to(dtype)) for (name, tensor), dtype in zip(named_params, dtypes, strict=True))

        if not self._updating_weights:
            self._start_weight_update()
        # The workers block in the NCCL receive while handling the request, so it must run concurrently with the
        # trainer-side broadcast.
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(self._post, f"{self.base_url}/update_weights", json={"update_info": update_info})
            if _HAS_STATEFUL_TRAINER_ENGINE:
                packed_nccl_broadcast_producer(
                    iterator=named_params, group=self.communicator, src=0, post_iter_func=lambda item: item[1]
                )
            else:
                NCCLWeightTransferEngine.trainer_send_weights(
                    iterator=named_params,
                    trainer_args=NCCLTrainerSendWeightsArgs(group=self.communicator, packed=True),
                )
            future.result()
        if not self._updating_weights:
            self._finish_weight_update()

    def update_model_params(self, model: nn.Module):
        metadata = [
            (name, str(param.dtype).removeprefix("torch."), list(param.shape))
            for name, param in model.named_parameters()
        ]
        self.update_named_params(metadata, ((name, param.data) for name, param in model.named_parameters()))

    def reset_prefix_cache(self):
        if _HAS_RESET_PREFIX_CACHE_SUCCESS:
            self._post(f"{self.base_url}/reset_prefix_cache")
        else:
            response = self.session.post(f"{self.base_url}/reset_prefix_cache")
            if response.status_code != 200:
                raise Exception(f"Request failed: {response.status_code}, {response.text}")

    def close_communicator(self):
        if self.communicator is not None:
            # The group holds a socket to the trainer, which the server would keep waiting on.
            self.communicator.group.store = None
            self.communicator.group.socket = None
            self.communicator = None

