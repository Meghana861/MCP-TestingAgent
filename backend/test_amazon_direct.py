"""
Direct test of Amazon analyzer functionality
"""

import asyncio
import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.real_amazon_analyzer import create_amazon_analyzer

async def test_amazon_analyzer_direct():
    print("🛒 Testing Amazon Analyzer Directly...")
    print("=" * 50)
    
    # Test with Amazon.in
    print("\n📝 Analyzing Amazon.in...")
    analyzer = create_amazon_analyzer()
    
    try:
        test_cases = await analyzer.analyze_amazon_website("https://www.amazon.in")
        
        print(f"✅ Amazon analysis successful!")
        print(f"   📦 Generated {len(test_cases)} test cases")
        
        # Show test case breakdown by category
        categories = {}
        priorities = {}
        
        for tc in test_cases:
            category = getattr(tc, 'category', 'general')
            priority = getattr(tc, 'priority', 'medium')
            
            categories[category] = categories.get(category, 0) + 1
            priorities[priority] = priorities.get(priority, 0) + 1
        
        print(f"\n   📊 Test case categories:")
        for category, count in categories.items():
            print(f"      - {category}: {count} tests")
        
        print(f"\n   🎯 Priority distribution:")
        for priority, count in priorities.items():
            print(f"      - {priority}: {count} tests")
        
        print(f"\n   🔍 Discovery statistics:")
        print(f"      - Products: {len(analyzer.discovered_products)}")
        print(f"      - Categories: {len(analyzer.discovered_categories)}")
        print(f"      - Search elements: {len(analyzer.discovered_search_elements)}")
        print(f"      - Cart elements: {len(analyzer.discovered_cart_elements)}")
        print(f"      - Forms: {len(analyzer.discovered_forms)}")
        print(f"      - Buttons: {len(analyzer.discovered_buttons)}")
        print(f"      - Navigation links: {len(analyzer.discovered_links)}")
        
        print(f"\n   📋 Sample test cases:")
        for i, tc in enumerate(test_cases[:8]):
            category = getattr(tc, 'category', 'general')
            priority = getattr(tc, 'priority', 'medium')
            print(f"      {i+1}. [{priority.upper()}] [{category}] {tc.title}")
        
        if len(test_cases) > 8:
            print(f"      ... and {len(test_cases) - 8} more tests")
        
        # Show some sample products discovered
        if analyzer.discovered_products:
            print(f"\n   🛍️ Sample products discovered:")
            for i, product in enumerate(analyzer.discovered_products[:3]):
                print(f"      - {product.get('title', 'Unknown')} - {product.get('price', 'No price')}")
        
        # Show some categories discovered
        if analyzer.discovered_categories:
            print(f"\n   📂 Sample categories:")
            for i, category in enumerate(analyzer.discovered_categories[:5]):
                print(f"      - {category.get('name', 'Unknown category')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Amazon analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_amazon_analyzer_direct())
    if success:
        print(f"\n🎉 Amazon analyzer is working correctly!")
    else:
        print(f"\n❌ Amazon analyzer needs debugging")
