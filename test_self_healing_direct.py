#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

import asyncio
from dataclasses import dataclass
from typing import List

@dataclass
class TestCase:
    id: str
    title: str
    description: str
    steps: List[str]
    expectedResult: str
    actualResult: str = ""
    status: str = 'pending'
    category: str = 'functional'
    priority: str = 'Medium'

async def test_self_healing_simulation():
    """Test the self-healing simulation directly"""
    
    print("🚀 Testing Self-Healing Simulation")
    print("=" * 50)
    
    # Import the enhanced test executor
    from backend.services.enhanced_test_executor import EnhancedTestExecutor
    
    # Create test executor
    executor = EnhancedTestExecutor()
    
    # Create test cases that should trigger self-healing
    test_cases = [
        TestCase(
            id="paytm_login_test",
            title="Paytm Login Authentication Test",
            description="Test login functionality on Paytm website at https://paytm.com",
            steps=[
                "Open Paytm homepage",
                "Click on Sign In button", 
                "Enter valid username",
                "Enter password",
                "Click login button"
            ],
            expectedResult="User should be logged in successfully",
            category="functional",
            priority="High"
        ),
        TestCase(
            id="paytm_payment_test",
            title="Paytm Payment Processing Test", 
            description="Test bill payment flow on Paytm platform https://paytm.com/recharge",
            steps=[
                "Navigate to bill payment section",
                "Select electricity bill",
                "Enter bill details", 
                "Choose payment method",
                "Complete payment"
            ],
            expectedResult="Payment should be processed successfully",
            category="functional",
            priority="Critical"
        )
    ]
    
    async def mock_emit(message, level="info", agent="Test"):
        print(f"[{agent}] {message}")
    
    async def mock_progress(current, total, message):
        print(f"Progress: {current}/{total} - {message}")
    
    async def mock_test_result(test_result, execution_id):
        print(f"✅ Test Result for {test_result.get('id', 'unknown')}:")
        print(f"   Status: {test_result.get('status', 'unknown')}")
        print(f"   Self-Healing Attempted: {test_result.get('selfHealingAttempted', False)}")
        print(f"   Self-Healing Status: {test_result.get('selfHealingStatus', 'Unknown')}")
        print(f"   Self-Healing Steps: {test_result.get('selfHealingSteps', [])}")
        print()
    
    # Execute tests
    execution_id = "test-execution-123"
    website_url = "https://paytm.com"
    
    print(f"🔄 Executing {len(test_cases)} test cases...")
    print(f"🌐 Website URL: {website_url}")
    print()
    
    try:
        results = await executor.execute_tests(
            test_cases=test_cases,
            execution_id=execution_id,
            emit_log=mock_emit,
            emit_progress=mock_progress,
            emit_test_result=mock_test_result,
            website_url=website_url
        )
        
        print("🎯 EXECUTION SUMMARY:")
        print(f"Total tests: {len(results)}")
        
        for i, result in enumerate(results, 1):
            print(f"\n{i}. {result.title}")
            print(f"   Status: {result.status}")
            print(f"   Self-Healing Attempted: {getattr(result, 'selfHealingAttempted', 'Not set')}")
            print(f"   Self-Healing Status: {getattr(result, 'selfHealingStatus', 'Not set')}")
            
        # Check the execution report
        report = executor.get_execution_report(execution_id)
        if report and 'detailed_reports' in report:
            print(f"\n📊 DETAILED REPORTS: {len(report['detailed_reports'])} found")
            for dr in report['detailed_reports']:
                print(f"   - {dr.test_name}")
                print(f"     Self-healing attempted: {dr.self_healing_attempted}")
                print(f"     Self-healing status: {dr.self_healing_status}")
                print(f"     Self-healing steps: {dr.self_healing_steps}")
                
        print("\n✅ Self-healing simulation test completed!")
        
    except Exception as e:
        print(f"❌ Error during test execution: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    asyncio.run(test_self_healing_simulation())
