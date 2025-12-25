"""
Test the advanced website analyzer endpoint
"""
import requests
import json

def test_advanced_analyzer():
    url = "http://localhost:9000/analyze-website-advanced"
    
    # Test with a typical fintech/payment website URL
    payload = {
        "url": "https://paytm.com"
    }
    
    print("🧪 Testing Advanced Website Analyzer")
    print(f"📡 Endpoint: {url}")
    print(f"🎯 Target URL: {payload['url']}")
    print("-" * 50)
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            
            print("✅ Success! Advanced analyzer working")
            print(f"📊 Generated test cases: {len(result.get('testCases', []))}")
            print(f"🔍 Discovered endpoints: {len(result.get('endpoints', []))}")
            print(f"🌐 Website type: {result.get('websiteType', 'Unknown')}")
            print(f"💾 Output folder: {result.get('outputFolder', 'Not specified')}")
            
            # Display sample test cases
            test_cases = result.get('testCases', [])
            if test_cases:
                print(f"\n🔍 Sample Advanced Test Cases:")
                for i, test_case in enumerate(test_cases[:3]):  # Show first 3
                    print(f"  {i+1}. {test_case.get('title', 'No title')}")
                    print(f"     Category: {test_case.get('category', 'Unknown')}")
                    print(f"     Steps: {len(test_case.get('steps', []))} steps")
                    
            # Display discovered endpoints
            endpoints = result.get('endpoints', [])
            if endpoints:
                print(f"\n🔗 Discovered Endpoints:")
                for i, endpoint in enumerate(endpoints[:5]):  # Show first 5
                    print(f"  {i+1}. {endpoint}")
                    
            return True
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        return False

if __name__ == "__main__":
    test_advanced_analyzer()
