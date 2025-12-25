#!/usr/bin/env python3
import requests
import json

# Create some dynamic reports
response = requests.post('http://localhost:9000/generate-dynamic-reports', 
    json={
        'testName': 'Performance Validation',
        'websiteUrl': 'https://httpbin.org/get',
        'reportCount': 3
    },
    headers={'Content-Type': 'application/json'}
)

if response.status_code == 200:
    print('✅ Created dynamic reports')
    print(json.dumps(response.json(), indent=2))
    
    # Check unified reports
    reports = requests.get('http://localhost:9000/all-test-reports')
    if reports.status_code == 200:
        data = reports.json()
        print(f'\n📊 Total reports now: {data.get("totalReports", 0)}')
        print(f'📋 Regular reports: {data.get("regularReports", 0)}')
        print(f'⚡ Live dynamic reports: {data.get("liveReports", 0)}')
    
else:
    print(f'❌ Failed: {response.status_code}')
    print(response.text)
