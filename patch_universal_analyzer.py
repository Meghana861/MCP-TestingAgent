"""
Quick fix to patch the universal analyzer TestCase generation
to match the correct schema requirements
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def patch_universal_analyzer():
    """Patch the universal analyzer to generate correct TestCase objects"""
    
    # Read the original file
    file_path = r"c:\Users\Meghana Nemani\Documents\MCP Testing-Agent\backend\services\universal_real_analyzer.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix all the field name issues
    replacements = [
        # Fix field names
        ('expected_result=', 'expectedResult='),
        ('category="ecommerce_product"', 'category="functional"'),
        ('category="ecommerce_search"', 'category="functional"'),
        ('category="ecommerce_cart"', 'category="functional"'),
        ('category="news_content"', 'category="functional"'),
        ('category="news_navigation"', 'category="ui"'),
        ('category="social_interaction"', 'category="functional"'),
        ('category="social_content"', 'category="functional"'),
        ('category="educational_navigation"', 'category="ui"'),
        ('category="educational_content"', 'category="functional"'),
        ('category="tech_demo"', 'category="functional"'),
        ('category="tech_documentation"', 'category="ui"'),
        ('category="business_navigation"', 'category="ui"'),
        ('category="business_content"', 'category="functional"'),
        ('category="entertainment_media"', 'category="functional"'),
        ('category="entertainment_interaction"', 'category="functional"'),
        ('category="healthcare_navigation"', 'category="ui"'),
        ('category="healthcare_content"', 'category="functional"'),
        ('category="government_navigation"', 'category="ui"'),
        ('category="government_content"', 'category="functional"'),
        ('category="navigation_menu"', 'category="ui"'),
        ('category="form_search_form"', 'category="functional"'),
        ('category="form_contact_form"', 'category="functional"'),
        ('category="form_login_form"', 'category="functional"'),
        ('category="form_newsletter_form"', 'category="functional"'),
        ('category="interactive_button"', 'category="functional"'),
        ('category="content_media"', 'category="functional"'),
        ('category="search_functionality"', 'category="functional"'),
        ('category="user_authentication"', 'category="security"'),
        ('category="shopping_cart"', 'category="functional"'),
        ('category="social_sharing"', 'category="functional"'),
        ('category="contact_forms"', 'category="functional"'),
        ('category="newsletter_signup"', 'category="functional"'),
        ('category="media_content"', 'category="functional"'),
        ('category="chat_support"', 'category="functional"'),
        ('category="performance_test"', 'category="performance"'),
        ('category="responsive_design"', 'category="ui"'),
        ('category="cross_browser"', 'category="ui"'),
        ('category="basic_functionality"', 'category="functional"'),
        
        # Fix priority values
        ('priority="high"', 'priority="High"'),
        ('priority="medium"', 'priority="Medium"'),
        ('priority="low"', 'priority="Basic"'),
        ('priority="edge"', 'priority="Edge"'),
        
        # Remove url parameter (not in TestCase schema)
        ('url=url,\n', ''),
        ('url=url, ', ''),
    ]
    
    for old, new in replacements:
        content = content.replace(old, new)
    
    # Special fix for missing expectedResult fields in some cases
    # Add expectedResult for basic test case pattern
    if 'expectedResult=' not in content[content.find('test_case = TestCase('):content.find('test_case = TestCase(') + 500]:
        # Find pattern and add expectedResult
        basic_pattern = '''test_case = TestCase(
                id=f"basic_{session_hash[:8]}_{counter}",
                title="Basic Website Functionality Test",
                description="Test basic website functionality and accessibility",
                steps=[
                    f"Navigate to {url}",
                    "Verify page loads successfully",
                    "Check for basic navigation elements",
                    "Verify responsive design",
                    "Test basic interaction"
                ],
                category="functional",
                priority="High"
            )'''
        
        basic_replacement = '''test_case = TestCase(
                id=f"basic_{session_hash[:8]}_{counter}",
                title="Basic Website Functionality Test",
                description="Test basic website functionality and accessibility",
                steps=[
                    f"Navigate to {url}",
                    "Verify page loads successfully",
                    "Check for basic navigation elements",
                    "Verify responsive design",
                    "Test basic interaction"
                ],
                expectedResult="Website should load successfully with functional navigation and responsive design",
                category="functional",
                priority="High"
            )'''
        
        content = content.replace(basic_pattern, basic_replacement)
    
    # Write the patched content back
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Universal analyzer patched successfully!")
    print("   Fixed TestCase field names and values to match schema requirements")

if __name__ == "__main__":
    patch_universal_analyzer()
