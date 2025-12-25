#!/usr/bin/env python3
"""
Test script to trigger a stale element error and demonstrate user-friendly messaging
"""

import asyncio
import requests
import json

async def trigger_stale_element_test():
    """Trigger a test that will result in a stale element error with user-friendly messaging"""
    
    print("🧪 Triggering Stale Element Test for User-Friendly Error Demo")
    print("=" * 70)
    
    # Test data that will trigger testing on a real website
    test_data = {
        "url": "https://paytm.com",
        "testType": "functional"
    }
    
    try:
        # Send request to analyze website and generate test cases
        print("📡 Sending request to analyze website...")
        response = requests.post(
            "http://localhost:9000/analyze-website",
            json=test_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Website analysis request sent successfully")
            print(f"📝 Generated {len(result.get('testCases', []))} test cases")
            
            # Now trigger execution which should produce user-friendly error messages
            if result.get('testCases'):
                print("\n🚀 Triggering test execution...")
                execution_response = requests.post(
                    "http://localhost:9000/execute-tests",
                    json={"testCases": result['testCases'][:2]},  # Execute first 2 test cases
                    timeout=60
                )
                
                if execution_response.status_code == 200:
                    print("✅ Test execution started")
                    print("🌐 Check the frontend at http://localhost:3001 to see user-friendly error messages")
                else:
                    print(f"❌ Test execution failed: {execution_response.status_code}")
            else:
                print("❌ No test cases generated")
        else:
            print(f"❌ Website analysis failed: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    asyncio.run(trigger_stale_element_test())
