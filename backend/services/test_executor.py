import asyncio
import uuid
import time
import random
from typing import List, Callable
from models.schemas import TestCase

class TestExecutor:
    """Service for executing test cases"""
    
    def __init__(self):
        self.execution_results = {}
    
    async def execute_tests(
        self, 
        test_cases: List[TestCase], 
        execution_id: str,
        emit_log: Callable,
        emit_progress: Callable,
        emit_test_result: Callable = None
    ) -> List[TestCase]:
        """Execute test cases and return results with debug logs"""
        print(f"[DEBUG] TestExecutor.execute_tests() called with {len(test_cases)} test cases")
        print(f"[DEBUG] Execution ID: {execution_id}")
        print(f"[DEBUG] emit_log callable: {emit_log}")
        print(f"[DEBUG] emit_progress callable: {emit_progress}")
        print(f"[DEBUG] emit_test_result callable: {emit_test_result}")
        
        total_tests = len(test_cases)
        completed_tests = 0
        
        print(f"[DEBUG] About to emit initial log and progress")
        await emit_log(f"Starting execution of {total_tests} test cases", "info", "Executor")
        await emit_progress(0, total_tests, "Initializing test execution")
        print(f"[DEBUG] Initial log and progress emitted")
        
        results = []
        results = []
        
        print(f"[DEBUG] Starting test execution loop for {total_tests} test cases")
        
        for i, test_case in enumerate(test_cases):
            print(f"[DEBUG] === EXECUTING TEST CASE {i+1}/{total_tests} ===")
            print(f"[DEBUG] Test case ID: {test_case.id}")
            print(f"[DEBUG] Test case title: {test_case.title}")
            print(f"[DEBUG] Test case status before execution: {test_case.status}")
            
            await emit_log(f"Executing: {test_case.title}", "info", "Executor")
            test_case.status = 'running'
            
            print(f"[DEBUG] Set test case status to 'running', about to execute single test")
            
            execution_result = await self._execute_single_test(test_case)
            
            print(f"[DEBUG] Single test execution completed")
            print(f"[DEBUG] Result status: {execution_result.status}")
            print(f"[DEBUG] Result actualResult: {execution_result.actualResult}")
            
            completed_tests += 1
            await emit_progress(completed_tests, total_tests, f"Executing test {completed_tests}/{total_tests}")
            
            if execution_result.status == 'passed':
                print(f"[DEBUG] PASSED: {test_case.title}")
                await emit_log(f"✓ {test_case.title} - PASSED", "success", "Executor")
            else:
                print(f"[DEBUG] FAILED: {test_case.title} - {execution_result.actualResult}")
                await emit_log(f"✗ {test_case.title} - FAILED: {execution_result.actualResult}", "error", "Executor")
            
            results.append(execution_result)
            
            # Emit per-test-case result if callback provided
            if emit_test_result:
                print(f"[DEBUG] Emitting test result for test case: {test_case.id}")
                await emit_test_result(execution_result, execution_id)
                print(f"[DEBUG] Test result emitted successfully")
            else:
                print(f"[DEBUG] No emit_test_result callback provided")
            
            await asyncio.sleep(0.1)  # Reduce delay for real-time feedback
            print(f"[DEBUG] === COMPLETED TEST CASE {i+1}/{total_tests} ===")
        
        print(f"[DEBUG] All test cases executed. Total results: {len(results)}")
        
        self.execution_results[execution_id] = {
            'test_cases': results,
            'total': total_tests,
            'passed': len([t for t in results if t.status == 'passed']),
            'failed': len([t for t in results if t.status == 'failed']),
            'execution_time': time.time()
        }
        
        passed_count = len([t for t in results if t.status == 'passed'])
        print(f"[DEBUG] Execution completed: {passed_count}/{total_tests} tests passed.")
        await emit_log(f"Execution completed: {passed_count}/{total_tests} tests passed", "success", "Executor")
        
        print(f"[DEBUG] Returning {len(results)} test results")
        return results
    
    async def _execute_single_test(self, test_case: TestCase) -> TestCase:
        """Execute a single test case"""
        
        print(f"[DEBUG] _execute_single_test called for: {test_case.title}")
        
        # Simulate execution time
        execution_time = random.uniform(0.5, 2.0)  # Reduced from 1-3 to 0.5-2
        print(f"[DEBUG] Simulating execution for {execution_time:.2f} seconds")
        await asyncio.sleep(execution_time)
        
        print(f"[DEBUG] Execution simulation completed, calculating success rate")
        
        # Simulate test result based on test type and complexity
        success_rate = self._calculate_success_rate(test_case)
        print(f"[DEBUG] Success rate calculated: {success_rate:.2f}")
        
        random_value = random.random()
        print(f"[DEBUG] Random value: {random_value:.2f}")
        
        if random_value < success_rate:
            test_case.status = 'passed'
            test_case.actualResult = "Test executed successfully as expected"
            print(f"[DEBUG] Test case PASSED: {test_case.title}")
        else:
            test_case.status = 'failed'
            test_case.actualResult = self._generate_failure_message(test_case)
            print(f"[DEBUG] Test case FAILED: {test_case.title} - {test_case.actualResult}")
        
        print(f"[DEBUG] _execute_single_test returning test case with status: {test_case.status}")
        return test_case
    
    def _calculate_success_rate(self, test_case: TestCase) -> float:
        """Calculate success rate based on test characteristics"""
        
        # Base success rate
        success_rate = 0.8
        
        # Adjust based on category
        if test_case.category == 'functional':
            success_rate = 0.85  # Functional tests are more likely to pass
        elif test_case.category == 'ui':
            success_rate = 0.75  # UI tests can be flaky
        elif test_case.category == 'edge':
            success_rate = 0.65  # Edge cases more likely to fail
        
        # Adjust based on complexity (number of steps)
        if len(test_case.steps) > 5:
            success_rate -= 0.1  # More complex tests are more likely to fail
        
        # Adjust based on title keywords
        title_lower = test_case.title.lower()
        if 'negative' in title_lower or 'invalid' in title_lower or 'error' in title_lower:
            success_rate = 0.9  # Negative tests should mostly pass (finding expected errors)
        
        return max(0.1, min(0.95, success_rate))  # Keep between 10% and 95%
    
    def _generate_failure_message(self, test_case: TestCase) -> str:
        """Generate realistic failure messages"""
        
        failure_messages = [
            "Element not found on the page",
            "Timeout waiting for page to load",
            "Expected text not found",
            "Button click did not trigger expected action",
            "Form submission failed",
            "Navigation did not work as expected",
            "Validation error message not displayed",
            "Page layout is broken on mobile",
            "Image failed to load",
            "Link is broken (404 error)",
            "JavaScript error occurred",
            "Network request failed",
            "Database connection error",
            "Permission denied",
            "Session expired"
        ]
        
        # Choose appropriate failure message based on test category
        if test_case.category == 'ui':
            ui_failures = [
                "Element not found on the page",
                "Page layout is broken on mobile",
                "Image failed to load",
                "CSS styling is incorrect",
                "Responsive design failed"
            ]
            return random.choice(ui_failures)
        elif test_case.category == 'edge':
            edge_failures = [
                "System did not handle edge case correctly",
                "Boundary value caused system crash",
                "Invalid input was accepted",
                "Error handling is insufficient",
                "System behavior is undefined for this scenario"
            ]
            return random.choice(edge_failures)
        else:
            return random.choice(failure_messages)
    
    def get_execution_summary(self, execution_id: str) -> dict:
        """Get execution summary by ID"""
        return self.execution_results.get(execution_id, {})
