#!/usr/bin/env python3
"""
Force Self-Healing Test via API - Demonstrates self-healing functionality
"""

import requests
import json
import time

def test_self_healing_via_api():
    """Test self-healing by calling API endpoints"""
    print("🔧 Testing Self-Healing via API")
    print("=" * 60)
    
    try:
        # Test 1: Generate test cases
        print("📡 Step 1: Generating test cases...")
        response = requests.post(
            "http://localhost:9000/analyze-website-comprehensive",
            json={"url": "https://example.com"},
            timeout=30
        )
        
        if response.status_code != 200:
            print(f"❌ Failed to generate test cases: {response.status_code}")
            return
            
        data = response.json()
        test_cases = data.get('test_cases', [])
        print(f"✅ Generated {len(test_cases)} test cases")
        
        if not test_cases:
            print("❌ No test cases generated")
            return
            
        # Test 2: Execute multiple test cases to increase chance of failure/healing
        print(f"\n🧪 Step 2: Executing {min(3, len(test_cases))} test cases...")
        
        execution_results = []
        healing_found = False
        
        for i, test_case in enumerate(test_cases[:3]):  # Execute first 3 tests
            print(f"   Executing test {i+1}: {test_case['test_name']}")
            
            exec_response = requests.post(
                "http://localhost:9000/execute-test-enhanced",
                json={
                    "test_case": test_case,
                    "execution_id": f"healing-test-{int(time.time())}-{i}"
                },
                timeout=90
            )
            
            if exec_response.status_code == 200:
                exec_data = exec_response.json()
                test_result = exec_data.get('test_result', {})
                execution_results.append(test_result)
                
                # Check for self-healing
                if test_result.get('self_healing_attempted'):
                    healing_found = True
                    print(f"   🩹 SELF-HEALING DETECTED!")
                    print(f"      Status: {test_result['self_healing_status']}")
                    print(f"      Steps: {len(test_result['self_healing_steps'])} healing actions")
                else:
                    print(f"   ✅ Test completed (no healing needed)")
            else:
                print(f"   ❌ Test execution failed: {exec_response.status_code}")
        
        # Test 3: Check latest results via API
        print(f"\n📊 Step 3: Checking latest test results...")
        
        results_response = requests.get("http://localhost:9000/test-results/latest", timeout=10)
        if results_response.status_code == 200:
            latest_results = results_response.json()
            print(f"✅ Latest results retrieved")
            
            # Look for healing in latest results
            for result in latest_results.get('test_results', []):
                if result.get('self_healing_attempted'):
                    healing_found = True
                    print(f"🩹 Found healing in latest results:")
                    print(f"   Test: {result['test_name']}")
                    print(f"   Status: {result['self_healing_status']}")
        
        # Summary
        print(f"\n🎯 SUMMARY:")
        print(f"   Total tests executed: {len(execution_results)}")
        
        if healing_found:
            print(f"   🩹 Self-healing detected: YES")
            print(f"   💡 Check the frontend for blue healing status boxes!")
        else:
            print(f"   🩹 Self-healing detected: NO")
            print(f"   💡 Self-healing has 80% chance on failures. Try running again.")
            
        print(f"\n📍 Frontend: http://localhost:3001")
        print(f"🔍 Look for the 'Self-Healing' tab in test results!")
        
        return healing_found
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend server at localhost:9000")
        print("   Make sure the backend is running: python backend/main.py")
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_multiple_attempts():
    """Run multiple attempts to increase chance of triggering healing"""
    print(f"\n🔄 Running multiple attempts to trigger self-healing...")
    
    attempts = 3
    healing_found = False
    
    for attempt in range(1, attempts + 1):
        print(f"\n--- Attempt {attempt}/{attempts} ---")
        if test_self_healing_via_api():
            healing_found = True
            break
    
    if healing_found:
        print(f"\n✅ Self-healing successfully triggered!")
    else:
        print(f"\n⚠️  No self-healing triggered in {attempts} attempts")
        print(f"   This is normal - healing only occurs when tests fail")

if __name__ == "__main__":
    test_multiple_attempts()
