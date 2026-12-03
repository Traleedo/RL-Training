"""随仓库交付的脚本要真的能跑。

README 里出现了具体的命令行。命令行是会烂的 —— 改个函数名、挪个文件、加一个
必填参数，README 不会红，读者会。所以这里真的把脚本跑起来，检查退出码与
关键输出。``test_configs.py`` 守的是「配置别漂移」，这个文件守的是
「给使用者看的那两条命令别漂移」。

为什么只用一次子进程
------------------
跑子进程比直接 import 慢得多（每次都要付一遍 torch 的导入成本，约 2.4 秒），
所以这里**只跑一次 ``--all``**，把输出按配置名切成段，再对每一段做断言。
按配置各跑一次会让这个文件从 4 秒变成 20 秒，而多出来的覆盖是零 ——
每个配置本来就在 ``--all`` 的输出里。

刻意**不**去精确匹配输出全文：那种测试一改格式就红，维护成本高而信号低。
这里只断言「脚本能跑完」以及「最关键的几句结论出现在输出里」。
"""

from __future__ import annotations

import math
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

TIMEOUT = 300

#: 分段用的分隔线。``plan.py`` 每个配置打一段，段首是配置名。
_SECTION = re.compile(r"={60,}\n(\S+\.yaml)\n={60,}\n(.*?)(?=\n={60,}|\Z)", re.S)


def run_script(*argv: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-X", "utf8", *argv],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=TIMEOUT,
    )


@pytest.fixture(scope="module")
def plan_sections() -> dict[str, str]:
    """跑一次 ``plan.py --all``，把输出切成 ``{配置名: 该段文本}``。

    顺带断言退出码 —— 如果脚本本身挂了，后面的断言会拿到空字典，
    报错信息就不如这里直接。
    """
    result = run_script("scripts/plan.py", "--all")

    assert result.returncode == 0, (
        f"plan.py --all 退出码 {result.returncode}\n{result.stderr[-2000:]}"
    )
    sections = {name: body for name, body in _SECTION.findall(result.stdout)}
    assert sections, f"没能从输出里切出任何配置段，输出格式可能变了：\n{result.stdout[:800]}"
    return sections


def test_plan_all_covers_exactly_the_algorithm_configs(plan_sections):
    """``--all`` 覆盖的配置必须与 ``test_configs`` 的两份名单**并集**一致。

    两处各有一份列表就会漂移，而漂移的方向是「脚本少跑了一个配置」——
    静默的那种。所以这里比对两份列表本身，而不是写死一份。
    """
    from tests.test_configs import ALGORITHM_CONFIGS, OFFLINE_CONFIGS

    assert set(plan_sections) == {
        f"{name}.yaml" for name in [*ALGORITHM_CONFIGS, *OFFLINE_CONFIGS]
    }


@pytest.mark.parametrize(
    "name, models, must_say",
    [
        # ppo 系：三个模型都构建，而且能说出**是谁**要求了谁。
        ("ppo", "['actor', 'critic', 'reference']", "critic <- ['advantage/gae'"),
        ("ppo_kl_k1", "['actor', 'critic', 'reference']", "reference <- ['loss/kl_k1']"),
        ("ppo_kl_k2", "['actor', 'critic', 'reference']", "reference <- ['loss/kl_k2']"),
        ("ppo_adaptive_kl", "['actor', 'critic', 'reference']", "controller/"),
        # 无 critic 系：只构建 actor 与 reference。
        ("grpo", "['actor', 'reference']", "critic     不构建"),
        ("dr_grpo", "['actor', 'reference']", "critic     不构建"),
        ("gspo", "['actor', 'reference']", "loss/gspo"),
        # dapo：reference 也不构建（KL 项 coef=0 释放了 ref_logprobs）。
        ("dapo", "['actor']", "reference  不构建"),
        # 离线家族：同一个训练器，Reference 一个不建一个建。
        ("sft", "['actor']", "reference  不构建"),
        ("dpo", "['actor', 'reference']", "reference <- ['loss/dpo']"),
    ],
)
def test_plan_script_explains_which_model_and_why(plan_sections, name, models, must_say):
    """计划输出必须同时给出「构建什么」与「谁要求的」。

    第二件事比第一件重要：装配计划是**推导**出来的，说不清推导依据的计划
    就只是一份碰巧正确的清单。
    """
    body = plan_sections[f"{name}.yaml"]

    assert f"将构建的模型：{models}" in body, (
        f"{name}.yaml 的装配计划与期望不符。\n实际输出：\n{body}"
    )
    assert must_say in body, f"{name}.yaml 的计划里没有出现 {must_say!r}：\n{body}"


