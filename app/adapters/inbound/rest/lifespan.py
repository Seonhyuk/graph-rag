from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.infrastructure import container


@asynccontextmanager
async def lifespan(app: FastAPI):
    await container.startup()

    yield

    await container.shutdown()
