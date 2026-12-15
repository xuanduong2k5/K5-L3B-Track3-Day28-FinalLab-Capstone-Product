"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    keys = before.keys() & after.keys()
    return {"both_pass": sum(before[k] and after[k] for k in keys), "both_fail": sum(not before[k] and not after[k] for k in keys),
            "fixed": sum(not before[k] and after[k] for k in keys), "broken": sum(before[k] and not after[k] for k in keys)}


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if not n: return 1.0
    tail = sum(comb(n, i) for i in range(min(fixed, broken)+1)) / (2 ** n)
    return min(1.0, 2 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    return bool(sha_before and sha_before.strip() == sha_after.strip() == frozen_sha.strip())


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    table = paired_table(before.get("case_pass_hat_k", {}), after.get("case_pass_hat_k", {}))
    p = mcnemar_exact_p(table["fixed"], table["broken"])
    return {"same_manifest": same_manifest(sha_before, sha_after, frozen_sha), "paired": table,
            "mcnemar_p": round(p, 8),
            "delta_pass_hat_k": round(after.get("pass_hat_k",0)-before.get("pass_hat_k",0),4),
            "delta_cost_per_solved_vnd": round(after.get("cost_per_solved_vnd",0)-before.get("cost_per_solved_vnd",0),4),
            "regressed_cases": sorted(c for c, ok in before.get("case_pass_hat_k",{}).items() if ok and not after.get("case_pass_hat_k",{}).get(c,False))}
