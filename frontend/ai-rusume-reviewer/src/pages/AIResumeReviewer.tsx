import { useState, useRef } from 'react';
import { Upload, FileText, Target, Brain, CheckCircle, AlertCircle, Download, Eye, Sparkles, Zap, Search } from 'lucide-react';
import '../styles/AIResumeReviewer.css';

const API_BASE_URL = 'http://localhost:8000/api/v1';

interface UploadedFile {
    name: string;
    size: string;
    type: string;
    file: File; // Add the actual File object
}

interface AnalysisResults {
    atsScore: number;
    keywordMatch: number;
    overallSummary: string;
    improvements: string[];
    strengths: string[];
    keywords: {
        found: string[];
        missing: string[];
    };
}

interface CircularProgressProps {
    value: number;
    label: string;
    color?: 'blue' | 'green' | 'orange';
}

const AIResumeReviewer = () => {
    const [uploadedFile, setUploadedFile] = useState<UploadedFile | null>(null);
    const [jobDescription, setJobDescription] = useState<string>('');
    const [isAnalyzing, setIsAnalyzing] = useState<boolean>(false);
    const [analysisResults, setAnalysisResults] = useState<AnalysisResults | null>(null);
    const [dragActive, setDragActive] = useState<boolean>(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleDrag = (e: React.DragEvent<HTMLDivElement>) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true);
        } else if (e.type === 'dragleave') {
            setDragActive(false);
        }
    };

    const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            handleFile(e.dataTransfer.files[0]);
        }
    };

    const handleFile = (file: File) => {
        if (file && (file.type === 'application/pdf' || file.name.endsWith('.pdf'))) {
            if (file.size > 10 * 1024 * 1024) {
                alert('File too large. Maximum size is 10MB.');
                return;
            }
            
            setUploadedFile({
                name: file.name,
                size: (file.size / (1024 * 1024)).toFixed(2),
                type: 'PDF',
                file: file // Store the actual File object
            });
        } else {
            alert('Please upload a PDF file');
        }
    };

    const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            handleFile(e.target.files[0]);
        }
    };

    const removeFile = () => {
        setUploadedFile(null);
        setAnalysisResults(null);
        if (fileInputRef.current) {
            fileInputRef.current.value = '';
        }
    };

    const analyzeResume = async () => {
        if (!uploadedFile) {
            alert('Please upload a resume first');
            return;
        }

        setIsAnalyzing(true);

        try {
            const formData = new FormData();
            // Use the stored file from uploadedFile state
            formData.append('resume', uploadedFile.file);
            formData.append('job_description', jobDescription);

            const response = await fetch(`${API_BASE_URL}/analyze-resume`, {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                throw new Error('Failed to analyze resume');
            }

            const data = await response.json();
            setAnalysisResults({
                atsScore: data.ats_score,
                keywordMatch: data.keyword_match,
                overallSummary: data.overall_summary,
                improvements: data.improvements,
                strengths: data.strengths,
                keywords: {
                    found: data.keywords.found,
                    missing: data.keywords.missing
                }
            });

        } catch (error: any) {
            console.error(error);
            alert(error.message || 'An error occurred while analyzing the resume');
        } finally {
            setIsAnalyzing(false);
        }
    };

    const CircularProgress: React.FC<CircularProgressProps> = ({ value, label, color = "blue" }) => {
        const circumference = 2 * Math.PI * 45;
        const strokeDasharray = circumference;
        const strokeDashoffset = circumference - (value / 100) * circumference;

        return (
            <div className="circular-progress">
                <div className="progress-circle">
                    <svg width="96" height="96" viewBox="0 0 100 100">
                        <circle
                            cx="50"
                            cy="50"
                            r="45"
                            stroke="#e5e7eb"
                            strokeWidth="8"
                            fill="transparent"
                        />
                        <circle
                            cx="50"
                            cy="50"
                            r="45"
                            stroke={color === "blue" ? "#3b82f6" : color === "green" ? "#10b981" : "#f59e0b"}
                            strokeWidth="8"
                            fill="transparent"
                            strokeDasharray={strokeDasharray}
                            strokeDashoffset={strokeDashoffset}
                            strokeLinecap="round"
                            className="progress-ring"
                        />
                    </svg>
                    <div className="progress-value">{value}</div>
                </div>
                <span className="progress-label">{label}</span>
            </div>
        );
    };

    const scrollToUpload = () => {
        const element = document.getElementById('upload-section');
        element?.scrollIntoView({ behavior: 'smooth' });
    };

    return (
        <div className="app-container">
            {/* Hero Section */}
            <div className="hero-section">
                <div className="hero-overlay"></div>
                <div className="hero-content">
                    <div className="hero-icon">
                        <div className="icon-glow"></div>
                        <div className="icon-wrapper">
                            <Brain size={48} />
                        </div>
                    </div>
                    <h1 className="hero-title">
                        AI Resume <span className="title-gradient">Reviewer</span>
                    </h1>
                    <p className="hero-description">
                        Get instant, professional feedback on your resume with our AI-powered analysis.
                        Optimize for ATS systems, improve content quality, and match job keywords.
                    </p>
                    <div className="hero-buttons">
                        <button onClick={scrollToUpload} className="btn btn-primary">
                            <Sparkles size={20} />
                            Start Analysis
                        </button>
                        <button className="btn btn-secondary">
                            Learn More
                        </button>
                    </div>
                </div>
            </div>

            {/* Features Section */}
            <div className="features-section">
                <div className="container">
                    <h2 className="section-title">Comprehensive Resume Analysis</h2>
                    <p className="section-description">
                        Our AI analyzes your resume across multiple dimensions to help you stand out in today's competitive job market.
                    </p>

                    <div className="features-grid">
                        <div className="feature-card">
                            <div className="feature-icon purple">
                                <Target size={32} />
                            </div>
                            <h3 className="feature-title">ATS Optimization</h3>
                            <p className="feature-description">
                                Ensure your resume passes through Applicant Tracking Systems with formatting and keyword recommendations.
                            </p>
                        </div>

                        <div className="feature-card">
                            <div className="feature-icon blue">
                                <Eye size={32} />
                            </div>
                            <h3 className="feature-title">Content Analysis</h3>
                            <p className="feature-description">
                                Get detailed feedback on language, structure, and impact to make your achievements shine.
                            </p>
                        </div>

                        <div className="feature-card">
                            <div className="feature-icon green">
                                <Search size={32} />
                            </div>
                            <h3 className="feature-title">Keyword Matching</h3>
                            <p className="feature-description">
                                Compare your resume against job descriptions and identify missing keywords to improve your match rate.
                            </p>
                        </div>
                    </div>
                </div>
            </div>

            {/* Upload Section */}
            <div id="upload-section" className="upload-section">
                <div className="container">
                    <div className="upload-card">
                        <div className="upload-header">
                            <h2>Upload Your Resume</h2>
                            <p>Get instant AI-powered feedback on ATS compatibility, content quality, and keyword optimization</p>
                        </div>

                        {!uploadedFile ? (
                            <div
                                className={`upload-area ${dragActive ? 'drag-active' : ''}`}
                                onDragEnter={handleDrag}
                                onDragLeave={handleDrag}
                                onDragOver={handleDrag}
                                onDrop={handleDrop}
                            >
                                <div className="upload-content">
                                    <div className="upload-icon">
                                        <Upload size={32} />
                                    </div>
                                    <h3>Drop your resume here or click to browse</h3>
                                    <p>Supports PDF, DOC, DOCX files up to 10MB</p>
                                    <input
                                        ref={fileInputRef}
                                        type="file"
                                        accept=".pdf,.doc,.docx"
                                        onChange={handleFileInput}
                                        className="file-input"
                                        id="file-upload"
                                    />
                                    <label htmlFor="file-upload" className="btn btn-upload">
                                        Browse Files
                                    </label>
                                </div>
                            </div>
                        ) : (
                            <div className="file-preview">
                                <div className="file-info">
                                    <FileText size={48} color="#10b981" />
                                    <div className="file-details">
                                        <h4>{uploadedFile.name}</h4>
                                        <p>{uploadedFile.size} MB • {uploadedFile.type}</p>
                                    </div>
                                </div>
                                <button onClick={removeFile} className="remove-file">×</button>
                            </div>
                        )}

                        {/* Job Description Input */}
                        <div className="job-description">
                            <h3>Job Description (Optional)</h3>
                            <textarea
                                value={jobDescription}
                                onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => setJobDescription(e.target.value)}
                                placeholder="Paste the job description here to get targeted keyword recommendations..."
                                className="job-textarea"
                            />
                        </div>

                        {/* Analyze Button */}
                        <div className="analyze-section">
                            <button
                                onClick={analyzeResume}
                                disabled={!uploadedFile || isAnalyzing}
                                className="btn btn-analyze"
                            >
                                {isAnalyzing ? (
                                    <>
                                        <div className="spinner"></div>
                                        Analyzing Resume...
                                    </>
                                ) : (
                                    <>
                                        <Zap size={20} />
                                        Analyze Resume
                                    </>
                                )}
                            </button>
                        </div>
                    </div>

                    {/* Analysis Results */}
                    {analysisResults && (
                        <div className="results-card">
                            <h2 className="results-title">Analysis Results</h2>

                            {/* Score Cards */}
                            <div className="scores-grid">
                                <CircularProgress value={analysisResults.atsScore} label="ATS Compatibility" color="blue" />
                                <CircularProgress value={analysisResults.keywordMatch} label="Keyword Match" color="green" />
                            </div>

                            {/* Overall Summary */}
                            <div className="summary-card">
                                <div className="summary-content">
                                    <AlertCircle size={24} color="#f59e0b" />
                                    <div>
                                        <h3>Overall Summary</h3>
                                        <p>{analysisResults.overallSummary}</p>
                                    </div>
                                </div>
                            </div>

                            {/* Detailed Feedback */}
                            <div className="feedback-grid">
                                {/* ATS Optimization Tips */}
                                <div className="feedback-card blue-card">
                                    <h3 className="feedback-title">
                                        <Target size={20} />
                                        ATS Optimization Tips
                                    </h3>
                                    <ul className="feedback-list">
                                        {analysisResults.improvements.map((tip: string, index: number) => (
                                            <li key={index}>
                                                <CheckCircle size={16} color="#10b981" />
                                                <span>{tip}</span>
                                            </li>
                                        ))}
                                    </ul>
                                </div>

                                {/* Keywords Analysis */}
                                <div className="feedback-card green-card">
                                    <h3 className="feedback-title">
                                        <Search size={20} />
                                        Keywords Analysis
                                    </h3>
                                    <div className="keywords-section">
                                        <h4 className="keywords-subtitle found">Found Keywords:</h4>
                                        <div className="keywords-tags">
                                            {analysisResults.keywords.found.map((keyword: string, index: number) => (
                                                <span key={index} className="keyword-tag found-tag">
                                                    {keyword}
                                                </span>
                                            ))}
                                        </div>
                                    </div>
                                    <div className="keywords-section">
                                        <h4 className="keywords-subtitle missing">Missing Keywords:</h4>
                                        <div className="keywords-tags">
                                            {analysisResults.keywords.missing.map((keyword: string, index: number) => (
                                                <span key={index} className="keyword-tag missing-tag">
                                                    {keyword}
                                                </span>
                                            ))}
                                        </div>
                                    </div>
                                </div>
                            </div>

                            {/* Action Buttons */}
                            <div className="action-buttons">
                                <button className="btn btn-primary">
                                    <Download size={16} />
                                    Download Report
                                </button>
                                <button
                                    onClick={() => {
                                        setAnalysisResults(null);
                                        removeFile();
                                    }}
                                    className="btn btn-secondary"
                                >
                                    Analyze Another Resume
                                </button>
                            </div>
                        </div>
                    )}
                </div>
            </div>

            {/* Footer */}
            <footer className="footer">
                <div className="container">
                    <p>© 2024 AI Resume Reviewer. Powered by advanced AI technology to help you land your dream job.</p>
                </div>
            </footer>
        </div>
    );
};

export default AIResumeReviewer;