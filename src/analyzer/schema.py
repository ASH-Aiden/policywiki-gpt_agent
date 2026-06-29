"""
Policy Intelligence

Structured Output Schema
"""

from pydantic import BaseModel


class PolicyAnalysis(BaseModel):

    title: str

    summary: str

    industries: list[str]

    keywords: list[str]

    technologies: list[str]

    policy_implication: str

    research_ideas: list[str]

    timeline: str
