import os
from pathlib import Path

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


load_dotenv()


class Neo4jConfig(BaseModel):
    uri: str
    username: str
    password: str
    database: str


class VectorConfig(BaseModel):
    dimension: int = Field(default=1536, description="Vector embedding dimension")
    similarity_metric: str = Field(default="cosine", description="Similarity metric for vector search")
    vector_index_name: str = Field(default="content_embeddings")


class OpenAIConfig(BaseModel):
    api_key: str


class Settings(BaseSettings):
    neo4j: Neo4jConfig
    vector: VectorConfig
    openai: OpenAIConfig


def load_config_from_yaml(env: str = "local") -> dict:
    project_root = Path(__file__).parent.parent.parent
    config_path = project_root / "resources" / f"config-{env}.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, encoding="utf-8") as f:
        config_data = yaml.safe_load(f)

    config_data = _substitute_env_vars(config_data)

    return config_data


def _substitute_env_vars(data):
    if isinstance(data, dict):
        return {key: _substitute_env_vars(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [_substitute_env_vars(item) for item in data]
    elif isinstance(data, str) and data.startswith("${") and data.endswith("}"):
        env_var = data[2:-1]
        return os.getenv(env_var, data)
    return data


def get_settings(env: str | None = None) -> Settings:
    if env is None:
        env = os.getenv("ENV", "local")

    config_data = load_config_from_yaml(env)
    settings = Settings(**config_data)

    return settings


app_config: Settings = get_settings()
