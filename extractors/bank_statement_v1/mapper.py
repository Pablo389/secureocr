from __future__ import annotations

from extractors.bank_statement_v1.models import BankStatementV1, ExtractedField
from extractors.bank_statement_v1.export_models import (
    BankStatementExportV1,
    ExportField,
    ExportStatementInfo,
    ExportAccountInfo,
    ExportHolderInfo,
    ExportSummaryInfo,
    ExportTransaction,
    ExportAuditSummary,
)


def _export_field(field: ExtractedField) -> ExportField:
    return ExportField(
        value=field.value,
        confidence=field.confidence,
        status=field.status,
    )


def to_export(model: BankStatementV1, report: dict) -> BankStatementExportV1:
    needs_review = bool(report.get("needs_review", False))
    errors_count = len(report.get("errors", []))
    warnings_count = len(report.get("warnings", []))

    low_conf_fields = [
        f for f in [
            model.account.account_number,
            model.statement.period_start,
            model.statement.period_end,
        ]
        if f.confidence is not None and f.confidence < 0.8
    ]

    return BankStatementExportV1(
        document_id=model.document_id,
        pipeline_version=model.pipeline_version,
        audit_summary=ExportAuditSummary(
            needs_review=needs_review,
            errors_count=errors_count,
            warnings_count=warnings_count,
            low_confidence_fields_count=len(low_conf_fields),
        ),
        statement=ExportStatementInfo(
            period_start=_export_field(model.statement.period_start),
            period_end=_export_field(model.statement.period_end),
            cut_date=_export_field(model.statement.cut_date),
            currency=_export_field(model.statement.currency),
            product_name=_export_field(model.statement.product_name),
        ),
        account=ExportAccountInfo(
            bank_name=_export_field(model.account.bank_name),
            account_number=_export_field(model.account.account_number),
            clabe=_export_field(model.account.clabe),
            client_id=_export_field(model.account.client_id),
        ),
        holder=ExportHolderInfo(
            name=_export_field(model.holder.name),
            rfc=_export_field(model.holder.rfc),
            address_raw=_export_field(model.holder.address_raw),
        ),
        summary=ExportSummaryInfo(
            opening_balance=_export_field(model.summary.opening_balance),
            closing_balance=_export_field(model.summary.closing_balance),
            total_credits_amount=_export_field(model.summary.total_credits_amount),
            total_debits_amount=_export_field(model.summary.total_debits_amount),
            count_credits=_export_field(model.summary.count_credits),
            count_debits=_export_field(model.summary.count_debits),
            average_balance=_export_field(model.summary.average_balance),
        ),
        transactions=[
            ExportTransaction(
                row_id=t.row_id,
                operation_date=_export_field(t.operation_date),
                posting_date=_export_field(t.posting_date),
                description=_export_field(t.description),
                reference=_export_field(t.reference),
                amount=_export_field(t.amount),
                currency=_export_field(t.currency),
                balance_after=_export_field(t.balance_after),
                type=_export_field(t.type),
            )
            for t in model.transactions
        ],
    )
