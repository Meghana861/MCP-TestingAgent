#!/usr/bin/env python3
"""
Test the enhanced self-healing system with realistic scenarios
"""

import requests
import json
import time

def test_realistic_self_healing():
    """Test the new realistic self-healing system"""
    print("🩺 Testing Enhanced Self-Healing System")
    print("=" * 60)
    
    try:
        # Generate test cases for a real website
        print("📡 Step 1: Generating test cases for real website...")
        response = requests.post(
            "http://localhost:9000/analyze-website-comprehensive",
            json={"url": "https://supabase.com"},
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
            
        # Execute a test case to see self-healing
        test_case = test_cases[0]  # Take the first test case
        print(f"\n🧪 Step 2: Executing test with realistic self-healing...")
        print(f"   Test: {test_case['test_name']}")
        
        exec_response = requests.post(
            "http://localhost:9000/execute-test-enhanced",
            json={
                "test_case": test_case,
                "execution_id": f"realistic-healing-{int(time.time())}"
            },
            timeout=90
        )
        
        if exec_response.status_code == 200:
            exec_data = exec_response.json()
            test_result = exec_data.get('test_result', {})
            
            print(f"\n🩹 SELF-HEALING RESULTS:")
            print(f"   Test: {test_result.get('test_name', 'Unknown')}")
            print(f"   Healing Attempted: {test_result.get('self_healing_attempted', False)}")
            print(f"   Healing Status: {test_result.get('self_healing_status', 'Unknown')}")
            
            healing_steps = test_result.get('self_healing_steps', [])
            if healing_steps:
                print(f"   Healing Steps ({len(healing_steps)}):")
                for i, step in enumerate(healing_steps, 1):
                    print(f"      {i}. {step}")
            else:
                print("   No healing steps recorded")
                
            # Show test status
            print(f"\n📊 TEST RESULTS:")
            print(f"   Overall Status: {test_result.get('status', 'Unknown')}")
            print(f"   Test ID: {test_result.get('test_id', 'Unknown')}")
            
        else:
            print(f"❌ Test execution failed: {exec_response.status_code}")
            print(f"   Response: {exec_response.text}")
        
        print(f"\n✅ Enhanced self-healing test completed!")
        print(f"📍 Frontend: http://localhost:3001")
        print(f"🔍 Check the 'Self-Healing' tab for detailed healing information!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend server at localhost:9000")
        print("   Make sure the backend is running")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_realistic_self_healing()
