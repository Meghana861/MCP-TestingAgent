#!/usr/bin/env python3
"""
Direct test of enhanced self-healing functionality
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.services.enhanced_test_executor import enhanced_test_executor
from backend.models.schemas import TestCase
import json

def test_direct_healing():
    """Test self-healing directly"""
    print("🩺 Direct Enhanced Self-Healing Test")
    print("=" * 60)
    
    # Create a test case
    test_case_data = {
        "id": "direct_healing_test",
        "title": "Supabase Login Flow Test",
        "description": "Test login functionality on Supabase website - https://supabase.com/login",
        "category": "functional",
        "priority": "High",
        "expectedResult": "User should be able to login successfully with valid credentials",
        "steps": [
            "Navigate to Supabase login page",
            "Enter email address", 
            "Enter password",
            "Click login button",
            "Verify successful login"
        ]
    }
    
    # Convert to TestCase object
    test_case = TestCase(**test_case_data)
    
    print(f"🧪 Testing: {test_case.title}")
    print(f"📍 Description: {test_case.description}")
    print(f"🎯 Category: {test_case.category}")
    
    # Execute the test
    execution_id = "direct-healing-test"
    print(f"\n🚀 Executing test with enhanced self-healing...")
    
    # Create mock callback functions for the async executor
    async def mock_emit_log(message, level=None, source=None):
        print(f"   Log: {message}")
    
    async def mock_emit_progress(current, total, stage):
        print(f"   Progress: {current}/{total} - {stage}")
    
    async def mock_emit_test_result(result, execution_id=None):
        print(f"   Test Result: {result}")
    
    # Run the async method
    import asyncio
    async def run_test():
        return await enhanced_test_executor.execute_tests(
            [test_case], 
            execution_id,
            mock_emit_log,
            mock_emit_progress, 
            mock_emit_test_result,
            "https://supabase.com"
        )
    
    # Execute the test
    test_results = asyncio.run(run_test())
    
    print(f"\n📊 EXECUTION RESULTS:")
    
    if test_results:
        test_result = test_results[0]  # Get the first (and only) test result
        
        print(f"   Test Status: {test_result.status}")
        print(f"   Healing Attempted: {test_result.selfHealingAttempted}")
        print(f"   Healing Status: {test_result.selfHealingStatus}")
        
        healing_steps = test_result.selfHealingSteps or []
        print(f"\n🩹 SELF-HEALING DETAILS ({len(healing_steps)} steps):")
        
        if healing_steps:
            for i, step in enumerate(healing_steps, 1):
                print(f"   {i}. {step}")
        else:
            print("   No healing steps found")
            
        print(f"\n📋 TEST CASE DETAILS:")
        print(f"   Test ID: {test_result.id}")
        print(f"   Title: {test_result.title}")
        print(f"   Actual Result: {test_result.actualResult[:200] if test_result.actualResult else 'None'}...")
        
        # Check actual result for healing information
        if test_result.actualResult and ('healing' in test_result.actualResult.lower() or 'self-healing' in test_result.actualResult.lower()):
            print("   ✅ Actual result includes healing information")
        else:
            print("   ❌ Actual result missing healing information")
            
    else:
        print("   ❌ No test results found")
    
    print(f"\n✅ Direct self-healing test completed!")
    print(f"💡 The enhanced system now shows realistic healing scenarios!")

if __name__ == "__main__":
    test_direct_healing()
