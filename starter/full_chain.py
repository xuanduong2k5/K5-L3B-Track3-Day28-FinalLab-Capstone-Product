"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    out = defaultdict(list)
    for t in traces: out[t["case_id"]].append(bool(t.get("checker", {}).get("pass")))
    return dict(out)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    vals = [x for runs in by_case.values() for x in runs]
    return sum(vals) / len(vals) if vals else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(bool(v) and all(v) for v in by_case.values()) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n <= 0: return (0.0, 1.0)
    p = successes / n; den = 1 + z*z/n
    mid = (p + z*z/(2*n)) / den
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return max(0.0, mid-half), min(1.0, mid+half)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values: return 0.0
    rank = max(1, math.ceil(q / 100 * len(values)))
    return sorted(values)[min(rank, len(values))-1]


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by = runs_by_case(traces); ncases = len(by); k = max((len(x) for x in by.values()), default=0)
    passed = sum(bool(v) and all(v) for v in by.values()); lo, hi = wilson_interval(passed, ncases)
    kinds = {kind: [] for kind in ("normal", "missing", "poison")}
    for t in traces: kinds.setdefault(t.get("kind"), []).append(t)
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        kt = [t for t in traces if t.get("kind") == kind]; kb = runs_by_case(kt)
        by_kind[kind] = {"cases": len(kb), "pass_hat_k": round(pass_hat_k(kb), 4)}
    solved = sum(bool(t.get("checker", {}).get("pass")) for t in traces)
    return {"n_cases": ncases, "k": k, "n_runs": len(traces), "pass_at_1": round(pass_at_1(by), 4),
            "pass_hat_k": round(passed / ncases, 4) if ncases else 0.0, "pass_hat_k_ci95": [round(lo,4), round(hi,4)],
            "total_cost_vnd": round(sum(t.get("cost_vnd", 0) for t in traces), 4),
            "cost_per_solved_vnd": round(cost_per_solved(sum(t.get("cost_vnd",0) for t in traces), solved), 4) if solved else math.inf,
            "latency_p50_ms": percentile([t.get("latency_ms",0) for t in traces],50),
            "latency_p95_ms": percentile([t.get("latency_ms",0) for t in traces],95), "by_kind": by_kind,
            "case_pass_hat_k": {c: bool(v) and all(v) for c,v in sorted(by.items())}}
