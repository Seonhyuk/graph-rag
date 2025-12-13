from app.adapters.outbound.neo4j import Neo4jAdapter, Neo4jRetriever
from app.adapters.outbound.openai import OpenAIAdapter
from app.adapters.outbound.parsers import ParserFactory
from app.application.use_cases import (
    AddCategoryUseCase,
    AddTagUseCase,
    CreateRelationshipUseCase,
    DeleteDocumentUseCase,
    DeleteNodeUseCase,
    DeleteRelationshipUseCase,
    GetDocumentUseCase,
    GetNodeUseCase,
    SearchKnowledgeUseCase,
    UpdateChunkUseCase,
    UpdateDocumentMetadataUseCase,
    UpdateNodeUseCase,
    UploadDocumentUseCase,
)
from app.domain.ports import DocumentParser, GraphRepository, LLMGateway
from app.infrastructure.config import app_config


class Providers:
    def __init__(self):
        self._neo4j_adapter: Neo4jAdapter | None = None
        self._openai_adapter: OpenAIAdapter | None = None
        self._parser_factory: ParserFactory | None = None
        self._neo4j_retriever: Neo4jRetriever | None = None

    def get_neo4j_adapter(self) -> Neo4jAdapter:
        if self._neo4j_adapter is None:
            self._neo4j_adapter = Neo4jAdapter()

        return self._neo4j_adapter

    def get_openai_adapter(self) -> OpenAIAdapter:
        if self._openai_adapter is None:
            self._openai_adapter = OpenAIAdapter()

        return self._openai_adapter

    def get_parser_factory(self) -> ParserFactory:
        if self._parser_factory is None:
            self._parser_factory = ParserFactory()

        return self._parser_factory

    def get_neo4j_retriever(self) -> Neo4jRetriever:
        if self._neo4j_retriever is None:
            neo4j_adapter = self.get_neo4j_adapter()
            llm_gateway = self.get_openai_adapter()

            self._neo4j_retriever = Neo4jRetriever(
                driver=neo4j_adapter.driver, llm_gateway=llm_gateway, vector_index_name=app_config.vector.vector_index_name, database=app_config.neo4j.database
            )

        return self._neo4j_retriever

    def get_graph_repository(self) -> GraphRepository:
        return self.get_neo4j_adapter()

    def get_llm_gateway(self) -> LLMGateway:
        return self.get_openai_adapter()

    def get_document_parser(self) -> DocumentParser:
        return self.get_parser_factory()

    def get_upload_document_use_case(self) -> UploadDocumentUseCase:
        return UploadDocumentUseCase(
            graph_repository=self.get_graph_repository(),
            llm_gateway=self.get_llm_gateway(),
            document_parser=self.get_document_parser(),
        )

    def get_get_document_use_case(self) -> GetDocumentUseCase:
        return GetDocumentUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_update_document_metadata_use_case(self) -> UpdateDocumentMetadataUseCase:
        return UpdateDocumentMetadataUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_add_category_use_case(self) -> AddCategoryUseCase:
        return AddCategoryUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_add_tag_use_case(self) -> AddTagUseCase:
        return AddTagUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_update_chunk_use_case(self) -> UpdateChunkUseCase:
        return UpdateChunkUseCase(
            graph_repository=self.get_graph_repository(),
            llm_gateway=self.get_llm_gateway(),
        )

    def get_delete_document_use_case(self) -> DeleteDocumentUseCase:
        return DeleteDocumentUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_search_knowledge_use_case(self) -> SearchKnowledgeUseCase:
        self.get_neo4j_retriever()

        return SearchKnowledgeUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_get_node_use_case(self) -> GetNodeUseCase:
        return GetNodeUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_update_node_use_case(self) -> UpdateNodeUseCase:
        return UpdateNodeUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_delete_node_use_case(self) -> DeleteNodeUseCase:
        return DeleteNodeUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_create_relationship_use_case(self) -> CreateRelationshipUseCase:
        return CreateRelationshipUseCase(
            graph_repository=self.get_graph_repository(),
        )

    def get_delete_relationship_use_case(self) -> DeleteRelationshipUseCase:
        return DeleteRelationshipUseCase(
            graph_repository=self.get_graph_repository(),
        )

    async def startup(self):
        neo4j_adapter = self.get_neo4j_adapter()
        await neo4j_adapter.initialize()

        self.get_neo4j_retriever()

    async def shutdown(self):
        if self._neo4j_adapter:
            await self._neo4j_adapter.close()
