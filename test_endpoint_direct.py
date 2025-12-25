import requests
import json
import time

def test_dynamic_self_healing_endpoint():
    """Test the /execute-dynamic-self-healing endpoint"""
    print("🧪 Testing Dynamic Self-Healing Endpoint")
    print("=" * 50)
    
    # Backend URL
    base_url = "http://localhost:9001"
    endpoint = f"{base_url}/execute-dynamic-self-healing"
    
    # Test payload
    payload = {
        "test_url": "https://supabase.com"
    }
    
    print(f"📡 Sending POST request to: {endpoint}")
    print(f"📦 Payload: {json.dumps(payload, indent=2)}")
    
    try:
        # Send request
        start_time = time.time()
        response = requests.post(endpoint, json=payload, timeout=60)
        execution_time = time.time() - start_time
        
        print(f"⏱️ Request completed in {execution_time:.2f} seconds")
        print(f"📊 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Request successful!")
            
            # Parse response
            result = response.json()
            
            # Print summary
            print("\n📋 Response Summary:")
            print(f"  - Execution ID: {result.get('execution_id', 'N/A')}")
            print(f"  - Target URL: {result.get('target_url', 'N/A')}")
            
            # Print execution summary
            exec_summary = result.get('execution_summary', {})
            print(f"\n📊 Execution Summary:")
            print(f"  - Total Steps: {exec_summary.get('total_steps', 0)}")
            print(f"  - Passed: {exec_summary.get('passed_steps', 0)}")
            print(f"  - Healed: {exec_summary.get('healed_steps', 0)}")
            print(f"  - Failed: {exec_summary.get('failed_steps', 0)}")
            print(f"  - Success Rate: {exec_summary.get('success_rate', 0):.1f}%")
            print(f"  - Healing Rate: {exec_summary.get('healing_success_rate', 0):.1f}%")
            
            # Print step results
            step_results = result.get('step_results', [])
            print(f"\n🔍 Step Results ({len(step_results)} steps):")
            for step in step_results:
                status_emoji = {"passed": "✅", "healed": "⚡", "failed": "❌"}.get(step.get('status'), "❓")
                healing_note = " (Self-Healing Applied)" if step.get('healing_applied') else ""
                print(f"  Step {step.get('step')}: {status_emoji} {step.get('description', '')}{healing_note}")
                
                # Show healing details if available
                if step.get('healing_details'):
                    for detail in step.get('healing_details', []):
                        strategy_status = "✅" if detail.get('status') == 'success' else "❌"
                        print(f"    └─ {strategy_status} {detail.get('strategy', '')}: {detail.get('description', '')}")
            
            # Print live logs sample
            live_logs = result.get('live_logs', [])
            print(f"\n📝 Live Logs ({len(live_logs)} entries):")
            for log in live_logs[-5:]:  # Show last 5 logs
                emoji = {"info": "ℹ️", "success": "✅", "warning": "⚠️", "error": "❌"}.get(log.get('level'), "ℹ️")
                print(f"  {emoji} {log.get('timestamp', '')}: {log.get('message', '')}")
            
            # Print healing analysis
            healing_analysis = result.get('healing_analysis', {})
            if healing_analysis.get('healing_occurred'):
                print(f"\n⚡ Healing Analysis:")
                print(f"  - Healing Occurred: {healing_analysis.get('healing_occurred')}")
                print(f"  - Total Attempts: {healing_analysis.get('total_healing_attempts', 0)}")
                print(f"  - Successful: {healing_analysis.get('successful_healings', 0)}")
                print(f"  - Success Rate: {healing_analysis.get('healing_success_rate', 0):.1f}%")
            
            # Save full response for inspection
            with open('test_endpoint_response.json', 'w') as f:
                json.dump(result, f, indent=2, default=str)
            
            print(f"\n💾 Full response saved to: test_endpoint_response.json")
            
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"📄 Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print("⏰ Request timed out (60 seconds)")
    except requests.exceptions.ConnectionError:
        print("🔌 Connection error - is the backend server running?")
    except Exception as e:
        print(f"💥 Unexpected error: {str(e)}")

if __name__ == "__main__":
    test_dynamic_self_healing_endpoint()
