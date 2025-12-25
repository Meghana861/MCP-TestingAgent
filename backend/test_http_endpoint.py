"""
Test the HTTP endpoint directly
"""
import requests
import json

def test_http_endpoint():
    try:
        url = "http://localhost:9000/analyze-website"
        data = {"url": "https://example.com"}
        
        print("🚀 Testing HTTP endpoint...")
        print(f"🌐 URL: {url}")
        print(f"📦 Data: {data}")
        
        response = requests.post(url, json=data, timeout=120)
        
        print(f"📊 Status Code: {response.status_code}")
        print(f"📄 Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success! Test cases generated: {len(result.get('testCases', []))}")
            print(f"📝 Message: {result.get('message', 'No message')}")
            if result.get('analysisDetails'):
                details = result['analysisDetails']
                print(f"🔗 API Endpoints: {details.get('discoveredEndpoints', 0)}")
                print(f"⏱️ Analysis Time: {details.get('analysisTime', 'N/A')}")
        else:
            print(f"❌ Error {response.status_code}")
            try:
                error_data = response.json()
                print(f"📋 Error Details: {json.dumps(error_data, indent=2)}")
            except:
                print(f"📋 Raw Response: {response.text}")
                
    except Exception as e:
        print(f"❌ Exception: {e}")
        import traceback
        print(f"📋 Traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    test_http_endpoint()
