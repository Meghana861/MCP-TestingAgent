"""
Test script to verify the two critical fixes:
1. Correct website type detection for GitHub
2. No caching contamination between different URLs
"""

import asyncio
from services.improved_comprehensive_analyzer import ImprovedComprehensiveWebsiteAnalyzer

async def test_website_detection_and_caching():
    print("🧪 Testing GitHub website type detection...")
    
    # Test GitHub detection
    analyzer1 = ImprovedComprehensiveWebsiteAnalyzer()
    
    # Create mock site data for GitHub
    github_site_data = {
        'base_url': 'https://github.com',
        'pages': [
            {'text': 'GitHub is where people build software repositories commits pull requests'}
        ]
    }
    
    github_type = analyzer1._detect_website_type(github_site_data)
    print(f"✅ GitHub detected as: {github_type}")
    assert github_type == 'developer_platform', f"Expected 'developer_platform', got '{github_type}'"
    
    print("\n🧪 Testing Amazon website type detection...")
    
    # Test Amazon detection
    amazon_site_data = {
        'base_url': 'https://amazon.com',
        'pages': [
            {'text': 'shop online buy products add to cart checkout price deals'}
        ]
    }
    
    amazon_type = analyzer1._detect_website_type(amazon_site_data)
    print(f"✅ Amazon detected as: {amazon_type}")
    assert amazon_type == 'ecommerce', f"Expected 'ecommerce', got '{amazon_type}'"
    
    print("\n🧪 Testing caching isolation...")
    
    # Test that fresh instances have clean state
    analyzer2 = ImprovedComprehensiveWebsiteAnalyzer()
    analyzer3 = ImprovedComprehensiveWebsiteAnalyzer()
    
    # Verify fresh instances have empty state
    assert len(analyzer2.discovered_links) == 0, "Fresh analyzer should have empty discovered_links"
    assert len(analyzer2.discovered_forms) == 0, "Fresh analyzer should have empty discovered_forms"
    assert len(analyzer3.discovered_links) == 0, "Fresh analyzer should have empty discovered_links"
    
    # Simulate adding data to one analyzer
    analyzer2.discovered_links.append({'text': 'Test Link', 'url': 'test.com'})
    
    # Verify other analyzer is unaffected
    assert len(analyzer3.discovered_links) == 0, "Other analyzer should remain unaffected"
    
    print("✅ Caching isolation working correctly")
    
    print("\n🎉 All tests passed! Fixes are working correctly.")
    print("   ✓ GitHub correctly detected as developer_platform")
    print("   ✓ Amazon correctly detected as ecommerce") 
    print("   ✓ Fresh instances have isolated state")

if __name__ == "__main__":
    asyncio.run(test_website_detection_and_caching())
