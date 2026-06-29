"""
Policy Intelligence

Document Cleaner

역할
----------------------
- 페이지 번호 제거
- 머리말 제거
- 바닥글 제거
- 공백 정리
- 줄바꿈 정리
- GPT 입력용 텍스트 생성
"""

from __future__ import annotations

import re


class DocumentCleaner:

    def __init__(self):

        pass

    def clean(self, text: str) -> str:

        text = self._normalize_newline(text)

        text = self._remove_page_number(text)

        text = self._remove_multiple_blank(text)

        text = self._remove_header_footer(text)

        text = self._remove_spaces(text)

        return text.strip()

    # ------------------------------

    def _normalize_newline(self, text):

        return text.replace("\r\n", "\n")

    # ------------------------------

    def _remove_multiple_blank(self, text):

        return re.sub(

            r"\n{3,}",

            "\n\n",

            text

        )

    # ------------------------------

    def _remove_spaces(self, text):

        return re.sub(

            r"[ \t]+",

            " ",

            text

        )

    # ------------------------------

    def _remove_page_number(self, text):

        lines = []

        for line in text.split("\n"):

            s = line.strip()

            if re.fullmatch(r"\d+", s):

                continue

            if re.fullmatch(r"Page\s+\d+", s, re.I):

                continue

            lines.append(line)

        return "\n".join(lines)

    # ------------------------------

    def _remove_header_footer(self, text):

        remove = [

            "한국산업기술진흥원",

            "KIAT",

            "KISTEP",

            "STEPI",

            "산업통상자원부",

            "Copyright",

            "All Rights Reserved"

        ]

        lines = []

        for line in text.split("\n"):

            skip = False

            for word in remove:

                if word.lower() in line.lower():

                    skip = True

                    break

            if not skip:

                lines.append(line)

        return "\n".join(lines)
