from datetime import datetime
from pathlib import Path

from app.application.dto import UploadDocumentRequest, UploadDocumentResponse
from app.domain.models import Chunk, ChunkId, Document, KnowledgeGraph, Node, NodeId, NodeType, Relationship, RelationshipType
from app.domain.ports import DocumentParser, GraphRepository, LLMGateway


class UploadDocumentUseCase:
    def __init__(self, graph_repository: GraphRepository, llm_gateway: LLMGateway, document_parser: DocumentParser):
        self.graph_repository = graph_repository
        self.llm_gateway = llm_gateway
        self.document_parser = document_parser

    async def execute(self, request: UploadDocumentRequest) -> UploadDocumentResponse:
        """
        1. 문서 파싱
        2. 청크 분할
        3. 임베딩 생성
        4. 그래프 구축
        5. 저장
        """
        file_path = Path(request.file_path)

        if not self.document_parser.supports_format(file_path):
            raise ValueError(f"Unsupported file format: {file_path.suffix}")

        document = await self.document_parser.parse(file_path)

        for key, value in request.metadata.items():
            document = document.update_metadata(key, value)

        for category in request.categories:
            document = document.add_category(category)

        for tag in request.tags:
            document = document.add_tag(tag)

        text = await self.document_parser.extract_text(file_path)
        chunk_texts = await self.document_parser.split_into_chunks(text)

        chunks = []
        for idx, chunk_text in enumerate(chunk_texts):
            chunk = Chunk(
                id=ChunkId(value=f"{document.id.value}-chunk-{idx}"), document_id=document.id, content=chunk_text, chunk_index=idx, created_at=datetime.now()
            )

            embedding = await self.llm_gateway.generate_embedding(chunk_text)
            chunk = chunk.set_embedding(embedding)

            chunks.append(chunk)
            document = document.add_chunk(chunk)

        graph = await self._build_knowledge_graph(document)
        await self.graph_repository.save_graph(graph)

        return UploadDocumentResponse(
            document_id=document.id.value, title=document.title, chunk_count=len(chunks), message=f"Document uploaded successfully with {len(chunks)} chunks"
        )

    async def _build_knowledge_graph(self, document: Document) -> KnowledgeGraph:
        graph = KnowledgeGraph(id=f"graph-{document.id.value}")

        # Document node 생성
        document_node = Node(
            id=document.id,
            label=NodeType.DOCUMENT.value,
            properties={
                "title": document.title,
                "source_path": document.source_path,
                "created_at": document.created_at.isoformat(),
                "metadata": document.metadata,
            },
        )

        graph = graph.add_node(document_node)

        # Chunk node 생성 및 관계 설정
        for chunk in document.chunks:
            chunk_node = Node(
                id=NodeId(value=chunk.id.value),
                label=NodeType.CONTENT.value,
                properties={
                    "content": chunk.content,
                    "chunk_index": chunk.chunk_index,
                    "created_at": chunk.created_at.isoformat(),
                },
            )

            graph = graph.add_node(chunk_node)

            has_chunk_rel = Relationship(
                source_id=document.id, target_id=NodeId(value=chunk.id.value), type=RelationshipType.HAS_CHUNK, properties={"chunk_index": chunk.chunk_index}
            )

            graph = graph.add_relationship(has_chunk_rel)

        # Category node 생성 및 관계 설정
        for category in document.categories:
            category_id = NodeId(value=f"category-{category}")
            category_node = Node(id=category_id, label=NodeType.CATEGORY.value, properties={"name": category})

            graph = graph.add_node(category_node)

            belongs_to_rel = Relationship(source_id=document.id, target_id=category_id, type=RelationshipType.BELONGS_TO)

            graph = graph.add_relationship(belongs_to_rel)

        # Tag node 생성 및 관계 설정
        for tag in document.tags:
            tag_id = NodeId(value=f"tag-{tag}")
            tag_node = Node(id=tag_id, label=NodeType.TAG.value, properties={"name": tag})

            graph = graph.add_node(tag_node)

            related_to_rel = Relationship(source_id=document.id, target_id=tag_id, type=RelationshipType.RELATED_TO)

            graph = graph.add_relationship(related_to_rel)

        return graph
