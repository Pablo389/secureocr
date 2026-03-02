from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from extractors.bank_statement_v1.models import BankStatementV1


def _write_schema(model: BaseModel, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    schema = model.model_json_schema()
    out_path.write_text(json.dumps(schema, indent=2), encoding="utf-8")


def main() -> None:
    contracts_dir = Path("contracts")
    _write_schema(BankStatementV1, contracts_dir / "bank_statement_v1.schema.json")


if __name__ == "__main__":
    main()
