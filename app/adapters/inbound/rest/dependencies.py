from typing import Annotated

from fastapi import Depends

from app.application.use_cases import (
    AddCategoryUseCase,
    AddTagUseCase,
    ChatWithKnowledgeUseCase,
    CreateNodeUseCase,
    CreateRelationshipUseCase,
    DeleteDocumentUseCase,
    DeleteNodeUseCase,
    DeleteRelationshipUseCase,
    GetDocumentUseCase,
    GetNodeUseCase,
    SearchKnowledgeUseCase,
    UpdateDocumentMetadataUseCase,
    UpdateNodeUseCase,
    UploadDocumentUseCase,
)
from app.infrastructure import container


def get_upload_document_use_case():
    return container.providers.get_upload_document_use_case()


def get_get_document_use_case():
    return container.providers.get_get_document_use_case()


def get_update_document_metadata_use_case():
    return container.providers.get_update_document_metadata_use_case()


def get_add_category_use_case():
    return container.providers.get_add_category_use_case()


def get_add_tag_use_case():
    return container.providers.get_add_tag_use_case()


def get_delete_document_use_case():
    return container.providers.get_delete_document_use_case()


def get_search_knowledge_use_case():
    return container.providers.get_search_knowledge_use_case()


def get_chat_with_knowledge_use_case():
    return container.providers.get_chat_with_knowledge_use_case()


def get_create_node_use_case():
    return container.providers.get_create_node_use_case()


def get_get_node_use_case():
    return container.providers.get_get_node_use_case()


def get_update_node_use_case():
    return container.providers.get_update_node_use_case()


def get_delete_node_use_case():
    return container.providers.get_delete_node_use_case()


def get_create_relationship_use_case():
    return container.providers.get_create_relationship_use_case()


def get_delete_relationship_use_case():
    return container.providers.get_delete_relationship_use_case()


UploadDocumentDep = Annotated[UploadDocumentUseCase, Depends(get_upload_document_use_case)]
GetDocumentDep = Annotated[GetDocumentUseCase, Depends(get_get_document_use_case)]
UpdateDocumentMetadataDep = Annotated[UpdateDocumentMetadataUseCase, Depends(get_update_document_metadata_use_case)]
AddCategoryDep = Annotated[AddCategoryUseCase, Depends(get_add_category_use_case)]
AddTagDep = Annotated[AddTagUseCase, Depends(get_add_tag_use_case)]
DeleteDocumentDep = Annotated[DeleteDocumentUseCase, Depends(get_delete_document_use_case)]
SearchKnowledgeDep = Annotated[SearchKnowledgeUseCase, Depends(get_search_knowledge_use_case)]
ChatWithKnowledgeDep = Annotated[ChatWithKnowledgeUseCase, Depends(get_chat_with_knowledge_use_case)]
CreateNodeDep = Annotated[CreateNodeUseCase, Depends(get_create_node_use_case)]
GetNodeDep = Annotated[GetNodeUseCase, Depends(get_get_node_use_case)]
UpdateNodeDep = Annotated[UpdateNodeUseCase, Depends(get_update_node_use_case)]
DeleteNodeDep = Annotated[DeleteNodeUseCase, Depends(get_delete_node_use_case)]
CreateRelationshipDep = Annotated[CreateRelationshipUseCase, Depends(get_create_relationship_use_case)]
DeleteRelationshipDep = Annotated[DeleteRelationshipUseCase, Depends(get_delete_relationship_use_case)]
