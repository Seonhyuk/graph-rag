from abc import ABC, abstractmethod

from app.domain.models import Node, NodeId, Relationship, RelationshipType


class KnowledgeService(ABC):
    @abstractmethod
    async def create_node(self, node: Node) -> None:
        """
        노드 생성

        Args:
            node: 생성할 노드
        """
        pass

    @abstractmethod
    async def get_node(self, node_id: NodeId) -> Node | None:
        """
        노드 조회

        Args:
            node_id: 노드 ID

        Returns:
            노드 또는 None
        """
        pass

    @abstractmethod
    async def update_node(self, node: Node) -> None:
        """
        노드 업데이트

        Args:
            node: 업데이트할 노드
        """
        pass

    @abstractmethod
    async def delete_node(self, node_id: NodeId) -> None:
        """
        노드 삭제

        Args:
            node_id: 노드 ID
        """
        pass

    @abstractmethod
    async def create_relationship(self, relationship: Relationship) -> None:
        """
        관계 생성

        Args:
            relationship: 생성할 관계
        """
        pass

    @abstractmethod
    async def delete_relationship(self, source_id: NodeId, target_id: NodeId, rel_type: RelationshipType) -> None:
        """
        관계 삭제

        Args:
            source_id: 소스 노드 ID
            target_id: 타겟 노드 ID
            rel_type: 관계 타입
        """
        pass

    @abstractmethod
    async def get_neighbors(self, node_id: NodeId) -> list[Node]:
        """
        인접 노드 조회

        Args:
            node_id: 노드 ID

        Returns:
            인접 노드 리스트
        """
        pass
