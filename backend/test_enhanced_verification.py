#!/usr/bin/env python3

import asyncio
import sys
import os
sys.path.append('.')

from services.enhanced_selenium_executor import EnhancedSeleniumExecutor
from models.schemas import TestCase

async def test_specific_error_handling():
    """Test that each test case now shows specific error details instead of generic messages"""
    print("🧪 Testing Enhanced Error Handling - Specific Failure Analysis")
    print("=" * 70)
    
    executor = EnhancedSeleniumExecutor()
    
    # Mock emit functions
    async def mock_emit_log(message, level='info', agent='Test'):
        print(f"📋 [{agent}] {level.upper()}: {message}")
    
    async def mock_emit_progress(current, total, stage='Testing'):
        print(f"📊 Progress: {current}/{total} - {stage}")
    
    async def mock_emit_test_result(test_case, index=None):
        print(f"🎯 Test Result: {test_case.id} - {test_case.status}")
    
    # Test cases that should trigger different specific error types
    test_cases = [
        TestCase(
            id='test-001',
            title='Connection Refused Test',
            description='Test navigation to unreachable server',
            steps=[
                'Navigate to http://localhost:9999',  # This should trigger CONNECTION_REFUSED
                'Verify page loads'
            ],
            expectedResult='Page should load successfully',
            category='functional',
            status='pending'
        ),
        TestCase(
            id='test-002', 
            title='Invalid URL Test',
            description='Test navigation to malformed URL',
            steps=[
                'Navigate to invalid-url-format',  # This should trigger URL_MALFORMED 
                'Check page content'
            ],
            expectedResult='Should handle invalid URL gracefully',
            category='functional',
            status='pending'
        ),
        TestCase(
            id='test-003',
            title='Timeout Test',
            description='Test with elements that don\'t exist',
            steps=[
                'Navigate to https://httpbin.org/delay/10',  # This should trigger TIMEOUT_ERROR
                'Click on non-existent element',
                'Verify navigation'
            ],
            expectedResult='Should find elements quickly',
            category='functional', 
            status='pending'
        )
    ]
    
    print(f"🚀 Testing {len(test_cases)} test cases for specific error analysis...")
    print()
    
    try:
        execution_id = 'enhanced-test-' + str(asyncio.get_event_loop().time())[:8]
        results = await executor.execute_tests(
            test_cases,
            execution_id,
            mock_emit_log,
            mock_emit_progress,
            mock_emit_test_result
        )
        
        print("\n" + "=" * 70)
        print("📊 ENHANCED ERROR ANALYSIS RESULTS")
        print("=" * 70)
        
        for i, result in enumerate(results, 1):
            print(f"\n🧪 Test Case {i}: {result.title}")
            print(f"   Status: {result.status}")
            print(f"   Result: {result.actualResult}")
            
            if result.failureDetails:
                print(f"   🔍 SPECIFIC FAILURE ANALYSIS:")
                print(f"   ├─ Category: {result.failureDetails.category}")
                print(f"   ├─ Error Type: {result.failureDetails.errorType}") 
                print(f"   ├─ Reason: {result.failureDetails.reason}")
                if result.failureDetails.suggestedFix:
                    print(f"   └─ 💡 Fix: {result.failureDetails.suggestedFix}")
                else:
                    print(f"   └─ No suggested fix available")
            else:
                print(f"   ❌ NO SPECIFIC FAILURE DETAILS - Still using old system!")
            
            print("-" * 50)
            
        # Summary
        failed_with_details = sum(1 for r in results if r.status == 'failed' and r.failureDetails)
        failed_total = sum(1 for r in results if r.status == 'failed') 
        
        print(f"\n📈 ENHANCEMENT VERIFICATION:")
        print(f"   Total Failed Tests: {failed_total}")
        print(f"   Tests with Specific Error Details: {failed_with_details}")
        print(f"   Enhancement Success Rate: {(failed_with_details/failed_total)*100:.1f}%" if failed_total > 0 else "No failures to analyze")
        
        if failed_with_details == failed_total and failed_total > 0:
            print("   ✅ SUCCESS: All failed tests now have specific error analysis!")
        elif failed_with_details > 0:
            print("   ⚠️  PARTIAL: Some tests have enhanced error details")  
        else:
            print("   ❌ FAILED: Tests still show generic error messages")
            
    except Exception as e:
        print(f"❌ Test execution error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_specific_error_handling())
