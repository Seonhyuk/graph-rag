from abc import ABC, abstractmethod

from app.domain.models import EmbeddingVector


class LLMGateway(ABC):
    @abstractmethod
    async def generate_embedding(self, text: str) -> EmbeddingVector:
        pass

    @abstractmethod
    async def generate_embeddings(self, texts: list[str]) -> list[EmbeddingVector]:
        pass

    @abstractmethod
    async def rewrite_query(self, query: str, context: str = None) -> str:
        pass

    @abstractmethod
    async def generate_cypher(self, query: str, schema: str) -> str:
        pass

    @abstractmethod
    async def generate_answer(self, query: str, context: list[str], system_prompt: str = None) -> str:
        pass
