"""
Website-based Test Script Organizer
Creates folders based on website URLs and stores test scripts in appropriate directories
"""

import os
import re
import urllib.parse
from datetime import datetime
from typing import List, Dict, Any

class WebsiteTestOrganizer:
    """Organizes test scripts by website URL"""
    
    def __init__(self, base_scripts_dir: str = "generated_scripts"):
        self.base_scripts_dir = base_scripts_dir
        self._ensure_base_directory()
    
    def _ensure_base_directory(self):
        """Ensure the base scripts directory exists"""
        if not os.path.exists(self.base_scripts_dir):
            os.makedirs(self.base_scripts_dir)
    
    def get_website_folder_name(self, url: str) -> str:
        """Extract a clean folder name from website URL"""
        try:
            # Parse the URL
            parsed_url = urllib.parse.urlparse(url)
            domain = parsed_url.netloc.lower()
            
            # Remove www. if present
            if domain.startswith('www.'):
                domain = domain[4:]
            
            # Clean the domain name for folder use
            folder_name = re.sub(r'[^\w\-_.]', '_', domain)
            
            # Handle common cases
            if 'flipkart' in folder_name:
                return 'flipkart'
            elif 'amazon' in folder_name:
                return 'amazon'
            elif 'paytm' in folder_name:
                return 'paytm'
            elif 'supabase' in folder_name:
                return 'supabase'
            elif 'github' in folder_name:
                return 'github'
            else:
                return folder_name
                
        except Exception as e:
            print(f"Error parsing URL {url}: {e}")
            return "unknown_website"
    
    def create_website_folder(self, url: str) -> str:
        """Create a folder for the specific website"""
        website_name = self.get_website_folder_name(url)
        website_folder = os.path.join(self.base_scripts_dir, website_name)
        
        if not os.path.exists(website_folder):
            os.makedirs(website_folder)
            print(f"Created website folder: {website_folder}")
        
        return website_folder
    
    def create_execution_folder(self, url: str, execution_id: str = None) -> str:
        """Create a timestamped execution folder within the website folder"""
        website_folder = self.create_website_folder(url)
        
        if execution_id is None:
            execution_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        execution_folder = os.path.join(website_folder, f"execution_{execution_id}")
        
        if not os.path.exists(execution_folder):
            os.makedirs(execution_folder)
            print(f"Created execution folder: {execution_folder}")
        
        return execution_folder
    
    def save_test_script(self, url: str, test_case: Dict[str, Any], script_content: str, execution_id: str = None) -> str:
        """Save a test script in the appropriate website folder"""
        execution_folder = self.create_execution_folder(url, execution_id)
        
        # Create a clean filename
        test_title = test_case.get('title', 'unknown_test')
        safe_title = re.sub(r'[^\w\s-]', '', test_title)
        safe_title = re.sub(r'[-\s]+', '_', safe_title).strip('_')
        
        category = test_case.get('category', 'general')
        filename = f"test_{category}_{safe_title}.py"
        
        # Ensure filename isn't too long
        if len(filename) > 100:
            filename = filename[:95] + ".py"
        
        filepath = os.path.join(execution_folder, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(script_content)
            print(f"Saved test script: {filepath}")
            return filepath
        except Exception as e:
            print(f"Error saving test script: {e}")
            return ""
    
    def create_summary_file(self, url: str, test_cases: List[Dict[str, Any]], execution_id: str = None) -> str:
        """Create a summary file for the test execution"""
        execution_folder = self.create_execution_folder(url, execution_id)
        
        summary_content = f"""# Test Execution Summary
Website: {url}
Execution ID: {execution_id or 'Unknown'}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Total Test Cases: {len(test_cases)}

## Test Cases Generated:
"""
        
        for i, test_case in enumerate(test_cases, 1):
            title = test_case.get('title', 'Unknown Test')
            category = test_case.get('category', 'unknown')
            description = test_case.get('description', 'No description')
            
            summary_content += f"""
{i}. **{title}** (Category: {category})
   Description: {description}
   Steps: {len(test_case.get('steps', []))}
"""
        
        summary_content += f"""
## Folder Structure:
- Website: {self.get_website_folder_name(url)}
- Execution: execution_{execution_id or datetime.now().strftime('%Y%m%d_%H%M%S')}
- Scripts: Individual .py files for each test case

## Usage:
1. Navigate to this folder
2. Install required dependencies: `pip install selenium pytest`
3. Run tests: `pytest test_*.py -v`
"""
        
        summary_file = os.path.join(execution_folder, "README.md")
        
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(summary_content)
            print(f"Created summary file: {summary_file}")
            return summary_file
        except Exception as e:
            print(f"Error creating summary file: {e}")
            return ""

# Global instance
website_organizer = WebsiteTestOrganizer()
