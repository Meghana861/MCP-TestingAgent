"""
Minimal Testing Agent API for Universal Analyzer Testing
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import asyncio

# Simple request/response models
class AnalyzeRequest(BaseModel):
    url: str

class TestCaseSimple(BaseModel):
    id: str
    title: str
    description: str
    category: str
    priority: str

class AnalyzeResponse(BaseModel):
    success: bool
    message: str
    test_cases: List[TestCaseSimple]
    count: int

# Create FastAPI app
app = FastAPI(title="Minimal Testing Agent API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import universal analyzer
from services.universal_real_analyzer import create_universal_analyzer

# Create analyzer instance
universal_analyzer = create_universal_analyzer()

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Minimal Testing Agent API is running"}

@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_website(request: AnalyzeRequest):
    """Analyze website using Universal Analyzer"""
    try:
        print(f"🌐 Analyzing website: {request.url}")
        
        # Use Universal Analyzer
        test_cases = await universal_analyzer.analyze_any_website(request.url)
        
        # Convert to simple format
        simple_test_cases = []
        for tc in test_cases:
            simple_test_cases.append(TestCaseSimple(
                id=tc.id,
                title=tc.title,
                description=tc.description,
                category=tc.category,
                priority=getattr(tc, 'priority', 'Medium')
            ))
        
        return AnalyzeResponse(
            success=True,
            message=f"Successfully generated {len(simple_test_cases)} test cases",
            test_cases=simple_test_cases,
            count=len(simple_test_cases)
        )
        
    except Exception as e:
        print(f"❌ Error in analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Error in analysis: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
