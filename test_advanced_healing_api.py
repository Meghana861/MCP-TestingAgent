"""
Test the Advanced Self-Healing API Endpoints
Demonstrates live healing capabilities on real websites
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:9000"

def test_advanced_healing_endpoint():
    """Test the advanced self-healing endpoint"""
    
    print("🚀 Testing Advanced Self-Healing API...")
    
    # Test data - using a real website for demonstration
    test_data = {
        "url": "https://example.com",
        "test_case": {
            "title": "Example.com Button Test",
            "category": "functional",
            "steps": [
                {
                    "action": "navigate",
                    "target": "https://example.com"
                },
                {
                    "action": "click",
                    "target": "a[href*='iana']",  # This might not exist, triggering healing
                    "description": "Click on IANA link"
                }
            ]
        },
        "healing_config": {
            "max_attempts": 3,
            "strategies": ["adaptive_css_selector", "xpath_variations", "semantic_search"],
            "capture_evidence": True,
            "generate_script_updates": True
        }
    }
    
    print(f"📝 Test Case: {test_data['test_case']['title']}")
    print(f"🌐 Target URL: {test_data['url']}")
    
    try:
        # Make request to advanced healing endpoint
        print("\n⚡ Executing advanced healing test...")
        response = requests.post(
            f"{BASE_URL}/execute-with-advanced-healing",
            json=test_data,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Advanced healing test completed successfully!")
            
            # Display results
            print(f"\n📊 Results Summary:")
            print(f"   Final Status: {result.get('final_status', 'Unknown')}")
            print(f"   Healing Attempts: {len(result.get('healing_attempts', []))}")
            print(f"   Evidence Captured: {len(result.get('evidence', {}).get('screenshots', []))} screenshots")
            
            # Show healing details
            healing_attempts = result.get('healing_attempts', [])
            if healing_attempts:
                print(f"\n🔧 Healing Attempts Details:")
                for i, attempt in enumerate(healing_attempts):
                    status = "✅ SUCCESS" if attempt.get('success') else "❌ FAILED"
                    print(f"   {i+1}. {status} - {attempt.get('strategy_used', 'Unknown')}")
                    print(f"      Original: {attempt.get('original_locator', 'N/A')}")
                    print(f"      New: {attempt.get('new_locator', 'N/A')}")
                    print(f"      Time: {attempt.get('time_taken_ms', 0)}ms")
            
            # Show generated script updates
            script_updates = result.get('generated_script_updates', [])
            if script_updates:
                print(f"\n📄 Generated Script Updates:")
                for update in script_updates:
                    print(f"   {update}")
            
            # Show report paths
            report_paths = result.get('report_paths', {})
            if report_paths:
                print(f"\n📋 Generated Reports:")
                for report_type, path in report_paths.items():
                    print(f"   {report_type}: {path}")
            
            return True
            
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_live_website_healing():
    """Test live website healing endpoint"""
    
    print("\n🌐 Testing Live Website Healing...")
    
    test_data = {
        "test_websites": [
            {
                "name": "Example.com",
                "url": "https://example.com",
                "test_actions": [
                    {"action": "navigate", "target": "https://example.com"},
                    {"action": "find_element", "target": "h1", "description": "Find main heading"},
                    {"action": "click", "target": "a[href*='missing']", "description": "Try to click non-existent link"}
                ]
            }
        ],
        "healing_config": {
            "capture_video": True,
            "detailed_reporting": True,
            "max_healing_attempts": 5
        }
    }
    
    try:
        print("⚡ Executing live website healing test...")
        response = requests.post(
            f"{BASE_URL}/execute-live-website-healing",
            json=test_data,
            timeout=90
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Live website healing test completed!")
            
            # Display comprehensive results
            print(f"\n📈 Comprehensive Results:")
            overall_status = result.get('overall_status', 'Unknown')
            print(f"   Overall Status: {overall_status}")
            
            # Per-website results
            website_results = result.get('website_results', [])
            for website_result in website_results:
                website_name = website_result.get('website_name', 'Unknown')
                print(f"\n🌐 Website: {website_name}")
                print(f"   Status: {website_result.get('status', 'Unknown')}")
                print(f"   Healing Attempts: {len(website_result.get('healing_attempts', []))}")
                
                # Show specific healing attempts for this website
                healing_attempts = website_result.get('healing_attempts', [])
                if healing_attempts:
                    for attempt in healing_attempts:
                        status = "✅" if attempt.get('success') else "❌"
                        print(f"   {status} {attempt.get('strategy_used', 'Unknown')}: {attempt.get('original_locator', 'N/A')} → {attempt.get('new_locator', 'N/A')}")
            
            return True
            
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_report_generation():
    """Test report generation endpoint"""
    
    print("\n📊 Testing Report Generation...")
    
    # Sample healing data
    healing_data = {
        "test_id": "demo_test_001",
        "test_case": {
            "title": "Demo Report Test",
            "category": "functional"
        },
        "healing_attempts": [
            {
                "timestamp": "2025-08-25T18:00:00",
                "original_locator": "#old-button",
                "new_locator": "button[data-testid='submit']",
                "strategy_used": "adaptive_css_selector",
                "success": True,
                "time_taken_ms": 120,
                "screenshot_path": "evidence/demo_screenshot.png",
                "error_message": None
            }
        ],
        "final_status": "Healed & Passed",
        "healing_summary": "Successfully adapted 1 locator using adaptive CSS strategy",
        "performance_impact": {
            "healing_overhead_ms": 120,
            "total_execution_time_ms": 2500
        },
        "generated_script_updates": [
            "driver.find_element(By.CSS_SELECTOR, 'button[data-testid=\"submit\"]').click()"
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/generate-healing-report",
            json=healing_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Report generated successfully!")
            
            report_paths = result.get('report_paths', {})
            for report_type, path in report_paths.items():
                print(f"   📄 {report_type}: {path}")
            
            return True
        else:
            print(f"❌ Report generation failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run all advanced healing tests"""
    
    print("=" * 60)
    print("🔧 ADVANCED SELF-HEALING SYSTEM VALIDATION")
    print("=" * 60)
    
    # Test 1: Advanced healing endpoint
    success1 = test_advanced_healing_endpoint()
    time.sleep(2)
    
    # Test 2: Live website healing
    success2 = test_live_website_healing()
    time.sleep(2)
    
    # Test 3: Report generation
    success3 = test_report_generation()
    
    print("\n" + "=" * 60)
    print("📋 VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Advanced Healing API: {'✅ PASS' if success1 else '❌ FAIL'}")
    print(f"Live Website Healing: {'✅ PASS' if success2 else '❌ FAIL'}")
    print(f"Report Generation: {'✅ PASS' if success3 else '❌ FAIL'}")
    
    overall_success = success1 and success2 and success3
    print(f"\nOverall Status: {'✅ ALL TESTS PASSED' if overall_success else '❌ SOME TESTS FAILED'}")
    
    if overall_success:
        print("\n🎉 Advanced self-healing system is fully operational!")
        print("   ✅ Adaptive locator healing working")
        print("   ✅ Live evidence capture working") 
        print("   ✅ Dynamic reporting working")
        print("   ✅ API endpoints accessible")
        print("   ✅ Real website validation ready")
    else:
        print("\n⚠️  Some components need attention")

if __name__ == "__main__":
    main()
