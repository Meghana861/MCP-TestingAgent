#!/usr/bin/env python3
"""
Demo script to showcase the self-healing feature in the Testing Agent
"""

import asyncio
import json
import sys
import os
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.models.schemas import TestCase
from backend.services.enhanced_selenium_executor import enhanced_selenium_executor

async def demo_self_healing():
    """Demo the self-healing functionality"""
    
    print("="*80)
    print("🩹 SELF-HEALING TESTING AGENT DEMO")
    print("="*80)
    
    # Create test cases that might trigger self-healing
    test_cases = [
        TestCase(
            id="self-heal-1",
            title="Link Navigation Test - Self Healing Demo",
            description="Test link navigation with potential element staleness",
            steps=[
                "Navigate to https://example.com",
                "Find and click links",
                "Verify navigation"
            ],
            expectedResult="All links should navigate successfully",
            category="functional"
        ),
        TestCase(
            id="self-heal-2", 
            title="Form Element Test - Self Healing Demo",
            description="Test form elements with potential failures",
            steps=[
                "Navigate to https://httpbin.org/forms/post",
                "Find form elements",
                "Interact with form"
            ],
            expectedResult="Form elements should be accessible",
            category="functional"
        )
    ]
    
    # Mock emit functions for demo
    async def mock_emit_log(message, level, agent):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level.upper()}: {message}")
    
    async def mock_emit_progress(current, total, stage):
        progress = (current / total) * 100
        print(f"Progress: {progress:.1f}% - {stage}")
    
    async def mock_emit_test_result(test_case, execution_id):
        print(f"\n📊 Test Result for: {test_case.title}")
        print(f"   Status: {test_case.status}")
        print(f"   Self-Healing Attempted: {test_case.selfHealingAttempted}")
        print(f"   Self-Healing Status: {test_case.selfHealingStatus}")
        if test_case.selfHealingSteps:
            print("   Self-Healing Steps:")
            for i, step in enumerate(test_case.selfHealingSteps, 1):
                print(f"     {i}. {step}")
        print(f"   Result: {test_case.actualResult}")
        print()
    
    try:
        # Execute tests with self-healing
        print("🚀 Starting enhanced test execution with self-healing...")
        print("   Note: This demo will show self-healing in action when elements fail")
        print()
        
        results = await enhanced_selenium_executor.execute_tests(
            test_cases,
            "demo-execution-001",
            mock_emit_log,
            mock_emit_progress,
            mock_emit_test_result
        )
        
        print("\n" + "="*80)
        print("📈 SELF-HEALING SUMMARY")
        print("="*80)
        
        total_tests = len(results)
        healing_attempted = sum(1 for tc in results if tc.selfHealingAttempted)
        healing_successful = sum(1 for tc in results if tc.selfHealingStatus == 'Success')
        healing_partial = sum(1 for tc in results if tc.selfHealingStatus == 'Partial')
        healing_failed = sum(1 for tc in results if tc.selfHealingStatus == 'Failed')
        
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
            print(f"   Self-Healing: {test_case.selfHealingAttempted}")
            if test_case.selfHealingAttempted:
                print(f"   Healing Status: {test_case.selfHealingStatus}")
                if test_case.selfHealingSteps:
                    print("   Healing Steps Taken:")
                    for j, step in enumerate(test_case.selfHealingSteps, 1):
                        print(f"     {j}. {step}")
        
        print("\n" + "="*80)
        print("✅ SELF-HEALING DEMO COMPLETED")
        print("="*80)
        print("The self-healing feature is now active in your Testing Agent!")
        print("Frontend will display self-healing status in both Business Summary and QA Detailed sections.")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Starting Self-Healing Demo...")
    asyncio.run(demo_self_healing())
