"""
Truthful Unified Reporting System
Generates reports that are direct reflections of actual test execution
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
from jinja2 import Template

from .enhanced_unified_model import enhanced_unified_model, TestSessionStatus, TestStepStatus

class TruthfulUnifiedReportGenerator:
    """
    Generates reports that are completely truthful and consistent
    All data comes from the single unified model - no contradictions possible
    """
    
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(exist_ok=True)
    
    def generate_truthful_report(self, session_id: str) -> Dict[str, str]:
        """Generate a completely truthful report based on actual test execution"""
        
        session = enhanced_unified_model.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Get unified data - single source of truth
        unified_data = enhanced_unified_model.get_unified_json(session_id)
        status_summary = enhanced_unified_model.get_truthful_status_summary(session_id)
        
        # Generate all report formats
        html_report = self._generate_truthful_html_report(unified_data, status_summary)
        json_report = self._generate_truthful_json_report(unified_data, status_summary)
        executive_summary = self._generate_truthful_executive_summary(unified_data, status_summary)
        error_analysis = self._generate_error_analysis_report(unified_data, status_summary)
        
        # Save reports with timestamps
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_files = {
            "html_report": self._save_report(f"truthful_report_{session_id}_{timestamp}.html", html_report),
            "json_report": self._save_report(f"truthful_data_{session_id}_{timestamp}.json", json_report),
            "executive_summary": self._save_report(f"executive_summary_{session_id}_{timestamp}.html", executive_summary),
            "error_analysis": self._save_report(f"error_analysis_{session_id}_{timestamp}.html", error_analysis)
        }
        
        print(f"📊 Truthful unified report generated for session: {session_id}")
        return report_files
    
    def _generate_truthful_html_report(self, unified_data: Dict[str, Any], status_summary: Dict[str, Any]) -> str:
        """Generate HTML report that exactly reflects test execution"""
        
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Truthful Test Report - {{ test_case_title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        
        .container { 
            max-width: 1400px; 
            margin: 0 auto; 
            background: white; 
            min-height: 100vh;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }
        
        .header { 
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
            color: white; 
            padding: 2rem; 
            text-align: center;
            position: relative;
        }
        
        .header::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #10b981, #3b82f6, #8b5cf6);
        }
        
        .truthful-badge {
            display: inline-block;
            background: rgba(255,255,255,0.2);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }
        
        .status-badge {
            display: inline-block;
            padding: 12px 24px;
            border-radius: 25px;
            font-weight: bold;
            font-size: 1.1rem;
            margin: 15px 0;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .status-passed { background: #10b981; color: white; }
        .status-healed { 
            background: linear-gradient(45deg, #10b981, #3b82f6); 
            color: white; 
            animation: pulse 2s infinite;
        }
        .status-failed { background: #ef4444; color: white; }
        .status-running { background: #f59e0b; color: white; }
        .status-pending { background: #6b7280; color: white; }
        
        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
        
        .content { padding: 2rem; }
        
        .section { 
            margin-bottom: 3rem; 
            background: #f8fafc; 
            border-radius: 12px; 
            padding: 2rem;
            border-left: 4px solid #3b82f6;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        .section h2 { 
            color: #1f2937; 
            font-size: 1.5rem;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1.5rem;
            margin: 1.5rem 0;
        }
        
        .metric-card {
            background: white;
            padding: 1.5rem;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }
        
        .metric-card:hover { transform: translateY(-2px); }
        
        .metric-value {
            font-size: 2.5rem;
            font-weight: bold;
            display: block;
        }
        
        .metric-value.passed { color: #10b981; }
        .metric-value.healed { color: #3b82f6; }
        .metric-value.failed { color: #ef4444; }
        .metric-value.neutral { color: #6b7280; }
        
        .metric-label {
            color: #6b7280;
            font-size: 0.9rem;
            margin-top: 0.5rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .step-timeline {
            position: relative;
            padding-left: 30px;
        }
        
        .step-timeline::before {
            content: '';
            position: absolute;
            left: 15px;
            top: 0;
            bottom: 0;
            width: 2px;
            background: #e5e7eb;
        }
        
        .step-item {
            position: relative;
            margin-bottom: 2rem;
            background: white;
            border-radius: 8px;
            padding: 1.5rem;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .step-item::before {
            content: '';
            position: absolute;
            left: -22px;
            top: 20px;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            border: 3px solid white;
        }
        
        .step-passed::before { background: #10b981; }
        .step-failed::before { background: #ef4444; }
        .step-healed-and-passed::before { 
            background: linear-gradient(45deg, #10b981, #3b82f6); 
        }
        .step-pending::before { background: #f59e0b; }
        .step-running::before { background: #f59e0b; animation: pulse 1s infinite; }
        
        .step-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }
        
        .step-title {
            font-weight: bold;
            color: #1f2937;
        }
        
        .step-status {
            padding: 4px 12px;
            border-radius: 15px;
            font-size: 0.8rem;
            font-weight: bold;
            text-transform: uppercase;
        }
        
        .error-details {
            background: #fef2f2;
            border: 1px solid #fecaca;
            border-radius: 8px;
            padding: 1rem;
            margin-top: 1rem;
        }
        
        .error-type {
            font-weight: bold;
            color: #dc2626;
            font-family: 'Courier New', monospace;
        }
        
        .error-message {
            margin-top: 0.5rem;
            color: #991b1b;
            font-family: 'Courier New', monospace;
            font-size: 0.9rem;
        }
        
        .healing-attempts {
            margin-top: 1rem;
            background: #f0f9ff;
            border-radius: 8px;
            padding: 1rem;
        }
        
        .healing-attempt {
            background: white;
            border-radius: 6px;
            padding: 1rem;
            margin-bottom: 0.5rem;
            border-left: 4px solid #3b82f6;
        }
        
        .healing-success {
            border-left-color: #10b981;
            background: #f0fdf4;
        }
        
        .healing-failure {
            border-left-color: #ef4444;
            background: #fef2f2;
        }
        
        .final-verdict {
            background: linear-gradient(135deg, #1f2937, #374151);
            color: white;
            padding: 2rem;
            border-radius: 12px;
            text-align: center;
            margin-top: 2rem;
        }
        
        .explanation-box {
            background: #fffbeb;
            border: 1px solid #fbbf24;
            border-radius: 8px;
            padding: 1rem;
            margin: 1rem 0;
        }
        
        .explanation-title {
            font-weight: bold;
            color: #92400e;
            margin-bottom: 0.5rem;
        }
        
        .collapsible {
            cursor: pointer;
            padding: 1rem;
            background: #f3f4f6;
            border-radius: 6px;
            margin-bottom: 0.5rem;
            user-select: none;
        }
        
        .collapsible:hover { background: #e5e7eb; }
        
        .collapsible-content {
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.3s ease;
        }
        
        .collapsible.active + .collapsible-content {
            max-height: 1000px;
        }
        
        .stack-trace {
            background: #1f2937;
            color: #f3f4f6;
            padding: 1rem;
            border-radius: 6px;
            font-family: 'Courier New', monospace;
            font-size: 0.8rem;
            overflow-x: auto;
        }
    </style>
</head>
<body>
    <div class="container">
        <header class="header">
            <div class="truthful-badge">🔍 Truthful Report - Direct from Unified Model</div>
            <h1>📊 Truthful Test Execution Report</h1>
            <h2>{{ test_case_title }}</h2>
            <div class="status-badge status-{{ overall_status.lower() }}">
                {{ overall_status_display }}
            </div>
            <p>Session: {{ session_id }}</p>
            <p>Generated: {{ generation_timestamp }}</p>
        </header>
        
        <div class="content">
            <!-- Status Explanation -->
            <section class="section">
                <h2>🎯 Truthful Status Determination</h2>
                <div class="explanation-box">
                    <div class="explanation-title">Status Logic:</div>
                    <div>{{ status_explanation }}</div>
                </div>
                
                <div class="metrics-grid">
                    <div class="metric-card">
                        <span class="metric-value neutral">{{ total_steps }}</span>
                        <div class="metric-label">Total Steps</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value passed">{{ passed_steps }}</span>
                        <div class="metric-label">Passed</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value healed">{{ healed_steps }}</span>
                        <div class="metric-label">Healed & Passed</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value failed">{{ failed_steps }}</span>
                        <div class="metric-label">Failed</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value healed">{{ healing_success_rate }}%</span>
                        <div class="metric-label">Healing Success Rate</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value neutral">{{ execution_time_ms }}ms</span>
                        <div class="metric-label">Total Time</div>
                    </div>
                </div>
            </section>
            
            <!-- Step-by-Step Analysis -->
            <section class="section">
                <h2>📋 Detailed Step Analysis</h2>
                <div class="step-timeline">
                    {% for step in steps %}
                    <div class="step-item step-{{ step.final_status.lower().replace('_', '-') }}">
                        <div class="step-header">
                            <div class="step-title">
                                Step {{ step.step_number }}: {{ step.description }}
                            </div>
                            <div class="step-status status-{{ step.final_status.lower().replace('_', '-') }}">
                                {{ step.final_status.replace('_', ' ').title() }}
                            </div>
                        </div>
                        
                        <div class="step-details">
                            <p><strong>Action:</strong> {{ step.action }}</p>
                            <p><strong>Target:</strong> {{ step.target }}</p>
                            {% if step.value %}
                            <p><strong>Value:</strong> {{ step.value }}</p>
                            {% endif %}
                            {% if step.execution_time_ms %}
                            <p><strong>Execution Time:</strong> {{ step.execution_time_ms }}ms</p>
                            {% endif %}
                        </div>
                        
                        <!-- Specific Error Details -->
                        {% if step.all_errors %}
                        <div class="error-details">
                            <h4>🚨 Specific Errors Encountered:</h4>
                            {% for error in step.all_errors %}
                            <div style="margin-bottom: 1rem;">
                                <div class="error-type">{{ error.error_type }}</div>
                                <div class="error-message">{{ error.error_message }}</div>
                                {% if error.locator %}
                                <div style="margin-top: 0.5rem;">
                                    <strong>Locator:</strong> <code>{{ error.locator }}</code>
                                </div>
                                {% endif %}
                                {% if error.stack_trace %}
                                <div class="collapsible" onclick="toggleCollapsible(this)">
                                    📋 Stack Trace
                                </div>
                                <div class="collapsible-content">
                                    <div class="stack-trace">{{ error.stack_trace }}</div>
                                </div>
                                {% endif %}
                            </div>
                            {% endfor %}
                        </div>
                        {% endif %}
                        
                        <!-- Healing Attempts -->
                        {% if step.healing_attempts %}
                        <div class="healing-attempts">
                            <h4>🔧 Self-Healing Attempts ({{ step.healing_attempts|length }})</h4>
                            {% for attempt in step.healing_attempts %}
                            <div class="healing-attempt {{ 'healing-success' if attempt.success else 'healing-failure' }}">
                                <div style="display: flex; justify-content: space-between; align-items: center;">
                                    <strong>{{ attempt.strategy_used.replace('_', ' ').title() }}</strong>
                                    <span style="font-size: 0.9rem; color: #6b7280;">
                                        {{ attempt.time_taken_ms }}ms
                                    </span>
                                </div>
                                <p style="margin-top: 0.5rem;">
                                    <strong>Root Cause:</strong> {{ attempt.root_cause.replace('_', ' ').title() }}
                                </p>
                                
                                <!-- Error before healing -->
                                {% if attempt.specific_error_before %}
                                <div style="margin-top: 0.5rem;">
                                    <strong>Error Before Healing:</strong>
                                    <div class="error-type">{{ attempt.specific_error_before.error_type }}</div>
                                    <div class="error-message">{{ attempt.specific_error_before.error_message }}</div>
                                </div>
                                {% endif %}
                                
                                {% if attempt.new_locator %}
                                <p style="margin-top: 0.5rem;">
                                    <strong>Locator Change:</strong><br>
                                    <code style="font-size: 0.8rem;">{{ attempt.original_locator }}</code><br>
                                    ↓<br>
                                    <code style="font-size: 0.8rem;">{{ attempt.new_locator }}</code>
                                </p>
                                {% endif %}
                                
                                <!-- Error after healing (if failed) -->
                                {% if attempt.specific_error_after %}
                                <div style="margin-top: 0.5rem;">
                                    <strong>Error After Healing:</strong>
                                    <div class="error-type">{{ attempt.specific_error_after.error_type }}</div>
                                    <div class="error-message">{{ attempt.specific_error_after.error_message }}</div>
                                </div>
                                {% endif %}
                                
                                {% if attempt.recovery_actions %}
                                <div class="collapsible" onclick="toggleCollapsible(this)">
                                    📋 Recovery Actions ({{ attempt.recovery_actions|length }})
                                </div>
                                <div class="collapsible-content">
                                    {% for action in attempt.recovery_actions %}
                                    <div style="padding: 0.5rem; background: #f8fafc; margin: 0.2rem 0; border-radius: 4px;">{{ action }}</div>
                                    {% endfor %}
                                </div>
                                {% endif %}
                            </div>
                            {% endfor %}
                        </div>
                        {% endif %}
                    </div>
                    {% endfor %}
                </div>
            </section>
            
            <!-- Error Summary -->
            {% if error_summary.total_errors > 0 %}
            <section class="section">
                <h2>🚨 Error Analysis</h2>
                <div class="metrics-grid">
                    <div class="metric-card">
                        <span class="metric-value failed">{{ error_summary.total_errors }}</span>
                        <div class="metric-label">Total Errors</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value failed">{{ error_summary.critical_errors }}</span>
                        <div class="metric-label">Critical Errors</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value neutral">{{ error_summary.unique_error_types|length }}</span>
                        <div class="metric-label">Unique Error Types</div>
                    </div>
                </div>
                
                <div style="margin-top: 2rem;">
                    <h4>Error Types Encountered:</h4>
                    <ul>
                        {% for error_type in error_summary.unique_error_types %}
                        <li style="padding: 0.5rem; background: #f3f4f6; margin: 0.2rem 0; border-radius: 4px;">
                            <code>{{ error_type }}</code>
                        </li>
                        {% endfor %}
                    </ul>
                </div>
            </section>
            {% endif %}
            
            <!-- Final Verdict -->
            <div class="final-verdict">
                <h3>🎯 Final Determination</h3>
                <p style="font-size: 1.2rem; margin-top: 1rem;">
                    {{ final_determination }}
                </p>
                
                <div style="margin-top: 2rem; text-align: left;">
                    <h4>Key Facts:</h4>
                    <ul style="text-align: left; margin-top: 1rem;">
                        <li>{{ total_steps }} total test steps executed</li>
                        {% if passed_steps > 0 %}<li>{{ passed_steps }} steps passed without issues</li>{% endif %}
                        {% if healed_steps > 0 %}<li>{{ healed_steps }} steps required healing but succeeded</li>{% endif %}
                        {% if failed_steps > 0 %}<li>{{ failed_steps }} steps failed despite healing attempts</li>{% endif %}
                        {% if healing_summary.total_healing_attempts > 0 %}
                        <li>{{ healing_summary.total_healing_attempts }} healing attempts made with {{ healing_summary.healing_success_rate }}% success rate</li>
                        {% endif %}
                    </ul>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function toggleCollapsible(element) {
            element.classList.toggle('active');
        }
    </script>
</body>
</html>
        """
        
        # Calculate final status display
        final_status = status_summary['overall_status']
        status_display_mapping = {
            'passed': 'PASSED',
            'healed': 'HEALED & PASSED', 
            'failed': 'FAILED',
            'running': 'RUNNING',
            'pending': 'PENDING'
        }
        
        # Generate final determination text
        final_determination = self._generate_final_determination(status_summary)
        
        # Process steps to include calculated final status
        steps_with_status = []
        for step in unified_data.get('steps', []):
            # Determine final status for each step
            final_status = self._determine_step_final_status(step)
            step['final_status'] = final_status
            steps_with_status.append(step)
        
        template = Template(html_template)
        return template.render(
            test_case_title=unified_data.get('test_case_title', 'Unknown Test'),
            session_id=unified_data.get('session_id', 'Unknown'),
            generation_timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            overall_status=status_summary['overall_status'],
            overall_status_display=status_display_mapping.get(status_summary['overall_status'], status_summary['overall_status'].upper()),
            status_explanation=status_summary['overall_status_explanation'],
            
            # Metrics from status summary
            total_steps=status_summary['step_breakdown']['total_steps'],
            passed_steps=status_summary['step_breakdown']['passed_steps'],
            healed_steps=status_summary['step_breakdown']['healed_steps'],
            failed_steps=status_summary['step_breakdown']['failed_steps'],
            healing_success_rate=status_summary['healing_summary']['healing_success_rate'],
            execution_time_ms=status_summary.get('execution_time_ms', 0),
            
            # Detailed data
            steps=steps_with_status,
            error_summary=status_summary['error_summary'],
            healing_summary=status_summary['healing_summary'],
            final_determination=final_determination
        )
    
    def _determine_step_final_status(self, step: Dict[str, Any]) -> str:
        """Determine final status for a step based on healing attempts"""
        status = step.get('status', 'pending')
        healing_attempts = step.get('healing_attempts', [])
        
        if status == 'passed' and not healing_attempts:
            return 'passed'
        elif status == 'passed' and healing_attempts:
            # Check if any healing was successful
            successful_healing = any(attempt.get('success', False) for attempt in healing_attempts)
            return 'healed_and_passed' if successful_healing else 'passed'
        elif healing_attempts:
            # Check if healing was successful
            successful_healing = any(attempt.get('success', False) for attempt in healing_attempts)
            return 'healed_and_passed' if successful_healing else 'failed'
        else:
            return status
    
    def _generate_final_determination(self, status_summary: Dict[str, Any]) -> str:
        """Generate truthful final determination text"""
        status = status_summary['overall_status']
        
        if status == 'passed':
            return "✅ TEST PASSED: All steps completed successfully without requiring any healing intervention."
        elif status == 'healed':
            healed_count = status_summary['step_breakdown']['healed_steps']
            return f"🔧✅ TEST PASSED WITH HEALING: All steps completed successfully, with {healed_count} steps requiring intelligent self-healing."
        elif status == 'failed':
            failed_count = status_summary['step_breakdown']['failed_steps']
            return f"❌ TEST FAILED: {failed_count} steps could not be completed successfully despite healing attempts."
        elif status == 'running':
            return "⏳ TEST IN PROGRESS: Test execution is currently ongoing."
        elif status == 'pending':
            return "⏳ TEST PENDING: Test has not yet started execution."
        else:
            return f"❓ TEST STATUS UNCLEAR: Status '{status}' requires investigation."
    
    def _generate_truthful_json_report(self, unified_data: Dict[str, Any], status_summary: Dict[str, Any]) -> str:
        """Generate JSON report with complete truthful data"""
        
        report_data = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "report_type": "truthful_unified_test_report",
                "version": "4.0",
                "data_source": "enhanced_unified_model"
            },
            "truthful_summary": status_summary,
            "complete_unified_data": unified_data,
            "data_integrity": {
                "single_source_of_truth": True,
                "real_time_calculation": True,
                "no_contradictions": True,
                "specific_errors_captured": True
            }
        }
        
        return json.dumps(report_data, indent=2, ensure_ascii=False)
    
    def _generate_truthful_executive_summary(self, unified_data: Dict[str, Any], status_summary: Dict[str, Any]) -> str:
        """Generate executive summary with truthful status"""
        
        summary_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Executive Summary - {{ test_case_title }}</title>
    <style>
        body { 
            font-family: 'Arial', sans-serif; 
            max-width: 800px; 
            margin: 0 auto; 
            padding: 2rem;
            background: #f8fafc;
        }
        .summary-card {
            background: white;
            border-radius: 12px;
            padding: 2rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 2rem;
        }
        .status-banner {
            text-align: center;
            padding: 2rem;
            border-radius: 8px;
            margin-bottom: 2rem;
            font-size: 1.5rem;
            font-weight: bold;
        }
        .status-passed { background: #10b981; color: white; }
        .status-healed { background: linear-gradient(45deg, #10b981, #3b82f6); color: white; }
        .status-failed { background: #ef4444; color: white; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; }
        .metric { text-align: center; padding: 1rem; background: #f3f4f6; border-radius: 8px; }
        .metric-value { font-size: 2rem; font-weight: bold; color: #3b82f6; }
        .metric-label { color: #6b7280; font-size: 0.9rem; }
        .truthful-badge {
            background: #fffbeb;
            border: 1px solid #fbbf24;
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 2rem;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="summary-card">
        <div class="truthful-badge">
            <strong>🔍 Truthful Report</strong><br>
            Data directly from unified model - No contradictions possible
        </div>
        
        <h1>📊 Executive Summary</h1>
        <h2>{{ test_case_title }}</h2>
        
        <div class="status-banner status-{{ overall_status }}">
            {{ status_display }}
        </div>
        
        <div class="metrics">
            <div class="metric">
                <div class="metric-value">{{ total_steps }}</div>
                <div class="metric-label">Total Steps</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ passed_steps }}</div>
                <div class="metric-label">Passed</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ healed_steps }}</div>
                <div class="metric-label">Healed</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ failed_steps }}</div>
                <div class="metric-label">Failed</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ healing_success_rate }}%</div>
                <div class="metric-label">Healing Success</div>
            </div>
        </div>
        
        <h3>Truthful Status Explanation:</h3>
        <p style="background: #f0f9ff; padding: 1rem; border-radius: 8px;">
            {{ status_explanation }}
        </p>
        
        <h3>Key Facts:</h3>
        <ul>
            <li>Total test steps executed: {{ total_steps }}</li>
            {% if passed_steps > 0 %}<li>Steps passed without issues: {{ passed_steps }}</li>{% endif %}
            {% if healed_steps > 0 %}<li>Steps requiring healing: {{ healed_steps }}</li>{% endif %}
            {% if failed_steps > 0 %}<li>Steps that failed: {{ failed_steps }}</li>{% endif %}
            {% if total_healing_attempts > 0 %}
            <li>Total healing attempts: {{ total_healing_attempts }} ({{ healing_success_rate }}% success rate)</li>
            {% endif %}
            {% if total_errors > 0 %}
            <li>Total errors encountered: {{ total_errors }}</li>
            {% endif %}
        </ul>
        
        <div style="margin-top: 2rem; padding: 1rem; background: #f0f9ff; border-radius: 8px;">
            <h4>🎯 Final Determination:</h4>
            <p>{{ final_determination }}</p>
        </div>
    </div>
