import re
from typing import List, Optional
from datetime import datetime
from ..models.resume import AnalysisResults, KeywordAnalysis
from ..services.ai_service import AIService
from ..services.file_processor import FileProcessor
import logging

logger = logging.getLogger(__name__)

class ResumeAnalyzer:
    def __init__(self):
        self.ai_service = AIService()
    
    def calculate_ats_score(self, resume_text: str) -> int:
        """Calculate ATS compatibility score based on resume content"""
        score = 85  # Start with a higher base score
        
        # Check for special characters that might confuse ATS
        if re.search(r'[^\w\s\-\.@,():/&+#]', resume_text):
            score -= 5
        
        # Check for standard section headers
        standard_sections = ['experience', 'education', 'skills', 'summary', 'professional', 'technical']
        found_sections = sum(1 for section in standard_sections 
                           if section.lower() in resume_text.lower())
        
        if found_sections < 3:
            score -= 10
        elif found_sections >= 4:
            score += 5
        
        # Check for bullet points (good for ATS)
        if '•' in resume_text or '*' in resume_text or re.search(r'^\s*[-\u2022\u2023\u25E6]', resume_text, re.MULTILINE):
            score += 5
        
        # Check word count (optimal range)
        word_count = len(resume_text.split())
        if word_count < 200:
            score -= 15
        elif word_count > 1200:
            score -= 5
        elif 400 <= word_count <= 800:
            score += 5
        
        # Check for contact information
        if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text):
            score += 5
        
        # Check for phone number
        if re.search(r'(\+\d{1,3}\s?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}', resume_text):
            score += 3
        
        # Check for quantified achievements (numbers/percentages)
        if re.search(r'\b\d+[%+]|\b\d+\s*(years?|months?|projects?|users?|clients?)', resume_text):
            score += 5
        
        return max(70, min(100, score))
    
    def analyze_keywords(self, resume_text: str, job_keywords: List[str]) -> KeywordAnalysis:
        """Analyze keyword matching between resume and job description"""
        if not job_keywords:
            logger.warning("No job keywords provided for analysis")
            return KeywordAnalysis(
                found=[],
                missing=[],
                relevance_score=0
            )
        
        resume_lower = resume_text.lower()
        found_keywords = []
        missing_keywords = []
        
        logger.info(f"Analyzing {len(job_keywords)} keywords against resume")
        
        for keyword in job_keywords:
            keyword_lower = keyword.lower()
            # More flexible keyword matching
            if (keyword_lower in resume_lower or 
                any(word in resume_lower for word in keyword_lower.split()) or
                self._fuzzy_keyword_match(keyword_lower, resume_lower)):
                found_keywords.append(keyword)
                logger.debug(f"Found keyword: {keyword}")
            else:
                missing_keywords.append(keyword)
                logger.debug(f"Missing keyword: {keyword}")
        
        relevance_score = int((len(found_keywords) / len(job_keywords)) * 100) if job_keywords else 0
        
        logger.info(f"Keyword analysis complete: {len(found_keywords)} found, {len(missing_keywords)} missing, {relevance_score}% match")
        
        return KeywordAnalysis(
            found=found_keywords,
            missing=missing_keywords,
            relevance_score=relevance_score
        )
    
    def _fuzzy_keyword_match(self, keyword: str, resume_text: str) -> bool:
        """Perform fuzzy matching for keywords (handle plurals, variations)"""
        # Handle common variations
        variations = [
            keyword,
            keyword + 's',  # plural
            keyword + 'es', # plural variation
            keyword.rstrip('s'),  # singular from plural
            keyword.replace('.js', ''),  # Remove .js extension
            keyword.replace('.', ''),   # Remove dots
        ]
        
        # Handle common abbreviations
        abbreviations = {
            'javascript': ['js'],
            'typescript': ['ts'],
            'python': ['py'],
            'postgresql': ['postgres'],
            'kubernetes': ['k8s'],
            'continuous integration': ['ci'],
            'continuous deployment': ['cd'],
        }
        
        if keyword in abbreviations:
            variations.extend(abbreviations[keyword])
        
        return any(var in resume_text for var in variations if var)
    
    def _extract_resume_keywords(self, resume_text: str) -> List[str]:
        """Extract technical keywords from resume for better analysis"""
        # Common technical patterns
        tech_patterns = [
            r'\b(?:Laravel|React|Vue|Angular|Node\.?js|Express)\b',
            r'\b(?:PHP|Python|Java|JavaScript|TypeScript|C\+\+|C#)\b', 
            r'\b(?:MySQL|PostgreSQL|MongoDB|Redis|SQLite)\b',
            r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Git)\b',
            r'\b(?:HTML|CSS|SASS|Bootstrap|Tailwind)\b',
            r'\b(?:REST|API|GraphQL|JSON|XML)\b',
        ]
        
        found_keywords = []
        for pattern in tech_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            found_keywords.extend(matches)
        
        return list(set(found_keywords))  # Remove duplicates
    
    async def analyze_resume(self, filename: str, file_content: bytes, job_description: Optional[str] = None) -> AnalysisResults:
        """Main resume analysis function"""
        try:
            logger.info(f"Starting analysis for file: {filename}")
            
            # Extract text from file
            resume_text = FileProcessor.extract_text_from_file(filename, file_content)
            
            if not resume_text.strip():
                raise ValueError("Could not extract text from the file")
            
            logger.info(f"Extracted resume text length: {len(resume_text)} characters")
            
            # Calculate ATS score
            ats_score = self.calculate_ats_score(resume_text)
            logger.info(f"Calculated ATS score: {ats_score}")
            
            # Extract keywords from job description
            job_keywords = []
            if job_description and job_description.strip():
                logger.info("Extracting keywords from job description")
                job_keywords = await self.ai_service.extract_keywords_from_job_description(job_description)
            else:
                logger.warning("No job description provided, keyword analysis will be limited")
            
            # Analyze keyword matching
            keyword_analysis = self.analyze_keywords(resume_text, job_keywords)
            
            # Get AI feedback
            logger.info("Getting comprehensive feedback from AI")
            ai_feedback = await self.ai_service.get_comprehensive_feedback(resume_text, job_description)
            
            # Create results
            results = AnalysisResults(
                ats_score=ats_score,
                keyword_match=keyword_analysis.relevance_score,
                overall_summary=ai_feedback["overall_summary"],
                improvements=ai_feedback["improvements"],
                strengths=ai_feedback["strengths"],
                keywords=keyword_analysis,
                analysis_timestamp=datetime.now().isoformat()
            )
            
            logger.info("Resume analysis completed successfully")
            return results
            
        except Exception as e:
            logger.error(f"Error analyzing resume: {str(e)}")
            raise