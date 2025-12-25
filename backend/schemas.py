"""
Enhanced Data Models for Comprehensive Testing Agent
Supporting API testing, visual regression, and AI-powered analysis
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal, Union
from datetime import datetime
from enum import Enum

class TestCategory(str, Enum):
    FUNCTIONAL = "functional"
    UI = "ui" 
    EDGE = "edge"
    API = "api"
    VISUAL = "visual"
    PERFORMANCE = "performance"
    SECURITY = "security"
    DATA_VALIDATION = "data_validation"
    ACCESSIBILITY = "accessibility"
    INTEGRATION = "integration"

class TestPriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    DYNAMIC = "dynamic"

class TestStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"

class PerformanceMetrics(BaseModel):
    """Enhanced performance metrics"""
    ttfbMs: Optional[float] = None  # Time to First Byte
    domContentLoadedMs: Optional[float] = None
    lcpMs: Optional[float] = None  # Largest Contentful Paint
    pageLoadTimeMs: Optional[float] = None
    responseTimeMs: Optional[float] = None
    
    # New performance metrics
    firstPaintMs: Optional[float] = None
    firstContentfulPaintMs: Optional[float] = None
    cumulativeLayoutShift: Optional[float] = None
    totalBlockingTimeMs: Optional[float] = None
    speedIndex: Optional[float] = None
    
    # Resource metrics
    resourceCount: Optional[int] = None
    totalTransferSize: Optional[int] = None
    jsExecutionTime: Optional[float] = None
    
    # API performance
    apiResponseTime: Optional[float] = None
    apiThroughput: Optional[float] = None

class VisualRegressionData(BaseModel):
    """Visual regression test data"""
    baselineImagePath: Optional[str] = None
    actualImagePath: Optional[str] = None
    diffImagePath: Optional[str] = None
    visualDiffScore: Optional[float] = Field(None, ge=0.0, le=1.0)
    pixelDifference: Optional[int] = None
    percentageDifference: Optional[float] = Field(None, ge=0.0, le=100.0)
    threshold: Optional[float] = Field(0.1, ge=0.0, le=1.0)
    isSignificantChange: Optional[bool] = None
    regions: Optional[List[Dict[str, Any]]] = None  # Changed regions

class SecurityTestData(BaseModel):
    """Security test specific data"""
    vulnerabilityType: Optional[str] = None
    riskLevel: Optional[Literal["low", "medium", "high", "critical"]] = None
    cweId: Optional[str] = None  # Common Weakness Enumeration ID
    mitigation: Optional[str] = None
    affectedEndpoints: Optional[List[str]] = None

class AccessibilityTestData(BaseModel):
    """Accessibility test specific data"""
    wcagLevel: Optional[Literal["A", "AA", "AAA"]] = None
    wcagGuideline: Optional[str] = None
    impactLevel: Optional[Literal["minor", "moderate", "serious", "critical"]] = None
    axeRuleId: Optional[str] = None
    affectedElements: Optional[List[str]] = None

class FailureDetails(BaseModel):
    """Enhanced failure details with AI analysis"""
    category: str
    reason: str
    userFriendlyMessage: Optional[str] = None
    errorType: str
    stackTrace: Optional[str] = None
    screenshot: Optional[str] = None
    pageState: Optional[str] = None
    suggestedFix: Optional[str] = None
    technicalDetails: Optional[str] = None
    rootCause: Optional[str] = None
    
    # New AI-powered fields
    aiRootCauseAnalysis: Optional[str] = None
    aiSuggestedFix: Optional[str] = None
    aiConfidenceScore: Optional[float] = Field(None, ge=0.0, le=1.0)
    
    # Visual regression specific
    screenshotDiffPath: Optional[str] = None
    visualDiffScore: Optional[float] = Field(None, ge=0.0, le=1.0)
    
    # API specific
    responseBody: Optional[str] = None
    requestHeaders: Optional[Dict[str, str]] = None
    responseHeaders: Optional[Dict[str, str]] = None
    
    # Performance specific
    performanceBottleneck: Optional[str] = None
    resourceLoadIssues: Optional[List[str]] = None
    
    # Security specific
    securityVulnerability: Optional[str] = None
    exposedData: Optional[List[str]] = None

class SelfHealingData(BaseModel):
    """Self-healing attempt data"""
    attempted: bool = False
    successful: bool = False
    strategy: Optional[str] = None
    originalLocator: Optional[str] = None
    healedLocator: Optional[str] = None
    attemptCount: int = 0
    healingTime: Optional[float] = None
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    fallbackStrategies: Optional[List[str]] = None

class TestCase(BaseModel):
    """Enhanced test case model"""
    id: str
    title: str
    description: str
    steps: List[str]
    expectedResult: str
    category: TestCategory
    priority: TestPriority = TestPriority.MEDIUM
    status: TestStatus = TestStatus.PENDING
    
    # Test execution data
    url: Optional[str] = None
    selector: Optional[str] = None
    action: Optional[str] = None
    testData: Optional[str] = None
    
    # Self-healing data
    locator: Optional[str] = None
    alternativeLocators: Optional[List[str]] = None
    locatorStrategy: Optional[str] = "css"
    
    # API testing fields
    apiEndpoint: Optional[str] = None
    httpMethod: Optional[Literal["GET", "POST", "PUT", "DELETE", "PATCH"]] = None
    requestData: Optional[Dict[str, Any]] = None
    requestHeaders: Optional[Dict[str, str]] = None
    expectedResponseCode: Optional[int] = None
    expectedResponseBody: Optional[Dict[str, Any]] = None
    apiTimeout: Optional[float] = 30.0
    
    # Visual testing fields
    visualBaseline: Optional[str] = None
    visualThreshold: Optional[float] = 0.1
    ignoreRegions: Optional[List[Dict[str, int]]] = None
    
    # Performance testing fields
    performanceThresholds: Optional[PerformanceMetrics] = None
    
    # Security testing fields
    securityChecks: Optional[List[str]] = None
    
    # Accessibility testing fields
    accessibilityRules: Optional[List[str]] = None
    wcagLevel: Optional[Literal["A", "AA", "AAA"]] = "AA"
    
    # Metadata
    tags: Optional[List[str]] = None
    estimatedDuration: Optional[float] = None
    dependencies: Optional[List[str]] = None  # IDs of dependent test cases
    preconditions: Optional[List[str]] = None
    
    # AI generated fields
    aiGenerated: bool = False
    aiConfidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    generationSource: Optional[str] = None  # "dom_analysis", "api_discovery", etc.

class TestResult(BaseModel):
    """Enhanced test result model"""
    testId: str
    testTitle: str
    status: TestStatus
    startTime: datetime
    endTime: Optional[datetime] = None
    duration: Optional[float] = None
    
    # Basic result data
    actualResult: Optional[str] = None
    errorMessage: Optional[str] = None
    screenshot: Optional[str] = None
    
    # Enhanced failure details
    failureDetails: Optional[FailureDetails] = None
    
    # Self-healing data
    selfHealingData: Optional[SelfHealingData] = None
    
    # Performance data
    performanceMetrics: Optional[PerformanceMetrics] = None
    
    # Visual regression data
    visualRegressionDiff: Optional[VisualRegressionData] = None
    
    # Security test data
    securityTestData: Optional[SecurityTestData] = None
    
    # Accessibility test data
    accessibilityTestData: Optional[AccessibilityTestData] = None
    
    # API test specific data
    apiResponse: Optional[Dict[str, Any]] = None
    apiResponseTime: Optional[float] = None
    apiStatusCode: Optional[int] = None
    
    # Evidence and debugging
    pageSource: Optional[str] = None
    networkLogs: Optional[List[Dict[str, Any]]] = None
    consoleLogs: Optional[List[Dict[str, Any]]] = None
    
    # Metrics and scoring
    testScore: Optional[float] = Field(None, ge=0.0, le=100.0)
    qualityMetrics: Optional[Dict[str, float]] = None

class TestSuite(BaseModel):
    """Test suite model"""
    id: str
    name: str
    description: Optional[str] = None
    testCases: List[TestCase]
    
    # Suite configuration
    parallel: bool = False
    maxParallelTests: int = 5
    timeout: float = 300.0
    retryCount: int = 0
    
    # Execution context
    baseUrl: Optional[str] = None
    environment: Optional[str] = "test"
    
    # Results
    results: Optional[List[TestResult]] = None
    summary: Optional[Dict[str, Any]] = None

class ExecutionReport(BaseModel):
    """Enhanced execution report"""
    executionId: str
    suiteId: Optional[str] = None
    startTime: datetime
    endTime: Optional[datetime] = None
    duration: Optional[float] = None
    
    # Test summary
    totalTests: int
    passedTests: int
    failedTests: int
    skippedTests: int
    errorTests: int
    successRate: float
    
    # Results
    testResults: List[TestResult]
    
    # Enhanced metrics
    performanceSummary: Optional[PerformanceMetrics] = None
    visualRegressionSummary: Optional[Dict[str, Any]] = None
    securitySummary: Optional[Dict[str, Any]] = None
    accessibilitySummary: Optional[Dict[str, Any]] = None
    
    # AI insights
    aiInsights: Optional[List[str]] = None
    recommendedActions: Optional[List[str]] = None
    
    # Evidence
    evidenceFolder: Optional[str] = None
    reportUrl: Optional[str] = None

class DiscoveredEndpoint(BaseModel):
    """Discovered API endpoint data"""
    url: str
    method: str
    source: str  # "network", "dom", "javascript", etc.
    confidence: float = Field(ge=0.0, le=1.0)
    parameters: Optional[List[str]] = None
    headers: Optional[Dict[str, str]] = None
    description: Optional[str] = None
    category: Optional[str] = None
    isAuthenticated: bool = False
    rateLimit: Optional[Dict[str, Any]] = None

class WebsiteAnalysisResult(BaseModel):
    """Enhanced website analysis result"""
    url: str
    title: Optional[str] = None
    description: Optional[str] = None
    
    # Generated test cases
    testCases: List[TestCase]
    
    # Discovered elements
    discoveredElements: Optional[List[Dict[str, Any]]] = None
    discoveredEndpoints: Optional[List[DiscoveredEndpoint]] = None
    discoveredForms: Optional[List[Dict[str, Any]]] = None
    
    # Analysis metadata
    analysisTime: float
    confidence: float = Field(ge=0.0, le=1.0)
    coverageScore: float = Field(ge=0.0, le=100.0)
    
    # Technology stack
    technologies: Optional[List[str]] = None
    frameworks: Optional[List[str]] = None
    
    # Security analysis
    securityHeaders: Optional[Dict[str, str]] = None
    potentialVulnerabilities: Optional[List[str]] = None
    
    # Performance insights
    performanceIssues: Optional[List[str]] = None
    optimizationSuggestions: Optional[List[str]] = None
    
    # Accessibility analysis
    accessibilityIssues: Optional[List[str]] = None
    wcagViolations: Optional[List[Dict[str, Any]]] = None

# Export all models
__all__ = [
    "TestCategory",
    "TestPriority", 
    "TestStatus",
    "PerformanceMetrics",
    "VisualRegressionData",
    "SecurityTestData",
    "AccessibilityTestData",
    "FailureDetails",
    "SelfHealingData",
    "TestCase",
    "TestResult",
    "TestSuite",
    "ExecutionReport",
    "DiscoveredEndpoint",
    "WebsiteAnalysisResult"
]
