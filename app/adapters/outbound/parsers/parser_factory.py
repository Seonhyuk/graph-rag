from pathlib import Path

from app.domain.models import Document
from app.domain.ports.outbound import DocumentParser

from .markdown_parser import MarkdownParser
from .pdf_parser import PDFParser
from .text_parser import TextParser


class ParserFactory(DocumentParser):
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self._parsers = {
            "pdf": PDFParser(chunk_size, chunk_overlap),
            "markdown": MarkdownParser(chunk_size, chunk_overlap),
            "text": TextParser(chunk_size, chunk_overlap),
        }

    def _get_parser(self, file_path: Path) -> DocumentParser:
        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            return self._parsers["pdf"]
        elif suffix in {".md", ".markdown"}:
            return self._parsers["markdown"]
        elif suffix in {".txt", ".text"}:
            return self._parsers["text"]
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    async def parse(self, file_path: Path) -> Document:
        parser = self._get_parser(file_path)
        return await parser.parse(file_path)

    async def extract_text(self, file_path: Path) -> str:
        parser = self._get_parser(file_path)
        return await parser.extract_text(file_path)

    async def split_into_chunks(self, text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> list[str]:
        return await self._parsers["text"].split_into_chunks(text, chunk_size, chunk_overlap)

    def supports_format(self, file_path: Path) -> bool:
        try:
            self._get_parser(file_path)
            return True
        except ValueError:
            return False

    def get_supported_formats(self) -> list[str]:
        formats = [".pdf", ".md", ".markdown", ".txt", ".text"]
        return formats
