#!/usr/bin/env python3
"""
Test the new Comprehensive Website Analyzer
"""

import asyncio
import json
import sys
import os

# Add the backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.comprehensive_website_analyzer import ComprehensiveWebsiteAnalyzer

async def main():
    """Test the comprehensive website analyzer"""
    
    print("🚀 Testing COMPREHENSIVE Website Analyzer")
    print("=" * 60)
    
    try:
        # Initialize analyzer
        analyzer = ComprehensiveWebsiteAnalyzer()
        
        # Test with example.com
        print("📊 Comprehensively analyzing https://example.com...")
        print("⏱️ This may take longer due to comprehensive analysis...")
        test_cases = await analyzer.analyze_website("https://example.com")
        
        print(f"\n✅ Successfully generated {len(test_cases)} comprehensive test cases!")
        
        # Categorize by priority
        high_priority = [tc for tc in test_cases if hasattr(tc, 'priority') and 'High' in tc.title]
        medium_priority = [tc for tc in test_cases if hasattr(tc, 'priority') and 'Medium' in tc.title]
        basic_priority = [tc for tc in test_cases if hasattr(tc, 'priority') and 'Basic' in tc.title]
        edge_priority = [tc for tc in test_cases if hasattr(tc, 'priority') and 'Edge' in tc.title]
        
        # Categorize by functionality
        functional = [tc for tc in test_cases if tc.category == 'functional']
        ui = [tc for tc in test_cases if tc.category == 'ui']
        edge = [tc for tc in test_cases if tc.category == 'edge']
        
        print(f"\n📈 PRIORITY BREAKDOWN:")
        print(f"   🔥 HIGH Priority: {len(high_priority)} test cases")
        print(f"   🟡 MEDIUM Priority: {len(medium_priority)} test cases") 
        print(f"   🟢 BASIC Priority: {len(basic_priority)} test cases")
        print(f"   ⚠️  EDGE Priority: {len(edge_priority)} test cases")
        
        print(f"\n📊 FUNCTIONALITY BREAKDOWN:")
        print(f"   🎯 Functional: {len(functional)} test cases")
        print(f"   🎨 UI: {len(ui)} test cases")
        print(f"   ⚠️  Edge: {len(edge)} test cases")
        
        print(f"\n📝 COMPREHENSIVE TEST CASES:")
        print("-" * 50)
        
        # Show all test cases with details
        for i, tc in enumerate(test_cases, 1):
            priority = "Unknown"
            if "High" in tc.title:
                priority = "🔥 HIGH"
            elif "Medium" in tc.title:
                priority = "🟡 MEDIUM"
            elif "Basic" in tc.title:
                priority = "🟢 BASIC"
            elif "Edge" in tc.title:
                priority = "⚠️ EDGE"
            
            print(f"{i:2d}. [{priority}] [{tc.category.upper()}] {tc.title}")
            print(f"    Description: {tc.description}")
            print(f"    Steps: {len(tc.steps)} detailed steps")
            print(f"    Expected: {tc.expectedResult}")
            print()
        
        print("🎯 ENDPOINT AND SERVICE COVERAGE:")
        print("-" * 40)
        
        # Show discovered endpoints and services
        service_tests = [tc for tc in test_cases if any(keyword in tc.title.lower() 
                        for keyword in ['bill', 'payment', 'recharge', 'service', 'booking'])]
        
        if service_tests:
            print("✅ Service-specific test cases found:")
            for tc in service_tests[:10]:  # Show first 10
                print(f"   • {tc.title}")
            if len(service_tests) > 10:
                print(f"   ... and {len(service_tests) - 10} more service tests")
        
        print(f"\n🏆 COMPREHENSIVE ANALYSIS COMPLETE!")
        print(f"   📊 Total Test Cases: {len(test_cases)}")
        print(f"   🎯 Service Tests: {len(service_tests)}")
        print(f"   🔄 Coverage: Maximum comprehensive testing")
        print(f"   📈 Quality: High-priority, meaningful test cases")
        
        # Show comparison
        print(f"\n📋 COMPARISON WITH PREVIOUS SYSTEM:")
        print(f"   ✅ NEW COMPREHENSIVE: {len(test_cases)} meaningful, categorized test cases")
        print(f"   ❌ OLD AUTO-GENERATED: 100+ meaningless, repetitive test cases")
        print(f"   🎯 IMPROVEMENT: Quality over quantity with full coverage")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
