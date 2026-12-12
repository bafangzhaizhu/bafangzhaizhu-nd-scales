#!/usr/bin/env python3
"""
常用 ND 量表 · 问答式计分与分级（离线）。

用法：
  python3 score.py list                      # 列出所有可用量表
  python3 score.py <code>                   # 交互式逐题作答并出分
  python3 score.py <code> --answers '{"1":0,"2":3}'   # 直接按选项序号算分

选项序号：0 为列表首项，依次递增；与题库 data/<code>.json 的
options 顺序、每题 score 数组顺序一一对应；每题计分方向以其 score 数组为准。

计分与分级规则忠实复刻自 qingshanasd.cn 前端逻辑；结果仅作自我观察/筛查，
不构成诊断。
"""
import argparse, json, os, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
DISCLAIMER = "本结果仅用于自我观察与筛查，不构成医学诊断；如需评估请联系专业人员。"


def load_scale(code: str) -> dict:
    p = DATA / f"{code}.json"
    if not p.exists():
        raise SystemExit(f"未知量表代码：{code}（可用 list 查看）")
    return json.loads(p.read_text(encoding="utf-8"))


def list_scales():
    for f in sorted(DATA.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        print(f"{d['code']:10} {d['name']}｜{d['domain']}｜{len(d['questions'])}题")


def _sum(scale, choices):
    total = 0
    for q in scale["questions"]:
        idx = choices.get(str(q["id"]))
        if idx is None:
            continue
        total += q["score"][idx]
    return total


def score_answers(code: str, choices: dict) -> dict:
    scale = load_scale(code)
    mode = scale["scoring"]["mode"]
    parts = {}

    if mode == "two_part":
        a = b = 0
        for q in scale["questions"]:
            idx = choices.get(str(q["id"]))
            if idx is None:
                continue
            val = q["score"][idx]
            if q["id"] <= 9:
                a += val
            else:
                b += val
        parts["A_注意力"] = a
        parts["B_多动冲动"] = b
        result_idx = _asrs_band(a, b)
        total = a + b
    else:
        total = _sum(scale, choices)
        if mode == "mean":
            divisor = scale["scoring"].get("divisor") or len(scale["questions"])
            value = round(total / divisor, 2)
            parts["均分(0-4)"] = value
            result_idx = _mean_band(value)
        else:
            parts["总分"] = total
            result_idx = _sum_band(code, total)

    result = scale["results"][result_idx] if 0 <= result_idx < len(scale["results"]) else None
    answered = sum(1 for q in scale["questions"] if str(q["id"]) in choices)

    triggered_flags = []
    for f in scale.get("flags", []):
        q = next((x for x in scale["questions"] if x["id"] == f["question_id"]), None)
        idx = choices.get(str(f["question_id"]))
        if q and idx is not None and q["score"][idx] >= f["min_value"]:
            triggered_flags.append(f["message"])

    return {
        "code": code,
        "name": scale["name"],
        "domain": scale["domain"],
        "answered": answered,
        "total_questions": len(scale["questions"]),
        "parts": parts,
        "result": result,
        "flags": triggered_flags,
        "disclaimer": DISCLAIMER,
    }


def _asrs_band(a: int, b: int) -> int:
    # 复刻前端 9 宫格：行=A(注意力)，列=B(多动/冲动)；阈值 16 / 23
    if a <= 16:
        if b <= 16: return 0
        if b <= 23: return 3
        return 4
    elif a <= 23:
        if b <= 16: return 1
        if b <= 23: return 5
        return 7
    else:
        if b <= 16: return 2
        if b <= 23: return 8
        return 6


def _mean_band(v: float) -> int:
    # BSL-23 均分阈值
    if v < 0.3: return 0
    if v < 1.1: return 1
    if v < 1.5: return 2
    if v < 1.9: return 3
    if v < 2.7: return 4
    if v < 3.5: return 5
    return 6


def _sum_band(code: str, total: int) -> int:
    if code == "aq_a":
        if total <= 21: return 0
        if total <= 25: return 1
        if total <= 31: return 2
        return 3
    if code == "aq_c":
        return 0 if total < 76 else 1
    if code == "oaq_g2":
        if total <= 94: return 0
        if total <= 112: return 1
        return 2
    if code == "eq60":
        return 0 if total <= 30 else 1
    if code == "phq9":
        if total <= 4: return 0
        if total <= 9: return 1
        if total <= 14: return 2
        if total <= 19: return 3
        return 4
    if code == "gad7":
        if total <= 4: return 0
        if total <= 9: return 1
        if total <= 14: return 2
        return 3
    if code == "hcl32":
        return 0 if total < 14 else 1
    if code == "isi":
        if total <= 7: return 0
        if total <= 14: return 1
        if total <= 21: return 2
        return 3
    return 0


def interactive(code: str):
    scale = load_scale(code)
    print(f"\n■ {scale['name']}（{scale['name_en']}）")
    print(f"  领域：{scale['domain']}｜共 {len(scale['questions'])} 题")
    print(f"  说明：{scale['note']}")
    print(f"  作答方式：输入选项序号 1-{len(scale['options'])}；随时输 q 中止。\n")
    choices = {}
    opts = scale["options"]
    for q in scale["questions"]:
        print(f"第 {q['id']}/{len(scale['questions'])} 题：{q['text']}")
        for i, o in enumerate(opts):
            print(f"  {i+1}. {o}")
        while True:
            raw = input("你的选择：").strip()
            if raw.lower() == "q":
                print("已中止，未出分。")
                return
            if raw.isdigit() and 1 <= int(raw) <= len(opts):
                choices[str(q["id"])] = int(raw) - 1
                break
            print("  无效输入，请重新选择。")
    report(score_answers(code, choices))


def report(r: dict):
    print("\n———————— 评估结果 ————————")
    print(f"量表：{r['name']}（{r['code']}）")
    print(f"作答：{r['answered']}/{r['total_questions']} 题")
    for k, v in r["parts"].items():
        print(f"{k}：{v}")
    if r["result"]:
        label = r["result"]["label"]
        if r["result"].get("level"):
            label = f"{r['result']['level']}｜{label}"
        print(f"判定：{label}")
    for msg in r.get("flags", []):
        print(f"🚩 提示：{msg}")
    print("——————————————————————————")
    print("⚠ " + r["disclaimer"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code", nargs="?")
    ap.add_argument("--answers", help="JSON：{题号: 选项序号(0起)}")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list or not args.code or args.code == "list":
        list_scales()
        return
    if args.answers:
        choices = json.loads(args.answers)
        report(score_answers(args.code, choices))
    else:
        interactive(args.code)


if __name__ == "__main__":
    main()
