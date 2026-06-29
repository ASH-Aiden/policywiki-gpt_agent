"""
Policy Intelligence

Country Updater

국가별 Knowledge Base 자동 생성
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


class CountryUpdater:

    def __init__(self, vault="vault/03_Country"):

        self.vault = Path(vault)

        self.vault.mkdir(
            parents=True,
            exist_ok=True
        )

    def update(self, metadata, analysis):

        today = datetime.now().strftime("%Y-%m-%d")

        note = self.vault / f"{metadata.country}.md"

        if not note.exists():

            note.write_text(
                self._create(metadata.country),
                encoding="utf-8"
            )

        with open(note, "a", encoding="utf-8") as f:

            f.write("\n---\n\n")

            f.write(f"## {today}\n\n")

            f.write(f"### {metadata.title}\n\n")

            f.write(f"**기관** : {metadata.organization}\n\n")

            f.write("**산업**\n")

            for industry in analysis["industries"]:
                f.write(f"- {industry}\n")

            f.write("\n")

            f.write("**요약**\n\n")

            f.write(analysis["summary"])

            f.write("\n\n")

            f.write("**정책 시사점**\n\n")

            f.write(analysis["policy_implication"])

            f.write("\n\n")

            f.write(f"[원문]({metadata.report_url})\n")

    def _create(self, country):

        return f"""---
title: {country}
type: Country
---

# {country}

## 국가 개요

(수동 작성)

---

## Timeline

---

## 정책 누적

"""
