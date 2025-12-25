"""
Test the new Amazon-specific analysis and execution system
"""

import asyncio
import aiohttp
import json
import time

async def test_amazon_system():
    print("🛒 Testing Amazon-Specific Analysis and Execution System")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Amazon website analysis
        print("\n📝 Step 1: Testing Amazon Website Analysis...")
        amazon_payload = {"url": "https://www.amazon.in"}
        
        try:
            async with session.post(f"{base_url}/analyze-amazon-website", 
                                   json=amazon_payload) as response:
                if response.status == 200:
                    amazon_result = await response.json()
                    test_cases = amazon_result.get('testCases', [])
                    
                    print(f"✅ Amazon analysis successful!")
                    print(f"   📦 Generated {len(test_cases)} Amazon-specific test cases")
                    
                    # Display test case categories
                    categories = {}
                    for tc in test_cases:
                        category = getattr(tc, 'category', tc.get('category', 'general'))
                        categories[category] = categories.get(category, 0) + 1
                    
                    print(f"   📊 Test case breakdown:")
                    for category, count in categories.items():
                        print(f"      - {category}: {count} tests")
                    
                    # Show sample test cases
                    print(f"\n   📋 Sample test cases:")
                    for i, tc in enumerate(test_cases[:5]):
                        title = tc.get('title', 'No title')
                        priority = tc.get('priority', 'medium')
                        print(f"      {i+1}. [{priority.upper()}] {title}")
                    
                    if len(test_cases) > 5:
                        print(f"      ... and {len(test_cases) - 5} more tests")
                    
                    # Test 2: Execute Amazon tests with healing
                    print(f"\n📝 Step 2: Testing Amazon Test Execution with Self-Healing...")
                    
                    # Select a few test cases for execution
                    execution_test_cases = test_cases[:3]  # Test first 3 cases
                    
                    execution_payload = {
                        "testCases": execution_test_cases,
                        "baseUrl": "https://www.amazon.in"
                    }
                    
                    async with session.post(f"{base_url}/execute-amazon-tests-with-healing", 
                                           json=execution_payload) as exec_response:
                        if exec_response.status == 200:
                            exec_result = await exec_response.json()
                            
                            print(f"✅ Amazon test execution successful!")
                            print(f"   🎯 Executed {len(execution_test_cases)} test cases")
                            
                            # Show execution results
                            results = exec_result.get('results', [])
                            passed = sum(1 for r in results if r.get('testCase', {}).get('status') == 'passed')
                            failed = len(results) - passed
                            
                            print(f"   📊 Execution Results:")
                            print(f"      ✅ Passed: {passed}")
                            print(f"      ❌ Failed: {failed}")
                            
                            # Show healing information
                            healed_count = sum(1 for r in results if 'healing' in str(r).lower())
                            if healed_count > 0:
                                print(f"      🔧 Healed: {healed_count} tests")
                            
                        else:
                            print(f"❌ Amazon execution failed: {exec_response.status}")
                            error_text = await exec_response.text()
                            print(f"   Error: {error_text[:200]}...")
                    
                else:
                    print(f"❌ Amazon analysis failed: {response.status}")
                    error_text = await response.text()
                    print(f"   Error: {error_text[:200]}...")
                    
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
        
        # Test 3: Compare with regular analysis
        print(f"\n📝 Step 3: Comparing Amazon Analysis vs Regular Analysis...")
        
        regular_payload = {"url": "https://www.amazon.in"}
        
        try:
            async with session.post(f"{base_url}/analyze-website-comprehensive", 
                                   json=regular_payload) as response:
                if response.status == 200:
                    regular_result = await response.json()
                    regular_test_cases = regular_result.get('testCases', [])
                    
                    print(f"✅ Regular analysis for comparison:")
                    print(f"   📦 Regular analysis: {len(regular_test_cases)} test cases")
                    print(f"   🛒 Amazon analysis: {len(test_cases)} test cases")
                    
                    if len(test_cases) > len(regular_test_cases):
                        print(f"   🎉 Amazon analysis generated {len(test_cases) - len(regular_test_cases)} more test cases!")
                    
                else:
                    print(f"⚠️ Regular analysis failed for comparison")
                    
        except Exception as e:
            print(f"⚠️ Comparison test failed: {e}")
    
    print(f"\n🎉 Amazon System Testing Complete!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_amazon_system())
