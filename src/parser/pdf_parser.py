"""
Policy Intelligence

PDF Parser

- PDF 텍스트 추출
- 페이지별 추출
- 메타데이터 추출
"""

from __future__ import annotations

import logging
from pathlib import Path

import fitz  # PyMuPDF


logger = logging.getLogger(__name__)


class PDFParser:

    def __init__(self):

        pass

    def parse(self, pdf_path: str | Path) -> dict:

        pdf_path = Path(pdf_path)

        if not pdf_path.exists():

            raise FileNotFoundError(pdf_path)

        logger.info("Open PDF : %s", pdf_path)

        doc = fitz.open(pdf_path)

        pages = []

        full_text = []

        for page_number in range(len(doc)):

            page = doc.load_page(page_number)

            text = page.get_text("text")

            pages.append(

                {

                    "page": page_number + 1,

                    "text": text,

                }

            )

            full_text.append(text)

        metadata = doc.metadata

        result = {

            "filename": pdf_path.name,

            "pages": len(doc),

            "metadata": metadata,

            "text": "\n".join(full_text),

            "page_text": pages,

        }

        doc.close()

        return result
