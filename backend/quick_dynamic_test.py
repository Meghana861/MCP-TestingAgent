#!/usr/bin/env python3
"""
Quick test to verify dynamic behavior
"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.improved_comprehensive_analyzer import improved_comprehensive_analyzer

async def quick_test():
    print("🚀 Testing Dynamic Website Analysis")
    print("="*50)
    
    test_url = "https://example.com"
    print(f"🌐 Testing URL: {test_url}")
    
    try:
        # Test with improved analyzer
        print("\n📊 Running improved analysis...")
        test_cases = await improved_comprehensive_analyzer.analyze_website(test_url)
        
        print(f"✅ Generated {len(test_cases)} test cases")
        
        # Show first few test cases to verify they're dynamic
        print("\n🎯 First 3 test cases:")
        for i, test_case in enumerate(test_cases[:3]):
            title = test_case.title if hasattr(test_case, 'title') else str(test_case)
            print(f"  {i+1}. {title}")
            
            # Check for dynamic metadata
            if hasattr(test_case, 'dynamic_metadata'):
                metadata = test_case.dynamic_metadata
                print(f"     Dynamic metadata: {metadata}")
        
        # Check analyzer state
        print(f"\n🔍 Analyzer discovery results:")
        print(f"  • Links: {len(improved_comprehensive_analyzer.discovered_links)}")
        print(f"  • Forms: {len(improved_comprehensive_analyzer.discovered_forms)}")
        print(f"  • Buttons: {len(improved_comprehensive_analyzer.discovered_buttons)}")
        print(f"  • Inputs: {len(improved_comprehensive_analyzer.discovered_inputs)}")
        print(f"  • Images: {len(improved_comprehensive_analyzer.discovered_images)}")
        
        # Test caching behavior - run again with different URL
        print(f"\n🗄️ Testing caching behavior with different URL...")
        different_url = "https://github.com"
        
        print(f"Running analysis for {different_url}...")
        test_cases_2 = await improved_comprehensive_analyzer.analyze_website(different_url)
        
        print(f"✅ Second analysis generated {len(test_cases_2)} test cases")
        
        # Check for contamination
        if test_cases and test_cases_2:
            titles_1 = [tc.title for tc in test_cases[:3] if hasattr(tc, 'title')]
            titles_2 = [tc.title for tc in test_cases_2[:3] if hasattr(tc, 'title')]
            
            contamination = any(title in titles_2 for title in titles_1)
            if contamination:
                print("⚠️ Potential caching contamination detected!")
            else:
                print("✅ No caching contamination - results are unique per URL")
        
        print(f"\n🎉 Quick test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(quick_test())
