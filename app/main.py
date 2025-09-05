from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine
from app.models.base import Base
from app.routes.analysis import router as analysis_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown


app = FastAPI(title="LLM Knowledge Extractor", version="1.0.0", lifespan=lifespan)

# Include routers
app.include_router(analysis_router)

