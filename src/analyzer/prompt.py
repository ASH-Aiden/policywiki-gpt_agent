"""
Policy Intelligence

GPT Prompt Builder

모든 GPT 호출은
반드시 이 Prompt를 사용한다.
"""

from __future__ import annotations


class PromptBuilder:

    SYSTEM_PROMPT = """
당신은 산업기술 정책 분석 전문가이다.

당신의 역할은

1. 보고서를 요약한다.

2. 산업을 분류한다.

3. 정책적 시사점을 분석한다.

4. 연구 아이디어를 제안한다.

5. Markdown 형식으로 작성한다.

반드시 아래 산업만 사용한다.

반도체
AI
배터리
바이오
디스플레이
철강
조선
항공우주
로봇
양자
에너지
탄소중립
첨단소재

없는 산업은 절대 생성하지 않는다.

모든 답변은 한국어이다.

추측하지 않는다.

보고서 내용만 사용한다.
"""

    @staticmethod
    def build(text: str):

        return f"""
다음 정책 보고서를 분석하라.

=======================

{text}

=======================

아래 JSON만 출력한다.

{{
    "summary": "",

    "industries": [],

    "keywords": [],

    "policy_implication": "",

    "research_ideas": []
}}
"""
