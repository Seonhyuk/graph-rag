from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class NodeId(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: str = Field(..., min_length=1, description="Node ID")


class ChunkId(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: str = Field(..., min_length=1, description="Chunk ID")


class EmbeddingVector(BaseModel):
    model_config = ConfigDict(frozen=True)

    values: list[float] = Field(..., description="Embedding vector")
    dimension: int = Field(..., description="Dimension of the embedding vector")

    @field_validator("values")
    @classmethod
    def validate_dimension(cls, v, info):
        dimension = info.data.get("dimension")

        if dimension and len(v) != dimension:
            raise ValueError(f"Dimension of values {len(v)} does not match dimension {dimension}")

        return v


class NodeType(str, Enum):
    DOCUMENT = "document"
    CONTENT = "content"
    CATEGORY = "category"
    TAG = "tag"
    ENTITY = "entity"


class RelationshipType(str, Enum):
    HAS_CHUNK = "HAS_CHUNK"
    BELONGS_TO = "BELONGS_TO"
    RELATED_TO = "RELATED_TO"
    MENTIONS = "MENTIONS"
