#PARTIALLY COPY FROM https://github.com/huggingface/trl/blob/main/trl/data_utils.py
from typing import Any
from transformers import PreTrainedTokenizerBase, ProcessorMixin
from collections.abc import Callable
from collections import Counter
from itertools import takewhile
import json
import torch
__all__ = [
    "is_conversational",
    "apply_chat_template",
    "maybe_apply_chat_template",
    "normalize_prompt_only",
    "DropReport",
    "make_filters",
    "normalize_sft",
    "encode_normalized",
]
#: prompt-only 行的显式候选键（按序尝试）；都不命中再看「唯一字符串键」。
PROMPT_KEYS = ("prompt", "question", "instruction", "text")

def is_conversational(example:dict[str,Any])->bool:
    supported_keys = ["prompt","chosen","rejected","completion","messages"]
    example_keys = {key for key in example.keys() if key in supported_keys}
    if example_keys:
        key = example_keys.pop()
        maybe_messages = example[key]
        if isinstance(maybe_messages,list):
            maybe_message = maybe_messages[0]
            if isinstance(maybe_message,dict)  and "role" in maybe_message:
                return True

    return False

def apply_chat_template(
    example: dict[str, list[dict[str, str]]],
    processing_class: PreTrainedTokenizerBase | ProcessorMixin,
    tools: list[dict | Callable] | None = None,
    **template_kwargs,
) -> dict[str, str]:
    r"""
    Apply a chat template to a conversational example along with the schema for a list of functions in `tools`.

    For more details, see [`maybe_apply_chat_template`].
    """
    tools = tools or None
    supported_keys = ["prompt", "chosen", "rejected", "completion", "messages", "label"]
    example_keys = {key for key in example.keys() if key in supported_keys}
    if example_keys not in [
        {"messages"},  # language modeling
        {"prompt"},  # prompt-only
        {"prompt", "completion"},  # prompt-completion
        {"prompt", "chosen", "rejected"},  # preference
        {"chosen", "rejected"},  # preference with implicit prompt
        {"prompt", "completion", "label"},  # unpaired preference
    ]:
        raise KeyError(f"Invalid keys in the example: {example_keys}")

    # Apply the chat template to the whole conversation
    if "messages" in example:
        messages = processing_class.apply_chat_template(
            example["messages"],
            tools=tools,
            tokenize=False,
            **example.get("chat_template_kwargs", {}),
            **template_kwargs,
        )

    # Apply the chat template to the prompt, adding the generation prompt
    if "prompt" in example:
        last_role = example["prompt"][-1]["role"]
        if last_role in ["user", "tool"]:
            add_generation_prompt = True
            continue_final_message = False
        elif last_role == "assistant":
            add_generation_prompt = False
            continue_final_message = True
        else:
            raise ValueError(f"Invalid role in the last message: {last_role}")
        prompt = processing_class.apply_chat_template(
            example["prompt"],
            tools=tools,
            continue_final_message=continue_final_message,
            tokenize=False,
            add_generation_prompt=add_generation_prompt,
            **example.get("chat_template_kwargs", {}),
            **template_kwargs,
        )

    # Apply the chat template to the entire prompt + completion
    if "prompt" in example:  # explicit prompt and prompt-completion case
        if "chosen" in example:
            prompt_chosen = processing_class.apply_chat_template(
                example["prompt"] + example["chosen"],
                tools=tools,
                tokenize=False,
                **example.get("chat_template_kwargs", {}),
                **template_kwargs,
            )
            # DeepSeek-R1 inserts a <tool_call> token when using `add_generation_prompt`, which can cause discrepancies
            # between the prompt alone and the combined prompt+completion. To ensure consistency, we extract the
            # common prefix between the two. In most cases, this is a no-op.
            prompt = "".join(x for x, _ in takewhile(lambda x: x[0] == x[1], zip(prompt, prompt_chosen, strict=False)))
        if "rejected" in example and "prompt" in example:  # explicit prompt
            prompt_rejected = processing_class.apply_chat_template(
                example["prompt"] + example["rejected"],
                tools=tools,
                tokenize=False,
                **example.get("chat_template_kwargs", {}),
                **template_kwargs,
            )
            prompt = "".join(
                x for x, _ in takewhile(lambda x: x[0] == x[1], zip(prompt, prompt_rejected, strict=False))
            )
        if "completion" in example:
            prompt_completion = processing_class.apply_chat_template(
                example["prompt"] + example["completion"],
                tools=tools,
                tokenize=False,
                **example.get("chat_template_kwargs", {}),
                **template_kwargs,
            )
            prompt = "".join(
                x for x, _ in takewhile(lambda x: x[0] == x[1], zip(prompt, prompt_completion, strict=False))
            )
        if "chosen" in example:
            chosen = prompt_chosen[len(prompt) :]
        if "rejected" in example:
            rejected = prompt_rejected[len(prompt) :]
        if "completion" in example:
            completion = prompt_completion[len(prompt) :]
    else:
        if "chosen" in example:
            chosen = processing_class.apply_chat_template(
                example["chosen"],
                tools=tools,
                tokenize=False,
                **example.get("chat_template_kwargs", {}),
                **template_kwargs,
            )
        if "rejected" in example:
            rejected = processing_class.apply_chat_template(
                example["rejected"],
                tools=tools,
                tokenize=False,
                **example.get("chat_template_kwargs", {}),
                **template_kwargs,
            )

    # Extract the completion by removing the prompt part from the prompt-completion string
    output = {}
    if "messages" in example:
        output["text"] = messages
    if "prompt" in example:
        output["prompt"] = prompt
    if "chosen" in example:
        output["chosen"] = chosen
    if "rejected" in example:
        output["rejected"] = rejected
    if "completion" in example:
        output["completion"] = completion
    if "label" in example:
        output["label"] = example["label"]

    return output

