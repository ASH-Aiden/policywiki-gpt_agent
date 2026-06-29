"""
RSS Configuration Loader
"""

from pathlib import Path

import yaml


class RSSConfig:

    def __init__(

        self,

        path="config/rss_sources.yaml"

    ):

        self.path = Path(path)

    def load(self):

        data = yaml.safe_load(

            self.path.read_text(

                encoding="utf-8"

            )

        )

        return [

            source

            for source in data["sources"]

            if source.get(

                "enabled",

                True

            )

        ]
