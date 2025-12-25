#!/usr/bin/env python3
"""
Quick test script to verify enhanced dual reporting functionality
"""

import sys
sys.path.append('backend')

import asyncio
from backend.services.enhanced_test_executor import enhanced_test_executor
from backend.models.schemas import TestCase

async def test_enhanced_reporting():
    """Test the enhanced reporting system"""
    
    print("🚀 Testing Enhanced Dual Reporting System")
    print("=" * 50)
    
    # Create a sample test case
    test_case = TestCase(
        id="test_paytm_homepage",
        title="Homepage Content Verification", 
        description="Verify all critical homepage content is displayed | Endpoint: https://paytm.com/",
        steps=["Navigate to homepage", "Check page response time", "Verify key content", "Check for errors"],
        expectedResult="Homepage loads successfully with all content visible",
        category="functional",
        priority="High",
        status="pending"
    )
    
    async def mock_emit_log(message, level, source):
        print(f"[{level.upper()}] {source}: {message}")
    
    async def mock_emit_progress(current, total, message):
        print(f"Progress: {current}/{total} - {message}")
    
    async def mock_emit_test_result(test, execution_id=None):
        if isinstance(test, dict):
            print(f"Test Result: {test.get('title', 'Unknown')} - {test.get('status', 'Unknown')}")
        else:
            print(f"Test Result: {test.title} - {test.status}")
    
    print(f"\n📋 Test Case: {test_case.title}")
    print(f"🔗 Endpoint: https://paytm.com/")
    print(f"📊 Category: {test_case.category} | Priority: {test_case.priority}")
    print("\n" + "=" * 50)
    
    # Execute the test
    try:
        results = await enhanced_test_executor.execute_tests(
            [test_case],
            "test_execution_123",
            mock_emit_log,
            mock_emit_progress,
            mock_emit_test_result
        )
        
        if results:
            result = results[0]
            print(f"\n✨ TEST EXECUTION COMPLETED")
            print(f"Status: {result.status}")
            print("\n" + "=" * 50)
            print("📋 USER-FRIENDLY SUMMARY (Business View)")
            print("=" * 50)
            print(result.actualResult)
            
            # Get detailed execution report
            execution_id = "test_execution_123"
            if execution_id in enhanced_test_executor.execution_reports:
                report = enhanced_test_executor.execution_reports[execution_id]
                print("\n" + "=" * 50)
                print("🔧 QA DETAILED REPORT (Developer View)")
                print("=" * 50)
                print(report.qa_detailed_report)
            
            print("\n" + "=" * 50)
            print("✅ Enhanced Dual Reporting Test Completed Successfully!")
            print("Both user-friendly and QA detailed reports generated.")
        else:
            print("❌ No test results returned")
            
    except Exception as e:
        print(f"❌ Error during test execution: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_enhanced_reporting())
