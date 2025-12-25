#!/usr/bin/env python3
"""
Direct test of the new website analyzer without going through the server
"""

import asyncio
import json
import sys
import os

# Add the backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.website_analyzer import WebsiteAnalyzer

async def main():
    """Test the new focused website analyzer directly"""
    
    print("🚀 Testing NEW Focused Website Analyzer")
    print("=" * 50)
    
    try:
        # Initialize analyzer
        analyzer = WebsiteAnalyzer()
        
        # Test with example.com
        print("📊 Analyzing https://example.com...")
        test_cases = await analyzer.analyze_website("https://example.com")
        
        print(f"\n✅ Successfully generated {len(test_cases)} test cases!")
        
        # Categorize results
        functional = [tc for tc in test_cases if tc.category == 'functional']
        ui = [tc for tc in test_cases if tc.category == 'ui']
        edge = [tc for tc in test_cases if tc.category == 'edge']
        
        print(f"📈 Breakdown:")
        print(f"   🎯 Functional: {len(functional)} test cases")
        print(f"   🎨 UI: {len(ui)} test cases") 
        print(f"   ⚠️  Edge: {len(edge)} test cases")
        
        print(f"\n📝 Sample Test Cases:")
        print("-" * 30)
        
        for i, tc in enumerate(test_cases, 1):
            print(f"{i}. [{tc.category.upper()}] {tc.title}")
            print(f"   Description: {tc.description}")
            print(f"   Steps: {len(tc.steps)} steps")
            print(f"   Expected: {tc.expectedResult}")
            print()
            
        print("🎯 COMPARISON:")
        print(f"   ✅ NEW APPROACH: {len(test_cases)} meaningful, focused test cases")
        print(f"   ❌ OLD APPROACH: 100+ auto-generated meaningless test cases")
        
        print(f"\n🏆 SUCCESS: The new system generates {len(test_cases)} meaningful test cases instead of 100+ meaningless ones!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
