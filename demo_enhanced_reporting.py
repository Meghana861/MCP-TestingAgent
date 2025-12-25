#!/usr/bin/env python3
"""
Test script to demonstrate the enhanced dual reporting with both success and failure scenarios
"""

import sys
sys.path.append('backend')

import asyncio
from backend.services.enhanced_test_executor import enhanced_test_executor
from backend.models.schemas import TestCase

async def demonstrate_enhanced_reporting():
    """Demonstrate both success and failure scenarios with enhanced reporting"""
    
    print("🚀 Enhanced Dual Reporting Demonstration")
    print("=" * 60)
    
    async def mock_emit_log(message, level, source):
        pass  # Silent for cleaner output
    
    async def mock_emit_progress(current, total, message):
        pass  # Silent for cleaner output
    
    async def mock_emit_test_result(test, execution_id=None):
        pass  # Silent for cleaner output
    
    # Test Case 1: Success Scenario
    print("\n🟢 SCENARIO 1: SUCCESSFUL TEST EXECUTION")
    print("=" * 60)
    
    success_test = TestCase(
        id="test_paytm_success",
        title="Homepage Performance Test", 
        description="Verify Paytm homepage loads quickly and all content is visible | Endpoint: https://paytm.com/",
        steps=["Navigate to homepage", "Check response time", "Verify content", "Check console"],
        expectedResult="Homepage loads successfully with good performance",
        category="functional",
        priority="High",
        status="pending"
    )
    
    # Force a success scenario by temporarily modifying success probability
    original_calc = enhanced_test_executor._calculate_success_probability
    enhanced_test_executor._calculate_success_probability = lambda action, test_case: 1.0  # 100% success
    
    success_results = await enhanced_test_executor.execute_tests(
        [success_test],
        "success_demo_123",
        mock_emit_log,
        mock_emit_progress,
        mock_emit_test_result
    )
    
    if success_results:
        result = success_results[0]
        print("\n📋 USER-FRIENDLY BUSINESS SUMMARY:")
        print("-" * 40)
        print(result.actualResult)
        
        # Get QA detailed report
        if "success_demo_123" in enhanced_test_executor.execution_reports:
            report = enhanced_test_executor.execution_reports["success_demo_123"]
            print("\n🔧 QA DETAILED DEVELOPER REPORT:")
            print("-" * 40)
            print(report.qa_detailed_report[:800] + "...")  # Truncate for demo
    
    # Test Case 2: Failure Scenario
    print("\n\n🔴 SCENARIO 2: FAILED TEST EXECUTION")
    print("=" * 60)
    
    failure_test = TestCase(
        id="test_paytm_failure",
        title="Homepage Security Validation", 
        description="Verify Paytm homepage security and error handling | Endpoint: https://paytm.com/",
        steps=["Navigate to homepage", "Check HTTPS", "Validate SSL", "Check errors"],
        expectedResult="Homepage passes all security checks",
        category="functional", 
        priority="High",
        status="pending"
    )
    
    # Force a failure scenario
    enhanced_test_executor._calculate_success_probability = lambda action, test_case: 0.25  # 25% success (1 of 4 steps fails)
    
    failure_results = await enhanced_test_executor.execute_tests(
        [failure_test],
        "failure_demo_456", 
        mock_emit_log,
        mock_emit_progress,
        mock_emit_test_result
    )
    
    if failure_results:
        result = failure_results[0]
        print("\n📋 USER-FRIENDLY BUSINESS SUMMARY:")
        print("-" * 40)
        print(result.actualResult)
        
        # Get QA detailed report
        if "failure_demo_456" in enhanced_test_executor.execution_reports:
            report = enhanced_test_executor.execution_reports["failure_demo_456"]
            print("\n🔧 QA DETAILED DEVELOPER REPORT:")
            print("-" * 40)
            print(report.qa_detailed_report[:800] + "...")  # Truncate for demo
    
    # Restore original function
    enhanced_test_executor._calculate_success_probability = original_calc
    
    print("\n\n✅ ENHANCED REPORTING DEMONSTRATION COMPLETE!")
    print("=" * 60)
    print("✨ The system now provides:")
    print("  • User-friendly business summaries with clear language")
    print("  • QA detailed technical reports with step-by-step execution")
    print("  • Performance metrics and supporting evidence") 
    print("  • Proper formatting with icons and structured sections")
    print("  • Dual audience targeting (business vs technical users)")

if __name__ == "__main__":
    asyncio.run(demonstrate_enhanced_reporting())
