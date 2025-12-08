from app.domain.models import Node, NodeId
from app.domain.ports import GraphRepository, LLMGateway


class UpdateChunkUseCase:
    def __init__(self, graph_repository: GraphRepository, llm_gateway: LLMGateway):
        self.graph_repository = graph_repository
        self.llm_gateway = llm_gateway

    async def execute(self, chunk_id: str, new_content: str) -> None:
        node = await self.graph_repository.get_node(NodeId(value=chunk_id))

        if not node:
            raise ValueError(f"Chunk {chunk_id} not found")

        updated_properties = {**node.properties, "content": new_content}

        _ = await self.llm_gateway.generate_embedding(new_content)

        updated_node = Node(
            id=node.id,
            label=node.label,
            properties=updated_properties,
        )

        await self.graph_repository.update_node(updated_node)

        # TODO: 벡터 스토어에 업데이트
