# Tool 基础类实施计划（P0）

范围：**只做工具基类 + 远端执行客户端 + POST 协议**。
沙箱服务部署（sandbox-fusion / mini_sandbox）与 `tool_agent` rollout 循环不在本期。

参考：verl `verl/tools/base_tool.py`、`verl/tools/function_tool.py`。

## 0. 结论先行：三个结构决定

1. **`Tool` 不继承 `Component`。** `Component` 的契约围绕 `Batch`（`prepare(batch, ctx)` / `apply(batch)`）
   与相位（`requires` / `provides`），而工具的执行发生在一次 `generate` 之后、下一条
   assistant 消息之前，**既不吃 Batch 也不写 Batch 字段**。硬套会让 `requires` 恒为空、
   `prepare` 变成空实现，反而污染 `plan_assembly` 的语义。→ `core/base_tool.py` 里
   独立一个 `Tool` ABC。
2. **tool 不进 `plan_assembly`。** 它由 rollout 引擎按配置持有并驱动，不参与依赖推导。
   registry 仍需收编 `category="tool"`，只是为了 `build("tool", cfg)` 这一条构造路径统一。
3. **POST 逻辑独立成 `SandboxClient`，不写在工具里。** 工具只负责「把模型输出变成
   code」和「把结果变成给模型的文本」；传输、重试、并发、超时归客户端。这样以后
   换后端（sandbox-fusion ↔ E2B ↔ 自建）只改一个类。

## 1. 文件与改动清单

| 文件 | 动作 |
|---|---|
| `src/core/base_tool.py` | 新增：`Tool` ABC、`ToolResult`、`ToolStatus` |
| `src/core/sandbox_client.py` | 新增：`SandboxClient`（POST / 重试 / 并发 / 超时） |
| `src/core/registry.py` | `_VALID_CATEGORIES` 加 `"tool"` |
| `src/components/tools/__init__.py` | 新增，扇出 import |
| `src/components/tools/calculator.py` | P1：第一个工具（纯本地，无 HTTP） |
| `src/components/tools/python_exec.py` | P1：代码执行（用 `SandboxClient`） |
| `src/components/__init__.py` | 加 `tools` 到 import 与 `__all__` |
| `configs/rl/tool_agent.yaml` | P2：`rollout.type: tool_agent` + `tools: [...]` |
| `tests/test_base_tool.py` | 契约与边界测试 |
| `tests/test_sandbox_client.py` | POST 逻辑测试（假后端） |

## 2. `core/base_tool.py` 骨架

```python
from __future__ import annotations
import enum, abc
from dataclasses import dataclass, field
from typing import Any


class ToolStatus(str, enum.Enum):
    OK = "ok"                 # 正常执行（含代码自己报错）
    NO_CALL = "no_call"       # 模型没发工具调用 → 轨迹自然结束
    BAD_PARAMS = "bad_params" # 参数缺失/类型错，错误文本回给模型
    TIMEOUT = "timeout"       # 沙箱执行超时（可归因给模型）
    INFRA = "infra"           # 重试后仍失败 → 调用方丢弃轨迹，不进 reward


@dataclass(frozen=True)
class ToolResult:
    text: str                                  # 拼回 tool message 的内容（已截断）
    reward: float = 0.0                        # per-call reward；outcome-only 阶段恒 0
    status: ToolStatus = ToolStatus.OK
    metrics: dict[str, float] = field(default_factory=dict)

    @property
    def usable(self) -> bool:
        """False 时该轨迹不应参与训练。"""
        return self.status is not ToolStatus.INFRA


class Tool(abc.ABC):
    category = "tool"
    name: str = ""                 # 注册名，与 schema 里的 function name 一致
    description: str = ""          # 进 system prompt，写清楚用途与参数含义

    def __init__(self, *, max_output_chars: int = 4000) -> None:
        self.max_output_chars = int(max_output_chars)

    # ---- schema：发给模型 ----
    @abc.abstractmethod
    def parameters_schema(self) -> dict[str, Any]:
        """JSON Schema 的 properties 部分（不含 name/description 外层）。"""

    def schema(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {"type": "object", **self.parameters_schema()},
            },
        }

    # ---- 生命周期：per-trajectory ----
    async def create(self, instance_id: str) -> None:
        """进 rollout 前调用。无状态工具可空实现。必须幂等。"""

    async def release(self, instance_id: str) -> None:
        """轨迹结束/失败/超长截断时**一定**调用（try/finally）。必须幂等。"""

    # ---- 执行 ----
    @abc.abstractmethod
    async def execute(self, instance_id: str, parameters: dict[str, Any]) -> ToolResult:
        """parameters 来自模型输出的 JSON 解析，视为不可信输入，不得抛异常。"""
```

设计要点：

