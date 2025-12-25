"""
Simple FastAPI test to verify basic functionality
"""
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI()

class TestRequest(BaseModel):
    url: str

class TestResponse(BaseModel):
    success: bool
    message: str
    test_count: int

@app.post("/analyze-website")
async def analyze_website_simple(request: TestRequest):
    try:
        print(f"🔍 Received request for: {request.url}")
        
        # Simple test - just return success
        return TestResponse(
            success=True,
            message=f"Successfully analyzed {request.url}",
            test_count=42
        )
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return TestResponse(
            success=False,
            message=f"Error: {str(e)}",
            test_count=0
        )

if __name__ == "__main__":
    print("🚀 Starting simple test server...")
    uvicorn.run(app, host="0.0.0.0", port=9002)
