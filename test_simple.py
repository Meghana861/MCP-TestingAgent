"""
Simple test to verify the dynamic reporting system works
"""

import requests
import json

# Test the backend with a simple test case
def test_simple_execution():
    test_cases = [{
        "id": "simple-001",
        "title": "Simple Navigation Test", 
        "description": "Test basic navigation",
        "category": "functional",
        "priority": "High",
        "steps": [
            "Navigate to https://httpbin.org/html",
            "Verify page loads"
        ],
        "expectedResult": "Page should load successfully"
    }]
    
    print("🚀 Testing simple execution with dynamic reporting...")
    
    try:
        response = requests.post(
            "http://localhost:9001/execute-testcases",
            json={"testCases": test_cases},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Execution successful!")
            print(json.dumps(result, indent=2))
        else:
            print(f"❌ Failed: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_simple_execution()
