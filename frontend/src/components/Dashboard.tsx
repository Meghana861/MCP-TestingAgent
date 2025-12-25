import { useState } from 'react';
import { motion } from 'framer-motion';
import { Upload, Globe, FileText, Play, RotateCcw, Download, ArrowRight, Target, Zap } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { AgentCard } from './AgentCard';
import { LogsTab } from './LogsTab';
import { UserStoriesTab } from './UserStoriesTab';
import { TestCasesTab } from './TestCasesTab';
import { TestResultsTab } from './TestResultsTab';
import { TestScriptsTab } from './TestScriptsTab';
import { ReportsTab } from './ReportsTab';
import { AdvancedHealingInterface } from './AdvancedHealingInterface';
import { apiService } from '../services/api';
import { TestCase } from '../types';

export type ActiveTab = 'dashboard' | 'logs' | 'userstories' | 'testcases' | 'testresults' | 'testscripts' | 'reports' | 'healing';

interface DashboardProps {
  activeTab: ActiveTab;
  isSidebarCollapsed?: boolean;
}

export function Dashboard({ activeTab }: DashboardProps) {
  const { state, dispatch, addLog, resetExecution } = useApp();
  const [selectedMode, setSelectedMode] = useState<'brd' | 'website' | null>(null);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [websiteUrl, setWebsiteUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [healingResults, setHealingResults] = useState<any>(null);
  const [isHealingLoading, setIsHealingLoading] = useState(false);

  const handleAdvancedHealing = async (url: string, testType: string) => {
    setIsHealingLoading(true);
    addLog(`Starting advanced self-healing test on: ${url}`, 'info', 'Advanced Healing');
    
    try {
      const response = await fetch('http://localhost:9000/execute-live-website-healing', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url: url,
          testType: testType
        })
      });
      
      const result = await response.json();
      
      if (result.success) {
        setHealingResults(result);
        addLog(`Advanced healing completed: ${result.liveValidation?.final_result}`, 'success', 'Advanced Healing');
      } else {
        addLog(`Advanced healing failed: ${result.message || 'Unknown error'}`, 'error', 'Advanced Healing');
      }
    } catch (error) {
      addLog(`Error in advanced healing: ${(error as Error).message}`, 'error', 'Advanced Healing');
    } finally {
      setIsHealingLoading(false);
    }
  };

  const handleSpecificTest = async (testType: 'functional' | 'ui' | 'api' | 'performance' | 'security' | 'accessibility') => {
    if (!websiteUrl) {
      addLog('Please enter a website URL first', 'error');
      return;
    }

    setIsLoading(true);
    dispatch({ type: 'SET_EXECUTING', payload: true });
    addLog(`Starting ${testType.toUpperCase()} test analysis for: ${websiteUrl}`, 'info', 'Analyzer');

    try {
      const response = await fetch('http://localhost:9000/analyze-website-specific', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url: websiteUrl,
          testType: testType
        })
      });
      
      const result = await response.json();
      
      if (result.success && result.testCases) {
        const filteredTestCases = result.testCases.filter((tc: TestCase) => 
          tc.category?.toLowerCase() === testType.toLowerCase()
        );
        
        dispatch({ type: 'SET_TEST_CASES', payload: filteredTestCases });
        dispatch({ type: 'SET_WEBSITE_URL', payload: websiteUrl });
        addLog(`Generated ${filteredTestCases.length} ${testType.toUpperCase()} test cases`, 'success', 'Analyzer');
        
        // Auto-execute the specific tests
        setTimeout(() => {
          handleTestExecutionWithCases(filteredTestCases);
        }, 1000);
      } else {
        addLog(`Failed to generate ${testType.toUpperCase()} tests: ${result.message}`, 'error');
      }
    } catch (error) {
      addLog(`Error in ${testType.toUpperCase()} test generation: ${(error as Error).message}`, 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleLiveExecution = async () => {
    if (!websiteUrl) {
      addLog('Please enter a website URL first', 'error');
      return;
    }

    setIsLoading(true);
    addLog(`Starting live test execution for: ${websiteUrl}`, 'info', 'Live Executor');

    try {
      const response = await fetch('http://localhost:9000/execute-live-comprehensive', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url: websiteUrl,
          enableScreenshots: true,
          enableVideoRecording: true
        })
      });
      
      const result = await response.json();
      
      if (result.success) {
        dispatch({ type: 'SET_EXECUTION_ID', payload: result.executionId });
        addLog(`Live execution started with ID: ${result.executionId}`, 'success', 'Live Executor');
      } else {
        addLog(`Live execution failed: ${result.message}`, 'error');
      }
    } catch (error) {
      addLog(`Error in live execution: ${(error as Error).message}`, 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setUploadFile(file);
      addLog(`File selected: ${file.name}`, 'info');
    }
  };

  const handleBRDUpload = async () => {
    if (!uploadFile) {
      addLog('Please select a file first', 'error');
      return;
    }

    setIsLoading(true);
    dispatch({ type: 'SET_EXECUTING', payload: true });
    dispatch({ type: 'SET_STAGE', payload: 'Processing BRD document...' });

    try {
      // Update agent status to busy for analyzer
      dispatch({ 
        type: 'UPDATE_AGENT', 
        payload: { id: 'analyzer', name: 'Analyzer', status: 'busy', description: 'Analyzing BRD document' }
      });

      addLog('Starting BRD analysis...', 'info', 'Analyzer');
      
      const response = await apiService.uploadBRD(uploadFile);
      
      if (response.success && response.userStories) {
        dispatch({ type: 'SET_USER_STORIES', payload: response.userStories });
        dispatch({ type: 'SET_SHOW_USER_STORIES', payload: true });
        dispatch({ 
          type: 'UPDATE_AGENT', 
          payload: { id: 'analyzer', name: 'Analyzer', status: 'active', description: 'BRD analysis complete' }
        });
        addLog(`Generated ${response.userStories.length} user stories from BRD`, 'success', 'Analyzer');
        dispatch({ type: 'SET_STAGE', payload: 'User stories ready - Choose next action' });
      } else {
        addLog('Failed to process BRD: ' + response.message, 'error');
      }
    } catch (error) {
      addLog('Error processing BRD: ' + (error as Error).message, 'error');
    } finally {
      setIsLoading(false);
      dispatch({ type: 'SET_EXECUTING', payload: false });
    }
  };

  const handleGenerateTestCases = async () => {
    if (state.userStories.length === 0) {
      addLog('No user stories available to generate test cases', 'error');
      return;
    }

    setIsLoading(true);
    dispatch({ type: 'SET_EXECUTING', payload: true });
    dispatch({ type: 'SET_STAGE', payload: 'Generating test cases from user stories...' });

    try {
      dispatch({ 
        type: 'UPDATE_AGENT', 
        payload: { id: 'generator', name: 'Generator', status: 'busy', description: 'Generating test cases from user stories' }
      });

      addLog('Starting test case generation from user stories...', 'info', 'Generator');
      
      const response = await apiService.generateTestCasesFromUserStories(state.userStories);
      
      if (response.success) {
        dispatch({ type: 'SET_TEST_CASES', payload: response.testCases });
        dispatch({ type: 'SET_SHOW_USER_STORIES', payload: false });
        dispatch({ 
          type: 'UPDATE_AGENT', 
          payload: { id: 'generator', name: 'Generator', status: 'active', description: 'Test cases generated' }
        });
        addLog(`Generated ${response.testCases.length} test cases from user stories`, 'success', 'Generator');
        dispatch({ type: 'SET_STAGE', payload: 'Test cases ready for execution' });
      } else {
        addLog('Failed to generate test cases: ' + response.message, 'error');
      }
    } catch (error) {
      addLog('Error generating test cases: ' + (error as Error).message, 'error');
    } finally {
      setIsLoading(false);
      dispatch({ type: 'SET_EXECUTING', payload: false });
    }
  };

  const handleDownloadUserStories = async (format: 'csv' | 'json' = 'csv') => {
    if (state.userStories.length === 0) {
      addLog('No user stories available to download', 'error');
      return;
    }

    try {
      addLog(`Downloading user stories as ${format.toUpperCase()}...`, 'info');
      const blob = await apiService.downloadUserStories(state.userStories, format);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `user_stories_${new Date().toISOString().split('T')[0]}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      addLog(`User stories downloaded successfully as ${format.toUpperCase()}`, 'success');
    } catch (error) {
      addLog('Error downloading user stories: ' + (error as Error).message, 'error');
    }
  };

  const handleEnhancedAnalysis = async () => {
    if (!websiteUrl) {
      addLog('Please enter a website URL', 'error');
      return;
    }

    console.log('[Dashboard] Starting ENHANCED website analysis with API discovery for:', websiteUrl);
    setIsLoading(true);
    dispatch({ type: 'SET_EXECUTING', payload: true });

    try {
      addLog(`Starting ENHANCED analysis with API discovery for: ${websiteUrl}`, 'info', 'Enhanced Analyzer');
      addLog('Discovering APIs, analyzing performance, security, visual, and accessibility...', 'info', 'Enhanced Analyzer');
      
      const response = await apiService.analyzeWebsiteEnhanced(websiteUrl);
      console.log('[Dashboard] Enhanced analysis response:', response);
      
      if (response.success) {
        console.log('[Dashboard] ENHANCED ANALYSIS - Generated test cases:', response.testCases.map(tc => tc.title));
        dispatch({ type: 'SET_TEST_CASES', payload: response.testCases });
        dispatch({ type: 'SET_WEBSITE_URL', payload: websiteUrl });
        addLog(`Generated ${response.testCases.length} ENHANCED test cases with API discovery and comprehensive coverage!`, 'success', 'Enhanced Analyzer');
        
        // Count test cases by category
        const categoryCounts = response.testCases.reduce((acc, tc) => {
          const category = tc.category || 'FUNCTIONAL';
          acc[category] = (acc[category] || 0) + 1;
          return acc;
        }, {} as Record<string, number>);
        
        addLog(`Test case breakdown: ${Object.entries(categoryCounts).map(([cat, count]) => `${cat}: ${count}`).join(', ')}`, 'info', 'Enhanced Analyzer');
        
        // AUTO-EXECUTE ENHANCED TESTS
        console.log('[Dashboard] Auto-executing enhanced tests');
        setTimeout(() => {
          handleEnhancedTestExecution(response.testCases);
        }, 1000);
      } else {
        addLog('Failed to perform enhanced analysis: ' + response.message, 'error');
      }
    } catch (error) {
      console.error('[Dashboard] Enhanced analysis error:', error);
      addLog('Error in enhanced analysis: ' + (error as Error).message, 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleTestExecution = async () => {
    console.log('[Dashboard] handleTestExecution called');
    console.log('[Dashboard] Test cases available:', state.testCases.length);
    
    if (state.testCases.length === 0) {
      console.log('[Dashboard] No test cases available');
      addLog('No test cases available for execution', 'error');
      return;
    }

    await handleTestExecutionWithCases(state.testCases);
  };

  const handleTestExecutionWithCases = async (testCases: TestCase[]) => {
    console.log('[Dashboard] handleTestExecutionWithCases called');
    console.log('[Dashboard] Test cases provided:', testCases.length);

    console.log('[Dashboard] Starting test execution...');
    setIsLoading(true);
    dispatch({ type: 'SET_EXECUTING', payload: true });

    try {
      addLog('Starting test execution...', 'info', 'Executor');
      
      // Call the API and let Socket.IO handle the real-time updates
      console.log('[Dashboard] Calling apiService.executeTests...');
      const response = await apiService.executeTests(testCases);
      console.log('[Dashboard] Test execution completed:', response);
      
      if (response.success) {
        dispatch({ type: 'SET_EXECUTION_ID', payload: response.executionId });
        addLog('Test execution completed successfully', 'success', 'Validator');
      } else {
        addLog('Test execution failed', 'error');
      }
    } catch (error) {
      console.error('[Dashboard] Test execution error:', error);
      addLog('Error executing tests: ' + (error as Error).message, 'error');
    } finally {
      setIsLoading(false);
      dispatch({ type: 'SET_EXECUTING', payload: false });
    }
  };

  const handleEnhancedTestExecution = async (testCases: TestCase[]) => {
    console.log('[Dashboard] handleEnhancedTestExecution called');
    console.log('[Dashboard] Enhanced test cases provided:', testCases.length);

    console.log('[Dashboard] Starting enhanced test execution with categorization...');
    setIsLoading(true);
    dispatch({ type: 'SET_EXECUTING', payload: true });

    try {
      addLog('Starting enhanced test execution with category-specific handling...', 'info', 'Enhanced Executor');
      
      // Call the enhanced API endpoint
      console.log('[Dashboard] Calling apiService.executeEnhancedTests...');
      const response = await apiService.executeEnhancedTests(testCases, websiteUrl);
      console.log('[Dashboard] Enhanced test execution completed:', response);
      
      if (response.success) {
        dispatch({ type: 'SET_EXECUTION_ID', payload: response.executionId });
        
        // Log category breakdown of results
        const categoryResults = (response.results || []).reduce((acc, result) => {
          const category = result.category || 'FUNCTIONAL';
          acc[category] = (acc[category] || 0) + 1;
          return acc;
        }, {} as Record<string, number>);
        
        addLog(`Enhanced test execution completed: ${Object.entries(categoryResults).map(([cat, count]) => `${cat}: ${count}`).join(', ')}`, 'success', 'Enhanced Executor');
      } else {
        addLog('Enhanced test execution failed', 'error');
      }
    } catch (error) {
      console.error('[Dashboard] Enhanced test execution error:', error);
      addLog('Error executing enhanced tests: ' + (error as Error).message, 'error');
    } finally {
      setIsLoading(false);
      dispatch({ type: 'SET_EXECUTING', payload: false });
    }
  };

  const handleReset = () => {
    resetExecution();
    setSelectedMode(null);
    setUploadFile(null);
    setWebsiteUrl('');
    setIsLoading(false);
  };

  // If a tab other than dashboard is active, render the tab content
  if (activeTab !== 'dashboard') {
    const tabContent = {
      logs: <LogsTab />,
      userstories: <UserStoriesTab />,
      testcases: <TestCasesTab />,
      testresults: <TestResultsTab />,
      testscripts: <TestScriptsTab />,
      reports: <ReportsTab />,
      healing: <AdvancedHealingInterface 
        onExecuteHealing={handleAdvancedHealing}
        healingResults={healingResults}
        isLoading={isHealingLoading}
      />
    };

    return (
      <div className="flex-1 overflow-hidden bg-white">
        {tabContent[activeTab as keyof typeof tabContent]}
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-hidden bg-white">
      <div className="h-full overflow-y-auto scroll-container p-6">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-slate-800 mb-2">Testing Agent</h1>
              <p className="text-gray-400">Intelligent test case generation and execution platform</p>
            </div>
            <button
              onClick={handleReset}
              className="flex items-center space-x-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-800 rounded-lg transition-colors"
            >
              <RotateCcw className="w-4 h-4" />
              <span>Reset</span>
            </button>
          </div>
        </div>

      {/* Agent Status Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {state.agents.map((agent) => (
          <AgentCard key={agent.id} agent={agent} />
        ))}
      </div>


      {/* Current Stage - Enhanced with Professional Typography */}
      <div className="mb-8 p-4 bg-gradient-to-r from-slate-50 to-blue-50 rounded-lg border border-slate-200 shadow-sm">
        <div className="flex items-center space-x-3">
          <div className="w-3 h-3 bg-blue-500 rounded-full animate-pulse"></div>
          <h2 className="text-lg font-bold text-slate-900">Current Stage</h2>
        </div>
        <p className="text-slate-700 font-semibold mt-2">
          {(() => {
            // Priority: executor > generator > analyzer > validator
            const priority = ['executor', 'generator', 'analyzer', 'validator'];
            
            // Find the highest priority active agent
            for (const agentId of priority) {
              const agent = state.agents.find(a => a.id === agentId);
              if (agent && (agent.status === 'busy' || agent.status === 'active')) {
                let statusText = '';
                if (agent.status === 'busy') {
                  statusText = 'Processing';
                } else if (agent.status === 'active') {
                  statusText = 'Active';
                }
                
                // More descriptive status based on agent and current context
                if (agent.id === 'executor' && state.isExecuting) {
                  statusText = 'Running tests';
                } else if (agent.id === 'generator' && agent.status === 'busy') {
                  statusText = 'Generating test cases';
                } else if (agent.id === 'analyzer' && agent.status === 'busy') {
                  statusText = 'Analyzing website';
                }
                
                return `${agent.name} - ${statusText}`;
              }
            }
            
            // Check if any agent is processing
            const anyActiveAgent = state.agents.find(a => a.status !== 'idle');
            if (anyActiveAgent) {
              return `${anyActiveAgent.name} - ${anyActiveAgent.status.charAt(0).toUpperCase() + anyActiveAgent.status.slice(1)}`;
            }
            
            // Default fallback
            return state.currentStage || 'Idle - Waiting for input';
          })()}
        </p>
      </div>

      {/* Mode Selection */}
      {!selectedMode && !state.isExecuting && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid grid-cols-1 md:grid-cols-2 gap-6"
        >
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setSelectedMode('brd')}
            className="p-6 bg-slate-50 border-2 border-slate-200 hover:border-blue-500 rounded-lg transition-all duration-300 group"
          >
            <div className="flex items-center space-x-4 mb-4">
              <div className="p-3 bg-blue-100 rounded-lg group-hover:bg-blue-200 transition-colors">
                <Upload className="w-8 h-8 text-blue-700" />
              </div>
              <div className="text-left">
                <h3 className="text-xl font-bold text-slate-900">BRD Upload Mode</h3>
                <p className="text-slate-700 font-medium">Upload and analyze Business Requirements Document</p>
              </div>
            </div>
            <ul className="text-sm text-slate-600 font-medium space-y-1 text-left">
              <li>• Support for PDF, DOCX, TXT formats</li>
              <li>• Automatic requirement analysis</li>
              <li>• Functional test case generation</li>
            </ul>
          </motion.button>

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => setSelectedMode('website')}
            className="p-6 bg-slate-50 border-2 border-slate-200 hover:border-green-500 rounded-lg transition-all duration-300 group"
          >
            <div className="flex items-center space-x-4 mb-4">
              <div className="p-3 bg-green-100 rounded-lg group-hover:bg-green-200 transition-colors">
                <Globe className="w-8 h-8 text-green-700" />
              </div>
              <div className="text-left">
                <h3 className="text-xl font-bold text-slate-900">Website URL Mode</h3>
                <p className="text-slate-700 font-medium">Analyze website and auto-execute tests</p>
              </div>
            </div>
            <ul className="text-sm text-slate-600 font-medium space-y-1 text-left">
              <li>• Complete website scanning</li>
              <li>• Functional, UI, and edge test cases</li>
              <li>• Automatic test execution</li>
            </ul>
          </motion.button>
        </motion.div>
      )}

      {/* BRD Upload Interface */}
      {selectedMode === 'brd' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-slate-50 rounded-lg p-6 border border-slate-200"
        >
          <div className="flex items-center space-x-3 mb-6">
            <FileText className="w-6 h-6 text-blue-400" />
            <h2 className="text-xl font-semibold text-slate-800">BRD Upload Mode</h2>
          </div>

          {/* File Upload Section */}
          {!state.showUserStories && state.userStories.length === 0 && (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-2">
                  Upload Business Requirements Document
                </label>
                <input
                  type="file"
                  accept=".pdf,.docx,.txt"
                  onChange={handleFileUpload}
                  className="block w-full text-sm text-slate-600 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-blue-500 file:text-white hover:file:bg-blue-600 transition-colors"
                />
                {uploadFile && (
                  <p className="mt-2 text-sm text-green-600">
                    Selected: {uploadFile.name} ({Math.round(uploadFile.size / 1024)} KB)
                  </p>
                )}
              </div>

              <button
                onClick={handleBRDUpload}
                disabled={!uploadFile || isLoading}
                className="flex items-center space-x-2 px-6 py-2 bg-blue-500 hover:bg-blue-600 disabled:bg-slate-300 disabled:text-slate-500 text-white rounded-lg transition-colors"
              >
                <Upload className="w-4 h-4" />
                <span>{isLoading ? 'Processing...' : 'Generate User Stories'}</span>
              </button>
            </div>
          )}

          {/* User Stories Display */}
          {state.showUserStories && state.userStories.length > 0 && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-slate-800">Generated User Stories ({state.userStories.length})</h3>
                <div className="flex space-x-2">
                  <button
                    onClick={() => handleDownloadUserStories('csv')}
                    className="flex items-center space-x-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-slate-800 rounded-lg transition-colors text-sm"
                  >
                    <Download className="w-4 h-4" />
                    <span>CSV</span>
                  </button>
                  <button
                    onClick={() => handleDownloadUserStories('json')}
                    className="flex items-center space-x-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-slate-800 rounded-lg transition-colors text-sm"
                  >
                    <Download className="w-4 h-4" />
                    <span>JSON</span>
                  </button>
                </div>
              </div>

              {/* User Stories List */}
              <div className="max-h-96 overflow-y-auto space-y-4 pr-2">
                {state.userStories.map((story, index) => (
                  <div key={story.id} className="bg-white rounded-lg p-4 border border-slate-300">
                    <div className="flex items-start justify-between mb-2">
                      <h4 className="font-semibold text-slate-800 text-sm">#{index + 1}: {story.title}</h4>
                      <span className={`px-2 py-1 rounded text-xs font-medium ${
                        story.priority === 'high' ? 'bg-red-600 text-slate-800' :
                        story.priority === 'medium' ? 'bg-yellow-600 text-slate-800' :
                        'bg-green-600 text-slate-800'
                      }`}>
                        {story.priority}
                      </span>
                    </div>
                    <div className="space-y-2 text-sm">
                      <p className="text-blue-300"><strong>As a:</strong> {story.asA}</p>
                      <p className="text-green-300"><strong>I want:</strong> {story.iWant}</p>
                      <p className="text-yellow-300"><strong>So that:</strong> {story.soThat}</p>
                      <div className="text-gray-300">
                        <strong>Acceptance Criteria:</strong>
                        <ul className="list-disc list-inside mt-1 ml-2">
                          {story.acceptanceCriteria.map((criteria, idx) => (
                            <li key={idx}>{criteria}</li>
                          ))}
                        </ul>
                      </div>
                      {story.estimatedEffort && (
                        <p className="text-purple-300"><strong>Effort:</strong> {story.estimatedEffort}</p>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              {/* Action Buttons */}
              <div className="bg-white rounded-lg p-4 border border-slate-300">
                <h4 className="text-slate-800 font-semibold mb-3">Next Steps</h4>
                <p className="text-gray-300 text-sm mb-4">
                  Do you want to generate test cases from these user stories?
                </p>
                <div className="flex space-x-4">
                  <button
                    onClick={handleGenerateTestCases}
                    disabled={isLoading}
                    className="flex items-center space-x-2 px-6 py-2 bg-green-600 hover:bg-green-700 disabled:bg-slate-200 text-slate-800 rounded-lg transition-colors"
                  >
                    <ArrowRight className="w-4 h-4" />
                    <span>{isLoading ? 'Generating...' : 'Generate Test Cases'}</span>
                  </button>
                  <button
                    onClick={() => {
                      dispatch({ type: 'SET_SHOW_USER_STORIES', payload: false });
                      dispatch({ type: 'SET_USER_STORIES', payload: [] });
                      setUploadFile(null);
                    }}
                    className="px-6 py-2 bg-slate-200 hover:bg-slate-100 text-slate-800 rounded-lg transition-colors"
                  >
                    Start Over
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Test Cases Ready for Execution */}
          {!state.showUserStories && state.testCases.length > 0 && (
            <div className="space-y-4">
              <div className="bg-green-900/20 border border-green-700 rounded-lg p-4">
                <h3 className="text-green-400 font-semibold mb-2">Test Cases Generated Successfully!</h3>
                <p className="text-gray-300 text-sm mb-4">
                  {state.testCases.length} test cases have been generated from your user stories and are ready for execution.
                </p>
                {/* List of Test Cases with Endpoints */}
                <div className="space-y-4">
                  {state.testCases.map((testCase) => (
                    <div key={testCase.id} className="bg-white rounded-lg p-4 border border-slate-300">
                      <h4 className="font-semibold text-slate-800 text-sm mb-2">{testCase.title}</h4>
                      <div className="text-gray-300 text-sm mb-2"><strong>Steps:</strong> {Array.isArray(testCase.steps) ? testCase.steps.join(' | ') : testCase.steps}</div>
                      <div className="text-green-300 text-sm mb-2"><strong>Expected Result:</strong> {testCase.expectedResult}</div>
                      {testCase.actualResult && <div className="text-yellow-300 text-sm mb-2"><strong>Actual Result:</strong> {testCase.actualResult}</div>}
                      {/* Endpoints Section */}
                      {testCase.endpoints && testCase.endpoints.length > 0 && (
                        <div className="test-case-endpoints mt-2">
                          <strong className="text-blue-400">Endpoints:</strong>
                          <ul className="list-disc list-inside ml-4">
                            {testCase.endpoints.map((endpoint, idx) => (
                              <li key={idx}>
                                <a href={endpoint} target="_blank" rel="noopener noreferrer" className="text-blue-300 underline">{endpoint}</a>
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
                <button
                  onClick={handleTestExecution}
                  disabled={isLoading}
                  className="flex items-center space-x-2 px-6 py-2 bg-green-600 hover:bg-green-700 disabled:bg-slate-200 text-slate-800 rounded-lg transition-colors mt-4"
                >
                  <Play className="w-4 h-4" />
                  <span>Execute Test Cases</span>
                </button>
              </div>
            </div>
          )}
        </motion.div>
      )}

      {/* Website URL Interface */}
      {selectedMode === 'website' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-slate-50 rounded-lg p-6 border border-slate-200"
        >
          <div className="flex items-center space-x-3 mb-6">
            <Globe className="w-6 h-6 text-green-400" />
            <h2 className="text-xl font-semibold text-slate-800">Website URL Mode</h2>
          </div>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Website URL
              </label>
              <input
                type="url"
                value={websiteUrl}
                onChange={(e) => setWebsiteUrl(e.target.value)}
                placeholder="https://example.com"
                className="w-full px-4 py-2 bg-white border border-slate-300 rounded-lg text-slate-800 placeholder-slate-500 focus:border-green-500 focus:ring-1 focus:ring-green-500"
              />
            </div>

            <div className="space-y-4">
              <p className="text-sm text-slate-600 mb-4">
                Generate comprehensive test suite with all categories: Functional, UI, API, Performance, Security, Visual, and Accessibility testing
              </p>
              
              {/* Main Analysis Button */}
                <button
                  onClick={handleEnhancedAnalysis}
                  disabled={!websiteUrl || isLoading}
                  className="w-full flex items-center justify-center space-x-2 px-6 py-3 bg-slate-100 hover:bg-slate-200 disabled:bg-slate-300 text-black rounded-lg font-bold text-lg transition-colors shadow-md border border-slate-300"
                >
                  <Zap className="w-5 h-5 text-black" />
                  <span>{isLoading ? 'Generating...' : 'Generate All Test Cases & Execute'}</span>
                </button>

              {/* Advanced Testing Options */}
              <div className="mt-6 p-4 bg-slate-50 rounded-lg border border-slate-200">
                <h4 className="text-sm font-semibold text-slate-800 mb-3">Advanced Testing Options</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  <button
                    onClick={() => handleAdvancedHealing(websiteUrl, 'comprehensive')}
                    disabled={!websiteUrl || isHealingLoading}
                    className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-violet-500 to-purple-500 hover:from-violet-600 hover:to-purple-600 text-white rounded-lg transition-all duration-200 shadow-sm text-sm"
                  >
                    <RotateCcw className="w-4 h-4" />
                    <span>{isHealingLoading ? 'Healing...' : 'Self-Healing Test'}</span>
                  </button>
                  
                  <button
                    onClick={() => handleLiveExecution()}
                    disabled={!websiteUrl || isLoading}
                    className="flex items-center space-x-2 px-4 py-2 bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600 text-white rounded-lg transition-all duration-200 shadow-sm text-sm"
                  >
                    <Play className="w-4 h-4" />
                    <span>Live Execution</span>
                  </button>
                </div>
              </div>
              
              {isLoading && (
                <div className="bg-white rounded-lg p-4 space-y-2 border border-slate-200">
                  <div className="text-sm text-slate-700">
                    <div className="font-semibold mb-2 text-slate-800">Generating comprehensive test coverage:</div>
                    <div className="space-y-1 text-xs text-slate-600">
                      <div>• 🔍 Discovering API endpoints and analyzing structure</div>
                      <div>• 🎯 Functional: Core features and user workflows</div>
                      <div>• 🎨 UI/Visual: Interface components and responsiveness</div>
                      <div>• ⚡ Performance: Load times and optimization</div>
                      <div>• 🛡️ Security: Headers, vulnerabilities, and protection</div>
                      <div>• ♿ Accessibility: WCAG compliance and usability</div>
                    </div>
                  </div>
                  <div className="text-xs text-slate-500">
                    Analyzing website structure and generating maximum test coverage...
                  </div>
                </div>
              )}
            </div>
          </div>
        </motion.div>
      )}
      
      {/* Detailed Reports Section */}
      {(state.qaDetailedReport || state.businessSummaryReport) && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-8 space-y-6"
        >
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* QA Detailed Report */}
            {state.qaDetailedReport && (
              <div className="bg-white rounded-lg p-6">
                <div className="flex items-center mb-4">
                  <FileText className="w-5 h-5 text-blue-400 mr-2" />
                  <h3 className="text-lg font-semibold text-slate-800">QA-Detailed Report</h3>
                </div>
                <div className="bg-slate-50 rounded-lg p-4 max-h-96 overflow-y-auto">
                  <pre className="text-sm text-gray-300 whitespace-pre-wrap font-mono">
                    {state.qaDetailedReport}
                  </pre>
                </div>
              </div>
            )}
            
            {/* Business Summary Report */}
            {state.businessSummaryReport && (
              <div className="bg-white rounded-lg p-6">
                <div className="flex items-center mb-4">
                  <Target className="w-5 h-5 text-green-400 mr-2" />
                  <h3 className="text-lg font-semibold text-slate-800">Business Summary</h3>
                </div>
                <div className="bg-slate-50 rounded-lg p-4 max-h-96 overflow-y-auto">
                  <pre className="text-sm text-gray-300 whitespace-pre-wrap font-mono">
                    {state.businessSummaryReport}
                  </pre>
                </div>
              </div>
            )}
          </div>
        </motion.div>
      )}
      </div>
    </div>
  );
}
