from app.domain.models import NodeId
from app.domain.ports import GraphRepository


class DeleteRelationshipUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, source_id: str, target_id: str, rel_type: str) -> None:
        await self.graph_repository.delete_relationship(source_id=NodeId(value=source_id), target_id=NodeId(value=target_id), rel_type=rel_type)
