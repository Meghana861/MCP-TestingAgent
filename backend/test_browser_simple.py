"""
Simple browser test to debug Playwright issues
"""

import asyncio
from playwright.async_api import async_playwright

async def test_browser():
    try:
        print("Starting Playwright...")
        async with async_playwright() as p:
            print("Launching browser...")
            
            # Try different browser options
            browser = await p.chromium.launch(
                headless=True,  # Use headless for debugging
                args=["--no-sandbox", "--disable-dev-shm-usage"]
            )
            
            print("Creating page...")
            page = await browser.new_page()
            
            print("Navigating to test page...")
            await page.goto("https://example.com")
            
            print("Getting page title...")
            title = await page.title()
            print(f"Page title: {title}")
            
            await browser.close()
            print("Browser test successful!")
            return True
            
    except Exception as e:
        print(f"Browser test failed: {str(e)}")
        print(f"Error type: {type(e)}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_browser())
    print(f"Test result: {result}")