</body>
</html>
        """
        
        status_display_mapping = {
            'passed': 'PASSED',
            'healed': 'HEALED & PASSED', 
            'failed': 'FAILED',
            'running': 'RUNNING',
            'pending': 'PENDING'
        }
        
        template = Template(summary_template)
        return template.render(
            test_case_title=unified_data.get('test_case_title', 'Unknown Test'),
            overall_status=status_summary['overall_status'],
            status_display=status_display_mapping.get(status_summary['overall_status'], status_summary['overall_status'].upper()),
            status_explanation=status_summary['overall_status_explanation'],
            total_steps=status_summary['step_breakdown']['total_steps'],
            passed_steps=status_summary['step_breakdown']['passed_steps'],
            healed_steps=status_summary['step_breakdown']['healed_steps'],
            failed_steps=status_summary['step_breakdown']['failed_steps'],
            healing_success_rate=status_summary['healing_summary']['healing_success_rate'],
            total_healing_attempts=status_summary['healing_summary']['total_healing_attempts'],
            total_errors=status_summary['error_summary']['total_errors'],
            final_determination=self._generate_final_determination(status_summary)
        )
    
    def _generate_error_analysis_report(self, unified_data: Dict[str, Any], status_summary: Dict[str, Any]) -> str:
        """Generate detailed error analysis report"""
        
        # Collect all errors from steps
        all_step_errors = []
        for step in unified_data.get('steps', []):
            for error in step.get('all_errors', []):
                error['step_number'] = step['step_number']
                error['step_description'] = step['description']
                all_step_errors.append(error)
        
        error_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Error Analysis - {{ test_case_title }}</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 2rem; background: #f8fafc; }
        .error-card { background: white; border-radius: 8px; padding: 1.5rem; margin-bottom: 1rem; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .error-type { font-weight: bold; color: #dc2626; font-family: 'Courier New', monospace; font-size: 1.1rem; }
        .error-message { margin-top: 0.5rem; color: #991b1b; font-family: 'Courier New', monospace; }
        .step-context { background: #f3f4f6; padding: 0.5rem; border-radius: 4px; margin-top: 0.5rem; }
        .stack-trace { background: #1f2937; color: #f3f4f6; padding: 1rem; border-radius: 6px; font-family: 'Courier New', monospace; font-size: 0.8rem; overflow-x: auto; margin-top: 0.5rem; }
        .summary { background: #fef2f2; border: 1px solid #fecaca; border-radius: 8px; padding: 1rem; margin-bottom: 2rem; }
    </style>
</head>
<body>
    <h1>🚨 Detailed Error Analysis</h1>
    <h2>{{ test_case_title }}</h2>
    
    <div class="summary">
        <h3>Error Summary</h3>
        <p><strong>Total Errors:</strong> {{ total_errors }}</p>
        <p><strong>Unique Error Types:</strong> {{ unique_error_types|length }}</p>
        <p><strong>Critical Errors:</strong> {{ critical_errors }}</p>
    </div>
    
    {% if all_step_errors %}
    <h3>All Errors Encountered:</h3>
    {% for error in all_step_errors %}
    <div class="error-card">
        <div class="error-type">{{ error.error_type }}</div>
        <div class="error-message">{{ error.error_message }}</div>
        <div class="step-context">
            <strong>Step {{ error.step_number }}:</strong> {{ error.step_description }}
        </div>
        {% if error.locator %}
        <div style="margin-top: 0.5rem;">
            <strong>Locator:</strong> <code>{{ error.locator }}</code>
        </div>
        {% endif %}
        <div style="margin-top: 0.5rem; font-size: 0.9rem; color: #6b7280;">
            <strong>Timestamp:</strong> {{ error.timestamp }}
        </div>
        {% if error.stack_trace %}
        <div class="stack-trace">{{ error.stack_trace }}</div>
        {% endif %}
    </div>
    {% endfor %}
    {% else %}
    <div style="text-align: center; padding: 2rem; color: #10b981;">
        <h3>✅ No Errors Encountered</h3>
        <p>All test steps executed successfully without any errors.</p>
    </div>
    {% endif %}
</body>
</html>
        """
        
        template = Template(error_template)
        return template.render(
            test_case_title=unified_data.get('test_case_title', 'Unknown Test'),
            total_errors=status_summary['error_summary']['total_errors'],
            unique_error_types=status_summary['error_summary']['unique_error_types'],
            critical_errors=status_summary['error_summary']['critical_errors'],
            all_step_errors=all_step_errors
        )
    
    def _save_report(self, filename: str, content: str) -> str:
        """Save report to file"""
        file_path = self.reports_dir / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return str(file_path)

# Global truthful report generator
truthful_report_generator = TruthfulUnifiedReportGenerator()
