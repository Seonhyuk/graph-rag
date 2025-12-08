from uuid import uuid4

from app.application.dto import ChatRequest, ChatResponse, SearchResultDTO
from app.domain.models import SearchMethod, SearchQuery
from app.domain.ports import GraphRepository, LLMGateway


class ChatWithKnowledgeUseCase:
    def __init__(self, graph_repository: GraphRepository, llm_gateway: LLMGateway):
        self.graph_repository = graph_repository
        self.llm_gateway = llm_gateway

    async def execute(self, request: ChatRequest) -> ChatResponse:
        rewritten_query = await self.llm_gateway.rewrite_query(request.message)

        query = SearchQuery(
            text=rewritten_query,
            method=SearchMethod.AUTO,
            top_k=request.top_k,
        )
        search_results = await self.graph_repository.search(query)

        context = [result.content for result in search_results]

        # TODO: 시스템 프롬프트 작성
        system_prompt = ""

        answer = await self.llm_gateway.generate_answer(query=request.message, context=context, system_prompt=system_prompt)

        conversation_id = request.conversation_id or str(uuid4())

        return ChatResponse(
            answer=answer,
            sources=[
                SearchResultDTO(content=result.content, score=result.score, metadata=result.metadata, node_id=result.node_id) for result in search_results
            ],
            rewritten_query=rewritten_query,
            conversation_id=conversation_id,
        )
