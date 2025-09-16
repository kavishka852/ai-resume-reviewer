from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class KeywordAnalysis(BaseModel):
    found: List[str] = Field(description="Keywords found in the resume")
    missing: List[str] = Field(description="Keywords missing from the resume")
    relevance_score: int = Field(ge=0, le=100, description="Keyword match percentage")

class AnalysisResults(BaseModel):
    ats_score: int = Field(ge=0, le=100, description="ATS compatibility score")
    keyword_match: int = Field(ge=0, le=100, description="Keyword match percentage")
    overall_summary: str = Field(description="Overall analysis summary")
    improvements: List[str] = Field(description="List of improvement suggestions")
    strengths: List[str] = Field(description="List of resume strengths")
    keywords: KeywordAnalysis = Field(description="Keyword analysis results")
    analysis_timestamp: str = Field(description="Timestamp of analysis")

class HealthCheck(BaseModel):
    status: str
    timestamp: str
    version: str