def maybe_apply_chat_template(
    example: dict[str, list[dict[str, str]]],
    processing_class: PreTrainedTokenizerBase | ProcessorMixin,
    tools: list[dict | Callable] | None = None,
    **template_kwargs: Any,
) -> dict[str, str]:
    if is_conversational(example):
        return apply_chat_template(example, processing_class, tools=tools, **template_kwargs)
    else:
        return example



def normalize_prompt_only(
    row: str | dict[str, Any], *, system_prompt: str | None = None
) -> dict:
    messages = None
    if isinstance(row, str):
        text = row.strip()
    elif isinstance(row, dict) and isinstance(row.get("prompt"), list):
        messages = [dict(m) for m in row["prompt"]]        # conversational prompt-only
        text = messages[-1].get("content", "")
    elif isinstance(row, dict):
        text = None
        for key in PROMPT_KEYS:                            # 显式键优先
            value = row.get(key)
            if isinstance(value, str) and value.strip():
                text = value.strip()
                break
        if text is None:                                   # 唯一字符串键兜底
            strings = [v for v in row.values() if isinstance(v, str)]
            if len(strings) != 1:
                raise ValueError(
                    f"无法识别 prompt-only 行，字段：{list(row)}。\n"
                    f"显式给出 prompt/question/instruction/text 之一，"
                    f"或保证整行只有一个字符串字段。"
                )
            text = strings[0].strip()
    else:
        raise TypeError(f"prompt-only 行应是 str 或 dict，收到 {type(row).__name__}")

    if messages is None:
        messages = [{"role": "user", "content": text}]

    # RL 需要标准答案时（ruled_based_math_reward 的 F.SOLUTIONS），答案由
    # prompt 侧数据带进来。透传 solutions / answer / solution（GSM8K 的字段
    # 叫 answer）；str 行没有答案，由调用方决定怎么给。
    solutions = None
    if isinstance(row, dict):
        for key in ("solutions", "answer", "solution"):
            value = row.get(key)
            if value is not None:
                solutions = str(value)
                break

    # 工具任务的环境状态同样走 prompt 侧数据（如 sql_exec 的建库种子），
    # 经 create(task=record) 透传给有状态工具。种子可以是内联文本（seed，
    # 小环境用）或按库共享的文件引用（seed_file + db_id，Spider 这类多题
    # 共库的数据集用——种子只存一份，记录里只带路径，避免 jsonl 翻倍）。
    seed = None
    seed_file = None
    db_id = None
    if isinstance(row, dict):
        if row.get("seed") is not None:
            seed = str(row["seed"])
        if row.get("seed_file") is not None:
            seed_file = str(row["seed_file"])
        if row.get("db_id") is not None:
            db_id = str(row["db_id"])

    if system_prompt and messages[0].get("role") != "system":
        messages.insert(0, {"role": "system", "content": system_prompt})
    record = {"messages": messages, "text": text}
    if solutions is not None:
        record["solutions"] = solutions
    if seed is not None:
        record["seed"] = seed
    if seed_file is not None:
        record["seed_file"] = seed_file
    if db_id is not None:
        record["db_id"] = db_id
    return record


