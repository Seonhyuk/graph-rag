from app.application.dto import CreateRelationshipRequest, CreateRelationshipResponse
from app.domain.models import NodeId, Relationship, RelationshipType
from app.domain.ports import GraphRepository


class CreateRelationshipUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, request: CreateRelationshipRequest) -> CreateRelationshipResponse:
        source_node = await self.graph_repository.get_node(NodeId(value=request.source_node_id))
        target_node = await self.graph_repository.get_node(NodeId(value=request.target_node_id))

        if not source_node:
            raise ValueError(f"Source node {request.source_node_id} not found")
        if not target_node:
            raise ValueError(f"Target node {request.target_node_id} not found")

        relationship = Relationship(
            source_id=NodeId(value=request.source_node_id),
            target_id=NodeId(value=request.target_node_id),
            type=RelationshipType(request.type),
            properties=request.properties,
        )

        await self.graph_repository.save_relationship(relationship)

        return CreateRelationshipResponse(
            source_id=request.source_id, target_id=request.target_id, type=request.type, message="Relationship created Successfully"
        )
