#!/usr/bin/env python3
"""Test the enhanced Universal Analyzer with maximum test case generation"""

import asyncio
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.services.universal_real_analyzer import UniversalRealWebsiteAnalyzer

async def test_enhanced_analyzer():
    """Test the enhanced Universal Analyzer to verify maximum test case generation"""
    print("🧪 Testing Enhanced Universal Analyzer...")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = UniversalRealWebsiteAnalyzer()
    
    # Test URLs
    test_urls = [
        "https://httpbin.org/html",  # Simple test page
        "https://example.com",       # Basic website
        "https://httpbin.org/forms/post"  # Form test page
    ]
    
    for i, url in enumerate(test_urls, 1):
        print(f"\n🌐 Test {i}: Analyzing {url}")
        print("-" * 50)
        
        try:
            # Analyze website and generate test cases
            test_cases = await analyzer.analyze_any_website(url)
            
            print(f"✅ Generated {len(test_cases)} test cases")
            
            if test_cases:
                print("\n📋 Test Case Summary:")
                for j, test_case in enumerate(test_cases[:10], 1):  # Show first 10
                    print(f"  {j}. {test_case.title} ({test_case.category})")
                
                if len(test_cases) > 10:
                    print(f"  ... and {len(test_cases) - 10} more test cases")
                
                # Show discovery stats
                print(f"\n📊 Discovery Statistics:")
                print(f"   🎯 Website type: {analyzer.website_type}")
                print(f"   ⚙️ Features detected: {len(analyzer.website_features)}")
                print(f"   📋 Forms: {len(analyzer.discovered_forms_detailed)}")
                print(f"   🔘 Interactive elements: {len(analyzer.discovered_buttons)}")
                print(f"   🔗 Navigation links: {len(analyzer.discovered_links)}")
                print(f"   📦 Content items: {len(analyzer.discovered_products)}")
                print(f"   🎥 Media elements: {len(analyzer.discovered_media)}")
                print(f"   📃 Content sections: {len(analyzer.discovered_content_sections)}")
                print(f"   🔍 Navigation menus: {len(analyzer.discovered_navigation_menus)}")
                
                # Show test categories
                categories = {}
                for test_case in test_cases:
                    categories[test_case.category] = categories.get(test_case.category, 0) + 1
                
                print(f"\n🏷️ Test Categories:")
                for category, count in sorted(categories.items()):
                    print(f"   {category}: {count} tests")
            else:
                print("❌ No test cases generated!")
                
        except Exception as e:
            print(f"❌ Error analyzing {url}: {str(e)}")
    
    print("\n" + "=" * 60)
    print("✅ Enhanced Analyzer Testing Complete!")

if __name__ == "__main__":
    asyncio.run(test_enhanced_analyzer())
