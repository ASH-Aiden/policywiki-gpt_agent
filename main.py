"""
Policy Intelligence

Main Entry

v0.1
"""

from src.collector.rss.config import RSSConfig
from src.collector.rss.rss_collector import RSSCollector

from src.database.database import RSSDatabase

from src.collector.downloader import Downloader

from src.parser.html_attachment_parser import HTMLAttachmentParser
from src.parser.file_selector import FileSelector
from src.parser.pdf_parser import PDFParser
from src.parser.document_cleaner import DocumentCleaner

from src.analyzer.policy_analyzer import PolicyAnalyzer

from src.writer.markdown_writer import MarkdownWriter

from src.updater.industry_updater import IndustryUpdater
from src.updater.country_updater import CountryUpdater
from src.updater.organization_updater import OrganizationUpdater


def main():

    config = RSSConfig()

    database = RSSDatabase()

    downloader = Downloader()

    html_parser = HTMLAttachmentParser()

    selector = FileSelector()

    pdf_parser = PDFParser()

    cleaner = DocumentCleaner()

    analyzer = PolicyAnalyzer()

    writer = MarkdownWriter()

    industry_updater = IndustryUpdater()

    country_updater = CountryUpdater()

    organization_updater = OrganizationUpdater()

    sources = config.load()

    for source in sources:

        collector = RSSCollector(

            rss_url=source["rss"],

            organization=source["organization"],

            country=source["country"],

            language=source["language"]

        )

        reports = collector.collect()

        for report in reports:

            if database.exists(report.report_url):

                continue

            database.insert(

                url=report.report_url,

                title=report.title,

                organization=report.organization,

                country=report.country,

                published=report.published_date.isoformat()

            )

            try:

                attachments = html_parser.parse(

                    report.report_url

                )

                attachments = selector.select(

                    attachments

                )

                if len(attachments) == 0:

                    continue

                file_path, sha = downloader.download(

                    attachments[0],

                    report.organization

                )

                report.local_file = file_path

                report.sha256 = sha

                report.downloaded = True

                database.update_sha(

                    report.report_url,

                    sha

                )

                pdf = pdf_parser.parse(

                    file_path

                )

                clean_text = cleaner.clean(

                    pdf["text"]

                )

                result = analyzer.analyze(

                    clean_text

                )

                writer.write(

                    result,

                    report

                )

                industry_updater.update(

                    report,

                    result

                )

                country_updater.update(

                    report,

                    result

                )

                organization_updater.update(

                    report,

                    result

                )

            except Exception as e:

                print(e)

    database.close()


if __name__ == "__main__":

    main()
