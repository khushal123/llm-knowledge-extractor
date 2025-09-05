from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.analysis_service import AnalysisService
from app.database import async_session


async def get_db():
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


def get_analysis_service(session: AsyncSession = Depends(get_db)) -> AnalysisService:
    """Dependency to get AnalysisService with injected database session"""
    return AnalysisService(session)
