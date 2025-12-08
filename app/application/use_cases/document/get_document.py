from app.application.dto import DocumentResponse
from app.domain.models import NodeId
from app.domain.ports import GraphRepository


class GetDocumentUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, document_id: str) -> DocumentResponse | None:
        # 그래프에서 문서 노드 조회
        node = await self.graph_repository.get_node(NodeId(value=document_id))

        if not node:
            return None

        return DocumentResponse(
            id=node.id.value,
            title=node.properties.get("title", ""),
            source_path=node.properties.get("source_path", ""),
            created_at=node.properties.get("created_at", ""),
            updated_at=node.properties.get("updated_at", ""),
            metadata=node.properties.get("metadata", ""),
            categories=[],
            tags=[],
            chunk_count=0,
        )
