from fastapi import APIRouter, HTTPException
from starlette import status

from app.adapters.inbound.rest.dependencies import CreateNodeDep, CreateRelationshipDep, DeleteNodeDep, DeleteRelationshipDep, GetNodeDep, UpdateNodeDep
from app.application.dto import CreateNodeRequest, CreateNodeResponse, CreateRelationshipRequest, CreateRelationshipResponse, NodeResponse, UpdateNodeRequest

router = APIRouter()


@router.post("/nodes", response_model=CreateNodeResponse, status_code=status.HTTP_201_CREATED, summary="노드 생성")
async def create_node(request: CreateNodeRequest, use_case: CreateNodeDep = None):
    response = await use_case.execute(request)
    return response


@router.get("/nodes/{node_id}", response_model=NodeResponse, status_code=status.HTTP_200_OK, summary="노드 조회")
async def get_node(node_id: str, use_case: GetNodeDep = None):
    response = await use_case.execute(node_id)

    if response is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Node not found: {node_id}")

    return response


@router.patch("/nodes/{node_id}", status_code=status.HTTP_204_NO_CONTENT, summary="노드 업데이트")
async def update_node(node_id: str, request: UpdateNodeRequest, use_case: UpdateNodeDep = None):
    await use_case.execute(node_id, request)
    return None


@router.delete("/nodes/{node_id}", status_code=status.HTTP_204_NO_CONTENT, summary="노드 삭제")
async def delete_node(node_id: str, use_case: DeleteNodeDep = None):
    await use_case.execute(node_id)
    return None


@router.post("/relationships", response_model=CreateRelationshipResponse, status_code=status.HTTP_201_CREATED, summary="관계 생성")
async def create_relationship(request: CreateRelationshipRequest, use_case: CreateRelationshipDep = None):
    response = await use_case.execute(request)
    return response


@router.delete("/relationships", status_code=status.HTTP_204_NO_CONTENT, summary="관계 삭제")
async def delete_relationship(source_id: str, target_id: str, rel_type: str, use_case: DeleteRelationshipDep = None):
    await use_case.execute(source_id, target_id, rel_type)
    return None
