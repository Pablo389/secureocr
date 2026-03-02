from __future__ import annotations

from abc import ABC, abstractmethod
from pydantic import BaseModel


class BaseExtractor(ABC):
    """
    Contract for document extractors.
    Implementations should be deterministic and pure w.r.t. inputs.
    """

    @abstractmethod
    def extract(self, *, document_id: str, ocr_layout: dict) -> BaseModel:
        raise NotImplementedError
