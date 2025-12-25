from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import socketio
from typing import List, Dict, Any
import json
import asyncio
import uuid
import logging
from datetime import datetime
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from models.schemas import (
    AnalyzeWebsiteRequest, 
    ExecuteTestsRequest, 
    TestCaseResponse,
    UploadBRDResponse,
    AnalyzeWebsiteResponse,
    ExecuteTestsResponse
)
from services.brd_analyzer import BRDAnalyzer
from services.website_analyzer import WebsiteAnalyzer
from services.test_executor import TestExecutor
from services.selenium_test_executor import SeleniumTestExecutor
from services.report_generator import ReportGenerator
from services.mcp_orchestrator import MCPOrchestrator

# Socket.IO setup
sio = socketio.AsyncServer(
    cors_allowed_origins="*",
    async_mode='asgi',
    logger=True,
    engineio_logger=True
)

# Create FastAPI app
app = FastAPI(title="Testing Agent API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Combine Socket.IO with FastAPI
socket_app = socketio.ASGIApp(sio, app)

# Initialize services
brd_analyzer = BRDAnalyzer()
website_analyzer = WebsiteAnalyzer()
test_executor = TestExecutor()  # Keep for backward compatibility

# Try to initialize Selenium executor
try:
    from services.selenium_test_executor import SeleniumTestExecutor
    selenium_executor = SeleniumTestExecutor()
    print("[DEBUG] Selenium executor initialized successfully")
    USE_SELENIUM = True
except Exception as e:
    print(f"[DEBUG] Selenium executor initialization failed: {e}")
    selenium_executor = None
    USE_SELENIUM = False

report_generator = ReportGenerator()
mcp_orchestrator = MCPOrchestrator()

# Socket.IO events
@sio.event
async def connect(sid, environ):
    print(f"Client {sid} connected")
    await sio.emit('log', {
        'id': f"{uuid.uuid4()}-{datetime.now().timestamp()}",
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        'level': 'info',
        'message': 'Connected to Testing Agent server',
        'agent': 'System'
    }, room=sid)

@sio.event
async def disconnect(sid):
    print(f"Client {sid} disconnected")

# Emit per-test-case result
async def emit_test_result(test_case, execution_id):
    """Emit test result via Socket.IO"""
    print(f"[DEBUG] emit_test_result called for test case: {test_case.id if hasattr(test_case, 'id') else 'unknown'}")
    print(f"[DEBUG] Test case status: {test_case.status if hasattr(test_case, 'status') else 'unknown'}")
    print(f"[DEBUG] Execution ID: {execution_id}")
    
    # Convert test_case to dict if it's a Pydantic model
    try:
        data = test_case.dict() if hasattr(test_case, 'dict') else dict(test_case)
        print(f"[DEBUG] Successfully converted test case to dict")
    except Exception as e:
        print(f"[DEBUG] Error converting test case to dict: {e}")
        data = test_case if isinstance(test_case, dict) else {}
    
    event_data = {
        'testCase': data,
        'executionId': execution_id
    }
    
    print(f"[DEBUG] About to emit 'test_result' event with data keys: {list(event_data.keys())}")
    
    try:
        await sio.emit('test_result', event_data)
        print(f"[DEBUG] Successfully emitted 'test_result' event")
    except Exception as e:
        print(f"[DEBUG] Error emitting 'test_result' event: {e}")
        import traceback
        print(f"[DEBUG] Traceback: {traceback.format_exc()}")

async def emit_log(message: str, level: str = "info", agent: str = "System"):
    """Emit log message to all connected clients"""
    log_data = {
        'id': f"{uuid.uuid4()}-{datetime.now().timestamp()}",
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        'level': level,
        'message': message,
        'agent': agent
    }
    await sio.emit('log', log_data)

async def emit_progress(current: int, total: int, stage: str):
    """Emit progress update to all connected clients"""
    percentage = (current / total * 100) if total > 0 else 0
    progress_data = {
        'current': current,
        'total': total,
        'percentage': round(percentage, 1),
        'stage': stage
    }
    await sio.emit('progress', progress_data)

async def emit_agent_status(agent_id: str, status: str, name: str, description: str):
    """Emit agent status update to all connected clients"""
    agent_data = {
        'id': agent_id,
        'name': name,
        'status': status,
        'description': description
    }
    await sio.emit('agent_status', agent_data)

# API Routes
@app.post("/upload-brd", response_model=UploadBRDResponse)
async def upload_brd(file: UploadFile = File(...)):
    """Upload and analyze BRD document"""
    try:
        await emit_log(f"Received BRD file: {file.filename}", "info", "Analyzer")
        await emit_agent_status("analyzer", "busy", "Analyzer", "Processing BRD document")
        
        # Read file content
        content = await file.read()
        
        # Analyze BRD
        test_cases = await brd_analyzer.analyze_brd(content, file.filename)
        
        await emit_agent_status("analyzer", "active", "Analyzer", "BRD analysis complete")
        await emit_log(f"Generated {len(test_cases)} test cases from BRD", "success", "Analyzer")
        
        return UploadBRDResponse(
            success=True,
            testCases=test_cases,
            message=f"Successfully analyzed BRD and generated {len(test_cases)} test cases"
        )
    
    except Exception as e:
        await emit_log(f"Error processing BRD: {str(e)}", "error", "Analyzer")
        raise HTTPException(status_code=500, detail=f"Error processing BRD: {str(e)}")

@app.post("/analyze-website", response_model=AnalyzeWebsiteResponse)
async def analyze_website(request: AnalyzeWebsiteRequest):
    """Analyze website and generate test cases"""
    try:
        await emit_log(f"Starting website analysis: {request.url}", "info", "Analyzer")
        await emit_agent_status("analyzer", "busy", "Analyzer", "Scanning website structure")
        
        # Analyze website
        test_cases = await website_analyzer.analyze_website(request.url)
        
        await emit_agent_status("analyzer", "active", "Analyzer", "Website analysis complete")
        await emit_agent_status("generator", "busy", "Generator", "Generating comprehensive test suite")
        
        await emit_log(f"Generated {len(test_cases)} test cases from website analysis", "success", "Generator")
        await emit_agent_status("generator", "active", "Generator", "Test case generation complete")
        
        return AnalyzeWebsiteResponse(
            success=True,
            testCases=test_cases,
            message=f"Successfully analyzed website and generated {len(test_cases)} test cases"
        )
        
    except Exception as e:
        await emit_log(f"Error analyzing website: {str(e)}", "error", "Analyzer")
        raise HTTPException(status_code=500, detail=f"Error analyzing website: {str(e)}")

@app.post("/execute-testcases", response_model=ExecuteTestsResponse)
async def execute_testcases(request: ExecuteTestsRequest):
    """Execute test cases using real Selenium browser automation when available"""
    try:
        execution_id = str(uuid.uuid4())
        
        print(f"[DEBUG] /execute-testcases endpoint called with {len(request.testCases)} test cases")
        print(f"[DEBUG] Execution ID: {execution_id}")
        print(f"[DEBUG] Selenium available: {USE_SELENIUM}")
        
        if USE_SELENIUM and selenium_executor is not None:
            print(f"[DEBUG] Using Selenium executor for real browser testing")
            
            await emit_log(f"Starting SELENIUM test execution with {len(request.testCases)} test cases", "info", "Executor")
            await emit_agent_status("executor", "busy", "Executor", f"Running real browser tests on {len(request.testCases)} test cases")
            
            # Execute tests using Selenium
            results = await selenium_executor.execute_tests(
                request.testCases, 
                execution_id,
                emit_log,
                emit_progress,
                emit_test_result
            )
            
            print(f"[DEBUG] selenium_executor.execute_tests() completed with {len(results)} results")
            
            await emit_agent_status("executor", "active", "Executor", "Selenium test execution complete")
        else:
            print(f"[DEBUG] Using simulation executor (Selenium unavailable)")
            
            await emit_log(f"Starting SIMULATION test execution with {len(request.testCases)} test cases", "info", "Executor")
            await emit_agent_status("executor", "busy", "Executor", f"Running simulated tests on {len(request.testCases)} test cases")
            
            # Execute tests using simulation
            results = await test_executor.execute_tests(
                request.testCases, 
                execution_id,
                emit_log,
                emit_progress,
                emit_test_result
            )
            
            print(f"[DEBUG] test_executor.execute_tests() completed with {len(results)} results")
            
            await emit_agent_status("executor", "active", "Executor", "Simulation test execution complete")
        
        await emit_agent_status("validator", "busy", "Validator", "Validating test results")
        
        print(f"[DEBUG] About to generate reports")
        
        # Generate reports
        await report_generator.generate_reports(results, execution_id)
        
        print(f"[DEBUG] Reports generated successfully")
        
        await emit_agent_status("validator", "active", "Validator", "Validation complete")
        
        execution_type = "Selenium" if USE_SELENIUM and selenium_executor is not None else "Simulation"
        await emit_log(f"{execution_type} test execution and validation completed", "success", "Validator")
        
        print(f"[DEBUG] Returning ExecuteTestsResponse with {len(results)} results")
        
        return ExecuteTestsResponse(
            success=True,
            results=results,
            executionId=execution_id
        )
        
    except Exception as e:
        print(f"[DEBUG] ERROR in execute_testcases: {str(e)}")
        print(f"[DEBUG] Exception type: {type(e)}")
        import traceback
        print(f"[DEBUG] Traceback: {traceback.format_exc()}")
        await emit_log(f"Error executing tests: {str(e)}", "error", "Executor")
        raise HTTPException(status_code=500, detail=f"Error executing tests: {str(e)}")

@app.get("/download-report/{execution_id}")
async def download_report(execution_id: str, format: str = "pdf"):
    """Download test execution report"""
    try:
        report_path = f"reports/test-report-{execution_id}.{format}"
        
        if not os.path.exists(report_path):
            raise HTTPException(status_code=404, detail="Report not found")
        
        return FileResponse(
            path=report_path,
            filename=f"test-report-{execution_id}.{format}",
            media_type=f"application/{format}"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading report: {str(e)}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    uvicorn.run(socket_app, host="0.0.0.0", port=9000)