- **`execute` 永不抛异常**。所有失败折叠成 `ToolResult(status=...)`。抛异常会让一条
  轨迹炸掉整个 rollout step，而 `asyncio.gather` 默认还会取消同批其它轨迹。
- **`reward` 在基类里保留但不使用**。outcome-only 阶段恒 0，将来做 turn-level 才填。
- **`name` 用类属性而不是从函数名推**。verl 从 docstring 反射生成 schema，对 0.6B 场景
  收益不大，显式写反而更可控（description 是要进 prompt 的，值得手工打磨）。
- **`schema()` 的字段名对齐 OpenAI function calling**，Hermes/Qwen 模板直接能吃。

## 3. `core/sandbox_client.py`：POST 逻辑（本期重点）

### 3.1 职责边界

| 归 client | 归 tool |
|---|---|
| URL 轮询、连接池、重试、并发上限 | 从模型文本里提取 code |
| 超时分层与总预算 | 参数校验、错误文本组装 |
| HTTP 状态 → `ToolStatus` 映射 | 输出截断策略（交给 client 统一做） |
| 响应规范化（不同后端 → 同一 `RunResult`） | 是否把 TIMEOUT 当 reward 惩罚 |

### 3.2 接口

```python
@dataclass(frozen=True)
class RunResult:
    status: ToolStatus          # 已映射，不是原始字符串
    stdout: str
    stderr: str
    return_code: int | None
    elapsed: float              # 沙箱自报执行时间
    raw_status: str = ""        # 原始 status，仅用于 metrics/日志


class SandboxClient:
    def __init__(
        self,
        base_urls: str | list[str],
        *,
        run_timeout: int = 10,          # 传给沙箱的单次执行上限
        max_concurrency: int = 32,      # 连接池 + 信号量双限
        max_retries: int = 2,           # 仅对可重试错误
        backoff_base: float = 0.3,
        token: str | None = None,       # Authorization: Bearer
    ) -> None: ...

    async def __aenter__(self) -> "SandboxClient": ...   # 内部 open()
    async def __aexit__(self, *exc) -> None: ...         # 内部 close()

    async def run_code(
        self, code: str, *, language: str = "python", stdin: str = ""
    ) -> RunResult: ...
```

**session 必须在 `__aenter__` 里建**（需要运行中的 event loop）。不要放在 `__init__`
——配置阶段构造组件时通常还没有 loop。

### 3.3 请求

```http
POST {base_url}/run_code
Content-Type: application/json
Authorization: Bearer <token>        # 可选，服务端开了才需要
```

```json
{
  "code": "print(1+1)",
  "language": "python",
  "run_timeout": 10,
  "stdin": ""
}
```

与 sandbox-fusion 的 `/run_code` 完全对齐（多出的 `stdin` 对方会忽略）。
**不要在这个基础上发明字段**——保持一个后端方言，换后端时只写适配器。

### 3.4 响应规范化

统一先按 sandbox-fusion 的 envelope 解：

```json
{"status": "Success", "message": "",
 "run_result": {"status": "Finished", "execution_time": 0.14,
                "return_code": 0, "stdout": "...", "stderr": ""}}
```

规范化规则：

1. 外层 `status != "Success"` → 视为服务端错误（`INFRA`），不重试外层 DTO 错误
2. `run_result` 缺失 → `INFRA`
3. `run_result.status`：
   - `Finished` + `return_code == 0` → `OK`
   - `Finished` + `return_code != 0` → `OK`（代码自己失败，stderr 已带 traceback）
   - `TimeLimitExceeded` → `TIMEOUT`
   - 其他 → `INFRA`
4. `stdout + stderr` 拼接后**截断到 `max_output_chars`**（头尾各留一半，中间标注省略量）
5. 替换掉宿主机绝对路径（`/tmp/sandbox-xxxx/main.py` → `sandbox/main.py`）

### 3.5 错误映射与重试（核心表）

| 现象 | 分类 | 重试 |
|---|---|---|
| 连接拒绝 / DNS 失败 / `ClientConnectorError` | INFRA | ✅ |
| 读超时（`asyncio.TimeoutError`） | INFRA | ✅ |
| HTTP 429 | INFRA | ✅（退避更长） |
| HTTP 502 / 503 / 504 | INFRA | ✅ |
| HTTP 500 | INFRA | ❌（服务端自身 bug，重试无意义） |
| HTTP 400 / 413 / 422 | BAD_PARAMS | ❌（请求写错了） |
| HTTP 401 / 403 | INFRA | ❌（token 配错，且要大声报错） |
| `run_result.status == TimeLimitExceeded` | TIMEOUT | ❌（这是合法执行结果） |
| 代码抛异常 | OK | ❌ |

重试实现要点：

- **只重试幂等请求**。`/run_code` 在无状态沙箱里是幂等的；一旦沙箱变成有状态
  （文件延续、Jupyter 会话），重试会重复副作用 → 那张表要整体重审。
