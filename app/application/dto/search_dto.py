from pydantic import BaseModel, Field

from app.domain.models import SearchMethod
from app.domain.models import SearchResponse as DomainSearchResponse


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="검색 쿼리")
    method: SearchMethod = Field(default=SearchMethod.AUTO, description="검색 방식")
    top_k: int = Field(default=5, gt=0, le=20, description="최대 결과 개수")
    filters: dict = Field(default_factory=dict, description="필터 조건")


class SearchResultDTO(BaseModel):
    content: str
    score: float
    metadata: dict
    node_id: str | None = None


class SearchResponseDTO(BaseModel):
    query: str
    method_used: str
    results: list[SearchResultDTO]
    total_count: int

    @classmethod
    def from_domain(cls, response: DomainSearchResponse) -> "SearchResponseDTO":
        return cls(
            query=response.query,
            method_used=response.method_used,
            results=[
                SearchResultDTO(content=result.content, score=result.score, metadata=result.metadata, node_id=result.node_id) for result in response.results
            ],
            total_count=response.total_count,
        )


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="사용자 메시지")
    conversation_id: str | None = Field(default=None, description="대화 ID")
    top_k: int = Field(default=5, gt=0, description="검색 결과 개수")


class ChatResponse(BaseModel):
    answer: str = Field(..., description="생성된 답변")
    sources: list[SearchResultDTO] = Field(..., description="참고 소스")
    rewritten_query: str | None = Field(default=None, description="재작성된 쿼리")
    conversation_id: str = Field(..., description="대화 ID")
