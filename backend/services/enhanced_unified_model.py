"""
Enhanced Unified Test Data Model
Single source of truth with logical status determination and specific error capture
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict, field
from enum import Enum
import threading
import uuid
import traceback

class TestStepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running" 
    PASSED = "passed"
    FAILED = "failed"
    HEALED_AND_PASSED = "healed_and_passed"
    SKIPPED = "skipped"

class TestSessionStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"           # All steps passed or were successfully healed
    FAILED = "failed"           # At least one step failed and could not be healed
    HEALED = "healed"          # Test passed but required healing
    PARTIAL = "partial"        # Some steps passed, some failed
    CANCELLED = "cancelled"

class HealingStrategy(Enum):
    LOCATOR_ADAPTATION = "locator_adaptation"
    RETRY_WITH_WAIT = "retry_with_wait"
    ELEMENT_DISCOVERY = "element_discovery"
    NETWORK_RECOVERY = "network_recovery"
    BROWSER_REFRESH = "browser_refresh"
    DOM_WAIT = "dom_wait"
    SMART_FALLBACK = "smart_fallback"

class FailureRootCause(Enum):
    LOCATOR_CHANGED = "locator_changed"
    ELEMENT_NOT_VISIBLE = "element_not_visible"
    NETWORK_TIMEOUT = "network_timeout"
    PAGE_NOT_LOADED = "page_not_loaded"
    DYNAMIC_CONTENT = "dynamic_content"
    TIMING_ISSUE = "timing_issue"
    BROWSER_ERROR = "browser_error"
    JAVASCRIPT_ERROR = "javascript_error"
    UNKNOWN = "unknown"

@dataclass
class SpecificError:
    """Captures specific error details with full context"""
    error_type: str              # e.g., "NoSuchElementException", "TimeoutError"
    error_message: str           # Full error message
    error_code: Optional[str]    # Error code if available
    stack_trace: Optional[str]   # Full stack trace
    locator: Optional[str]       # Locator that caused the error
    timestamp: str               # When the error occurred
    step_context: str            # What step was being executed
    browser_context: Dict[str, Any] = field(default_factory=dict)  # Browser state
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ScreenshotEvidence:
    timestamp: str
    step_id: str
    event_type: str
    file_path: str
    description: str
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class VideoEvidence:
    session_id: str
    start_timestamp: str
    end_timestamp: Optional[str]
    file_path: str
    duration_seconds: Optional[float]
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class HealingAttempt:
    attempt_id: str
    timestamp: str
    step_id: str
    root_cause: FailureRootCause
    strategy_used: HealingStrategy
    original_locator: str
    new_locator: Optional[str]
    success: bool
    time_taken_ms: int
    specific_error_before: SpecificError  # Specific error that triggered healing
    specific_error_after: Optional[SpecificError]  # Error after healing (if failed)
    screenshots_taken: List[str] = field(default_factory=list)
    recovery_actions: List[str] = field(default_factory=list)
    confidence_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class TestStep:
    step_id: str
    step_number: int
    action: str
    target: str
    value: Optional[str]
    description: str
    status: TestStepStatus
    start_timestamp: Optional[str]
    end_timestamp: Optional[str]
    execution_time_ms: Optional[int]
    
    # Enhanced error tracking
    initial_attempt_error: Optional[SpecificError]  # Error on first attempt
    final_error: Optional[SpecificError]            # Final error if step failed
    all_errors: List[SpecificError] = field(default_factory=list)  # All errors encountered
    
    # Self-healing tracking
    healing_attempts: List[HealingAttempt] = field(default_factory=list)
    healing_successful: bool = False
    healing_required: bool = False
    
    # Evidence
    screenshots: List[ScreenshotEvidence] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_error(self, error: SpecificError):
        """Add a specific error to this step"""
        self.all_errors.append(error)
        if not self.initial_attempt_error:
            self.initial_attempt_error = error
        self.final_error = error
    
    def add_healing_attempt(self, attempt: HealingAttempt):
        """Add a healing attempt"""
        self.healing_attempts.append(attempt)
        self.healing_required = True
        if attempt.success:
            self.healing_successful = True
    
    def determine_final_status(self) -> TestStepStatus:
        """Determine the final status based on execution and healing"""
        if self.status == TestStepStatus.RUNNING or self.status == TestStepStatus.PENDING:
            return self.status
            
        # If step passed on first attempt
        if self.status == TestStepStatus.PASSED and not self.healing_required:
            return TestStepStatus.PASSED
            
        # If step required healing
        if self.healing_required:
            if self.healing_successful:
                return TestStepStatus.HEALED_AND_PASSED
            else:
                return TestStepStatus.FAILED
                
        # Default to current status
        return self.status

@dataclass
class TestSession:
    session_id: str
    test_case_title: str
    test_case_category: str
    target_url: str
    browser: str
    start_timestamp: str
    end_timestamp: Optional[str]
    
    # Step tracking
    total_steps: int
    steps: List[TestStep] = field(default_factory=list)
    
    # Status tracking - calculated in real-time
    overall_status: TestSessionStatus = TestSessionStatus.PENDING
    
    # Detailed metrics - calculated from actual step data
    passed_steps: int = 0
    failed_steps: int = 0
    healed_steps: int = 0
    skipped_steps: int = 0
    
    # Execution metrics
    total_execution_time_ms: Optional[int] = None
    total_healing_attempts: int = 0
    successful_healings: int = 0
    healing_success_rate: float = 0.0
    
    # Evidence
    session_screenshots: List[ScreenshotEvidence] = field(default_factory=list)
    video_evidence: Optional[VideoEvidence] = None
    console_logs: List[str] = field(default_factory=list)
    network_logs: List[str] = field(default_factory=list)
    
    # Error summary
    all_session_errors: List[SpecificError] = field(default_factory=list)
    critical_errors: List[SpecificError] = field(default_factory=list)
    
    def add_step(self, step: TestStep):
        """Add a step and update counters"""
        self.steps.append(step)
        self.total_steps = len(self.steps)
        self._recalculate_metrics()
    
    def update_step_status(self, step_id: str, status: TestStepStatus):
        """Update step status and recalculate session metrics"""
        step = self.get_step(step_id)
        if step:
            step.status = status
            self._recalculate_metrics()
    
    def get_step(self, step_id: str) -> Optional[TestStep]:
        """Get step by ID"""
        return next((s for s in self.steps if s.step_id == step_id), None)
    
    def add_session_error(self, error: SpecificError, is_critical: bool = False):
        """Add a session-level error"""
        self.all_session_errors.append(error)
        if is_critical:
            self.critical_errors.append(error)
    
    def _recalculate_metrics(self):
        """Recalculate all metrics from actual step data - ensures consistency"""
        # Reset counters
        self.passed_steps = 0
        self.failed_steps = 0
        self.healed_steps = 0
        self.skipped_steps = 0
        self.total_healing_attempts = 0
        self.successful_healings = 0
        
        # Count from actual step statuses
        for step in self.steps:
            final_status = step.determine_final_status()
            
            if final_status == TestStepStatus.PASSED:
                self.passed_steps += 1
            elif final_status == TestStepStatus.FAILED:
                self.failed_steps += 1
            elif final_status == TestStepStatus.HEALED_AND_PASSED:
                self.healed_steps += 1
            elif final_status == TestStepStatus.SKIPPED:
                self.skipped_steps += 1
            
            # Count healing attempts
            self.total_healing_attempts += len(step.healing_attempts)
            self.successful_healings += sum(1 for attempt in step.healing_attempts if attempt.success)
        
        # Calculate healing success rate
        if self.total_healing_attempts > 0:
            self.healing_success_rate = (self.successful_healings / self.total_healing_attempts) * 100
        else:
            self.healing_success_rate = 0.0
        
        # Determine overall status using logical rules
        self._determine_overall_status()
    
    def _determine_overall_status(self):
        """Determine overall status using logical, truthful rules"""
        if not self.steps:
            self.overall_status = TestSessionStatus.PENDING
            return
        
        # Check if any steps are still running
        running_steps = [s for s in self.steps if s.determine_final_status() == TestStepStatus.RUNNING]
        if running_steps:
            self.overall_status = TestSessionStatus.RUNNING
            return
        
        # Check if any steps are pending
        pending_steps = [s for s in self.steps if s.determine_final_status() == TestStepStatus.PENDING]
        if pending_steps:
            self.overall_status = TestSessionStatus.PENDING
            return
        
        # All steps are complete - determine final status
        completed_steps = self.passed_steps + self.healed_steps + self.failed_steps + self.skipped_steps
        
        if completed_steps == 0:
            self.overall_status = TestSessionStatus.PENDING
            return
        
        # LOGICAL STATUS DETERMINATION:
        # - PASSED: All steps either passed or were successfully healed (no failures)
        # - HEALED: All steps passed but at least one required healing
        # - FAILED: At least one step failed and could not be healed
        
        if self.failed_steps > 0:
            # If any step failed, entire test failed
            self.overall_status = TestSessionStatus.FAILED
        elif self.healed_steps > 0:
            # If healing was required but successful, mark as healed
            self.overall_status = TestSessionStatus.HEALED
        elif self.passed_steps > 0:
            # All steps passed without healing
            self.overall_status = TestSessionStatus.PASSED
        else:
            # Edge case - only skipped steps
            self.overall_status = TestSessionStatus.PARTIAL

class EnhancedUnifiedTestDataModel:
    """
    Enhanced unified data model that ensures:
    1. Single source of truth for all test data
    2. Logical status determination
    3. Specific error capture and tracking
    4. Real-time consistency across all components
    """
    
    def __init__(self):
        self._sessions: Dict[str, TestSession] = {}
        self._current_session_id: Optional[str] = None
        self._lock = threading.RLock()
    
    def create_session(
        self,
        test_case_title: str,
        target_url: str,
        browser: str = "chromium",
        session_id: Optional[str] = None,
        test_case_category: str = "general"
    ) -> str:
        """Create a new test session"""
        with self._lock:
            if session_id is None:
                session_id = str(uuid.uuid4())
            
            session = TestSession(
                session_id=session_id,
                test_case_title=test_case_title,
                test_case_category=test_case_category,
                target_url=target_url,
                browser=browser,
                start_timestamp=datetime.now().isoformat(),
                end_timestamp=None,
                total_steps=0
            )
            
            self._sessions[session_id] = session
            self._current_session_id = session_id
            
            return session_id
    
    def add_test_step(
        self,
        session_id: str,
        step_number: int,
        action: str,
        target: str,
        value: Optional[str] = None,
        description: str = ""
    ) -> str:
        """Add a test step to the session"""
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                raise ValueError(f"Session {session_id} not found")
            
            step_id = f"{session_id}_step_{step_number}"
            step = TestStep(
                step_id=step_id,
                step_number=step_number,
                action=action,
                target=target,
                value=value,
                description=description,
                status=TestStepStatus.PENDING,
                start_timestamp=None,
                end_timestamp=None,
                execution_time_ms=None,
                initial_attempt_error=None,
                final_error=None
            )
            
            session.add_step(step)
            return step_id
    
    def start_step_execution(self, session_id: str, step_id: str):
        """Mark step as started"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                step = session.get_step(step_id)
                if step:
                    step.status = TestStepStatus.RUNNING
                    step.start_timestamp = datetime.now().isoformat()
                    session._recalculate_metrics()
    
    def add_step_error(
        self,
        session_id: str,
        step_id: str,
        error_type: str,
        error_message: str,
        locator: Optional[str] = None,
        stack_trace: Optional[str] = None,
        browser_context: Optional[Dict[str, Any]] = None
    ):
        """Add a specific error to a step"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                step = session.get_step(step_id)
                if step:
                    specific_error = SpecificError(
                        error_type=error_type,
                        error_message=error_message,
                        error_code=None,
                        stack_trace=stack_trace,
                        locator=locator,
                        timestamp=datetime.now().isoformat(),
                        step_context=f"Step {step.step_number}: {step.action} on {step.target}",
                        browser_context=browser_context or {},
                        metadata={}
                    )
                    step.add_error(specific_error)
                    session.add_session_error(specific_error)
    
    def complete_test_step(
        self,
        session_id: str,
        step_id: str,
        status: Union[str, TestStepStatus],
        final_error: Optional[SpecificError] = None
    ):
        """Complete a test step with final status"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                step = session.get_step(step_id)
                if step:
                    # Convert string to enum if needed
                    if isinstance(status, str):
                        status_mapping = {
                            'passed': TestStepStatus.PASSED,
                            'failed': TestStepStatus.FAILED,
                            'healed_and_passed': TestStepStatus.HEALED_AND_PASSED,
                            'skipped': TestStepStatus.SKIPPED
                        }
                        status = status_mapping.get(status.lower(), TestStepStatus.FAILED)
                    
                    step.status = status
                    step.end_timestamp = datetime.now().isoformat()
                    
                    # Calculate execution time
                    if step.start_timestamp:
                        start_time = datetime.fromisoformat(step.start_timestamp)
                        end_time = datetime.fromisoformat(step.end_timestamp)
                        step.execution_time_ms = int((end_time - start_time).total_seconds() * 1000)
                    
                    # Add final error if provided
                    if final_error:
                        step.add_error(final_error)
                    
                    # Recalculate session metrics
                    session._recalculate_metrics()
    
    def add_healing_attempt(
        self,
        session_id: str,
        step_id: str,
        root_cause: FailureRootCause,
        strategy: HealingStrategy,
        original_locator: str,
        specific_error_before: SpecificError,
        new_locator: Optional[str] = None,
        success: bool = False,
        time_taken_ms: int = 0,
        specific_error_after: Optional[SpecificError] = None,
        recovery_actions: List[str] = None
    ):
        """Add a healing attempt to a step"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                step = session.get_step(step_id)
                if step:
                    attempt = HealingAttempt(
                        attempt_id=f"{step_id}_healing_{len(step.healing_attempts) + 1}",
                        timestamp=datetime.now().isoformat(),
                        step_id=step_id,
                        root_cause=root_cause,
                        strategy_used=strategy,
                        original_locator=original_locator,
                        new_locator=new_locator,
                        success=success,
                        time_taken_ms=time_taken_ms,
                        specific_error_before=specific_error_before,
                        specific_error_after=specific_error_after,
                        recovery_actions=recovery_actions or [],
                        confidence_score=0.8 if success else 0.2
                    )
                    step.add_healing_attempt(attempt)
                    session._recalculate_metrics()
    
    def complete_session(self, session_id: str):
        """Complete the test session"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                session.end_timestamp = datetime.now().isoformat()
                
                # Calculate total execution time
                if session.start_timestamp:
                    start_time = datetime.fromisoformat(session.start_timestamp)
                    end_time = datetime.fromisoformat(session.end_timestamp)
                    session.total_execution_time_ms = int((end_time - start_time).total_seconds() * 1000)
                
                # Final metric recalculation
                session._recalculate_metrics()
    
    def get_session(self, session_id: str) -> Optional[TestSession]:
        """Get session by ID"""
        with self._lock:
            return self._sessions.get(session_id)
    
    def get_unified_json(self, session_id: str) -> Dict[str, Any]:
        """Get complete session data as unified JSON with enum conversion"""
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                return {}
            
            # Convert to dict with proper enum handling
            data = asdict(session)
            
            # Convert enums to strings
            data['overall_status'] = session.overall_status.value
            
            # Convert step data
            for step_data in data.get('steps', []):
                if 'status' in step_data:
                    step_data['status'] = step_data['status'].value if hasattr(step_data['status'], 'value') else str(step_data['status'])
                
                # Convert healing attempt enums
                for attempt in step_data.get('healing_attempts', []):
                    if 'root_cause' in attempt:
                        attempt['root_cause'] = attempt['root_cause'].value if hasattr(attempt['root_cause'], 'value') else str(attempt['root_cause'])
                    if 'strategy_used' in attempt:
                        attempt['strategy_used'] = attempt['strategy_used'].value if hasattr(attempt['strategy_used'], 'value') else str(attempt['strategy_used'])
            
            return data
    
    def get_truthful_status_summary(self, session_id: str) -> Dict[str, Any]:
        """Get a truthful summary that matches the actual test execution"""
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                return {}
            
            # Ensure metrics are current
            session._recalculate_metrics()
            
            return {
                "session_id": session_id,
                "overall_status": session.overall_status.value,
                "overall_status_explanation": self._get_status_explanation(session),
                "step_breakdown": {
                    "total_steps": session.total_steps,
                    "passed_steps": session.passed_steps,
                    "healed_steps": session.healed_steps,
                    "failed_steps": session.failed_steps,
                    "skipped_steps": session.skipped_steps
                },
                "healing_summary": {
                    "total_healing_attempts": session.total_healing_attempts,
                    "successful_healings": session.successful_healings,
                    "healing_success_rate": round(session.healing_success_rate, 2)
                },
                "error_summary": {
                    "total_errors": len(session.all_session_errors),
                    "critical_errors": len(session.critical_errors),
                    "unique_error_types": list(set(error.error_type for error in session.all_session_errors))
                },
                "execution_time_ms": session.total_execution_time_ms
            }
    
    def _get_status_explanation(self, session: TestSession) -> str:
        """Get human-readable explanation of the test status"""
        if session.overall_status == TestSessionStatus.PASSED:
            return "All test steps passed without requiring healing."
        elif session.overall_status == TestSessionStatus.HEALED:
            return f"Test completed successfully with {session.healed_steps} steps requiring healing."
        elif session.overall_status == TestSessionStatus.FAILED:
            return f"Test failed with {session.failed_steps} steps that could not be healed."
        elif session.overall_status == TestSessionStatus.RUNNING:
            return "Test is currently in progress."
        elif session.overall_status == TestSessionStatus.PENDING:
            return "Test has not started or is waiting to begin."
        else:
            return f"Test status: {session.overall_status.value}"

# Global enhanced unified model instance
enhanced_unified_model = EnhancedUnifiedTestDataModel()
