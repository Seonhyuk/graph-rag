from pydantic import BaseModel, Field

from app.domain.models import Node


class CreateNodeRequest(BaseModel):
    label: str = Field(..., description="노드 레이블")
    properties: dict = Field(default_factory=dict, description="노드 속성")


class CreateNodeResponse(BaseModel):
    node_id: str = Field(..., description="생성된 노드 ID")
    label: str
    message: str = Field(default="Node created successfully")


class NodeResponse(BaseModel):
    id: str
    label: str
    properties: dict

    @classmethod
    def from_domain(cls, node: Node) -> "NodeResponse":
        return cls(
            id=node.id.value,
            label=node.label,
            properties=node.properties,
        )


class UpdateNodeRequest(BaseModel):
    properties: dict = Field(..., description="업데이트할 속성")


class CreateRelationshipRequest(BaseModel):
    source_id: str = Field(..., description="소스 노드 ID")
    target_id: str = Field(..., description="타겟 노드 ID")
    type: str = Field(..., description="관계 타입")
    properties: dict = Field(default_factory=dict, description="관계 속성")


class CreateRelationshipResponse(BaseModel):
    source_id: str
    target_id: str
    type: str
    message: str = Field(default="Relationship created successfully")
