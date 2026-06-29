"""
RSS Collector

Author : Policy Intelligence Project

"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime

import feedparser

from src.common.models import ReportMetadata


logger = logging.getLogger(__name__)


class RSSCollector:

    """
    Generic RSS Collector

    YAML에서 RSS 주소를 읽어

    ReportMetadata 객체를 생성한다.

    """

    FILTER_KEYWORDS = {

        "반도체",

        "AI",

        "인공지능",

        "배터리",

        "이차전지",

        "디스플레이",

        "철강",

        "조선",

        "항공우주",

        "우주",

        "로봇",

        "양자",

        "에너지",

        "탄소중립",

        "첨단소재",

        "희토류",

        "공급망",

        "산업기술",

        "R&D",

        "기술개발",

        "국가첨단전략산업"

    }

    def __init__(

        self,

        rss_url: str,

        organization: str,

        country: str,

        language: str = "ko",

        recent_days: int = 30,

    ):

        self.rss_url = rss_url

        self.organization = organization

        self.country = country

        self.language = language

        self.recent_days = recent_days

    def collect(self) -> list[ReportMetadata]:

        logger.info(

            "Collect RSS : %s",

            self.organization

        )

        feed = feedparser.parse(

            self.rss_url

        )

        reports = []

        for item in feed.entries:

            report = self._parse_entry(

                item

            )

            if report is None:

                continue

            reports.append(report)

        logger.info(

            "%s : %d reports",

            self.organization,

            len(reports),

        )

for report in reports:
    logger.info(report.title)
        
        return reports

    def _parse_entry(

        self,

        item,

    ) -> ReportMetadata | None:

        title = item.title.strip()


published = getattr(item, "published", None)

if published is None:
    published = getattr(item, "updated", None)

if published is None:
    published = datetime.now().astimezone().isoformat()

published = parsedate_to_datetime(published)
   

        published = parsedate_to_datetime(

            item.published

        )

        if not self._is_recent(

            published

        ):

            return None

        report = ReportMetadata(

            title=title,

            organization=self.organization,

            country=self.country,

            published_date=published,

            report_url=item.link,

            source_page=self.rss_url,

            language=self.language,

        )

        return report

    def _is_recent(

        self,

        date: datetime,

    ) -> bool:

        return (

            datetime.now(

                tz=date.tzinfo

            )

            - date

        ) <= timedelta(

            days=self.recent_days

        )

    def _is_target(

        self,

        title: str,

    ) -> bool:

        title = title.lower()

        return any(

            keyword.lower() in title

            for keyword in self.FILTER_KEYWORDS

        )
