# Testing Agent - AI-Powered Test Automation Platform

A full-stack Testing Agent application built with React (Vite) frontend and FastAPI (Python) backend, featuring MCP (Model Context Protocol) integration for intelligent test case generation and execution.

## 🌟 Features

### Two Main Testing Modes

1. **BRD Upload Mode**
   - Upload Business Requirements Documents (PDF, DOCX, TXT)
   - Automatic requirement analysis and parsing
   - Functional test case generation based on requirements
   - Real-time progress tracking with status messages

2. **Website URL Mode**
   - Complete website structure analysis via web scraping
   - Comprehensive test case generation (Functional, UI, Edge cases)
   - Automatic test execution in four stages:
     - Website Analyzing
     - Test Case Generation  
     - Test Case Execution
     - Validation & Results

### 🤖 Agentic Behavior

- **Multi-Agent Architecture**: Four specialized agents working in coordination
  - **Analyzer**: Processes input and extracts requirements
  - **Generator**: Creates comprehensive test suites
  - **Executor**: Runs tests automatically
  - **Validator**: Validates results and generates reports

- **Real-time Status Updates**: Each agent shows live status with visual indicators:
  - 🔘 Idle (gray) - Ready for tasks
  - 🟡 Busy (yellow spinner) - Processing
  - 🟢 Active (green glow) - Task completed

### 📊 Advanced UI Features

- **Sidebar Navigation** with four main sections:
  - **Live Logs**: Real-time color-coded logging (INFO/SUCCESS/ERROR/WARNING)
  - **Test Cases**: Collapsible accordions with detailed test information
  - **Execution Progress**: Animated progress bars with percentage tracking
  - **Reports**: Download test reports in PDF/CSV formats

- **Dark Theme**: Modern, clean interface optimized for productivity
- **Responsive Design**: Works seamlessly across desktop, tablet, and mobile
- **Smooth Animations**: Framer Motion powered transitions and micro-interactions

### 🔧 Technical Features

- **WebSocket Communication**: Real-time log streaming and progress updates
- **Progress Persistence**: Smart progress reset on new test runs
- **MCP Protocol Integration**: Orchestrated multi-agent workflow management
- **Report Generation**: Comprehensive PDF and CSV reports with detailed analytics
- **Error Handling**: Robust error management with user-friendly messages

## 🚀 Quick Start

### Prerequisites

- **Node.js** (v16 or higher)
- **Python** (v3.8 or higher)
- **npm** or **yarn**

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd MCP-Testing-Agent
   ```

2. **Install Frontend Dependencies**
   ```bash
   cd frontend
   npm install
   ```

3. **Install Backend Dependencies**
   ```bash
   cd ../backend
   pip install -r requirements.txt
   ```

### Running the Application

#### Option 1: Using the Startup Script (Recommended)
```powershell
# From the root directory
.\start.ps1
```

#### Option 2: Manual Startup

**Terminal 1 - Backend:**
```bash
cd backend
python start.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 📁 Project Structure

```
MCP Testing-Agent/
├── frontend/                 # React + Vite frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── AgentCard.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   └── Sidebar.tsx
│   │   ├── context/         # React context for state management
│   │   │   └── AppContext.tsx
│   │   ├── services/        # API and WebSocket services
│   │   │   ├── api.ts
│   │   │   └── websocket.ts
│   │   ├── types/           # TypeScript type definitions
│   │   │   └── index.ts
│   │   ├── App.tsx          # Main application component
│   │   ├── main.tsx         # Application entry point
│   │   └── index.css        # Global styles with Tailwind
│   ├── package.json
│   ├── vite.config.ts
│   └── tailwind.config.js
├── backend/                  # FastAPI backend
│   ├── models/              # Pydantic models
│   │   └── schemas.py
│   ├── services/            # Business logic services
│   │   ├── brd_analyzer.py  # BRD document analysis
│   │   ├── website_analyzer.py # Website scraping & analysis
│   │   ├── test_executor.py # Test execution engine
│   │   ├── report_generator.py # PDF/CSV report generation
│   │   └── mcp_orchestrator.py # MCP agent orchestration
│   ├── reports/             # Generated reports (auto-created)
│   ├── main.py              # FastAPI application
│   ├── start.py             # Backend startup script
│   └── requirements.txt     # Python dependencies
├── start.ps1                # Unified startup script
└── README.md                # This file
```

