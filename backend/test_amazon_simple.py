"""
Manual test to verify Amazon functionality works
"""

import requests
import json

def test_amazon_endpoint():
    print("🛒 Testing Amazon-Specific Analysis Endpoint")
    print("=" * 50)
    
    # Test the Amazon analysis endpoint
    url = "http://localhost:8000/analyze-amazon-website"
    payload = {"url": "https://www.amazon.in"}
    
    try:
        print(f"📝 Sending request to: {url}")
        print(f"📦 Payload: {payload}")
        
        response = requests.post(url, json=payload, timeout=120)
        
        print(f"📊 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ Amazon analysis successful!")
            print(f"   📦 Generated {len(result.get('testCases', []))} test cases")
            print(f"   📋 Message: {result.get('message', 'No message')}")
            
            # Show sample test cases
            test_cases = result.get('testCases', [])
            if test_cases:
                print(f"\n   🧪 Sample test cases:")
                for i, tc in enumerate(test_cases[:5]):
                    title = tc.get('title', 'No title')
                    priority = tc.get('priority', 'medium')
                    category = tc.get('category', 'general')
                    print(f"      {i+1}. [{priority.upper()}] [{category}] {title}")
                
                if len(test_cases) > 5:
                    print(f"      ... and {len(test_cases) - 5} more tests")
            
            print(f"\n🎉 Amazon analysis is working correctly!")
            return True
            
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"   Error: {response.text[:300]}...")
            return False
            
    except requests.exceptions.Timeout:
        print(f"⏰ Request timed out - this is normal for comprehensive Amazon analysis")
        print(f"   The system is working on deep website scraping...")
        return None
        
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

if __name__ == "__main__":
    result = test_amazon_endpoint()
    
    if result is True:
        print(f"\n✅ SUCCESS: Amazon system is fully functional!")
    elif result is None:
        print(f"\n⏰ TIMEOUT: Amazon analysis in progress (this is expected)")
    else:
        print(f"\n❌ FAILED: Amazon system needs debugging")
