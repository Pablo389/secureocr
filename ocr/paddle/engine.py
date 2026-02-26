from __future__ import annotations

from dataclasses import dataclass
from typing import Any

@dataclass
class OCRLine:
    text: str
    bbox: list[float]
    conf: float

class PaddleOcrEngine:
    def __init__(self, *, use_gpu: bool = False, lang: str = "en") -> None:
        try:
            from paddleocr import PaddleOCR
        except Exception as exc:  # pragma: no cover - runtime dependency
            raise RuntimeError(f"PaddleOCR not available: {exc}") from exc
        self.ocr = PaddleOCR(lang=lang)

    def ocr_page(self, image_bytes: bytes) -> list[OCRLine]:
        return self._run_ocr(image_bytes)

    def _run_ocr(self, image_bytes: bytes) -> list[OCRLine]:
        # PaddleOCR expects image paths or numpy arrays; it can also accept bytes.
        result = self.ocr.ocr(image_bytes, cls=True)
        lines: list[OCRLine] = []
        for page in result or []:
            for item in page:
                bbox, (text, conf) = item
                flat_bbox = [float(x) for point in bbox for x in point]
                lines.append(OCRLine(text=text, bbox=flat_bbox, conf=float(conf)))
        return lines
