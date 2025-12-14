from fastapi import APIRouter

from app.infrastructure import container

router = APIRouter()


@router.get("/")
async def health():
    return {"status": "ok"}


@router.get("/health-check")
async def health_check():
    neo4j_status = "healthy"
    try:
        repo = container.providers.get_graph_repository()
        await repo.execute_cypher("RETURN 1")
    except Exception as e:
        neo4j_status = f"unhealthy: {str(e)}"

    return {"status": neo4j_status}
