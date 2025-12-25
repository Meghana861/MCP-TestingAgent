import requests

try:
    response = requests.post(
        'http://localhost:9000/analyze-website',
        json={'url': 'https://supabase.com/'},
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        test_cases = result.get('testCases', [])
        print(f'Server responded with {len(test_cases)} test cases:')
        for i, tc in enumerate(test_cases, 1):
            title = tc.get('title', 'Unknown')
            desc = tc.get('description', 'No description')
            print(f'{i}. {title}')
            print(f'   Description: {desc[:80]}...')
            print()
    else:
        print(f'Server error: {response.status_code}')
        print(response.text)
        
except Exception as e:
    print(f'Error: {e}')
