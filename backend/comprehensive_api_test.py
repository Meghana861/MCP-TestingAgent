#!/usr/bin/env python3
"""
Comprehensive API Test - Verify Live Website Testing
Tests all endpoints with real websites to verify dynamic behavior
"""

import requests
import json
import time
from datetime import datetime

class ComprehensiveAPITester:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.test_results = []
        
    def run_all_tests(self):
        print("🚀 Starting Comprehensive API Tests")
        print("="*60)
        
        # Test websites
        test_websites = [
            "https://example.com",
            "https://github.com", 
            "https://amazon.com"
        ]
        
        for website in test_websites:
            print(f"\n🌐 Testing with: {website}")
            self.test_website_analysis(website)
            self.test_dynamic_healing_execution(website)
            time.sleep(2)  # Prevent rate limiting
        
        self.test_endpoints()
        self.generate_report()
    
    def test_website_analysis(self, url):
        """Test website analysis endpoint"""
        print(f"\n📊 Testing Website Analysis for: {url}")
        
        try:
            # Test improved comprehensive analysis
            response = requests.post(f"{self.base_url}/analyze-website-comprehensive", 
                                   json={"url": url}, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                test_cases = data.get('testCases', [])
                script_results = data.get('scriptResults', {})
                
                print(f"✅ Analysis successful: {len(test_cases)} test cases generated")
                print(f"📁 Scripts generated: {script_results.get('generated_scripts_count', 0)}")
                
                # Check for dynamic indicators
                dynamic_count = 0
                for tc in test_cases[:3]:
                    if tc.get('priority') == 'Dynamic':
                        dynamic_count += 1
                
                print(f"🎯 Dynamic test cases: {dynamic_count}/{min(3, len(test_cases))}")
                
                self.test_results.append({
                    'test': 'website_analysis',
                    'url': url,
                    'status': 'success',
                    'test_cases_count': len(test_cases),
                    'dynamic_count': dynamic_count,
                    'scripts_generated': script_results.get('generated_scripts_count', 0)
                })
                
            else:
                print(f"❌ Analysis failed: {response.status_code}")
                self.test_results.append({
                    'test': 'website_analysis',
                    'url': url,
                    'status': 'failed',
                    'error': f"HTTP {response.status_code}"
                })
                
        except Exception as e:
            print(f"❌ Analysis error: {e}")
            self.test_results.append({
                'test': 'website_analysis',
                'url': url,
                'status': 'error',
                'error': str(e)
            })
    
    def test_dynamic_healing_execution(self, url):
        """Test dynamic healing execution endpoint"""
        print(f"\n🔧 Testing Dynamic Healing Execution for: {url}")
        
        try:
            # First get test cases
            response = requests.post(f"{self.base_url}/analyze-website-comprehensive", 
                                   json={"url": url}, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                test_cases = data.get('testCases', [])[:2]  # Use first 2 test cases
                
                if test_cases:
                    # Execute with real dynamic healing
                    execute_response = requests.post(f"{self.base_url}/execute-real-dynamic-healing",
                                                   json={"testCases": test_cases}, timeout=60)
                    
                    if execute_response.status_code == 200:
                        exec_data = execute_response.json()
                        healing_applied = exec_data.get('healing_applied', False)
                        results = exec_data.get('results', [])
                        
                        print(f"✅ Execution successful: {len(results)} results")
                        print(f"🔧 Healing applied: {healing_applied}")
                        
                        self.test_results.append({
                            'test': 'dynamic_healing_execution',
                            'url': url,
                            'status': 'success',
                            'results_count': len(results),
                            'healing_applied': healing_applied
                        })
                    else:
                        print(f"❌ Execution failed: {execute_response.status_code}")
                        self.test_results.append({
                            'test': 'dynamic_healing_execution',
                            'url': url,
                            'status': 'failed',
                            'error': f"HTTP {execute_response.status_code}"
                        })
                else:
                    print("⚠️ No test cases to execute")
                    
        except Exception as e:
            print(f"❌ Execution error: {e}")
            self.test_results.append({
                'test': 'dynamic_healing_execution',
                'url': url,
                'status': 'error',
                'error': str(e)
            })
    
    def test_endpoints(self):
        """Test other endpoints"""
        print(f"\n🔌 Testing Other Endpoints")
        
        # Test health endpoint
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                print("✅ Health endpoint working")
                self.test_results.append({
                    'test': 'health_endpoint',
                    'status': 'success'
                })
            else:
                print(f"❌ Health endpoint failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Health endpoint error: {e}")
        
        # Test frontend logs endpoint
        try:
            response = requests.get(f"{self.base_url}/frontend-logs", timeout=10)
            if response.status_code == 200:
                logs = response.json().get('logs', [])
                print(f"✅ Frontend logs endpoint working ({len(logs)} logs)")
                self.test_results.append({
                    'test': 'frontend_logs',
                    'status': 'success',
                    'logs_count': len(logs)
                })
            else:
                print(f"❌ Frontend logs failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Frontend logs error: {e}")
        
        # Test live test cases endpoint
        try:
            response = requests.get(f"{self.base_url}/live-test-cases", timeout=10)
            if response.status_code == 200:
                print("✅ Live test cases endpoint working")
                self.test_results.append({
                    'test': 'live_test_cases',
                    'status': 'success'
                })
            else:
                print(f"❌ Live test cases failed: {response.status_code}")
        except Exception as e:
            print(f"❌ Live test cases error: {e}")
    
    def generate_report(self):
        """Generate comprehensive test report"""
        print(f"\n📋 Test Results Summary")
        print("="*60)
        
        total_tests = len(self.test_results)
        successful_tests = len([r for r in self.test_results if r.get('status') == 'success'])
        failed_tests = len([r for r in self.test_results if r.get('status') in ['failed', 'error']])
        
        print(f"📊 Overall Results:")
        print(f"   • Total tests: {total_tests}")
        print(f"   • Successful: {successful_tests}")
        print(f"   • Failed: {failed_tests}")
        print(f"   • Success rate: {(successful_tests/total_tests*100):.1f}%" if total_tests > 0 else "   • Success rate: 0%")
        
        # Detailed results by category
        analysis_tests = [r for r in self.test_results if r.get('test') == 'website_analysis']
        execution_tests = [r for r in self.test_results if r.get('test') == 'dynamic_healing_execution']
        
        if analysis_tests:
            successful_analysis = len([r for r in analysis_tests if r.get('status') == 'success'])
            total_test_cases = sum(r.get('test_cases_count', 0) for r in analysis_tests if r.get('status') == 'success')
            total_scripts = sum(r.get('scripts_generated', 0) for r in analysis_tests if r.get('status') == 'success')
            
            print(f"\n🌐 Website Analysis Results:")
            print(f"   • Analysis success rate: {(successful_analysis/len(analysis_tests)*100):.1f}%")
            print(f"   • Total test cases generated: {total_test_cases}")
            print(f"   • Total scripts generated: {total_scripts}")
        
        if execution_tests:
            successful_execution = len([r for r in execution_tests if r.get('status') == 'success'])
            healing_applied_count = len([r for r in execution_tests if r.get('healing_applied', False)])
            
            print(f"\n🔧 Dynamic Healing Execution Results:")
            print(f"   • Execution success rate: {(successful_execution/len(execution_tests)*100):.1f}%")
            print(f"   • Tests with healing applied: {healing_applied_count}")
        
        # Save detailed report
        report_filename = f"api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w') as f:
            json.dump({
                'summary': {
                    'total_tests': total_tests,
                    'successful_tests': successful_tests,
                    'failed_tests': failed_tests,
                    'success_rate': (successful_tests/total_tests*100) if total_tests > 0 else 0
                },
                'detailed_results': self.test_results,
                'generated_at': datetime.now().isoformat()
            }, f, indent=2)
        
        print(f"\n💾 Detailed report saved: {report_filename}")
        
        # Key findings
        print(f"\n🔍 Key Findings:")
        if any(r.get('dynamic_count', 0) > 0 for r in analysis_tests):
            print("   ✅ Dynamic test case generation is working")
        else:
            print("   ⚠️ Dynamic test case generation needs verification")
            
        if any(r.get('healing_applied', False) for r in execution_tests):
            print("   ✅ Self-healing functionality is active")
        else:
            print("   ⚠️ Self-healing functionality needs verification")
            
        if any(r.get('scripts_generated', 0) > 0 for r in analysis_tests):
            print("   ✅ Test script generation is working")
        else:
            print("   ⚠️ Test script generation needs verification")

def main():
    tester = ComprehensiveAPITester()
    tester.run_all_tests()

if __name__ == "__main__":
    main()
