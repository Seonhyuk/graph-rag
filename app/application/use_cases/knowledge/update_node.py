from app.application.dto import UpdateNodeRequest
from app.domain.models import Node, NodeId
from app.domain.ports import GraphRepository


class UpdateNodeUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, node_id: str, request: UpdateNodeRequest) -> None:
        existing_node = await self.graph_repository.get_node(NodeId(value=node_id))

        if not existing_node:
            raise ValueError(f"Node {node_id} does not exist")

        updated_properties = {**existing_node.properties, **request.properties}

        updated_node = Node(id=existing_node.id, label=existing_node.label, properties=updated_properties)

        await self.graph_repository.update_node(updated_node)
