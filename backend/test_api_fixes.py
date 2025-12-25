"""
Test the fixed API endpoints to verify:
1. GitHub is correctly detected as developer_platform (not ecommerce)
2. No caching contamination between different URLs
"""

import asyncio
import aiohttp
import json

async def test_api_fixes():
    print("🧪 Testing API fixes for website detection and caching...")
    
    base_url = "http://localhost:8000"
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: GitHub detection
        print("\n📝 Testing GitHub detection...")
        github_payload = {"url": "https://github.com"}
        
        async with session.post(f"{base_url}/analyze-website-comprehensive", 
                               json=github_payload) as response:
            if response.status == 200:
                github_result = await response.json()
                print(f"✅ GitHub analysis successful!")
                print(f"   Test cases generated: {len(github_result['test_cases'])}")
                
                # Check if any test case mentions the correct website type
                github_context = str(github_result)
                if 'developer' in github_context.lower() or 'repository' in github_context.lower():
                    print(f"   ✅ Correctly detected as developer platform")
                else:
                    print(f"   ⚠️  Website type detection needs verification")
            else:
                print(f"❌ GitHub test failed: {response.status}")
        
        # Small delay to ensure fresh state
        await asyncio.sleep(2)
        
        # Test 2: Amazon detection (should be different from GitHub)
        print("\n📝 Testing Amazon detection...")
        amazon_payload = {"url": "https://amazon.com"}
        
        async with session.post(f"{base_url}/analyze-website-comprehensive", 
                               json=amazon_payload) as response:
            if response.status == 200:
                amazon_result = await response.json()
                print(f"✅ Amazon analysis successful!")
                print(f"   Test cases generated: {len(amazon_result['test_cases'])}")
                
                # Verify no contamination from GitHub test
                amazon_context = str(amazon_result)
                if 'github' in amazon_context.lower() or 'repository' in amazon_context.lower():
                    print(f"   ❌ CACHING CONTAMINATION DETECTED: GitHub references in Amazon test")
                else:
                    print(f"   ✅ No contamination detected - clean Amazon analysis")
                    
                if 'ecommerce' in amazon_context.lower() or 'shop' in amazon_context.lower():
                    print(f"   ✅ Correctly detected as ecommerce platform")
            else:
                print(f"❌ Amazon test failed: {response.status}")
        
        # Small delay
        await asyncio.sleep(2)
        
        # Test 3: Example.com (should be different from both)
        print("\n📝 Testing Example.com for further isolation verification...")
        example_payload = {"url": "https://example.com"}
        
        async with session.post(f"{base_url}/analyze-website-comprehensive", 
                               json=example_payload) as response:
            if response.status == 200:
                example_result = await response.json()
                print(f"✅ Example.com analysis successful!")
                print(f"   Test cases generated: {len(example_result['test_cases'])}")
                
                # Verify no contamination from previous tests
                example_context = str(example_result)
                contamination_keywords = ['github', 'amazon', 'repository', 'shop', 'cart', 'ecommerce']
                contaminated = any(keyword in example_context.lower() for keyword in contamination_keywords)
                
                if contaminated:
                    print(f"   ❌ CACHING CONTAMINATION DETECTED: References to previous tests")
                else:
                    print(f"   ✅ Clean analysis - no contamination from previous tests")
            else:
                print(f"❌ Example.com test failed: {response.status}")

    print("\n🎉 API testing complete!")

if __name__ == "__main__":
    asyncio.run(test_api_fixes())
