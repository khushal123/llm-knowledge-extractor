from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.models.analysis import Analysis
from app.schemas.analysis import AnalysisCreate, AnalysisResponse
from app.services.llm_factory import LLMServiceFactory


class LLMAnalysisError(Exception):
    """Raised when LLM analysis fails"""

    pass


class AnalysisService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.llm_service = LLMServiceFactory.create_llm_service()

    async def create_analysis(self, analysis_data: AnalysisCreate) -> AnalysisResponse:
        """
        Process text through LLM and save analysis to database
        """
        # Analyze text with LLM (includes keyword extraction)
        llm_response = await self.llm_service.analyze_text(analysis_data.text)

        # Create analysis record using transaction
        async with self.session.begin():
            if not llm_response.success:
                # LLM analysis failed, save only error metadata
                analysis = Analysis(
                    original_text=analysis_data.text,
                    title=None,
                    summary="Analysis failed",
                    topics=[],
                    sentiment="",
                    keywords=[],
                    extra_metadata={
                        "llm_success": False,
                        "llm_error": llm_response.error,
                        "text_length": len(analysis_data.text),
                        "word_count": len(analysis_data.text.split()),
                    },
                )
                self.session.add(analysis)
                await self.session.flush()
                await self.session.refresh(analysis)
                raise LLMAnalysisError(f"LLM analysis failed: {llm_response.error}")
            else:
                # Create successful analysis record
                analysis = Analysis(
                    original_text=analysis_data.text,
                    title=llm_response.title,
                    summary=llm_response.summary,
                    topics=llm_response.topics,
                    sentiment=llm_response.sentiment,
                    keywords=llm_response.keywords,
                    extra_metadata={
                        "llm_success": llm_response.success,
                        "llm_error": llm_response.error,
                        "text_length": len(analysis_data.text),
                        "word_count": len(analysis_data.text.split()),
                    },
                )

                self.session.add(analysis)
                await self.session.flush()
                await self.session.refresh(analysis)
                return AnalysisResponse(
                    id=analysis.id,
                    created_at=analysis.created_at,
                    updated_at=analysis.updated_at,
                    original_text=analysis.original_text,
                    title=analysis.title,
                    summary=analysis.summary,
                    topics=analysis.topics,
                    sentiment=analysis.sentiment,
                    keywords=analysis.keywords,
                    extra_metadata=analysis.extra_metadata,
                )

    async def search_analyses(
        self,
        topic: Optional[str] = None,
        keyword: Optional[str] = None,
        sentiment: Optional[str] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[List[AnalysisResponse], int]:
        """
        Search analyses by topic, keyword, or sentiment
        """
        query = select(Analysis)

        # Apply filters
        if topic:
            # Search in topics JSON array (case-insensitive)
            query = query.where(
                or_(
                    Analysis.topics.op("JSON_EXTRACT")("$[0]").like(
                        f"%{topic.lower()}%"
                    ),
                    Analysis.topics.op("JSON_EXTRACT")("$[1]").like(
                        f"%{topic.lower()}%"
                    ),
                    Analysis.topics.op("JSON_EXTRACT")("$[2]").like(
                        f"%{topic.lower()}%"
                    ),
                )
            )

        if keyword:
            # Search in keywords JSON array (case-insensitive)
            query = query.where(
                or_(
                    Analysis.keywords.op("JSON_EXTRACT")("$[0]").like(
                        f"%{keyword.lower()}%"
                    ),
                    Analysis.keywords.op("JSON_EXTRACT")("$[1]").like(
                        f"%{keyword.lower()}%"
                    ),
                    Analysis.keywords.op("JSON_EXTRACT")("$[2]").like(
                        f"%{keyword.lower()}%"
                    ),
                )
            )

        if sentiment:
            query = query.where(Analysis.sentiment == sentiment.lower())

        # Get total count for pagination
        count_result = await self.session.execute(
            select(Analysis.id).select_from(query.subquery())
        )
        total = len(count_result.all())

        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        query = query.order_by(Analysis.created_at.desc())

        result = await self.session.execute(query)
        analyses = result.scalars().all()

        # Convert to response models
        analysis_responses = [
            AnalysisResponse(
                id=analysis.id,
                created_at=analysis.created_at,
                updated_at=analysis.updated_at,
                original_text=analysis.original_text,
                title=analysis.title,
                summary=analysis.summary,
                topics=analysis.topics,
                sentiment=analysis.sentiment,
                keywords=analysis.keywords,
                extra_metadata=analysis.extra_metadata,
            )
            for analysis in analyses
        ]

        return analysis_responses, total

    async def list_analyses(
        self,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[List[AnalysisResponse], int]:
        """
        List all analyses with pagination
        """
        # Get total count
        count_result = await self.session.execute(select(Analysis.id))
        total = len(count_result.all())

        # Apply pagination
        offset = (page - 1) * page_size
        query = select(Analysis).offset(offset).limit(page_size)
        query = query.order_by(Analysis.created_at.desc())

        result = await self.session.execute(query)
        analyses = result.scalars().all()

        # Convert to response models
        analysis_responses = [
            AnalysisResponse(
                id=analysis.id,
                created_at=analysis.created_at,
                updated_at=analysis.updated_at,
                original_text=analysis.original_text,
                title=analysis.title,
                summary=analysis.summary,
                topics=analysis.topics,
                sentiment=analysis.sentiment,
                keywords=analysis.keywords,
                extra_metadata=analysis.extra_metadata,
            )
            for analysis in analyses
        ]

        return analysis_responses, total

    async def get_analysis(self, analysis_id: int) -> Optional[AnalysisResponse]:
        """
        Get a single analysis by ID
        """
        result = await self.session.execute(
            select(Analysis).where(Analysis.id == analysis_id)
        )
        analysis = result.scalar_one_or_none()

        if not analysis:
            return None

        return AnalysisResponse(
            id=analysis.id,
            created_at=analysis.created_at,
            updated_at=analysis.updated_at,
            original_text=analysis.original_text,
            title=analysis.title,
            summary=analysis.summary,
            topics=analysis.topics,
            sentiment=analysis.sentiment,
            keywords=analysis.keywords,
            extra_metadata=analysis.extra_metadata,
        )
