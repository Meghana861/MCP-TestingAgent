import io
import uuid
from typing import List
import PyPDF2
from docx import Document
from models.schemas import TestCase

class BRDAnalyzer:
    """Service for analyzing Business Requirements Documents"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt']
    
    async def analyze_brd(self, content: bytes, filename: str) -> List[TestCase]:
        """Analyze BRD content and generate test cases"""
        
        # Extract text from document
        text = await self._extract_text(content, filename)
        
        # Parse requirements
        requirements = self._parse_requirements(text)
        
        # Generate test cases
        test_cases = self._generate_test_cases(requirements)
        
        return test_cases
    
    async def _extract_text(self, content: bytes, filename: str) -> str:
        """Extract text from uploaded file"""
        
        if filename.lower().endswith('.pdf'):
            return self._extract_from_pdf(content)
        elif filename.lower().endswith('.docx'):
            return self._extract_from_docx(content)
        elif filename.lower().endswith('.txt'):
            return content.decode('utf-8')
        else:
            raise ValueError(f"Unsupported file format: {filename}")
    
    def _extract_from_pdf(self, content: bytes) -> str:
        """Extract text from PDF"""
        text = ""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
            for page in pdf_reader.pages:
                text += page.extract_text()
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")
        return text
    
    def _extract_from_docx(self, content: bytes) -> str:
        """Extract text from DOCX"""
        text = ""
        try:
            doc = Document(io.BytesIO(content))
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {str(e)}")
        return text
    
    def _parse_requirements(self, text: str) -> List[dict]:
        """Parse requirements from text"""
        requirements = []
        
        # Simple parsing logic - look for functional requirements patterns
        lines = text.split('\n')
        current_requirement = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for requirement patterns
            if any(keyword in line.lower() for keyword in ['shall', 'must', 'should', 'requirement', 'feature']):
                if current_requirement:
                    requirements.append(current_requirement)
                
                current_requirement = {
                    'title': line[:100],  # First 100 chars as title
                    'description': line,
                    'type': self._classify_requirement(line)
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
        
        if any(keyword in text_lower for keyword in ['ui', 'interface', 'display', 'button', 'form']):
            return 'ui'
        elif any(keyword in text_lower for keyword in ['function', 'calculate', 'process', 'validate']):
            return 'functional'
        else:
            return 'functional'  # Default
    
    def _create_generic_requirements(self, text: str) -> List[dict]:
        """Create generic requirements from unstructured text"""
        words = text.split()
        
        # Create some basic requirements based on common patterns
        requirements = [
            {
                'title': 'Basic Functionality Test',
                'description': 'Verify that the basic functionality works as expected',
                'type': 'functional'
            },
            {
                'title': 'User Interface Test',
                'description': 'Verify that the user interface is responsive and functional',
                'type': 'ui'
            },
            {
                'title': 'Input Validation Test',
                'description': 'Verify that input validation works correctly',
                'type': 'functional'
            }
        ]
        
        return requirements
    
    def _generate_test_cases(self, requirements: List[dict]) -> List[TestCase]:
        """Generate test cases from requirements"""
        test_cases = []
        
        for req in requirements:
            # Generate positive test case
            positive_test = TestCase(
                id=str(uuid.uuid4()),
                title=f"Positive Test: {req['title'][:50]}",
                description=f"Verify that {req['description'][:100]}... works correctly",
                steps=[
                    "Navigate to the application",
                    "Perform the required action",
                    "Verify the expected behavior"
                ],
                expectedResult="The functionality should work as expected",
                category='functional' if req['type'] == 'functional' else 'ui'
            )
            test_cases.append(positive_test)
            
            # Generate negative test case
            negative_test = TestCase(
                id=str(uuid.uuid4()),
                title=f"Negative Test: {req['title'][:50]}",
                description=f"Verify error handling for {req['description'][:100]}...",
                steps=[
                    "Navigate to the application",
                    "Provide invalid input or perform invalid action",
                    "Verify error handling"
                ],
                expectedResult="Appropriate error message should be displayed",
                category='edge'
            )
            test_cases.append(negative_test)
        
        # Add some generic edge cases
        edge_cases = [
            TestCase(
                id=str(uuid.uuid4()),
                title="Boundary Value Testing",
                description="Test with boundary values",
                steps=[
                    "Input minimum allowed value",
                    "Input maximum allowed value",
                    "Verify system behavior"
                ],
                expectedResult="System should handle boundary values correctly",
                category='edge'
            ),
            TestCase(
                id=str(uuid.uuid4()),
                title="Performance Testing",
                description="Verify system performance under normal load",
                steps=[
                    "Load the application",
                    "Perform typical user actions",
                    "Measure response time"
                ],
                expectedResult="Response time should be within acceptable limits",
                category='functional'
            )
        ]
        
        test_cases.extend(edge_cases)
        return test_cases
