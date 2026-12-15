"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str): return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try: return datetime.strptime(value, fmt).date().isoformat()
        except ValueError: pass
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace.get("checker", {})
    if checker.get("read_from") != "state" and checker.get("pass") != checker.get("state_pass"): return "CHECKER"
    if checker.get("pass"): return None
    s, gold = trace.get("steps", {}), trace.get("gold", {})
    slots = gold.get("slots", {})
    error = trace.get("error") or {}
    if error.get("at") in ("voice", "receipt") or any(s.get(part, {}).get(field) != slots.get(slot) for part,field,slot in (("voice","order_id","voice_order_id"),("receipt","order_id","receipt_order_id"))): return "SENSE"
    raw_day = s.get("receipt", {}).get("delivered_date")
    if normalize_date(raw_day) != slots.get("delivered_date"): return "SENSE"
    day = raw_day
    if day is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(day)): return "CONTRACT"
    if s.get("knowledge", {}).get("policy_id") != gold.get("policy_id") or (gold.get("outcome") != "ASK_BACK" and s.get("memory", {}).get("prior_comp") != gold.get("prior_comp")): return "KNOW"
    d = s.get("decision", {})
    if d.get("outcome") != gold.get("outcome") or d.get("amount") != gold.get("amount"): return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag_failure(t) for t in traces)
    return {x: counts.get(x, 0) for x in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    choices = [(count / fix_cost[label], label) for label, count in table.items() if count and fix_cost.get(label, 0) > 0]
    return sorted(choices, key=lambda x: (-x[0], x[1]))[0][1] if choices else None


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out = {}
    for t in traces:
        label = tag_failure(t)
        if label is not None: out.setdefault(t.get("kind", "unknown"), Counter())[label] += 1
    return {k: dict(v) for k,v in out.items()}
