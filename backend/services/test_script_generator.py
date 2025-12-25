import os
import json
import uuid
from typing import List, Dict, Any
from urllib.parse import urlparse
from datetime import datetime
from models.schemas import TestCase, UserStory

class TestScriptGenerator:
    """Service for generating and storing test scripts based on test cases"""
    
    def __init__(self):
        self.scripts_base_dir = "generated_scripts"
        self.supported_frameworks = ["selenium", "playwright", "cypress"]
        
    async def generate_and_store_scripts(self, test_cases: List[TestCase], url: str, framework: str = "selenium") -> Dict[str, Any]:
        """Generate test scripts and store them in organized folders"""
        
        # Create directory structure based on URL
        website_folder = self._create_website_folder(url)
        
        # Generate scripts for each framework
        results = {
            "website_folder": website_folder,
            "generated_scripts": [],
            "framework": framework,
            "total_test_cases": len(test_cases)
        }
        
        for test_case in test_cases:
            script_info = await self._generate_test_script(test_case, website_folder, framework)
            results["generated_scripts"].append(script_info)
        
        # Generate test suite runner
        suite_runner = await self._generate_test_suite_runner(test_cases, website_folder, framework)
        results["suite_runner"] = suite_runner
        
        # Generate configuration files
        config_files = await self._generate_config_files(test_cases, website_folder, url, framework)
        results["config_files"] = config_files
        
        return results
    
    def _create_website_folder(self, url: str) -> str:
        """Create organized folder structure based on website URL"""
        
        # Parse URL to create meaningful folder name
        parsed_url = urlparse(url)
        domain = parsed_url.netloc.replace('www.', '') if parsed_url.netloc else 'unknown'
        
        # Clean domain name for folder (use website URL as main folder name)
        clean_domain = ''.join(c for c in domain if c.isalnum() or c in ('-', '_', '.'))
        
        # Create timestamp-based execution subfolder
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        execution_id = f"execution_{timestamp}"
        
        # Main folder is the clean website domain
        main_website_folder = os.path.join(self.scripts_base_dir, clean_domain)
        
        # Execution-specific subfolder with timestamp
        website_folder = os.path.join(main_website_folder, execution_id)
        
        # Create directory structure
        folders_to_create = [
            main_website_folder,
            website_folder,
            os.path.join(website_folder, "test_cases"),
            os.path.join(website_folder, "test_suites"),
            os.path.join(website_folder, "config"),
            os.path.join(website_folder, "reports"),
            os.path.join(website_folder, "utils")
        ]
        
        for folder in folders_to_create:
            os.makedirs(folder, exist_ok=True)
        
        # Store website URL and execution info in the main folder
        self._create_website_info_file(main_website_folder, url, execution_id)
        
        return website_folder
    
    def _create_website_info_file(self, main_website_folder: str, url: str, execution_id: str) -> None:
        """Create website information file in the main website folder"""
        
        info_file_path = os.path.join(main_website_folder, "website_info.json")
        
        # Load existing info or create new
        website_info = {
            "website_url": url,
            "created_date": datetime.now().isoformat(),
            "executions": []
        }
        
        if os.path.exists(info_file_path):
            try:
                with open(info_file_path, 'r', encoding='utf-8') as f:
                    website_info = json.load(f)
            except:
                pass  # Use default info if file is corrupted
        
        # Add current execution
        website_info["executions"].append({
            "execution_id": execution_id,
            "timestamp": datetime.now().isoformat(),
            "url": url
        })
        
        # Write updated info
        with open(info_file_path, 'w', encoding='utf-8') as f:
            json.dump(website_info, f, indent=2, ensure_ascii=False)
    
    async def _generate_test_script(self, test_case: TestCase, website_folder: str, framework: str) -> Dict[str, Any]:
        """Generate individual test script"""
        
        script_content = ""
        file_extension = ""
        
        if framework == "selenium":
            script_content = self._generate_selenium_script(test_case)
            file_extension = ".py"
        elif framework == "playwright":
            script_content = self._generate_playwright_script(test_case)
            file_extension = ".py"
        elif framework == "cypress":
            script_content = self._generate_cypress_script(test_case)
            file_extension = ".js"
        
        # Clean test case title for filename
        clean_title = ''.join(c for c in test_case.title if c.isalnum() or c in ('-', '_', ' ')).replace(' ', '_')
        filename = f"test_{clean_title}_{test_case.id[:8]}{file_extension}"
        
        script_path = os.path.join(website_folder, "test_cases", filename)
        
        # Write script to file
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        return {
            "test_case_id": test_case.id,
            "test_case_title": test_case.title,
            "script_path": script_path,
            "filename": filename,
            "framework": framework,
            "category": test_case.category
        }
    
    def _generate_selenium_script(self, test_case: TestCase) -> str:
        """Generate Selenium Python test script"""
        
        script = f'''"""
Test Case: {test_case.title}
Description: {test_case.description}
Category: {test_case.category}
Generated: {datetime.now().isoformat()}
"""

import unittest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.options import Options

class Test{test_case.title.replace(' ', '').replace('-', '').replace('_', '')}(unittest.TestCase):
    
    def setUp(self):
        """Set up test environment"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Remove for GUI testing
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, 10)
    
    def tearDown(self):
        """Clean up after test"""
        if self.driver:
            self.driver.quit()
    
    def test_{test_case.title.lower().replace(' ', '_').replace('-', '_')}(self):
        """
        Test: {test_case.title}
        Expected Result: {test_case.expectedResult}
        """
        try:
            # Test steps from test case
'''
        
        for i, step in enumerate(test_case.steps, 1):
            script += f'''            # Step {i}: {step}
            self._execute_step_{i}()
            
'''
        
        script += f'''            
            # Verify expected result
            self._verify_expected_result()
            
        except Exception as e:
            self.fail(f"Test failed: {{str(e)}}")
    
'''
        
        # Add step methods
        for i, step in enumerate(test_case.steps, 1):
            script += f'''    def _execute_step_{i}(self):
        """Execute: {step}"""
        # TODO: Implement step logic
        pass
    
'''
        
        script += f'''    def _verify_expected_result(self):
        """Verify: {test_case.expectedResult}"""
        # TODO: Implement verification logic
        pass

if __name__ == "__main__":
    unittest.main()
'''
        
        return script
    
    def _generate_playwright_script(self, test_case: TestCase) -> str:
        """Generate Playwright Python test script"""
        
        script = f'''"""
Test Case: {test_case.title}
Description: {test_case.description}
Category: {test_case.category}
Generated: {datetime.now().isoformat()}
"""

import asyncio
from playwright.async_api import async_playwright
import pytest

class Test{test_case.title.replace(' ', '').replace('-', '').replace('_', '')}:
    
    @pytest.mark.asyncio
    async def test_{test_case.title.lower().replace(' ', '_').replace('-', '_')}(self):
        """
        Test: {test_case.title}
        Expected Result: {test_case.expectedResult}
        """
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
'''
        
        for i, step in enumerate(test_case.steps, 1):
            script += f'''                # Step {i}: {step}
                await self._execute_step_{i}(page)
                
'''
        
        script += f'''                
                # Verify expected result
                await self._verify_expected_result(page)
                
            finally:
                await browser.close()
    
'''
        
        # Add step methods
        for i, step in enumerate(test_case.steps, 1):
            script += f'''    async def _execute_step_{i}(self, page):
        """Execute: {step}"""
        # TODO: Implement step logic
        pass
    
'''
        
        script += f'''    async def _verify_expected_result(self, page):
        """Verify: {test_case.expectedResult}"""
        # TODO: Implement verification logic
        pass
'''
        
        return script
    
    def _generate_cypress_script(self, test_case: TestCase) -> str:
        """Generate Cypress JavaScript test script"""
        
        script = f'''/**
 * Test Case: {test_case.title}
 * Description: {test_case.description}
 * Category: {test_case.category}
 * Generated: {datetime.now().isoformat()}
 */

describe('{test_case.title}', () => {{
    
    beforeEach(() => {{
        // Setup before each test
        cy.viewport(1280, 720);
    }});
    
    it('{test_case.title.lower().replace(' ', '_').replace('-', '_')}', () => {{
        // Test: {test_case.title}
        // Expected Result: {test_case.expectedResult}
        
'''
        
        for i, step in enumerate(test_case.steps, 1):
            script += f'''        // Step {i}: {step}
        executeStep{i}();
        
'''
        
        script += f'''        
        // Verify expected result
        verifyExpectedResult();
    }});
    
'''
        
        # Add step functions
        for i, step in enumerate(test_case.steps, 1):
            script += f'''    function executeStep{i}() {{
        // Execute: {step}
        // TODO: Implement step logic
    }}
    
'''
        
        script += f'''    function verifyExpectedResult() {{
        // Verify: {test_case.expectedResult}
        // TODO: Implement verification logic
    }}
}});
'''
        
        return script
    
    async def _generate_test_suite_runner(self, test_cases: List[TestCase], website_folder: str, framework: str) -> Dict[str, str]:
        """Generate test suite runner script"""
        
        if framework == "selenium":
            content = self._generate_selenium_suite_runner(test_cases)
            filename = "run_test_suite.py"
        elif framework == "playwright":
            content = self._generate_playwright_suite_runner(test_cases)
            filename = "run_test_suite.py"
        elif framework == "cypress":
            content = self._generate_cypress_suite_runner(test_cases)
            filename = "run_test_suite.js"
        
        suite_path = os.path.join(website_folder, "test_suites", filename)
        
        with open(suite_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "path": suite_path,
            "filename": filename,
            "framework": framework
        }
    
    def _generate_selenium_suite_runner(self, test_cases: List[TestCase]) -> str:
        """Generate Selenium test suite runner"""
        
        imports = []
        test_classes = []
        
        for test_case in test_cases:
            clean_title = test_case.title.replace(' ', '').replace('-', '').replace('_', '')
            class_name = f"Test{clean_title}"
            module_name = f"test_{test_case.title.lower().replace(' ', '_').replace('-', '_')}_{test_case.id[:8]}"
            
            imports.append(f"from test_cases.{module_name} import {class_name}")
            test_classes.append(class_name)
        
        content = f'''"""
Test Suite Runner for Selenium Tests
Generated: {datetime.now().isoformat()}
Total Test Cases: {len(test_cases)}
"""

import unittest
import sys
import os

# Add test_cases directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import all test classes
{chr(10).join(imports)}

def create_test_suite():
    """Create and return test suite"""
    suite = unittest.TestSuite()
    
    # Add all test classes
    test_classes = [
        {', '.join(test_classes)}
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    return suite

if __name__ == "__main__":
    # Run the test suite
    runner = unittest.TextTestRunner(verbosity=2)
    suite = create_test_suite()
    result = runner.run(suite)
    
    # Exit with error code if tests failed
    if not result.wasSuccessful():
        sys.exit(1)
'''
        
        return content
    
    def _generate_playwright_suite_runner(self, test_cases: List[TestCase]) -> str:
        """Generate Playwright test suite runner"""
        
        return f'''"""
Test Suite Runner for Playwright Tests
Generated: {datetime.now().isoformat()}
Total Test Cases: {len(test_cases)}
"""

import subprocess
import sys
import os

def run_tests():
    """Run all Playwright tests"""
    test_dir = os.path.join(os.path.dirname(__file__), '..', 'test_cases')
    
    # Run pytest with Playwright
    cmd = [
        sys.executable, "-m", "pytest",
        test_dir,
        "-v",
        "--tb=short",
        "--html=../reports/playwright_report.html"
    ]
    
    try:
        result = subprocess.run(cmd, check=False, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
        return result.returncode
    except Exception as e:
        print(f"Error running tests: {{e}}")
        return 1

if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)
'''
    
    def _generate_cypress_suite_runner(self, test_cases: List[TestCase]) -> str:
        """Generate Cypress test suite runner"""
        
        return f'''/**
 * Test Suite Runner for Cypress Tests
 * Generated: {datetime.now().isoformat()}
 * Total Test Cases: {len(test_cases)}
 */

const {{ exec }} = require('child_process');
const path = require('path');

function runTests() {{
    const testDir = path.join(__dirname, '..', 'test_cases');
    
    // Run Cypress tests
    const cmd = `npx cypress run --spec "${{testDir}}/**/*.js" --reporter html --reporter-options "output=../reports/cypress_report.html"`;
    
    exec(cmd, (error, stdout, stderr) => {{
        if (error) {{
            console.error(`Error: ${{error}}`);
            process.exit(1);
        }}
        
        console.log(stdout);
        if (stderr) {{
            console.error(`Stderr: ${{stderr}}`);
        }}
        
        console.log('All tests completed');
    }});
}}

if (require.main === module) {{
    runTests();
}}

module.exports = {{ runTests }};
'''
    
    async def _generate_config_files(self, test_cases: List[TestCase], website_folder: str, url: str, framework: str) -> List[Dict[str, str]]:
        """Generate configuration files for the test framework"""
        
        config_files = []
        
        if framework == "selenium":
            # Generate pytest.ini
            pytest_config = f'''[tool:pytest]
testpaths = test_cases
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short --html=reports/selenium_report.html --self-contained-html
'''
            
            pytest_path = os.path.join(website_folder, "config", "pytest.ini")
            with open(pytest_path, 'w') as f:
                f.write(pytest_config)
            
            config_files.append({"path": pytest_path, "filename": "pytest.ini", "type": "pytest_config"})
            
            # Generate requirements.txt
            requirements = '''selenium>=4.0.0
pytest>=7.0.0
pytest-html>=3.0.0
webdriver-manager>=3.8.0
'''
            
            req_path = os.path.join(website_folder, "requirements.txt")
            with open(req_path, 'w') as f:
                f.write(requirements)
            
            config_files.append({"path": req_path, "filename": "requirements.txt", "type": "dependencies"})
        
        elif framework == "playwright":
            # Generate playwright.config.js
            playwright_config = f'''const {{ defineConfig, devices }} = require('@playwright/test');

module.exports = defineConfig({{
  testDir: './test_cases',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: [
    ['html', {{ outputFolder: 'reports/playwright-report' }}],
    ['json', {{ outputFile: 'reports/results.json' }}]
  ],
  use: {{
    baseURL: '{url}',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  }},
  projects: [
    {{
      name: 'chromium',
      use: {{ ...devices['Desktop Chrome'] }},
    }},
    {{
      name: 'firefox',
      use: {{ ...devices['Desktop Firefox'] }},
    }},
    {{
      name: 'webkit',
      use: {{ ...devices['Desktop Safari'] }},
    }},
  ],
}});
'''
            
            config_path = os.path.join(website_folder, "config", "playwright.config.js")
            with open(config_path, 'w') as f:
                f.write(playwright_config)
            
            config_files.append({"path": config_path, "filename": "playwright.config.js", "type": "playwright_config"})
        
        elif framework == "cypress":
            # Generate cypress.config.js
            cypress_config = f'''const {{ defineConfig }} = require('cypress')

module.exports = defineConfig({{
  e2e: {{
    baseUrl: '{url}',
    specPattern: 'test_cases/**/*.js',
    supportFile: false,
    video: true,
    screenshotOnRunFailure: true,
    reporter: 'mochawesome',
    reporterOptions: {{
      reportDir: 'reports',
      overwrite: false,
      html: true,
      json: true
    }}
  }},
}})
'''
            
            config_path = os.path.join(website_folder, "config", "cypress.config.js")
            with open(config_path, 'w') as f:
                f.write(cypress_config)
            
            config_files.append({"path": config_path, "filename": "cypress.config.js", "type": "cypress_config"})
        
        # Generate README.md
        readme_content = f'''# Test Scripts for {urlparse(url).netloc}

## Overview
This directory contains automated test scripts generated for {url}.

**Generated:** {datetime.now().isoformat()}
**Framework:** {framework.title()}
**Total Test Cases:** {len(test_cases)}

## Directory Structure
```
├── test_cases/          # Individual test case scripts
├── test_suites/         # Test suite runners
├── config/              # Configuration files
├── reports/             # Test execution reports
└── utils/               # Utility scripts and helpers
```

## Test Categories
'''
        
        # Add test case breakdown by category
        categories = {}
        for test_case in test_cases:
            if test_case.category not in categories:
                categories[test_case.category] = []
            categories[test_case.category].append(test_case.title)
        
        for category, tests in categories.items():
            readme_content += f"\n### {category.title()} Tests ({len(tests)})\n"
            for test in tests:
                readme_content += f"- {test}\n"
        
        readme_content += f'''
## How to Run Tests

### Prerequisites
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running Individual Tests
Navigate to the test_cases directory and run specific test files.

### Running Test Suite
Execute the test suite runner:
```bash
cd test_suites
python run_test_suite.py
```

### Reports
Test execution reports will be generated in the `reports/` directory.

## Notes
- These scripts are auto-generated and may require customization
- Update locators and assertions based on actual application elements
- Consider adding proper waits and error handling
'''
        
        readme_path = os.path.join(website_folder, "README.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        config_files.append({"path": readme_path, "filename": "README.md", "type": "documentation"})
        
        return config_files

    async def generate_scripts_from_user_stories(self, user_stories: List[UserStory], url: str, framework: str = "selenium") -> Dict[str, Any]:
        """Generate test scripts directly from user stories"""
        
        # Convert user stories to test cases first
        test_cases = []
        for story in user_stories:
            # Create test cases based on acceptance criteria
            for i, criteria in enumerate(story.acceptanceCriteria):
                test_case = TestCase(
                    id=str(uuid.uuid4()),
                    title=f"{story.title} - Acceptance Criteria {i+1}",
                    description=f"User Story: {story.description}\\nAcceptance Criteria: {criteria}",
                    steps=[
                        "Navigate to the application",
                        f"Execute scenario: {criteria}",
                        "Verify the expected outcome"
                    ],
                    expectedResult=criteria,
                    category=story.category
                )
                test_cases.append(test_case)
        
        # Generate scripts using existing method
        return await self.generate_and_store_scripts(test_cases, url, framework)
