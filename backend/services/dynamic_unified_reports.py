"""
Dynamic Unified Report Generator
Creates comprehensive, cohesive reports with no contradictory information
Pulls all data from the unified model to ensure consistency
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import base64
from jinja2 import Template

from .unified_test_model import unified_model, TestStepStatus

class DynamicUnifiedReportGenerator:
    """
    Generates unified reports that accurately reflect test outcomes
    including successful healing attempts with consistent status determination
    """
    
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(exist_ok=True)
    
    def generate_unified_report(self, session_id: str) -> Dict[str, str]:
        """Generate comprehensive unified report for a test session"""
        
        session = unified_model.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Get unified data model
        unified_data = unified_model.get_unified_json(session_id)
        
        # Generate report components
        html_report = self._generate_html_report(unified_data)
        json_report = self._generate_json_report(unified_data)
        executive_summary = self._generate_executive_summary(unified_data)
        evidence_gallery = self._generate_evidence_gallery(unified_data)
        
        # Save reports
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_files = {
            "html_report": self._save_report(f"unified_report_{session_id}_{timestamp}.html", html_report),
            "json_report": self._save_report(f"unified_data_{session_id}_{timestamp}.json", json_report),
            "executive_summary": self._save_report(f"executive_summary_{session_id}_{timestamp}.html", executive_summary),
            "evidence_gallery": self._save_report(f"evidence_gallery_{session_id}_{timestamp}.html", evidence_gallery)
        }
        
        print(f"📊 Unified report generated for session: {session_id}")
        return report_files
    
    def _generate_html_report(self, unified_data: Dict[str, Any]) -> str:
        """Generate comprehensive HTML report with all unified data"""
        
        # Calculate final status based on unified model
        final_status = self._determine_final_status(unified_data)
        
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Unified Test Report - {{ test_case_title }}</title>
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
        .status-healed-and-passed { 
            background: linear-gradient(45deg, #10b981, #3b82f6); 
            color: white; 
            animation: pulse 2s infinite;
        }
        .status-failed { background: #ef4444; color: white; }
        .status-pending { background: #f59e0b; color: white; }
        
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
            color: #3b82f6;
            display: block;
        }
        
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
        
        .evidence-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 1rem;
            margin-top: 1rem;
        }
        
        .evidence-item {
            background: white;
            border-radius: 8px;
            padding: 1rem;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .evidence-screenshot {
            width: 100%;
            height: 150px;
            object-fit: cover;
            border-radius: 6px;
            cursor: pointer;
        }
        
        .final-verdict {
            background: linear-gradient(135deg, #1f2937, #374151);
            color: white;
            padding: 2rem;
            border-radius: 12px;
            text-align: center;
            margin-top: 2rem;
        }
        
        .log-entry {
            padding: 0.5rem;
            margin-bottom: 0.5rem;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 0.9rem;
        }
        
        .log-info { background: #dbeafe; color: #1e40af; }
        .log-success { background: #dcfce7; color: #166534; }
        .log-error { background: #fecaca; color: #991b1b; }
        .log-warning { background: #fef3c7; color: #92400e; }
        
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
            max-height: 500px;
        }
    </style>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>🔧 Unified Test Execution Report</h1>
            <h2>{{ test_case_title }}</h2>
            <div class="status-badge status-{{ final_status.lower().replace(' ', '-').replace('_', '-') }}">
                {{ final_status }}
            </div>
            <p>Session: {{ session_id }}</p>
            <p>Generated: {{ generation_timestamp }}</p>
        </header>
        
        <div class="content">
            <!-- Executive Summary -->
            <section class="section">
                <h2>📊 Executive Summary</h2>
                <div class="metrics-grid">
                    <div class="metric-card">
                        <span class="metric-value">{{ total_steps }}</span>
                        <div class="metric-label">Total Steps</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value">{{ passed_steps }}</span>
                        <div class="metric-label">Passed</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value">{{ healed_steps }}</span>
                        <div class="metric-label">Healed & Passed</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value">{{ failed_steps }}</span>
                        <div class="metric-label">Failed</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value">{{ healing_success_rate }}%</span>
                        <div class="metric-label">Healing Success Rate</div>
                    </div>
                    <div class="metric-card">
                        <span class="metric-value">{{ total_execution_time_ms }}ms</span>
                        <div class="metric-label">Total Time</div>
                    </div>
                </div>
                
                <div class="final-verdict">
                    <h3>🎯 Final Determination</h3>
                    <p style="font-size: 1.2rem; margin-top: 1rem;">
                        {% if final_status == 'HEALED_AND_PASSED' %}
                            ✅ Test completed successfully with {{ total_healing_attempts }} healing interventions. 
                            {{ successful_healings }} healing attempts were successful, demonstrating robust 
                            self-recovery capabilities.
                        {% elif final_status == 'PASSED' %}
                            ✅ Test completed successfully without requiring any healing interventions.
                        {% elif final_status == 'FAILED' %}
                            ❌ Test failed. {{ total_healing_attempts }} healing attempts were made, 
                            but the test could not be completed successfully.
                        {% else %}
                            ⏳ Test status is pending or incomplete.
                        {% endif %}
                    </p>
                </div>
            </section>
            
            <!-- Step Timeline -->
            <section class="section">
                <h2>⏱️ Detailed Step Timeline</h2>
                <div class="step-timeline">
                    {% for step in steps %}
                    <div class="step-item step-{{ step.status.lower().replace('_', '-') }}">
                        <div class="step-header">
                            <div class="step-title">
                                Step {{ step.step_number }}: {{ step.description or (step.action + ' ' + step.target) }}
                            </div>
                            <div class="step-status status-{{ step.status.lower().replace('_', '-') }}">
                                {{ step.status.replace('_', ' ').title() }}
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
                        
                        {% if step.healing_attempts %}
                        <div class="healing-attempts">
                            <h4>🔧 Healing Attempts ({{ step.healing_attempts|length }})</h4>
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
                                {% if attempt.new_locator %}
                                <p>
                                    <strong>Locator Change:</strong><br>
                                    <code style="font-size: 0.8rem;">{{ attempt.original_locator }}</code><br>
                                    ↓<br>
                                    <code style="font-size: 0.8rem;">{{ attempt.new_locator }}</code>
                                </p>
                                {% endif %}
                                {% if attempt.recovery_actions %}
                                <div class="collapsible" onclick="toggleCollapsible(this)">
                                    📋 Recovery Actions ({{ attempt.recovery_actions|length }})
                                </div>
                                <div class="collapsible-content">
                                    {% for action in attempt.recovery_actions %}
                                    <div class="log-entry log-info">{{ action }}</div>
                                    {% endfor %}
                                </div>
                                {% endif %}
                            </div>
                            {% endfor %}
                        </div>
                        {% endif %}
                        
                        {% if step.screenshots %}
                        <div class="evidence-section">
                            <h4>📸 Evidence ({{ step.screenshots|length }} screenshots)</h4>
                            <div class="evidence-grid">
                                {% for screenshot in step.screenshots %}
                                <div class="evidence-item">
                                    <img src="{{ screenshot.file_path }}" 
                                         alt="{{ screenshot.description }}" 
                                         class="evidence-screenshot"
                                         onclick="window.open('{{ screenshot.file_path }}', '_blank')">
                                    <p style="margin-top: 0.5rem; font-size: 0.9rem;">
                                        {{ screenshot.description }}
                                    </p>
                                </div>
                                {% endfor %}
                            </div>
                        </div>
                        {% endif %}
                    </div>
                    {% endfor %}
                </div>
            </section>
            
            <!-- Evidence Summary -->
            {% if video_evidence or session_screenshots %}
            <section class="section">
                <h2>📸 Evidence Archive</h2>
                
                {% if video_evidence %}
                <div style="margin-bottom: 2rem;">
                    <h3>🎥 Session Recording</h3>
                    <video controls style="width: 100%; max-width: 800px; border-radius: 8px;">
                        <source src="{{ video_evidence.file_path }}" type="video/mp4">
                        Your browser does not support video playback.
                    </video>
                    <p style="margin-top: 0.5rem; color: #6b7280;">
                        Duration: {{ video_evidence.duration_seconds }}s | 
                        Started: {{ video_evidence.start_timestamp }}
                    </p>
                </div>
                {% endif %}
                
                {% if session_screenshots %}
                <div>
                    <h3>📷 Session Screenshots</h3>
                    <div class="evidence-grid">
                        {% for screenshot in session_screenshots %}
                        <div class="evidence-item">
                            <img src="{{ screenshot.file_path }}" 
                                 alt="{{ screenshot.description }}" 
                                 class="evidence-screenshot"
                                 onclick="window.open('{{ screenshot.file_path }}', '_blank')">
                            <p style="margin-top: 0.5rem; font-size: 0.9rem;">
                                {{ screenshot.description }}
                            </p>
                        </div>
                        {% endfor %}
                    </div>
                </div>
                {% endif %}
            </section>
            {% endif %}
            
            <!-- Technical Details -->
            <section class="section">
                <h2>🔧 Technical Details</h2>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem;">
                    <div>
                        <h4>Environment</h4>
                        <p><strong>Target URL:</strong> {{ target_url }}</p>
                        <p><strong>Browser:</strong> {{ browser }}</p>
                        <p><strong>Start Time:</strong> {{ start_timestamp }}</p>
                        <p><strong>End Time:</strong> {{ end_timestamp }}</p>
                    </div>
                    <div>
                        <h4>Performance Metrics</h4>
                        <p><strong>Total Healing Attempts:</strong> {{ total_healing_attempts }}</p>
                        <p><strong>Successful Healings:</strong> {{ successful_healings }}</p>
                        <p><strong>Console Logs:</strong> {{ console_logs|length }} entries</p>
                        <p><strong>Network Requests:</strong> {{ network_logs|length }} requests</p>
                    </div>
                </div>
            </section>
        </div>
    </div>
    
    <script>
        function toggleCollapsible(element) {
            element.classList.toggle('active');
        }
        
        // Add click handlers for screenshots
        document.querySelectorAll('.evidence-screenshot').forEach(img => {
            img.addEventListener('click', function() {
                window.open(this.src, '_blank');
            });
        });
    </script>
</body>
</html>
        """
        
        template = Template(html_template)
        return template.render(
            test_case_title=unified_data.get('test_case_title', 'Unknown Test'),
            session_id=unified_data.get('session_id', 'Unknown'),
            generation_timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            final_status=final_status,
            total_steps=unified_data.get('total_steps', 0),
            passed_steps=unified_data.get('passed_steps', 0),
            healed_steps=unified_data.get('healed_steps', 0),
            failed_steps=unified_data.get('failed_steps', 0),
            healing_success_rate=round(unified_data.get('healing_success_rate', 0), 1),
            total_execution_time_ms=unified_data.get('total_execution_time_ms', 0),
            total_healing_attempts=unified_data.get('total_healing_attempts', 0),
            successful_healings=unified_data.get('successful_healings', 0),
            steps=unified_data.get('steps', []),
            video_evidence=unified_data.get('video_evidence'),
            session_screenshots=unified_data.get('session_screenshots', []),
            target_url=unified_data.get('target_url', ''),
            browser=unified_data.get('browser', ''),
            start_timestamp=unified_data.get('start_timestamp', ''),
            end_timestamp=unified_data.get('end_timestamp', ''),
            console_logs=unified_data.get('console_logs', []),
            network_logs=unified_data.get('network_logs', [])
        )
    
    def _generate_json_report(self, unified_data: Dict[str, Any]) -> str:
        """Generate JSON report with complete unified data"""
        
        # Add report metadata
        report_data = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "report_type": "unified_test_execution_report",
                "version": "3.0",
                "final_status": self._determine_final_status(unified_data)
            },
            "unified_test_data": unified_data,
            "summary": self._generate_summary_data(unified_data),
            "healing_analysis": self._generate_healing_analysis(unified_data),
            "evidence_summary": self._generate_evidence_summary(unified_data)
        }
        
        return json.dumps(report_data, indent=2, ensure_ascii=False)
    
    def _generate_executive_summary(self, unified_data: Dict[str, Any]) -> str:
        """Generate executive summary HTML"""
        
        final_status = self._determine_final_status(unified_data)
        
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
        .status-healed-and-passed { background: linear-gradient(45deg, #10b981, #3b82f6); color: white; }
        .status-failed { background: #ef4444; color: white; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; }
        .metric { text-align: center; padding: 1rem; background: #f3f4f6; border-radius: 8px; }
        .metric-value { font-size: 2rem; font-weight: bold; color: #3b82f6; }
        .metric-label { color: #6b7280; font-size: 0.9rem; }
    </style>
</head>
<body>
    <div class="summary-card">
        <h1>📊 Executive Summary</h1>
        <h2>{{ test_case_title }}</h2>
        
        <div class="status-banner status-{{ final_status.lower().replace('_', '-') }}">
            {{ final_status.replace('_', ' ').title() }}
        </div>
        
        <div class="metrics">
            <div class="metric">
                <div class="metric-value">{{ total_steps }}</div>
                <div class="metric-label">Total Steps</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ healed_steps }}</div>
                <div class="metric-label">Healed & Passed</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ healing_success_rate }}%</div>
                <div class="metric-label">Healing Success</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ total_execution_time_ms }}ms</div>
                <div class="metric-label">Total Time</div>
            </div>
        </div>
        
        <h3>Key Findings:</h3>
        <ul>
            {% if healed_steps > 0 %}
            <li>✅ {{ healed_steps }} test steps were successfully healed and completed</li>
            <li>🔧 {{ total_healing_attempts }} healing attempts were made with {{ healing_success_rate }}% success rate</li>
            {% endif %}
            {% if passed_steps > 0 %}
            <li>✅ {{ passed_steps }} test steps passed without requiring healing</li>
            {% endif %}
            {% if failed_steps > 0 %}
            <li>❌ {{ failed_steps }} test steps failed despite healing attempts</li>
            {% endif %}
            <li>⏱️ Total test execution time: {{ total_execution_time_ms }}ms</li>
        </ul>
        
        <div style="margin-top: 2rem; padding: 1rem; background: #f0f9ff; border-radius: 8px;">
            <h4>🎯 Final Determination:</h4>
            <p>
                {% if final_status == 'HEALED_AND_PASSED' %}
                The test completed successfully with intelligent self-healing interventions. 
                This demonstrates robust test automation capabilities that can adapt to UI changes.
                {% elif final_status == 'PASSED' %}
                The test completed successfully without requiring any healing interventions.
                {% elif final_status == 'FAILED' %}
                The test failed despite healing attempts. Review the detailed report for 
                specific failure causes and recommended improvements.
                {% endif %}
            </p>
        </div>
    </div>
