"""
API routes and endpoints for the AI Content Detector.
"""
import logging
import io
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from ..models.schemas import AnalysisResponse, HealthCheckResponse
from ..services import pdf_parser, ml_engine
from ..core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["analysis"])


@router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """
    Health check endpoint.

    Returns:
        HealthCheckResponse with service status
    """
    return HealthCheckResponse(
        status="healthy",
        version=settings.API_VERSION,
        model_loaded=ml_engine.model_loaded,
    )


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_pdf(file: UploadFile = File(...)):
    """
    Analyze a PDF document for AI-generated content.

    Args:
        file: PDF file to analyze

    Returns:
        AnalysisResponse with analysis results

    Raises:
        HTTPException: If file is invalid or processing fails
    """
    # Validate file type
    if file.content_type not in ["application/pdf", "application/x-pdf"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Please upload a PDF file.",
        )

    # Validate file size
    file_content = await file.read()
    file_size = len(file_content)

    if file_size > settings.MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE_MB}MB",
        )

    if file_size == 0:
        raise HTTPException(
            status_code=400,
            detail="File is empty",
        )

    try:
        # Extract text from PDF
        logger.info(f"Extracting text from: {file.filename}")
        raw_text = pdf_parser.extract_text(file_content)

        # Clean the text
        cleaned_text = pdf_parser.clean_text(raw_text)

        if not cleaned_text or len(cleaned_text) < 10:
            raise HTTPException(
                status_code=400,
                detail="Could not extract sufficient text from PDF",
            )

        # Analyze the text
        logger.info(f"Analyzing text from: {file.filename}")
        analysis_result = ml_engine.analyze_text(cleaned_text)

        # Format response
        response = AnalysisResponse(
            document_name=file.filename,
            overall_ai_probability=analysis_result["overall_ai_probability"],
            overall_ai_percentage=analysis_result["overall_ai_percentage"],
            explanation=analysis_result["explanation"],
            chunks=[
                {
                    "text": chunk["text"],
                    "ai_score": chunk["ai_score"],
                    "is_suspicious": chunk["is_suspicious"],
                }
                for chunk in analysis_result["chunks"]
            ],
            total_chunks=len(analysis_result["chunks"]),
            suspicious_count=analysis_result["suspicious_count"],
            confidence_score=analysis_result["confidence_score"],
        )

        logger.info(f"Analysis completed for: {file.filename}")
        return response

    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Unexpected error during analysis: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred while analyzing the PDF. Please try again.",
        )


@router.get("/models")
async def get_model_info():
    """
    Get information about loaded models.

    Returns:
        Dictionary with model information
    """
    return {
        "models": {
            "detector": {
                "name": settings.MODEL_NAME,
                "loaded": ml_engine.model_loaded,
                "device": "GPU" if settings.MODEL_DEVICE >= 0 else "CPU",
            }
        }
    }
