from app.application.dto import AddTagRequest
from app.domain.models import Node, NodeId, NodeType, Relationship, RelationshipType
from app.domain.ports import GraphRepository


class AddTagUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, document_id: str, request: AddTagRequest):
        document_node = await self.graph_repository.get_node(NodeId(value=document_id))

        if not document_node:
            raise ValueError(f"Document {document_id} not found")

        tag_id = NodeId(value=request.tag)
        tag_node = await self.graph_repository.get_node(tag_id)

        if not tag_node:
            tag_node = Node(
                id=tag_id,
                label=NodeType.TAG.value,
                properties={"name": request.tag},
            )
            await self.graph_repository.save_node(tag_node)

        related_to_rel = Relationship(
            source_id=NodeId(value=document_id),
            target_id=tag_id,
            type=RelationshipType.RELATED_TO,
        )

        await self.graph_repository.save_relationship(related_to_rel)
