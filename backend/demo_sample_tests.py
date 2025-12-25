"""
Simple Test Case Generation and Execution Demo
This creates sample test cases and demonstrates the enhanced UI functionality
"""

import asyncio
import aiohttp
import json

async def create_sample_test_cases():
    """Create sample test cases for demonstration"""
    
    sample_test_cases = [
        {
            "id": "1",
            "title": "API Endpoint Validation - GET Users",
            "description": "Validate that the /users API endpoint returns user data correctly",
            "category": "api",
            "priority": "high",
            "expectedResult": "API should return 200 status with user data array",
            "steps": [
                "Send GET request to /users endpoint",
                "Verify response status is 200",
                "Verify response contains user data array",
                "Validate user object structure"
            ],
            "status": "pending",
            "apiEndpoint": "https://jsonplaceholder.typicode.com/users",
            "httpMethod": "GET",
            "expectedResponseCode": 200
        },
        {
            "id": "2", 
            "title": "API Endpoint Validation - POST Create User",
            "description": "Test creating a new user via POST API",
            "category": "api",
            "priority": "high",
            "expectedResult": "API should create user and return 201 status",
            "steps": [
                "Prepare user data payload",
                "Send POST request to /users endpoint",
                "Verify response status is 201",
                "Verify created user data in response"
            ],
            "status": "pending",
            "apiEndpoint": "https://jsonplaceholder.typicode.com/users",
            "httpMethod": "POST",
            "expectedResponseCode": 201,
            "requestData": {
                "name": "Test User",
                "email": "test@example.com",
                "username": "testuser"
            }
        },
        {
            "id": "3",
            "title": "Performance Test - Page Load Time",
            "description": "Measure and validate page load performance",
            "category": "performance", 
            "priority": "medium",
            "expectedResult": "Page should load within 3 seconds",
            "steps": [
                "Navigate to target URL",
                "Measure time to first contentful paint",
                "Measure total page load time",
                "Verify performance metrics meet criteria"
            ],
            "status": "pending",
            "url": "https://jsonplaceholder.typicode.com"
        },
        {
            "id": "4",
            "title": "UI Element Validation - Navigation Menu",
            "description": "Verify navigation menu displays and functions correctly",
            "category": "ui",
            "priority": "medium", 
            "expectedResult": "Navigation menu should be visible and clickable",
            "steps": [
                "Load the home page",
                "Verify navigation menu is visible",
                "Click each navigation item",
                "Verify proper page navigation occurs"
            ],
            "status": "pending",
            "url": "https://jsonplaceholder.typicode.com",
            "selector": "nav, .navigation, .menu",
            "action": "click"
        },
        {
            "id": "5",
            "title": "Security Test - HTTPS Validation",
            "description": "Verify website uses secure HTTPS protocol",
            "category": "security",
            "priority": "high",
            "expectedResult": "All pages should load over HTTPS with valid certificates",
            "steps": [
                "Navigate to website URL",
                "Verify URL uses HTTPS protocol", 
                "Check SSL certificate validity",
                "Verify no mixed content warnings"
            ],
            "status": "pending",
            "url": "https://jsonplaceholder.typicode.com",
            "securityChecks": ["https", "ssl_certificate", "mixed_content"]
        },
        {
            "id": "6",
            "title": "Functional Test - Search Functionality",
            "description": "Test search feature works correctly",
            "category": "functional",
            "priority": "high",
            "expectedResult": "Search should return relevant results",
            "steps": [
                "Navigate to search page",
                "Enter search term",
                "Submit search query",
                "Verify relevant results are displayed"
            ],
            "status": "pending",
            "url": "https://jsonplaceholder.typicode.com",
            "selector": "input[type='search'], .search-input",
            "action": "fill",
            "testData": "test search term"
        }
    ]
    
    return sample_test_cases

async def send_test_cases_to_backend():
    """Send sample test cases to backend for demonstration"""
    try:
        # Create sample test cases
        test_cases = await create_sample_test_cases()
        
        print("🚀 Creating Sample Test Cases for Demo")
        print("=" * 50)
        print(f"📊 Generated {len(test_cases)} sample test cases:")
        
        # Show breakdown by category
        categories = {}
        for tc in test_cases:
            cat = tc['category']
            categories[cat] = categories.get(cat, 0) + 1
        
        for category, count in categories.items():
            print(f"   📍 {category}: {count} test cases")
        
        # Execute the test cases
        print(f"\n🎯 Executing {len(test_cases)} test cases...")
        
        async with aiohttp.ClientSession() as session:
            payload = {'testCases': test_cases}
            async with session.post("http://localhost:9000/execute-testcases", json=payload) as response:
                if response.status == 200:
                    result = await response.json()
                    if result.get('success'):
                        print(f"✅ Test execution completed successfully!")
                        print(f"📊 Execution ID: {result.get('executionId')}")
                        print(f"📈 Results: {len(result.get('results', []))} test cases executed")
                        print("\n🌐 Check the frontend at http://localhost:3001")
                        print("   Navigate to 'Test Cases' tab to see the Execute Tests button")
                        print("   Navigate to 'Test Results' tab to see execution results")
                        print("   Navigate to 'Logs' tab to see live execution logs")
                    else:
                        print("❌ Test execution failed")
                else:
                    print(f"❌ Execution failed with status {response.status}")
                    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("💡 Make sure the backend server is running on port 9000")

async def main():
    await send_test_cases_to_backend()

if __name__ == "__main__":
    asyncio.run(main())
