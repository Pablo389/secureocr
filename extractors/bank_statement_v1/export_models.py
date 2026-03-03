from __future__ import annotations

from typing import Generic, List, Literal, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")

FieldStatus = Literal["extracted", "missing", "ambiguous"]


class ExportField(BaseModel, Generic[T]):
    value: Optional[T] = None
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    status: FieldStatus = "missing"


class ExportStatementInfo(BaseModel):
    period_start: ExportField[str]
    period_end: ExportField[str]
    cut_date: ExportField[str]
    currency: ExportField[str]
    product_name: ExportField[str]


class ExportAccountInfo(BaseModel):
    bank_name: ExportField[str]
    account_number: ExportField[str]
    clabe: ExportField[str]
    client_id: ExportField[str]


class ExportHolderInfo(BaseModel):
    name: ExportField[str]
    rfc: ExportField[str]
    address_raw: ExportField[str]


class ExportSummaryInfo(BaseModel):
    opening_balance: ExportField[float]
    closing_balance: ExportField[float]
    total_credits_amount: ExportField[float]
    total_debits_amount: ExportField[float]
    count_credits: ExportField[int]
    count_debits: ExportField[int]
    average_balance: ExportField[float]


class ExportTransaction(BaseModel):
    row_id: str
    operation_date: ExportField[str]
    posting_date: ExportField[str]
    description: ExportField[str]
    reference: ExportField[str]
    amount: ExportField[float]
    currency: ExportField[str]
    balance_after: ExportField[float]
    type: ExportField[Literal["credit", "debit"]]


class ExportAuditSummary(BaseModel):
    needs_review: bool
    errors_count: int
    warnings_count: int
    low_confidence_fields_count: int


class BankStatementExportV1(BaseModel):
    document_id: str
    document_type: Literal["bank_statement"] = "bank_statement"
    schema_id: str = "bank_statement.export.v1"
    pipeline_version: str
    audit_summary: ExportAuditSummary
    statement: ExportStatementInfo
    account: ExportAccountInfo
    holder: ExportHolderInfo
    summary: ExportSummaryInfo
    transactions: List[ExportTransaction]
