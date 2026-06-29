"""
Policy Intelligence

Attachment Selector

첨부파일 중
보고서만 선택한다.
"""

from __future__ import annotations

from pathlib import Path


class FileSelector:

    REPORT_KEYWORDS = [

        "report",

        "보고서",

        "백서",

        "whitepaper",

        "roadmap",

        "로드맵",

        "strategy",

        "전략",

        "brief",

        "브리프",

        "policy",

        "정책",

        "plan",

        "계획",

        "guide",

        "guideline"

    ]

    IGNORE_KEYWORDS = [

        "photo",

        "사진",

        "image",

        "이미지",

        "banner",

        "배너",

        "card",

        "카드뉴스",

        "thumbnail",

        "썸네일",

        "logo"

    ]

    PRIORITY = {

        ".pdf": 100,

        ".hwpx": 90,

        ".hwp": 80,

        ".docx": 70,

        ".doc": 60,

        ".pptx": 40,

        ".ppt": 30,

        ".xlsx": 20,

        ".xls": 10,

        ".zip": 5

    }

    def select(self, urls: list[str]) -> list[str]:

        candidates = []

        for url in urls:

            filename = Path(url).name.lower()

            if self._ignore(filename):

                continue

            score = self._score(filename)

            candidates.append((score, url))

        candidates.sort(

            key=lambda x: x[0],

            reverse=True

        )

        return [url for _, url in candidates]

    def _ignore(self, filename: str) -> bool:

        return any(

            keyword in filename

            for keyword in self.IGNORE_KEYWORDS

        )

    def _score(self, filename: str) -> int:

        score = self.PRIORITY.get(

            Path(filename).suffix,

            0

        )

        for keyword in self.REPORT_KEYWORDS:

            if keyword in filename:

                score += 50

        return score
