from app.application.dto import NodeResponse
from app.domain.models import NodeId
from app.domain.ports import GraphRepository


class GetNodeUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, node_id: str) -> NodeResponse | None:
        node = await self.graph_repository.get_node(NodeId(value=node_id))

        if not node:
            return None

        return NodeResponse.from_domain(node)
