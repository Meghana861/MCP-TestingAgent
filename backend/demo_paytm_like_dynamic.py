import asyncio
from services.advanced_website_analyzer import AdvancedWebsiteAnalyzer

async def run_demo():
    url = "https://paytm.com/"  # Example Paytm-like website
    analyzer = AdvancedWebsiteAnalyzer()
    test_cases = await analyzer.analyze_website_dynamic(url)
    print("\n=== Generated Medium/High-Level Test Cases ===\n")
    for i, tc in enumerate(test_cases, 1):
        print(f"Test Case {i}: {tc['title']}")
        print(f"  Category: {tc['category']}")
        print(f"  Complexity: {tc['complexity']}")
        print(f"  Steps:")
        for step in tc['steps']:
            print(f"    - {step}")
        print(f"  Expected Result: {tc['expectedResult']}")
        print(f"  Security Checks: {tc['security_checks']}")
        print(f"  Edge Cases: {tc['edge_cases']}")
        print(f"  Endpoints: {tc['endpoints']}")
        print(f"  Forms: {tc['forms']}")
        print("-")

if __name__ == "__main__":
    asyncio.run(run_demo())
