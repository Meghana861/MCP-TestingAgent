import requests
import json

# Test with Supabase
response = requests.post(
    "http://localhost:9000/analyze-website-comprehensive",
    json={"url": "https://supabase.com"},
    timeout=30
)

print(f"Status: {response.status_code}")
data = response.json()
print(f"Test cases generated: {len(data.get('test_cases', []))}")

if data.get('test_cases'):
    print("First test case:")
    print(json.dumps(data['test_cases'][0], indent=2))
