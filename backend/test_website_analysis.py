#!/usr/bin/env python3

import asyncio
import aiohttp
import json

async def test_website_analysis():
    """Test the website analysis endpoint"""
    
    test_data = {'url': 'https://example.com'}
    
    print("Testing website analysis endpoint...")
    print(f"Analyzing URL: {test_data['url']}")
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post('http://localhost:9000/analyze-website', 
                                  json=test_data,
                                  headers={'Content-Type': 'application/json'}) as response:
                
                print(f'Response Status: {response.status}')
                
                if response.status == 200:
                    result = await response.json()
                    print(f'Success: {result.get("success", False)}')
                    print(f'Message: {result.get("message", "N/A")}')
                    print(f'Test Cases Count: {len(result.get("testCases", []))}')
                    
                    # Print individual test cases
                    for idx, test_case in enumerate(result.get('testCases', [])):
                        print(f'Test {idx + 1}: {test_case.get("title", "Unknown")} - Category: {test_case.get("category", "Unknown")}')
                else:
                    error_text = await response.text()
                    print(f'Error Response: {error_text}')
                    
        except Exception as e:
            print(f'Connection Error: {e}')

if __name__ == "__main__":
    asyncio.run(test_website_analysis())
