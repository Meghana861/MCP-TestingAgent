from typing import Dict, List, Any
from datetime import datetime
import json

class DynamicReportGenerator:
    """Generates dynamic QA Detailed and Business Summary reports based on actual website analysis"""
    
    def __init__(self):
        pass
    
    def generate_qa_detailed_report(self, analysis: Dict[str, Any], test_results: List[Dict]) -> str:
        """Generate detailed QA report based on actual website analysis and test results"""
        
        domain = analysis['domain']
        title = analysis['title']
        website_type = analysis['website_type']
        features = analysis['features']
        business_category = analysis['business_category']
        
        # Calculate test statistics
        total_tests = len(test_results)
        passed_tests = sum(1 for result in test_results if result.get('status') == 'passed')
        failed_tests = sum(1 for result in test_results if result.get('status') == 'failed')
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Group tests by category
        categories = {}
        for result in test_results:
            category = result.get('category', 'other')
            if category not in categories:
                categories[category] = {'passed': 0, 'failed': 0, 'total': 0}
            categories[category]['total'] += 1
            if result.get('status') == 'passed':
                categories[category]['passed'] += 1
            elif result.get('status') == 'failed':
                categories[category]['failed'] += 1
        
        report = f"""
=== QA DETAILED REPORT ===
Website: {title}
Domain: {domain}
Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

WEBSITE ANALYSIS SUMMARY:
• Website Type: {website_type.replace('_', ' ').title()}
• Business Category: {business_category.title()}
• Features Detected: {', '.join(features) if features else 'Basic functionality'}
• Content Analysis: Completed comprehensive analysis of {analysis.get('content_length', 0)} characters

TEST EXECUTION RESULTS:
• Total Tests Executed: {total_tests}
• Tests Passed: {passed_tests} ({success_rate:.1f}%)
• Tests Failed: {failed_tests} ({(100-success_rate):.1f}%)
• Overall Success Rate: {success_rate:.1f}%

DETAILED CATEGORY BREAKDOWN:
"""
        
        for category, stats in categories.items():
            success_rate_cat = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            report += f"""
{category.upper()} TESTING:
  ✓ Tests Passed: {stats['passed']}/{stats['total']} ({success_rate_cat:.1f}%)
  ✗ Tests Failed: {stats['failed']}/{stats['total']} ({(100-success_rate_cat):.1f}%)
  → Category Status: {'PASS' if success_rate_cat >= 80 else 'NEEDS ATTENTION' if success_rate_cat >= 60 else 'FAIL'}
"""
        
        # Add feature-specific analysis
        report += f"""
FEATURE-SPECIFIC ANALYSIS:
"""
        
        for feature in features:
            feature_tests = [r for r in test_results if feature.lower() in r.get('title', '').lower()]
            if feature_tests:
                feature_passed = sum(1 for t in feature_tests if t.get('status') == 'passed')
                feature_total = len(feature_tests)
                feature_rate = (feature_passed / feature_total * 100) if feature_total > 0 else 0
                
                report += f"""
{feature.upper().replace('_', ' ')} FEATURE:
  • Tests Executed: {feature_total}
  • Success Rate: {feature_rate:.1f}%
  • Status: {'✓ FUNCTIONAL' if feature_rate >= 80 else '⚠ ISSUES DETECTED' if feature_rate >= 50 else '✗ CRITICAL ISSUES'}
"""
        
        # Add critical issues section
        failed_test_details = [r for r in test_results if r.get('status') == 'failed']
        if failed_test_details:
            report += f"""
CRITICAL ISSUES IDENTIFIED:
"""
            for i, failed_test in enumerate(failed_test_details[:5], 1):
                report += f"""
{i}. {failed_test.get('title', 'Unknown Test')}
   Issue: {failed_test.get('error_message', 'Test execution failed')}
   Priority: {failed_test.get('priority', 'Medium')}
   Impact: Direct impact on {domain} user experience
"""
        
        # Add recommendations
        report += f"""
QA RECOMMENDATIONS:

IMMEDIATE ACTIONS REQUIRED:
"""
        if success_rate < 70:
            report += f"• CRITICAL: Overall success rate ({success_rate:.1f}%) is below acceptable threshold\n"
            report += f"• URGENT: Address failed tests in {', '.join([cat for cat, stats in categories.items() if (stats['passed']/stats['total']*100) < 60])}\n"
        
        if failed_test_details:
            report += f"• HIGH PRIORITY: Fix {len(failed_test_details)} failing test cases\n"
        
        report += f"""
• TESTING COVERAGE: Verify all {len(features)} detected features are thoroughly tested
• PERFORMANCE: Monitor {domain} response times and user experience
• COMPATIBILITY: Ensure cross-browser compatibility for {website_type} platform

LONG-TERM IMPROVEMENTS:
• Implement automated regression testing for {domain}
• Set up continuous monitoring for critical user flows
• Establish performance benchmarks for {business_category} industry standards
• Create user acceptance testing scenarios based on {website_type} best practices

COMPLIANCE & SECURITY:
• Verify {domain} meets industry standards for {business_category}
• Ensure secure implementation of {', '.join([f for f in features if 'auth' in f or 'payment' in f])}
• Test accessibility compliance for inclusive user experience

=== END QA DETAILED REPORT ===
"""
        
        return report
    
    def generate_business_summary_report(self, analysis: Dict[str, Any], test_results: List[Dict]) -> str:
        """Generate business summary report focused on business impact"""
        
        domain = analysis['domain']
        title = analysis['title']
        website_type = analysis['website_type']
        features = analysis['features']
        business_category = analysis['business_category']
        
        # Calculate business metrics
        total_tests = len(test_results)
        passed_tests = sum(1 for result in test_results if result.get('status') == 'passed')
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Identify business-critical features
        critical_features = []
        if 'authentication' in features:
            critical_features.append('User Authentication')
        if 'ecommerce' in features:
            critical_features.append('E-commerce Functionality')
        if 'payment' in features:
            critical_features.append('Payment Processing')
        if 'api' in features:
            critical_features.append('API Integration')
        if 'database' in features:
            critical_features.append('Data Management')
        
        # Calculate business impact
        high_priority_failures = len([r for r in test_results if r.get('status') == 'failed' and r.get('priority') == 'High'])
        
        report = f"""
=== BUSINESS SUMMARY REPORT ===
Executive Summary for: {title}
Domain: {domain}
Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

BUSINESS OVERVIEW:
Platform Type: {website_type.replace('_', ' ').title()}
Industry Sector: {business_category.title()}
Core Business Functions: {len(features)} key features identified

QUALITY ASSURANCE RESULTS:
Overall Platform Health: {success_rate:.1f}% PASS RATE
Total Validations: {total_tests} comprehensive tests
Critical Issues: {high_priority_failures} high-priority failures detected

BUSINESS IMPACT ASSESSMENT:
"""
        
        if success_rate >= 90:
            impact_status = "EXCELLENT"
            impact_description = f"{domain} is performing at enterprise-level standards with minimal business risk."
        elif success_rate >= 80:
            impact_status = "GOOD"
            impact_description = f"{domain} is performing well with minor issues that should be addressed."
        elif success_rate >= 70:
            impact_status = "MODERATE RISK"
            impact_description = f"{domain} has performance issues that may impact user experience and business objectives."
        elif success_rate >= 50:
            impact_status = "HIGH RISK"
            impact_description = f"{domain} has significant issues that pose serious business risks."
        else:
            impact_status = "CRITICAL RISK"
            impact_description = f"{domain} has critical failures that require immediate business attention."
        
        report += f"""
Business Risk Level: {impact_status}
Impact Assessment: {impact_description}

KEY BUSINESS METRICS:
"""
        
        # Feature-specific business impact
        for feature in critical_features:
            feature_key = feature.lower().replace(' ', '_')
            feature_tests = [r for r in test_results if feature_key in r.get('title', '').lower()]
            if feature_tests:
                feature_passed = sum(1 for t in feature_tests if t.get('status') == 'passed')
                feature_total = len(feature_tests)
                feature_rate = (feature_passed / feature_total * 100) if feature_total > 0 else 0
                
                if feature_rate >= 90:
                    business_impact = "✓ FULLY OPERATIONAL - No business impact"
                elif feature_rate >= 70:
                    business_impact = "⚠ MINOR ISSUES - Low business impact"
                else:
                    business_impact = "✗ CRITICAL ISSUES - High business impact"
                
                report += f"""
{feature}: {feature_rate:.1f}% functional
Business Impact: {business_impact}
"""
        
        # User experience impact
        ui_tests = [r for r in test_results if r.get('category') == 'ui']
        ui_success = (sum(1 for t in ui_tests if t.get('status') == 'passed') / len(ui_tests) * 100) if ui_tests else 100
        
        report += f"""
USER EXPERIENCE QUALITY: {ui_success:.1f}% satisfaction level
Customer Impact: {'Excellent user experience' if ui_success >= 90 else 'Good user experience' if ui_success >= 80 else 'User experience issues detected' if ui_success >= 60 else 'Poor user experience - immediate attention required'}

COMPETITIVE ANALYSIS:
Platform Performance: {'Above industry average' if success_rate >= 85 else 'Meeting industry standards' if success_rate >= 75 else 'Below industry standards'}
Market Position: {domain} demonstrates {'strong' if success_rate >= 85 else 'adequate' if success_rate >= 75 else 'weak'} technical execution for {business_category} sector
"""
        
        # Business recommendations
        report += f"""
EXECUTIVE RECOMMENDATIONS:

IMMEDIATE BUSINESS ACTIONS:
"""
        
        if high_priority_failures > 0:
            report += f"• URGENT: Address {high_priority_failures} critical system failures affecting customer experience\n"
        
        if success_rate < 80:
            report += f"• PRIORITY: Improve platform reliability from {success_rate:.1f}% to industry standard 85%+\n"
        
        report += f"• INVESTMENT: Allocate resources to enhance {len([f for f in features if f in ['authentication', 'ecommerce', 'payment']])} business-critical features\n"
        
        if website_type == 'ecommerce':
            report += f"• REVENUE IMPACT: Platform issues may directly affect sales conversion rates\n"
        elif website_type == 'saas_platform':
            report += f"• CUSTOMER RETENTION: Platform reliability directly impacts subscription renewals\n"
        
        report += f"""
STRATEGIC OPPORTUNITIES:
• GROWTH: Leverage {len(features)} functional features for competitive advantage
• OPTIMIZATION: Focus on {business_category} industry-specific enhancements
• EXPANSION: Platform stability supports business scaling initiatives

RISK MITIGATION:
• MONITORING: Implement continuous quality monitoring for {domain}
• COMPLIANCE: Ensure adherence to {business_category} industry standards
• CUSTOMER EXPERIENCE: Maintain high availability for revenue-generating features

INVESTMENT RECOMMENDATIONS:
• Quality Assurance: {'Maintain current investment' if success_rate >= 90 else 'Increase QA investment by 25%' if success_rate >= 70 else 'Significantly increase QA investment'}
• Technical Debt: {'Low technical debt' if success_rate >= 85 else 'Moderate technical debt to address' if success_rate >= 70 else 'High technical debt requiring immediate attention'}
• Resource Allocation: Focus on {', '.join(critical_features[:3])} as business priorities

=== END BUSINESS SUMMARY REPORT ===
"""
        
        return report
    
    def generate_combined_reports(self, analysis: Dict[str, Any], test_results: List[Dict]) -> Dict[str, str]:
        """Generate both QA and Business reports"""
        return {
            'qa_detailed': self.generate_qa_detailed_report(analysis, test_results),
            'business_summary': self.generate_business_summary_report(analysis, test_results)
        }
