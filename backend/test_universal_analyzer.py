"""
Test Universal Analyzer to see if it's working correctly
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.universal_real_analyzer import create_universal_analyzer

async def test_universal_analyzer():
    try:
        print("Testing Universal Analyzer...")
        
        # Create analyzer
        analyzer = create_universal_analyzer()
        print("✅ Universal Analyzer created successfully")
        
        # Test with a simple website
        test_url = "https://example.com"
        print(f"🌐 Testing with: {test_url}")
        
        result = await analyzer.analyze_any_website(test_url)
        print(f"✅ Analysis completed")
        print(f"📊 Generated {len(result['test_cases'])} test cases")
        
        # Print first few test cases
        for i, tc in enumerate(result['test_cases'][:3]):
            print(f"  {i+1}. {tc.title}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_universal_analyzer())
    print(f"Test result: {'PASS' if result else 'FAIL'}")
