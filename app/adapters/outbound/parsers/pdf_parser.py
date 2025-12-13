from pathlib import Path

import pymupdf

from app.adapters.outbound.parsers.base_parser import BaseDocumentParser


class PDFParser(BaseDocumentParser):
    SUPPORTED_EXTENSIONS = {".pdf"}

    def supports_format(self, file_path: Path) -> bool:
        return file_path.suffix.lower() in self.SUPPORTED_EXTENSIONS

    async def extract_text(self, file_path: Path) -> str:
        try:
            doc = pymupdf.open(file_path)

            text_parts = []

            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()

                if text.strip():
                    text_parts.append(f"[Page {page_num + 1}]\n{text}")

            doc.close()

            full_text = "\n\n".join(text_parts)

            return full_text
        except Exception as e:
            raise RuntimeError(f"Failed to extract text from {file_path}: {e}") from e

    async def _extract_metadata(self, file_path: Path) -> dict:
        metadata = await super()._extract_metadata(file_path)

        try:
            doc = pymupdf.open(file_path)
            pdf_metadata = doc.metadata

            metadata.update(
                {
                    "title": pdf_metadata.get("title", file_path.stem),
                    "author": pdf_metadata.get("author", ""),
                    "subject": pdf_metadata.get("subject", ""),
                    "keywords": pdf_metadata.get("keywords", ""),
                    "creator": pdf_metadata.get("creator", ""),
                    "producer": pdf_metadata.get("producer", ""),
                    "page_count": len(doc),
                    "format": "PDF",
                }
            )

            doc.close()
        except Exception as e:
            metadata["error"] = f"Metadata extraction failed: {e}"

        return metadata

    async def extract_with_images(self, file_path: Path) -> dict:
        doc = pymupdf.open(file_path)

        text_parts = []
        images = []

        for page_num in range(len(doc)):
            page = doc[page_num]

            text = page.get_text()
            if text.strip():
                text_parts.append(f"[Page {page_num + 1}]\n{text}")

            image_list = page.get_images()
            for img in image_list:
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                images.append(image_bytes)

        doc.close()

        return {"text": "\n\n".join(text_parts), "images": images}
