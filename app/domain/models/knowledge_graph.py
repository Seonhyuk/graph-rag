from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.value_objects import NodeId, RelationshipType


class Node(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: NodeId
    label: str = Field(..., description="Node label(타입)")
    properties: dict = Field(default_factory=dict, description="Node properties")

    def to_dict(self) -> dict:
        return {
            "id": self.id.value,
            "label": self.label,
            "properties": self.properties,
        }


class Relationship(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    source_id: NodeId
    target_id: NodeId
    type: RelationshipType
    properties: dict = Field(default_factory=dict, description="Relationship properties")

    def to_dict(self) -> dict:
        return {
            "source_id": self.source_id.value,
            "target_id": self.target_id.value,
            "type": self.type.value,
            "properties": self.properties,
        }


class KnowledgeGraph(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: str = Field(..., description="Knowledge graph ID")
    nodes: list[Node] = Field(default_factory=list, description="List of nodes")
    relationships: list[Relationship] = Field(default_factory=list, description="List of relationships")
    created_at: datetime = Field(default_factory=datetime.now, description="Knowledge graph creation time")
    updated_at: datetime = Field(default_factory=datetime.now, description="Knowledge graph update time")

    def add_node(self, node: Node) -> "KnowledgeGraph":
        if not any(n.id == node.id for n in self.nodes):
            new_nodes = self.nodes + [node]
            return self.model_copy(update={"nodes": new_nodes, "updated_at": datetime.now()})
        return self

    def remove_node(self, node_id: NodeId) -> "KnowledgeGraph":
        new_nodes = [n for n in self.nodes if n.id != node_id]
        new_relationships = [r for r in self.relationships if r.source_id != node_id and r.target_id != node_id]
        return self.model_copy(
            update={"nodes": new_nodes, "relationships": new_relationships, "updated_at": datetime.now()}
        )

    def add_relationship(self, relationship: Relationship) -> "KnowledgeGraph":
        source_exists = any(n.id == relationship.source_id for n in self.nodes)
        target_exists = any(n.id == relationship.target_id for n in self.nodes)

        if not source_exists or not target_exists:
            raise ValueError("Source or target node does not exist")

        duplicate = any(
            r.source_id == relationship.source_id
            and r.target_id == relationship.target_id
            and r.type == relationship.type
            for r in self.relationships
        )

        if not duplicate:
            new_relationships = self.relationships + [relationship]
            return self.model_copy(update={"relationships": new_relationships, "updated_at": datetime.now()})

        return self

    def get_node(self, node_id: NodeId) -> Node | None:
        return next((n for n in self.nodes if n.id == node_id), None)

    def get_neighbors(self, node_id: NodeId) -> list[Node]:
        neighbor_ids = set()
        for rel in self.relationships:
            if rel.source_id == node_id:
                neighbor_ids.add(rel.target_id)
            elif rel.target_id == node_id:
                neighbor_ids.add(rel.source_id)

        return [n for n in self.nodes if n.id in neighbor_ids]

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nodes": [n.to_dict() for n in self.nodes],
            "relationships": [r.to_dict() for r in self.relationships],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
