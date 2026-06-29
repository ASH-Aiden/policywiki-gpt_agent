"""
RSS Report Filter

Policy Intelligence Project

보고서 필터링 모듈

- 산업 키워드 필터
- 기관 필터
- 날짜 필터
- 중복 필터
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable

from collector.models import ReportMetadata


INDUSTRY_KEYWORDS = {

    "반도체": [
        "반도체",
        "HBM",
        "메모리",
        "시스템반도체",
        "파운드리",
        "패키징",
        "칩",
        "chip",
        "semiconductor",
    ],

    "AI": [
        "AI",
        "인공지능",
        "LLM",
        "생성형",
        "Agent",
        "Foundation Model",
    ],

    "배터리": [
        "배터리",
        "이차전지",
        "Battery",
        "ESS",
        "리튬",
    ],

    "바이오": [
        "바이오",
        "Bio",
        "백신",
        "신약",
    ],

    "디스플레이": [
        "디스플레이",
        "OLED",
        "LCD",
        "MicroLED",
    ],

    "철강": [
        "철강",
        "Steel",
    ],

    "조선": [
        "조선",
        "Shipbuilding",
    ],

    "항공우주": [
        "항공",
        "우주",
        "Aerospace",
        "Satellite",
    ],

    "로봇": [
        "로봇",
        "Robot",
        "Humanoid",
    ],

    "양자": [
        "양자",
        "Quantum",
    ],

    "에너지": [
        "에너지",
        "Energy",
        "SMR",
        "수소",
        "전력",
        "전력망",
    ],

    "탄소중립": [
        "탄소중립",
        "Net Zero",
        "CBAM",
        "탄소",
    ],

    "첨단소재": [
        "첨단소재",
        "희토류",
        "신소재",
        "소재",
    ],
}


class ReportFilter:

    def __init__(

        self,

        recent_days: int = 30,

    ):

        self.recent_days = recent_days

    def filter(

        self,

        reports: list[ReportMetadata],

    ) -> list[ReportMetadata]:

        results = []

        for report in reports:

            if not self._is_recent(report):

                continue

            industries = self._detect_industries(report)

            if len(industries) == 0:

                continue

            report.industries = industries

            results.append(report)

        return results

    def _is_recent(

        self,

        report: ReportMetadata,

    ) -> bool:

        return (

            datetime.now(

                tz=report.published_date.tzinfo

            )

            - report.published_date

        ) <= timedelta(

            days=self.recent_days

        )

    def _detect_industries(

        self,

        report: ReportMetadata,

    ) -> list[str]:

        text = report.title.lower()

        matched = []

        for industry, keywords in INDUSTRY_KEYWORDS.items():

            for keyword in keywords:

                if keyword.lower() in text:

                    matched.append(industry)

                    break

        return matched
