"""
Policy Intelligence

Industry Updater

분석 결과를
산업별 Knowledge Base에
자동으로 누적한다.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


class IndustryUpdater:

    def __init__(

        self,

        vault="vault/02_Industry"

    ):

        self.vault = Path(vault)

        self.vault.mkdir(

            parents=True,

            exist_ok=True

        )

    def update(

        self,

        metadata,

        analysis,

    ):

        today = datetime.now().strftime(

            "%Y-%m-%d"

        )

        for industry in analysis["industries"]:

            note = self.vault / f"{industry}.md"

            if not note.exists():

                note.write_text(

                    self._create(industry),

                    encoding="utf-8"

                )

            with open(

                note,

                "a",

                encoding="utf-8"

            ) as f:

                f.write("\n")

                f.write("---\n\n")

                f.write(

                    f"## {today}\n\n"

                )

                f.write(

                    f"### {metadata.title}\n\n"

                )

                f.write(

                    f"**기관** : {metadata.organization}\n\n"

                )

                f.write(

                    f"**국가** : {metadata.country}\n\n"

                )

                f.write(

                    f"**요약**\n\n"

                )

                f.write(

                    analysis["summary"]

                )

                f.write("\n\n")

                f.write(

                    "**정책 시사점**\n\n"

                )

                f.write(

                    analysis["policy_implication"]

                )

                f.write("\n\n")

                f.write(

                    "**연구 아이디어**\n\n"

                )

                for idea in analysis["research_ideas"]:

                    f.write(

                        f"- {idea}\n"

                    )

                f.write("\n")

                f.write(

                    f"[원문]({metadata.report_url})\n"

                )

    def _create(

        self,

        industry,

    ):

        return f"""---
title: {industry}

type: Industry
---

# {industry}

## 산업 개요

(수동 작성)

---

## 정책 Timeline

---

## 정책 누적
"""
