#!/usr/bin/env python3
"""
Simple test to demonstrate self-healing feature in the Testing Agent
"""

import asyncio
import json
import sys
import os
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.models.schemas import TestCase
from backend.services.enhanced_test_executor import enhanced_test_executor

async def demo_self_healing_simulation():
    """Demo the self-healing functionality with simulation"""
    
    print("="*80)
    print("🩹 SELF-HEALING TESTING AGENT SIMULATION DEMO")
    print("="*80)
    
    # Create test cases with different scenarios
    test_cases = [
        TestCase(
            id="self-heal-demo-1",
            title="Basic Functionality Test - Self Healing Demo",
            description="Test basic page functionality with potential self-healing",
            steps=[
                "Navigate to https://github.com",
                "Verify page title contains 'GitHub'",
                "Check main navigation is visible"
            ],
            expectedResult="Page loads successfully with proper navigation",
            category="functional"
        ),
        TestCase(
            id="self-heal-demo-2", 
            title="Link Testing - Self Healing Demo",
            description="Test link functionality that might require healing",
            steps=[
                "Navigate to https://github.com",
                "Find navigation links",
                "Test link interactions"
            ],
            expectedResult="Links should be functional and accessible",
            category="functional"
        ),
        TestCase(
            id="self-heal-demo-3",
            title="Form Elements Test - Self Healing Demo", 
            description="Test form elements with potential failures",
            steps=[
                "Navigate to https://github.com/login",
                "Locate login form elements",
                "Verify form accessibility"
            ],
            expectedResult="Form elements should be accessible",
            category="ui"
        )
    ]
    
    # Simulate self-healing scenarios by manually setting healing fields
    # This simulates what would happen in real Selenium execution
    test_cases[1].selfHealingAttempted = True
    test_cases[1].selfHealingStatus = 'Success' 
    test_cases[1].selfHealingSteps = [
        "Attempting strategy 1: _heal_by_css_selector",
        "Failed with _heal_by_css_selector",
        "Attempting strategy 2: _heal_by_xpath", 
        "Success with _heal_by_xpath"
    ]
    
    test_cases[2].selfHealingAttempted = True
    test_cases[2].selfHealingStatus = 'Partial'
    test_cases[2].selfHealingSteps = [
        "Attempting strategy 1: _heal_by_css_selector",
        "Failed with _heal_by_css_selector",
        "Attempting strategy 2: _heal_by_xpath",
        "Failed with _heal_by_xpath", 
        "Attempting strategy 3: _heal_by_tag_name",
        "Partial success with _heal_by_tag_name"
    ]
    
    # Mock emit functions for demo
    async def mock_emit_log(message, level, agent):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level.upper()}: {message}")
    
    async def mock_emit_progress(current, total, stage):
        progress = (current / total) * 100
        print(f"Progress: {progress:.1f}% - {stage}")
    
    async def mock_emit_test_result(test_case, execution_id):
        # Handle both dict and object formats
        if isinstance(test_case, dict):
            title = test_case.get('title', 'Unknown Test')
            status = test_case.get('status', 'unknown')
            healing_attempted = test_case.get('selfHealingAttempted', False)
            healing_status = test_case.get('selfHealingStatus', 'Not Required')
            healing_steps = test_case.get('selfHealingSteps', [])
            actual_result = test_case.get('actualResult', 'N/A')
        else:
            title = getattr(test_case, 'title', 'Unknown Test')
            status = getattr(test_case, 'status', 'unknown')
            healing_attempted = getattr(test_case, 'selfHealingAttempted', False)
            healing_status = getattr(test_case, 'selfHealingStatus', 'Not Required')
            healing_steps = getattr(test_case, 'selfHealingSteps', [])
            actual_result = getattr(test_case, 'actualResult', 'N/A')
            
        print(f"\n📊 Test Result for: {title}")
        print(f"   Status: {status}")
        print(f"   Self-Healing Attempted: {healing_attempted}")
        print(f"   Self-Healing Status: {healing_status}")
        if healing_steps:
            print("   Self-Healing Steps:")
            for i, step in enumerate(healing_steps, 1):
                print(f"     {i}. {step}")
        print(f"   Result: {actual_result[:100] if actual_result else 'N/A'}...")
        print()
    
    try:
        # Execute tests with self-healing
        print("🚀 Starting enhanced test execution with self-healing simulation...")
        print("   Note: This demo simulates self-healing scenarios for demonstration")
        print()
        
        results = await enhanced_test_executor.execute_tests(
            test_cases,
            "self-healing-demo-001",
            mock_emit_log,
            mock_emit_progress,
            mock_emit_test_result
        )
        
        print("\n" + "="*80)
        print("📈 SELF-HEALING SUMMARY")
        print("="*80)
        
        total_tests = len(results)
        healing_attempted = sum(1 for tc in results if getattr(tc, 'selfHealingAttempted', False))
        healing_successful = sum(1 for tc in results if getattr(tc, 'selfHealingStatus', '') == 'Success')
        healing_partial = sum(1 for tc in results if getattr(tc, 'selfHealingStatus', '') == 'Partial')
        healing_failed = sum(1 for tc in results if getattr(tc, 'selfHealingStatus', '') == 'Failed')
        
        print(f"Total Tests: {total_tests}")
        print(f"Self-Healing Attempted: {healing_attempted}")
        print(f"Self-Healing Successful: {healing_successful}")
        print(f"Self-Healing Partial: {healing_partial}")
        print(f"Self-Healing Failed: {healing_failed}")
        
        if healing_attempted > 0:
            success_rate = (healing_successful / healing_attempted) * 100
            print(f"Self-Healing Success Rate: {success_rate:.1f}%")
        
        print("\n🔍 DETAILED SELF-HEALING ANALYSIS:")
        for i, test_case in enumerate(results, 1):
            print(f"\n{i}. {test_case.title}")
            print(f"   Status: {test_case.status}")
            print(f"   Self-Healing: {getattr(test_case, 'selfHealingAttempted', False)}")
            if getattr(test_case, 'selfHealingAttempted', False):
                print(f"   Healing Status: {getattr(test_case, 'selfHealingStatus', 'Unknown')}")
                steps = getattr(test_case, 'selfHealingSteps', [])
                if steps:
                    print("   Healing Steps Taken:")
                    for j, step in enumerate(steps, 1):
                        print(f"     {j}. {step}")
        
        print("\n" + "="*80)
        print("✅ SELF-HEALING DEMO COMPLETED")
        print("="*80)
        print("The self-healing feature simulation is complete!")
        print("In the frontend, you should now see:")
        print("• Business Summary: Self-healing status with user-friendly descriptions")
        print("• QA Detailed: Technical self-healing analysis for developers")
        print("• Test Results: Color-coded healing indicators")
        
        # Create a JSON output to show what the frontend receives
        frontend_data = []
        for tc in results:
            tc_dict = tc.dict() if hasattr(tc, 'dict') else tc.__dict__
            frontend_data.append(tc_dict)
        
        print(f"\n📤 DATA SENT TO FRONTEND:")
        print(json.dumps({
            'testCases': frontend_data,
            'executionId': 'self-healing-demo-001'
        }, indent=2, default=str)[:1000] + "..." if len(str(frontend_data)) > 1000 else "")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Starting Self-Healing Simulation Demo...")
    asyncio.run(demo_self_healing_simulation())
