from pydantic import BaseModel, Field

from app.domain.models import Document


class UploadDocumentRequest(BaseModel):
    file_path: str = Field(..., description="파일 경로")
    metadata: dict = Field(default_factory=dict, description="메타데이터")
    categories: list[str] = Field(default_factory=list, description="카테고리 목록")
    tags: list[str] = Field(default_factory=list, description="태그 목록")


class UploadDocumentResponse(BaseModel):
    document_id: str = Field(..., description="생성된 문서 ID")
    title: str = Field(..., description="문서 제목")
    chunk_count: int = Field(..., description="청크 개수")
    message: str = Field(default="Document uploaded successfully")


class DocumentResponse(BaseModel):
    id: str
    title: str
    source_path: str
    created_at: str
    updated_at: str
    metadata: dict
    categories: list[str]
    tags: list[str]
    chunk_count: int

    @classmethod
    def from_domain(cls, doc: Document) -> "DocumentResponse":
        return cls(
            id=doc.id.value,
            title=doc.title,
            source_path=doc.source_path,
            created_at=doc.created_at.isoformat(),
            updated_at=doc.updated_at.isoformat(),
            metadata=doc.metadata,
            categories=doc.categories,
            tags=doc.tags,
            chunk_count=len(doc.chunks),
        )


class UpdateDocumentMetadataRequest(BaseModel):
    metadata: dict = Field(..., description="업데이트할 메타데이터")


class AddCategoryRequest(BaseModel):
    category: str = Field(..., min_length=1, description="카테고리명")


class AddTagRequest(BaseModel):
    tag: str = Field(..., min_length=1, description="태그명")
