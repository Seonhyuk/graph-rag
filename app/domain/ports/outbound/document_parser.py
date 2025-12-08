from abc import ABC, abstractmethod
from pathlib import Path

from app.domain.models import Document


class DocumentParser(ABC):
    @abstractmethod
    async def parse(self, file_path: Path) -> Document:
        pass

    @abstractmethod
    async def extract_text(self, file_path: Path) -> str:
        pass

    @abstractmethod
    async def split_into_chunks(self, text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> list[str]:
        pass

    @abstractmethod
    def supports_format(self, file_path: Path) -> bool:
        pass
