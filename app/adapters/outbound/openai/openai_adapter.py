from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionSystemMessageParam, ChatCompletionUserMessageParam

from app.adapters.outbound.openai.prompts import PromptTemplates
from app.domain.models import EmbeddingVector
from app.domain.ports import LLMGateway
from app.infrastructure.config import app_config


class OpenAIAdapter(LLMGateway):
    def __init__(self):
        self.client = AsyncOpenAI(api_key=app_config.openai.api_key, timeout=60, max_retries=2)
        self.embedding_model = "text-embedding-3-small"
        self.prompts = PromptTemplates()

    async def generate_embedding(self, text: str) -> EmbeddingVector:
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        response = await self.client.embeddings.create(model=self.embedding_model, input=text, encoding_format="float")

        embedding_values = response.data[0].embedding

        return EmbeddingVector(values=embedding_values, dimension=len(embedding_values))

    async def generate_embeddings(self, texts: list[str]) -> list[EmbeddingVector]:
        if not texts:
            return []

        valid_texts = [t for t in texts if t and t.strip()]

        if not valid_texts:
            raise ValueError("All texts are empty")

        response = await self.client.embeddings.create(model=self.embedding_model, input=valid_texts, encoding_format="float")

        return [EmbeddingVector(values=item.embedding, dimension=len(item.embedding)) for item in response.data]

    async def rewrite_query(self, query: str, context: str = None) -> str:
        context_section = ""
        if context:
            context_section = self.prompts.QUERY_REWRITE_WITH_CONTEXT.format(context=context)

        prompt = self.prompts.QUERY_REWRITE.format(query=query, context_section=context_section)

        response = await self.client.chat.completions.create(
            model="gpt-5.1-mini", messages=[ChatCompletionUserMessageParam(content=prompt, role="user")], temperature=0, max_tokens=200
        )

        rewritten_query = response.choices[0].message.content.strip()
        return rewritten_query

    async def generate_cypher(self, query: str, schema: str) -> str:
        prompt = self.prompts.TEXT_TO_CYPHER.format(schema=schema, query=query)
        response = await self.client.chat.completions.create(
            model="gpt-5.1-mini",
            messages=[ChatCompletionUserMessageParam(content=prompt, role="user")],
            temperature=0,
            max_tokens=500,
        )

        cypher_query = response.choices[0].message.content.strip()

        if cypher_query.startswith("Cypher:"):
            cypher_query = cypher_query[len("Cypher:") :].strip()

        if cypher_query.startswith("```"):
            lines = cypher_query.split("\n")
            cypher_query = "\n".join(lines[1:-1])

        return cypher_query

    async def generate_answer(self, query: str, context: list[str], system_prompt: str = None) -> str:
        if system_prompt is None:
            system_prompt = self.prompts.RAG_SYSTEM_PROMPT

        context_text = "\n\n---\n\n".join([f"[문서 {i + 1}]\n{ctx}" for i, ctx in enumerate(context)])

        user_prompt = self.prompts.RAG_USER_PROMPT.format(context=context_text, query=query)

        response = await self.client.chat.completions.create(
            model="gpt-5.1",
            messages=[ChatCompletionSystemMessageParam(role="system", content=system_prompt), ChatCompletionUserMessageParam(role="user", content=user_prompt)],
            temperature=0,
            max_tokens=1000,
            reasoning_effort="minimal",
        )

        return response.choices[0].message.content.strip()
