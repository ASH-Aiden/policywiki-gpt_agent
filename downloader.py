"""
Policy Intelligence

RSS Downloader

Author : ASH-Aiden Project
"""

from __future__ import annotations

import hashlib
import logging
import re
from pathlib import Path
from urllib.parse import urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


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


class Downloader:

    def __init__(

        self,

        download_dir: str = "data/raw",

        timeout: int = 60,

    ):

        self.download_dir = Path(

            download_dir

        )

        self.download_dir.mkdir(

            parents=True,

            exist_ok=True

        )

        self.timeout = timeout

        self.session = self._create_session()

    def _create_session(self):

        session = requests.Session()

        retry = Retry(

            total=3,

            backoff_factor=1,

            status_forcelist=[

                429,

                500,

                502,

                503,

                504,

            ],

        )

        adapter = HTTPAdapter(

            max_retries=retry

        )

        session.mount(

            "https://",

            adapter

        )

        session.mount(

            "http://",

            adapter

        )

        return session

    def download(

        self,

        url: str,

        organization: str,

    ):

        filename = self._filename(

            url

        )

        folder = (

            self.download_dir

            / organization

        )

        folder.mkdir(

            parents=True,

            exist_ok=True

        )

        filepath = folder / filename

        if filepath.exists():

            logger.info(

                "Already downloaded : %s",

                filepath

            )

            return filepath, self.sha256(

                filepath

            )

        logger.info(

            "Download : %s",

            url

        )

        response = self.session.get(

            url,

            timeout=self.timeout,

            stream=True,

        )

        response.raise_for_status()

        with open(

            filepath,

            "wb",

        ) as f:

            for chunk in response.iter_content(

                chunk_size=8192

            ):

                if chunk:

                    f.write(

                        chunk

                    )

        logger.info(

            "Saved : %s",

            filepath

        )

        return filepath, self.sha256(

            filepath

        )

    def sha256(

        self,

        filepath: Path,

    ):

        h = hashlib.sha256()

        with open(

            filepath,

            "rb",

        ) as f:

            while True:

                chunk = f.read(

                    1024 * 1024

                )

                if not chunk:

                    break

                h.update(

                    chunk

                )

        return h.hexdigest()

    def _filename(

        self,

        url: str,

    ):

        path = urlparse(

            url

        ).path

        name = Path(

            path

        ).name

        if name == "":

            name = "download"

        name = re.sub(

            r"[\\\\/:*?\"<>|]",

            "_",

            name,

        )

        suffix = Path(

            name

        ).suffix.lower()

        if suffix not in SUPPORTED_EXTENSIONS:

            name += ".bin"

        return name
