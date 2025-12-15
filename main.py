import uvicorn
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.middleware.cors import CORSMiddleware

from app.adapters.inbound.rest.exception_handlers import (
    file_not_found_handler,
    generic_exception_handler,
    runtime_error_handler,
    validation_exception_handler,
    value_error_handler,
)
from app.adapters.inbound.rest.lifespan import lifespan
from app.adapters.inbound.rest.middleware import LoggingMiddleware
from app.adapters.inbound.rest.routers import document, health, search, knowledge
from app.infrastructure import container


def create_app() -> FastAPI:
    app = FastAPI(
        title="RAG Server",
        version="0.1.0",
        description="RAG System - Knowledge Graph based RAG API",
        docs_url="/docs",
        lifespan=lifespan,
    )

    container.init()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.add_middleware(LoggingMiddleware)

    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(ValueError, value_error_handler)
    app.add_exception_handler(FileNotFoundError, file_not_found_handler)
    app.add_exception_handler(RuntimeError, runtime_error_handler)
    app.add_exception_handler(Exception, generic_exception_handler)

    app.include_router(health.router, tags=["health"])
    app.include_router(document.router, prefix="/api/documents", tags=["document"])
    app.include_router(search.router, prefix="/api/search", tags=["search"])
    app.include_router(knowledge.router, prefix="/api/knowledge", tags=["knowledge"])

    return app


app = create_app()
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
