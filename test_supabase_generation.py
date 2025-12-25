#!/usr/bin/env python3
"""
Test URL-aware test case generation for Supabase
"""

import sys
sys.path.append('backend')

import asyncio
from backend.services.enhanced_test_executor import enhanced_test_executor
from backend.models.schemas import TestCase

async def test_supabase_test_generation():
    """Test URL-aware test generation for Supabase"""
    
    print("🚀 Testing URL-Aware Test Generation for Supabase")
    print("=" * 60)
    
    async def mock_emit_log(message, level, source):
        print(f"[LOG] {message}")
    
    async def mock_emit_progress(current, total, message):
        print(f"[PROGRESS] {current}/{total} - {message}")
    
    async def mock_emit_test_result(test, execution_id=None):
        if isinstance(test, dict):
            print(f"[RESULT] {test.get('title', 'Unknown')} - {test.get('status', 'Unknown')}")
        else:
            print(f"[RESULT] {test.title} - {test.status}")
    
    # Test Case for Supabase
    supabase_test = TestCase(
        id="test_supabase_platform",
        title="Database Platform Verification", 
        description="Verify Supabase platform functionality and documentation | Endpoint: https://supabase.com/",
        steps=["Navigate to platform", "Check dashboard", "Verify docs", "Test auth"],
        expectedResult="Supabase platform loads successfully with all features accessible",
        category="functional",
        priority="High",
        status="pending"
    )
    
    print(f"\n📋 Test Case: {supabase_test.title}")
    print(f"🔗 Target URL: https://supabase.com/")
    print(f"📊 Expected: Supabase-specific test steps")
    print("\n" + "=" * 60)
    
    # Test URL extraction first
    extracted_url = enhanced_test_executor._extract_url_from_description(supabase_test.description)
    print(f"🔍 Extracted URL: {extracted_url}")
    
    # Test website analysis
    website_info = enhanced_test_executor._analyze_website_type(extracted_url)
    print(f"🏷️  Website Type: {website_info['type']}")
    print(f"🏭 Industry: {website_info['industry']}")
    print(f"🎯 Primary Function: {website_info['primary_function']}")
    print(f"📝 Key Features: {website_info['key_features']}")
    
    # Test step generation
    test_steps = enhanced_test_executor._generate_test_steps(supabase_test)
    print(f"\n📋 Generated Test Steps:")
    for i, step in enumerate(test_steps, 1):
        print(f"  {i}. {step['description']}")
        print(f"     Expected: {step['expected']}")
    
    print("\n" + "=" * 60)
    
    # Now execute the test to see full results
    print("▶️  Executing Supabase Test...")
    
    results = await enhanced_test_executor.execute_tests(
        [supabase_test],
        "supabase_test_123",
        mock_emit_log,
        mock_emit_progress,
        mock_emit_test_result
    )
    
    if results:
        result = results[0]
        print(f"\n✨ TEST EXECUTION COMPLETED")
        print(f"Status: {result.status}")
        print("\n" + "=" * 50)
        print("📋 USER-FRIENDLY SUMMARY")
        print("=" * 50)
        print(result.actualResult)
        
        # Get detailed execution report
        execution_id = "supabase_test_123"
        if execution_id in enhanced_test_executor.execution_reports:
            report = enhanced_test_executor.execution_reports[execution_id]
            print("\n" + "=" * 50)
            print("🔧 QA DETAILED REPORT")
            print("=" * 50)
            print(report.qa_detailed_report[:800] + "...")  # Truncate for demo
    
    print("\n✅ URL-Aware Test Generation Test Complete!")
    print("The system should now generate Supabase-specific test cases instead of generic Paytm ones.")

if __name__ == "__main__":
    asyncio.run(test_supabase_test_generation())
