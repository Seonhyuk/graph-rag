from uuid import uuid4

from app.application.dto import CreateNodeRequest, CreateNodeResponse
from app.domain.models import Node, NodeId
from app.domain.ports import GraphRepository


class CreateNodeUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, request: CreateNodeRequest) -> CreateNodeResponse:
        node_id = NodeId(value=f"{request.label.lower()}-{uuid4().hex[:8]}")

        node = Node(id=node_id, label=request.label, properties=request.properties)

        await self.graph_repository.save_node(node)

        return CreateNodeResponse(
            node_id=node_id.value,
            label=node.label,
            message="Node created successfully",
        )