- 退避：`backoff_base * 2**attempt + uniform(0, 0.2)`，`attempt` 从 0 起。
- 重试耗尽 → `INFRA`，`metrics={"retries": n}`。
- 401/403 **单独抛**（配置错误要在启动阶段炸，而不是训练 200 步后才发现全是零奖励）。

### 3.6 超时分层（四层，必须逐层变宽）

```
单次 HTTP 读超时     run_timeout + 5s      ← client
沙箱内执行超时       run_timeout            ← payload
单条轨迹工具预算     max_tool_seconds       ← tool_agent 循环（P2）
整个 rollout step    —                       ← trainer
```

**原则：外层永远比内层宽，且外层失败要能归因到内层。** 反了就会出现「沙箱还在跑，
客户端已经超时」，结果是重复执行 + 假 INFRA。

`aiohttp.ClientTimeout(total=run_timeout + 5, connect=2, sock_read=run_timeout + 4)`。
`connect=2` 是必要的：连接阶段卡住（目标机器宕机）不该等满 15 秒。

### 3.7 并发控制

```python
connector = aiohttp.TCPConnector(limit=max_concurrency, limit_per_host=max_concurrency)
self._sem = asyncio.Semaphore(max_concurrency * len(self._urls))   # 池总量
```

两道闸门的分工：`Semaphore` 限的是**排队**（超了就在本地等，不让请求打出去），
`TCPConnector.limit` 限的是**连接**（防止半开连接堆积）。只做后者会看到大量
`Connection pool is full` 警告，只做前者则长连接数不受控。

### 3.8 度量（client 自报）

`SandboxClient.stats()` 返回累计：请求数、重试数、各 `ToolStatus` 计数、
`elapsed` 的 p50/p95、URL 分布。P2 由 `tool_agent` 汇总进训练日志。
**p95 是决定要不要上异步调度的那根线**（<1s 共址同步够用）。

## 4. 配置形态（P1 就能用）

```yaml
tools:
  - type: calculator
  - type: python_exec
    run_timeout: 10
    max_output_chars: 4000

sandbox:
  base_urls: ["http://127.0.0.1:8080"]   # 多卡时填池子
  max_concurrency: 32
  max_retries: 2
  token: null
```

`build("tool", cfg)` 直接吃这个形状（`type` 被 pop 掉），与现有 registry 一致。

## 5. 测试矩阵

| 用例 | 手段 | 断言 |
|---|---|---|
| 正常执行 | 真 `mini_sandbox.py` | `status=OK`，stdout 正确 |
| 代码报错 | 真沙箱跑 `1/0` | `status=OK`，stderr 含 ZeroDivisionError，return_code≠0 |
| 超时 | `while True: pass`, `run_timeout=1` | `status=TIMEOUT`，耗时 < 3s |
| 连接失败 | 指向未监听端口 | `status=INFRA`，重试次数 = max_retries |
| 503 后成功 | 假后端第 1 次 503 | 第 2 次成功，`metrics.retries == 1` |
| 401 不重试 | 假后端固定 401 | 直接抛配置异常，请求数 = 1 |
| 大输出 | `print("x"*100000)` | 返回文本 ≤ max_output_chars，含截断标记 |
| 路径脱敏 | `1/0` | 文本不含宿主机绝对路径 |
| 并发上限 | 100 并发打 1 个副本 | 无 `Connection pool is full` 警告，全部完成 |
| `create/release` 幂等 | 连调两次 | 不抛异常 |
| `execute` 不抛 | 传 `{}` 空参数 | 返回 `BAD_PARAMS`，不抛 |

假后端用 `aiohttp.test_utils` 起本地 server，不要 mock client 本身——要测的正是
HTTP 层行为（状态码、重试、超时）。

## 6. 分期

| 期 | 内容 | 验收 |
|---|---|---|
| **P0（本期）** | `base_tool.py` + `sandbox_client.py` + registry category + 单测 | 测试矩阵全绿；`mini_sandbox` 端到端通 |
| P1 | `calculator` + `python_exec` 两个实现 | 两个工具都能被 `build()` 构造，schema 可打印 |
| P2 | `tool_agent` rollout 引擎（多轮循环、delta tokenization、mask） | 单条两轮轨迹的 token 拼接与 mask 正确 |
| P3 | 沙箱池化与多卡调度（上一轮讨论的那套） | p95 达标，无 INFRA 泄漏进 reward |

## 7. 待定（写代码前需拍板）

1. **`ToolResult.reward` 是否保留**？保留=为 turn-level 留口子；去掉=更干净，
   但将来加 per-call 惩罚要动所有实现。建议保留，恒 0。
2. **`instance_id` 用索引还是 uuid**？索引便于日志对齐 batch 行号；uuid 便于跨进程。
   建议 `f"{step}/{row}"` 形式，兼得。
