# Learned from trl and vllm
import logging
from generation.import_utils import is_requests_available
__all__ = []

import time

logger = logging.getLogger(__name__)
if is_requests_available():
    import requests


class AsyncVLLMClient:
    def __init__(self,server_url:str,timeout:float=1800.0):
        if not is_requests_available():
            raise ImportError("requests is not installed. Please install it with `pip install requests`.")
        self.server_url = server_url
        self.timeout = timeout

    def wait_for_server_ready(self,poll_interval_s:float=2.0)->None:
        logger.info(f"Waiting for server to become ready...")
        start = time.time()
        while True:
            elapsed = time.time() - start
            try:
                response = requests.get(f"{self.server_url}/health",timeout=5)
                if response.status_code == 200:
                    logger.info("server is ready.")
                    return
            except (requests.ConnectionError,requests.Timeout,OSError) as e:
                pass
            if elapsed > poll_interval_s:
                raise TimeoutError(f"Server timed out after {poll_interval_s:.2f} seconds.")
            if int(elapsed) % 10 < poll_interval_s:
                logger.info(f"Still waiting for server to become ready...({elapsed:.0f})")
            time.sleep(poll_interval_s)

    def get_max_model_len(self)->int:
        response = requests.get(f"{self.server_url}/v1/models", timeout=self.timeout)
        response.raise_for_status()
        return response.json()["data"][0]["max_model_len"]

    def get_dtype(self)->None:
        response = requests.get(
            f"{self.server_url}/server_info",params={"config_info":"json"},timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()["vllm_config"]["model_config"]["dtype"]

    def get_server_info(self)->None:
        response = requests.get(f"{self.server_url}/server_info",params={"config_info":"json"},timeout=self.timeout)
        response.raise_for_status()
        return response.json()["vllm_config"]

    def load_lora_adapter(self,lora_name:str,lora_path:str)->None:
        response = requests.post(
            f"{self.server_url}/v1/lora_adapter",
            json = {"lora_name":lora_name,"lora_path":lora_path,"lora_inplace":False},
            timeout=self.timeout
        )
        if response.status_code == 404:
            raise RuntimeError(f"Lora adapter {lora_name} not found.")
        if response.status_code != 200:
            raise RuntimeError(f"Requests failed:{response.status_code},{response.text}")

    def unload_lora_adapter(self,lora_name:str)->None:
        requests.post(f"{self.server_url}/v1/unload_lora_adapter",json={"lora_name":lora_name },timeout=self.timeout)

    def get_world_size(self) -> int:
        response = requests.get(f"{self.server_url}/get_world_size", timeout=self.timeout)
        return response.json()["world_size"]

    def pause(self) -> None:
        response = requests.post(
            f"{self.server_url}/pause", params={"mode": "keep", "clear_cache": "false"}, timeout=self.timeout
        )
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code}, {response.text}")

    def resume(self) -> None:
        response = requests.post(f"{self.server_url}/resume", timeout=self.timeout)
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code}, {response.text}")

    def init_weight_transfer_engine(self,init_info:dict)->None:
        response = requests.post(
            f"{self.server_url}/init_weight_transfer_engine",json={"init_info":init_info},
            timeout=self.timeout
        )
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code}, {response.text}")

    def start_weight_update(self,init_info:dict)->None:
        response = requests.post(
            f"{self.server_url}/start_weight_update",json={"is_checkpoint_format":True},
            timeout=self.timeout
        )
        if response.status_code != 200:
            raise Exception(f"Request failed:{response.status_code},{response.text}")

    def update_weights(self,update_info:dict)->None:
        response = requests.post(
            f"{self.server_url}/update_weights", json={"update_info": update_info},
            timeout=self.timeout
        )
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code}, {response.text}")

    def finish_weight_update(self)->None:
        response = requests.post(
            f"{self.server_url}/finish_weight_update",timeout=self.timeout
        )
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code}, {response.text}")

