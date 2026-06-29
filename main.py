"""
Policy Intelligence

Main Entry

Version 0.1
"""

import logging

from src.collector.rss.config import RSSConfig
from src.collector.rss.database import RSSDatabase
from src.collector.rss.downloader import Downloader
from src.collector.rss.filter import ReportFilter
from src.collector.rss.rss_collector import RSSCollector


logging.basicConfig(

    level=logging.INFO,

    format="%(asctime)s | %(levelname)s | %(message)s"

)


logger = logging.getLogger(__name__)


def main():

    logger.info(

        "Policy Intelligence Started"

    )

    config = RSSConfig()

    sources = config.load()

    database = RSSDatabase()

    filter_engine = ReportFilter()

    downloader = Downloader()

    total = 0

    for source in sources:

        collector = RSSCollector(

            rss_url=source["rss"],

            organization=source["organization"],

            country=source["country"],

            language=source["language"]

        )

        reports = collector.collect()

        reports = filter_engine.filter(

            reports

        )

        for report in reports:

            if database.exists(

                report.report_url

            ):

                continue

            database.insert(

                url=report.report_url,

                title=report.title,

                organization=report.organization,

                country=report.country,

                published=report.published_date.isoformat()

            )

            try:

                path, sha = downloader.download(

                    report.report_url,

                    report.organization

                )

                report.local_file = path

                report.sha256 = sha

                report.downloaded = True

                database.update_sha(

                    report.report_url,

                    sha

                )

            except Exception as e:

                logger.error(e)

            total += 1

    database.close()

    logger.info(

        "Collected %d reports",

        total

    )


if __name__ == "__main__":

    main()
