import uuid
from typing import List
from models.schemas import UserStory, TestCase

class TestCaseFromUserStoryGenerator:
    """Service for generating test cases from user stories"""
    
    def __init__(self):
        pass
    
    async def generate_test_cases_from_user_stories(self, user_stories: List[UserStory]) -> List[TestCase]:
        """Generate test cases from user stories"""
        test_cases = []
        
        for user_story in user_stories:
            # Generate multiple test cases per user story
            story_test_cases = self._generate_test_cases_for_story(user_story)
            test_cases.extend(story_test_cases)
        
        return test_cases
    
    def _generate_test_cases_for_story(self, user_story: UserStory) -> List[TestCase]:
        """Generate test cases for a single user story"""
        test_cases = []
        
        # Generate positive test cases from acceptance criteria
        for i, criteria in enumerate(user_story.acceptanceCriteria):
            positive_test = TestCase(
                id=str(uuid.uuid4()),
                title=f"Positive: {criteria}",
                description=f"Verify that {criteria.lower()} for user story: {user_story.title}",
                steps=self._generate_test_steps(criteria, user_story, 'positive'),
                expectedResult=criteria,
                category=self._map_category(user_story.category)
            )
            test_cases.append(positive_test)
        
        # Generate negative test case
        negative_test = TestCase(
            id=str(uuid.uuid4()),
            title=f"Negative: {user_story.title}",
            description=f"Verify error handling for user story: {user_story.title}",
            steps=self._generate_test_steps("error handling", user_story, 'negative'),
            expectedResult="Appropriate error message should be displayed and system should handle gracefully",
            category='edge'
        )
        test_cases.append(negative_test)
        
        # Generate boundary test case if applicable
        if user_story.category in ['data', 'functional']:
            boundary_test = TestCase(
                id=str(uuid.uuid4()),
                title=f"Boundary: {user_story.title}",
                description=f"Verify boundary conditions for user story: {user_story.title}",
                steps=self._generate_test_steps("boundary values", user_story, 'boundary'),
                expectedResult="System should handle boundary values correctly",
                category='edge'
            )
            test_cases.append(boundary_test)
        
        return test_cases
    
    def _generate_test_steps(self, criteria: str, user_story: UserStory, test_type: str) -> List[str]:
        """Generate test steps based on criteria and user story"""
        
        base_steps = []
        
        # Add setup steps based on user story category
        if user_story.category == 'authentication':
            if test_type == 'positive':
                base_steps = [
                    "Navigate to login page",
                    "Enter valid username and password",
                    "Click login button"
                ]
            elif test_type == 'negative':
                base_steps = [
                    "Navigate to login page", 
                    "Enter invalid username or password",
                    "Click login button"
                ]
            else:
                base_steps = [
                    "Navigate to login page",
                    "Test with boundary conditions (empty fields, max length)",
                    "Verify system behavior"
                ]
        
        elif user_story.category == 'ui':
            if test_type == 'positive':
                base_steps = [
                    "Navigate to the application",
                    "Interact with UI elements as intended",
                    "Verify UI responds correctly"
                ]
            elif test_type == 'negative':
                base_steps = [
                    "Navigate to the application",
                    "Perform invalid UI interactions",
                    "Verify error handling"
                ]
            else:
                base_steps = [
                    "Navigate to the application",
                    "Test UI with different screen sizes",
                    "Verify responsive behavior"
                ]
        
        elif user_story.category == 'data':
            if test_type == 'positive':
                base_steps = [
                    "Navigate to data management section",
                    "Perform data operation (create/read/update/delete)",
                    "Verify data is handled correctly"
                ]
            elif test_type == 'negative':
                base_steps = [
                    "Navigate to data management section",
                    "Attempt invalid data operation",
                    "Verify error handling and data integrity"
                ]
            else:
                base_steps = [
                    "Navigate to data management section",
                    "Test with large datasets or edge case values",
                    "Verify system performance and data handling"
                ]
        
        elif user_story.category == 'reporting':
            if test_type == 'positive':
                base_steps = [
                    "Navigate to reporting section",
                    "Select report parameters",
                    "Generate report and verify content"
                ]
            elif test_type == 'negative':
                base_steps = [
                    "Navigate to reporting section",
                    "Select invalid report parameters",
                    "Verify error handling"
                ]
            else:
                base_steps = [
                    "Navigate to reporting section",
                    "Test report generation with large datasets",
                    "Verify performance and accuracy"
                ]
        
        elif user_story.category == 'search':
            if test_type == 'positive':
                base_steps = [
                    "Navigate to search functionality",
                    "Enter valid search criteria",
                    "Verify search results are accurate"
                ]
            elif test_type == 'negative':
                base_steps = [
                    "Navigate to search functionality",
                    "Enter invalid or malformed search criteria",
                    "Verify error handling"
                ]
            else:
                base_steps = [
                    "Navigate to search functionality",
                    "Test search with edge cases (special characters, very long queries)",
                    "Verify search performance and results"
                ]
        
        else:  # functional
            if test_type == 'positive':
                base_steps = [
                    "Navigate to the feature",
                    "Execute the intended functionality",
                    "Verify the feature works as expected"
                ]
            elif test_type == 'negative':
                base_steps = [
                    "Navigate to the feature",
                    "Attempt to use the feature incorrectly",
                    "Verify error handling"
                ]
            else:
                base_steps = [
                    "Navigate to the feature",
                    "Test the feature with boundary conditions",
                    "Verify system behavior at limits"
                ]
        
        # Add verification step specific to the criteria
        base_steps.append(f"Verify that: {criteria}")
        
        return base_steps
    
    def _map_category(self, user_story_category: str) -> str:
        """Map user story category to test case category"""
        mapping = {
            'authentication': 'functional',
            'ui': 'ui',
            'data': 'functional',
            'reporting': 'functional',
            'search': 'functional',
            'functional': 'functional'
        }
        return mapping.get(user_story_category, 'functional')
