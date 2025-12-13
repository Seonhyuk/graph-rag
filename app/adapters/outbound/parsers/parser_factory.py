# adapters/outbound/parsers/parser_factory.py
from pathlib import Path

from app.domain.ports.outbound import DocumentParser

from .markdown_parser import MarkdownParser
from .pdf_parser import PDFParser
from .text_parser import TextParser


class ParserFactory:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self._parsers = {
            "pdf": PDFParser(chunk_size, chunk_overlap),
            "markdown": MarkdownParser(chunk_size, chunk_overlap),
            "text": TextParser(chunk_size, chunk_overlap),
        }

    def get_parser(self, file_path: Path) -> DocumentParser:
        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            return self._parsers["pdf"]
        elif suffix in {".md", ".markdown"}:
            return self._parsers["markdown"]
        elif suffix in {".txt", ".text"}:
            return self._parsers["text"]
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    def supports_format(self, file_path: Path) -> bool:
        try:
            self.get_parser(file_path)
            return True
        except ValueError:
            return False

    def get_supported_formats(self) -> list[str]:
        formats = [".pdf", ".md", ".markdown", ".txt", ".text"]
        return formats