class DropReport:

    def __init__(self) -> None:
        self.counts: Counter[str] = Counter()

    def drop(self, reason: str) -> None:
        self.counts[reason] += 1

    @property
    def total(self) -> int:
        return sum(self.counts.values())

    def metrics(self, prefix: str = "data/dropped") -> dict[str, float]:
        return {f"{prefix}/{k}": float(v) for k, v in self.counts.items()}


def _row_has(row: dict[str, Any], *names: str) -> Any:
    """按序取第一个非空值。自定义字段名与 TRL 默认名/别名都认。"""
    for name in names:
        value = row.get(name)
        if value:
            return value
    return None


def make_filters(task: str, *, fields: dict[str, str] | None = None) -> list:
    fields = fields or {}
    prompt_name = fields.get("prompt", "prompt")
    response_name = fields.get("response", "response")
    chosen_name = fields.get("chosen", "chosen")
    rejected_name = fields.get("rejected", "rejected")

    if task == "prompt_only":
        seen: set[str] = set()

        def nonempty(rec: dict) -> str | None:
            return None if rec["text"] else "prompt 为空"

        def dedup(rec: dict) -> str | None:
            if rec["text"] in seen:
                return "重复 prompt"
            seen.add(rec["text"])
            return None

        return [nonempty, dedup]

    if task == "sft":
        seen: set[str] = set()

        def nonempty(row: dict) -> str | None:
            if "messages" in row:
                msgs = row["messages"]
                if not msgs or not any(
                    isinstance(m, dict) and m.get("role") == "assistant" for m in msgs
                ):
                    return "messages 里没有 assistant"
                return None
            prompt = _row_has(row, prompt_name)
            response = _row_has(row, response_name, "completion")
            if not prompt or not response:
                return "prompt 或 response 为空"
            return None

        def dedup(row: dict) -> str | None:
            key = json.dumps(row, sort_keys=True, ensure_ascii=False)
            if key in seen:
                return "重复行"
            seen.add(key)
            return None

        return [nonempty, dedup]

    if task == "preference":
        seen: set[str] = set()

        def nonempty(row: dict) -> str | None:
            prompt = _row_has(row, prompt_name)
            chosen = _row_has(row, chosen_name)
            rejected = _row_has(row, rejected_name)
            if not prompt or not chosen or not rejected:
                return "prompt / chosen / rejected 有空值"
            if chosen == rejected:
                # Δ = 0 的样本：loss 恒为 log 2，梯度是纯噪声。静默留着有害。
                return "chosen == rejected"
            return None

        def dedup(row: dict) -> str | None:
            key = json.dumps(row, sort_keys=True, ensure_ascii=False)
            if key in seen:
                return "重复行"
            seen.add(key)
            return None

        return [nonempty, dedup]

    raise ValueError(f"未知任务 {task!r}")


def _first_reason(filters: list, row: dict) -> str | None:
    """跑一条过滤链，返回第一个丢弃原因（全部通过则 None）。"""
    for predicate in filters:
        reason = predicate(row)
        if reason:
            return reason
    return None


