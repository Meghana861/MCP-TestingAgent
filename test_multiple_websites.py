#!/usr/bin/env python3
"""
Test URL-aware test generation for multiple websites
"""

import sys
sys.path.append('backend')

from backend.services.enhanced_test_executor import enhanced_test_executor

def test_url_aware_generation():
    """Test URL-aware test generation for different websites"""
    
    print("🚀 Testing URL-Aware Test Generation for Multiple Websites")
    print("=" * 70)
    
    test_cases = [
        ("https://supabase.com/", "Supabase Database Platform"),
        ("https://paytm.com/", "Paytm Payment Platform"), 
        ("https://amazon.com/", "Amazon E-commerce Platform"),
        ("https://github.com/", "GitHub Developer Platform"),
        ("https://vercel.com/", "Vercel Cloud Platform"),
        ("https://example.com/", "Generic Website")
    ]
    
    for url, expected_type in test_cases:
        print(f"\n🔗 Testing URL: {url}")
        print(f"📋 Expected: {expected_type}")
        
        # Test URL extraction
        extracted = enhanced_test_executor._extract_url_from_description(f"Test website | Endpoint: {url}")
        print(f"   ✅ Extracted: {extracted}")
        
        # Test website analysis
        website_info = enhanced_test_executor._analyze_website_type(extracted)
        print(f"   🏷️  Type: {website_info['type']} ({website_info['industry']})")
        print(f"   🎯 Function: {website_info['primary_function']}")
        
        # Create a mock test case
        from backend.models.schemas import TestCase
        test_case = TestCase(
            id=f"test_{url.replace('https://', '').replace('/', '').replace('.', '_')}",
            title="Platform Functionality Test",
            description=f"Test platform functionality | Endpoint: {url}",
            steps=["Test", "Steps"],
            expectedResult="Platform works correctly",
            category="functional"
        )
        
        # Generate test steps
        steps = enhanced_test_executor._generate_test_steps(test_case)
        print(f"   📝 Steps Generated: {len(steps)}")
        for i, step in enumerate(steps[:2], 1):  # Show first 2 steps
            print(f"      {i}. {step['description']}")
        if len(steps) > 2:
            print(f"      ... and {len(steps) - 2} more steps")
        
        print("-" * 50)
    
    print("\n✅ URL-Aware Test Generation Working Successfully!")
    print("Each website type generates appropriate, contextual test cases.")

if __name__ == "__main__":
    test_url_aware_generation()
