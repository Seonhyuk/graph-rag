from app.domain.models import NodeId
from app.domain.ports import GraphRepository


class DeleteNodeUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, node_id) -> None:
        await self.graph_repository.delete_node(NodeId(value=node_id))
