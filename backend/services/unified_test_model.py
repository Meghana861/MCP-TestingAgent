"""
Unified Test Data Model
Creates a single JSON object to store all test-run data in real-time
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict, field
from enum import Enum
import threading
import uuid

class TestStepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    HEALED_AND_PASSED = "healed_and_passed"
    SKIPPED = "skipped"
    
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
    UNKNOWN = "unknown"

@dataclass
class ScreenshotEvidence:
    timestamp: str
    step_id: str
    event_type: str  # 'failure', 'healing_attempt', 'success', 'before_step', 'after_step'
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
    error_before: str
    error_after: Optional[str]
    screenshots_taken: List[str] = field(default_factory=list)
    recovery_actions: List[str] = field(default_factory=list)
    confidence_score: float = 0.0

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
    original_error: Optional[str]
    final_error: Optional[str]
    healing_attempts: List[HealingAttempt] = field(default_factory=list)
    screenshots: List[ScreenshotEvidence] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_healing_attempt(self, attempt: HealingAttempt):
        self.healing_attempts.append(attempt)
        
    def add_screenshot(self, screenshot: ScreenshotEvidence):
        self.screenshots.append(screenshot)
        
    def add_log(self, message: str):
        timestamp = datetime.now().isoformat()
        self.logs.append(f"[{timestamp}] {message}")

@dataclass
class TestSession:
    session_id: str
    test_case_title: str
    test_case_category: str
    target_url: str
    browser: str
    start_timestamp: str
    end_timestamp: Optional[str]
    total_steps: int
    passed_steps: int
    failed_steps: int
    healed_steps: int
    skipped_steps: int
    overall_status: TestStepStatus
    total_execution_time_ms: Optional[int]
    total_healing_attempts: int
    successful_healings: int
    healing_success_rate: float
    steps: List[TestStep] = field(default_factory=list)
    video_evidence: Optional[VideoEvidence] = None
    session_screenshots: List[ScreenshotEvidence] = field(default_factory=list)
    console_logs: List[str] = field(default_factory=list)
    network_logs: List[Dict[str, Any]] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    environment_info: Dict[str, Any] = field(default_factory=dict)
    
    def add_step(self, step: TestStep):
        self.steps.append(step)
        self.total_steps = len(self.steps)
        
    def update_step_counts(self):
        self.passed_steps = len([s for s in self.steps if s.status == TestStepStatus.PASSED])
        self.failed_steps = len([s for s in self.steps if s.status == TestStepStatus.FAILED])
        self.healed_steps = len([s for s in self.steps if s.status == TestStepStatus.HEALED_AND_PASSED])
        self.skipped_steps = len([s for s in self.steps if s.status == TestStepStatus.SKIPPED])
        
        # Calculate healing metrics
        all_attempts = [attempt for step in self.steps for attempt in step.healing_attempts]
        self.total_healing_attempts = len(all_attempts)
        self.successful_healings = len([attempt for attempt in all_attempts if attempt.success])
        self.healing_success_rate = (
            self.successful_healings / self.total_healing_attempts * 100 
            if self.total_healing_attempts > 0 else 0
        )
        
        # Determine overall status
        if self.failed_steps > 0 and self.healed_steps == 0:
            self.overall_status = TestStepStatus.FAILED
        elif self.healed_steps > 0:
            self.overall_status = TestStepStatus.HEALED_AND_PASSED
        elif self.passed_steps > 0 and self.failed_steps == 0:
            self.overall_status = TestStepStatus.PASSED
        else:
            self.overall_status = TestStepStatus.PENDING

class UnifiedTestDataModel:
    """
    Unified data model that stores all test execution data in real-time
    Thread-safe and provides consistent data access across all components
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
        """Create a new test session and return session ID"""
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
                total_steps=0,
                passed_steps=0,
                failed_steps=0,
                healed_steps=0,
                skipped_steps=0,
                overall_status=TestStepStatus.PENDING,
                total_execution_time_ms=None,
                total_healing_attempts=0,
                successful_healings=0,
                healing_success_rate=0.0
            )
            self._sessions[session_id] = session
            self._current_session_id = session_id
            return session_id
    
    def get_session(self, session_id: str) -> Optional[TestSession]:
        """Get session by ID"""
        with self._lock:
            return self._sessions.get(session_id)
    
    def get_current_session(self) -> Optional[TestSession]:
        """Get current active session"""
        with self._lock:
            if self._current_session_id:
                return self._sessions.get(self._current_session_id)
            return None
    
    def add_step(
        self,
        session_id: str,
        step_number: int,
        action: str,
        target: str,
        value: Optional[str] = None,
        description: str = ""
    ) -> str:
        """Add a new test step and return step ID"""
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
                original_error=None,
                final_error=None
            )
            session.add_step(step)
            return step_id
    
    def add_test_step(
        self,
        session_id: str,
        step_number: int,
        action: str,
        target: str,
        value: Optional[str] = None,
        description: str = ""
    ) -> str:
        """Alias for add_step - add a new test step and return step ID"""
        return self.add_step(session_id, step_number, action, target, value, description)
    
    def start_step(self, session_id: str, step_id: str):
        """Mark step as started"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                step = next((s for s in session.steps if s.step_id == step_id), None)
                if step:
                    step.status = TestStepStatus.RUNNING
                    step.start_timestamp = datetime.now().isoformat()
    
    def complete_step(
        self, 
        session_id: str, 
        step_id: str, 
        status: TestStepStatus,
        error: Optional[str] = None
    ):
        """Complete a test step with final status"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                step = next((s for s in session.steps if s.step_id == step_id), None)
                if step:
                    step.status = status
                    step.end_timestamp = datetime.now().isoformat()
                    if step.start_timestamp:
                        start_time = datetime.fromisoformat(step.start_timestamp)
                        end_time = datetime.fromisoformat(step.end_timestamp)
                        step.execution_time_ms = int((end_time - start_time).total_seconds() * 1000)
                    
                    if error:
                        if not step.original_error:
                            step.original_error = error
                        step.final_error = error
                    
                    session.update_step_counts()
    
    def complete_test_step(
        self, 
        session_id: str, 
        step_id: str, 
        status: str,  # Accept string and convert to enum
        error: Optional[str] = None
    ):
        """Alias for complete_step - complete a test step with final status"""
        # Convert string status to enum
        if isinstance(status, str):
            status_mapping = {
                'passed': TestStepStatus.PASSED,
                'failed': TestStepStatus.FAILED,
                'healed_and_passed': TestStepStatus.HEALED_AND_PASSED,
                'pending': TestStepStatus.PENDING,
                'running': TestStepStatus.RUNNING,
                'skipped': TestStepStatus.SKIPPED
            }
            status = status_mapping.get(status.lower(), TestStepStatus.FAILED)
        
        return self.complete_step(session_id, step_id, status, error)
    
    def add_healing_attempt(
        self,
        session_id: str,
        step_id: str,
        root_cause: FailureRootCause,
        strategy: HealingStrategy,
        original_locator: str,
        new_locator: Optional[str] = None,
        success: bool = False,
        time_taken_ms: int = 0,
        error_before: str = "",
        error_after: Optional[str] = None,
        recovery_actions: List[str] = None
    ) -> str:
        """Add a healing attempt to a test step"""
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                raise ValueError(f"Session {session_id} not found")
            
            step = next((s for s in session.steps if s.step_id == step_id), None)
            if not step:
                raise ValueError(f"Step {step_id} not found")
            
            attempt_id = f"{step_id}_healing_{len(step.healing_attempts) + 1}"
            attempt = HealingAttempt(
                attempt_id=attempt_id,
                timestamp=datetime.now().isoformat(),
                step_id=step_id,
                root_cause=root_cause,
                strategy_used=strategy,
                original_locator=original_locator,
                new_locator=new_locator,
                success=success,
                time_taken_ms=time_taken_ms,
                error_before=error_before,
                error_after=error_after,
                recovery_actions=recovery_actions or [],
                confidence_score=self._calculate_confidence_score(strategy, success)
            )
            
            step.add_healing_attempt(attempt)
            session.update_step_counts()
            return attempt_id
    
    def add_screenshot(
        self,
        session_id: str,
        step_id: Optional[str],
        event_type: str,
        file_path: str,
        description: str,
        metadata: Dict[str, Any] = None
    ) -> str:
        """Add screenshot evidence"""
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                raise ValueError(f"Session {session_id} not found")
            
            screenshot_id = str(uuid.uuid4())
            screenshot = ScreenshotEvidence(
                timestamp=datetime.now().isoformat(),
                step_id=step_id or "session",
                event_type=event_type,
                file_path=file_path,
                description=description,
                metadata=metadata or {}
            )
            
            if step_id:
                step = next((s for s in session.steps if s.step_id == step_id), None)
                if step:
                    step.add_screenshot(screenshot)
            else:
                session.session_screenshots.append(screenshot)
            
            return screenshot_id
    
    def set_video_evidence(
        self,
        session_id: str,
        file_path: str,
        start_timestamp: Optional[str] = None
    ):
        """Set video evidence for the session"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                session.video_evidence = VideoEvidence(
                    session_id=session_id,
                    start_timestamp=start_timestamp or session.start_timestamp,
                    end_timestamp=None,
                    file_path=file_path,
                    duration_seconds=None
                )
    
    def finalize_session(self, session_id: str):
        """Finalize session with end timestamp and calculations"""
        with self._lock:
            session = self._sessions.get(session_id)
            if session:
                session.end_timestamp = datetime.now().isoformat()
                if session.start_timestamp:
                    start_time = datetime.fromisoformat(session.start_timestamp)
                    end_time = datetime.fromisoformat(session.end_timestamp)
                    session.total_execution_time_ms = int((end_time - start_time).total_seconds() * 1000)
                
                # Finalize video if exists
                if session.video_evidence:
                    session.video_evidence.end_timestamp = session.end_timestamp
                    if session.video_evidence.start_timestamp:
                        video_start = datetime.fromisoformat(session.video_evidence.start_timestamp)
                        video_end = datetime.fromisoformat(session.video_evidence.end_timestamp)
                        session.video_evidence.duration_seconds = (video_end - video_start).total_seconds()
                
                session.update_step_counts()
    
    def complete_session(self, session_id: str):
        """Alias for finalize_session - complete a test session"""
        return self.finalize_session(session_id)
    
    def get_unified_json(self, session_id: str) -> Dict[str, Any]:
        """Get complete session data as unified JSON"""
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                return {}
            
            # Convert to dict with enum handling
            data = asdict(session)
            
            # Convert enum values to strings
            data['overall_status'] = session.overall_status.value
            
            # Convert step statuses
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
    
    def get_live_status(self, session_id: str) -> Dict[str, Any]:
        """Get real-time status summary"""
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                return {}
            
            return {
                "session_id": session.session_id,
                "overall_status": session.overall_status.value,
                "progress": {
                    "total_steps": session.total_steps,
                    "completed_steps": session.passed_steps + session.failed_steps + session.healed_steps,
                    "passed_steps": session.passed_steps,
                    "failed_steps": session.failed_steps,
                    "healed_steps": session.healed_steps,
                    "percentage": (
                        (session.passed_steps + session.failed_steps + session.healed_steps) / session.total_steps * 100
                        if session.total_steps > 0 else 0
                    )
                },
                "healing_metrics": {
                    "total_attempts": session.total_healing_attempts,
                    "successful_healings": session.successful_healings,
                    "success_rate": session.healing_success_rate
                },
                "current_step": self._get_current_step(session),
                "evidence_count": {
                    "screenshots": len(session.session_screenshots) + sum(len(step.screenshots) for step in session.steps),
                    "video": 1 if session.video_evidence else 0
                }
            }
    
    def _calculate_confidence_score(self, strategy: HealingStrategy, success: bool) -> float:
        """Calculate confidence score for healing attempt"""
        base_scores = {
            HealingStrategy.LOCATOR_ADAPTATION: 0.8,
            HealingStrategy.ELEMENT_DISCOVERY: 0.7,
            HealingStrategy.SMART_FALLBACK: 0.6,
            HealingStrategy.DOM_WAIT: 0.5,
            HealingStrategy.RETRY_WITH_WAIT: 0.4,
            HealingStrategy.BROWSER_REFRESH: 0.3,
            HealingStrategy.NETWORK_RECOVERY: 0.2
        }
        
        base_score = base_scores.get(strategy, 0.1)
        return base_score if success else base_score * 0.3
    
    def _get_current_step(self, session: TestSession) -> Optional[Dict[str, Any]]:
        """Get currently running step"""
        running_step = next(
            (step for step in session.steps if step.status == TestStepStatus.RUNNING), 
            None
        )
        
        if running_step:
            return {
                "step_id": running_step.step_id,
                "step_number": running_step.step_number,
                "action": running_step.action,
                "description": running_step.description,
                "status": running_step.status.value
            }
        return None

# Global unified model instance
unified_model = UnifiedTestDataModel()
