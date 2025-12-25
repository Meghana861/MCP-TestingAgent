"""
Demonstration of Enhanced Test Execution with API Test Cases
This script demonstrates the complete workflow:
1. Generate test cases for a website
2. Include API test cases 
3. Execute tests with real-time logging
4. Show results with screenshots
"""

import asyncio
import aiohttp
import json
from datetime import datetime

class TestCaseExecutionDemo:
    def __init__(self):
        self.backend_url = "http://localhost:9000"
        
    async def demo_complete_workflow(self):
        """Demonstrate the complete test case generation and execution workflow"""
        print("🚀 Starting Enhanced Test Case Execution Demo")
        print("=" * 60)
        
        # Step 1: Generate test cases for a website with API discovery
        website_url = "https://jsonplaceholder.typicode.com"
        print(f"📊 Step 1: Generating test cases for {website_url}")
        
        test_cases = await self.generate_enhanced_test_cases(website_url)
        if not test_cases:
            print("❌ Failed to generate test cases")
            return
            
        print(f"✅ Generated {len(test_cases)} test cases")
        
        # Show test case breakdown
        api_tests = [tc for tc in test_cases if tc.get('category', '').upper() == 'API']
        ui_tests = [tc for tc in test_cases if tc.get('category', '').upper() == 'UI']
        functional_tests = [tc for tc in test_cases if tc.get('category', '').upper() == 'FUNCTIONAL']
        
        print(f"   📍 API Tests: {len(api_tests)}")
        print(f"   📍 UI Tests: {len(ui_tests)}")
        print(f"   📍 Functional Tests: {len(functional_tests)}")
        
        # Step 2: Execute API tests specifically
        if api_tests:
            print(f"\n🎯 Step 2: Executing {len(api_tests)} API test cases")
            await self.execute_test_cases(api_tests, "API")
        
        # Step 3: Execute all test cases
        print(f"\n🚀 Step 3: Executing all {len(test_cases)} test cases")
        await self.execute_test_cases(test_cases, "COMPREHENSIVE")
        
        print("\n✅ Demo completed successfully!")
        print("🌐 Check the frontend at http://localhost:3001 for live results")
        
    async def generate_enhanced_test_cases(self, url):
        """Generate enhanced test cases with API discovery"""
        try:
            # Try enhanced analysis first, fallback to standard
            endpoints = [
                "/analyze-website-comprehensive",
                "/analyze-website-maximum", 
                "/analyze-website",
                "/analyze-any-website"
            ]
            
            for endpoint in endpoints:
                try:
                    async with aiohttp.ClientSession() as session:
                        payload = {'url': url}
                        async with session.post(f"{self.backend_url}{endpoint}", json=payload) as response:
                            if response.status == 200:
                                result = await response.json()
                                test_cases = result.get('testCases', [])
                                if test_cases:
                                    print(f"   ✅ Used endpoint: {endpoint}")
                                    return test_cases
                            else:
                                print(f"   ⚠️ Endpoint {endpoint} returned status {response.status}")
                except Exception as e:
                    print(f"   ⚠️ Endpoint {endpoint} failed: {str(e)}")
                    continue
            
            print("❌ All analysis endpoints failed")
            return []
            
        except Exception as e:
            print(f"❌ Error generating test cases: {str(e)}")
            return []
    
    async def execute_test_cases(self, test_cases, test_type):
        """Execute test cases and show real-time progress"""
        try:
            print(f"   🔄 Starting {test_type} test execution...")
            
            # Convert test cases to proper format
            formatted_test_cases = []
            for i, tc in enumerate(test_cases):
                formatted_tc = {
                    "id": str(i + 1),
                    "title": tc.get('title', f'Test Case {i + 1}'),
                    "description": tc.get('description', ''),
                    "category": tc.get('category', 'FUNCTIONAL'),
                    "priority": tc.get('priority', 'Medium'),
                    "expectedResult": tc.get('expectedResult', 'Test should pass'),
                    "steps": tc.get('steps', []),
                    "endpoints": tc.get('endpoints', [])
                }
                formatted_test_cases.append(formatted_tc)
            
            async with aiohttp.ClientSession() as session:
                payload = {'testCases': formatted_test_cases}
                async with session.post(f"{self.backend_url}/execute-testcases", json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        if result.get('success'):
                            print(f"   ✅ {test_type} execution completed!")
                            print(f"   📊 Execution ID: {result.get('executionId')}")
                            print(f"   📈 Results: {len(result.get('results', []))} test cases executed")
                        else:
                            print(f"   ❌ {test_type} execution failed")
                    else:
                        print(f"   ❌ Execution failed with status {response.status}")
                        
        except Exception as e:
            print(f"   ❌ Error executing {test_type} tests: {str(e)}")

async def main():
    """Main demo function"""
    demo = TestCaseExecutionDemo()
    await demo.demo_complete_workflow()

if __name__ == "__main__":
    asyncio.run(main())
