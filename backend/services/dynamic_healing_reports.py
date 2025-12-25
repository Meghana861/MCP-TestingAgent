"""
Dynamic Self-Healing Report Generator
Generates comprehensive, cohesive reports with visual evidence galleries
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any

"""
Dynamic Self-Healing Report Generator
Generates comprehensive, cohesive reports with visual evidence galleries
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, TYPE_CHECKING

if TYPE_CHECKING:
    from .advanced_self_healing import HealingReport

class DynamicHealingReportGenerator:
    """Generates comprehensive healing reports with visual evidence"""
    
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = reports_dir
        self.evidence_dir = os.path.join(reports_dir, "evidence")
        os.makedirs(self.reports_dir, exist_ok=True)
        os.makedirs(self.evidence_dir, exist_ok=True)
    
    def generate_comprehensive_report(
        self, 
        healing_report: 'HealingReport',
        test_case: Dict[str, Any],
        execution_metadata: Dict[str, Any]
    ) -> Dict[str, str]:
        """Generate comprehensive healing report with all components"""
        
        report_id = f"healing_report_{healing_report.test_id}_{int(datetime.now().timestamp())}"
        
        # Generate report components
        html_report = self._generate_simple_html_report(healing_report, test_case, execution_metadata, report_id)
        json_report = self._generate_json_report(healing_report, test_case, execution_metadata)
        
        # Save reports
        html_path = os.path.join(self.reports_dir, f"{report_id}.html")
        json_path = os.path.join(self.reports_dir, f"{report_id}.json")
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_report)
        
        with open(json_path, 'w', encoding='utf-8') as f:
            f.write(json_report)
        
        return {
            'html_report': html_path,
            'json_report': json_path,
            'report_id': report_id
        }
    
    def _generate_simple_html_report(
        self, 
        healing_report: 'HealingReport',
        test_case: Dict[str, Any],
        execution_metadata: Dict[str, Any],
        report_id: str
    ) -> str:
        """Generate simplified HTML report"""
        
        attempts_count = len(healing_report.healing_attempts)
        successful_attempts = len([a for a in healing_report.healing_attempts if a.success])
        success_rate = (successful_attempts / attempts_count * 100) if attempts_count > 0 else 0
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Self-Healing Test Report - {test_case.get('title', 'Unknown')}</title>
    <style>
        body {{ 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            margin: 0; 
            padding: 20px; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        .container {{ 
            max-width: 1200px; 
            margin: 0 auto; 
            background: white; 
            border-radius: 15px; 
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{ 
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
            color: white; 
            padding: 30px; 
            text-align: center;
        }}
        .status-badge {{
            display: inline-block;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .status-healed {{ background: #10b981; color: white; }}
        .status-failed {{ background: #ef4444; color: white; }}
        .status-passed {{ background: #3b82f6; color: white; }}
        
        .content {{ padding: 30px; }}
        .section {{ 
            margin-bottom: 40px; 
            border: 1px solid #e5e7eb; 
            border-radius: 10px; 
            padding: 20px;
            background: #f9fafb;
        }}
        .section h2 {{ 
            color: #1f2937; 
            border-bottom: 2px solid #3b82f6; 
            padding-bottom: 10px;
            margin-top: 0;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .metric-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .metric-value {{
            font-size: 2rem;
            font-weight: bold;
            color: #3b82f6;
        }}
        .metric-label {{
            color: #6b7280;
            margin-top: 5px;
        }}
        
        .healing-attempt {{
            background: white;
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 15px;
            border-left: 4px solid #10b981;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .healing-attempt.failed {{
            border-left-color: #ef4444;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔧 Advanced Self-Healing Test Report</h1>
            <h2>{test_case.get('title', 'Unknown Test')}</h2>
            <div class="status-badge {'status-healed' if 'Healed' in healing_report.final_status else 'status-passed' if 'Passed' in healing_report.final_status else 'status-failed'}">
                {healing_report.final_status}
            </div>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="content">
            <!-- Executive Summary -->
            <div class="section">
                <h2>📊 Executive Summary</h2>
                <div class="metrics-grid">
                    <div class="metric-card">
                        <div class="metric-value">{attempts_count}</div>
                        <div class="metric-label">Healing Attempts</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{successful_attempts}</div>
                        <div class="metric-label">Successful Healings</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{success_rate:.1f}%</div>
                        <div class="metric-label">Success Rate</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{healing_report.performance_impact.get('healing_overhead_ms', 0)}ms</div>
                        <div class="metric-label">Healing Overhead</div>
                    </div>
                </div>
                
                <div style="background: #f0f9ff; padding: 20px; border-radius: 10px; margin-top: 20px;">
                    <h3>🎯 Key Findings:</h3>
                    <pre style="white-space: pre-wrap; margin: 0;">{healing_report.healing_summary}</pre>
                </div>
            </div>
            
            <!-- Healing Timeline -->
            <div class="section">
                <h2>⏱️ Healing Timeline</h2>
                <div class="healing-timeline">
"""
        
        # Add healing attempts
        for attempt in healing_report.healing_attempts:
            status_class = "" if attempt.success else "failed"
            status_text = "Success" if attempt.success else "Failed"
            
            html_content += f"""
                    <div class="healing-attempt {status_class}">
                        <h4>{status_text}: {attempt.strategy_used}</h4>
                        <p><strong>Original:</strong> <code>{attempt.original_locator}</code></p>
                        <p><strong>New:</strong> <code>{attempt.new_locator}</code></p>
                        <p><strong>Time:</strong> {attempt.time_taken_ms}ms</p>
                        {'<p><strong>Error:</strong> ' + attempt.error_message + '</p>' if attempt.error_message else ''}
                    </div>
"""
        
        # Add script updates
        html_content += f"""
                </div>
            </div>
            
            <!-- Generated Script Updates -->
            <div class="section">
                <h2>🔄 Generated Script Updates</h2>
                <p>The following script updates were automatically generated based on successful healing attempts:</p>
                <div style="background: #1f2937; color: #10b981; padding: 20px; border-radius: 8px; font-family: 'Courier New', monospace; overflow-x: auto;">
"""
        
        for update in healing_report.generated_script_updates:
            html_content += f"{update}\n"
        
        html_content += f"""
                </div>
                <p><em>Copy these updates to your test scripts for improved reliability in future runs.</em></p>
            </div>
            
            <!-- Test Metadata -->
            <div class="section">
                <h2>📋 Test Metadata</h2>
                <div style="background: white; padding: 15px; border-radius: 8px;">
                    <p><strong>Test ID:</strong> {healing_report.test_id}</p>
                    <p><strong>URL:</strong> {execution_metadata.get('url', 'N/A')}</p>
                    <p><strong>Browser:</strong> {execution_metadata.get('browser', 'Chromium')}</p>
                    <p><strong>Execution Time:</strong> {execution_metadata.get('execution_time', 'N/A')}</p>
                    <p><strong>Environment:</strong> {execution_metadata.get('environment', 'Live Test')}</p>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
        """
        
        return html_content
    
    def _generate_json_report(
        self, 
        healing_report: 'HealingReport',
        test_case: Dict[str, Any],
        execution_metadata: Dict[str, Any]
    ) -> str:
        """Generate JSON report for API consumption"""
        
        report_data = {
            'report_metadata': {
                'generated_at': datetime.now().isoformat(),
                'report_type': 'self_healing_test_report',
                'version': '2.0'
            },
            'test_info': {
                'test_id': healing_report.test_id,
                'test_title': test_case.get('title', 'Unknown'),
                'test_category': test_case.get('category', 'functional'),
                'url': execution_metadata.get('url', ''),
                'execution_metadata': execution_metadata
            },
            'healing_summary': {
                'final_status': healing_report.final_status,
                'total_attempts': len(healing_report.healing_attempts),
                'successful_attempts': len([a for a in healing_report.healing_attempts if a.success]),
                'failed_attempts': len([a for a in healing_report.healing_attempts if not a.success]),
                'success_rate': (len([a for a in healing_report.healing_attempts if a.success]) / len(healing_report.healing_attempts) * 100) if healing_report.healing_attempts else 0,
                'healing_summary_text': healing_report.healing_summary
            },
            'healing_attempts': [
                {
                    'timestamp': attempt.timestamp,
                    'original_locator': attempt.original_locator,
                    'new_locator': attempt.new_locator,
                    'strategy_used': attempt.strategy_used,
                    'success': attempt.success,
                    'time_taken_ms': attempt.time_taken_ms,
                    'screenshot_path': attempt.screenshot_path,
                    'error_message': attempt.error_message
                }
                for attempt in healing_report.healing_attempts
            ],
            'evidence': {
                'screenshots': healing_report.evidence.screenshots,
                'video_path': healing_report.evidence.video_path,
                'console_logs_count': len(healing_report.evidence.console_logs),
                'network_logs_count': len(healing_report.evidence.network_logs),
                'dom_snapshots': healing_report.evidence.dom_snapshots
            },
            'performance_impact': healing_report.performance_impact,
            'generated_script_updates': healing_report.generated_script_updates
        }
        
        return json.dumps(report_data, indent=2, ensure_ascii=False)
