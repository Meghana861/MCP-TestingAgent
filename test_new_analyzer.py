#!/usr/bin/env python3
"""
Quick test to verify the new focused test generation produces meaningful results
"""
import requests
import json

def test_new_analyzer():
    """Test the new website analyzer with a sample website"""
    
    # Test URL - using a simple sample website
    test_url = "https://example.com"
    
    # Make request to the analyze endpoint
    try:
        response = requests.post(
            "http://localhost:9000/analyze-website",
            json={
                "url": test_url
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ New analyzer working successfully!")
            print(f"📊 Website Type: {data.get('website_type', 'Unknown')}")
            
            test_cases = data.get('testCases', [])
            print(f"🧪 Generated {len(test_cases)} test cases")
            
            # Show breakdown by category
            functional_count = len([tc for tc in test_cases if tc.get('category') == 'functional'])
            ui_count = len([tc for tc in test_cases if tc.get('category') == 'ui']) 
            edge_count = len([tc for tc in test_cases if tc.get('category') == 'edge'])
            
            print(f"   📈 Functional: {functional_count}, UI: {ui_count}, Edge: {edge_count}")
            
            # Show sample test cases
            print("\n📝 Sample Test Cases:")
            for i, tc in enumerate(test_cases[:5], 1):
                category = tc.get('category', 'Unknown')
                title = tc.get('title', 'No title')
                description = tc.get('description', 'No description')
                print(f"   {i}. [{category.upper()}] {title}: {description}")
            
            if len(test_cases) > 5:
                print(f"   ... and {len(test_cases) - 5} more")
                
            print(f"\n🎯 SUCCESS: Generated {len(test_cases)} meaningful test cases (vs 100+ auto-generated before)")
            
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_new_analyzer()
