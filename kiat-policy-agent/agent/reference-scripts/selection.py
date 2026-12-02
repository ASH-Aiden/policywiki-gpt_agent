"""KIAT 후보의 과거 발행 이력 중복 여부를 후보 단위로 판정한다.

이력 범위 누락 자체는 후보 전체나 회차 전체의 실패가 아니다. 확인된 동일
원문은 차단하고, 구체적 동일성 단서는 있으나 판본을 구별하지 못하면 해당
후보만 보류한다.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


def _norm(value: str | None) -> str:
    return " ".join((value or "").casefold().split())


def _doi(value: str | None) -> str:
    text = _norm(value)
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    return text.strip()


@dataclass(frozen=True)
class Source:
    title: str
    publisher: str
    document_number: str = ""
    doi: str = ""
    url: str = ""
    specific_prior_match_signal: bool = False
    edition_distinguished: bool = False


@dataclass(frozen=True)
class HistoryCoverage:
    checked_ranges: tuple[str, ...] = ()
    missing_ranges: tuple[str, ...] = ()

    @property
    def note(self) -> str:
        missing = [item for item in self.missing_ranges if _norm(item)]
        suffix = ", ".join(missing) if missing else "없음"
        return f"확인한 범위에서 동일 원문 미발견 / 미확인 범위: {suffix}"


@dataclass(frozen=True)
class CandidateDecision:
    allowed: bool
    status: str
    reason: str
    matched_fields: tuple[str, ...]
    coverage_note: str


def _matched_fields(candidate: Source, prior: Source) -> tuple[str, ...]:
    matched: list[str] = []
    if _doi(candidate.doi) and _doi(candidate.doi) == _doi(prior.doi):
        matched.append("DOI")
    if (_norm(candidate.document_number) and
            _norm(candidate.document_number) == _norm(prior.document_number)):
        matched.append("문서번호")
    if (_norm(candidate.title) and _norm(candidate.publisher) and
            _norm(candidate.title) == _norm(prior.title) and
            _norm(candidate.publisher) == _norm(prior.publisher)):
        matched.extend(("원제", "기관"))
    return tuple(matched)


def evaluate_candidate(candidate: Source, history: Iterable[Source],
                       coverage: HistoryCoverage) -> CandidateDecision:
    for prior in history:
        fields = _matched_fields(candidate, prior)
        if fields:
            return CandidateDecision(
                False, "blocked", "과거 채택·발행 원문과 동일", fields, coverage.note
            )
    if candidate.specific_prior_match_signal and not candidate.edition_distinguished:
        return CandidateDecision(
            False,
            "hold_candidate",
            "과거 원문과 동일할 구체적 단서가 있으나 판본 미확인",
            (),
            coverage.note,
        )
    return CandidateDecision(
        True, "pass", "확인 가능한 이력에서 동일 원문 미발견", (), coverage.note
    )
