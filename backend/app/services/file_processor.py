import PyPDF2
import docx2txt
import io
import os
from typing import BinaryIO
from ..core.exceptions import FileProcessingError
import logging

logger = logging.getLogger(__name__)

class FileProcessor:
    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise FileProcessingError(f"Error processing PDF file: {str(e)}")
    
    @staticmethod
    def extract_text_from_docx(file_content: bytes) -> str:
        try:
            docx_file = io.BytesIO(file_content)
            text = docx2txt.process(docx_file)
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {str(e)}")
            raise FileProcessingError(f"Error processing DOCX file: {str(e)}")
    
    @staticmethod
    def extract_text_from_file(filename: str, file_content: bytes) -> str:
        file_ext = os.path.splitext(filename)[1].lower()
        
        if file_ext == '.pdf':
            return FileProcessor.extract_text_from_pdf(file_content)
        elif file_ext in ['.docx', '.doc']:
            return FileProcessor.extract_text_from_docx(file_content)
        else:
            raise FileProcessingError(f"Unsupported file type: {file_ext}")
    
    @staticmethod
    def validate_file(filename: str, file_size: int, max_size: int) -> None:
        if file_size > max_size:
            raise FileProcessingError("File size exceeds maximum allowed size")
        
        file_ext = os.path.splitext(filename)[1].lower()
        allowed_types = ['.pdf', '.docx', '.doc']
        
        if file_ext not in allowed_types:
            raise FileProcessingError(f"Unsupported file type. Allowed types: {', '.join(allowed_types)}")