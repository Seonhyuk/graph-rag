from fastapi import APIRouter, Query, status

from app.adapters.inbound.rest.dependencies import ChatWithKnowledgeDep, SearchKnowledgeDep
from app.application.dto import ChatRequest, ChatResponse, SearchRequest, SearchResponseDTO
from app.domain.models import SearchMethod

router = APIRouter()


@router.post("/", response_model=SearchResponseDTO, status_code=status.HTTP_200_OK, summary="지식 검색")
async def search_knowledge(request: SearchRequest, use_case: SearchKnowledgeDep = None):
    response = await use_case.execute(request)
    return response


@router.get("/simple", response_model=SearchResponseDTO, status_code=status.HTTP_200_OK, summary="간단 검색")
async def simple_search(
    q: str = Query(..., description="검색 쿼리", min_length=1),
    top_k: int = Query(5, description="최대 결과 개수", gt=0, le=20),
    use_case: SearchKnowledgeDep = None,
):
    request = SearchRequest(
        query=q,
        method=SearchMethod.AUTO,
        top_k=top_k,
    )

    response = await use_case.execute(request)
    return response


@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK, summary="지식 기반 채팅")
async def chat_with_knowledge(request: ChatRequest, use_case: ChatWithKnowledgeDep = None):
    response = await use_case.execute(request)
    return response
