"""
Policy Intelligence

Common Models
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


INDUSTRIES = [

    "반도체",
    "AI",
    "배터리",
    "바이오",
    "디스플레이",
    "철강",
    "조선",
    "항공우주",
    "로봇",
    "양자",
    "에너지",
    "탄소중립",
    "첨단소재"

]


@dataclass(slots=True)
class ReportMetadata:

    title: str

    organization: str

    country: str

    published_date: datetime

    report_url: str

    source_page: str

    language: str = "ko"

    local_file: Path | None = None

    sha256: str | None = None

    summary: str | None = None

    industries: list[str] = field(default_factory=list)

    keywords: list[str] = field(default_factory=list)

    technologies: list[str] = field(default_factory=list)

    downloaded: bool = False

    analyzed: bool = False
