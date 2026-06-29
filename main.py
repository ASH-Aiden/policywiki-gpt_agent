"""
Policy Intelligence

Main Entry

Version 0.1
"""

from src.collector.rss.config import RSSConfig
from src.collector.rss.rss_collector import RSSCollector

from src.database.database import RSSDatabase

from src.common.downloader import Downloader

from src.parser.html_attachment_parser import HTMLAttachmentParser
from src.parser.file_selector import FileSelector
from src.parser.pdf_parser import PDFParser
from src.parser.document_cleaner import DocumentCleaner
from src.parser.metadata_extractor import MetadataExtractor

from src.writer.markdown_writer import MarkdownWriter

from src.updater.industry_updater import IndustryUpdater
from src.updater.country_updater import CountryUpdater
from src.updater.organization_updater import OrganizationUpdater

from src.common.logger import logger


def process_report(

    report,

    database,

    downloader,

    html_parser,

    selector,

    pdf_parser,

    cleaner,

    extractor,

    writer,

    industry_updater,

    country_updater,

    organization_updater,

):

    if database.exists(report.report_url):

        logger.info("Skip : %s", report.title)

        return

    database.insert(

        url=report.report_url,

        title=report.title,

        organization=report.organization,

        country=report.country,

        published=report.published_date.isoformat(),

    )

    attachments = html_parser.parse(

        report.report_url

    )

    attachments = selector.select(

        attachments

    )

    logger.info(attachments)

    
    if len(attachments) == 0:

        logger.info(

            "No attachment : %s",

            report.title

        )

        return

    file_path, sha = downloader.download(

        attachments[0],

        report.organization,

    )

logger.info(f"Downloaded file: {file_path}")
    
    report.local_file = file_path

    report.sha256 = sha

    report.downloaded = True

    database.update_sha(

        report.report_url,

        sha,

    )

    pdf = pdf_parser.parse(

        file_path

    )

    clean_text = cleaner.clean(

        pdf["text"]

    )

logger.info("===== PDF TEXT START =====")
logger.info(clean_text[:500])
logger.info("====== PDF TEXT END ======")

    report = extractor.extract(

        clean_text,

        report,

    )

    writer.write(

        report,

        clean_text,

    )

    industry_updater.update(

        report,

        {

            "summary": "",

            "policy_implication": "",

            "research_ideas": [],

            "industries": report.industries,

        },

    )

    country_updater.update(

        report,

        {

            "summary": "",

            "policy_implication": "",

            "industries": report.industries,

        },

    )

    organization_updater.update(

        report,

        {

            "summary": "",

            "policy_implication": "",

            "industries": report.industries,

        },

    )

    logger.info(

        "Completed : %s",

        report.title,

    )


def main():

    logger.info(

        "Policy Intelligence Started"

    )

    config = RSSConfig()

    sources = config.load()

    database = RSSDatabase()

    downloader = Downloader()

    html_parser = HTMLAttachmentParser()

    selector = FileSelector()

    pdf_parser = PDFParser()

    cleaner = DocumentCleaner()

    extractor = MetadataExtractor()

    writer = MarkdownWriter()

    industry_updater = IndustryUpdater()

    country_updater = CountryUpdater()

    organization_updater = OrganizationUpdater()

    for source in sources:

        logger.info(

            "Collect : %s",

            source["organization"]

        )

        collector = RSSCollector(

            rss_url=source["rss"],

            organization=source["organization"],

            country=source["country"],

            language=source["language"],

        )

        reports = collector.collect()

        logger.info(

            "%d reports found",

            len(reports),

        )

        for report in reports:

            try:

                process_report(

                    report,

                    database,

                    downloader,

                    html_parser,

                    selector,

                    pdf_parser,

                    cleaner,

                    extractor,

                    writer,

                    industry_updater,

                    country_updater,

                    organization_updater,

                )

            except Exception as e:

                logger.exception(e)

    database.close()

    logger.info(

        "Finished"

    )


if __name__ == "__main__":

    main()