def normalize_sft(
    row: dict[str, Any],
    tokenizer: PreTrainedTokenizerBase,
    *,
    fields: dict[str, str] | None = None,
    system_prompt: str | None = None,
    chat_template_kwargs: dict[str, Any] | None = None,
) -> dict[str, str]:
    """把一行（SFT 或 preference）归一成 TRL 的**文本级**形状。

    管线（对齐 TRL ``maybe_apply_chat_template`` 的语义）：

    1. 字段映射 → TRL 键名（先浅拷贝：records 里的 dict 可能是类级共享的，
       pop 原对象会把后续批次的字段偷走）；
    2. ``{messages}`` 型：最后一轮 assistant 拆成 completion；
    3. standard（纯字符串字段）包成 conversational —— TRL 只给
       conversational 套模板，包完两条路汇成一条；
    4. ``maybe_apply_chat_template`` 做文本级切分：prompt 与
       prompt+completion 整段渲染后求**字符级公共前缀**，completion =
       整段去掉前缀 —— 天然带 ``<|im_end|>`` 后缀，SFT 能学到「什么时候停」。
    """
    fields = fields or {}
    prompt_name = fields.get("prompt", "prompt")
    response_name = fields.get("response", "response")
    chosen_name = fields.get("chosen", "chosen")
    rejected_name = fields.get("rejected", "rejected")
    kwargs = dict(chat_template_kwargs or {})

    row = dict(row)

    # 1) 字段映射 → TRL 键名
    if prompt_name != "prompt" and prompt_name in row:
        row["prompt"] = row.pop(prompt_name)
    if response_name != "response" and response_name in row:
        row["completion"] = row.pop(response_name)
    elif "response" in row and "completion" not in row:
        row["completion"] = row.pop("response")
    if chosen_name != "chosen" and chosen_name in row:
        row["chosen"] = row.pop(chosen_name)
    if rejected_name != "rejected" and rejected_name in row:
        row["rejected"] = row.pop(rejected_name)

    # 2) {messages} 型：最后一轮 assistant 拆成 completion
    if "messages" in row and "prompt" not in row:
        msgs = list(row["messages"])
        split = None
        for i in range(len(msgs) - 1, -1, -1):
            if msgs[i].get("role") == "assistant":
                split = i
                break
        if split is None:
            raise ValueError("messages 型样本里没有 assistant 消息，无法拆出监督目标")
        row = {"prompt": msgs[:split], "completion": [msgs[split]]}

    # 3) standard → conversational
    if not is_conversational(row):
        prompt_msgs: list[dict[str, str]] = []
        if system_prompt:
            prompt_msgs.append({"role": "system", "content": system_prompt})
        prompt_msgs.append({"role": "user", "content": row["prompt"]})
        if "completion" in row:                            # SFT
            row = {
                "prompt": prompt_msgs,
                "completion": [{"role": "assistant", "content": row["completion"]}],
            }
        else:                                              # preference
            row = {
                "prompt": prompt_msgs,
                "chosen": [{"role": "assistant", "content": row["chosen"]}],
                "rejected": [{"role": "assistant", "content": row["rejected"]}],
            }

    # 4) TRL 文本级归一化（kwargs 必须以关键字透传——位置传会落进 tools 参数）
    return maybe_apply_chat_template(row, tokenizer, **kwargs)


def encode_normalized(
    norm: dict[str, str], tokenizer: PreTrainedTokenizerBase
) -> dict[str, torch.Tensor]:
    """渲染文本 → token 边界。返回 ``{"prompt_ids": ..., "<key>_ids": ...}``。

    ``add_special_tokens=False`` 是**硬性要求**：渲染文本里 ``<|im_start|>``
    等特殊 token 已经是文字形态，词表里有它们；再让分词器加 BOS 就是双加。
    """
    def _ids(text: str) -> torch.Tensor:
        ids = tokenizer(text, add_special_tokens=False)["input_ids"]
        return torch.as_tensor(list(ids), dtype=torch.long)

    out: dict[str, torch.Tensor] = {}
    if "prompt" in norm:
        out["prompt_ids"] = _ids(norm["prompt"])
    for key in ("completion", "chosen", "rejected"):
        if key in norm:
            out[f"{key}_ids"] = _ids(norm[key])
    return out
