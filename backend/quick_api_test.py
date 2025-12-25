#!/usr/bin/env python3
"""
Simple API Test - Quick Verification
"""

import requests
import json

def test_api():
    base_url = "http://localhost:8000"
    
    print("🚀 Quick API Test")
    print("="*30)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Server is running")
            data = response.json()
            print(f"   Status: {data.get('status')}")
        else:
            print(f"❌ Server responded with {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        return
    
    # Test quick analysis
    try:
        print("\n📊 Testing Quick Analysis...")
        response = requests.post(f"{base_url}/analyze-website-comprehensive", 
                               json={"url": "https://example.com"}, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            test_cases = data.get('testCases', [])
            print(f"✅ Analysis successful: {len(test_cases)} test cases")
            
            # Show first test case
            if test_cases:
                first_tc = test_cases[0]
                print(f"   First test case: {first_tc.get('title', 'Unknown')}")
                print(f"   Category: {first_tc.get('category', 'Unknown')}")
                
                # Check for dynamic metadata
                if hasattr(first_tc, 'dynamic_metadata') or 'dynamic_metadata' in first_tc:
                    print("   ✅ Dynamic metadata found")
                else:
                    print("   ⚠️ No dynamic metadata")
        else:
            print(f"❌ Analysis failed: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Analysis error: {e}")
    
    print("\n🎉 Quick test completed!")

if __name__ == "__main__":
    test_api()
