from datetime import datetime

from pydantic import ConfigDict, Field

from app.domain.models.base import BaseModel
from app.domain.models.types import ChunkId, EmbeddingVector, NodeId, NodeType


class Chunk(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: ChunkId
    document_id: NodeId
    content: str = Field(..., min_length=1, description="Chunk content")
    chunk_index: int = Field(..., ge=0, description="Chunk index")
    embedding: EmbeddingVector | None = Field(default=None, description="Chunk embedding")
    metadata: dict = Field(default_factory=dict, description="Chunk metadata")
    created_at: datetime = Field(default_factory=datetime.now, description="Chunk creation time")

    @property
    def node_type(self) -> NodeType:
        return NodeType.CONTENT

    def set_embedding(self, embedding: EmbeddingVector) -> "Chunk":
        return self.model_copy(update={"embedding": embedding})

    def update_content(self, new_content: str) -> "Chunk":
        if not new_content:
            raise ValueError("New content cannot be empty")
        return self.model_copy(update={"content": new_content, "embedding": None})

    def to_dict(self) -> dict:
        return {
            "id": self.id.value,
            "document_id": self.document_id.value,
            "content": self.content,
            "chunk_index": self.chunk_index,
            "has_embedding": self.embedding is not None,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat(),
        }
