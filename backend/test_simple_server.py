#!/usr/bin/env python3
"""
Simple server test to isolate the issue
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Simple Test Server")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Simple server is working!"}

@app.get("/health")
async def health():
    return {"status": "healthy", "message": "Server is running correctly"}

@app.post("/test-analyzer")
async def test_analyzer():
    """Test endpoint to verify basic functionality"""
    try:
        # Import test
        from services.website_analyzer import WebsiteAnalyzer
        analyzer = WebsiteAnalyzer()
        
        return {
            "success": True,
            "message": "Analyzer imported successfully",
            "analyzer_type": str(type(analyzer))
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to import analyzer"
        }

if __name__ == "__main__":
    print("🧪 Starting Simple Test Server")
    uvicorn.run(app, host="0.0.0.0", port=8001)