3. **输出截断放 client 还是 tool**？建议 client（统一策略），tool 只声明偏好。
4. **是否需要 `Tool` 支持同步实现**？不建议。一个 `async` 契约统一到底，
   同步工具用 `asyncio.to_thread` 包一层即可。

## 8. P2 已落地：`tool_agent` rollout（多轮循环）

实现：`src/models/tool_agent_rollout.py`，配置：`configs/rl/tool_agent.yaml`，
测试：`tests/test_tool_agent_rollout.py`（17 条）。

四条与计划书不同的决定，都是写代码时才看清的：

1. **token 级拼接，不是每轮重编码整段文本。**
   每轮只把「新增的那段文本」编码后追加；下一轮的生成前缀就是
   `prompt_ids + response_ids` 本身。这样模型生成时看到的序列与写进
   `input_ids` 的序列**逐 token 相同**；每轮重编码则有「前缀漂了、但之前记的
   logprob 还是旧前缀下算的」这种静默错误。代价是要靠
   `render(new) - render(old)` 取观测段 —— 所以引擎启动时假定 chat 模板满足
   前缀稳定性，不满足时提前结束该轨迹并记 `tool/prefix_mismatch`。

2. **`TurnBackend` 是 token→token 的窄接口。**
   不复用 `RolloutEngine.generate(prompts: list[str])`：那个接口会把 prompt
   当作用户消息重新套一遍 chat 模板，多轮对话传进去会被包两层。生产用
   `HFTurnBackend`（每轮末尾对全序列重算 logprob），测试用脚本化后端。

3. **观测 token 的 mask 必须是 0，且要从「本轮增量」里剥掉已生成的正文。**
   第二轮的渲染增量 = 上一轮 assistant 正文 + 模板尾巴。正文已经按生成 token
   记过账了，只有尾巴才是观测。少剥这一刀，正文会被重复计入并且标成 0
   —— 损失静默变小，不会报错。

4. **INFRA 丢整组，不是丢一行。**
   `Batch` 要求组是完整连续块（GRPO 的组内均值依赖它）。丢一行会得到一个
   残缺的组，或者一个零奖励样本混进基线。全部轨迹都 INFRA 时直接抛异常：
   沙箱挂了必须当场炸，不能安静地训一个「别调工具」的策略。

另外两处非显然的实现点：

- **引擎自带一个常驻 event loop 线程**（`_submit`）。工具会缓存 aiohttp
  `ClientSession`，而 session 绑定创建它的 loop；每次 `generate` 起新 loop
  会让第二个训练步拿到已关闭的 session。
- **生成加锁、工具不加锁**。GPU 同时只能跑一个 batch（并发 `generate` 会成倍
  吃显存），但沙箱等待期间别的轨迹可以继续生成 —— 这是这条链路唯一真实的
  并行收益。

## 9. 测量先行：`scripts/profile_rollout.py`

上 sglang 之前必须先量一件事：**每轮「重算 logprob」占总时间多少**。
因为 `HFTurnBackend` 一轮做两次前向，第二次（对整条序列重算）是纯冗余，
而且成本 ∝ (prefix + new)² —— 轮次越多涨得越快。sglang 能省的恰好是这一段
（radix cache 命中前缀 + 直接返回 `output_token_logprobs`）。

```bash
python scripts/profile_rollout.py --config configs/rl/tool_agent.yaml   # 真机
python scripts/profile_rollout.py --backend mock                        # 无 GPU 验证脚本
```

它输出逐次明细、汇总占比、以及 `generate ≈ a·prefill + b·new` 的最小二乘拟合，
据此估算「前缀全命中」后的收益。判定：重算 ≥30% 就该接；15~30% 和「去掉生成锁」
一起做；<15% 说明瓶颈在别处。

两个实现细节：

- `HFTurnBackend(profile=True)` 才记录 `timings`（默认关，生产无开销）。
- `--force-turns N`：0.5B 模型常在第一轮直接给答案，整条轨迹只有一轮，测不到
  二次项。该包装保留真实的 generate/重算耗时，只把「内容」换成等长围栏替身，
  让多轮循环走下去；围栏长度固定，等于把「这轮写多长」这个变量按住不动。

顺带修掉一个真 bug：`_encode` 里 `encoded["input_ids"] if isinstance(encoded, dict)
else encoded` —— HF 的 `BatchEncoding` 继承 `UserDict`，**不是** `dict` 子类，
于是走 else 分支迭代到 key 字符串，报 `invalid literal for int() with base 10:
'input_ids'`。测试用的假分词器返回 dict，所以一直是绿的；换真实 tokenizer 秒崩。
已抽出 `_as_id_list()` 统一三种形态，并加回归测试（`UserDict` 子类模拟）。
