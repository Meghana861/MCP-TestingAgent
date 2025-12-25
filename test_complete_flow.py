#!/usr/bin/env python3
"""
Test the complete end-to-end flow from URL analysis to test execution
to verify context-awareness and consistent results throughout the pipeline.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.services.website_analyzer import WebsiteAnalyzer
from backend.services.enhanced_test_executor import EnhancedTestExecutor
import json
import asyncio

async def test_complete_flow():
    """Test complete flow with different website types"""
    
    test_urls = [
        "https://github.com/"
    ]
    
    analyzer = WebsiteAnalyzer()
    executor = EnhancedTestExecutor()
    
    for url in test_urls:
        print(f"\n{'='*60}")
        print(f"TESTING COMPLETE FLOW FOR: {url}")
        print(f"{'='*60}")
        
        # Step 1: Website Analysis
        print("\n1. WEBSITE ANALYSIS:")
        print("-" * 20)
        test_cases = await analyzer.analyze_website(url)
        
        # Extract website type by looking at first test case or URL analysis
        website_type = "unknown"
        if test_cases and len(test_cases) > 0:
            first_test = test_cases[0]
            # Try to infer website type from test content
            test_content = (first_test.title + " " + first_test.description).lower()
            if "database" in test_content or "supabase" in test_content:
                website_type = "database_service"
            elif "github" in test_content or "repository" in test_content:
                website_type = "developer_platform"
            elif "payment" in test_content or "stripe" in test_content:
                website_type = "payment_service"
            elif "streaming" in test_content or "netflix" in test_content:
                website_type = "streaming_service"
        
        print(f"Website Type: {website_type}")
        print(f"Number of test cases: {len(test_cases)}")
        
        # Show first test case details
        if test_cases:
            first_test = test_cases[0]
            print(f"First test case: {first_test.title}")
            print(f"Steps in first test: {len(first_test.steps)}")
            print("Steps:")
            for i, step in enumerate(first_test.steps[:3], 1):  # Show first 3 steps
                print(f"  {i}. {step}")
        
        # Step 2: Test Execution
        print("\n2. TEST EXECUTION:")
        print("-" * 20)
        
        # Create mock callback functions for testing
        async def mock_emit_log(message, level="info", source="Test"):
            print(f"[{level.upper()}] {source}: {message}")
        
        async def mock_emit_progress(current, total, status="running"):
            print(f"Progress: {current}/{total} - {status}")
        
        # Execute tests directly with the TestCase objects from analyzer
        execution_results = await executor.execute_tests(
            test_cases, 
            "test-execution-001",
            mock_emit_log,
            mock_emit_progress
        )
        
        # Show execution results
        if execution_results:
            first_executed = execution_results[0]
            print(f"Executed test: {first_executed.title}")
            print(f"Status: {first_executed.status}")
            print(f"Steps executed: {len(first_executed.executionSteps) if hasattr(first_executed, 'executionSteps') else 'N/A'}")
            
            # Show actual step content to verify they match analysis
            if hasattr(first_executed, 'executionSteps') and first_executed.executionSteps:
                print("Executed steps:")
                for i, step in enumerate(first_executed.executionSteps[:3], 1):
                    step_text = step.step if hasattr(step, 'step') else str(step)
                    print(f"  {i}. {step_text}")
            
            # Show business summary preview
            business_summary = first_executed.actualResult if hasattr(first_executed, 'actualResult') else ''
            if business_summary:
                lines = business_summary.split('\n')
                print(f"\nBusiness Summary Preview: {lines[0] if lines else 'N/A'}")
        
        # Step 3: Consistency Check
        print("\n3. CONSISTENCY VERIFICATION:")
        print("-" * 30)
        
        if test_cases and execution_results:
            analysis_steps = test_cases[0].steps
            first_executed = execution_results[0]
            
            # Get execution steps depending on the structure
            exec_steps = []
            if hasattr(first_executed, 'executionSteps') and first_executed.executionSteps:
                exec_steps = [step.step if hasattr(step, 'step') else str(step) for step in first_executed.executionSteps]
            
            print(f"Analysis generated {len(analysis_steps)} steps")
            print(f"Execution ran {len(exec_steps)} steps")
            
            # Check if steps match (they should now!)
            if len(analysis_steps) == len(exec_steps):
                matches = sum(1 for a, e in zip(analysis_steps, exec_steps) if a == e)
                print(f"Step matching: {matches}/{len(analysis_steps)} steps match exactly")
                
                if matches == len(analysis_steps):
                    print("✅ PERFECT: Analysis and execution are fully consistent!")
                elif matches > len(analysis_steps) * 0.8:
                    print("✅ GOOD: Analysis and execution are mostly consistent")
                else:
                    print("⚠️  ISSUE: Analysis and execution have significant differences")
                    print("Analysis steps:")
                    for i, step in enumerate(analysis_steps[:3], 1):
                        print(f"  {i}. {step}")
                    print("Execution steps:")
                    for i, step in enumerate(exec_steps[:3], 1):
                        print(f"  {i}. {step}")
            else:
                print("⚠️  ISSUE: Different number of steps between analysis and execution")

if __name__ == "__main__":
    asyncio.run(test_complete_flow())
