#!/usr/bin/env python3
"""
Minimal test server to check website analysis API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import sys
import os

# Add the backend directory to sys.path for imports
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.append(backend_path)

class AnalyzeRequest(BaseModel):
    url: str

# Create FastAPI app
app = FastAPI(title="Test API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import only what we need for website analysis
from services.website_analyzer import WebsiteAnalyzer

# Create analyzer instance
website_analyzer = WebsiteAnalyzer()

@app.post("/analyze-website")
async def analyze_website(request: AnalyzeRequest):
    """Test endpoint for website analysis"""
    try:
        print(f"[TEST API] Analyzing website: {request.url}")
        
        # Analyze website
        test_cases = await website_analyzer.analyze_website(request.url)
        
        # Convert TestCase objects to dictionaries for JSON response
        test_cases_dict = []
        for tc in test_cases:
            test_cases_dict.append({
                'id': tc.id,
                'title': tc.title,
                'description': tc.description,
                'category': tc.category,
                'steps': tc.steps,
                'expectedResult': tc.expectedResult,
                'status': tc.status,
                'priority': getattr(tc, 'priority', 'Medium')
            })
        
        print(f"[TEST API] Generated {len(test_cases_dict)} test cases")
        
        return {
            "success": True,
            "testCases": test_cases_dict,
            "message": f"Successfully analyzed website and generated {len(test_cases_dict)} test cases"
        }
        
    except Exception as e:
        print(f"[TEST API] Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "testCases": [],
            "message": f"Error analyzing website: {str(e)}"
        }

@app.get("/")
async def root():
    return {"message": "Test API is running", "endpoints": ["/analyze-website"]}

if __name__ == "__main__":
    print("🚀 Starting Test API Server...")
    print("📡 Endpoints available:")
    print("   GET  /")
    print("   POST /analyze-website")
    print("")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
