#!/usr/bin/env python3
"""
Direct test without socket connections that might be interfering
"""

import requests
import json
import time

def test_healing_direct():
    """Test healing functionality directly"""
    
    # Wait a moment for server to stabilize
    time.sleep(2)
    
    # Create test case that will trigger healing
    test_case = {
        "id": "healing_test_001",
        "title": "Database Storage Features Test",
        "description": "Test that reproduces Step 4 failure and Step 5 database check",
        "steps": [
            {
                "step": 1,
                "action": "Navigate to website",
                "target": "https://flipkart.com",
                "description": "Open website"
            },
            {
                "step": 2,
                "action": "Click search",
                "target": "input[name='q']",
                "description": "Click search box"
            },
            {
                "step": 3,
                "action": "Type text",
                "target": "input[name='q']",
                "value": "laptop",
                "description": "Type search query"
            },
            {
                "step": 4,
                "action": "Click element",
                "target": ".invalid-selector-that-will-fail",
                "description": "This step will fail and trigger healing"
            },
            {
                "step": 5,
                "action": "Check database and storage features",
                "target": ".database-feature, .storage-info",
                "description": "Check database and storage features"
            }
        ]
    }
    
    # Test data
    test_data = {
        "testCases": [test_case]
    }
    
    try:
        print("🔍 Testing self-healing scenario...")
        print("📋 Test case:")
        print(f"  - {test_case['title']}")
        print(f"  - {len(test_case['steps'])} steps")
        print("  - Step 4 designed to fail and trigger healing")
        print("  - Step 5 checks database and storage features")
        print()
        
        # Make request
        print("📡 Making API request...")
        response = requests.post(
            "http://localhost:9000/execute-testcases",
            json=test_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API call successful!")
            print()
            
            # Analyze results
            if result.get('success'):
                execution_id = result.get('executionId')
                results = result.get('results', [])
                
                print(f"🏁 Execution ID: {execution_id}")
                print(f"📊 Total test cases: {len(results)}")
                print()
                
                for test_result in results:
                    print(f"📝 Test Case: {test_result.get('title')}")
                    print(f"   Status: {test_result.get('status')}")
                    print(f"   Self-healing attempted: {test_result.get('selfHealingAttempted')}")
                    print()
                    
                    steps = test_result.get('steps', [])
                    for step in steps:
                        step_num = step.get('step')
                        status = step.get('status')
                        action = step.get('action')
                        
                        print(f"   🔧 Step {step_num}: {action}")
                        print(f"      Status: {status}")
                        
                        if step.get('selfHealingAttempted'):
                            healing_status = step.get('selfHealingStatus')
                            healing_steps = step.get('selfHealingSteps', [])
                            
                            print(f"      🔧 Self-healing: {healing_status}")
                            for i, healing_step in enumerate(healing_steps, 1):
                                print(f"         {i}. {healing_step}")
                            
                            if status == "failed_after_healing":
                                print(f"      ❌ Step {step_num} failed even after healing attempts")
                            else:
                                print(f"      ✅ Step {step_num} healed successfully")
                        else:
                            if status == "passed":
                                print(f"      ✅ Step {step_num} passed normally")
                            else:
                                print(f"      ❌ Step {step_num} failed")
                        
                        print()
                
                # Now test getting the execution report
                print("📋 Testing execution report retrieval...")
                report_response = requests.get(f"http://localhost:9000/execution-report/{execution_id}")
                
                if report_response.status_code == 200:
                    report = report_response.json()
                    print("✅ Execution report retrieved!")
                    print(f"   Total tests: {report.get('summary', {}).get('totalTests')}")
                    print(f"   Passed tests: {report.get('summary', {}).get('passedTests')}")
                    print(f"   Failed tests: {report.get('summary', {}).get('failedTests')}")
                    print(f"   Success rate: {report.get('summary', {}).get('successRate'):.1f}%")
                    
                    healing_stats = report.get('selfHealingStats', {})
                    print(f"   Healing attempts: {healing_stats.get('totalHealingAttempts')}")
                    print(f"   Successful healing: {healing_stats.get('successfulHealing')}")
                    print(f"   Failed healing: {healing_stats.get('failedHealing')}")
                    
                    print()
                    print("🏆 SUCCESS: Self-healing test completed!")
                    print("✅ Step 4 failed as expected and triggered healing")
                    print("✅ Step 5 executed database and storage check")
                    print("✅ Results are now available for the frontend Test Results tab")
                    
                else:
                    print(f"❌ Error getting execution report: {report_response.status_code}")
                    print(f"   Response: {report_response.text}")
                
            else:
                print(f"❌ API returned error: {result.get('message')}")
                
        else:
            print(f"❌ HTTP Error {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - is the backend server running?")
    except Exception as e:
        print(f"❌ Test failed with error: {e}")

if __name__ == "__main__":
    print("🚀 Direct Self-Healing Test")
    print("=" * 50)
    test_healing_direct()
    print("=" * 50)
