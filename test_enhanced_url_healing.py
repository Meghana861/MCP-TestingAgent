#!/usr/bin/env python3

import requests
import json

def test_paytm_with_healing():
    """Test Paytm website with self-healing functionality and URL extraction"""
    
    url = "http://localhost:9000/execute_testcases"
    
    # Create test cases that should trigger self-healing
    test_data = {
        "testCases": [
            {
                "id": "test_paytm_1",
                "title": "Paytm Login Authentication Test",
                "description": "Test login functionality on Paytm website at https://paytm.com",
                "category": "Authentication",
                "priority": "High",
                "steps": [
                    "Open Paytm homepage",
                    "Click on Sign In button",
                    "Enter valid username",
                    "Enter password",
                    "Click login button"
                ]
            },
            {
                "id": "test_paytm_2", 
                "title": "Paytm Payment Processing Test",
                "description": "Test bill payment flow on Paytm platform https://paytm.com/recharge",
                "category": "Payment",
                "priority": "Critical",
                "steps": [
                    "Navigate to bill payment section",
                    "Select electricity bill",
                    "Enter bill details",
                    "Choose payment method", 
                    "Complete payment"
                ]
            },
            {
                "id": "test_paytm_3",
                "title": "Paytm Search Functionality Test", 
                "description": "Test search feature on Paytm website https://paytm.com/shop",
                "category": "Search",
                "priority": "Medium",
                "steps": [
                    "Open Paytm shopping section",
                    "Use search bar",
                    "Enter product name",
                    "Verify search results",
                    "Filter results"
                ]
            }
        ],
        "website_url": "https://paytm.com"
    }
    
    print("🚀 Starting Paytm test execution with enhanced URL extraction and self-healing...")
    print(f"📋 Testing {len(test_data['testCases'])} test cases")
    print(f"🌐 Target website: {test_data['website_url']}")
    print("-" * 60)
    
    try:
        # Send request to backend
        response = requests.post(url, json=test_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Test execution initiated successfully!")
            print(f"📊 Results: {result}")
            
            # Check if we got execution_id for real-time tracking
            if 'execution_id' in result:
                print(f"🔄 Tracking execution with ID: {result['execution_id']}")
                print("💡 Check frontend at http://localhost:3001 for real-time results")
                print("🔍 Look for:")
                print("   - Blue self-healing status boxes")
                print("   - Correct 'https://paytm.com' URLs instead of 'https://example.com'")
                print("   - Self-healing attempts and status indicators")
            
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_paytm_with_healing()
