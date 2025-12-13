import re
from pathlib import Path

from .base_parser import BaseDocumentParser


class MarkdownParser(BaseDocumentParser):
    SUPPORTED_EXTENSIONS = {".md", ".markdown"}

    def supports_format(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS

    async def extract_text(self, file_path: Path) -> str:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            return content

        except UnicodeDecodeError:
            try:
                with open(file_path, "r", encoding="cp949") as f:
                    content = f.read()
                return content
            except Exception as e:
                raise RuntimeError(f"Failed to read markdown file: {e}") from e
        except Exception as e:
            raise RuntimeError(f"Failed to extract text from Markdown: {e}") from e

    async def _extract_metadata(self, file_path: Path) -> dict:
        metadata = await super()._extract_metadata(file_path)

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            frontmatter = self._parse_frontmatter(content)

            if frontmatter:
                metadata.update(frontmatter)

            if "title" not in metadata:
                title = self._extract_title(content)
                if title:
                    metadata["title"] = title

            metadata["format"] = "Markdown"

        except Exception as e:
            metadata["error"] = f"Metadata extraction failed: {e}"

        return metadata

    def _parse_frontmatter(self, content: str) -> dict:
        frontmatter_pattern = r"^---\s*\n(.*?)\n---\s*\n"
        match = re.match(frontmatter_pattern, content, re.DOTALL)

        if not match:
            return {}

        yaml_content = match.group(1)
        metadata = {}

        for line in yaml_content.split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                key = key.strip()
                value = value.strip()

                if value.startswith("[") and value.endswith("]"):
                    value = [v.strip() for v in value[1:-1].split(",")]

                metadata[key] = value

        return metadata

    def _extract_title(self, content: str) -> str:
        title_pattern = r"^#\s+(.+)$"
        match = re.search(title_pattern, content, re.MULTILINE)

        if match:
            return match.group(1).strip()

        return ""

    async def extract_structured(self, file_path: Path) -> dict:
        content = await self.extract_text(file_path)

        sections = []
        current_section = None

        for line in content.split("\n"):
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)

            if heading_match:
                if current_section:
                    sections.append(current_section)

                level = len(heading_match.group(1))
                heading = heading_match.group(2)

                current_section = {"heading": heading, "level": level, "content": ""}
            elif current_section is not None:
                current_section["content"] += line + "\n"

        if current_section:
            sections.append(current_section)

        title = sections[0]["heading"] if sections and sections[0]["level"] == 1 else file_path.stem

        return {"title": title, "sections": sections}
