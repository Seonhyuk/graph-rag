import json
import shutil
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.adapters.inbound.rest.dependencies import AddCategoryDep, AddTagDep, DeleteDocumentDep, GetDocumentDep, UpdateDocumentMetadataDep, UploadDocumentDep
from app.application.dto import (
    AddCategoryRequest,
    AddTagRequest,
    DocumentResponse,
    UpdateDocumentMetadataRequest,
    UploadDocumentRequest,
    UploadDocumentResponse,
)

router = APIRouter()


@router.post("/upload", response_model=UploadDocumentResponse, status_code=status.HTTP_201_CREATED, summary="문서 업로드")
async def upload_document(
    file: Annotated[UploadFile, File(description="업로드 할 문서 파일")],
    categories: Annotated[str | None, Form(description="카테고리 (쉼표 구분)")] = None,
    tags: Annotated[str | None, Form(description="태그 (쉼표 구분)")] = None,
    metadata: Annotated[str | None, Form(description="메타데이터(JSON)")] = None,
    use_case: UploadDocumentDep = None,
):
    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
        shutil.copyfileobj(file.file, tmp_file)
        tmp_path = tmp_file.name

    try:
        category_list = [c.strip() for c in categories.split(",")] if categories else []
        tag_list = [t.strip() for t in tags.split(",")] if tags else []

        metadata_dict = json.loads(metadata) if metadata else {}

        request = UploadDocumentRequest(file_path=tmp_path, categories=category_list, tags=tag_list, metadata=metadata_dict)

        response = await use_case.execute(request)
        return response
    finally:
        Path(tmp_path).unlink(missing_ok=True)


@router.get("/{document_id}", response_model=DocumentResponse, status_code=status.HTTP_200_OK, summary="문서 조회")
async def get_document(document_id: str, use_case: GetDocumentDep = None):
    response = await use_case.execute(document_id)

    if response is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Document not found: {document_id}")

    return response


@router.patch("/{document_id}/metadata", status_code=status.HTTP_204_NO_CONTENT, summary="메타데이터 업데이트")
async def update_document_metadata(document_id: str, request: UpdateDocumentMetadataRequest, use_case: UpdateDocumentMetadataDep = None):
    await use_case.execute(document_id, request)
    return None


@router.post("/{document_id}/categories", status_code=status.HTTP_204_NO_CONTENT, summary="카테고리 추가")
async def add_category(document_id: str, request: AddCategoryRequest, use_case: AddCategoryDep = None):
    await use_case.execute(document_id, request)
    return None


@router.post("/{document_id}/tags", status_code=status.HTTP_204_NO_CONTENT, summary="태그 추가")
async def add_tag(document_id: str, request: AddTagRequest, use_case: AddTagDep = None):
    await use_case.execute(document_id, request)
    return None


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT, summary="문서 삭제")
async def delete_document(document_id: str, use_case: DeleteDocumentDep = None):
    await use_case.execute(document_id)
    return None
