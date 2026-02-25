from __future__ import annotations

from dataclasses import dataclass
from typing import Any

@dataclass
class OCRLine:
    text: str
    bbox: list[float]
    conf: float

@dataclass
class OCRTableCell:
    row: int
    col: int
    text: str
    conf: float
    bbox: list[float]

@dataclass
class OCRTable:
    bbox: list[float]
    cells: list[OCRTableCell]

class PaddleOcrEngine:
    def __init__(self, *, use_gpu: bool = False, lang: str = "en") -> None:
        try:
            from paddleocr import PaddleOCR, PPStructure
        except Exception as exc:  # pragma: no cover - runtime dependency
            raise RuntimeError(f"PaddleOCR not available: {exc}") from exc
        self.ocr = PaddleOCR(lang=lang)
        self.layout = PPStructure(lang=lang)

    def ocr_page(self, image_bytes: bytes) -> tuple[list[OCRLine], list[OCRTable]]:
        lines = self._run_ocr(image_bytes)
        tables = self._run_tables(image_bytes)
        return lines, tables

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

    def _run_tables(self, image_bytes: bytes) -> list[OCRTable]:
        layout = self.layout(image_bytes)
        tables: list[OCRTable] = []
        for block in layout or []:
            if block.get("type") != "table":
                continue
            cells: list[OCRTableCell] = []
            for cell in block.get("res", []):
                cells.append(
                    OCRTableCell(
                        row=int(cell.get("row", 0)),
                        col=int(cell.get("col", 0)),
                        text=str(cell.get("text", "")),
                        conf=float(cell.get("score", 0.0)),
                        bbox=[float(x) for x in cell.get("bbox", [])],
                    )
                )
            tables.append(
                OCRTable(
                    bbox=[float(x) for x in block.get("bbox", [])],
                    cells=cells,
                )
            )
        return tables
