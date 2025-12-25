#!/usr/bin/env python3
"""
Demo script to test the Advanced Website Analyzer
"""

import asyncio
import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from services.advanced_website_analyzer import AdvancedWebsiteAnalyzer

async def test_advanced_analyzer():
    """Test the advanced website analyzer with a real website"""
    
    print("🚀 Testing Advanced Website Analyzer")
    print("=" * 60)
    
    analyzer = AdvancedWebsiteAnalyzer()
    
    # Test with a fintech website (Paytm)
    test_url = "https://paytm.com"
    
    try:
        print(f"🌐 Analyzing website: {test_url}")
        test_cases = await analyzer.analyze_website_advanced(test_url)
        
        print(f"\n✅ Analysis Complete!")
        print(f"📊 Generated {len(test_cases)} test cases")
        print(f"📁 Test scripts saved in: {analyzer.run_folder}")
        
        # Display summary of generated test cases
        print("\n📋 Test Cases Summary:")
        print("-" * 40)
        
        categories = {}
        for tc in test_cases:
            category = tc.category
            if category not in categories:
                categories[category] = []
            categories[category].append(tc)
        
        for category, cases in categories.items():
            print(f"\n🏷️  {category.upper()} ({len(cases)} tests):")
            for case in cases[:3]:  # Show first 3 of each category
                print(f"   • {case.title}")
                print(f"     └─ {case.description[:80]}...")
            if len(cases) > 3:
                print(f"   ... and {len(cases) - 3} more {category} tests")
        
        # Show discovered endpoints
        print(f"\n🔗 Discovered Endpoints:")
        print("-" * 30)
        for endpoint in list(analyzer.discovered_endpoints)[:10]:
            print(f"   • {endpoint}")
        if len(analyzer.discovered_endpoints) > 10:
            print(f"   ... and {len(analyzer.discovered_endpoints) - 10} more endpoints")
        
        print(f"\n🎯 Website Type Detected: Based on content analysis")
        print(f"📂 Test Run Folder: {analyzer.run_folder}")
        
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_advanced_analyzer())