## 🔌 API Endpoints

### Core Endpoints

- `POST /upload-brd` - Upload and analyze BRD documents
- `POST /analyze-website` - Analyze website and generate test cases  
- `POST /execute-testcases` - Execute test cases
- `GET /download-report/{execution_id}` - Download test reports
- `WebSocket /ws/{client_id}` - Real-time communication

### Health & Status

- `GET /` - API root endpoint
- `GET /health` - Health check endpoint

## 🎯 Usage Guide

### BRD Upload Mode

1. Select "BRD Upload Mode" from the dashboard
2. Upload a PDF, DOCX, or TXT file containing requirements
3. Watch as the system:
   - Analyzes the document (Analyzer agent)
   - Extracts requirements and generates user stories  
   - Creates functional test cases (Generator agent)
4. Review generated test cases in the sidebar
5. Execute tests manually or proceed to validation

### Website URL Mode

1. Select "Website URL Mode" from the dashboard
2. Enter a website URL (e.g., https://example.com)
3. The system automatically:
   - Scans the website structure (Analyzer agent)
   - Generates comprehensive test suite (Generator agent)
   - Executes all test cases (Executor agent)
   - Validates results and creates reports (Validator agent)
4. Monitor real-time progress and download reports

### Monitoring Execution

- **Live Logs**: Watch real-time execution logs with color coding
- **Agent Status**: Monitor each agent's current state and activity  
- **Progress Tracking**: View execution progress with animated bars
- **Test Cases**: Expand test case details to see steps and results

## 🔧 Configuration

### Frontend Configuration

The frontend is configured via `vite.config.ts`:
- Proxy API calls to backend (port 8000)
- Hot module replacement for development
- TypeScript support with strict type checking

### Backend Configuration

Key configuration in `main.py`:
- CORS settings for frontend communication
- WebSocket configuration for real-time updates
- File upload settings and size limits

## 📊 Reports & Analytics

### PDF Reports Include:
- Executive summary with pass/fail statistics
- Detailed test results by category
- Failed test analysis with error details
- Visual charts and graphs

### CSV Reports Include:
- Complete test case data export
- Category-wise summary statistics  
- Importable format for external analysis

## 🛠️ Development

### Frontend Development

```bash
cd frontend
npm run dev          # Start development server
npm run build        # Build for production
npm run lint         # Run ESLint
```

### Backend Development

```bash
cd backend
python start.py      # Start with auto-reload
python -m pytest    # Run tests (when implemented)
```

### Tech Stack

**Frontend:**
- React 18 with TypeScript
- Vite for fast development and building
- Tailwind CSS for styling
- Framer Motion for animations
- Axios for HTTP requests
- Socket.IO for real-time communication

**Backend:**
- FastAPI for modern Python web API
- Socket.IO for WebSocket communication
- Pydantic for data validation
- BeautifulSoup for web scraping
- ReportLab for PDF generation
- Pandas for data manipulation

## 🚀 Production Deployment

### Frontend (Static Build)

```bash
cd frontend
npm run build
# Deploy the 'dist' folder to your web server
```

### Backend (Production Server)

```bash
cd backend
pip install gunicorn
gunicorn main:socket_app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Environment Variables

Create `.env` files for production configuration:

**Backend (.env):**
```
ENVIRONMENT=production
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://your-frontend-domain.com
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs` endpoint
- Review the browser console for frontend issues
- Check backend logs for server-side problems

## 🎉 Acknowledgments

- FastAPI team for the excellent web framework
- React team for the powerful frontend library
- Tailwind CSS for the utility-first styling approach
- Framer Motion for smooth animations
- All open-source contributors who made this project possible
