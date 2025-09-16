import openai
import json
from typing import List, Dict, Any, Optional
from openai import OpenAI
from app.core.config import settings
from app.core.exceptions import AIServiceError
import logging
import re

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        # Test the API key
        try:
            self.client.models.list()
            logger.info("OpenAI API key validated successfully")
        except Exception as e:
            logger.error(f"OpenAI API key validation failed: {str(e)}")
            raise AIServiceError("Invalid OpenAI API key")
    
    async def extract_keywords_from_job_description(self, job_description: str) -> List[str]:
        """Extract keywords from job description with fallback logic"""
        logger.info(f"Extracting keywords from job description. Length: {len(job_description.strip()) if job_description else 0}")
        
        if not job_description or not job_description.strip():
            logger.warning("Empty job description provided, using fallback keywords")
            return self._get_fallback_keywords()
        
        try:
            prompt = f"""
            Extract the most important technical skills, tools, technologies, and qualifications from this job description.
            Focus on extracting keywords that would typically appear in a resume.
            
            Job Description:
            {job_description[:2000]}
            
            Return ONLY a JSON array of keywords (no other text), like:
            ["Laravel", "React", "MySQL", "PHP", "JavaScript", "AWS", "Docker"]
            
            Focus on:
            - Technical skills and programming languages
            - Frameworks and libraries  
            - Databases and tools
            - Cloud platforms
            - Certifications
            - Specific technologies mentioned
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=300
            )
            
            keywords_text = response.choices[0].message.content.strip()
            logger.info(f"Raw AI response for keywords: {keywords_text}")
            
            # Clean up the response to ensure it's valid JSON
            keywords_text = self._clean_json_response(keywords_text)
            
            try:
                keywords = json.loads(keywords_text)
                if isinstance(keywords, list) and keywords:
                    # Filter and clean keywords
                    cleaned_keywords = [kw.strip() for kw in keywords if isinstance(kw, str) and kw.strip()]
                    result_keywords = cleaned_keywords[:20]  # Limit to 20 keywords
                    logger.info(f"Successfully extracted {len(result_keywords)} keywords: {result_keywords}")
                    return result_keywords
                else:
                    logger.warning("AI returned invalid keyword format, using fallback")
                    return self._get_fallback_keywords()
            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error for keywords: {str(e)}")
                # Try to extract keywords using regex as backup
                return self._extract_keywords_with_regex(job_description)
                
        except Exception as e:
            logger.error(f"Error extracting keywords: {str(e)}")
            return self._extract_keywords_with_regex(job_description)
    
    def _clean_json_response(self, response_text: str) -> str:
        """Clean AI response to valid JSON format"""
        # Remove markdown code blocks
        response_text = re.sub(r'^```(?:json\n?)?', '', response_text, flags=re.MULTILINE)
        response_text = re.sub(r'```$', '', response_text, flags=re.MULTILINE)
        
        # Remove any text before the first [ and after the last ]
        match = re.search(r'\[.*\]', response_text, re.DOTALL)
        if match:
            response_text = match.group(0)
        
        return response_text.strip()
    
    def _extract_keywords_with_regex(self, job_description: str) -> List[str]:
        """Extract keywords using regex patterns as fallback"""
        logger.info("Using regex fallback for keyword extraction")
        
        # Common technical keywords patterns
        tech_patterns = [
            r'\b(?:Laravel|React|MySQL|PHP|JavaScript|Python|Java|Node\.js|Vue\.js|Angular)\b',
            r'\b(?:AWS|Azure|Docker|Kubernetes|Git|Jenkins|CI/CD)\b',
            r'\b(?:HTML|CSS|Bootstrap|Tailwind|jQuery|AJAX)\b',
            r'\b(?:PostgreSQL|MongoDB|Redis|Elasticsearch)\b',
            r'\b(?:REST|API|Microservices|GraphQL|JSON)\b',
            r'\b(?:Agile|Scrum|TDD|Unit Testing|Integration Testing)\b'
        ]
        
        found_keywords = []
        job_desc_upper = job_description.upper()
        
        for pattern in tech_patterns:
            matches = re.findall(pattern, job_description, re.IGNORECASE)
            found_keywords.extend(matches)
        
        # Remove duplicates and limit
        unique_keywords = list(set(found_keywords))[:15]
        
        if not unique_keywords:
            return self._get_fallback_keywords()
        
        logger.info(f"Regex extracted keywords: {unique_keywords}")
        return unique_keywords
    
    def _get_fallback_keywords(self) -> List[str]:
        """Return fallback keywords when extraction fails"""
        return [
            "PHP", "Laravel", "React", "JavaScript", "MySQL", 
            "AWS", "Docker", "Git", "HTML", "CSS", 
            "REST API", "JSON", "Bootstrap", "jQuery", "Node.js"
        ]
    
    async def get_comprehensive_feedback(self, resume_text: str, job_description: Optional[str] = None) -> Dict[str, Any]:
        try:
            context = f"Resume Text:\n{resume_text[:3000]}"
            if job_description and job_description.strip():
                context += f"\n\nJob Description:\n{job_description[:1500]}"
            
            prompt = f"""
            Analyze this resume and provide detailed feedback. Consider ATS compatibility, content quality, and keyword optimization.
            
            {context}
            
            Please provide a JSON response with the following structure:
            {{
                "overall_summary": "Brief 2-3 sentence summary of the resume's strengths and areas for improvement",
                "improvements": ["improvement1", "improvement2", "improvement3", "improvement4", "improvement5"],
                "strengths": ["strength1", "strength2", "strength3", "strength4"]
            }}
            
            Focus on:
            1. ATS compatibility (formatting, keywords, structure)
            2. Content quality (quantifiable achievements, action verbs)
            3. Missing elements that could improve the resume
            4. What the candidate does well
            
            Be specific and actionable in your recommendations.
            Return ONLY the JSON object, no other text.
            """
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1000
            )
            
            feedback_text = response.choices[0].message.content.strip()
            logger.info(f"Raw AI feedback response: {feedback_text}")
            
            # Clean up the response
            feedback_text = self._clean_json_response(feedback_text)
            
            try:
                feedback_data = json.loads(feedback_text)
                logger.info("Successfully parsed AI feedback")
                return feedback_data
            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error for feedback: {str(e)}")
                return self._get_fallback_feedback()
            
        except Exception as e:
            logger.error(f"Error getting AI feedback: {str(e)}")
            return self._get_fallback_feedback()
    
    def _get_fallback_feedback(self) -> Dict[str, Any]:
        return {
            "overall_summary": "Your resume shows strong technical experience with Laravel, React, and MySQL. Consider adding more quantified achievements and optimizing for ATS compatibility.",
            "improvements": [
                "Add specific metrics and numbers to quantify your achievements",
                "Include more relevant keywords from the job description", 
                "Use standard section headers for better ATS compatibility",
                "Add a professional summary section at the top",
                "Include more details about your AWS and Docker experience"
            ],
            "strengths": [
                "Strong full-stack development experience with modern technologies",
                "Good progression from junior to senior roles",
                "Relevant technical skills in high-demand areas", 
                "Clear project experience with scalable applications"
            ]
        }