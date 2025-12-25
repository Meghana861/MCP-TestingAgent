"""
Simple test to check if advanced analyzer endpoint is working
"""
import requests
import json

def test_endpoint():
    try:
        # Test basic connection first
        response = requests.get("http://localhost:9000/", timeout=5)
        print(f"Basic connection: {response.status_code}")
        
        # Test analyze-website-advanced endpoint
        data = {"url": "https://example.com"}
        response = requests.post("http://localhost:9000/analyze-website-advanced", json=data, timeout=30)
        
        print(f"Advanced analyzer response: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success! Generated {len(result.get('testCases', []))} test cases")
            print(f"Website type: {result.get('websiteType', 'Unknown')}")
        else:
            print(f"❌ Error: {response.text}")
            
    except Exception as e:
        print(f"❌ Connection error: {e}")

if __name__ == "__main__":
    test_endpoint()
