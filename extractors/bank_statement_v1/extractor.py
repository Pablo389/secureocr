from __future__ import annotations

import re
from typing import Any, Iterable

from pydantic import BaseModel

from extractors.base import BaseExtractor
from extractors.bank_statement_v1.models import (
    BankStatementV1,
    ExtractedField,
    Evidence,
    StatementInfo,
    AccountInfo,
    HolderInfo,
    SummaryInfo,
    Transaction,
    SourceInfo,
)
from extractors.bank_statement_v1 import rules


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip()).upper()


def _make_field(value: Any | None, conf: float | None, evidence: list[Evidence]) -> ExtractedField:
    status = "extracted" if value is not None else "missing"
    return ExtractedField(
        value=value,
        confidence=conf,
        status=status,
        evidence=evidence,
    )


def _find_lines(ocr_layout: dict) -> list[dict]:
    lines: list[dict] = []
    for page in ocr_layout.get("pages", []):
        for line in page.get("lines", []):
            lines.append({**line, "page": page.get("page")})
    return lines


def _line_right_of(lines: list[dict], anchor: dict, pattern: re.Pattern[str]) -> dict | None:
    bbox = anchor["bbox"]
    if len(bbox) == 8:
        ax1, ay1, ax2, ay2 = bbox[0], bbox[1], bbox[4], bbox[5]
    else:
        ax1, ay1, ax2, ay2 = bbox
    best = None
    for line in lines:
        if line.get("page") != anchor.get("page"):
            continue
        lb = line["bbox"]
        if len(lb) == 8:
            bx1, by1, bx2, by2 = lb[0], lb[1], lb[4], lb[5]
        else:
            bx1, by1, bx2, by2 = lb
        same_row = abs((ay1 + ay2) / 2 - (by1 + by2) / 2) < 20
        if not same_row or bx1 <= ax2:
            continue
        if pattern.search(line["text"]):
            if best is None or bx1 < best["bbox"][0]:
                best = line
    return best


def _parse_amount(text: str) -> float | None:
    m = rules.AMOUNT.search(text)
    if not m:
        return None
    return float(m.group(0).replace(",", ""))


def _extract_scalar(lines: list[dict], key_re: re.Pattern[str], value_re: re.Pattern[str]) -> tuple[str | None, dict | None]:
    for line in lines:
        if key_re.search(_norm(line["text"])):
            right = _line_right_of(lines, line, value_re)
            if right:
                return right["text"], right
    for line in lines:
        m = value_re.search(line["text"])
        if m and key_re.search(_norm(line["text"])):
            return m.group(0), line
    return None, None


def _extract_period(lines: list[dict]) -> tuple[str | None, str | None, dict | None]:
    for line in lines:
        m = rules.KEY_PERIOD.search(_norm(line["text"]))
        if m:
            return m.group(1), m.group(2), line
    return None, None, None


def _extract_name(lines: list[dict]) -> tuple[str | None, dict | None]:
    for line in lines:
        txt = _norm(line["text"])
        if "NOMBRE DEL RECEPTOR" in txt and ":" in line["text"]:
            return line["text"].split(":", 1)[1].strip(), line
    for line in lines:
        txt = _norm(line["text"])
        if txt.isupper() and len(txt) > 10 and "BBVA" not in txt and "ESTADO DE CUENTA" not in txt:
            return line["text"].strip(), line
    return None, None


def _extract_transactions(lines: list[dict]) -> list[Transaction]:
    tx: list[Transaction] = []
    for line in lines:
        if rules.DATE_DDMMM.search(line["text"]):
            page = line["page"]
            y_center = (line["bbox"][1] + line["bbox"][3]) / 2
            row_lines = [
                l for l in lines
                if l["page"] == page and abs(((l["bbox"][1] + l["bbox"][3]) / 2) - y_center) < 12
            ]
            text_concat = " ".join([l["text"] for l in row_lines])
            amounts = [(_parse_amount(l["text"]), l) for l in row_lines]
            amounts = [(a, l) for a, l in amounts if a is not None]
            if not amounts:
                continue
            amount_val, amount_line = amounts[0]
            balance_val, balance_line = amounts[-1]
            desc_line = max(row_lines, key=lambda x: x["bbox"][2] - x["bbox"][0])
            tx.append(
                Transaction(
                    row_id=f"p{page}_y{int(y_center)}",
                    operation_date=_make_field(line["text"], line["conf"], [Evidence(page=page, bbox=line["bbox"], text=line["text"])]),
                    posting_date=_make_field(line["text"], line["conf"], [Evidence(page=page, bbox=line["bbox"], text=line["text"])]),
                    description=_make_field(desc_line["text"], desc_line["conf"], [Evidence(page=page, bbox=desc_line["bbox"], text=desc_line["text"])]),
                    reference=_make_field(None, None, []),
                    amount=_make_field(amount_val, amount_line["conf"], [Evidence(page=page, bbox=amount_line["bbox"], text=amount_line["text"])]),
                    currency=_make_field(None, None, []),
                    balance_after=_make_field(balance_val, balance_line["conf"], [Evidence(page=page, bbox=balance_line["bbox"], text=balance_line["text"])]),
                    type=_make_field("credit" if "RECIBIDO" in _norm(text_concat) else "debit", 0.5, []),
                    raw_row_text=text_concat,
                )
            )
    return tx


