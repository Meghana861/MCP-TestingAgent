#!/usr/bin/env python3
"""
Direct API test to check if Supabase website analysis works correctly
"""

import asyncio
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.services.website_analyzer import WebsiteAnalyzer

async def test_supabase_analysis():
    """Test Supabase website analysis directly"""
    
    print("🔍 Testing Supabase website analysis...")
    print("=" * 50)
    
    analyzer = WebsiteAnalyzer()
    
    try:
        # Test the exact URL from the screenshot
        url = "https://supabase.com/"
        print(f"Analyzing: {url}")
        
        test_cases = await analyzer.analyze_website(url)
        
        print(f"\n✅ Analysis completed!")
        print(f"📊 Generated {len(test_cases)} test cases")
        print(f"🏷️  Website type: database_service (expected)")
        
        print("\n📋 Generated Test Cases:")
        print("-" * 30)
        
        for i, tc in enumerate(test_cases, 1):
            print(f"\n{i}. {tc.title}")
            print(f"   Category: {tc.category}")
            print(f"   Description: {tc.description}")
            print(f"   Steps ({len(tc.steps)}):")
            for j, step in enumerate(tc.steps[:3], 1):  # Show first 3 steps
                print(f"     {j}. {step}")
            if len(tc.steps) > 3:
                print(f"     ... and {len(tc.steps) - 3} more steps")
        
        # Check if any test case mentions Paytm (should NOT happen)
        paytm_mentions = []
        for tc in test_cases:
            content = (tc.title + " " + tc.description + " " + " ".join(tc.steps)).lower()
            if "paytm" in content:
                paytm_mentions.append(tc.title)
        
        if paytm_mentions:
            print(f"\n❌ ERROR: Found Paytm mentions in test cases: {paytm_mentions}")
            print("   This indicates the bug is NOT fixed!")
        else:
            print(f"\n✅ SUCCESS: No Paytm mentions found!")
            print("   Test cases are properly generated for Supabase")
        
        # Check for Supabase-specific content
        supabase_keywords = ["database", "supabase", "backend", "api", "auth", "storage", "realtime"]
        supabase_found = []
        for tc in test_cases:
            content = (tc.title + " " + tc.description + " " + " ".join(tc.steps)).lower()
            for keyword in supabase_keywords:
                if keyword in content:
                    supabase_found.append(keyword)
                    break
        
        print(f"\n🎯 Supabase-relevant keywords found: {set(supabase_found)}")
        
    except Exception as e:
        print(f"\n❌ ERROR during analysis: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_supabase_analysis())
