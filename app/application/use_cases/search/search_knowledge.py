from app.application.dto import SearchRequest, SearchResponseDTO
from app.domain.models import SearchQuery, SearchResponse
from app.domain.ports import GraphRepository


class SearchKnowledgeUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, request: SearchRequest) -> SearchResponseDTO:
        query = SearchQuery(
            text=request.query,
            method=request.method,
            top_k=request.top_k,
            filters=request.filters,
        )

        results = await self.graph_repository.search(query)

        response = SearchResponse(
            query=request.query,
            method_used=request.method.value,
            results=results,
            total_count=len(results),
        )

        return SearchResponseDTO.from_domain(response)
