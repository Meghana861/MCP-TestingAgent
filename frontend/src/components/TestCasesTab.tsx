import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  TestTube,
  CheckCircle,
  XCircle,
  AlertCircle,
  ChevronDown,
  ChevronRight,
  Download,
  Database,
  TrendingUp,
  Shield,
  Eye,
  Accessibility,
  Settings,
  Code,
  Play,
  Activity,
  Zap
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiService } from '../services/api';

function getTestCasesCSV(testCases: any[]) {
  const headers = ['ID', 'Title', 'Description', 'Category', 'Priority', 'Status', 'Expected Result', 'Steps'];
  return [
    headers.join(','),
    ...testCases.map(tc => [
      tc.id,
      `"${tc.title.replace(/"/g, '""')}"`,
      `"${tc.description.replace(/"/g, '""')}"`,
      tc.category || 'FUNCTIONAL',
      tc.priority || 'Medium',
      tc.status || 'pending',
      `"${tc.expectedResult.replace(/"/g, '""')}"`,
      `"${(Array.isArray(tc.steps) ? tc.steps.join('; ') : tc.steps).replace(/"/g, '""')}"`
    ].join(','))
  ].join('\n');
}

function getTestCasesHTML(testCases: any[]) {
  return `
    <!DOCTYPE html>
    <html>
    <head>
      <title>Test Cases Report</title>
      <style>
        body { font-family: Arial, sans-serif; margin: 20px; line-height: 1.6; }
        h1 { color: #333; border-bottom: 2px solid #333; padding-bottom: 10px; }
        .test-case { margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }
        .test-header { background: #f8f9fa; padding: 10px; margin: -15px -15px 10px -15px; border-radius: 5px 5px 0 0; }
        .test-title { font-weight: bold; font-size: 16px; color: #1f2937; }
        .test-meta { color: #6b7280; font-size: 14px; margin-top: 5px; }
        .test-description { margin: 10px 0; }
        .test-steps { background: #f3f4f6; padding: 10px; border-radius: 3px; margin: 10px 0; }
        .step { margin: 5px 0; }
        .expected-result { background: #ecfdf5; padding: 10px; border-radius: 3px; border-left: 4px solid #10b981; }
        @media print { body { margin: 0; } .test-case { page-break-inside: avoid; } }
      </style>
    </head>
    <body>
      <h1>Test Cases Report</h1>
      <p><strong>Generated:</strong> ${new Date().toLocaleString()}</p>
      <p><strong>Total Test Cases:</strong> ${testCases.length}</p>
      <hr>
      ${testCases.map((tc) => `
        <div class="test-case">
          <div class="test-header">
            <div class="test-title">TC-${tc.id}: ${tc.title}</div>
            <div class="test-meta">
              Category: ${tc.category || 'FUNCTIONAL'} | 
              Priority: ${tc.priority || 'Medium'} | 
              Status: ${tc.status || 'pending'}
            </div>
          </div>
          <div class="test-description">
            <strong>Description:</strong> ${tc.description}
          </div>
          <div class="test-steps">
            <strong>Test Steps:</strong>
            <ol>
              ${(Array.isArray(tc.steps) ? tc.steps : [tc.steps]).map((step: string) => `<li class="step">${step}</li>`).join('')}
            </ol>
          </div>
          <div class="expected-result">
            <strong>Expected Result:</strong> ${tc.expectedResult}
          </div>
        </div>
      `).join('')}
    </body>
    </html>
  `;
}

