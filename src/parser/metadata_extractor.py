"""
Policy Intelligence

Metadata Extractor

목적
-----
문서 본문에서

- 제목
- 날짜
- 기관
- 산업
- 키워드

를 Rule 기반으로 추출한다.
"""

from __future__ import annotations

import re

from src.common.models import INDUSTRIES


class MetadataExtractor:

    DATE_PATTERNS = [

        r"\d{4}\.\d{1,2}\.\d{1,2}",

        r"\d{4}-\d{2}-\d{2}",

        r"\d{4}/\d{2}/\d{2}"

    ]

    ORGANIZATIONS = [

        "산업통상자원부",

        "KIAT",

        "KISTEP",

        "STEPI",

        "OECD",

        "NIST",

        "DOE",

        "OSTP"

    ]

    def extract(

        self,

        text: str,

        metadata,

    ):

        metadata.industries = self.detect_industries(text)

        metadata.keywords = self.extract_keywords(text)

        return metadata

    def detect_industries(self, text):

        found = []

        lower = text.lower()

        for industry in INDUSTRIES:

            if industry.lower() in lower:

                found.append(industry)

        return found

    def extract_keywords(self, text):

        words = re.findall(

            r"[가-힣A-Za-z]{3,}",

            text

        )

        stopwords = {

            "대한민국",

            "그리고",

            "보고서",

            "정책",

            "기술",

            "산업"

        }

        result = []

        for word in words:

            if word in stopwords:

                continue

            if word not in result:

                result.append(word)

            if len(result) >= 30:

                break

        return result
