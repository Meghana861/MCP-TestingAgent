#!/usr/bin/env python3

import asyncio
import aiohttp
import json
import socketio

# Create a test client to listen for events
async def test_socket_events():
    """Test Socket.IO events during test execution"""
    
    sio = socketio.AsyncClient()
    received_events = []
    
    @sio.event
    async def connect():
        print("Connected to server")
    
    @sio.event
    async def log(data):
        print(f"📝 Log: {data}")
        received_events.append(('log', data))
    
    @sio.event
    async def test_result(data):
        print(f"🎯 Test Result: {data}")
        received_events.append(('test_result', data))
    
    @sio.event
    async def progress(data):
        print(f"📊 Progress: {data}")
        received_events.append(('progress', data))
    
    @sio.event
    async def agent_status(data):
        print(f"🤖 Agent Status: {data}")
        received_events.append(('agent_status', data))
    
    try:
        # Connect to server
        await sio.connect('http://localhost:9000')

        # Wait a moment for connection
        await asyncio.sleep(1)

        # Trigger test execution
        async with aiohttp.ClientSession() as session:
            test_data = {
                'testCases': [
                    {
                        'id': 'test-1',
                        'title': 'Test Login Functionality',
                        'description': 'Verify that user can login with valid credentials',
                        'steps': ['Navigate to login page', 'Enter valid credentials', 'Click login button'],
                        'expectedResult': 'User should be logged in successfully',
                        'category': 'functional',
                        'status': 'pending'
                    }
                ]
            }

            print("🚀 Starting test execution...")
            async with session.post('http://localhost:9000/execute-testcases', 
                                  json=test_data,
                                  headers={'Content-Type': 'application/json'}) as response:

                result = await response.json()
                print(f"✅ API Response: {result}")

        # Wait for events
        print("⏳ Waiting for events...")
        await asyncio.sleep(10)

        print(f"\n📊 Summary: Received {len(received_events)} events")
        for event_type, data in received_events:
            print(f"  - {event_type}: {data.get('message', data.get('testCase', {}).get('title', 'N/A'))}")

        # Check for test_result events specifically
        test_results = [e for e in received_events if e[0] == 'test_result']
        print(f"\n🎯 Test Results Received: {len(test_results)}")
        for _, data in test_results:
            print(f"  - Test Case: {data.get('testCase', {}).get('title', 'Unknown')}")
            print(f"    Status: {data.get('testCase', {}).get('status', 'Unknown')}")

    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        await sio.disconnect()

if __name__ == "__main__":
    asyncio.run(test_socket_events())
