from enum import Enum

from pydantic import BaseModel, Field


class SearchMethod(str, Enum):
    AUTO = "auto"
    VECTOR = "vector"
    TEXT_TO_CYPHER = "text_to_cypher"
    VECTOR_CYPHER = "vector_cypher"


class SearchQuery(BaseModel):
    text: str = Field(..., min_length=1, description="Search query text")
    method: SearchMethod = Field(default=SearchMethod.AUTO, description="Search method")
    top_k: int = Field(default=5, gt=0, description="Number of results to return")
    filters: dict = Field(default_factory=dict, description="Filters for search")


class SearchResult(BaseModel):
    content: str = Field(..., description="Search result content")
    score: float = Field(..., ge=0.0, le=1.0, description="Search result score")
    metadata: dict = Field(default_factory=dict, description="Search result metadata")
    node_id: str | None = Field(default=None, description="Search result node ID")

    def to_dict(self) -> dict:
        return {
            "content": self.content,
            "score": self.score,
            "metadata": self.metadata,
            "node_id": self.node_id,
        }


class SearchResponse(BaseModel):
    query: str = Field(..., description="Search query")
    method_used: str = Field(..., description="Search method used")
    results: list[SearchResult] = Field(..., description="Search results")
    total_count: int = Field(..., description="Total number of results")

    def to_dict(self) -> dict:
        return {
            "query": self.query,
            "method_used": self.method_used,
            "results": [r.to_dict() for r in self.results],
            "total_count": self.total_count,
        }
