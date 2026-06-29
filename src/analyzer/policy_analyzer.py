"""
Policy Analyzer

OpenAI Responses API
"""

from __future__ import annotations

import json
import os

from openai import OpenAI

from .prompt import PromptBuilder


class PolicyAnalyzer:

    def __init__(self):

        self.client = OpenAI(

            api_key=os.getenv(

                "OPENAI_API_KEY"

            )

        )

    def analyze(

        self,

        document: str,

    ):

        prompt = PromptBuilder.build(

            document

        )

        response = self.client.responses.create(

            model="gpt-5.5",

            input=[

                {

                    "role": "system",

                    "content": PromptBuilder.SYSTEM_PROMPT,

                },

                {

                    "role": "user",

                    "content": prompt,

                },

            ],

        )

        text = response.output_text

        return json.loads(text)
