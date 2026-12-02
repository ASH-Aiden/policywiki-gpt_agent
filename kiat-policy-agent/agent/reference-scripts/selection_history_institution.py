"""KIAT 후보의 과거 발행 중복과 이력 확인 범위를 판정한다."""
from dataclasses import dataclass, field
from typing import Iterable, Optional


def _norm(value: Optional[str]) -> str:
    return " ".join((value or "").strip().casefold().split())


@dataclass(frozen=True)
class Source:
    title: str
    institution: str
    document_number: str = ""
    doi: str = ""
    url: str = ""


@dataclass(frozen=True)
class HistoryCoverage:
    checked_ranges: tuple[str, ...] = ()
    missing_ranges: tuple[str, ...] = ()

    @property
    def complete(self) -> bool:
        return not self.missing_ranges

    def register_text(self) -> str:
        if self.complete:
            return "확인한 범위에서 동일 원문 미발견"
        return "확인한 범위에서 동일 원문 미발견 / 미확인 범위: " + ", ".join(self.missing_ranges)


@dataclass(frozen=True)
class SelectionDecision:
    allowed: bool
    reason: str
    coverage_note: str
    matched_fields: tuple[str, ...] = field(default_factory=tuple)


def same_source(candidate: Source, past: Source) -> tuple[str, ...]:
    """URL 차이와 무관하게 강한 문서 식별자가 일치하면 동일 원문으로 본다."""
    matched = []
    if _norm(candidate.doi) and _norm(candidate.doi) == _norm(past.doi):
        matched.append("DOI")
    if (_norm(candidate.document_number)
            and _norm(candidate.document_number) == _norm(past.document_number)
            and _norm(candidate.institution) == _norm(past.institution)):
        matched.append("문서번호+기관")
    if (_norm(candidate.title)
            and _norm(candidate.title) == _norm(past.title)
            and _norm(candidate.institution) == _norm(past.institution)):
        matched.append("원제+기관")
    return tuple(matched)


def evaluate_candidate(candidate: Source, published_sources: Iterable[Source], coverage: HistoryCoverage,
                       ambiguous_same_source_clue: bool = False) -> SelectionDecision:
    for past in published_sources:
        matched = same_source(candidate, past)
        if matched:
            return SelectionDecision(False, "과거 채택·발행 동일 원문", coverage.register_text(), matched)
    if ambiguous_same_source_clue:
        return SelectionDecision(False, "과거 원문과 동일하다는 구체적 단서가 있으나 판본 구별 불가: 후보만 보류",
                                 coverage.register_text())
    return SelectionDecision(True, "이력 미확인 범위만으로 회차 또는 후보를 일괄 보류하지 않음",
                             coverage.register_text())
