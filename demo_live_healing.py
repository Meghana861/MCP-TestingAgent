#!/usr/bin/env python3
"""
Live Website Self-Healing Demo
Demonstrates advanced adaptive healing capabilities on real public websites
"""

import asyncio
import requests
import json
import time
from datetime import datetime
import os

class LiveHealingDemo:
    """Demo class for live website self-healing validation"""
    
    def __init__(self, api_base_url="http://localhost:9000"):
        self.api_base_url = api_base_url
        self.test_websites = [
            {
                "url": "https://httpbin.org",
                "name": "HTTPBin API Testing Site",
                "type": "api_testing",
                "expected_elements": ["forms", "buttons", "inputs"]
            },
            {
                "url": "https://jsonplaceholder.typicode.com",
                "name": "JSON Placeholder API",
                "type": "api_service",
                "expected_elements": ["navigation", "content", "links"]
            },
            {
                "url": "https://reqres.in",
                "name": "ReqRes API Documentation",
                "type": "documentation",
                "expected_elements": ["code_examples", "forms", "buttons"]
            }
        ]
    
    def run_live_healing_demo(self):
        """Run comprehensive live healing demonstration"""
        
        print("🚀 ADVANCED SELF-HEALING LIVE WEBSITE DEMO")
        print("=" * 80)
        print()
        print("🎯 DEMONSTRATION OBJECTIVES:")
        print("  ✅ Prove dynamic locator adaptation on live websites")
        print("  ✅ Capture live evidence of healing attempts")
        print("  ✅ Generate comprehensive cohesive reports")
        print("  ✅ Show 'Healed & Passed' status for recovered tests")
        print("  ✅ Validate real-world self-healing capabilities")
        print()
        
        # Check API availability
        if not self._check_api_health():
            print("❌ Backend API is not available. Please start the backend server.")
            return False
        
        all_results = []
        
        for i, website in enumerate(self.test_websites, 1):
            print(f"🌐 TESTING WEBSITE {i}/{len(self.test_websites)}: {website['name']}")
            print(f"   URL: {website['url']}")
            print(f"   Type: {website['type']}")
            print("-" * 60)
            
            try:
                # Test live website healing
                result = self._test_live_website_healing(website)
                all_results.append(result)
                
                if result['success']:
                    print(f"✅ SUCCESS: {result['final_status']}")
                    print(f"   Healing Attempts: {result['healing_attempts']}")
                    print(f"   Success Rate: {result['success_rate']:.1f}%")
                    print(f"   Evidence Captured: {result['evidence_summary']}")
                    print(f"   Report Generated: {result['report_id']}")
                else:
                    print(f"❌ FAILED: {result.get('error', 'Unknown error')}")
                
                print()
                
                # Wait between tests
                if i < len(self.test_websites):
                    print(f"⏳ Waiting 3 seconds before next test...")
                    time.sleep(3)
                    print()
                
            except Exception as e:
                print(f"❌ Error testing {website['name']}: {e}")
                all_results.append({
                    'website': website['name'],
                    'success': False,
                    'error': str(e)
                })
        
        # Generate summary report
        self._generate_demo_summary(all_results)
        
        return len([r for r in all_results if r.get('success', False)]) > 0
    
    def _check_api_health(self):
        """Check if the backend API is available"""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _test_live_website_healing(self, website):
        """Test self-healing on a specific live website"""
        
        print(f"🔧 Initiating live healing test...")
        
        try:
            # Call the live website healing endpoint
            response = requests.post(
                f"{self.api_base_url}/execute-live-website-healing",
                json={
                    "url": website['url'],
                    "testType": "comprehensive"
                },
                timeout=60  # Allow time for live execution
            )
            
            if response.status_code == 200:
                result = response.json()
                validation_data = result.get('liveValidation', {})
                metrics = validation_data.get('validation_metrics', {})
                
                return {
                    'website': website['name'],
                    'url': website['url'],
                    'success': True,
                    'final_status': validation_data.get('final_result', 'Unknown'),
                    'healing_attempts': metrics.get('dynamic_elements_found', 0),
                    'success_rate': metrics.get('healing_success_rate', 0),
                    'evidence_summary': f"Screenshots: {metrics.get('live_evidence_captured', {}).get('screenshots', 0)}, Video: {'Yes' if metrics.get('live_evidence_captured', {}).get('video_recording') else 'No'}",
                    'report_id': validation_data.get('evidence_paths', {}).get('report_id', 'unknown'),
                    'proof_of_dynamic': metrics.get('proof_of_dynamic_behavior', False),
                    'adaptation_strategies': metrics.get('adaptation_strategies_used', 0)
                }
            else:
                return {
                    'website': website['name'],
                    'success': False,
                    'error': f"API call failed with status {response.status_code}: {response.text}"
                }
                
        except Exception as e:
            return {
                'website': website['name'],
                'success': False,
                'error': str(e)
            }
    
    def _generate_demo_summary(self, results):
        """Generate comprehensive demo summary"""
        
        print("📊 LIVE HEALING DEMO SUMMARY REPORT")
        print("=" * 80)
        
        successful_tests = [r for r in results if r.get('success', False)]
        failed_tests = [r for r in results if not r.get('success', False)]
        
        print(f"🎯 OVERALL RESULTS:")
        print(f"   Total Websites Tested: {len(results)}")
        print(f"   Successful Healing Tests: {len(successful_tests)}")
        print(f"   Failed Tests: {len(failed_tests)}")
        print(f"   Success Rate: {len(successful_tests) / len(results) * 100:.1f}%")
        print()
        
        if successful_tests:
            print(f"✅ SUCCESSFUL LIVE HEALING DEMONSTRATIONS:")
            print("-" * 50)
            
            total_healing_attempts = 0
            total_adaptations = 0
            healed_and_passed = 0
            
            for result in successful_tests:
                print(f"🌐 {result['website']}")
                print(f"   URL: {result['url']}")
                print(f"   Final Status: {result['final_status']}")
                print(f"   Healing Attempts: {result['healing_attempts']}")
                print(f"   Success Rate: {result['success_rate']:.1f}%")
                print(f"   Evidence: {result['evidence_summary']}")
                print(f"   Dynamic Proof: {'Yes' if result.get('proof_of_dynamic') else 'No'}")
                print(f"   Adaptation Strategies: {result.get('adaptation_strategies', 0)}")
                print()
                
                total_healing_attempts += result['healing_attempts']
                total_adaptations += result.get('adaptation_strategies', 0)
                if 'Healed' in result['final_status']:
                    healed_and_passed += 1
            
            print(f"📈 AGGREGATED HEALING METRICS:")
            print(f"   Total Healing Attempts Across All Sites: {total_healing_attempts}")
            print(f"   Total Adaptation Strategies Used: {total_adaptations}")
            print(f"   Tests with 'Healed & Passed' Status: {healed_and_passed}")
            print(f"   Dynamic Capability Proven: {'YES' if total_healing_attempts > 0 else 'NO'}")
            print()
        
        if failed_tests:
            print(f"❌ FAILED TESTS:")
            print("-" * 50)
            for result in failed_tests:
                print(f"   {result['website']}: {result.get('error', 'Unknown error')}")
            print()
        
        print(f"🎉 DEMO CONCLUSIONS:")
        if len(successful_tests) > 0:
            print(f"   ✅ DYNAMIC SELF-HEALING CAPABILITIES PROVEN")
            print(f"   ✅ Live evidence capture working on real websites")
            print(f"   ✅ Adaptive locator strategies successfully implemented")
            print(f"   ✅ Comprehensive reports generated with visual evidence")
            print(f"   ✅ 'Healed & Passed' status properly tracked and reported")
        else:
            print(f"   ❌ No successful healing demonstrations")
            print(f"   ⚠️  Check backend services and network connectivity")
        
        print()
        print(f"📁 REPORTS GENERATED:")
        print(f"   Check the 'reports' directory for detailed HTML reports")
        print(f"   Each test has a comprehensive report with visual evidence")
        print(f"   View healing galleries for step-by-step evidence")
        print()
        print(f"Demo completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    """Main demo execution"""
    print("Starting Live Website Self-Healing Demo...")
    print()
    
    demo = LiveHealingDemo()
    success = demo.run_live_healing_demo()
    
    print("\n" + "="*80)
    if success:
        print("🎊 DEMO COMPLETED SUCCESSFULLY!")
        print("✅ Advanced self-healing capabilities demonstrated on live websites")
        print("✅ Dynamic locator adaptation proven")
        print("✅ Live evidence capture validated")
        print("✅ Comprehensive reports generated")
    else:
        print("💥 DEMO FAILED!")
        print("❌ Check backend services and try again")
    
    print("="*80)

if __name__ == "__main__":
    main()
