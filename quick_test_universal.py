"""
Quick test of the universal analyzer fix
"""

import asyncio
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.universal_real_analyzer import create_universal_analyzer

async def quick_test():
    print("🧪 Testing fixed universal analyzer...")
    
    analyzer = create_universal_analyzer()
    
    try:
        test_cases = await analyzer.analyze_any_website("https://example.com")
        print(f"✅ SUCCESS! Generated {len(test_cases)} test cases")
        
        if test_cases:
            first_test = test_cases[0]
            print(f"📋 First test case:")
            print(f"   ID: {first_test.id}")
            print(f"   Title: {first_test.title}")
            print(f"   Category: {first_test.category}")
            print(f"   Priority: {first_test.priority}")
            print(f"   Expected Result: {first_test.expectedResult}")
            print(f"   Steps: {len(first_test.steps)}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(quick_test())
