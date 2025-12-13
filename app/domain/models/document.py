from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.chunk import Chunk
from app.domain.models.value_objects import ChunkId, NodeId, NodeType


class Document(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: NodeId
    title: str = Field(..., min_length=1, description="Document title")
    source_path: str = Field(..., min_length=1, description="Document source path")
    created_at: datetime = Field(default_factory=datetime.now, description="Document creation time")
    updated_at: datetime = Field(default_factory=datetime.now, description="Document update time")
    metadata: dict = Field(default_factory=dict, description="Document metadata")
    chunks: list[Chunk] = Field(default_factory=list, description="Document chunks")
    categories: list[str] = Field(default_factory=list, description="Document categories")
    tags: list[str] = Field(default_factory=list, description="Document tags")

    @property
    def node_type(self) -> NodeType:
        return NodeType.DOCUMENT

    def add_chunk(self, chunk: Chunk) -> "Document":
        if chunk not in self.chunks:
            new_chunks = self.chunks + [chunk]
            return self.model_copy(update={"chunks": new_chunks, "updated_at": datetime.now()})
        return self

    def remove_chunk(self, chunk_id: ChunkId) -> "Document":
        new_chunks = [chunk for chunk in self.chunks if chunk.id != chunk_id]
        return self.model_copy(update={"chunks": new_chunks, "updated_at": datetime.now()})

    def update_metadata(self, key: str, value: any) -> "Document":
        new_metadata = {**self.metadata, key: value}
        return self.model_copy(update={"metadata": new_metadata, "updated_at": datetime.now()})

    def add_category(self, category: str) -> "Document":
        if category not in self.categories:
            new_categories = self.categories + [category]
            return self.model_copy(update={"categories": new_categories, "updated_at": datetime.now()})
        return self

    def add_tag(self, tag: str) -> "Document":
        if tag not in self.tags:
            new_tags = self.tags + [tag]
            return self.model_copy(update={"tags": new_tags, "updated_at": datetime.now()})
        return self

    def to_dict(self) -> dict:
        return {
            "id": self.id.value,
            "title": self.title,
            "source_path": self.source_path,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "metadata": self.metadata,
            "categories": self.categories,
            "tags": self.tags,
            "chunk_count": len(self.chunks),
        }
