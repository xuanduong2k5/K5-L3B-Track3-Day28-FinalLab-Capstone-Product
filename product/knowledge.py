"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    try:
        from datetime import date
        target = date.fromisoformat(day)
    except (TypeError, ValueError):
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không hợp lệ"}
    active = []
    for p in policies:
        if p.get("source") != "policy_db": continue
        try:
            start = date.fromisoformat(p["valid_from"])
            end = date.fromisoformat(p["valid_to"]) if p.get("valid_to") else None
        except (KeyError, TypeError, ValueError): continue
        if start <= target and (end is None or target <= end): active.append(p)
    if active:
        return {**max(active, key=lambda p: p["valid_from"]), "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
