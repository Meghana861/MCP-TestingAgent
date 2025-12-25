import os
import csv
import uuid
from datetime import datetime
from typing import List
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import pandas as pd
from models.schemas import TestCase

class ReportGenerator:
    """Service for generating test execution reports"""
    
    def __init__(self):
        self.reports_dir = "reports"
        os.makedirs(self.reports_dir, exist_ok=True)
    
    async def generate_reports(self, test_cases: List[TestCase], execution_id: str):
        """Generate both PDF and CSV reports"""
        await self._generate_pdf_report(test_cases, execution_id)
        await self._generate_csv_report(test_cases, execution_id)
    
    async def _generate_pdf_report(self, test_cases: List[TestCase], execution_id: str):
        """Generate PDF report"""
        filename = f"test-report-{execution_id}.pdf"
        filepath = os.path.join(self.reports_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.darkblue
        )
        
        # Title
        story.append(Paragraph("Test Execution Report", title_style))
        story.append(Spacer(1, 20))
        
        # Summary Information
        passed_count = len([tc for tc in test_cases if tc.status == 'passed'])
        failed_count = len([tc for tc in test_cases if tc.status == 'failed'])
        total_count = len(test_cases)
        success_rate = (passed_count / total_count * 100) if total_count > 0 else 0
        
        story.append(Paragraph("Execution Summary", heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Execution ID', execution_id],
            ['Execution Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            ['Total Test Cases', str(total_count)],
            ['Passed', str(passed_count)],
            ['Failed', str(failed_count)],
            ['Success Rate', f"{success_rate:.1f}%"]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 30))
        
        # Test Cases by Category
        categories = {}
        for tc in test_cases:
            if tc.category not in categories:
                categories[tc.category] = {'total': 0, 'passed': 0, 'failed': 0}
            categories[tc.category]['total'] += 1
            if tc.status == 'passed':
                categories[tc.category]['passed'] += 1
            else:
                categories[tc.category]['failed'] += 1
        
        story.append(Paragraph("Results by Category", heading_style))
        
        category_data = [['Category', 'Total', 'Passed', 'Failed', 'Success Rate']]
        for category, stats in categories.items():
            success_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            category_data.append([
                category.title(),
                str(stats['total']),
                str(stats['passed']),
                str(stats['failed']),
                f"{success_rate:.1f}%"
            ])
        
        category_table = Table(category_data, colWidths=[1.2*inch, 0.8*inch, 0.8*inch, 0.8*inch, 1*inch])
        category_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(category_table)
        story.append(Spacer(1, 30))
        
        # Detailed Test Results
        story.append(Paragraph("Detailed Test Results", heading_style))
        
        # Failed tests first
        failed_tests = [tc for tc in test_cases if tc.status == 'failed']
        if failed_tests:
            story.append(Paragraph("Failed Tests Analysis", ParagraphStyle('FailedHeader', parent=styles['Heading3'], textColor=colors.red)))
            
            # Group failures by category
            failure_categories = {}
            for tc in failed_tests:
                if hasattr(tc, 'failureDetails') and tc.failureDetails:
                    category = tc.failureDetails.category
                else:
                    # Fallback to parsing from actualResult
                    if tc.actualResult and '❌' in tc.actualResult:
                        parts = tc.actualResult.split(':', 1)
                        category = parts[0].replace('❌', '').strip() if len(parts) > 1 else "UNKNOWN ERROR"
                    else:
                        category = "UNKNOWN ERROR"
                
                if category not in failure_categories:
                    failure_categories[category] = []
                failure_categories[category].append(tc)
            
            # Display failure summary by category
            story.append(Paragraph("Failure Summary by Type", styles['Heading4']))
            failure_summary_data = [['Failure Type', 'Count', 'Percentage']]
            for category, tests in failure_categories.items():
                percentage = (len(tests) / len(failed_tests) * 100)
                failure_summary_data.append([
                    category,
                    str(len(tests)),
                    f"{percentage:.1f}%"
                ])
            
            failure_summary_table = Table(failure_summary_data, colWidths=[2*inch, 1*inch, 1*inch])
            failure_summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.red),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(failure_summary_table)
            story.append(Spacer(1, 20))
            
            # Detailed failure information
            story.append(Paragraph("Detailed Failure Information", styles['Heading4']))
            
            for tc in failed_tests:
                story.append(Paragraph(f"<b>{tc.title}</b>", styles['Normal']))
                story.append(Paragraph(f"Category: {tc.category.title()}", styles['Normal']))
                story.append(Paragraph(f"Expected: {tc.expectedResult}", styles['Normal']))
                
                if hasattr(tc, 'failureDetails') and tc.failureDetails:
                    story.append(Paragraph(f"<font color='red'>Failure Type: {tc.failureDetails.category}</font>", styles['Normal']))
                    story.append(Paragraph(f"<font color='red'>Reason: {tc.failureDetails.reason}</font>", styles['Normal']))
                    if tc.failureDetails.suggestedFix:
                        story.append(Paragraph(f"<font color='blue'>Suggested Fix: {tc.failureDetails.suggestedFix}</font>", styles['Normal']))
                else:
                    story.append(Paragraph(f"<font color='red'>Result: {tc.actualResult}</font>", styles['Normal']))
                
                story.append(Spacer(1, 10))
        
        # Passed tests
        passed_tests = [tc for tc in test_cases if tc.status == 'passed']
        if passed_tests:
            story.append(Paragraph("Passed Tests", ParagraphStyle('PassedHeader', parent=styles['Heading3'], textColor=colors.green)))
            
            for tc in passed_tests[:10]:  # Limit to first 10 to save space
                story.append(Paragraph(f"<b>{tc.title}</b> - <font color='green'>PASSED</font>", styles['Normal']))
                story.append(Spacer(1, 5))
            
            if len(passed_tests) > 10:
                story.append(Paragraph(f"... and {len(passed_tests) - 10} more passed tests", styles['Normal']))
        
        doc.build(story)
    
    async def _generate_csv_report(self, test_cases: List[TestCase], execution_id: str):
        """Generate CSV report"""
        filename = f"test-report-{execution_id}.csv"
        filepath = os.path.join(self.reports_dir, filename)
        
        # Prepare data for CSV
        csv_data = []
        for tc in test_cases:
            row = {
                'Test ID': tc.id,
                'Title': tc.title,
                'Description': tc.description,
                'Category': tc.category,
                'Status': tc.status,
                'Expected Result': tc.expectedResult,
                'Actual Result': tc.actualResult or '',
                'Steps': ' | '.join(tc.steps)
            }
            
            # Add failure details if available
            if tc.status == 'failed' and hasattr(tc, 'failureDetails') and tc.failureDetails:
                row['Failure Category'] = tc.failureDetails.category
                row['Failure Reason'] = tc.failureDetails.reason
                row['Error Type'] = tc.failureDetails.errorType
                row['Suggested Fix'] = tc.failureDetails.suggestedFix or ''
                row['Page State'] = tc.failureDetails.pageState or ''
            else:
                row['Failure Category'] = ''
                row['Failure Reason'] = ''
                row['Error Type'] = ''
                row['Suggested Fix'] = ''
                row['Page State'] = ''
            
            csv_data.append(row)
        
        # Write to CSV
        df = pd.DataFrame(csv_data)
        df.to_csv(filepath, index=False)
        
        # Also create a summary CSV
        summary_filename = f"test-summary-{execution_id}.csv"
        summary_filepath = os.path.join(self.reports_dir, summary_filename)
        
        # Category summary
        categories = {}
        for tc in test_cases:
            if tc.category not in categories:
                categories[tc.category] = {'total': 0, 'passed': 0, 'failed': 0}
            categories[tc.category]['total'] += 1
            if tc.status == 'passed':
                categories[tc.category]['passed'] += 1
            else:
                categories[tc.category]['failed'] += 1
        
        summary_data = []
        for category, stats in categories.items():
            success_rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            summary_data.append({
                'Category': category,
                'Total': stats['total'],
                'Passed': stats['passed'],
                'Failed': stats['failed'],
                'Success Rate (%)': round(success_rate, 1)
            })
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_csv(summary_filepath, index=False)
    
    async def get_report_path(self, execution_id: str, format: str) -> str:
        """Get the path to a generated report"""
        filename = f"test-report-{execution_id}.{format}"
        return os.path.join(self.reports_dir, filename)
    
    def cleanup_old_reports(self, days_old: int = 7):
        """Clean up reports older than specified days"""
        import time
        current_time = time.time()
        
        for filename in os.listdir(self.reports_dir):
            filepath = os.path.join(self.reports_dir, filename)
            file_time = os.path.getctime(filepath)
            
            if (current_time - file_time) > (days_old * 24 * 3600):
                try:
                    os.remove(filepath)
                except:
                    pass