def test_plan_script_lists_live_loss_terms_with_weights(plan_sections):
    """损失项要连同 ``weight`` 一起列出来 —— 零权重的项已被剔除，
    而「哪些项真的进了依赖并集」正是读者要判断的东西。"""
    body = plan_sections["dapo.yaml"]

    assert "policy_gradient    weight=1.0" in body
    # kl_k3 还在（weight 非 0），但 coef 是 0，且 needs 里没有 ref_logprobs。
    assert "kl_k3              weight=1.0" in body
    assert "coef=0.0" in body
    assert "'ref_logprobs'" not in body, (
        "dapo 的依赖并集里不该出现 ref_logprobs —— coef=0 已经释放了它"
    )


def test_plan_script_shows_the_dataset_for_offline_configs(plan_sections):
    """离线配置的计划里要有数据集那一段 —— 它是这个家族的相位 A。

    并且要能看出 ``preference`` 这一个字段的有无：SFT 的 provides 里没有它，
    DPO 的有 —— 那正是「同一个训练器、同一份 base.yaml，只有 Reference
    一个建一个不建」在计划输出里的样子。
    """
    sft = plan_sections["sft.yaml"]
    dpo = plan_sections["dpo.yaml"]

    assert "dataset/sft" in sft
    assert "dataset/preference" in dpo
    assert "组大小=1" in sft and "组大小=2" in dpo
    assert "'preference'" not in sft, "SFT 数据集不该声称提供 preference"
    assert "'preference'" in dpo

    # 两者都不构建 Critic —— 离线家族没有优势，也就没有价值函数
    assert sft.count("critic     不构建") == 1
    assert dpo.count("critic     不构建") == 1


def test_plan_script_rejects_a_missing_config():
    """给一个不存在的配置，要报错而不是打一份空计划。

    这条路径便宜是有意的：``plan.py`` 把参数校验放在 ``import components``
    之前，所以「路径写错」不需要加载 torch 就能报出来。
    """
    result = run_script("scripts/plan.py", "configs/definitely_not_here.yaml")

    assert result.returncode != 0
    assert "找不到配置" in (result.stdout + result.stderr)


# =====================================================================
# train_offline.py
# =====================================================================
# 这一批只开两个子进程（save + resume），理由与 plan.py 那段相同：
# 每开一次就要付一遍 torch 的导入成本。SFT 侧的行为由
# tests/test_offline_trainer.py 覆盖，这里只需要证明**脚本本身**能跑。
_STEP_LINE = re.compile(r"^step\s+(\d+)\s+loss=\s*([\d.]+)", re.M)


def test_train_offline_rejects_bad_arguments_without_loading_torch():
    """参数错误在 import torch 之前就报出来 —— 廉价且立刻的失败。"""
    missing = run_script("scripts/train_offline.py", "--config", "definitely_not_here")
    assert missing.returncode == 2
    assert "找不到配置" in (missing.stdout + missing.stderr)

    zero = run_script("scripts/train_offline.py", "--config", "sft", "--steps", "0")
    assert zero.returncode == 2
    assert "--steps" in (zero.stdout + zero.stderr)


@pytest.mark.skip(
    reason="脚本不再注册 tests/ 里的 fixture 组件，微型基座装配不起来。"
    "这条链路现在要真实基座（会下载 HF 权重），由 tests/test_offline_trainer.py 覆盖。"
)
def test_train_offline_script_runs_and_resumes(tmp_path):
    """跑两步、存盘、再续跑一步 —— 续跑不能从 step 1 重新开始。

    这条盯的是这个脚本存在的理由：离线训练器持有**数据游标**，
    而游标必须跨进程活下去。脚本能把这件事演示出来，才算写对了。
    """
    save_dir = tmp_path / "ck"

    first = run_script(
        "scripts/train_offline.py", "--config", "dpo",
        "-m", "tests/fixtures/model.yaml",
        "--steps", "2", "--save-dir", str(save_dir),
    )
    assert first.returncode == 0, first.stderr[-2000:]

    steps = _STEP_LINE.findall(first.stdout)
    assert [int(n) for n, _ in steps] == [1, 2], f"输出里没看到 step 1/2：\n{first.stdout}"
    assert "dataset/preference" in first.stdout
    assert "组大小=2" in first.stdout
    # 第一行的损失应当接近 log 2（初始时模型对 chosen/rejected 没有偏好）
    assert abs(float(steps[0][1]) - math.log(2.0)) < 0.5, (
        f"第一步的 DPO 损失是 {steps[0][1]}，离 log 2 太远 —— 尺度可能算错了"
    )

    checkpoint = save_dir / "step_2"
    assert checkpoint.is_file(), f"脚本说存了 checkpoint，但 {checkpoint} 不存在"

    second = run_script(
        "scripts/train_offline.py", "--config", "dpo",
        "-m", "tests/fixtures/model.yaml",
        "--steps", "1", "--resume", str(checkpoint),
    )
    assert second.returncode == 0, second.stderr[-2000:]

    resumed = _STEP_LINE.findall(second.stdout)
    assert [int(n) for n, _ in resumed] == [3], (
        f"续跑之后的第一步应当是 global_step 3，实得 {resumed}。\n"
        f"从头开始的话说明 global_step 没进 checkpoint。"
    )
    # 游标也接上了：续跑前已经消费了 2 步 × 4 个样本
    assert "游标=12" in second.stdout, (
        f"续跑时数据游标没有接上（续跑前应为 8，跑一步后为 12）：\n{second.stdout}"
    )


