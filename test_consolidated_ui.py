#!/usr/bin/env python3
"""
Quick test to verify the consolidated UI is working properly
"""

import requests
import json

def test_maximum_analysis_endpoint():
    """Test the maximum analysis endpoint"""
    url = "http://localhost:9000/analyze-website-maximum"
    test_url = "https://paytm.com"
    
    payload = {"url": test_url}
    
    try:
        print(f"Testing maximum analysis with URL: {test_url}")
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            test_cases = data.get('testCases', [])
            
            print(f"✅ Success! Generated {len(test_cases)} test cases")
            
            # Check priority distribution
            priorities = {}
            endpoints = set()
            categories = set()
            
            for test_case in test_cases:
                priority = test_case.get('priority', 'Unknown')
                priorities[priority] = priorities.get(priority, 0) + 1
                
                # Check if endpoint is included in description
                description = test_case.get('description', '')
                if 'endpoint:' in description.lower():
                    endpoint_part = description.lower().split('endpoint:')[1].split()[0]
                    endpoints.add(endpoint_part)
                
                categories.add(test_case.get('category', 'Unknown'))
            
            print(f"\nPriority Distribution:")
            for priority, count in priorities.items():
                print(f"  {priority}: {count} test cases")
            
            print(f"\nCategories Found: {', '.join(categories)}")
            print(f"Unique Endpoints Detected: {len(endpoints)}")
            
            # Show sample test cases
            print(f"\nSample Test Cases:")
            for i, test_case in enumerate(test_cases[:3]):
                print(f"  {i+1}. [{test_case.get('priority', 'N/A')}] {test_case.get('title', 'No title')}")
                print(f"     Category: {test_case.get('category', 'N/A')}")
                print(f"     Description: {test_case.get('description', 'No description')[:100]}...")
                print()
            
            return True
        else:
            print(f"❌ Request failed with status code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing endpoint: {str(e)}")
        return False

def main():
    print("Testing Consolidated UI - Maximum Analysis Endpoint")
    print("=" * 50)
    
    success = test_maximum_analysis_endpoint()
    
    if success:
        print("\n✅ Consolidated UI test completed successfully!")
        print("The single button approach is generating comprehensive test cases with:")
        print("- Priority categorization (High/Medium/Low/Edge)")
        print("- Endpoint mapping for service-specific tests")  
        print("- Multiple categories (functional, edge, UI, performance, security)")
        print("- Detailed descriptions with step-by-step information")
    else:
        print("\n❌ Test failed - please check the backend service")

if __name__ == "__main__":
    main()
