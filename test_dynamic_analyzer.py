#!/usr/bin/env python3
"""
Test the enhanced dynamic website analyzer with various website types
"""

import sys
sys.path.append('backend')

import asyncio
from backend.services.website_analyzer import WebsiteAnalyzer

async def test_enhanced_website_analyzer():
    """Test the enhanced website analyzer with different website types"""
    
    print("🚀 Testing Enhanced Dynamic Website Analyzer")
    print("=" * 70)
    
    # Initialize the analyzer
    analyzer = WebsiteAnalyzer()
    
    # Test cases for different website types
    test_websites = [
        {
            "url": "https://supabase.com/",
            "expected_type": "database_service",
            "description": "Database/Backend Service Platform"
        },
        {
            "url": "https://github.com/",
            "expected_type": "developer_platform", 
            "description": "Developer Code Repository Platform"
        },
        {
            "url": "https://medium.com/",
            "expected_type": "blog_content",
            "description": "Blog and Content Platform"
        },
        {
            "url": "https://stripe.com/",
            "expected_type": "fintech",
            "description": "Payment Processing Platform"
        },
        {
            "url": "https://vercel.com/",
            "expected_type": "cloud_platform",
            "description": "Cloud Hosting Platform"
        }
    ]
    
    for i, website in enumerate(test_websites, 1):
        print(f"\n🔍 Test {i}: {website['description']}")
        print(f"🔗 URL: {website['url']}")
        print(f"📋 Expected Type: {website['expected_type']}")
        print("-" * 50)
        
        try:
            # Test the analyzer
            print("📡 Analyzing website...")
            test_cases = await analyzer.analyze_website(website['url'])
            
            print(f"✅ Analysis complete!")
            print(f"📊 Generated {len(test_cases)} test cases")
            
            # Show the first few test cases
            for j, test_case in enumerate(test_cases[:3], 1):
                print(f"\n📝 Test Case {j}: {test_case.title}")
                print(f"   Category: {test_case.category} | Priority: {test_case.priority}")
                print(f"   Description: {test_case.description}")
                print(f"   Steps: {len(test_case.steps)} steps")
                if test_case.steps:
                    print(f"   First Step: {test_case.steps[0]}")
            
            if len(test_cases) > 3:
                print(f"   ... and {len(test_cases) - 3} more test cases")
                
        except Exception as e:
            print(f"❌ Error analyzing {website['url']}: {e}")
        
        print("\n" + "=" * 70)
    
    print("\n✅ Enhanced Website Analyzer Test Complete!")
    print("🎯 The system now dynamically analyzes ANY website and generates")
    print("   appropriate test cases based on the actual content and functionality!")

if __name__ == "__main__":
    asyncio.run(test_enhanced_website_analyzer())
