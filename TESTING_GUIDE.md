# Testing Guide - How to Test the Testing Agent Application

This guide will walk you through testing both modes of the Testing Agent application.

## 🚀 Getting Started

1. **Start the Application**
   ```powershell
   # Option 1: Use the startup script
   .\start.ps1
   
   # Option 2: Start manually
   # Terminal 1: Frontend
   cd frontend
   npm run dev
   
   # Terminal 2: Backend  
   cd backend
   python start.py
   ```

2. **Access the Application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📄 Testing BRD Upload Mode

### Step 1: Prepare Test Document
Use the provided `sample-brd.txt` file or create your own BRD document with requirements.

### Step 2: Test the Upload Flow
1. Open http://localhost:3000
2. Click "BRD Upload Mode" card
3. Click "Choose File" and select `sample-brd.txt`
4. Click "Analyze BRD"

### Step 3: Observe the Workflow
Watch the agentic behavior in action:

1. **Analyzer Agent** (🔵 → 🟡 → 🟢):
   - Status changes from Idle to Busy (yellow spinner)
   - Processes the BRD document
   - Completes with green glow animation

2. **Generator Agent** (🔵 → 🟡 → 🟢):
   - Automatically activates after analyzer
   - Generates test cases from requirements
   - Shows completion status

3. **Live Logs Panel**:
   - Real-time colored logs appear
   - Blue (INFO), Green (SUCCESS), Red (ERROR)
   - Agent names shown in tags

4. **Test Cases Panel**:
   - Generated test cases appear
   - Click to expand and see details
   - Steps, expected results, and categories

### Step 4: Execute Tests
1. Click "Execute Tests" button
2. Watch Executor and Validator agents activate
3. Monitor progress bar and completion percentage
4. View final results in test cases panel

## 🌐 Testing Website URL Mode

### Step 1: Start Sample Website (Optional)
```bash
# Start the sample website server
python serve-sample.py
# Sample site will be available at http://localhost:8080
```

### Step 2: Test Website Analysis
1. Click "Website URL Mode" card
2. Enter a URL to test:
   - `http://localhost:8080` (our sample site)
   - `https://httpbin.org` (public testing API)
   - `https://example.com` (simple example site)
   - Any public website URL

3. Click "Analyze & Execute"

### Step 3: Observe Auto-Execution
Watch the complete automated workflow:

1. **Website Analyzing** Stage:
   - Analyzer agent scans website structure
   - Identifies forms, links, interactive elements
   - Maps site navigation and pages

2. **Test Case Generation** Stage:
   - Generator creates comprehensive test suite
   - Functional, UI, and Edge test cases
   - Based on discovered website elements

3. **Test Case Execution** Stage:
   - Executor runs all tests automatically
   - Real-time progress updates
   - Live status for each test case

4. **Validation & Results** Stage:
   - Validator analyzes results
   - Generates comprehensive reports
   - Updates final statistics

## 📊 Testing Reports & Downloads

### After Test Execution:
1. Click "Reports" tab in sidebar
2. Download PDF report (red button)
3. Download CSV report (green button)
4. Verify report contents:
   - Executive summary
   - Detailed test results
   - Pass/fail statistics
   - Category breakdowns

## 🎯 Testing Specific Features

### Real-time Communication
- Watch logs update in real-time during execution
- Observe agent status changes with animations
- Verify progress bar updates smoothly

### Progress Persistence Bug Fix
1. Start a test execution
2. Refresh the browser page
3. Verify progress resets to 0% (not persisted)
4. Start a new execution
5. Confirm progress starts fresh

### Responsive Design
1. Resize browser window to mobile size
2. Verify sidebar remains functional
3. Test on tablet and desktop sizes
4. Confirm animations work on all sizes

### Error Handling
1. Try uploading an invalid file type
2. Enter an invalid URL
3. Verify appropriate error messages appear
4. Check that agents reset to idle state after errors

## 🐛 Common Testing Scenarios

### Test Case Variations

**BRD Upload:**
- Upload PDF documents
- Upload DOCX documents  
- Upload TXT files
- Try empty files
- Try very large files

**Website Analysis:**
- Public websites (https://httpbin.org)
- Local development sites
- Sites with forms
- Sites with complex navigation
- Mobile-first websites

### Performance Testing
- Upload large BRD documents
- Test with complex websites
- Monitor memory usage during execution
- Verify no memory leaks during long sessions

## 📋 Expected Behaviors

### Agent Status Flow
```
Idle (Gray) → Busy (Yellow Spinner) → Active (Green Glow)
```

### Log Color Coding
- 🔵 INFO: General information messages
- 🟢 SUCCESS: Successful operations
- 🔴 ERROR: Error conditions  
- 🟡 WARNING: Warning messages

### Test Case Categories
- **Functional**: Core functionality tests
- **UI**: User interface and design tests
- **Edge**: Edge cases and error conditions

### Progress Tracking
- Smooth animated progress bars
- Percentage updates in real-time
- Stage descriptions change dynamically

## 🔧 Troubleshooting

### Frontend Issues
```bash
# Clear npm cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install

# Check browser console for errors
F12 → Console tab
```

### Backend Issues
```bash
# Check Python environment
python --version
pip list

# Restart with verbose logging
cd backend
python -c "import uvicorn; uvicorn.run('main:socket_app', host='0.0.0.0', port=8000, log_level='debug')"

# Check API endpoint directly
curl http://localhost:8000/health
```

### WebSocket Connection Issues
1. Check browser Network tab for WebSocket connections
2. Verify no firewall blocking port 8000
3. Try refreshing the page to reconnect
4. Check backend logs for connection errors

## ✅ Test Checklist

### Basic Functionality
- [ ] Frontend loads without errors
- [ ] Backend API is accessible
- [ ] WebSocket connections establish successfully
- [ ] Both testing modes are selectable

### BRD Upload Mode
- [ ] File upload works for all supported formats
- [ ] Analyzer agent processes documents
- [ ] Test cases are generated and displayed
- [ ] Manual test execution works
- [ ] Progress tracking functions correctly

### Website URL Mode  
- [ ] URL input validation works
- [ ] Website analysis completes successfully
- [ ] Auto-execution runs all stages
- [ ] All four agents activate in sequence
- [ ] Final results are displayed

### UI/UX Features
- [ ] Sidebar navigation works smoothly
- [ ] Live logs update in real-time
- [ ] Test case accordions expand/collapse
- [ ] Progress bars animate correctly
- [ ] Agent cards show proper status indicators
- [ ] Dark theme renders properly
- [ ] Responsive design works on all screen sizes

### Reports & Downloads
- [ ] PDF reports generate successfully
- [ ] CSV reports contain correct data
- [ ] Download functionality works
- [ ] Report content is accurate and complete

### Error Handling
- [ ] Invalid file uploads show appropriate errors
- [ ] Invalid URLs are handled gracefully
- [ ] Network errors are caught and displayed
- [ ] Agent states reset after errors

This comprehensive testing guide ensures all features of the Testing Agent application work as expected. Follow these steps to verify the complete functionality and user experience.
