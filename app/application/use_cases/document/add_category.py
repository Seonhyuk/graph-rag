from app.application.dto import AddCategoryRequest
from app.domain.models import Node, NodeId, NodeType, Relationship, RelationshipType
from app.domain.ports import GraphRepository


class AddCategoryUseCase:
    def __init__(self, graph_repository: GraphRepository):
        self.graph_repository = graph_repository

    async def execute(self, document_id: str, request: AddCategoryRequest) -> None:
        document_node = await self.graph_repository.get_node(NodeId(value=document_id))

        if not document_node:
            raise ValueError(f"Document {document_id} not found")

        category_id = NodeId(value=f"category-{request.category}")
        category_node = await self.graph_repository.get_node(category_id)

        if not category_node:
            category_node = Node(id=category_id, label=NodeType.CATEGORY.value, properties={"name": request.category})
            await self.graph_repository.save_node(category_node)

        belongs_to_rel = Relationship(source_id=NodeId(value=document_id), target_id=category_id, type=RelationshipType.BELONGS_TO)

        await self.graph_repository.save_relationship(belongs_to_rel)
