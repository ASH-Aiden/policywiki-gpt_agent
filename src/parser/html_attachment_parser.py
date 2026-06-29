"""
Policy Intelligence

HTML Attachment Parser

게시글 HTML에서

PDF

HWP

DOCX

첨부파일 링크를 추출한다.
"""

from __future__ import annotations

import logging
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


logger = logging.getLogger(__name__)


SUPPORTED_EXTENSIONS = {

    ".pdf",

    ".hwp",

    ".hwpx",

    ".doc",

    ".docx",

    ".xls",

    ".xlsx",

    ".ppt",

    ".pptx",

    ".zip"

}


class HTMLAttachmentParser:

    def __init__(

        self,

        timeout: int = 30,

    ):

        self.timeout = timeout

        self.session = requests.Session()

    def parse(

        self,

        page_url: str,

    ) -> list[str]:

        logger.info(

            "Open : %s",

            page_url

        )

        response = self.session.get(

            page_url,

            timeout=self.timeout,

        )

        response.raise_for_status()

        soup = BeautifulSoup(

            response.text,

            "html.parser"

        )

        attachments = []

        for link in soup.find_all("a", href=True):

            href = link["href"]

            href_lower = href.lower()

            for ext in SUPPORTED_EXTENSIONS:

                if ext in href_lower:

                    attachments.append(

                        urljoin(

                            page_url,

                            href,

                        )

                    )

                    break

        return list(

            dict.fromkeys(

                attachments

            )

        )
