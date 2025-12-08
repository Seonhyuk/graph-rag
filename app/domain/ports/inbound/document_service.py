from abc import ABC, abstractmethod
from pathlib import Path

from app.domain.models import Document


class DocumentService(ABC):
    @abstractmethod
    async def upload_document(self, file_path: Path, metadata: dict = None) -> str:
        """
        문서 업로드 및 그래프 변환

        Args:
            file_path: 업로드할 파일 경로
            metadata: 추가 메타데이터

        Returns:
            생성된 문서 ID
        """
        pass

    @abstractmethod
    async def get_document(self, document_id: str) -> Document | None:
        """
        문서 조회

        Args:
            document_id: 문서 ID

        Returns:
            문서 또는 None
        """
        pass

    @abstractmethod
    async def update_document_metadata(self, document_id: str, metadata: dict) -> None:
        """
        문서 메타데이터 업데이트

        Args:
            document_id: 문서 ID
            metadata: 업데이트할 메타데이터
        """
        pass

    @abstractmethod
    async def delete_document(self, document_id: str) -> None:
        """
        문서 삭제

        Args:
            document_id: 문서 ID
        """
        pass

    @abstractmethod
    async def add_category(self, document_id: str, category: str) -> None:
        """
        문서에 카테고리 추가

        Args:
            document_id: 문서 ID
            category: 카테고리명
        """
        pass

    @abstractmethod
    async def add_tag(self, document_id: str, tag: str) -> None:
        """
        문서에 태그 추가

        Args:
            document_id: 문서 ID
            tag: 태그명
        """
        pass
