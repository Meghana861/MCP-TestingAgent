import requests
import json

# Test the comprehensive endpoint
response = requests.post('http://localhost:9000/analyze-website-comprehensive', json={'url': 'https://example.com'})
print(f'Status: {response.status_code}')

if response.status_code == 200:
    data = response.json()
    test_cases = data.get('testCases', [])
    print(f'Test cases generated: {len(test_cases)}')
    print(f'Message: {data.get("message", "No message")}')
    
    # Show priority breakdown
    priority_counts = {}
    for test_case in test_cases:
        priority = test_case.get('priority', 'Medium')
        priority_counts[priority] = priority_counts.get(priority, 0) + 1
    
    print(f'Priority breakdown: {priority_counts}')
    
    # Show first few test cases
    print('\nFirst 3 test cases:')
    for i, test_case in enumerate(test_cases[:3]):
        print(f'{i+1}. {test_case.get("title", "Untitled")} (Priority: {test_case.get("priority", "Medium")})')
        print(f'   Description: {test_case.get("description", "No description")[:100]}...')
else:
    print(f'Error: {response.text}')
