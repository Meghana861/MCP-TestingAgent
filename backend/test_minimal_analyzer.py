"""
Minimal test to isolate the backend issue
"""
import asyncio
import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_enhanced_analyzer():
    try:
        from services.enhanced_comprehensive_analyzer import EnhancedComprehensiveAnalyzer
        from models.schemas import AnalyzeWebsiteResponse
        
        print("✅ Imports successful")
        
        # Create analyzer
        analyzer = EnhancedComprehensiveAnalyzer()
        print("✅ Analyzer created")
        
        # Test analysis
        print("🔍 Starting analysis...")
        result = await analyzer.analyze_website('https://example.com')
        print(f"✅ Analysis complete: {len(result.testCases)} test cases")
        
        # Test response creation
        response = AnalyzeWebsiteResponse(
            success=True,
            testCases=result.testCases,
            message=f"Test complete! Generated {len(result.testCases)} test cases",
            analysisDetails={
                "url": "https://example.com",
                "testCasesGenerated": len(result.testCases),
                "discoveredEndpoints": len(result.discoveredEndpoints or []),
                "discoveredForms": len(result.discoveredForms or []),
                "analysisTime": result.analysisTime,
                "confidence": result.confidence,
                "coverageScore": result.coverageScore,
                "technologies": result.technologies or [],
                "frameworks": result.frameworks or [],
                "apiEndpoints": [{"url": ep.url, "method": ep.method} for ep in (result.discoveredEndpoints or [])],
                "securityHeaders": result.securityHeaders or {},
                "performanceIssues": result.performanceIssues or []
            }
        )
        print("✅ Response created successfully")
        print(f"📊 Response summary: {response.message}")
        
    except Exception as e:
        import traceback
        print(f"❌ Error: {e}")
        print(f"📋 Traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    asyncio.run(test_enhanced_analyzer())