</body>
</html>
        """
        
        template = Template(summary_template)
        return template.render(
            test_case_title=unified_data.get('test_case_title', 'Unknown Test'),
            final_status=final_status,
            total_steps=unified_data.get('total_steps', 0),
            healed_steps=unified_data.get('healed_steps', 0),
            passed_steps=unified_data.get('passed_steps', 0),
            failed_steps=unified_data.get('failed_steps', 0),
            healing_success_rate=round(unified_data.get('healing_success_rate', 0), 1),
            total_execution_time_ms=unified_data.get('total_execution_time_ms', 0),
            total_healing_attempts=unified_data.get('total_healing_attempts', 0)
        )
    
    def _generate_evidence_gallery(self, unified_data: Dict[str, Any]) -> str:
        """Generate evidence gallery HTML"""
        
        all_screenshots = []
        
        # Collect all screenshots
        for step in unified_data.get('steps', []):
            for screenshot in step.get('screenshots', []):
                screenshot['step_context'] = f"Step {step['step_number']}: {step['description'] or step['action']}"
                all_screenshots.append(screenshot)
        
        for screenshot in unified_data.get('session_screenshots', []):
            screenshot['step_context'] = 'Session Level'
            all_screenshots.append(screenshot)
        
        gallery_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Evidence Gallery - {{ test_case_title }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 2rem; background: #f3f4f6; }
        .container { max-width: 1400px; margin: 0 auto; }
        .header { text-align: center; margin-bottom: 2rem; }
        .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 1.5rem; }
        .evidence-card { 
            background: white; 
            border-radius: 8px; 
            padding: 1rem; 
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }
        .evidence-card:hover { transform: translateY(-2px); }
        .evidence-image { 
            width: 100%; 
            height: 200px; 
            object-fit: cover; 
            border-radius: 6px; 
            cursor: pointer;
        }
        .evidence-info { margin-top: 1rem; }
        .evidence-title { font-weight: bold; color: #1f2937; }
        .evidence-context { color: #6b7280; font-size: 0.9rem; margin-top: 0.5rem; }
        .event-badge { 
            display: inline-block; 
            padding: 4px 8px; 
            border-radius: 12px; 
            font-size: 0.8rem; 
            margin-top: 0.5rem;
        }
        .event-failure { background: #fecaca; color: #991b1b; }
        .event-healing-success { background: #dcfce7; color: #166534; }
        .event-healing-attempt { background: #dbeafe; color: #1e40af; }
        .event-session-start { background: #f3e8ff; color: #7c3aed; }
        .event-session-end { background: #f0f9ff; color: #0369a1; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📸 Evidence Gallery</h1>
            <h2>{{ test_case_title }}</h2>
            <p>{{ screenshots|length }} pieces of evidence captured</p>
        </div>
        
        <div class="gallery">
            {% for screenshot in screenshots %}
            <div class="evidence-card">
                <img src="{{ screenshot.file_path }}" 
                     alt="{{ screenshot.description }}" 
                     class="evidence-image"
                     onclick="window.open('{{ screenshot.file_path }}', '_blank')">
                <div class="evidence-info">
                    <div class="evidence-title">{{ screenshot.description }}</div>
                    <div class="evidence-context">{{ screenshot.step_context }}</div>
                    <div class="event-badge event-{{ screenshot.event_type.replace('_', '-') }}">
                        {{ screenshot.event_type.replace('_', ' ').title() }}
                    </div>
                    <div style="font-size: 0.8rem; color: #9ca3af; margin-top: 0.5rem;">
                        {{ screenshot.timestamp }}
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
        
        {% if video_evidence %}
        <div style="margin-top: 3rem; text-align: center;">
            <h3>🎥 Session Recording</h3>
            <video controls style="max-width: 800px; width: 100%; border-radius: 8px;">
                <source src="{{ video_evidence.file_path }}" type="video/mp4">
            </video>
        </div>
        {% endif %}
    </div>
</body>
</html>
        """
        
        template = Template(gallery_template)
        return template.render(
            test_case_title=unified_data.get('test_case_title', 'Unknown Test'),
            screenshots=all_screenshots,
            video_evidence=unified_data.get('video_evidence')
        )
    
    def _determine_final_status(self, unified_data: Dict[str, Any]) -> str:
        """Determine final test status based on unified data"""
        
        overall_status = unified_data.get('overall_status', 'pending')
        
        # Convert enum values to readable format
        status_mapping = {
            'healed_and_passed': 'HEALED_AND_PASSED',
            'passed': 'PASSED',
            'failed': 'FAILED',
            'pending': 'PENDING',
            'running': 'RUNNING'
        }
        
        return status_mapping.get(overall_status.lower(), 'UNKNOWN')
    
    def _generate_summary_data(self, unified_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics"""
        
        return {
            "test_completion": {
                "total_steps": unified_data.get('total_steps', 0),
                "completed_steps": (
                    unified_data.get('passed_steps', 0) + 
                    unified_data.get('failed_steps', 0) + 
                    unified_data.get('healed_steps', 0)
                ),
                "completion_percentage": (
                    (unified_data.get('passed_steps', 0) + unified_data.get('failed_steps', 0) + unified_data.get('healed_steps', 0)) / 
                    max(unified_data.get('total_steps', 1), 1) * 100
                )
            },
            "healing_effectiveness": {
                "total_attempts": unified_data.get('total_healing_attempts', 0),
                "successful_healings": unified_data.get('successful_healings', 0),
                "success_rate": unified_data.get('healing_success_rate', 0),
                "steps_requiring_healing": len([
                    step for step in unified_data.get('steps', [])
                    if step.get('healing_attempts', [])
                ])
            },
            "performance_metrics": {
                "total_execution_time_ms": unified_data.get('total_execution_time_ms', 0),
                "average_step_time_ms": (
                    unified_data.get('total_execution_time_ms', 0) / 
                    max(unified_data.get('total_steps', 1), 1)
                ),
                "evidence_captured": {
                    "total_screenshots": (
                        len(unified_data.get('session_screenshots', [])) +
                        sum(len(step.get('screenshots', [])) for step in unified_data.get('steps', []))
                    ),
                    "video_recorded": bool(unified_data.get('video_evidence')),
                    "console_logs": len(unified_data.get('console_logs', [])),
                    "network_requests": len(unified_data.get('network_logs', []))
                }
            }
        }
    
    def _generate_healing_analysis(self, unified_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed healing analysis"""
        
        healing_attempts = []
        for step in unified_data.get('steps', []):
            healing_attempts.extend(step.get('healing_attempts', []))
        
        # Analyze strategies
        strategy_stats = {}
        root_cause_stats = {}
        
        for attempt in healing_attempts:
            strategy = attempt.get('strategy_used', 'unknown')
            root_cause = attempt.get('root_cause', 'unknown')
            success = attempt.get('success', False)
            
            if strategy not in strategy_stats:
                strategy_stats[strategy] = {'total': 0, 'successful': 0}
            strategy_stats[strategy]['total'] += 1
            if success:
                strategy_stats[strategy]['successful'] += 1
            
            if root_cause not in root_cause_stats:
                root_cause_stats[root_cause] = {'total': 0, 'successful': 0}
            root_cause_stats[root_cause]['total'] += 1
            if success:
                root_cause_stats[root_cause]['successful'] += 1
        
        # Calculate success rates
        for strategy in strategy_stats:
            total = strategy_stats[strategy]['total']
            successful = strategy_stats[strategy]['successful']
            strategy_stats[strategy]['success_rate'] = (successful / total * 100) if total > 0 else 0
        
        for cause in root_cause_stats:
            total = root_cause_stats[cause]['total']
            successful = root_cause_stats[cause]['successful']
            root_cause_stats[cause]['success_rate'] = (successful / total * 100) if total > 0 else 0
        
        return {
            "strategy_effectiveness": strategy_stats,
            "root_cause_analysis": root_cause_stats,
            "healing_timeline": [
                {
                    "step_id": attempt.get('step_id'),
                    "timestamp": attempt.get('timestamp'),
                    "strategy": attempt.get('strategy_used'),
                    "success": attempt.get('success'),
                    "time_taken_ms": attempt.get('time_taken_ms', 0)
                }
                for attempt in healing_attempts
            ]
        }
    
    def _generate_evidence_summary(self, unified_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate evidence summary"""
        
        total_screenshots = len(unified_data.get('session_screenshots', []))
        for step in unified_data.get('steps', []):
            total_screenshots += len(step.get('screenshots', []))
        
        return {
            "visual_evidence": {
                "total_screenshots": total_screenshots,
                "session_screenshots": len(unified_data.get('session_screenshots', [])),
                "step_screenshots": sum(len(step.get('screenshots', [])) for step in unified_data.get('steps', [])),
                "video_recording": {
                    "available": bool(unified_data.get('video_evidence')),
                    "duration_seconds": unified_data.get('video_evidence', {}).get('duration_seconds', 0) if unified_data.get('video_evidence') else 0
                }
            },
            "technical_logs": {
                "console_entries": len(unified_data.get('console_logs', [])),
                "network_requests": len(unified_data.get('network_logs', [])),
                "step_logs": sum(len(step.get('logs', [])) for step in unified_data.get('steps', []))
            }
        }
    
    def _save_report(self, filename: str, content: str) -> str:
        """Save report to file and return path"""
        
        file_path = self.reports_dir / filename
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(file_path)

# Global unified report generator instance
unified_report_generator = DynamicUnifiedReportGenerator()
