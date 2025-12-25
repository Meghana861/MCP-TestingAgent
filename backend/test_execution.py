#!/usr/bin/env python3

import asyncio
import aiohttp
import json

async def test_execution():
    """Test the test execution endpoint"""
    
    # Test data
    test_data = {
        'testCases': [
            {
                'id': 'test-1',
                'title': 'Test Login Functionality',
                'description': 'Verify that user can login with valid credentials',
                'steps': ['Navigate to login page', 'Enter valid credentials', 'Click login button'],
                'expectedResult': 'User should be logged in successfully',
                'category': 'functional',
                'status': 'pending'
            },
            {
                'id': 'test-2',
                'title': 'Test Navigation',
                'description': 'Verify navigation works correctly',
                'steps': ['Click on navigation menu', 'Verify page loads'],
                'expectedResult': 'Page should load correctly',
                'category': 'ui',
                'status': 'pending'
            }
        ]
    }
    
    print("Testing test execution endpoint...")
    print(f"Sending {len(test_data['testCases'])} test cases")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post('http://localhost:9000/execute-testcases', 
                                  json=test_data,
                                  headers={'Content-Type': 'application/json'}) as response:
                
                print(f'Response Status: {response.status}')
                
                if response.status == 200:
                    result = await response.json()
                    print(f'Success: {result.get("success", False)}')
                    print(f'Execution ID: {result.get("executionId", "N/A")}')
                    print(f'Results Count: {len(result.get("results", []))}')
                    
                    # Print individual test results
                    for idx, test_result in enumerate(result.get("results", [])):
                        print(f'Test {idx + 1}: {test_result.get("title", "Unknown")} - Status: {test_result.get("status", "Unknown")}')
                        print(f'Endpoints: {test_result.get("endpoints", [])}')
                        print(f'Forms: {test_result.get("forms", [])}')
                else:
                    error_text = await response.text()
                    print(f'Error Response: {error_text}')
                    
        except Exception as e:
            print(f'Connection Error: {e}')

if __name__ == "__main__":
    asyncio.run(test_execution())
