"""
Policy Intelligence

Markdown Writer

목적
-----
ChatGPT가 가장 잘 읽을 수 있는
Markdown Knowledge를 생성한다.
"""

from __future__ import annotations

from pathlib import Path


class MarkdownWriter:

    def __init__(

        self,

        vault="vault/00_Inbox"

    ):

        self.vault = Path(vault)

        self.vault.mkdir(

            parents=True,

            exist_ok=True

        )

    def write(

        self,

        metadata,

        clean_text: str,

    ):

        filename = self.vault / (

            metadata.title.replace("/", "_")

            + ".md"

        )

        md = []

        md.append("---")

        md.append(f"title: {metadata.title}")

        md.append(f"organization: {metadata.organization}")

        md.append(f"country: {metadata.country}")

        md.append(f"published: {metadata.published_date}")

        md.append(f"language: {metadata.language}")

        md.append("industries:")

        for industry in metadata.industries:

            md.append(f"  - {industry}")

        md.append("keywords:")

        for keyword in metadata.keywords:

            md.append(f"  - {keyword}")

        md.append("---")

        md.append("")

        md.append("# Executive Summary")

        md.append("")

        md.append("> (ChatGPT가 작성)")

        md.append("")

        md.append("# Policy Implication")

        md.append("")

        md.append("> (ChatGPT가 작성)")

        md.append("")

        md.append("# Research Idea")

        md.append("")

        md.append("> (ChatGPT가 작성)")

        md.append("")

        md.append("# Original Document")

        md.append("")

        md.append(clean_text)

        md.append("")

        md.append("# Source")

        md.append("")

        md.append(metadata.report_url)

        filename.write_text(

            "\n".join(md),

            encoding="utf-8"

        )

        return filename
