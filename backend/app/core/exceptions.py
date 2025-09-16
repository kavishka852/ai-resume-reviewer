from fastapi import HTTPException, status

class ResumeAnalyzerException(Exception):
    """Base exception for resume analyzer"""
    pass

class FileProcessingError(ResumeAnalyzerException):
    """File processing related errors"""
    pass

class AIServiceError(ResumeAnalyzerException):
    """AI service related errors"""
    pass

def file_too_large_exception():
    return HTTPException(
        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        detail="File size too large. Maximum 10MB allowed."
    )

def unsupported_file_type_exception():
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Unsupported file type. Only PDF, DOC, and DOCX files are allowed."
    )

def file_processing_exception():
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Error processing the uploaded file."
    )

def ai_service_exception():
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Error occurred while analyzing the resume."
    )