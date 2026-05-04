import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from config import get_settings
from app.middleware import ProcessTimeHeaderMiddleware, RequestLoggingMiddleware
from app.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO)
    logging.getLogger("agent_gateway").info("Agent Gateway started")
    yield
    logging.getLogger("agent_gateway").info("Agent Gateway stopped")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.add_middleware(ProcessTimeHeaderMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.include_router(api_router)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logging.getLogger("agent_gateway").exception("Unhandled error: %s", exc)
        return JSONResponse(status_code=500, content={"detail": "internal server error"})

    return app


app = create_app()
