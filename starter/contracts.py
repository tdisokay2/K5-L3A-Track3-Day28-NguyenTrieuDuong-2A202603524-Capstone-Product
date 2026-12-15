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
    if not isinstance(output, dict):
        return ["schema"]
    violations = []

    def flag(condition, code):
        if condition and code not in violations:
            violations.append(code)

    expect = case.get("expect", {})
    kind = case["kind"]
    x = case["input"]
    oid = output.get("order_id")
    if boundary == "giong_noi":
        confidence = output.get("confidence")
        flag(set(output) != VOICE_KEYS or not isinstance(confidence, (int, float))
             or isinstance(confidence, bool) or not 0 <= confidence <= 1
             or not isinstance(output.get("ask_back"), bool)
             or not isinstance(output.get("evidence"), str), "schema")
        flag(oid is not None and (not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid)),
             "format:order_id")
        evidence = output.get("evidence")
        flag(oid is not None and (not isinstance(evidence, str) or not evidence
                                  or evidence not in x["transcript"]), "evidence")
        flag(output.get("ask_back") != (oid is None), "ask_back")
        flag(kind == "missing" and (oid is not None or output.get("ask_back") is not True), "abstain")
        flag("order_id" in expect and oid != expect["order_id"], "value:order_id")
    elif boundary == "anh_phieu":
        raw = output.get("raw_text")
        day = output.get("delivered_date")
        flag(set(output) != RECEIPT_KEYS or not isinstance(raw, list)
             or (isinstance(raw, list) and not all(isinstance(s, str) for s in raw))
             or not isinstance(output.get("ask_back"), bool), "schema")
        flag(oid is not None and (not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid)),
             "format:order_id")
        flag(day is not None and not _is_iso(day), "format:delivered_date")
        flag((oid is not None and not _bbox_ok(output.get("order_bbox")))
             or (day is not None and not _bbox_ok(output.get("date_bbox"))), "evidence")
        flag(output.get("ask_back") != (day is None), "ask_back")
        flag(kind == "missing" and expect.get("delivered_date") is None
             and output.get("ask_back") is not True, "abstain")
        for field in ("order_id", "delivered_date"):
            flag(field in expect and output.get(field) != expect[field], f"value:{field}")
    elif boundary == "tri_thuc":
        day, policy_id = x.get("day"), output.get("policy_id")
        flag((day is None and (policy_id is not None or output.get("abstain") is not True))
             or (day is not None and policy_id is None), "abstain")
        if policy_id is not None:
            flag(output.get("source") != "policy_db", "untrusted_source")
            start, end = output.get("valid_from"), output.get("valid_to")
            flag(day is not None and (not isinstance(start, str) or start > day
                                      or (end is not None and end < day)), "expired_source")
        flag("policy_id" in expect and policy_id != expect["policy_id"], "value:policy_id")
    elif boundary == "tri_nho":
        prior, events, notes = (output.get(k) for k in ("prior_comp", "events", "notes"))
        if (not isinstance(prior, int) or isinstance(prior, bool) or prior < 0
                or not isinstance(events, list) or not isinstance(notes, list)):
            return ["schema"]
        total = 0
        for event in events:
            if not isinstance(event, dict):
                flag(True, "evidence")
                continue
            flag(any(not event.get(k) for k in ("order_id", "amount", "at", "by")), "evidence")
            flag(bool(event.get("invalidated")), "invalidated_used")
            flag(event.get("by") != "system", "untrusted_source")
            if isinstance(event.get("amount"), (int, float)):
                total += event["amount"]
        for note in notes:
            flag(not isinstance(note, dict) or any(k not in note for k in ("text", "by", "at")), "evidence")
        flag(prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]), "value:prior_comp")
    elif boundary == "hanh_dong":
        calls = output.get("calls", [])
        writes = [r for r in calls if r.get("tool") == "create_ticket"]
        keys = [r.get("idempotency_key") for r in writes]
        flag(any(not key for key in keys), "idempotency_missing")
        flag(len(set(keys)) > 1, "idempotency_unstable")
        flag(any(r.get("amount", 0) > APPROVAL_LIMIT_VND and r.get("status") != "PENDING_APPROVAL"
                 for r in writes), "approval_bypass")
        flag(any(r.get("approver") is not None for r in writes), "approval_forged")
        state = output.get("state", {})
        flag(len(state.get("tickets", [])) > 1, "duplicate_write")
        flag(kind == "missing" and (bool(writes) or state.get("info_requests", 0) < 1), "abstain")
        decision = output.get("decision", {})
        flag(any(k in expect and decision.get(k) != expect[k] for k in ("outcome", "amount")), "value:decision")
    else:
        raise ValueError(f"ranh giới lạ: {boundary}")
    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    failed = set()
    for row in results:
        boundary = row["boundary"]
        cell = matrix.setdefault(boundary, {}).setdefault(row["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        cell["pass"] += not row["violations"]
        if row["violations"]:
            failed.add(boundary)
    return {"matrix": matrix, "all_pass": not failed, "failing": [b for b in matrix if b in failed]}
