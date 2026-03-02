from __future__ import annotations

from typing import Any, Generic, List, Literal, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")

FieldStatus = Literal["extracted", "missing", "ambiguous"]

class Evidence(BaseModel):
    page: int
    bbox: Optional[List[float]] = None  # [x1,y1,x2,y2] normalized
    text: Optional[str] = None

class Candidate(BaseModel, Generic[T]):
    value: T
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: List[Evidence] = Field(default_factory=list)

class ExtractedField(BaseModel, Generic[T]):
    value: Optional[T] = None
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    status: FieldStatus = "missing"
    evidence: List[Evidence] = Field(default_factory=list)
    candidates: List[Candidate[T]] = Field(default_factory=list)
    reason: Optional[str] = None

class SourceInfo(BaseModel):
    file_name: Optional[str] = None
    mime_type: Optional[str] = None
    page_count: Optional[int] = None

class StatementInfo(BaseModel):
    period_start: ExtractedField[str]
    period_end: ExtractedField[str]
    cut_date: ExtractedField[str]
    currency: ExtractedField[str]
    product_name: ExtractedField[str]

class AccountInfo(BaseModel):
    bank_name: ExtractedField[str]
    account_number: ExtractedField[str]
    clabe: ExtractedField[str]
    client_id: ExtractedField[str]

class HolderInfo(BaseModel):
    name: ExtractedField[str]
    rfc: ExtractedField[str]
    address_raw: ExtractedField[str]

class SummaryInfo(BaseModel):
    opening_balance: ExtractedField[float]
    closing_balance: ExtractedField[float]

    total_credits_amount: ExtractedField[float]
    total_debits_amount: ExtractedField[float]
    count_credits: ExtractedField[int]
    count_debits: ExtractedField[int]

    average_balance: ExtractedField[float]

class Transaction(BaseModel):
    row_id: str  # e.g. "p2_r1"
    operation_date: ExtractedField[str]
    posting_date: ExtractedField[str]

    description: ExtractedField[str]
    reference: ExtractedField[str]

    amount: ExtractedField[float]          # signed (+ credit / - debit)
    currency: ExtractedField[str]          # can be inherited from statement.currency
    balance_after: ExtractedField[float]

    type: ExtractedField[Literal["credit", "debit"]]
    raw_row_text: Optional[str] = None

class ValidationCheck(BaseModel):
    rule: str
    status: Literal["pass", "fail", "warn"]
    computed: Optional[float] = None
    expected: Optional[float] = None
    tolerance: Optional[float] = None
    details: Optional[dict[str, Any]] = None

class ValidationInfo(BaseModel):
    checks: List[ValidationCheck] = Field(default_factory=list)
    warnings: List[dict[str, Any]] = Field(default_factory=list)

class ReviewInfo(BaseModel):
    needs_review: bool = False
    reasons: List[dict[str, Any]] = Field(default_factory=list)
    suggested_fields_to_confirm: List[str] = Field(default_factory=list)

class AuditInfo(BaseModel):
    extracted_by: str = "ocr+layout"
    reviewed_by_human: bool = False
    pipeline_version: Optional[str] = None

class BankStatementV1(BaseModel):
    document_id: str
    document_type: Literal["bank_statement"] = "bank_statement"
    schema_version: str = "bank_statement.v1"
    pipeline_version: str

    source: SourceInfo

    statement: StatementInfo
    account: AccountInfo
    holder: HolderInfo
    summary: SummaryInfo
    transactions: List[Transaction]

    validation: ValidationInfo = Field(default_factory=ValidationInfo)
    review: ReviewInfo = Field(default_factory=ReviewInfo)
    audit: AuditInfo = Field(default_factory=AuditInfo)