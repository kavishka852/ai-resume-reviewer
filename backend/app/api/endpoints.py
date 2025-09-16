from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from typing import Optional
from datetime import datetime
import logging
import traceback

from app.models.resume import AnalysisResults, HealthCheck
from app.services.resume_analyzer import ResumeAnalyzer
from app.services.file_processor import FileProcessor
from app.core.config import settings
from app.core.exceptions import (
    file_too_large_exception,
    unsupported_file_type_exception,
    file_processing_exception,
    ai_service_exception,
    FileProcessingError,
    AIServiceError
)

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize with error handling
try:
    resume_analyzer = ResumeAnalyzer()
    logger.info("ResumeAnalyzer initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize ResumeAnalyzer: {str(e)}")
    resume_analyzer = None

@router.get("/", tags=["Health"])
async def root():
    return {
        "message": "AI Resume Reviewer API", 
        "status": "active",
        "version": settings.version
    }

@router.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check():
    return HealthCheck(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        version=settings.version
    )

@router.post("/analyze-resume", response_model=AnalysisResults, tags=["Analysis"])
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: Optional[str] = Form("")
):
    if resume_analyzer is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Resume analyzer service is not available"
        )
    
    file = resume 
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided"
        )
    
    logger.info(f"Analyzing resume: {file.filename}, size: {file.size}")
    
    try:
        file_content = await file.read()
        if not file_content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File is empty"
            )
    except Exception as e:
        logger.error(f"Error reading uploaded file: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error reading uploaded file"
        )
    
    try:
        FileProcessor.validate_file(file.filename, len(file_content), settings.max_file_size)
    except FileProcessingError as e:
        logger.error(f"File validation error: {str(e)}")
        if "size" in str(e).lower():
            raise file_too_large_exception()
        else:
            raise unsupported_file_type_exception()
    
    try:
        logger.info("Starting resume analysis")
        results = await resume_analyzer.analyze_resume(
            filename=file.filename,
            file_content=file_content,
            job_description=job_description or ""
        )
        logger.info("Resume analysis completed successfully")
        return results
        
    except FileProcessingError as e:
        logger.error(f"File processing error: {str(e)}")
        raise file_processing_exception()
    except AIServiceError as e:
        logger.error(f"AI service error: {str(e)}")
        raise ai_service_exception()
    except Exception as e:
        logger.error(f"Unexpected error analyzing resume: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )