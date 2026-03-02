from __future__ import annotations

from validators.base import BaseValidator, ValidationReport
from extractors.bank_statement_v1.models import BankStatementV1


class BankStatementV1Validator(BaseValidator):
    def validate(self, model: BankStatementV1) -> ValidationReport:
        report = ValidationReport()

        # Critical fields
        if not model.statement.period_start.value or not model.statement.period_end.value:
            report.errors.append({"code": "MISSING_PERIOD", "msg": "Missing statement period"})
        if model.account.account_number.value is None:
            report.errors.append({"code": "MISSING_ACCOUNT", "msg": "Missing account number"})

        # Confidence warnings
        acct_conf = model.account.account_number.confidence or 0.0
        if acct_conf and acct_conf < 0.80:
            report.warnings.append({"code": "LOW_CONF_FIELD", "field": "account.account_number", "conf": acct_conf})

        # Balance consistency (only if all present)
        opening = model.summary.opening_balance.value
        closing = model.summary.closing_balance.value
        if opening is not None and closing is not None and model.transactions:
            total = sum(t.amount.value or 0.0 for t in model.transactions if t.amount.value is not None)
            if abs((opening + total) - closing) > 1.0:
                report.errors.append({"code": "BALANCE_MISMATCH", "msg": "Balances do not reconcile"})

        report.needs_review = bool(report.errors or report.warnings)
        return report
