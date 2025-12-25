"""
Direct test of the fixes without going through the API
"""

import asyncio
import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.improved_comprehensive_analyzer import ImprovedComprehensiveWebsiteAnalyzer

async def test_real_websites():
    print("🧪 Testing real website analysis with the fixes...")
    
    # Test GitHub
    print("\n📝 Testing GitHub.com...")
    analyzer1 = ImprovedComprehensiveWebsiteAnalyzer()
    
    try:
        github_test_cases = await analyzer1.analyze_website("https://github.com")
        print(f"✅ GitHub analysis complete: {len(github_test_cases)} test cases generated")
        
        # Check some test case titles for content verification
        sample_titles = [tc.title for tc in github_test_cases[:3]]
        print(f"   Sample test cases: {sample_titles}")
        
        # Verify no "ecommerce" in the context
        all_titles = " ".join([tc.title for tc in github_test_cases])
        if 'ecommerce' in all_titles.lower():
            print("   ❌ Still detecting as ecommerce!")
        else:
            print("   ✅ Correctly NOT detecting as ecommerce")
            
    except Exception as e:
        print(f"❌ GitHub test failed: {e}")
    
    print("\n📝 Testing Example.com (simple site)...")
    analyzer2 = ImprovedComprehensiveWebsiteAnalyzer()
    
    try:
        example_test_cases = await analyzer2.analyze_website("https://example.com")
        print(f"✅ Example.com analysis complete: {len(example_test_cases)} test cases generated")
        
        # Check for contamination
        all_titles = " ".join([tc.title for tc in example_test_cases])
        if 'github' in all_titles.lower() or 'repository' in all_titles.lower():
            print("   ❌ CONTAMINATION: GitHub references found!")
        else:
            print("   ✅ No contamination detected")
            
        print(f"   Sample test cases: {[tc.title for tc in example_test_cases[:2]]}")
        
    except Exception as e:
        print(f"❌ Example.com test failed: {e}")
    
    print("\n🎉 Direct testing complete!")

if __name__ == "__main__":
    asyncio.run(test_real_websites())
