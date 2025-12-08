from abc import ABC, abstractmethod

from app.domain.models import KnowledgeGraph, Node, NodeId, Relationship, SearchQuery, SearchResult


class GraphRepository(ABC):
    @abstractmethod
    async def save_graph(self, graph: KnowledgeGraph) -> str:
        pass

    @abstractmethod
    async def get_graph(self, graph_id: str) -> KnowledgeGraph | None:
        pass

    @abstractmethod
    async def update_graph(self, graph_id: str, graph: KnowledgeGraph) -> None:
        pass

    @abstractmethod
    async def delete_graph(self, graph_id: str) -> None:
        pass

    @abstractmethod
    async def save_node(self, node: Node) -> None:
        pass

    @abstractmethod
    async def get_node(self, node_id: NodeId) -> Node | None:
        pass

    @abstractmethod
    async def update_node(self, node: Node) -> None:
        pass

    @abstractmethod
    async def delete_node(self, node_id: NodeId) -> None:
        pass

    @abstractmethod
    async def save_relationship(self, relationship: Relationship) -> None:
        pass

    @abstractmethod
    async def delete_relationship(self, source_id: NodeId, target_id: NodeId, rel_type: str) -> None:
        pass

    @abstractmethod
    async def search(self, query: SearchQuery) -> list[SearchResult]:
        pass

    @abstractmethod
    async def execute_cypher(self, cypher_query: str, parameters: dict | None = None) -> list[dict]:
        pass
