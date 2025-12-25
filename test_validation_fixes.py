#!/usr/bin/env python3
"""
Test script to verify the validation fixes for ExecuteTestsResponse
"""

import requests
import json
import time

# Test data
test_data = {
    "testCases": [
        {
            "id": "test-validation-fix",
            "title": "Validation Fix Test",
            "description": "Test to verify that ExecuteTestsResponse validation works correctly",
            "category": "functional",
            "priority": "High",
            "expectedResult": "Test should pass with proper validation",
            "steps": [
                "Navigate to test page",
                "Verify page loads correctly"
            ]
        }
    ]
}

def test_execute_endpoint():
    """Test the /execute-testcases endpoint"""
    print("🧪 Testing /execute-testcases endpoint...")
    
    try:
        # Make request to backend
        response = requests.post(
            "http://localhost:9000/execute-testcases", 
            json=test_data,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success: {result.get('success', False)}")
            print(f"📋 Results count: {len(result.get('results', []))}")
            print(f"🆔 Execution ID: {result.get('executionId', 'N/A')}")
            
            # Check the structure of results
            if result.get('results'):
                first_result = result['results'][0]
                print(f"📝 First result structure:")
                print(f"   - Has testCase: {'testCase' in first_result}")
                print(f"   - Has executionTime: {'executionTime' in first_result}")
                print(f"   - Has screenshot: {'screenshot' in first_result}")
                
                if 'testCase' in first_result:
                    test_case = first_result['testCase']
                    print(f"   - Test case status: {test_case.get('status', 'N/A')}")
                    print(f"   - Test case title: {test_case.get('title', 'N/A')}")
            
            print("\n✅ Validation fix test PASSED - No validation errors!")
            return True
            
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_health_check():
    """Test if the server is responding"""
    print("🏥 Testing server health...")
    
    try:
        response = requests.get("http://localhost:9000/", timeout=5)
        print(f"✅ Server is responding with status {response.status_code}")
        return True
    except:
        print("❌ Server is not responding")
        return False

if __name__ == "__main__":
    print("🚀 Starting validation fix tests...\n")
    
    # Test server health first
    if not test_health_check():
        print("❌ Server health check failed. Make sure backend is running on port 9000.")
        exit(1)
    
    print()
    
    # Test the main endpoint
    success = test_execute_endpoint()
    
    print("\n" + "="*60)
    if success:
        print("🎉 ALL TESTS PASSED! Validation fixes are working correctly.")
    else:
        print("❌ Tests failed. Check the backend logs for details.")
    print("="*60)
