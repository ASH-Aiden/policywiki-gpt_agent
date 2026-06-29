"""
Policy Intelligence

Markdown Writer

GPT 결과를
Obsidian Markdown으로 저장한다.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


class MarkdownWriter:

    def __init__(

        self,

        output_dir="vault/01_Daily_Report"

    ):

        self.output_dir = Path(output_dir)

        self.output_dir.mkdir(

            parents=True,

            exist_ok=True

        )

    def write(

        self,

        analysis: dict,

        metadata,

    ):

        today = datetime.now().strftime(

            "%Y-%m-%d"

        )

        filename = (

            self.output_dir

            / f"{today}_산업기술정책동향분석.md"

        )

        md = []

        md.append("---")

        md.append(f"title: {metadata.title}")

        md.append(f"date: {today}")

        md.append("type: Daily_Report")

        md.append(

            f"organization: {metadata.organization}"

        )

        md.append(

            f"country: {metadata.country}"

        )

        md.append(

            "industry:"

        )

        for industry in analysis["industries"]:

            md.append(

                f"  - {industry}"

            )

        md.append("---")

        md.append("")

        md.append("# 산업기술정책 동향분석")

        md.append("")

        md.append("## 01. 요약")

        md.append("")

        md.append(

            analysis["summary"]

        )

        md.append("")

        md.append("## 02. 오늘의 산업")

        md.append("")

        for industry in analysis["industries"]:

            md.append(

                f"- {industry}"

            )

        md.append("")

        md.append("## 03. 주요 산업동향")

        md.append("")

        md.append(

            analysis["policy_implication"]

        )

        md.append("")

        md.append("## 04. AI 분석")

        md.append("")

        md.append(

            analysis["policy_implication"]

        )

        md.append("")

        md.append("## 05. 연구 아이디어")

        md.append("")

        for idea in analysis["research_ideas"]:

            md.append(

                f"- {idea}"

            )

        md.append("")

        md.append("## 06. 참고자료")

        md.append("")

        md.append(

            f"- 기관 : {metadata.organization}"

        )

        md.append(

            f"- URL : {metadata.report_url}"

        )

        filename.write_text(

            "\n".join(md),

            encoding="utf-8"

        )

        return filename
