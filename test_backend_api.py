#!/usr/bin/env python3
"""
Test the backend API endpoints directly to verify they return correct data
"""

import requests
import json

def test_backend_api():
    """Test the backend API directly"""
    
    base_url = "http://localhost:8000"  # Default FastAPI port
    
    print("🔍 Testing Backend API Endpoints")
    print("=" * 50)
    
    # Test the analyze-website endpoint
    analyze_url = f"{base_url}/analyze-website"
    
    test_data = {
        "url": "https://supabase.com/"
    }
    
    print(f"📡 Calling: POST {analyze_url}")
    print(f"📦 Payload: {json.dumps(test_data, indent=2)}")
    
    try:
        response = requests.post(
            analyze_url,
            json=test_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Response received!")
            print(f"🎯 Success: {data.get('success', False)}")
            print(f"📝 Message: {data.get('message', 'No message')}")
            
            test_cases = data.get('testCases', [])
            print(f"📋 Test Cases: {len(test_cases)}")
            
            if test_cases:
                print(f"\n🔍 First Test Case Details:")
                first_tc = test_cases[0]
                print(f"   Title: {first_tc.get('title', 'N/A')}")
                print(f"   Category: {first_tc.get('category', 'N/A')}")
                print(f"   Description: {first_tc.get('description', 'N/A')}")
                
                steps = first_tc.get('steps', [])
                print(f"   Steps ({len(steps)}):")
                for i, step in enumerate(steps[:3], 1):
                    print(f"     {i}. {step}")
                if len(steps) > 3:
                    print(f"     ... and {len(steps) - 3} more")
                
                # Check for Paytm mentions
                content = json.dumps(first_tc).lower()
                if "paytm" in content:
                    print(f"❌ ERROR: Found Paytm in test case content!")
                else:
                    print(f"✅ Good: No Paytm mentions found")
                
                # Check for Supabase relevance
                if "supabase" in content or "database" in content:
                    print(f"✅ Good: Found Supabase/database-relevant content")
                else:
                    print(f"⚠️  Warning: No clear Supabase relevance detected")
        else:
            print(f"❌ Error Response:")
            print(f"   Text: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Backend server is not running!")
        print("   Please start the backend server first:")
        print("   cd backend && python main.py")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    test_backend_api()
