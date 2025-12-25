import uuid
from typing import List
from models.schemas import UserStory

class UserStoryGenerator:
    """Service for generating user stories from BRD content"""
    
    def __init__(self):
        self.user_roles = ['user', 'admin', 'customer', 'manager', 'developer', 'stakeholder']
    
    async def generate_user_stories_from_brd(self, text: str) -> List[UserStory]:
        """Generate user stories from BRD text content"""
        
        # Parse requirements from text
        requirements = self._parse_requirements(text)
        
        # Generate user stories from requirements
        user_stories = self._generate_user_stories(requirements)
        
        return user_stories
    
    def _parse_requirements(self, text: str) -> List[dict]:
        """Parse requirements from BRD text"""
        requirements = []
        
        lines = text.split('\n')
        current_requirement = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for requirement patterns
            if any(keyword in line.lower() for keyword in ['shall', 'must', 'should', 'requirement', 'feature', 'function']):
                if current_requirement:
                    requirements.append(current_requirement)
                
                current_requirement = {
                    'title': line[:100],
                    'description': line,
                    'type': self._classify_requirement(line),
                    'priority': self._determine_priority(line)
                }
            elif current_requirement and len(line) > 10:
                current_requirement['description'] += ' ' + line
        
        if current_requirement:
            requirements.append(current_requirement)
        
        # If no structured requirements found, create generic ones
        if not requirements:
            requirements = self._create_generic_requirements(text)
        
        return requirements
    
    def _classify_requirement(self, text: str) -> str:
        """Classify requirement type"""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['login', 'authentication', 'security', 'access']):
            return 'authentication'
        elif any(keyword in text_lower for keyword in ['ui', 'interface', 'display', 'button', 'form', 'screen']):
            return 'ui'
        elif any(keyword in text_lower for keyword in ['data', 'database', 'store', 'save', 'retrieve']):
            return 'data'
        elif any(keyword in text_lower for keyword in ['report', 'generate', 'export', 'print']):
            return 'reporting'
        elif any(keyword in text_lower for keyword in ['search', 'filter', 'find', 'query']):
            return 'search'
        else:
            return 'functional'
    
    def _determine_priority(self, text: str) -> str:
        """Determine priority based on keywords"""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['critical', 'must', 'required', 'essential']):
            return 'high'
        elif any(keyword in text_lower for keyword in ['should', 'important', 'necessary']):
            return 'medium'
        else:
            return 'low'
    
    def _create_generic_requirements(self, text: str) -> List[dict]:
        """Create generic requirements from unstructured text"""
        return [
            {
                'title': 'User Authentication',
                'description': 'User should be able to login and logout of the system',
                'type': 'authentication',
                'priority': 'high'
            },
            {
                'title': 'Data Management',
                'description': 'User should be able to view, create, update and delete data',
                'type': 'data',
                'priority': 'medium'
            },
            {
                'title': 'User Interface',
                'description': 'System should provide an intuitive user interface',
                'type': 'ui',
                'priority': 'medium'
            },
            {
                'title': 'Reporting',
                'description': 'User should be able to generate reports',
                'type': 'reporting',
                'priority': 'low'
            }
        ]
    
    def _generate_user_stories(self, requirements: List[dict]) -> List[UserStory]:
        """Generate user stories from requirements"""
        user_stories = []
        
        for req in requirements:
            # Determine appropriate user role
            user_role = self._determine_user_role(req['type'])
            
            # Generate user story components
            as_a = f"As a {user_role}"
            i_want = self._generate_i_want(req)
            so_that = self._generate_so_that(req)
            acceptance_criteria = self._generate_acceptance_criteria(req)
            
            user_story = UserStory(
                id=str(uuid.uuid4()),
                title=req['title'][:100],
                description=f"{as_a}, {i_want}, {so_that}",
                asA=as_a,
                iWant=i_want,
                soThat=so_that,
                acceptanceCriteria=acceptance_criteria,
                priority=req['priority'],
                estimatedEffort=self._estimate_effort(req),
                category=req['type']
            )
            
            user_stories.append(user_story)
        
        return user_stories
    
    def _determine_user_role(self, req_type: str) -> str:
        """Determine appropriate user role based on requirement type"""
        role_mapping = {
            'authentication': 'user',
            'ui': 'user',
            'data': 'user',
            'reporting': 'manager',
            'search': 'user',
            'functional': 'user'
        }
        return role_mapping.get(req_type, 'user')
    
    def _generate_i_want(self, req: dict) -> str:
        """Generate 'I want' clause"""
        req_type = req['type']
        
        templates = {
            'authentication': "I want to securely access the system",
            'ui': "I want an intuitive interface to interact with the system",
            'data': "I want to manage data efficiently",
            'reporting': "I want to generate comprehensive reports",
            'search': "I want to easily find information",
            'functional': "I want the system to function properly"
        }
        
        return templates.get(req_type, "I want the functionality to work as expected")
    
    def _generate_so_that(self, req: dict) -> str:
        """Generate 'So that' clause"""
        req_type = req['type']
        
        templates = {
            'authentication': "so that my data remains secure and only I can access it",
            'ui': "so that I can complete my tasks efficiently",
            'data': "so that I can make informed decisions",
            'reporting': "so that I can analyze performance and trends",
            'search': "so that I can quickly complete my tasks",
            'functional': "so that I can achieve my objectives"
        }
        
        return templates.get(req_type, "so that I can accomplish my goals")
    
    def _generate_acceptance_criteria(self, req: dict) -> List[str]:
        """Generate acceptance criteria"""
        req_type = req['type']
        
        criteria_templates = {
            'authentication': [
                "User can login with valid credentials",
                "User cannot login with invalid credentials",
                "User can logout successfully",
                "User session expires after inactivity"
            ],
            'ui': [
                "Interface loads within 3 seconds",
                "All buttons and links are functional",
                "Interface is responsive on different screen sizes",
                "Error messages are clear and helpful"
            ],
            'data': [
                "User can create new data entries",
                "User can view existing data",
                "User can update data entries",
                "User can delete data entries with confirmation"
            ],
            'reporting': [
                "Reports can be generated successfully",
                "Reports contain accurate data",
                "Reports can be exported in multiple formats",
                "Report generation completes within reasonable time"
            ],
            'search': [
                "Search returns relevant results",
                "Search handles partial matches",
                "Search results are sorted appropriately",
                "Search performance is acceptable"
            ],
            'functional': [
                "Feature works as described in requirements",
                "Error handling is implemented",
                "Performance meets specified criteria",
                "Feature integrates properly with existing system"
            ]
        }
        
        return criteria_templates.get(req_type, [
            "Functionality works as expected",
            "Error handling is implemented",
            "Performance is acceptable"
        ])
    
    def _estimate_effort(self, req: dict) -> str:
        """Estimate effort based on requirement complexity"""
        priority = req['priority']
        req_type = req['type']
        
        # Simple effort estimation logic
        if req_type in ['authentication', 'data'] and priority == 'high':
            return "5-8 story points"
        elif req_type in ['ui', 'reporting'] and priority in ['high', 'medium']:
            return "3-5 story points"
        elif priority == 'low':
            return "1-3 story points"
        else:
            return "2-5 story points"
