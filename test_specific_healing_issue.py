#!/usr/bin/env python3
"""
Specific Test to Replicate Self-Healing Failure
This replicates the exact issue: "Step 4 failed even after healing attempts"
"""

import requests
import json
import time
from pprint import pprint

BASE_URL = "http://localhost:9000"

def test_failing_step_scenario():
    """Test the exact scenario mentioned in the issue"""
    print("🔍 Testing Failing Step Scenario...")
    
    # Create a test case that matches the failing pattern
    test_case = {
        "id": "failing_step_test",
        "title": "Database and Storage Features Test",
        "description": "Test that reproduces Step 4 failure and Step 5 database/storage check",
        "steps": [
            {
                "step": 1,
                "action": "Navigate to website",
                "target": "https://flipkart.com",
                "description": "Open the target website"
            },
            {
                "step": 2,
                "action": "Click element",
                "target": ".search-input, input[name='q']",
                "description": "Click search input"
            },
            {
                "step": 3,
                "action": "Type text",
                "target": ".search-input, input[name='q']",
                "value": "laptop",
                "description": "Type search query"
            },
            {
                "step": 4,
                "action": "Click element",
                "target": ".invalid-selector-that-will-fail",
                "description": "This step is designed to fail and trigger healing"
            },
            {
                "step": 5,
                "action": "Check database and storage features",
                "target": ".database-feature, .storage-info, [data-testid='storage']",
                "description": "Check database and storage features"
            }
        ]
    }
    
    return test_case

def test_execute_testcases_endpoint():
    """Test the main execute-testcases endpoint used by the frontend"""
    test_case = test_failing_step_scenario()
    
    print("🧪 Testing execute-testcases endpoint...")
    
    try:
        response = requests.post(f"{BASE_URL}/execute-testcases", json={
            "testCases": [test_case]
        })
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Execute testcases response:")
            pprint(result, depth=4)
            
            # Check for healing results
            if 'results' in result:
                for test_result in result['results']:
                    print(f"\n📊 Test Result: {test_result.get('id')}")
                    print(f"   Status: {test_result.get('status')}")
                    
                    if 'steps' in test_result:
                        for step in test_result['steps']:
                            step_num = step.get('step', 'unknown')
                            step_status = step.get('status', 'unknown')
                            print(f"   Step {step_num}: {step_status}")
                            
                            # Check for healing info
                            if step.get('selfHealingAttempted'):
                                print(f"     🔧 Self-healing attempted: {step.get('selfHealingStatus')}")
                                if step.get('selfHealingSteps'):
                                    for healing_step in step.get('selfHealingSteps', []):
                                        print(f"       - {healing_step}")
            
            return result
        else:
            print(f"❌ HTTP Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception during execute-testcases: {e}")
        return None

def test_unified_healing_flow():
    """Test the unified session and healing flow"""
    print("\n🔄 Testing Unified Healing Flow...")
    
    # 1. Start unified session
    try:
        session_response = requests.post(f"{BASE_URL}/start-unified-session", json={
            "testCaseTitle": "Database Storage Features Test",
            "targetUrl": "https://flipkart.com",
            "browser": "chromium"
        })
        
        if session_response.status_code != 200:
            print(f"❌ Failed to start session: {session_response.text}")
            return None
            
        session_data = session_response.json()
        if not session_data.get('success'):
            print(f"❌ Session failed: {session_data.get('message')}")
            return None
            
        session_id = session_data.get('sessionId')
        print(f"✅ Started session: {session_id}")
        
        # 2. Execute healing test
        test_case = test_failing_step_scenario()
        healing_response = requests.post(f"{BASE_URL}/execute-with-advanced-healing", json={
            "testCase": test_case,
            "url": "https://flipkart.com",
            "executionId": f"healing_test_{int(time.time())}"
        })
        
        if healing_response.status_code == 200:
            healing_result = healing_response.json()
            print("✅ Advanced healing response:")
            pprint(healing_result, depth=3)
            
            # 3. Check unified report
            report_response = requests.get(f"{BASE_URL}/unified-report/{session_id}")
            if report_response.status_code == 200:
                report_data = report_response.json()
                print("✅ Unified report:")
                pprint(report_data, depth=3)
            
            return healing_result
        else:
            print(f"❌ Healing failed: {healing_response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception in unified flow: {e}")
        return None

def analyze_healing_logs():
    """Check for logs and evidence of healing attempts"""
    print("\n📋 Analyzing Healing Logs...")
    
    try:
        # Check if there are recent sessions
        response = requests.get(f"{BASE_URL}/unified-report/latest")
        if response.status_code == 200:
            latest_data = response.json()
            print("✅ Latest report data:")
            pprint(latest_data, depth=3)
        else:
            print(f"ℹ️ No latest report available: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error checking logs: {e}")

def main():
    """Main test function"""
    print("🚀 Testing Self-Healing Failure Scenario")
    print("=" * 60)
    print("Replicating: 'Step 4 failed even after healing attempts'")
    print("           'Step 5: Check database and storage features'")
    print("=" * 60)
    
    # Test 1: Main frontend endpoint
    print("\n1️⃣ Testing Frontend Execute Endpoint")
    execute_result = test_execute_testcases_endpoint()
    
    # Test 2: Unified healing flow
    print("\n2️⃣ Testing Unified Healing Flow")
    unified_result = test_unified_healing_flow()
    
    # Test 3: Analyze logs
    print("\n3️⃣ Analyzing Results")
    analyze_healing_logs()
    
    print("\n" + "=" * 60)
    print("🏁 Test Summary")
    print("=" * 60)
    
    if execute_result:
        print("✅ Frontend execute endpoint working")
    else:
        print("❌ Frontend execute endpoint failed")
        
    if unified_result:
        print("✅ Unified healing flow working")
    else:
        print("❌ Unified healing flow failed")
    
    print("\nCheck the backend terminal for detailed healing logs!")

if __name__ == "__main__":
    main()
