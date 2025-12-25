import { useState, useEffect } from 'react';
import {
  Bug,
  CheckCircle,
  XCircle,
  Download,
  Zap,
  Activity,
  Layers,
  Database,
  TrendingUp,
  Shield,
  Eye,
  Accessibility,
  Settings
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiService } from '../services/api';
import { DetailedTestResults } from './DetailedTestResults';
import { DynamicHealingReport } from './DynamicSelfHealingReport';
import DynamicLiveReportViewer from './DynamicLiveReportViewer';
import LiveTestExecutionViewer from './LiveTestExecutionViewer';
import { EnhancedTestResults } from './EnhancedTestResults';
import type { DetailedExecutionReport } from '../types';

export function TestResultsTab() {
  const { state, addLog } = useApp();
  const [detailedExecutionReport, setDetailedExecutionReport] = useState<DetailedExecutionReport | null>(null);
  const [loadingDetailedReport, setLoadingDetailedReport] = useState(false);
  const [expandedDetailedResult, setExpandedDetailedResult] = useState<string | null>(null);
  const [dynamicHealingReport, setDynamicHealingReport] = useState<any>(null);
  const [loadingDynamicReport, setLoadingDynamicReport] = useState(false);
  const [viewMode, setViewMode] = useState<'standard' | 'healing' | 'dynamic' | 'live' | 'enhanced'>('live'); // Default to live
  const [liveReports, setLiveReports] = useState<any[]>([]);

  // Listen for live report updates
  useEffect(() => {
    // Set up socket listener for live reports when available
    console.log('[TestResultsTab] Setting up live report listeners');
    
    // Fetch existing reports on load
    const fetchLatestReports = async () => {
      try {
  const response = await fetch('http://localhost:9000/latest-dynamic-reports');
        const data = await response.json();
        if (data.success && data.latest_report) {
          setLiveReports([data.latest_report]);
        }
      } catch (error) {
        console.error('Failed to fetch latest reports:', error);
      }
    };
    
    fetchLatestReports();
    
    // Import and connect to WebSocket
    import('../services/websocket').then((websocketModule) => {
      const websocketService = websocketModule.websocketService;
  websocketService.connect('http://localhost:9000').then(() => {
        // Listen for live report updates
        websocketService.onLiveReportUpdate((data: any) => {
          console.log('[TestResultsTab] Received live report update:', data);
          setLiveReports(prev => {
            const existing = prev.find(r => r.execution_id === data.execution_id);
            if (existing) {
              return prev.map(r => r.execution_id === data.execution_id ? data.report : r);
            } else {
              return [...prev, data.report];
            }
          });
        });
      }).catch(console.error);
    });
    
    return () => {
      // Cleanup
    };
  }, []);

  const loadDetailedExecutionReport = async (executionId: string) => {
    if (!executionId) return;
    
    setLoadingDetailedReport(true);
    try {
      console.log('[TestResultsTab] Loading detailed execution report for:', executionId);
      const detailedReport = await apiService.getDetailedExecutionReport(executionId);
      console.log('[TestResultsTab] Detailed execution report loaded:', detailedReport);
      setDetailedExecutionReport(detailedReport);
    } catch (error) {
      console.error('Error loading detailed execution report:', error);
      setDetailedExecutionReport(null);
      addLog('Error loading detailed execution report: ' + (error as Error).message, 'error');
    } finally {
      setLoadingDetailedReport(false);
    }
  };

  const loadDynamicHealingReport = async (testUrl: string) => {
    setLoadingDynamicReport(true);
    try {
      console.log('[TestResultsTab] Executing dynamic self-healing test for:', testUrl);
      const report = await apiService.executeDynamicSelfHealing(testUrl);
      console.log('[TestResultsTab] Dynamic healing report loaded:', report);
      setDynamicHealingReport(report);
      setViewMode('healing');
      addLog('Dynamic self-healing test completed successfully', 'success');
    } catch (error) {
      console.error('Error executing dynamic self-healing test:', error);
      setDynamicHealingReport(null);
      addLog('Error executing dynamic self-healing test: ' + (error as Error).message, 'error');
    } finally {
      setLoadingDynamicReport(false);
    }
  };

  // Load detailed execution report when executionId changes
  useEffect(() => {
    if (state.executionId) {
      loadDetailedExecutionReport(state.executionId);
    }
  }, [state.executionId]);

  // Clear detailed execution report when state is reset
  useEffect(() => {
    if (!state.executionId && !state.isExecuting && state.testCases.length === 0) {
      setDetailedExecutionReport(null);
      setExpandedDetailedResult(null);
    }
  }, [state.executionId, state.isExecuting, state.testCases.length]);

  const executedTests = state.testCases.filter(tc => tc.status === 'passed' || tc.status === 'failed');

  return (
    <div className="h-full overflow-y-auto scroll-container p-6">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-800 mb-2">Test Results</h1>
            <p className="text-slate-600">Detailed step-wise execution results and analysis</p>
          </div>
          <div className="flex items-center space-x-3">
            {/* View Mode Toggle */}
            <div className="flex rounded-lg bg-slate-100 border border-slate-200 p-1">
              <button
                onClick={() => setViewMode('live')}
                className={`px-3 py-1 rounded-md text-sm transition-colors flex items-center space-x-1 ${
                  viewMode === 'live'
                    ? 'bg-red-500 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-800 hover:bg-slate-50'
                }`}
              >
                <Activity className="w-4 h-4" />
                <span>Live</span>
              </button>
              <button
                onClick={() => setViewMode('enhanced')}
                className={`px-3 py-1 rounded-md text-sm transition-colors flex items-center space-x-1 ${
                  viewMode === 'enhanced'
                    ? 'bg-emerald-500 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-800 hover:bg-slate-50'
                }`}
              >
                <Layers className="w-4 h-4" />
                <span>Enhanced</span>
              </button>
              <button
                onClick={() => setViewMode('dynamic')}
                className={`px-3 py-1 rounded-md text-sm transition-colors flex items-center space-x-1 ${
                  viewMode === 'dynamic'
                    ? 'bg-green-500 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-800 hover:bg-slate-50'
                }`}
              >
                <span>🚀</span>
                <span>Dynamic</span>
              </button>
              <button
                onClick={() => setViewMode('standard')}
                className={`px-3 py-1 rounded-md text-sm transition-colors ${
                  viewMode === 'standard'
                    ? 'bg-blue-500 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-800 hover:bg-slate-50'
                }`}
              >
                Standard
              </button>
              <button
                onClick={() => setViewMode('healing')}
                className={`px-3 py-1 rounded-md text-sm transition-colors flex items-center space-x-1 ${
                  viewMode === 'healing'
                    ? 'bg-yellow-500 text-white shadow-sm'
                    : 'text-slate-600 hover:text-slate-800 hover:bg-slate-50'
                }`}
              >
                <Zap className="w-4 h-4" />
                <span>Healing</span>
              </button>
            </div>
            
            {/* Action Buttons */}
            {viewMode === 'standard' && state.executionId && (
              <button
                onClick={() => loadDetailedExecutionReport(state.executionId!)}
                disabled={loadingDetailedReport}
                className="px-4 py-2 bg-blue-500 hover:bg-blue-600 disabled:bg-slate-400 disabled:text-slate-200 text-white rounded-lg text-sm transition-colors shadow-sm"
              >
                {loadingDetailedReport ? 'Loading...' : 'Refresh Reports'}
              </button>
            )}
            
            {viewMode === 'healing' && (
              <button
                onClick={() => {
                  // Try to get URL from current test context or use a default
                  const targetUrl = state.testCases.length > 0 ? 
                    (state.testCases[0].endpoints?.[0] || 'https://supabase.com') : 
                    'https://supabase.com';
                  loadDynamicHealingReport(targetUrl);
                }}
                disabled={loadingDynamicReport}
                className="px-4 py-2 bg-yellow-500 hover:bg-yellow-600 disabled:bg-slate-400 disabled:text-slate-200 text-white rounded-lg text-sm transition-colors flex items-center space-x-2 shadow-sm"
              >
                <Zap className="w-4 h-4" />
                <span>{loadingDynamicReport ? 'Executing...' : 'Run Self-Healing Test'}</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Content Area */}
      {viewMode === 'live' ? (
        // Live Test Execution View
        <div className="space-y-6">
          <LiveTestExecutionViewer />
        </div>
      ) : viewMode === 'enhanced' ? (
        // Enhanced Test Results View
        <div className="space-y-6">
          {state.testCases && state.testCases.length > 0 ? (
            <div className="space-y-4">
              <div className="bg-slate-50 rounded-lg p-6">
                <h3 className="text-lg font-semibold text-slate-800 mb-4">Enhanced Test Results</h3>
                <p className="text-gray-400 text-sm mb-6">
                  Categorized test results with detailed insights across API, Performance, Security, Visual, and Accessibility testing
                </p>
                
                {/* Test Cases by Category */}
                {[
                  { category: 'API', icon: Database, color: 'blue' },
                  { category: 'PERFORMANCE', icon: TrendingUp, color: 'green' },
                  { category: 'SECURITY', icon: Shield, color: 'red' },
                  { category: 'VISUAL', icon: Eye, color: 'purple' },
                  { category: 'ACCESSIBILITY', icon: Accessibility, color: 'yellow' },
                  { category: 'FUNCTIONAL', icon: Settings, color: 'gray' }
                ].map(({ category, icon: Icon, color }) => {
                  const categoryTests = state.testCases.filter(tc => 
                    tc.category?.toUpperCase() === category || 
                    (category === 'FUNCTIONAL' && !tc.category)
                  );
                  
                  if (categoryTests.length === 0) return null;
                  
                  return (
                    <div key={category} className="mb-6">
                      <div className={`flex items-center gap-3 mb-4 p-3 bg-${color}-900/20 rounded-lg border border-${color}-700/30`}>
                        <Icon className={`w-5 h-5 text-${color}-400`} />
                        <h4 className={`text-${color}-300 font-semibold`}>
                          {category} Tests ({categoryTests.length})
                        </h4>
                      </div>
                      
                      <div className="space-y-3">
                        {categoryTests.map((testCase) => (
                          <EnhancedTestResults
                            key={testCase.id}
                            testCase={{
                              id: testCase.id,
                              title: testCase.title,
                              description: testCase.description,
                              category: testCase.category || 'FUNCTIONAL',
                              priority: testCase.priority || 'Medium',
                              status: testCase.status,
                              expectedResult: testCase.expectedResult,
                              actualResult: testCase.actualResult || '',
                              steps: Array.isArray(testCase.steps) ? testCase.steps : [testCase.steps],
                              executionTime: testCase.executionTime || 0,
                              apiResponse: testCase.detailedReport?.apiResponses?.[0],
                              performanceMetrics: testCase.detailedReport?.performanceMetrics,
                              visualDiff: null,
                              securityIssues: category === 'SECURITY' ? 'Security analysis completed' : undefined,
                              accessibilityViolations: category === 'ACCESSIBILITY' ? 'Accessibility check performed' : undefined,
                              selfHealingAttempted: testCase.selfHealingAttempted,
                              selfHealingStatus: testCase.selfHealingStatus,
                              selfHealingSteps: testCase.selfHealingSteps
                            }}
                            isExpanded={false}
                            onToggle={() => {}}
                          />
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ) : (
            <div className="text-center text-slate-500 py-12">
              <Layers className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p className="text-lg">No enhanced test results available</p>
              <p className="text-sm mb-4">Run enhanced analysis to see categorized test results with detailed insights</p>
            </div>
          )}
        </div>
      ) : viewMode === 'dynamic' ? (
        // Dynamic Live Reports View
        <div className="space-y-6">
          <DynamicLiveReportViewer 
            liveReport={liveReports.length > 0 ? liveReports[liveReports.length - 1] : null}
            isExecuting={state.isExecuting}
          />
        </div>
      ) : viewMode === 'healing' ? (
        // Dynamic Self-Healing View
        <div className="space-y-6">
          {loadingDynamicReport && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <div className="flex items-center space-x-3">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-yellow-500"></div>
                <span className="text-yellow-700">Executing dynamic self-healing test...</span>
              </div>
            </div>
          )}
          
          {dynamicHealingReport ? (
            <DynamicHealingReport
              executionId={dynamicHealingReport.execution_id || 'dynamic-healing'}
              stepResults={dynamicHealingReport.step_results || []}
              executionSummary={dynamicHealingReport.execution_summary || {
                totalSteps: 0,
                passedSteps: 0,
                healedSteps: 0,
                failedSteps: 0,
                successRate: 0,
                healingSuccessRate: 0,
                totalExecutionTime: 0
              }}
              healingAnalysis={dynamicHealingReport.healing_analysis || {}}
              liveLogs={dynamicHealingReport.live_logs || []}
              evidence={dynamicHealingReport.evidence || []}
              testCase={dynamicHealingReport.test_case || { title: 'Dynamic Self-Healing Test' }}
              targetUrl={dynamicHealingReport.target_url || (state.testCases.length > 0 ? 
                (state.testCases[0].endpoints?.[0] || 'https://supabase.com') : 
                'https://supabase.com')}
            />
          ) : (
            <div className="text-center text-slate-500 py-12">
              <Zap className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p className="text-lg">No dynamic self-healing reports available</p>
              <p className="text-sm mb-4">Execute a self-healing test to see real-time healing analysis</p>
              <button
                onClick={() => {
                  // Try to get URL from current test context or use a default
                  const targetUrl = state.testCases.length > 0 ? 
                    (state.testCases[0].endpoints?.[0] || 'https://supabase.com') : 
                    'https://supabase.com';
                  loadDynamicHealingReport(targetUrl);
                }}
                disabled={loadingDynamicReport}
                className="px-6 py-3 bg-yellow-500 hover:bg-yellow-600 disabled:bg-slate-400 disabled:text-slate-200 text-white rounded-lg transition-colors flex items-center space-x-2 mx-auto shadow-sm"
              >
                <Zap className="w-5 h-5" />
                <span>{loadingDynamicReport ? 'Executing...' : 'Run Self-Healing Test'}</span>
              </button>
            </div>
          )}
        </div>
      ) : (
        // Standard Reports View
        <div className="space-y-6">
          {/* Loading State for Detailed Reports */}
          {loadingDetailedReport && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-center space-x-3">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-500"></div>
                <span className="text-blue-700">Loading detailed step-wise execution reports...</span>
              </div>
            </div>
          )}

          {/* Enhanced Detailed Test Results */}
          {detailedExecutionReport && detailedExecutionReport.detailedReports.length > 0 && (
            <div className="space-y-6 mb-8">
              {/* Summary Header */}
              <div className="bg-white rounded-lg p-6 border border-slate-200">
                <h3 className="text-xl font-semibold text-slate-800 mb-4 flex items-center">
                  <Bug className="w-6 h-6 mr-3" />
                  Detailed Step-wise Execution Report
                </h3>
                
                <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-6">
                  <div className="text-center">
                    <div className="text-3xl font-bold text-green-400 mb-1">
                      {detailedExecutionReport.summary.passed}
                    </div>
                    <div className="text-sm text-gray-400">Tests Passed</div>
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-red-400 mb-1">
                      {detailedExecutionReport.summary.failed}
                    </div>
                    <div className="text-sm text-gray-400">Tests Failed</div>
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-blue-400 mb-1">
                      {detailedExecutionReport.summary.totalTests}
                    </div>
                    <div className="text-sm text-gray-400">Total Tests</div>
                  </div>
                  <div className="text-center">
                    <div className="text-3xl font-bold text-purple-400 mb-1">
                      {((detailedExecutionReport.summary.passed / detailedExecutionReport.summary.totalTests) * 100).toFixed(1)}%
                    </div>
                    <div className="text-sm text-gray-400">Success Rate</div>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-gray-400">
                  <div>
                    <span className="font-medium">Execution Time:</span>
                    <span className="ml-2">{detailedExecutionReport.summary.executionTime.toFixed(2)}s</span>
                  </div>
                  <div>
                    <span className="font-medium">Started:</span>
                    <span className="ml-2">{new Date(detailedExecutionReport.summary.startTime).toLocaleString()}</span>
                  </div>
                  <div>
                    <span className="font-medium">Completed:</span>
                    <span className="ml-2">{new Date(detailedExecutionReport.summary.endTime).toLocaleString()}</span>
                  </div>
                </div>
              </div>

              {/* Individual Detailed Test Reports */}
              <div className="space-y-4">
                <h4 className="text-lg font-medium text-slate-800">Individual Test Results with Step-by-Step Analysis</h4>
                {detailedExecutionReport.detailedReports.map((report) => (
                  <DetailedTestResults
                    key={report.testId}
                    report={report}
                    isExpanded={expandedDetailedResult === report.testId}
                    onToggle={() => setExpandedDetailedResult(
                      expandedDetailedResult === report.testId ? null : report.testId
                    )}
                  />
                ))}
              </div>

              {/* Export Options */}
              <div className="bg-white rounded-lg p-4 border border-slate-200">
                <h4 className="text-lg font-medium text-slate-800 mb-4">Export Detailed Reports</h4>
                <div className="flex space-x-3">
                  <button
                    onClick={() => {
                      if (state.executionId) {
                        apiService.downloadDetailedReportJSON(state.executionId)
                          .then(blob => {
                            const url = window.URL.createObjectURL(blob);
                            const a = document.createElement('a');
                            a.href = url;
                            a.download = `detailed-execution-report-${state.executionId}.json`;
                            a.click();
                            window.URL.revokeObjectURL(url);
                            addLog('Detailed report downloaded successfully', 'success');
                          })
                          .catch(error => {
                            addLog('Error downloading report: ' + error.message, 'error');
                            console.error(error);
                          });
                      }
                    }}
                    className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-slate-800 rounded-lg text-sm transition-colors"
                  >
                    <Download className="w-4 h-4" />
                    <span>Download JSON</span>
                  </button>
                  <button
                    onClick={() => loadDetailedExecutionReport(state.executionId!)}
                    className="flex items-center space-x-2 px-4 py-2 bg-gray-600 hover:bg-slate-100 text-slate-800 rounded-lg text-sm transition-colors"
                  >
                    <Bug className="w-4 h-4" />
                    <span>Refresh Reports</span>
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Enhanced Standard Reports with All Test Cases Displayed */}
          {executedTests.length === 0 ? (
            <div className="text-center text-slate-500 py-12">
              <Bug className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p className="text-lg">No test results available yet</p>
              <p className="text-sm">Run some tests to see detailed step-wise results</p>
              {state.executionId && (
                <button
                  onClick={() => loadDetailedExecutionReport(state.executionId!)}
                  className="mt-4 px-4 py-2 bg-blue-500 hover:bg-blue-600 text-white rounded-lg text-sm shadow-sm transition-colors"
                >
                  Load Detailed Reports
                </button>
              )}
            </div>
          ) : (
            <div className="space-y-6">
              {/* Enhanced Standard Reports with Detailed Test Case Information */}
              <div className="space-y-6">
                {/* Summary Header */}
                <div className="bg-white rounded-lg p-6 border border-slate-200">
                  <h3 className="text-xl font-semibold text-slate-800 mb-4 flex items-center">
                    <Bug className="w-6 h-6 mr-3" />
                    Standard Reports - All Test Case Results ({executedTests.length} executed)
                  </h3>
                  
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-6">
                    <div className="text-center">
                      <div className="text-3xl font-bold text-green-400 mb-1">
                        {executedTests.filter(t => t.status === 'passed').length}
                      </div>
                      <div className="text-sm text-gray-400">Tests Passed</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-red-400 mb-1">
                        {executedTests.filter(t => t.status === 'failed').length}
                      </div>
                      <div className="text-sm text-gray-400">Tests Failed</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-blue-400 mb-1">
                        {executedTests.length}
                      </div>
                      <div className="text-sm text-gray-400">Total Tests</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-purple-400 mb-1">
                        {executedTests.length > 0 ? ((executedTests.filter(t => t.status === 'passed').length / executedTests.length) * 100).toFixed(1) : 0}%
                      </div>
                      <div className="text-sm text-gray-400">Success Rate</div>
                    </div>
                  </div>

                  {state.executionId && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-400">
                      <div>
                        <span className="font-medium">Execution ID:</span>
                        <span className="ml-2 font-mono">{state.executionId}</span>
                      </div>
                      <div>
                        <span className="font-medium">Generated:</span>
                        <span className="ml-2">{new Date().toLocaleString()}</span>
                      </div>
                    </div>
                  )}
                </div>

                {/* Enhanced Export Options */}
                <div className="bg-white rounded-lg p-4 border border-slate-200">
                  <h4 className="text-lg font-medium text-slate-800 mb-4 flex items-center">
                    <Download className="w-5 h-5 mr-2" />
                    Export Detailed Test Reports
                  </h4>
                  <div className="flex flex-wrap gap-3">
                    {state.executionId && (
                      <>
                        <button
                          onClick={async () => {
                            try {
                              // Download PDF Report
                              const response = await fetch(`http://localhost:9000/download-report/${state.executionId}?format=pdf`);
                              if (!response.ok) {
                                const errorData = await response.json();
                                throw new Error(errorData.detail || 'Failed to download PDF');
                              }
                              
                              const blob = await response.blob();
                              const url = window.URL.createObjectURL(blob);
                              const a = document.createElement('a');
                              a.href = url;
                              a.download = `test-report-${state.executionId}.pdf`;
                              document.body.appendChild(a);
                              a.click();
                              document.body.removeChild(a);
                              window.URL.revokeObjectURL(url);
                              addLog('PDF report downloaded successfully', 'success');
                            } catch (error: any) {
                              addLog('Error downloading PDF report: ' + error.message, 'error');
                              console.error('PDF Download Error:', error);
                            }
                          }}
                          className="flex items-center space-x-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-slate-800 rounded-lg text-sm transition-colors"
                        >
                          <Download className="w-4 h-4" />
                          <span>Download PDF Report</span>
                        </button>
                        
                        <button
                          onClick={() => {
                            apiService.downloadDetailedReportJSON(state.executionId!)
                              .then(blob => {
                                const url = window.URL.createObjectURL(blob);
                                const a = document.createElement('a');
                                a.href = url;
                                a.download = `detailed-test-report-${state.executionId}.json`;
                                a.click();
                                window.URL.revokeObjectURL(url);
                                addLog('JSON report downloaded successfully', 'success');
                              })
                              .catch(error => {
                                addLog('Error downloading JSON report: ' + error.message, 'error');
                                console.error(error);
                              });
                          }}
                          className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-slate-800 rounded-lg text-sm transition-colors"
                        >
                          <Download className="w-4 h-4" />
                          <span>Download JSON</span>
                        </button>

                        <button
                          onClick={() => {
                            // Generate and download comprehensive summary
                            const summaryData = {
                              executionId: state.executionId,
                              summary: {
                                totalTests: executedTests.length,
                                passed: executedTests.filter(t => t.status === 'passed').length,
                                failed: executedTests.filter(t => t.status === 'failed').length,
                                successRate: executedTests.length > 0 ? ((executedTests.filter(t => t.status === 'passed').length / executedTests.length) * 100).toFixed(1) : 0,
                                generatedAt: new Date().toISOString()
                              },
                              testCases: executedTests
                            };
                            
                            const blob = new Blob([JSON.stringify(summaryData, null, 2)], { type: 'application/json' });
                            const url = window.URL.createObjectURL(blob);
                            const a = document.createElement('a');
                            a.href = url;
                            a.download = `test-summary-${state.executionId}.json`;
                            a.click();
                            window.URL.revokeObjectURL(url);
                            addLog('Test summary downloaded successfully', 'success');
                          }}
                          className="flex items-center space-x-2 px-4 py-2 bg-green-600 hover:bg-green-700 text-slate-800 rounded-lg text-sm transition-colors"
                        >
                          <Download className="w-4 h-4" />
                          <span>Download Summary</span>
                        </button>
                      </>
                    )}
                    
                    {state.executionId && (
                      <button
                        onClick={() => loadDetailedExecutionReport(state.executionId!)}
                        disabled={loadingDetailedReport}
                        className="flex items-center space-x-2 px-4 py-2 bg-gray-600 hover:bg-slate-100 disabled:bg-slate-100 text-slate-800 rounded-lg text-sm transition-colors"
                      >
                        <Bug className="w-4 h-4" />
                        <span>{loadingDetailedReport ? 'Loading...' : 'Refresh Reports'}</span>
                      </button>
                    )}
                  </div>
                </div>

                {/* Enhanced Detailed Test Case Display - ALL TEST CASES */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <h4 className="text-lg font-medium text-slate-800 flex items-center">
                      <Bug className="w-5 h-5 mr-2" />
                      All Test Cases - Detailed Results ({executedTests.length} completed)
                    </h4>
                    
                    {/* Show total test context */}
                    <div className="text-sm text-gray-400">
                      Total Generated: {state.testCases.length} | 
                      Executed: {executedTests.length} |
                      Pending: {state.testCases.filter(tc => tc.status === 'pending').length} |
                      Running: {state.testCases.filter(tc => tc.status === 'running').length}
                    </div>
                  </div>
                  
                  {/* Display ALL executed test cases at once */}
                  {executedTests.map((testCase, idx) => (
                    <div 
                      key={`all-test-result-${testCase.id}-${idx}`} 
                      className={`border rounded-lg p-6 ${
                        testCase.status === 'failed' ? 'border-red-700 bg-red-900/10' : 'border-green-700 bg-green-900/10'
                      }`}
                    >
                      {/* Test Case Header */}
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center space-x-3">
                          {testCase.status === 'passed' ? (
                            <CheckCircle className="w-8 h-8 text-green-400 flex-shrink-0" />
                          ) : (
                            <XCircle className="w-8 h-8 text-red-400 flex-shrink-0" />
                          )}
                          <div>
                            <h4 className="font-semibold text-slate-800 text-xl">{testCase.title}</h4>
                            <div className="flex items-center space-x-4 text-sm text-gray-400 mt-1">
                              <span>Test #{idx + 1}</span>
                              <span>ID: {testCase.id.substring(0, 8)}</span>
                              <span>Category: {testCase.category}</span>
                              <span className={`px-2 py-1 rounded text-xs font-medium ${
                                testCase.status === 'passed' ? 'bg-green-800 text-green-200' : 'bg-red-800 text-red-200'
                              }`}>
                                {testCase.status?.toUpperCase()}
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Test Case Details */}
                      <div className="space-y-4">
                        {/* Description */}
                        <div>
                          <span className="font-medium text-slate-600 block mb-2">Description:</span>
                          <div className="text-gray-400 bg-slate-50/30 p-3 rounded border border-slate-200">
                            {testCase.description}
                          </div>
                        </div>

                        {/* Test Steps */}
                        {testCase.steps && testCase.steps.length > 0 && (
                          <div>
                            <span className="font-medium text-slate-600 block mb-2">Test Steps:</span>
                            <div className="bg-slate-50/30 p-3 rounded border border-slate-200">
                              <ol className="list-decimal list-inside space-y-2">
                                {testCase.steps.map((step, stepIdx) => (
                                  <li key={stepIdx} className="text-gray-400">
                                    {step}
                                  </li>
                                ))}
                              </ol>
                            </div>
                          </div>
                        )}

                        {/* Expected Result */}
                        <div>
                          <span className="font-medium text-slate-600 block mb-2">Expected Result:</span>
                          <div className="text-gray-400 bg-slate-50/30 p-3 rounded border border-slate-200">
                            {testCase.expectedResult}
                          </div>
                        </div>
                        
                        {/* Actual Result */}
                        {testCase.actualResult && (
                          <div>
                            <span className="font-medium text-slate-600 block mb-2">Actual Result:</span>
                            <div className={`p-3 rounded border ${
                              testCase.status === 'passed' 
                                ? 'text-green-300 bg-green-900/20 border-green-700/30' 
                                : 'text-red-300 bg-red-900/20 border-red-700/30'
                            }`}>
                              {testCase.actualResult}
                            </div>
                          </div>
                        )}
                        
                        {/* Failure Details */}
                        {testCase.failureDetails && (
                          <div>
                            <span className="font-medium text-red-300 block mb-2">Failure Analysis:</span>
                            <div className="bg-red-900/20 border border-red-700/30 rounded p-4 space-y-3">
                              <div>
                                <span className="font-medium text-red-200">Error Reason:</span>
                                <div className="text-red-300 mt-1">{testCase.failureDetails.reason}</div>
                              </div>
                              {testCase.failureDetails.suggestedFix && (
                                <div>
                                  <span className="font-medium text-red-200">Suggested Fix:</span>
                                  <div className="text-red-300 mt-1">{testCase.failureDetails.suggestedFix}</div>
                                </div>
                              )}
                            </div>
                          </div>
                        )}

                        {/* Additional Test Metadata */}
                        <div className="pt-3 border-t border-slate-200">
                          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-sm text-gray-400">
                            <div>
                              <span className="font-medium">Priority:</span>
                              <span className="ml-2">{testCase.priority || 'Medium'}</span>
                            </div>
                            <div>
                              <span className="font-medium">Test Type:</span>
                              <span className="ml-2">{testCase.category}</span>
                            </div>
                            <div>
                              <span className="font-medium">Result:</span>
                              <span className={`ml-2 font-medium ${
                                testCase.status === 'passed' ? 'text-green-400' : 'text-red-400'
                              }`}>
                                {testCase.status === 'passed' ? 'PASSED' : 'FAILED'}
                              </span>
                            </div>
                            <div>
                              <span className="font-medium">Self-Healing:</span>
                              <span className={`ml-2 font-medium ${
                                testCase.selfHealingStatus === 'Success' ? 'text-green-400' :
                                testCase.selfHealingStatus === 'Partial' ? 'text-yellow-400' :
                                testCase.selfHealingStatus === 'Failed' ? 'text-red-400' :
                                'text-gray-400'
                              }`}>
                                {testCase.selfHealingStatus || 'Not Required'}
                              </span>
                            </div>
                          </div>
                          
                          {/* Self-Healing Details */}
                          {testCase.selfHealingAttempted && testCase.selfHealingSteps && (
                            <div className="mt-4 pt-3 border-t border-slate-200">
                              <span className="font-medium text-slate-600 block mb-2">Self-Healing Actions:</span>
                              <div className="bg-blue-900/20 border border-blue-700/30 rounded p-3">
                                <ul className="list-disc list-inside space-y-1">
                                  {testCase.selfHealingSteps.map((step, stepIdx) => (
                                    <li key={stepIdx} className="text-blue-300 text-sm">
                                      {step}
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            </div>
                          )}
                          
                          {/* Execution Time */}
                          {testCase.executionTime && (
                            <div className="mt-3 pt-3 border-t border-slate-200">
                              <span className="font-medium text-slate-600">Execution Time:</span>
                              <span className="ml-2 text-gray-400">{testCase.executionTime.toFixed(2)}s</span>
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
