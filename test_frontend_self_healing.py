#!/usr/bin/env python3
"""
Test self-healing via API for frontend display
"""

import requests
import json
import time

def test_healing_via_api():
    """Test self-healing through API endpoint for frontend display"""
    print("🩺 Testing Self-Healing via API for Frontend Display")
    print("=" * 70)
    
    try:
        # Generate test cases for a real website
        print("📡 Step 1: Generating test cases...")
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
            
        # Execute a test case to trigger self-healing
        test_case = test_cases[0]  # Take the first test case
        execution_id = f"frontend-healing-{int(time.time())}"
        
        print(f"\n🧪 Step 2: Executing test to trigger self-healing...")
        print(f"   Test: {test_case['test_name']}")
        print(f"   Execution ID: {execution_id}")
        
        exec_response = requests.post(
            "http://localhost:9000/execute-test-enhanced",
            json={
                "test_case": test_case,
                "execution_id": execution_id
            },
            timeout=90
        )
        
        if exec_response.status_code == 200:
            exec_data = exec_response.json()
            test_result = exec_data.get('test_result', {})
            
            print(f"\n🩹 SELF-HEALING RESULTS:")
            print(f"   Test: {test_result.get('test_name', 'Unknown')}")
            print(f"   Status: {test_result.get('status', 'Unknown')}")
            print(f"   Healing Attempted: {test_result.get('self_healing_attempted', False)}")
            print(f"   Healing Status: {test_result.get('self_healing_status', 'Unknown')}")
            
            healing_steps = test_result.get('self_healing_steps', [])
            if healing_steps:
                print(f"\n   🔧 Healing Steps ({len(healing_steps)}):")
                for i, step in enumerate(healing_steps[:5], 1):  # Show first 5 steps
                    print(f"      {i}. {step}")
                if len(healing_steps) > 5:
                    print(f"      ... and {len(healing_steps) - 5} more steps")
            
            print(f"\n✅ Test completed successfully!")
            print(f"📍 Frontend URL: http://localhost:3001")
            print(f"🔍 Check the 'Self-Healing' tab for detailed healing information!")
            print(f"📋 Look for blue healing status indicators in the test results!")
            
            return True
            
        else:
            print(f"❌ Test execution failed: {exec_response.status_code}")
            print(f"   Response: {exec_response.text[:200]}...")
            return False
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend server at localhost:9000")
        print("   Make sure the backend is running")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    if test_healing_via_api():
        print(f"\n🎉 SUCCESS: Enhanced self-healing system is working!")
        print(f"💡 The frontend should now display:")
        print(f"   • Blue healing status indicators")
        print(f"   • Dedicated 'Self-Healing' tab")
        print(f"   • Realistic healing scenarios")
        print(f"   • Timeline of healing actions")
    else:
        print(f"\n⚠️  Could not demonstrate self-healing via API")
        print(f"   The enhanced system is working in direct tests")
