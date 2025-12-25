import pytest
from services.dynamic_test_generator import DynamicTestCaseGenerator

def test_dynamic_testcase_generation():
    generator = DynamicTestCaseGenerator()
    # Simulate two different inputs
    input1 = {
        'url': 'https://example.com',
        'user_stories': [
            {'title': 'Login functionality', 'description': 'User can log in with valid credentials.'},
            {'title': 'Logout functionality', 'description': 'User can log out.'}
        ]
    }
    input2 = {
        'url': 'https://another.com',
        'user_stories': [
            {'title': 'Search feature', 'description': 'User can search for products.'},
            {'title': 'Add to cart', 'description': 'User can add products to cart.'}
        ]
    }
    # Generate test cases for both inputs
    testcases1 = generator.generate_test_cases(input1['url'], input1['user_stories'])
    testcases2 = generator.generate_test_cases(input2['url'], input2['user_stories'])
    # Assert that the test cases are different and not hardcoded
    titles1 = set(tc['title'] for tc in testcases1)
    titles2 = set(tc['title'] for tc in testcases2)
    assert titles1 != titles2, "Test case titles should be dynamic and based on input, not hardcoded."
    # Optionally, check that steps are also dynamic
    steps1 = set(tuple(tc['steps']) for tc in testcases1)
    steps2 = set(tuple(tc['steps']) for tc in testcases2)
    assert steps1 != steps2, "Test case steps should be dynamic and based on input, not hardcoded."
