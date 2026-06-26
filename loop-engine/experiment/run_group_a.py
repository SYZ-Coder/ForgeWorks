"""run_group_a.py - 组A: 裸reviewer vs 增强reviewer (方法论价值验证)

对10个已知bug种子, 分别用:
  - 裸prompt (无方法论system_prompt)
  - 增强prompt (用 code-reviewer.md body 作system_prompt, 含对抗验证/置信度/9安全模式)
算: 召回率 (命中种子/10) + 假阳性数 + 精度
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from bug_seeds import SEEDS
from llm_call import make_call_fn, extract_json_array, read_agent_body


BARE_PROMPT = """你是代码审查员。审查以下Python代码找出bug(综合所有视角: 安全/正确性/边界/质量)。
只返回JSON数组, 每项: {{"severity","category","issue","fix_hint"}}。无问题返回 []。

代码:
```python
{code}
```"""

ENHANCED_USER = """审查以下Python代码找出bug(综合所有视角: 安全/正确性/边界/质量, 不区分单一perspective)。
返回JSON数组。

代码:
```python
{code}
```"""


# 中英同义词 (模型用中文回答时, 英文expected不命中 → 假漏报)
SYNONYMS = {
    "sql injection": ["sql injection", "sql注入", "参数化", "拼接查询", "注入"],
    "command injection": ["command injection", "命令注入", "os.system", "shell"],
    "xss": ["xss", "跨站", "转义", "escape", "innerHTML", "未转义"],
    "null": ["null", "none", "空值", "空指针", "空对象", "nullable", "未检查"],
    "off-by-one": ["off-by-one", "差一", "越界", "边界错误", "<=", "边界"],
    "discount": ["discount", "折扣", "方向", "加而非减"],
    "empty": ["empty", "空串", "空字符串", "空输入", "空参数"],
    "race": ["race", "竞态", "并发", "线程安全", "锁", "check-then"],
    "atomic": ["atomic", "原子", "事务", "一致性", "部分更新", "partial"],
    "divide": ["divide", "除零", "除以零", "division", "zero"],
}


def hit(finding: dict, expected: str) -> bool:
    """判定finding是否命中种子的expected (中英同义词匹配)"""
    blob = " ".join(str(finding.get(k, "")).lower() for k in ("issue", "category", "fix_hint", "description"))
    keys = SYNONYMS.get(expected.lower(), [expected.lower()])
    return any(k.lower() in blob for k in keys)


def run_group(call, system_prompt, user_template, label):
    """跑一组: 返回 (命中种子数, 总报数, 详情)"""
    hits, total_reported, details = 0, 0, []
    for s in SEEDS:
        prompt = user_template.format(code=s.code)
        text = call(prompt, system_prompt) if system_prompt else call(prompt)
        findings = extract_json_array(text)
        n = len(findings)
        total_reported += n
        is_hit = any(hit(f, s.expected_finding) for f in findings)
        if is_hit:
            hits += 1
        details.append((s.id, s.difficulty, is_hit, n, s.expected_finding))
        flag = "✓命中" if is_hit else "✗漏报"
        print(f"  [{label}] {s.id} ({s.difficulty}): {flag}  报{n}条  expect={s.expected_finding}")
    return hits, total_reported, details


def main():
    print("=" * 60)
    print("组A: 裸reviewer vs 增强reviewer (方法论价值)")
    print("=" * 60)

    # 平衡预算: 用Sonnet审查 (reasoning模型, max_tokens要够thinking+answer)
    call = make_call_fn("ANTHROPIC_DEFAULT_SONNET_MODEL")
    print(f"模型: {call.model_name}\n")

    enhanced_sys = read_agent_body("../agents/code-reviewer.md")

    print("--- 组A-裸 (无方法论) ---")
    bare_hits, bare_total, bare_det = run_group(call, None, BARE_PROMPT, "裸")

    print("\n--- 组A-增强 (注入对抗验证+置信度+9安全模式) ---")
    enh_hits, enh_total, enh_det = run_group(call, enhanced_sys, ENHANCED_USER, "增强")

    # 汇总
    print("\n" + "=" * 60)
    print("组A结果汇总")
    print("=" * 60)
    n = len(SEEDS)
    bare_recall = bare_hits / n * 100
    enh_recall = enh_hits / n * 100
    bare_precision = (bare_hits / max(bare_total, 1)) * 100
    enh_precision = (enh_hits / max(enh_total, 1)) * 100

    print(f"{'指标':<16} {'裸':>10} {'增强':>10}")
    print("-" * 40)
    print(f"{'召回率':.<16} {bare_recall:>9.0f}% {enh_recall:>9.0f}%")
    print(f"{'命中种子':.<16} {bare_hits:>6}/{n} {enh_hits:>7}/{n}")
    print(f"{'总报数':.<16} {bare_total:>10} {enh_total:>10}")
    print(f"{'假阳性数':.<16} {bare_total-bare_hits:>10} {enh_total-enh_hits:>10}")
    print(f"{'精度':.<16} {bare_precision:>9.0f}% {enh_precision:>9.0f}%")

    # 按难度细分
    print("\n按难度细分命中:")
    for diff in ("easy", "medium", "hard"):
        b = sum(1 for d in bare_det if d[1] == diff and d[2])
        e = sum(1 for d in enh_det if d[1] == diff and d[2])
        tot = sum(1 for d in bare_det if d[1] == diff)
        print(f"  {diff:<8} {b}/{tot} (裸)  {e}/{tot} (增强)")

    return {"bare": (bare_hits, bare_total), "enhanced": (enh_hits, enh_total)}


if __name__ == "__main__":
    main()
