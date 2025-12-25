from pydantic import BaseModel
from typing import List, Optional, Literal, Dict, Any
from datetime import datetime

# Import the enhanced TestCase from the main schemas file  
import sys
import os
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, backend_dir)
from schemas import TestCase

class UserStory(BaseModel):
    id: str
    title: str
    description: str
    asA: str  # As a [role]
    iWant: str  # I want [functionality]
    soThat: str  # So that [benefit]
    acceptanceCriteria: List[str]
    priority: Literal['high', 'medium', 'low'] = 'medium'
    estimatedEffort: Optional[str] = None
    category: str = 'functional'

class FailureDetails(BaseModel):
    category: str  # TIMEOUT ERROR, ELEMENT NOT FOUND, etc.
    reason: str  # Detailed reason for failure
    userFriendlyMessage: Optional[str] = None  # Non-technical explanation for users
    errorType: str  # Exception type
    stackTrace: Optional[str] = None
    screenshot: Optional[str] = None
    pageState: Optional[str] = None  # Current URL, page title, etc.
    suggestedFix: Optional[str] = None
    technicalDetails: Optional[str] = None  # Technical debugging information
    rootCause: Optional[str] = None  # Root cause analysis

class TestStepReport(BaseModel):
    step: str
    status: Literal['PASS', 'FAIL', 'SKIP']
    details: str
    expected: str
    actual: str
    timestamp: str
    duration_ms: int
    evidence: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class PerformanceMetrics(BaseModel):
    ttfb_ms: int  # Time to First Byte
    dom_content_loaded_ms: int
    lcp_ms: int  # Largest Contentful Paint
    page_load_time_ms: int
    response_time_ms: int

class DetailedTestReport(BaseModel):
    test_name: str
    test_id: str
    category: str
    priority: str
    url: str
    steps: List[TestStepReport]
    summary: Dict[str, Any]
    performance_metrics: PerformanceMetrics
    console_errors: List[str]
    network_errors: List[str]
    api_responses: List[Dict[str, Any]]
    final_verdict: str
    execution_start_time: str
    execution_end_time: str
    total_duration_ms: int
    selfHealingAttempted: Optional[bool] = False
    selfHealingStatus: Optional[Literal['Not Required', 'Success', 'Partial', 'Failed']] = 'Not Required'
    selfHealingSteps: Optional[List[str]] = None

class LogEntry(BaseModel):
    id: str
    timestamp: str
    level: Literal['info', 'success', 'error', 'warning']
    message: str
    agent: Optional[str] = None

class Agent(BaseModel):
    id: str
    name: str
    status: Literal['idle', 'busy', 'active']
    description: str

class ExecutionProgress(BaseModel):
    current: int
    total: int
    percentage: float
    stage: str

class AnalyzeWebsiteRequest(BaseModel):
    url: str

class ExecuteTestsRequest(BaseModel):
    testCases: List[TestCase]

class UploadBRDResponse(BaseModel):
    success: bool
    userStories: Optional[List[UserStory]] = None
    testCases: Optional[List[TestCase]] = None
    message: str

class GenerateTestCasesRequest(BaseModel):
    userStories: List[UserStory]

class AnalyzeWebsiteResponse(BaseModel):
    success: bool
    testCases: List[TestCase]
    scriptResults: Optional[Dict[str, Any]] = None
    message: str
    analysisDetails: Optional[Dict[str, Any]] = None

class TestCaseResponse(BaseModel):
    testCase: TestCase
    executionTime: float
    screenshot: Optional[str] = None

class ExecuteTestsResponse(BaseModel):
    success: bool
    results: List[TestCaseResponse]  # Changed from TestCase to TestCaseResponse
    executionId: str
