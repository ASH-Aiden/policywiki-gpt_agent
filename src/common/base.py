"""
Policy Intelligence

Collector Base Class
"""

from __future__ import annotations

from abc import ABC
from abc import abstractmethod

from .models import ReportMetadata


class BaseCollector(ABC):

    organization: str

    country: str

    language: str = "ko"

    @abstractmethod
    def collect(self) -> list[ReportMetadata]:
        """
        RSS / HTML / API에서
        ReportMetadata 리스트를 반환한다.
        """
        raise NotImplementedError