export function TestCasesTab() {
  const { state, addLog, dispatch } = useApp();
  const [expandedTestCase, setExpandedTestCase] = useState<string | null>(null);
  const [isExecuting, setIsExecuting] = useState(false);
  const [executionLogs, setExecutionLogs] = useState<Array<{timestamp: string, message: string, level: string}>>([]);

  const getTestCaseIcon = (status: 'pending' | 'passed' | 'failed' | 'running') => {
    switch (status) {
      case 'passed':
        return <CheckCircle className="w-5 h-5 text-green-400" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-400" />;
      case 'running':
        return <div className="w-5 h-5 border-2 border-yellow-400 border-t-transparent rounded-full animate-spin" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-400" />;
    }
  };

  const downloadReport = async (format: 'pdf' | 'csv') => {
    try {
      await apiService.downloadReport(format);
      addLog(`Report downloaded as ${format.toUpperCase()}`, 'success');
    } catch (error) {
      addLog('Error downloading report: ' + (error as Error).message, 'error');
    }
  };

  const downloadTestCases = (format: 'pdf' | 'csv') => {
    try {
      if (state.testCases.length === 0) {
        addLog('No test cases available for download', 'error');
        return;
      }
      if (format === 'csv') {
        const csvContent = getTestCasesCSV(state.testCases);
        const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
        const link = document.createElement('a');
        const url = URL.createObjectURL(blob);
        link.setAttribute('href', url);
        link.setAttribute('download', `test-cases-${new Date().toISOString().split('T')[0]}.csv`);
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      } else {
        const htmlContent = getTestCasesHTML(state.testCases);
        const blob = new Blob([htmlContent], { type: 'text/html' });
        const link = document.createElement('a');
        const url = URL.createObjectURL(blob);
        link.setAttribute('href', url);
        link.setAttribute('download', `test-cases-${new Date().toISOString().split('T')[0]}.html`);
        link.style.visibility = 'hidden';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      }
      addLog(`Test cases downloaded as ${format.toUpperCase()}`, 'success');
    } catch (error) {
      addLog(`Error downloading test cases as ${format.toUpperCase()}: ${(error as Error).message}`, 'error');
    }
  };

  const handleExecuteTests = async () => {
    if (state.testCases.length === 0) {
      addLog('No test cases available for execution', 'error');
      return;
    }
    
    if (!state.websiteUrl) {
      addLog('No website URL available. Please analyze a website first.', 'error');
      return;
    }
    
    setIsExecuting(true);
    addLog(`🚀 Starting ENHANCED execution of ${state.testCases.length} test cases with video recording...`, 'info', 'Enhanced Test Executor');
    setExecutionLogs([]);
    const initialLog = {
      timestamp: new Date().toISOString(),
      message: `Executing ${state.testCases.length} test cases with comprehensive testing and video recording`,
      level: 'info'
    };
    setExecutionLogs([initialLog]);
    try {
      const response = await apiService.executeEnhancedTests(state.testCases, state.websiteUrl);
      if (response.success) {
        addLog(`✅ Enhanced test execution completed! Execution ID: ${response.executionId}`, 'success', 'Enhanced Test Executor');
        setExecutionLogs(prev => [...prev, {
          timestamp: new Date().toISOString(),
          message: `Enhanced test execution completed with video recording and script generation. ID: ${response.executionId}`,
          level: 'success'
        }]);
        dispatch({ type: 'SET_EXECUTION_ID', payload: response.executionId });
      } else {
        addLog(`❌ Enhanced test execution failed`, 'error', 'Enhanced Test Executor');
        setExecutionLogs(prev => [...prev, {
          timestamp: new Date().toISOString(),
          message: `Enhanced execution failed`,
          level: 'error'
        }]);
      }
    } catch (error) {
      const errorMessage = `Error executing enhanced tests: ${(error as Error).message}`;
      addLog(`❌ ${errorMessage}`, 'error', 'Enhanced Test Executor');
      setExecutionLogs(prev => [...prev, {
        timestamp: new Date().toISOString(),
        message: errorMessage,
        level: 'error'
      }]);
    } finally {
      setIsExecuting(false);
    }
  };

  const passedCount = state.testCases.filter(tc => tc.status === 'passed').length;
  const failedCount = state.testCases.filter(tc => tc.status === 'failed').length;
  const pendingCount = state.testCases.filter(tc => tc.status === 'pending').length;
  const totalExecuted = passedCount + failedCount;
  const successRate = totalExecuted > 0 ? (passedCount / totalExecuted * 100).toFixed(1) : '0.0';

  return (
    <div className="h-full overflow-y-auto scroll-container p-6">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-800 mb-2">Test Cases</h1>
            <p className="text-gray-400">Generated and executed test cases</p>
          </div>
          <div className="flex items-center space-x-3">
            {state.testCases.length > 0 && (
              <>
                <button
                  onClick={handleExecuteTests}
                  disabled={isExecuting}
                  className={`flex items-center space-x-2 px-6 py-3 rounded-lg font-medium transition-all duration-200 ${
                    isExecuting 
                      ? 'bg-gray-300 text-gray-500 cursor-not-allowed' 
                      : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg hover:shadow-xl transform hover:scale-105'
                  }`}
                  title="Execute all test cases with API and UI validation"
                >
                  {isExecuting ? (
                    <>
                      <div className="w-4 h-4 border-2 border-gray-400 border-t-transparent rounded-full animate-spin" />
                      <span>Executing Tests...</span>
                    </>
                  ) : (
                    <>
                      <Play className="w-5 h-5" />
                      <span>Execute Tests ({state.testCases.length})</span>
                    </>
                  )}
                </button>
                <div className="w-px h-8 bg-gray-300"></div>
                <button
                  onClick={() => downloadTestCases('pdf')}
                  className="px-3 py-2 bg-red-600 hover:bg-red-700 text-white text-sm rounded-lg transition-colors"
                  title="Download Test Cases as PDF"
                >
                  <Download className="w-4 h-4 inline mr-1" />
                  PDF
                </button>
                <button
                  onClick={() => downloadTestCases('csv')}
                  className="px-3 py-2 bg-green-600 hover:bg-green-700 text-white text-sm rounded-lg transition-colors"
                  title="Download Test Cases as CSV"
                >
                  <Download className="w-4 h-4 inline mr-1" />
                  CSV
                </button>
              </>
            )}
          </div>
        </div>
      </div>

      {state.testCases.length === 0 ? (
        <div className="text-center text-gray-500 py-12">
          <TestTube className="w-16 h-16 mx-auto mb-4 opacity-50" />
          <p className="text-lg">No test cases generated yet</p>
          <p className="text-sm">Upload a BRD or analyze a website to generate test cases</p>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-3xl font-bold text-slate-800 mb-1">{successRate}%</div>
              <div className="text-sm text-gray-400">Success Rate</div>
              <div className="w-full bg-slate-100 rounded-full h-2 mt-2">
                <div 
                  className="bg-gradient-to-r from-green-500 to-green-400 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${successRate}%` }}
                ></div>
              </div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-green-400">{passedCount}</div>
              <div className="text-sm text-gray-400">Passed</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-red-400">{failedCount}</div>
              <div className="text-sm text-gray-400">Failed</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-yellow-400">{pendingCount}</div>
              <div className="text-sm text-gray-400">Pending</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-slate-800">{state.testCases.length}</div>
              <div className="text-sm text-gray-400">Total</div>
            </div>
          </div>

          {/* Live Execution Logs */}
          {executionLogs.length > 0 && (
            <div className="bg-white rounded-lg border border-slate-200 p-4">
              <div className="flex items-center gap-2 mb-3">
                <Activity className="w-5 h-5 text-blue-500" />
                <h3 className="text-lg font-semibold text-slate-800">Live Execution Logs</h3>
                {isExecuting && (
                  <div className="flex items-center gap-2 text-sm text-blue-600">
                    <div className="w-3 h-3 border-2 border-blue-600 border-t-transparent rounded-full animate-spin" />
                    <span>Tests running...</span>
                  </div>
                )}
              </div>
              <div className="bg-slate-900 rounded-lg p-4 max-h-60 overflow-y-auto">
                {executionLogs.map((log, index) => (
                  <div key={index} className="flex items-start gap-3 mb-2 text-sm">
                    <span className="text-slate-400 text-xs font-mono min-w-0 flex-shrink-0">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                    <span className={`text-xs px-2 py-1 rounded uppercase font-bold min-w-0 flex-shrink-0 ${
                      log.level === 'success' ? 'bg-green-600 text-green-100' :
                      log.level === 'error' ? 'bg-red-600 text-red-100' :
                      log.level === 'warning' ? 'bg-yellow-600 text-yellow-100' :
                      'bg-blue-600 text-blue-100'
                    }`}>
                      {log.level}
                    </span>
                    <span className={`flex-1 ${
                      log.level === 'success' ? 'text-green-300' :
                      log.level === 'error' ? 'text-red-300' :
                      log.level === 'warning' ? 'text-yellow-300' :
                      'text-slate-300'
                    }`}>
                      {log.message}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Categorized Test Cases */}
          <div className="space-y-6">
            {[
              { category: 'API', icon: Database, color: 'blue', label: 'API Tests' },
              { category: 'PERFORMANCE', icon: TrendingUp, color: 'green', label: 'Performance Tests' },
              { category: 'SECURITY', icon: Shield, color: 'red', label: 'Security Tests' },
              { category: 'VISUAL', icon: Eye, color: 'purple', label: 'Visual Tests' },
              { category: 'ACCESSIBILITY', icon: Accessibility, color: 'yellow', label: 'Accessibility Tests' },
              { category: 'UI', icon: Settings, color: 'indigo', label: 'UI Tests' },
              { category: 'FUNCTIONAL', icon: Code, color: 'gray', label: 'Functional Tests' }
            ].map(({ category, icon: Icon, color, label }) => {
              const categoryTests = state.testCases.filter(tc => 
                tc.category?.toUpperCase() === category || 
                (category === 'FUNCTIONAL' && !tc.category)
              );
              if (categoryTests.length === 0) return null;
              const categoryPassed = categoryTests.filter(tc => tc.status === 'passed').length;
              const categoryFailed = categoryTests.filter(tc => tc.status === 'failed').length;
              const categoryPending = categoryTests.filter(tc => tc.status === 'pending').length;
              return (
                <div key={category} className="bg-slate-50 rounded-lg border border-slate-200">
                  <div className={`p-4 bg-white border-b border-blue-800 rounded-t-lg`}>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <Icon className="w-6 h-6 text-blue-800" />
                        <h3 className="text-2xl text-blue-800">
                          {label} ({categoryTests.length})
                        </h3>
                      </div>
                      <div className="flex items-center gap-4">
                        <div className="flex items-center gap-4 text-sm font-bold">
                          <span className="text-green-700">✓ {categoryPassed}</span>
                          <span className="text-red-700">✗ {categoryFailed}</span>
                          <span className="text-yellow-700">⏳ {categoryPending}</span>
                        </div>
                        {/* You can add category-specific execution here if needed */}
                      </div>
                    </div>
                  </div>
                  <div className="p-4 space-y-3">
                    {categoryTests.map((testCase, idx) => (
                      <div key={`${testCase.id}-${idx}`} className="bg-white border border-slate-300 rounded-lg overflow-hidden">
                        <button
                          onClick={() => setExpandedTestCase(
                            expandedTestCase === testCase.id ? null : testCase.id
                          )}
                          className="w-full p-4 flex items-center justify-between text-left hover:bg-slate-100 transition-colors"
                        >
                          <div className="flex items-center space-x-3">
                            {getTestCaseIcon(testCase.status)}
                            <div className="flex-1">
                              <h4 className="text-xl text-black">{testCase.title}</h4>
                              <p className="text-base text-black">
                                Priority: {testCase.priority || 'Medium'} • Category: {testCase.category || 'Functional'}
                              </p>
                            </div>
                          </div>
                          {expandedTestCase === testCase.id ? (
                            <ChevronDown className="w-5 h-5 text-blue-800" />
                          ) : (
                            <ChevronRight className="w-5 h-5 text-blue-800" />
                          )}
                        </button>
                        <AnimatePresence>
                          {expandedTestCase === testCase.id && (
                            <motion.div
                              initial={{ height: 0, opacity: 0 }}
                              animate={{ height: 'auto', opacity: 1 }}
                              exit={{ height: 0, opacity: 0 }}
                              className="border-t border-slate-300 p-4 space-y-4"
                            >
                              <div className="space-y-3">
                                <div>
                                  <h5 className="text-lg text-blue-800 mb-2">Description:</h5>
                                  <p className="text-lg text-black">{testCase.description}</p>
                                </div>
                                <div>
                                  <h5 className="text-lg text-green-800 mb-2">Test Steps:</h5>
                                  <ol className="list-decimal list-inside space-y-1 text-lg text-black ml-4">
                                    {(Array.isArray(testCase.steps) ? testCase.steps : [testCase.steps]).map((step: string, index: number) => (
                                      <li key={index}>{step}</li>
                                    ))}
                                  </ol>
                                </div>
                                <div>
                                  <h5 className="text-lg text-yellow-800 mb-2">Expected Result:</h5>
                                  <p className="text-lg text-black">{testCase.expectedResult}</p>
                                </div>
                              </div>
                            </motion.div>
                          )}
                        </AnimatePresence>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
