#!/usr/bin/env python3
"""
Debug Self-Healing Test Script
Diagnoses why self-healing executions are failing
"""

import requests
import json
import time
from pprint import pprint

# Backend URL (using port 9000 for frontend compatibility)
BASE_URL = "http://localhost:9000"

def test_unified_session():
    """Test the unified session workflow"""
    print("🔍 Testing Unified Session Workflow...")
    
    # 1. Start unified session
    session_data = {
        "testCaseTitle": "Debug Self-Healing Test",
        "targetUrl": "https://flipkart.com",
        "browser": "chromium"
    }
    
    try:
        print("📝 Starting unified session...")
        response = requests.post(f"{BASE_URL}/start-unified-session", json=session_data)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                session_id = result.get('sessionId')
                print(f"✅ Session started successfully: {session_id}")
                return session_id
            else:
                print(f"❌ Session creation failed: {result.get('message')}")
                return None
        else:
            print(f"❌ HTTP Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception during session creation: {e}")
        return None

def test_advanced_healing():
    """Test the advanced healing endpoint"""
    print("\n🔧 Testing Advanced Healing Endpoint...")
    
    test_case = {
        "id": "debug_test_001",
        "title": "Debug Self-Healing Test",
        "description": "Test to debug self-healing failures",
        "steps": [
            {
                "step": 1,
                "action": "Navigate to Flipkart",
                "target": "https://flipkart.com",
                "description": "Open Flipkart website"
            },
            {
                "step": 2,
                "action": "Click search box",
                "target": "input[name='q']",
                "description": "Click on the search input field"
            },
            {
                "step": 3,
                "action": "Type search query",
                "target": "input[name='q']",
                "value": "laptop",
                "description": "Type 'laptop' in search box"
            },
            {
                "step": 4,
                "action": "Check database and storage features",
                "target": ".database-feature, .storage-info",
                "description": "Verify database and storage information is displayed"
            }
        ]
    }
    
    healing_data = {
        "testCase": test_case,
        "url": "https://flipkart.com",
        "executionId": f"debug_{int(time.time())}"
    }
    
    try:
        print("🧪 Executing advanced healing test...")
        response = requests.post(f"{BASE_URL}/execute-with-advanced-healing", json=healing_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Advanced healing response received:")
            pprint(result, depth=3)
            return result
        else:
            print(f"❌ HTTP Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception during advanced healing: {e}")
        return None

def test_live_website_healing():
    """Test the live website healing endpoint"""
    print("\n🌐 Testing Live Website Healing...")
    
    healing_data = {
        "url": "https://flipkart.com",
        "testType": "comprehensive",
        "healingEnabled": True
    }
    
    try:
        print("🌍 Executing live website healing...")
        response = requests.post(f"{BASE_URL}/execute-live-website-healing", json=healing_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Live healing response received:")
            pprint(result, depth=3)
            return result
        else:
            print(f"❌ HTTP Error {response.status_code}: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Exception during live healing: {e}")
        return None

def check_backend_health():
    """Check if backend services are healthy"""
    print("🏥 Checking Backend Health...")
    
    try:
        # Test basic health
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Backend responding: {response.status_code}")
        
        # Test docs endpoint
        docs_response = requests.get(f"{BASE_URL}/docs")
        print(f"✅ Docs available: {docs_response.status_code}")
        
        return True
        
    except Exception as e:
        print(f"❌ Backend health check failed: {e}")
        return False

def debug_self_healing_components():
    """Test individual self-healing components"""
    print("\n🔧 Debugging Self-Healing Components...")
    
    # Check if we can import and test components directly
    import sys
    import os
    
    # Add backend to path
    backend_path = r"C:\Users\Meghana Nemani\Documents\MCP Testing-Agent\backend"
    if backend_path not in sys.path:
        sys.path.append(backend_path)
    
    try:
        from services.intelligent_self_healer import IntelligentSelfHealer
        from services.real_time_evidence import RealTimeEvidenceCapture
        from services.enhanced_unified_model import enhanced_unified_model
        
        print("✅ Successfully imported self-healing components")
        
        # Test intelligent healer
        healer = IntelligentSelfHealer()
        print("✅ IntelligentSelfHealer instantiated")
        
        # Test evidence capture
        evidence = RealTimeEvidenceCapture()
        print("✅ RealTimeEvidenceCapture instantiated")
        
        # Test unified model
        test_session = enhanced_unified_model.create_session(
            session_id="debug_test",
            test_case_title="Component Debug Test",
            target_url="https://example.com"
        )
        print("✅ Enhanced unified model working")
        
        return True
        
    except Exception as e:
        print(f"❌ Component debug failed: {e}")
        import traceback
        print(f"📋 Traceback: {traceback.format_exc()}")
        return False

def main():
    """Main debug function"""
    print("🚀 Starting Self-Healing Debug Session...")
    print("=" * 60)
    
    # 1. Check backend health
    if not check_backend_health():
        print("❌ Backend health check failed. Stopping debug.")
        return
    
    # 2. Debug components
    debug_self_healing_components()
    
    # 3. Test unified session
    session_id = test_unified_session()
    
    # 4. Test advanced healing
    advanced_result = test_advanced_healing()
    
    # 5. Test live website healing
    live_result = test_live_website_healing()
    
    print("\n" + "=" * 60)
    print("🏁 Debug Session Complete")
    
    # Summary
    if session_id:
        print(f"✅ Unified session: {session_id}")
    else:
        print("❌ Unified session failed")
        
    if advanced_result:
        print("✅ Advanced healing worked")
    else:
        print("❌ Advanced healing failed")
        
    if live_result:
        print("✅ Live healing worked")
    else:
        print("❌ Live healing failed")

if __name__ == "__main__":
    main()
