#!/usr/bin/env python3
"""
Simple backend server to test self-healing functionality
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from typing import List, Dict, Any
import uuid
import json
from datetime import datetime

app = FastAPI(title="Testing Agent API - Simple", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple test data storage
test_executions = {}

@app.get("/")
async def root():
    return {"message": "Testing Agent API - Simple version for debugging"}

@app.post("/execute-testcases")
async def execute_testcases(request: dict):
    """Execute test cases with self-healing simulation"""
    try:
        test_cases = request.get('testCases', [])
        execution_id = str(uuid.uuid4())
        
        print(f"🧪 Executing {len(test_cases)} test cases")
        
        results = []
        for test_case in test_cases:
            print(f"Processing test case: {test_case.get('title', 'Unknown')}")
            
            # Simulate step execution with self-healing
            steps = test_case.get('steps', [])
            processed_steps = []
            
            for step in steps:
                step_num = step.get('step', 1)
                action = step.get('action', '')
                target = step.get('target', '')
                
                print(f"  Step {step_num}: {action} on {target}")
                
                # Simulate failure for certain steps
                if step_num == 4 or 'invalid-selector' in target:
                    print(f"❌ Step {step_num} failed, attempting self-healing...")
                    
                    # Simulate self-healing attempts
                    healing_attempts = [
                        "Trying alternative selector: .search-button",
                        "Attempting CSS selector healing: button[type='submit']",
                        "Trying XPath strategy: //button[contains(@class, 'search')]"
                    ]
                    
                    processed_step = {
                        **step,
                        "status": "failed_after_healing",
                        "error_message": f"Element not found: {target}",
                        "selfHealingAttempted": True,
                        "selfHealingStatus": "failed",
                        "selfHealingSteps": healing_attempts,
                        "final_status": "failed"
                    }
                    
                    print(f"❌ Step {step_num} failed even after healing attempts")
                    
                elif "database" in action.lower() or "storage" in action.lower():
                    print(f"🧪 Executing step {step_num}: Check database and storage features")
                    
                    processed_step = {
                        **step,
                        "status": "passed",
                        "selfHealingAttempted": False,
                        "final_status": "passed"
                    }
                    
                    print(f"✅ Step {step_num} passed")
                    
                else:
                    # Normal successful step
                    processed_step = {
                        **step,
                        "status": "passed",
                        "selfHealingAttempted": False,
                        "final_status": "passed"
                    }
                    
                    print(f"✅ Step {step_num} passed")
                
                processed_steps.append(processed_step)
            
            # Determine overall test case status
            failed_steps = [s for s in processed_steps if s.get('status') == 'failed_after_healing']
            overall_status = "failed" if failed_steps else "passed"
            
            result = {
                **test_case,
                "status": overall_status,
                "steps": processed_steps,
                "executionTime": datetime.now().isoformat(),
                "selfHealingAttempted": any(s.get('selfHealingAttempted', False) for s in processed_steps),
                "healingSuccessRate": 0 if failed_steps else 100
            }
            
            results.append(result)
            print(f"📊 Test case '{test_case.get('title')}' completed with status: {overall_status}")
        
        # Store execution results
        test_executions[execution_id] = {
            "executionId": execution_id,
            "results": results,
            "timestamp": datetime.now().isoformat(),
            "totalTests": len(results),
            "passedTests": len([r for r in results if r['status'] == 'passed']),
            "failedTests": len([r for r in results if r['status'] == 'failed'])
        }
        
        print(f"🏁 Execution {execution_id} complete")
        
        return {
            "success": True,
            "results": results,
            "executionId": execution_id,
            "message": f"Executed {len(results)} test cases"
        }
        
    except Exception as e:
        print(f"❌ Error executing test cases: {e}")
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to execute test cases"
        }

@app.get("/execution-report/{execution_id}")
async def get_execution_report(execution_id: str):
    """Get detailed execution report for frontend"""
    try:
        if execution_id in test_executions:
            execution_data = test_executions[execution_id]
            
            # Create detailed report structure expected by frontend
            report = {
                "executionId": execution_id,
                "timestamp": execution_data["timestamp"],
                "summary": {
                    "totalTests": execution_data["totalTests"],
                    "passedTests": execution_data["passedTests"],
                    "failedTests": execution_data["failedTests"],
                    "successRate": (execution_data["passedTests"] / execution_data["totalTests"] * 100) if execution_data["totalTests"] > 0 else 0
                },
                "testCases": execution_data["results"],
                "selfHealingStats": {
                    "totalHealingAttempts": sum(1 for r in execution_data["results"] for s in r.get("steps", []) if s.get("selfHealingAttempted")),
                    "successfulHealing": sum(1 for r in execution_data["results"] for s in r.get("steps", []) if s.get("selfHealingAttempted") and s.get("status") == "passed"),
                    "failedHealing": sum(1 for r in execution_data["results"] for s in r.get("steps", []) if s.get("selfHealingAttempted") and s.get("status") == "failed_after_healing")
                }
            }
            
            return report
        else:
            return {
                "error": "Execution not found",
                "executionId": execution_id
            }
            
    except Exception as e:
        print(f"❌ Error getting execution report: {e}")
        return {
            "error": str(e),
            "executionId": execution_id
        }

@app.get("/unified-report/latest")
async def get_latest_unified_report():
    """Get the latest unified report"""
    try:
        if test_executions:
            latest_execution = max(test_executions.values(), key=lambda x: x["timestamp"])
            return latest_execution
        else:
            return {"message": "No executions found"}
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    print("🚀 Starting Simple Testing Agent API...")
    uvicorn.run(app, host="0.0.0.0", port=9000)
