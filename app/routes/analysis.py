from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional
from app.schemas.analysis import AnalysisCreate, AnalysisResponse, AnalysisSearchResponse
from app.services.analysis_service import AnalysisService, LLMAnalysisError
from app.dependencies import get_analysis_service

router = APIRouter(prefix="/api/v1", tags=["analysis"])


@router.post("/analyze", response_model=AnalysisResponse)
async def create_analysis(analysis_data: AnalysisCreate, analysis_service: AnalysisService = Depends(get_analysis_service)):
    """
    Analyze text and store the results.
    
    - **text**: The text to analyze (required, min length 1)
    
    Returns the analysis with extracted metadata including:
    - Summary (1-2 sentences)
    - Topics (up to 3)
    - Sentiment (positive/neutral/negative) 
    - Keywords (3 most frequent nouns)
    """
    if not analysis_data.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        result = await analysis_service.create_analysis(analysis_data)
        return result
    except LLMAnalysisError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/analyses", response_model=AnalysisSearchResponse)
async def list_analyses(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    analysis_service: AnalysisService = Depends(get_analysis_service),
):
    """
    List all analyses with pagination.
    
    - **page**: Page number for pagination (default: 1)
    - **page_size**: Number of results per page (default: 10, max: 100)
    """
    try:
        analyses, total = await analysis_service.list_analyses(
            page=page,
            page_size=page_size
        )
        
        return AnalysisSearchResponse(
            analyses=analyses,
            total=total,
            page=page,
            page_size=page_size
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list analyses: {str(e)}")


@router.get("/search", response_model=AnalysisSearchResponse)
async def search_analyses(
    topic: Optional[str] = Query(None, description="Search by topic"),
    keyword: Optional[str] = Query(None, description="Search by keyword"),
    sentiment: Optional[str] = Query(None, description="Filter by sentiment (positive/neutral/negative)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    analysis_service: AnalysisService = Depends(get_analysis_service),
):
    """
    Search stored analyses by topic, keyword, or sentiment.
    
    - **topic**: Search in the topics array (partial match, case-insensitive)
    - **keyword**: Search in the keywords array (partial match, case-insensitive) 
    - **sentiment**: Filter by exact sentiment (positive/neutral/negative)
    - **page**: Page number for pagination (default: 1)
    - **page_size**: Number of results per page (default: 10, max: 100)
    """
    if sentiment and sentiment.lower() not in ["positive", "neutral", "negative"]:
        raise HTTPException(
            status_code=400, 
            detail="Sentiment must be one of: positive, neutral, negative"
        )
    
    try:
        analyses, total = await analysis_service.search_analyses(
            topic=topic,
            keyword=keyword,
            sentiment=sentiment.lower() if sentiment else None,
            page=page,
            page_size=page_size
        )
        
        return AnalysisSearchResponse(
            analyses=analyses,
            total=total,
            page=page,
            page_size=page_size
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: int, analysis_service: AnalysisService = Depends(get_analysis_service)):
    """
    Get a specific analysis by ID.
    """
    try:
        result = await analysis_service.get_analysis(analysis_id)
        if not result:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analysis: {str(e)}")