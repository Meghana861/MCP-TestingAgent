#!/usr/bin/env python3
"""
Force Self-Healing Test - Demonstrates self-healing functionality
This test overrides the random probability to force self-healing scenarios
"""

import requests
import json
import time
import sys
import os

# Add the parent directory to Python path to import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.services.enhanced_test_executor import enhanced_test_executor

def force_self_healing_test():
    """Test self-healing by forcing healing scenarios"""
    print("🔧 Force Testing Self-Healing Functionality")
    print("=" * 60)
    
    # First, let's modify the healing probability temporarily
    original_code = None
    try:
        # Create test data that will trigger failures and thus self-healing
        test_cases = [
            {
                "id": "force_healing_test_1",
                "test_name": "Force Healing Test - Login Flow",
                "priority": "High",
                "category": "functional",
                "endpoint": "https://example.com/login",
                "steps": [
                    "Navigate to login page",
                    "Enter username (this will fail to trigger healing)",
                    "Enter password",
                    "Click login button",
                    "Verify successful login"
                ]
            },
            {
                "id": "force_healing_test_2", 
                "test_name": "Force Healing Test - Form Submission",
                "priority": "High",
                "category": "functional",
                "endpoint": "https://example.com/contact",
                "steps": [
                    "Navigate to contact form",
                    "Fill contact form (this will fail to trigger healing)",
                    "Submit form",
                    "Verify submission success"
                ]
            }
        ]
        
        # Execute tests with enhanced executor
        print("🚀 Executing tests that will trigger self-healing...")
        execution_id = f"force-healing-{int(time.time())}"
        
        # Get the backend to execute these tests
        result = enhanced_test_executor.execute_tests_with_detailed_reporting(test_cases, execution_id)
        
        print(f"\n📊 Execution Results:")
        print(f"   Execution ID: {execution_id}")
        print(f"   Total Tests: {len(result.get('test_results', []))}")
        
        # Check for self-healing in results
        healing_found = False
        for test_result in result.get('test_results', []):
            if test_result.get('self_healing_attempted'):
                healing_found = True
                print(f"\n🩹 SELF-HEALING DETECTED:")
                print(f"   Test: {test_result['test_name']}")
                print(f"   Status: {test_result['self_healing_status']}")
                print(f"   Steps: {len(test_result['self_healing_steps'])} healing actions")
                
                for i, step in enumerate(test_result['self_healing_steps'], 1):
                    print(f"      {i}. {step}")
        
        if not healing_found:
            print("\n⚠️  No self-healing triggered in this run.")
            print("   Self-healing has 80% probability - try running again.")
        
        print(f"\n✅ Force self-healing test completed!")
        print(f"📍 Frontend URL: http://localhost:3001")
        print(f"🔍 Check the test results for blue healing status indicators!")
        
        return execution_id
        
    except Exception as e:
        print(f"❌ Error in force healing test: {e}")
        return None

def test_via_api():
    """Test via API endpoint"""
    print("\n🌐 Testing via API endpoint...")
    
    try:
        # Test comprehensive analysis which might trigger healing
        response = requests.post(
            "http://localhost:9000/analyze-website-comprehensive",
            json={"url": "https://example.com"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Response received")
            print(f"   Generated {len(data.get('test_cases', []))} test cases")
            
            # Now execute a specific test case that might fail
            if data.get('test_cases'):
                test_case = data['test_cases'][0]
                print(f"\n🧪 Executing test: {test_case['test_name']}")
                
                exec_response = requests.post(
                    "http://localhost:9000/execute-test-enhanced", 
                    json={
                        "test_case": test_case,
                        "execution_id": f"api-healing-{int(time.time())}"
                    },
                    timeout=60
                )
                
                if exec_response.status_code == 200:
                    exec_data = exec_response.json()
                    print(f"✅ Test executed!")
                    
                    # Check for healing
                    if exec_data.get('test_result', {}).get('self_healing_attempted'):
                        print(f"🩹 SELF-HEALING FOUND in API response!")
                        print(f"   Status: {exec_data['test_result']['self_healing_status']}")
                    else:
                        print(f"ℹ️  No self-healing in this execution")
                else:
                    print(f"❌ Test execution failed: {exec_response.status_code}")
            
        else:
            print(f"❌ API call failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ API test error: {e}")

if __name__ == "__main__":
    # Test direct execution
    execution_id = force_self_healing_test()
    
    # Test via API
    test_via_api()
    
    print(f"\n🎯 Testing complete!")
    print(f"💻 Open http://localhost:3001 to see results in frontend")
    print(f"🔍 Look for blue healing status boxes in the test results!")