class BankStatementExtractor(BaseExtractor):
    def extract(self, *, document_id: str, ocr_layout: dict) -> BaseModel:
        lines = _find_lines(ocr_layout)

        period_start, period_end, period_line = _extract_period(lines)
        period_ev = [Evidence(page=period_line["page"], bbox=period_line["bbox"], text=period_line["text"])] if period_line else []

        cut_date, cut_line = _extract_scalar(lines, rules.KEY_CUT_DATE, rules.DATE_DDMMYYYY)
        cut_ev = [Evidence(page=cut_line["page"], bbox=cut_line["bbox"], text=cut_line["text"])] if cut_line else []

        account_number, acc_line = _extract_scalar(lines, rules.KEY_ACCOUNT, rules.ACCOUNT_NUMBER)
        acc_ev = [Evidence(page=acc_line["page"], bbox=acc_line["bbox"], text=acc_line["text"])] if acc_line else []

        client_id, client_line = _extract_scalar(lines, rules.KEY_CLIENT, rules.CLIENT_ID)
        client_ev = [Evidence(page=client_line["page"], bbox=client_line["bbox"], text=client_line["text"])] if client_line else []

        clabe, clabe_line = _extract_scalar(lines, rules.KEY_CLABE, rules.CLABE)
        clabe_ev = [Evidence(page=clabe_line["page"], bbox=clabe_line["bbox"], text=clabe_line["text"])] if clabe_line else []

        rfc, rfc_line = _extract_scalar(lines, rules.KEY_RFC, rules.RFC)
        rfc_ev = [Evidence(page=rfc_line["page"], bbox=rfc_line["bbox"], text=rfc_line["text"])] if rfc_line else []

        name, name_line = _extract_name(lines)
        name_ev = [Evidence(page=name_line["page"], bbox=name_line["bbox"], text=name_line["text"])] if name_line else []

        opening_balance, ob_line = _extract_scalar(lines, rules.KEY_BALANCE_OPEN, rules.AMOUNT)
        closing_balance, cb_line = _extract_scalar(lines, rules.KEY_BALANCE_CLOSE, rules.AMOUNT)
        avg_balance, ab_line = _extract_scalar(lines, rules.KEY_AVG_BALANCE, rules.AMOUNT)

        currency = "MXN" if any(rules.KEY_CURRENCY.search(_norm(l["text"])) for l in lines) else None

        statement = StatementInfo(
            period_start=_make_field(period_start, period_line["conf"] if period_line else None, period_ev),
            period_end=_make_field(period_end, period_line["conf"] if period_line else None, period_ev),
            cut_date=_make_field(cut_date, cut_line["conf"] if cut_line else None, cut_ev),
            currency=_make_field(currency, 0.9 if currency else None, []),
            product_name=_make_field(None, None, []),
        )

        account = AccountInfo(
            bank_name=_make_field("BBVA", 0.8, []),
            account_number=_make_field(account_number, acc_line["conf"] if acc_line else None, acc_ev),
            clabe=_make_field(clabe, clabe_line["conf"] if clabe_line else None, clabe_ev),
            client_id=_make_field(client_id, client_line["conf"] if client_line else None, client_ev),
        )

        holder = HolderInfo(
            name=_make_field(name, name_line["conf"] if name_line else None, name_ev),
            rfc=_make_field(rfc, rfc_line["conf"] if rfc_line else None, rfc_ev),
            address_raw=_make_field(None, None, []),
        )

        summary = SummaryInfo(
            opening_balance=_make_field(_parse_amount(opening_balance or ""), ob_line["conf"] if ob_line else None, []),
            closing_balance=_make_field(_parse_amount(closing_balance or ""), cb_line["conf"] if cb_line else None, []),
            total_credits_amount=_make_field(None, None, []),
            total_debits_amount=_make_field(None, None, []),
            count_credits=_make_field(None, None, []),
            count_debits=_make_field(None, None, []),
            average_balance=_make_field(_parse_amount(avg_balance or ""), ab_line["conf"] if ab_line else None, []),
        )

        transactions = _extract_transactions(lines)

        return BankStatementV1(
            document_id=document_id,
            pipeline_version="v1",
            source=SourceInfo(),
            statement=statement,
            account=account,
            holder=holder,
            summary=summary,
            transactions=transactions,
        )
