from pathlib import Path

from .base_parser import BaseDocumentParser


class TextParser(BaseDocumentParser):
    SUPPORTED_EXTENSIONS = {".txt", ".text"}

    def supports_format(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS

    async def extract_text(self, file_path: Path) -> str:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            return content

        except UnicodeDecodeError:
            encodings = ["cp949", "euc-kr", "latin-1"]

            for encoding in encodings:
                try:
                    with open(file_path, "r", encoding=encoding) as f:
                        content = f.read()
                    return content
                except UnicodeDecodeError:
                    continue

            raise RuntimeError("Failed to decode text file with any encoding") from None
        except Exception as e:
            raise RuntimeError(f"Failed to extract text: {e}") from e

    async def _extract_metadata(self, file_path: Path) -> dict:
        metadata = await super()._extract_metadata(file_path)

        try:
            text = await self.extract_text(file_path)

            metadata.update(
                {
                    "title": file_path.stem,
                    "format": "Plain Text",
                    "char_count": len(text),
                    "line_count": len(text.split("\n")),
                    "word_count": len(text.split()),
                }
            )

        except Exception as e:
            metadata["error"] = f"Metadata extraction failed: {e}"

        return metadata
