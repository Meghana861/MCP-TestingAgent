#!/usr/bin/env python3

import sys
import asyncio
import uuid
sys.path.append('.')

from services.enhanced_selenium_executor import EnhancedSeleniumExecutor
from models.schemas import TestCase

# Test data
test_case = TestCase(
    id='test-001',
    title='Test Website Navigation',
    description='Test navigation to website and check for basic functionality',
    steps=[
        'Navigate to http://localhost:8080',  # Use the sample website
        'Check if page loads successfully',
        'Verify page title is displayed',
        'Test navigation links'
    ],
    expectedResult='Website should load successfully with proper navigation',
    category='functional',
    status='pending'
)

async def test_enhanced_error_handling():
    """Test the enhanced error handling system"""
    print("🧪 Testing Enhanced Error Handling System...")
    print("=" * 50)
    
    executor = EnhancedSeleniumExecutor()
    
    # Mock emit functions
    async def mock_emit_log(message, level='info', agent='Test'):
        print(f"[{agent}] {level.upper()}: {message}")
    
    async def mock_emit_progress(current, total, stage='Testing'):
        print(f"Progress: {current}/{total} - {stage}")
    
    async def mock_emit_test_result(test_case, index=None):
        print(f"Test Result: {test_case.id} - {test_case.status}")
    
    try:
        # Test with a non-existent URL to trigger specific error handling
        execution_id = 'test-' + str(uuid.uuid4())[:8]
        results = await executor.execute_tests(
            [test_case], 
            execution_id,
            mock_emit_log,
            mock_emit_progress,
            mock_emit_test_result
        )
        result = results[0] if results else {}
        
        print('=== TEST EXECUTION RESULT ===')
        print(f'Status: {result.status}')
        print(f'Actual Result: {result.actualResult}')
        
        if result.failureDetails:
            print('\n=== FAILURE DETAILS ===')
            details = result.failureDetails
            print(f'Category: {details.category}')
            print(f'Reason: {details.reason}')
            print(f'Error Type: {details.errorType}')
            if details.suggestedFix:
                print(f'Suggested Fix: {details.suggestedFix}')
            if details.pageState:
                print(f'Page State: {details.pageState}')
        else:
            print('No failure details available')
            
    except Exception as e:
        print(f'❌ Error during test execution: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_enhanced_error_handling())
