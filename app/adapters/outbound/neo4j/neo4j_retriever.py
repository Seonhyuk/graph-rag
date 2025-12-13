from neo4j import AsyncDriver

from app.domain.models import SearchMethod, SearchQuery, SearchResult
from app.domain.ports import LLMGateway


class Neo4jRetriever:
    def __init__(self, driver: AsyncDriver, llm_gateway: LLMGateway, vector_index_name: str, database: str = "neo4j"):
        self.driver = driver
        self.llm_gateway = llm_gateway
        self.vector_index_name = vector_index_name
        self.database = database

    async def search(self, query: SearchQuery) -> list[SearchResult]:
        match query.method:
            case SearchMethod.VECTOR:
                return await self._vector_search(query)
            case SearchMethod.TEXT_TO_CYPHER:
                return await self._text_to_cypher_search(query)
            case SearchMethod.VECTOR_CYPHER:
                return await self._vector_cypher_search(query)
            case _:
                return await self._auto_search(query)

    async def _vector_search(self, query: SearchQuery) -> list[SearchResult]:
        query_embedding = await self.llm_gateway.generate_embedding(query.text)

        cypher = f"""
        CALL db.index.vector.queryNodes(
            '{self.vector_index_name}',
            {query.top_k},
            $query_embedding
        )
        YIELD node, score
        RETURN node.content as content, score, node.id as node_id
        """

        async with self.driver.session(database=self.database) as session:
            result = await session.run(cypher, query_embedding=query_embedding.values)
            records = await result.data()

            return [
                SearchResult(content=record["content"], score=record["score"], node_id=record["node_id"], metadata={"method": "vector"}) for record in records
            ]

    async def _text_to_cypher_search(self, query: SearchQuery) -> list[SearchResult]:
        schema = await self._get_graph_schema()

        cypher_query = await self.llm_gateway.generate_cypher(query=query.text, schema=schema)

        async with self.driver.session(database=self.database) as session:
            result = await session.run(cypher_query)
            records = await result.data()

            return [SearchResult(content=str(record), score=1.0, metadata={"method": "text_to_cypher", "cypher": cypher_query}) for record in records]

    async def _vector_cypher_search(self, query: SearchQuery) -> list[SearchResult]:
        vector_results = await self._vector_search(query)

        enriched_results = []

        async with self.driver.session(database=self.database) as session:
            for result in vector_results:
                cypher = """
                MATCH (chunk:Content {id: $chunk_id})<-[:HAS_CHUNK]-(doc:Document)
                OPTIONAL MATCH (doc)-[:BELONGS_TO]->(category:Category)
                OPTIONAL MATCH (doc)-[:RELATED_TO]->(tag:Tag)
                RETURN chunk, doc, collect(DISTINCT category.name) as categories, collect(DISTINCT tag.name) as tags
                """

                graph_result = await session.run(cypher, chunk_id=result.node_id)
                record = await graph_result.single()

                if record:
                    enriched_results.append(
                        SearchResult(
                            content=result.content,
                            score=result.score,
                            node_id=result.node_id,
                            metadata={
                                "method": "vector_cypher",
                                "document_title": record["doc"]["title"],
                                "categories": record["categories"],
                                "tags": record["tags"],
                            },
                        )
                    )

        return enriched_results

    async def _auto_search(self, query: SearchQuery) -> list[SearchResult]:
        raise NotImplementedError("auto_search not implemented")

    async def _get_graph_schema(self) -> str:
        cypher = """
        CALL db.schema.nodeTypeProperties()
        YIELD nodeType, propertyName, propertyTypes
        RETURN nodeType, collect(propertyName) as properties
        """

        async with self.driver.session(database=self.database) as session:
            result = await session.run(cypher)
            records = await result.data()

            schema_lines = []

            for record in records:
                schema_lines.append(f"Node: {record['nodeType']}, Properties: {record['properties']}")

            return "\n".join(schema_lines)
