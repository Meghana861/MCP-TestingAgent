#!/usr/bin/env python3

import requests
import json

def test_supabase_classification():
    """Test that Supabase is correctly classified as a developer platform"""
    
    url = "http://localhost:9000/analyze-website-maximum"
    payload = {"url": "https://supabase.com"}
    
    try:
        print("Testing Supabase classification...")
        response = requests.post(url, json=payload, timeout=60)
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"✓ API Response received")
            print(f"Website Type: {data.get('website_type', 'Unknown')}")
            print(f"Number of test cases: {len(data.get('test_cases', []))}")
            
            test_cases = data.get('test_cases', [])
            if test_cases:
                print("\nFirst few test cases:")
                for i, test_case in enumerate(test_cases[:3]):
                    priority = test_case.get('priority', 'Unknown')
                    description = test_case.get('description', 'No description')
                    print(f"  {i+1}. [{priority}] {description}")
                    
            # Check if it's correctly classified as developer_platform or database_service
            website_type = data.get('website_type', '')
            if website_type in ['developer_platform', 'database_service']:
                print(f"\n✓ SUCCESS: Supabase correctly classified as '{website_type}'")
                
                # Check if test cases are relevant to Supabase
                relevant_keywords = ['api', 'database', 'auth', 'supabase', 'docs', 'sdk', 'platform']
                test_descriptions = [tc.get('description', '').lower() for tc in test_cases]
                all_descriptions = ' '.join(test_descriptions)
                
                found_keywords = [kw for kw in relevant_keywords if kw in all_descriptions]
                if found_keywords:
                    print(f"✓ Test cases contain relevant keywords: {found_keywords}")
                else:
                    print("⚠ Warning: Test cases may not be Supabase-specific")
                    
            else:
                print(f"\n✗ FAILURE: Supabase incorrectly classified as '{website_type}'")
                print("Expected: 'developer_platform' or 'database_service'")
                
        else:
            print(f"✗ API request failed with status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Request failed: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

if __name__ == "__main__":
    test_supabase_classification()
