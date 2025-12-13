from neo4j import AsyncDriver, AsyncGraphDatabase

from app.adapters.outbound.neo4j.cypher_queries import CypherQueries
from app.domain.models import KnowledgeGraph, Node, NodeId, Relationship, SearchQuery, SearchResult
from app.domain.ports import GraphRepository
from app.infrastructure.config import app_config


class Neo4jAdapter(GraphRepository):
    def __init__(self):
        self.driver: AsyncDriver = AsyncGraphDatabase.driver(app_config.neo4j.uri, auth=(app_config.neo4j.username, app_config.neo4j.password))
        self.retriever = None

    async def initialize(self):
        async with self.driver.session(database=app_config.neo4j.database) as session:
            for constraint_query in CypherQueries.CREATE_CONSTRAINTS:
                await session.run(constraint_query)

            await session.run(
                CypherQueries.CREATE_VECTOR_INDEX.format(index_name=app_config.vector.vector_index_name),
                dimension=app_config.vector.dimension,
            )

    async def close(self):
        await self.driver.close()

    async def save_graph(self, graph: KnowledgeGraph):
        async with self.driver.session(database=app_config.neo4j.database) as session:
            for node in graph.nodes:
                await self._create_node_internal(session, node)

            for rel in graph.relationships:
                await self._create_relationship_internal(session, rel)

            return graph.id

    async def get_graph(self, graph_id: str) -> KnowledgeGraph | None:
        raise NotImplementedError("Use get_node or search instead")

    async def update_graph(self, graph_id: str, graph: KnowledgeGraph) -> None:
        raise NotImplementedError("Use update_node instead")

    async def delete_graph(self, graph_id: str) -> None:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            await session.run(CypherQueries.DELETE_ALL)

    async def save_node(self, node: Node) -> None:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            await self._create_node_internal(session, node)

    async def _create_node_internal(self, session, node: Node) -> None:
        properties = {"id": node.id.value, **node.properties}

        query = CypherQueries.CREATE_NODE.format(label=node.label)
        await session.run(query, properties=properties)

    async def get_node(self, node_id: NodeId) -> Node | None:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            result = await session.run(CypherQueries.GET_NODE, node_id=node_id.value)
            record = await result.single()

            if not record:
                return None

            neo4j_node = record["n"]
            properties = dict(neo4j_node)
            properties.pop("id", None)

            return Node(id=node_id, label=list(neo4j_node.labels)[0], properties=properties)

    async def update_node(self, node: Node) -> None:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            properties = {**node.properties}

            await session.run(CypherQueries.UPDATE_NODE, node_id=node.id, properties=properties)

    async def delete_node(self, node_id: NodeId) -> None:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            await session.run(CypherQueries.DELETE_NODE, node_id=node_id)

    async def save_relationship(self, relationship: Relationship) -> None:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            await self._create_relationship_internal(session, relationship)

    async def _create_relationship_internal(self, session, relationship: Relationship) -> None:
        query = CypherQueries.CREATE_RELATIONSHIP.format(rel_type=relationship.type.value)

        await session.run(query, source_id=relationship.source_id, target_id=relationship.target_id, properties=relationship.properties)

    async def delete_relationship(self, source_id: NodeId, target_id: NodeId, rel_type: str) -> None:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            query = CypherQueries.DELETE_RELATIONSHIP.format(rel_type=rel_type)

            await session.run(query, source_id=source_id, target_id=target_id)

    async def search(self, query: SearchQuery) -> list[SearchResult]:
        if not self.retriever:
            raise RuntimeError("Retriever not initialized. Call set_retriever() first")

        results = await self.retriever.search(query)
        return results

    def set_retriever(self, retriever):
        self.retriever = retriever

    async def execute_cypher(self, cypher_query: str, parameters: dict | None = None) -> list[dict]:
        async with self.driver.session(database=app_config.neo4j.database) as session:
            result = await session.run(cypher_query, parameters=parameters or {})
            records = await result.data()
            return records
