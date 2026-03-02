from __future__ import annotations

from abc import ABC, abstractmethod
from pydantic import BaseModel


class ValidationReport(BaseModel):
    needs_review: bool = False
    errors: list[dict] = []
    warnings: list[dict] = []


class BaseValidator(ABC):
    @abstractmethod
    def validate(self, model: BaseModel) -> ValidationReport:
        raise NotImplementedError