# =====================================================================
# train.py
# =====================================================================
def test_train_script_rejects_a_bad_algorithm():
    """算法名写错要立刻报出来 —— 配置解析在 ``import torch`` 之前。

    这条同时是 ``find_config`` 的端到端检查：错误信息里该列出可用配置，
    让人一眼看出 ``ppo`` 现在在 ``configs/rl/`` 下。
    """
    result = run_script("scripts/train.py", "-a", "definitely_not_here")

    assert result.returncode == 2
    text = result.stdout + result.stderr
    assert "找不到配置" in text
    assert "ppo" in text, f"报错里没有列出可用配置：{text}"


def test_train_script_plan_downloads_nothing_and_still_knows_the_models():
    """``--plan`` 是不下载权重就看清一个配置的唯一入口，所以它必须活着。

    这条曾经真的坏过：``--plan`` 分支在 ``import components`` 之前就调
    ``build_logic_components``，于是注册表是空的，任何配置都会报
    「未注册名为 'ppo_clip' 的组件」。所以这里**同时**断言两件事：
    退出码 0，以及它确实说出了会构建哪些模型。
    """
    result = run_script("scripts/train.py", "-a", "ppo", "-m", "llama3.2-3b", "--plan")

    assert result.returncode == 0, result.stderr[-2000:]
    text = result.stdout + result.stderr
    assert "meta-llama/Llama-3.2-3B-Instruct" in text, text
    assert "将构建的模型：['actor', 'critic', 'reference']" in text, text
    assert "没有加载任何模型" in text, text


@pytest.mark.skip(
    reason="脚本不再注册 tests/ 里的 fixture 组件，微型基座装配不起来。"
    "这条链路现在要真实基座（会下载 HF 权重），由 tests/test_offline_trainer.py 覆盖。"
)
def test_train_script_runs_and_resumes(tmp_path):
    """``train.py`` 能跑离线配置，且续跑接得上。

    这个脚本是 ``train_offline.py`` 的超集入口；离线这条路走通了，
    说明 ``-a`` 的分派（按 ``trainer.kind``）与 ``--model`` 的合并都没问题。

    只开两个子进程 —— 每次都要付一遍 torch 的导入成本。
    """
    save_dir = tmp_path / "ck"

    first = run_script(
        "scripts/train.py", "-a", "dpo", "-m", "tests/fixtures/model.yaml",
        "--steps", "2", "--save-dir", str(save_dir),
    )
    assert first.returncode == 0, first.stderr[-2000:]

    steps = _STEP_LINE.findall(first.stdout)
    assert [int(n) for n, _ in steps] == [1, 2], f"输出里没看到 step 1/2：\n{first.stdout}"
    # 第一行的损失应当接近 log 2（初始时模型对 chosen/rejected 没有偏好）
    assert abs(float(steps[0][1]) - math.log(2.0)) < 0.5, (
        f"第一步的 DPO 损失是 {steps[0][1]}，离 log 2 太远 —— 尺度可能算错了"
    )

    checkpoint = save_dir / "step_2"
    assert checkpoint.is_file(), f"脚本说存了 checkpoint，但 {checkpoint} 不存在"

    second = run_script(
        "scripts/train.py", "-a", "dpo", "-m", "tests/fixtures/model.yaml",
        "--steps", "1", "--resume", str(checkpoint),
    )
    assert second.returncode == 0, second.stderr[-2000:]
    resumed = _STEP_LINE.findall(second.stdout)
    assert [int(n) for n, _ in resumed] == [3], (
        f"续跑之后的第一步应当是 global_step 3，实得 {resumed}"
    )
