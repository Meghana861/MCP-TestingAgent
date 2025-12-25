#!/usr/bin/env python3
"""
Demo script to generate test reports for unified reporting demonstration
"""

import asyncio
import json
import uuid
from datetime import datetime
import requests

# Sample test cases for demonstration
DEMO_TEST_CASES = [
    {
        "id": str(uuid.uuid4()),
        "title": "Login Functionality Test",
        "description": "Test user login with valid credentials",
        "category": "functional",
        "priority": "high",
        "expectedResult": "User should be logged in successfully",
        "actualResult": "",
        "status": "pending",
        "steps": [
            "Navigate to login page",
            "Enter valid username",
            "Enter valid password", 
            "Click login button",
            "Verify successful login"
        ]
    },
    {
        "id": str(uuid.uuid4()),
        "title": "API Endpoint Validation",
        "description": "Test API endpoint response and validation",
        "category": "api",
        "priority": "high",
        "expectedResult": "API should return valid response",
        "actualResult": "",
        "status": "pending",
        "steps": [
            "Send GET request to API endpoint",
            "Validate response status code",
            "Verify response schema",
            "Check response data"
        ]
    },
    {
        "id": str(uuid.uuid4()),
        "title": "UI Button Interaction",
        "description": "Test UI button click and interaction",
        "category": "ui",
        "priority": "medium", 
        "expectedResult": "Button should respond correctly",
        "actualResult": "",
        "status": "pending",
        "steps": [
            "Locate button element",
            "Click button",
            "Verify button response",
            "Check UI state change"
        ]
    }
]

async def create_demo_reports():
    """Create demo test reports to populate the unified reports view"""
    
    base_url = "http://localhost:9000"
    
    print("🚀 Creating demo test reports for unified reporting demonstration...")
    
    try:
        # Execute test cases to generate reports
        response = requests.post(
            f"{base_url}/execute-testcases",
            json={
                "testCases": DEMO_TEST_CASES,
                "websiteUrl": "https://example.com"
            },
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            execution_id = result.get("executionId")
            print(f"✅ Created test execution report: {execution_id}")
            
            # Check the reports
            reports_response = requests.get(f"{base_url}/all-test-reports")
            if reports_response.status_code == 200:
                reports_data = reports_response.json()
                print(f"📊 Total reports available: {reports_data.get('totalReports', 0)}")
                print(f"📋 Regular reports: {reports_data.get('regularReports', 0)}")
                print(f"⚡ Live dynamic reports: {reports_data.get('liveReports', 0)}")
                
                if reports_data.get('reports'):
                    print("\n📝 Available Reports:")
                    for report in reports_data['reports']:
                        print(f"  - {report['testName']} ({report['reportType']})")
                        print(f"    Status: {report['status']}")
                        print(f"    Created: {report['createdAt']}")
                        print()
                
            else:
                print("❌ Failed to fetch reports")
        else:
            print(f"❌ Failed to execute test cases: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Error creating demo reports: {e}")

if __name__ == "__main__":
    asyncio.run(create_demo_reports())
