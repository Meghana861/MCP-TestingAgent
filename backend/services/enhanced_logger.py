"""
Enhanced Logger with Clean Debug Output and Detailed Failure Analysis
"""

import logging
import os
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any

class LogLevel(Enum):
    """Enhanced log levels"""
    DEBUG = "DEBUG"
    INFO = "INFO" 
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR = "ERROR"

class TestStage(Enum):
    """Test execution stages"""
    INITIALIZATION = "INITIALIZATION"
    ANALYSIS = "ANALYSIS"
    GENERATION = "GENERATION"
    EXECUTION = "EXECUTION"
    COMPLETION = "COMPLETION"

class EnhancedLogger:
    """Enhanced logger with clean formatting and detailed failure analysis"""
    
    def __init__(self):
        self.current_stage = TestStage.INITIALIZATION
        self.execution_id = ""
        self.setup_logging()
        
        # Color codes for console output
        self.colors = {
            LogLevel.DEBUG: "\033[36m",      # Cyan
            LogLevel.INFO: "\033[37m",       # White  
            LogLevel.SUCCESS: "\033[92m",    # Green
            LogLevel.WARNING: "\033[93m",    # Yellow
            LogLevel.ERROR: "\033[91m",      # Red
            "RESET": "\033[0m",              # Reset
            "BOLD": "\033[1m"                # Bold
        }
        
        # Icons for different log types
        self.icons = {
            LogLevel.DEBUG: "🔧",
            LogLevel.INFO: "ℹ️",
            LogLevel.SUCCESS: "✅", 
            LogLevel.WARNING: "⚠️",
            LogLevel.ERROR: "❌"
        }
    
    def setup_logging(self):
        """Setup file logging with clean format"""
        log_filename = f"testing_agent_enhanced_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        log_path = os.path.join(os.getcwd(), log_filename)
        
        # Configure file logger
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s | %(levelname)s | %(message)s',
            handlers=[
                logging.FileHandler(log_path, encoding='utf-8'),
                logging.StreamHandler()  # Also log to console
            ]
        )
        
        self.logger = logging.getLogger('enhanced_testing_agent')
        
    def set_stage(self, stage: TestStage, description: str = ""):
        """Set current test execution stage"""
        self.current_stage = stage
        stage_msg = f"🚀 Stage: {stage.value}"
        if description:
            stage_msg += f" - {description}"
        self.log_formatted("Stage Update", stage_msg, LogLevel.INFO, "System")
    
    def set_execution_id(self, execution_id: str):
        """Set current execution ID for tracking"""
        self.execution_id = execution_id
        self.log_formatted("Execution Started", f"ID: {execution_id}", LogLevel.INFO, "System")
    
    def log_formatted(self, title: str, message: str, level: LogLevel, component: str):
        """Log with enhanced formatting and clean output"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        # Create clean console output
        color = self.colors.get(level, "")
        reset = self.colors["RESET"]
        bold = self.colors["BOLD"]
        icon = self.icons.get(level, "")
        
        # Clean console format - no clutter
        console_msg = f"[{timestamp}] {icon} [{bold}{level.value}{reset}] {bold}{component}{reset}: {color}{title}{reset}"
        if message:
            console_msg += f"\n    ↳ {message}"
        
        print(console_msg)
        
        # Clean file format
        file_msg = f"{component} | {title}"
        if message:
            file_msg += f" | {message}"
        
        # Log to file with appropriate level
        if level == LogLevel.ERROR:
            self.logger.error(file_msg)
        elif level == LogLevel.WARNING:
            self.logger.warning(file_msg)
        elif level == LogLevel.SUCCESS:
            self.logger.info(f"SUCCESS: {file_msg}")
        elif level == LogLevel.DEBUG:
            self.logger.debug(file_msg)
        else:
            self.logger.info(file_msg)
    
    def log_test_execution_start(self, test_case: Dict[str, Any], test_number: int, total_tests: int):
        """Log the start of test execution with clean format"""
        test_title = test_case.get('title', 'Unknown Test')
        test_category = test_case.get('category', 'unknown')
        
        self.log_formatted(
            f"🧪 Test {test_number}/{total_tests}",
            f"'{test_title}' ({test_category})",
            LogLevel.INFO,
            "TestExecutor"
        )
    
    def log_selenium_script(self, test_case: Dict[str, Any], script_actions: list):
        """Log selenium script generation with clean format"""
        test_title = test_case.get('title', 'Unknown Test')
        script_lines = len(script_actions)
        
        self.log_formatted(
            "📝 Script Generated",
            f"'{test_title}' - {script_lines} lines of Selenium code",
            LogLevel.SUCCESS,
            "ScriptGenerator"
        )
    
    def log_script_generation(self, test_case: Dict[str, Any], script_path: str):
        """Log script file generation"""
        test_title = test_case.get('title', 'Unknown Test')
        filename = os.path.basename(script_path) if script_path else "failed"
        
        if script_path:
            self.log_formatted(
                "💾 Script Saved",
                f"'{test_title}' -> {filename}",
                LogLevel.SUCCESS,
                "FileSystem"
            )
        else:
            self.log_formatted(
                "⚠️ Script Save Failed",
                f"'{test_title}' - could not save to file",
                LogLevel.WARNING,
                "FileSystem"
            )
    
    def log_test_result(self, test_case: Dict[str, Any], result: Dict[str, Any], execution_time: float):
        """Log test result with clean format"""
        test_title = test_case.get('title', 'Unknown Test')
        status = result.get('status', 'unknown')
        
        if status == 'passed':
            self.log_formatted(
                f"✅ Test Passed",
                f"'{test_title}' completed in {execution_time:.2f}s",
                LogLevel.SUCCESS,
                "TestResult"
            )
        else:
            actual_result = result.get('actualResult', 'No details')
            # Clean up the actual result for logging
            clean_result = actual_result[:100] + "..." if len(actual_result) > 100 else actual_result
            
            self.log_formatted(
                f"❌ Test Failed",
                f"'{test_title}' - {clean_result}",
                LogLevel.ERROR,
                "TestResult"
            )
    
    def log_failure_analysis(self, test_case: Dict[str, Any], failure_details: Dict[str, Any]):
        """Log detailed failure analysis with clean format"""
        test_title = test_case.get('title', 'Unknown Test')
        category = failure_details.get('category', 'UNKNOWN')
        root_cause = failure_details.get('rootCause', 'Unknown cause')
        suggested_fix = failure_details.get('suggestedFix', 'No suggestion available')
        
        self.log_formatted(
            "🔍 Failure Analysis",
            f"Test: '{test_title}'",
            LogLevel.ERROR,
            "FailureAnalysis"
        )
        
        print(f"    📊 Category: {category}")
        print(f"    🔬 Root Cause: {root_cause}")
        print(f"    💡 Suggested Fix: {suggested_fix}")
    
    def log_progress(self, current: int, total: int, message: str = ""):
        """Log progress with clean format"""
        percentage = (current / total * 100) if total > 0 else 0
        
        progress_msg = f"Progress: {current}/{total} ({percentage:.1f}%)"
        if message:
            progress_msg += f" - {message}"
        
        self.log_formatted(
            "📊 Progress Update",
            progress_msg,
            LogLevel.INFO,
            "Progress"
        )
    
    def log_execution_summary(self, total: int, passed: int, failed: int, execution_time: float):
        """Log execution summary with clean format"""
        summary_msg = (
            f"Completed {total} tests in {execution_time:.2f}s | "
            f"✅ Passed: {passed} | ❌ Failed: {failed}"
        )
        
        level = LogLevel.SUCCESS if failed == 0 else LogLevel.WARNING if passed > failed else LogLevel.ERROR
        
        self.log_formatted(
            "🎯 Execution Complete",
            summary_msg,
            level,
            "Summary"
        )
    
    def log_clean_error(self, component: str, error_title: str, clean_message: str, original_error: str = ""):
        """Log errors with clean, user-friendly messages"""
        self.log_formatted(
            error_title,
            clean_message,
            LogLevel.ERROR,
            component
        )
        
        # Log technical details to file only (not console)
        if original_error:
            file_msg = f"{component} | TECHNICAL_DETAILS | {error_title} | {original_error[:200]}..."
            self.logger.debug(file_msg)
    
    def log_selenium_error(self, test_name: str, link_number: int, error_type: str, clean_reason: str):
        """Log Selenium errors with clean, understandable messages"""
        self.log_formatted(
            f"🔗 Link {link_number} Error",
            f"{error_type}: {clean_reason}",
            LogLevel.ERROR,
            "SeleniumTest"
        )
    
    def log_test_stage(self, stage_name: str, details: str):
        """Log test execution stages"""
        self.log_formatted(
            f"🚀 {stage_name}",
            details,
            LogLevel.INFO,
            "TestStage"
        )

# Global enhanced logger instance
enhanced_logger = EnhancedLogger()
