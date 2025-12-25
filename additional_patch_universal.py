"""
Additional patch for remaining category issues
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def additional_patch():
    """Additional patch for remaining category issues"""
    
    # Read the original file
    file_path = r"c:\Users\Meghana Nemani\Documents\MCP Testing-Agent\backend\services\universal_real_analyzer.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Additional fixes for remaining category issues
    additional_replacements = [
        ('category="accessibility"', 'category="ui"'),
        ('category="usability"', 'category="ui"'),
        ('category="seo"', 'category="functional"'),
        ('category="analytics"', 'category="functional"'),
        ('category="cookies"', 'category="functional"'),
        ('category="gdpr"', 'category="functional"'),
        ('category="mobile"', 'category="ui"'),
        ('category="tablet"', 'category="ui"'),
        ('category="desktop"', 'category="ui"'),
        ('category="loading"', 'category="performance"'),
        ('category="speed"', 'category="performance"'),
        ('category="network"', 'category="performance"'),
        ('category="javascript"', 'category="functional"'),
        ('category="css"', 'category="ui"'),
        ('category="html"', 'category="ui"'),
        ('category="api"', 'category="functional"'),
        ('category="integration"', 'category="functional"'),
        ('category="database"', 'category="functional"'),
        ('category="server"', 'category="functional"'),
        ('category="client"', 'category="functional"'),
        # Catch any remaining non-conforming categories
        ('category="general"', 'category="functional"'),
        ('category="other"', 'category="functional"'),
        ('category="misc"', 'category="functional"'),
        ('category="unknown"', 'category="functional"'),
    ]
    
    for old, new in additional_replacements:
        content = content.replace(old, new)
    
    # Write the patched content back
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Additional universal analyzer patch applied!")
    print("   Fixed remaining category validation issues")

if __name__ == "__main__":
    additional_patch()
