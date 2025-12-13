import hashlib
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

from app.domain.models import Chunk, ChunkId, Document, NodeId
from app.domain.ports import DocumentParser


class BaseDocumentParser(DocumentParser, ABC):
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    async def parse(self, file_path: Path) -> Document:
        if not file_path.exists():
            raise FileNotFoundError(f"File {file_path} does not exist")

        if not self.supports_format(file_path):
            raise ValueError(f"File {file_path} does not support format")

        text = await self.extract_text(file_path)
        metadata = await self._extract_metadata(file_path)

        doc_id = self._generate_document_id(file_path)
        title = metadata.get("title", file_path.stem)

        document = Document(
            id=NodeId(value=doc_id),
            title=title,
            source_path=str(file_path),
            created_at=datetime.now(),
            updated_at=datetime.now(),
            metadata=metadata,
        )

        chunk_texts = await self.split_into_chunks(text)

        for idx, chunk_text in enumerate(chunk_texts):
            chunk = Chunk(
                id=ChunkId(value=f"{doc_id}-chunk-{idx}"),
                document_id=document.id,
                content=chunk_text,
                chunk_index=idx,
                created_at=datetime.now(),
            )
            document = document.add_chunk(chunk)

        return document

    async def split_into_chunks(self, text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> list[str]:
        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]

            if end < text_length:
                last_period = chunk.rfind(".")
                last_newline = chunk.rfind("\n")
                last_boundary = max(last_period, last_newline)

                if last_boundary > chunk_size * 0.5:
                    chunk = chunk[: last_boundary + 1]
                    end = start + last_boundary + 1

            chunks.append(chunk.strip())
            start = end - chunk_overlap

        chunks = [c for c in chunks if c]
        return chunks

    @abstractmethod
    async def extract_text(self, file_path: Path) -> str:
        pass

    @abstractmethod
    def supports_format(self, file_path: Path) -> bool:
        pass

    async def _extract_metadata(self, file_path: Path) -> dict:
        stat = file_path.stat()

        return {
            "filename": file_path.name,
            "extension": file_path.suffix,
            "file_size": stat.st_size,
            "created_time": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        }

    def _generate_document_id(self, file_path: Path) -> str:
        hash_input = f"{file_path.name}-{file_path.stat().st_mtime}"
        hash_value = hashlib.md5(hash_input.encode()).hexdigest()[:8]

        return f"doc-{hash_value}"
