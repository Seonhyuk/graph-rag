from app.domain.models import NodeId
from app.domain.ports import GraphRepository


class DeleteDocumentUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, document_id: str) -> None:
        # 문서 삭제(관련 청크 및 관계 삭제)
        await self.graph_repository.delete_node(NodeId(value=document_id))
