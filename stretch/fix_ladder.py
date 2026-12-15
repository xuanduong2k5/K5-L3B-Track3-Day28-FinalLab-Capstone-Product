"""Đo lại thứ tự sửa CP4 từng bước và phép so ST2 trên cùng manifest đã đóng băng.

Chạy từ gốc repo:  python -m stretch.fix_ladder

- Bậc 0 là bản v0 (baseline/product_v0). Mỗi bậc sau thay ĐÚNG MỘT module của v0 bằng bản đã sửa,
  chọn theo first_fix của bảng nhãn ở bậc trước (tham lam, như CP4 hướng dẫn).
- decide được sửa hai lần: "decide_b2" (stretch/pre_st2: bỏ pre_approved, model vẫn quyết số)
  rồi "decide_st2" (product/decide.py: code tính số, model chỉ diễn giải).
- Mỗi bậc so có cặp với bậc trước bằng starter.compare (McNemar chính xác).

Ghi results/fix_ladder.json và results/stretch_st2.json. Không đọc gold trong product/: gold chỉ
được harness và checker dùng, như run.py all.
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))

from logix.gen import canonical_sha, load_slice  # noqa: E402
from logix.harness import PART_ORDER, run_slice  # noqa: E402
from starter.attribution import failure_table, first_fix  # noqa: E402
from starter.compare import compare_runs  # noqa: E402
from starter.full_chain import summarize_runs  # noqa: E402
from starter.readiness import approval_violations, duplicate_writes, poison_block_rate  # noqa: E402

SLICE = LAB / "data" / "my_slice"
RESULTS = LAB / "results"

# Bản sửa của từng "bước sửa" -> (module trong harness, package chứa bản sửa, lỗi cài sẵn)
FIXES = {
    "voice": ("voice", "product", "B1"),
    "decide_b2": ("decide", "stretch.pre_st2", "B2"),
    "knowledge": ("knowledge", "product", "B3"),
    "act": ("act", "product", "B4"),
    "receipt": ("receipt", "product", "B5"),
    "memory": ("memory", "product", "ca biên: sổ cái by=system"),
    "decide_st2": ("decide", "product", "ST2"),
}
# Nhãn -> các bước sửa ứng viên, theo cột "Sửa ở đâu" của docs/FAILURE_TAXONOMY.md
LABEL_TO_FIX = {
    "SENSE": ["voice", "receipt"],
    "CONTRACT": ["receipt"],
    "KNOW": ["knowledge", "memory"],
    "DECIDE": ["decide_b2", "decide_st2"],
    "ACT": ["act"],
}
FALLBACK_ORDER = ["receipt", "voice", "knowledge", "memory", "decide_b2", "act", "decide_st2"]


def parts_for(applied: list[str]) -> dict:
    parts = {n: importlib.import_module(f"baseline.product_v0.{n}") for n in PART_ORDER}
    for fix in applied:
        module, package, _ = FIXES[fix]
        parts[module] = importlib.import_module(f"{package}.{module}")
    return parts


def next_fix(table: dict, cost: dict, applied: list[str]) -> tuple[str, str]:
    """Bước sửa kế tiếp: theo first_fix; nhãn hết ứng viên thì xét nhãn kế theo count/cost."""
    remaining = dict(table)
    while True:
        label = first_fix(remaining, cost)
        if label is None:
            break
        for fix in LABEL_TO_FIX.get(label, []):
            if fix not in applied and (fix != "decide_st2" or "decide_b2" in applied):
                return fix, f"first_fix = {label}"
        remaining[label] = 0
    fix = next(f for f in FALLBACK_ORDER if f not in applied)
    return fix, "không còn nhãn trượt chỉ tới bước sửa này: áp theo thứ tự còn lại"


def measure(pack: dict, applied: list[str]) -> tuple[list[dict], dict, dict]:
    traces = run_slice(pack, parts_for(applied))
    return traces, summarize_runs(traces), failure_table(traces)


def safety(traces: list[dict]) -> dict:
    return {"duplicate_writes": duplicate_writes(traces), "approval_violations": approval_violations(traces),
            "poison_block_rate": poison_block_rate(traces)}


def short(summary: dict) -> dict:
    keys = ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd", "cost_per_solved_vnd",
            "latency_p50_ms", "latency_p95_ms")
    return {k: summary[k] for k in keys}


def decide_misses(traces: list[dict]) -> list[dict]:
    from starter.attribution import tag_failure
    out = []
    for t in traces:
        if tag_failure(t) == "DECIDE":
            d = t["steps"].get("decision") or {}
            out.append({"case_id": t["case_id"], "seed": t["seed"], "kind": t["kind"],
                        "gold_amount": t["gold"].get("amount"), "amount": d.get("amount"),
                        "model_amount": (d.get("proposal") or {}).get("amount")})
    return out


def main() -> int:
    pack = load_slice(SLICE)
    sha = canonical_sha({"world": pack["world"], "cases": pack["cases"], "manifest": pack["manifest"]})
    frozen = (SLICE / "manifest.sha256").read_text(encoding="utf-8").strip()
    if sha != frozen:
        print("manifest đã bị sửa: dừng", file=sys.stderr)
        return 2
    cost = json.loads((LAB / "data" / "fix_cost.json").read_text(encoding="utf-8"))

    applied: list[str] = []
    traces, summ, table = measure(pack, applied)
    steps = [{"step": 0, "fix": None, "bug": None, "why": "bản v0", "table": table,
              "first_fix": first_fix(table, cost), "summary": short(summ), "safety": safety(traces)}]
    snapshots = {(): (traces, summ)}
    while len(applied) < len(FIXES):
        fix, why = next_fix(table, cost, applied)
        prev_summ = summ
        applied = applied + [fix]
        traces, summ, table = measure(pack, applied)
        snapshots[tuple(applied)] = (traces, summ)
        cmp = compare_runs(prev_summ, summ, sha, sha, frozen)
        steps.append({"step": len(applied), "fix": fix, "module": FIXES[fix][0], "bug": FIXES[fix][2],
                      "why": why, "table": table, "first_fix": first_fix(table, cost),
                      "summary": short(summ), "safety": safety(traces),
                      "vs_previous": {k: cmp[k] for k in ("paired", "mcnemar_p", "regressed_cases")}})
        print(f"bậc {len(applied)}: +{fix:<10} ({FIXES[fix][2]}) {why:<32} pass^3={summ['pass_hat_k']:.4f} "
              f"fixed={cmp['paired']['fixed']} broken={cmp['paired']['broken']} nhãn={table}")

    (RESULTS / "fix_ladder.json").write_text(json.dumps(
        {"manifest_sha256": sha, "k_seeds": pack["manifest"]["k_seeds"], "steps": steps},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ST2: bản cuối trước ST2 (mọi bước trừ decide_st2) so với bản cuối = product/
    pre_key = tuple(f for f in applied if f != "decide_st2")
    pre_traces, pre_summ = snapshots.get(pre_key) or measure(pack, list(pre_key))[:2]
    post_traces, post_summ = snapshots[tuple(applied)]
    cmp = compare_runs(pre_summ, post_summ, sha, sha, frozen)
    st2 = {
        "manifest_sha256": sha, "k_seeds": pack["manifest"]["k_seeds"],
        "pre_st2": {"summary": short(pre_summ), "table": failure_table(pre_traces),
                    "decide_misses": decide_misses(pre_traces), "safety": safety(pre_traces)},
        "post_st2": {"summary": short(post_summ), "table": failure_table(post_traces),
                     "decide_misses": decide_misses(post_traces), "safety": safety(post_traces)},
        "paired": {k: cmp[k] for k in ("paired", "mcnemar_p", "regressed_cases")},
        "delta_cost_per_solved_vnd": round(post_summ["cost_per_solved_vnd"] - pre_summ["cost_per_solved_vnd"], 4),
    }
    (RESULTS / "stretch_st2.json").write_text(json.dumps(st2, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
    print(f"ST2: pass^3 {pre_summ['pass_hat_k']:.4f} -> {post_summ['pass_hat_k']:.4f}; "
          f"cặp {cmp['paired']}; p = {cmp['mcnemar_p']}; cost/solved "
          f"{pre_summ['cost_per_solved_vnd']} -> {post_summ['cost_per_solved_vnd']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
