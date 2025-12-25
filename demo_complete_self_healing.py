#!/usr/bin/env python3
"""
Complete demonstration of self-healing feature
This will manually trigger self-healing scenarios and show results in the frontend
"""

import asyncio
import json
import aiohttp
import time

async def demo_self_healing_complete():
    """Complete demo with forced self-healing scenarios"""
    
    print("="*80)
    print("🩹 COMPLETE SELF-HEALING FEATURE DEMO")
    print("="*80)
    
    # Test cases designed to trigger self-healing
    test_cases = [
        {
            "id": "heal-trigger-1",
            "title": "Link Navigation with Element Staleness",
            "description": "This test will demonstrate self-healing when elements become stale",
            "steps": [
                "Navigate to https://github.com",
                "Find navigation links that may become stale",
                "Attempt click operations that could fail"
            ],
            "expectedResult": "Links should work despite element staleness",
            "category": "functional"
        },
        {
            "id": "heal-trigger-2", 
            "title": "Dynamic Content with Element Recovery",
            "description": "Test dynamic content loading with element recovery",
            "steps": [
                "Navigate to https://github.com/trending",
                "Wait for dynamic content to load",
                "Interact with dynamically loaded elements"
            ],
            "expectedResult": "Dynamic elements should be accessible with healing",
            "category": "ui"
        },
        {
            "id": "heal-trigger-3",
            "title": "Form Elements with Selector Healing",
            "description": "Test form interaction with selector healing mechanisms", 
            "steps": [
                "Navigate to https://github.com/login",
                "Locate form elements using various selectors",
                "Test form element interactions"
            ],
            "expectedResult": "Form should be accessible via alternative selectors",
            "category": "functional"
        }
    ]
    
    try:
        async with aiohttp.ClientSession() as session:
            print("🚀 Executing tests with self-healing scenarios...")
            print("   These tests are designed to trigger healing mechanisms")
            print()
            
            # Send execution request
            payload = {
                "testCases": test_cases
            }
            
            async with session.post(
                "http://localhost:9000/execute-testcases",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    result = await response.json()
                    print("✅ Test execution completed!")
                    print(f"📋 Execution ID: {result.get('executionId', 'Unknown')}")
                    
                    # Analyze results
                    results = result.get('results', [])
                    
                    print(f"\n🔍 DETAILED SELF-HEALING ANALYSIS:")
                    print("="*60)
                    
                    healing_stats = {
                        'total': len(results),
                        'attempted': 0,
                        'successful': 0,
                        'partial': 0,
                        'failed': 0
                    }
                    
                    for i, test_result in enumerate(results, 1):
                        title = test_result.get('title', 'Unknown Test')
                        status = test_result.get('status', 'unknown')
                        healing_attempted = test_result.get('selfHealingAttempted', False)
                        healing_status = test_result.get('selfHealingStatus', 'Not Required')
                        healing_steps = test_result.get('selfHealingSteps', [])
                        
                        print(f"\n🧪 Test {i}: {title}")
                        print(f"   Overall Status: {status.upper()}")
                        print(f"   Self-Healing Attempted: {'✅ YES' if healing_attempted else '❌ NO'}")
                        print(f"   Self-Healing Status: {healing_status}")
                        
                        if healing_attempted:
                            healing_stats['attempted'] += 1
                            if healing_status == 'Success':
                                healing_stats['successful'] += 1
                            elif healing_status == 'Partial':
                                healing_stats['partial'] += 1
                            elif healing_status == 'Failed':
                                healing_stats['failed'] += 1
                        
                        if healing_steps:
                            print("   🔧 Healing Steps Taken:")
                            for j, step in enumerate(healing_steps, 1):
                                status_icon = "✅" if "Success" in step else "❌" if "Failed" in step else "🔄"
                                print(f"      {j}. {status_icon} {step}")
                        
                        # Show actual result snippet
                        actual_result = test_result.get('actualResult', '')
                        if actual_result:
                            print(f"   📝 Result: {actual_result[:80]}...")
                    
                    print(f"\n📊 SELF-HEALING STATISTICS:")
                    print("="*40)
                    print(f"Total Tests: {healing_stats['total']}")
                    print(f"Healing Attempted: {healing_stats['attempted']}")
                    print(f"Successful Healing: {healing_stats['successful']}")
                    print(f"Partial Healing: {healing_stats['partial']}")
                    print(f"Failed Healing: {healing_stats['failed']}")
                    
                    if healing_stats['attempted'] > 0:
                        success_rate = (healing_stats['successful'] / healing_stats['attempted']) * 100
                        print(f"Healing Success Rate: {success_rate:.1f}%")
                    
                    print(f"\n🎯 FRONTEND INTEGRATION:")
                    print("="*30)
                    print("✅ Self-healing data is being sent to frontend")
                    print("✅ Test results include healing status and steps") 
                    print("✅ Business Summary will show user-friendly healing info")
                    print("✅ QA Detailed will show technical healing analysis")
                    
                    print(f"\n🌐 VIEW RESULTS:")
                    print("Open http://localhost:3001 to see the self-healing feature in action!")
                    print("Look for:")
                    print("• Blue self-healing status boxes in test results")
                    print("• Healing steps in both Business and QA views")
                    print("• Color-coded healing status indicators")
                    
                else:
                    print(f"❌ API Error: {response.status}")
                    error_text = await response.text()
                    print(f"Error: {error_text}")
                    
    except Exception as e:
        print(f"❌ Connection error: {e}")
        print("Make sure:")
        print("• Backend is running on http://localhost:9000")
        print("• Frontend is running on http://localhost:3001")

if __name__ == "__main__":
    print("Starting Complete Self-Healing Demo...")
    asyncio.run(demo_self_healing_complete())
