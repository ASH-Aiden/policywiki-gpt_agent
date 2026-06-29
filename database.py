"""
SQLite Database Manager

Policy Intelligence Project

RSS 중복검사
보고서 저장
SHA 관리
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional


class RSSDatabase:

    def __init__(self, db_path: str = "data/rss.db"):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.conn = sqlite3.connect(
            self.db_path
        )

        self.conn.row_factory = sqlite3.Row

        self._create_table()

    def _create_table(self):

        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reports(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                url TEXT UNIQUE,

                title TEXT,

                organization TEXT,

                country TEXT,

                published TEXT,

                sha256 TEXT,

                downloaded INTEGER DEFAULT 0,

                analyzed INTEGER DEFAULT 0,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
            """
        )

        self.conn.commit()

    # -----------------------------

    def exists(self, url: str) -> bool:

        cursor = self.conn.execute(

            """
            SELECT 1

            FROM reports

            WHERE url=?

            """,

            (url,)

        )

        return cursor.fetchone() is not None

    # -----------------------------

    def insert(

        self,

        url: str,

        title: str,

        organization: str,

        country: str,

        published: str,

    ):

        self.conn.execute(

            """

            INSERT OR IGNORE

            INTO reports(

                url,

                title,

                organization,

                country,

                published

            )

            VALUES(

                ?,?,?,?,?

            )

            """,

            (

                url,

                title,

                organization,

                country,

                published,

            ),

        )

        self.conn.commit()

    # -----------------------------

    def update_sha(

        self,

        url: str,

        sha256: str,

    ):

        self.conn.execute(

            """

            UPDATE reports

            SET

                sha256=?,

                downloaded=1

            WHERE

                url=?

            """,

            (

                sha256,

                url,

            ),

        )

        self.conn.commit()

    # -----------------------------

    def mark_analyzed(

        self,

        url: str,

    ):

        self.conn.execute(

            """

            UPDATE reports

            SET

                analyzed=1

            WHERE

                url=?

            """,

            (url,),

        )

        self.conn.commit()

    # -----------------------------

    def get_unanalyzed(self):

        cursor = self.conn.execute(

            """

            SELECT *

            FROM reports

            WHERE analyzed=0

            ORDER BY published DESC

            """

        )

        return cursor.fetchall()

    # -----------------------------

    def close(self):

        self.conn.close()
