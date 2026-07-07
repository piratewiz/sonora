from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import get_settings

# from app.api.v1 import api_router
from app.core.database import engine
# from app.core.exceptions import register_exception_handlers


settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # start
    yield
    # off
    await engine.dispose()
    
def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        lifespan=lifespan,
    )
    # app.include_router(api_router, prefix=settings.api_v1_prefix)
    # register_exception_handlers(app)
    
    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}
    
    return app

app = create_app()