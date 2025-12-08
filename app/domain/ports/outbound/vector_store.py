from abc import ABC, abstractmethod

from app.domain.models import ChunkId, EmbeddingVector


class VectorStore(ABC):
    @abstractmethod
    async def save_embedding(self, chunk_id: ChunkId, embedding: EmbeddingVector) -> None:
        pass

    @abstractmethod
    async def get_embedding(self, chunk_id: ChunkId) -> EmbeddingVector | None:
        pass

    @abstractmethod
    async def delete_embedding(self, chunk_id: ChunkId) -> None:
        pass

    @abstractmethod
    async def similarity_search(self, query_embedding: EmbeddingVector, top_k: int = 5, filters: dict = None) -> list[tuple[ChunkId, float]]:
        pass

    @abstractmethod
    async def create_index(self, index_name: str, dimension: int) -> None:
        pass
