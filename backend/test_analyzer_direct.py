import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.universal_real_analyzer import create_universal_analyzer

async def test_analyzer():
    try:
        print("Creating universal analyzer...")
        analyzer = create_universal_analyzer()
        
        print("Testing analyzer with example.com...")
        test_cases = await analyzer.analyze_any_website("https://example.com")
        
        print(f"✅ Success! Generated {len(test_cases)} test cases:")
        for i, tc in enumerate(test_cases[:5]):  # Show first 5
            print(f"  {i+1}. {tc.description}")
            
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_analyzer())
    print(f"Test {'passed' if success else 'failed'}")
