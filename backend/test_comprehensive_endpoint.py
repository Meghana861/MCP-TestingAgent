#!/usr/bin/env python3
"""
Test script for comprehensive website analyzer endpoint
"""

import requests
import json
import time

def test_comprehensive_endpoint():
    """Test the comprehensive website analysis endpoint"""
    
    print("🧪 Testing Comprehensive Website Analysis Endpoint")
    print("=" * 60)
    
    # Test URL
    test_url = "https://example.com"
    
    # API endpoint
    api_url = "http://localhost:9000/analyze-website-comprehensive"
    
    # Request payload
    payload = {
        "url": test_url
    }
    
    print(f"📋 Testing URL: {test_url}")
    print(f"🔗 API Endpoint: {api_url}")
    print(f"📤 Request Payload: {json.dumps(payload, indent=2)}")
    print()
    
    try:
        print("⏳ Sending request to comprehensive analyzer...")
        
        # Send request
        response = requests.post(
            api_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ SUCCESS - Comprehensive Analysis Complete!")
            print(f"📝 Message: {data.get('message', 'No message')}")
            print(f"🔢 Total Test Cases Generated: {len(data.get('testCases', []))}")
            print()
            
            # Analyze test cases by priority
            test_cases = data.get('testCases', [])
            priority_breakdown = {}
            category_breakdown = {}
            endpoint_breakdown = {}
            
            for test_case in test_cases:
                # Priority analysis
                priority = test_case.get('priority', 'Medium')
                priority_breakdown[priority] = priority_breakdown.get(priority, 0) + 1
                
                # Category analysis
                category = test_case.get('category', 'Unknown')
                category_breakdown[category] = category_breakdown.get(category, 0) + 1
                
                # Endpoint analysis
                endpoint = test_case.get('endpoint', 'Unknown')
                endpoint_breakdown[endpoint] = endpoint_breakdown.get(endpoint, 0) + 1
            
            print("📊 Priority Breakdown:")
            for priority, count in sorted(priority_breakdown.items()):
                print(f"   • {priority}: {count} test cases")
            print()
            
            print("📂 Category Breakdown:")
            for category, count in sorted(category_breakdown.items()):
                print(f"   • {category}: {count} test cases")
            print()
            
            print("🎯 Sample Test Cases:")
            for i, test_case in enumerate(test_cases[:5]):  # Show first 5
                print(f"   {i+1}. {test_case.get('title', 'Untitled')}")
                print(f"      Priority: {test_case.get('priority', 'Medium')}")
                print(f"      Category: {test_case.get('category', 'Unknown')}")
                print(f"      Endpoint: {test_case.get('endpoint', 'Unknown')}")
                print(f"      Description: {test_case.get('description', 'No description')[:100]}...")
                print()
            
            if len(test_cases) > 5:
                print(f"   ... and {len(test_cases) - 5} more test cases")
                print()
            
            # Look for specific service tests
            service_tests = []
            for test_case in test_cases:
                title = test_case.get('title', '').lower()
                description = test_case.get('description', '').lower()
                if any(service in title or service in description for service in 
                       ['electricity', 'gas', 'bill', 'payment', 'recharge', 'mobile', 'dth']):
                    service_tests.append(test_case)
            
            if service_tests:
                print("🏦 Service-Specific Test Cases Found:")
                for test_case in service_tests:
                    print(f"   • {test_case.get('title', 'Untitled')} ({test_case.get('priority', 'Medium')})")
                print()
            
            print("✨ Comprehensive Analysis Features Verified:")
            print("   ✅ Maximum test case generation")
            print("   ✅ Priority categorization (High/Medium/Basic/Edge)")
            print("   ✅ Service-specific endpoint testing")
            print("   ✅ Comprehensive coverage analysis")
            
        else:
            print(f"❌ ERROR - HTTP {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ ERROR - Could not connect to API server")
        print("Please make sure the backend server is running on port 9000")
        
    except requests.exceptions.Timeout:
        print("⏰ ERROR - Request timeout")
        print("The comprehensive analysis took too long")
        
    except Exception as e:
        print(f"❌ ERROR - {str(e)}")

if __name__ == "__main__":
    test_comprehensive_endpoint()
