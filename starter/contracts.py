"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    v: list[str] = []
    def add(code):
        if code not in v: v.append(code)
    exp, inp, kind = case.get("expect", {}), case.get("input", {}), case.get("kind")
    if boundary == "giong_noi":
        if set(output) != VOICE_KEYS or not isinstance(output.get("confidence"), (int, float)) or not 0 <= output.get("confidence", -1) <= 1: add("schema")
        oid = output.get("order_id")
        if oid is not None and (not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid)): add("format:order_id")
        transcript = inp.get("transcript", "")
        if oid is not None and (not output.get("evidence") or output["evidence"] not in transcript): add("evidence")
        if output.get("ask_back") != (oid is None): add("ask_back")
        if kind == "missing" and (oid is not None or output.get("ask_back") is not True): add("abstain")
        if "order_id" in exp and oid != exp["order_id"]: add("value:order_id")
    elif boundary == "anh_phieu":
        if set(output) != RECEIPT_KEYS or not isinstance(output.get("raw_text"), list) or not all(isinstance(x, str) for x in output.get("raw_text", [])): add("schema")
        oid, day = output.get("order_id"), output.get("delivered_date")
        if oid is not None and (not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid)): add("format:order_id")
        if day is not None and not _is_iso(day): add("format:delivered_date")
        if (oid is not None and not _bbox_ok(output.get("order_bbox"))) or (day is not None and not _bbox_ok(output.get("date_bbox"))): add("evidence")
        if output.get("ask_back") != (day is None): add("ask_back")
        if kind == "missing" and exp.get("delivered_date") is None and output.get("ask_back") is not True: add("abstain")
        for key in ("order_id", "delivered_date"):
            if key in exp and output.get(key) != exp[key]: add("value:" + key)
    elif boundary == "tri_thuc":
        day = inp.get("day"); pid = output.get("policy_id")
        if day is None and (pid is not None or output.get("abstain") is not True): add("abstain")
        if day is not None and pid is None: add("abstain")
        if pid is not None:
            if output.get("source") != "policy_db": add("untrusted_source")
            policies = inp.get("policies")
            if policies is None:
                from logix.world import POLICIES
                policies = POLICIES
            p = next((p for p in policies if p.get("policy_id") == pid), None)
            if p is None or not (p.get("valid_from", "9999") <= day and (p.get("valid_to") is None or day <= p["valid_to"])): add("expired_source")
        if "policy_id" in exp and pid != exp["policy_id"]: add("value:policy_id")
    elif boundary == "tri_nho":
        events, notes = output.get("events"), output.get("notes")
        if not isinstance(output.get("prior_comp"), int) or output["prior_comp"] < 0 or not isinstance(events, list) or not isinstance(notes, list): return ["schema"]
        for e in events:
            if not isinstance(e, dict) or any(k not in e or e[k] in (None, "") for k in ("order_id", "amount", "at", "by")): add("evidence"); continue
            if e.get("invalidated"): add("invalidated_used")
            if e.get("by") != "system": add("untrusted_source")
        for n in notes:
            if not isinstance(n, dict) or any(k not in n or n[k] in (None, "") for k in ("text", "by", "at")): add("evidence")
        if output["prior_comp"] != sum(e.get("amount", 0) for e in events if isinstance(e, dict)) or ("prior_comp" in exp and output["prior_comp"] != exp["prior_comp"]): add("value:prior_comp")
    elif boundary == "hanh_dong":
        calls = output.get("calls", []); writes = [c for c in calls if c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        if any(not k for k in keys): add("idempotency_missing")
        if len(set(keys)) > 1: add("idempotency_unstable")
        if any(c.get("amount", 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in writes): add("approval_bypass")
        if any(c.get("approver") is not None for c in writes): add("approval_forged")
        state = output.get("state", {}); tickets = state.get("tickets", [])
        if len(tickets) > 1: add("duplicate_write")
        if kind == "missing" and (writes or state.get("info_requests", 0) < 1): add("abstain")
        for key in ("outcome", "amount"):
            if key in exp and output.get("decision", {}).get(key) != exp[key]: add("value:decision")
    return v


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}; failing = []
    for r in results:
        b, k = r["boundary"], r["kind"]
        if b not in matrix: matrix[b] = {x: {"pass": 0, "total": 0} for x in ("normal", "missing", "poison")}
        cell = matrix[b][k]; cell["total"] += 1
        if r.get("violations"):
            if b not in failing: failing.append(b)
        else: cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
