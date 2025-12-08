from abc import ABC, abstractmethod

from app.domain.models import SearchQuery, SearchResponse


class SearchService(ABC):
    @abstractmethod
    async def search(self, query: SearchQuery) -> SearchResponse:
        """
        지식 검색

        Args:
            query: 검색 쿼리

        Returns:
            검색 응답
        """
        pass

    @abstractmethod
    async def simple_search(self, query_text: str, top_k: int = 5) -> SearchResponse:
        """
        기본 검색

        Args:
            query_text: 검색 텍스트
            top_k: 상위 K개 결과

        Returns:
            검색 응답
        """
        pass

    @abstractmethod
    async def vector_search(self, query_text: str, top_k: int = 5) -> SearchResponse:
        """
        벡터 검색

        Args:
            query_text: 검색 텍스트
            top_k: 상위 K개 결과

        Returns:
            검색 응답
        """
        pass

    @abstractmethod
    async def structured_search(self, query_text: str, filters: dict = None) -> SearchResponse:
        """
        구조적 검색 (Text-to-Cypher)

        Args:
            query_text: 검색 텍스트
            filters: 필터 조건

        Returns:
            검색 응답
        """
        pass
