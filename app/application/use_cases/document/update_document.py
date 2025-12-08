from app.application.dto import UpdateDocumentMetadataRequest
from app.domain.models import Node, NodeId
from app.domain.ports import GraphRepository


class UpdateDocumentMetadataUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, document_id: str, request: UpdateDocumentMetadataRequest) -> None:
        node = await self.graph_repository.get_node(NodeId(value=document_id))

        if not node:
            raise ValueError(f"Document {document_id} not found")

        updated_properties = {**node.properties}
        existing_metadata = updated_properties.get("metadata", {})
        updated_properties["metadata"] = {**existing_metadata, **request.metadata}

        updated_node = Node(id=node.id, label=node.label, properties=updated_properties)

        await self.graph_repository.update_node(updated_node)
