import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface TestCase {
  session_id?: string;
  execution_id?: string;
  session_status: string;
  test_case_title: string;
  target_url: string;
  start_time: string;
  end_time?: string;
  total_execution_time: number;
  status: string;
  steps?: any[];
  total_steps: number;
  passed_steps: number;
  failed_steps: number;
  healed_steps: number;
  healing_success_rate: number;
  self_healing_attempts: SelfHealingAttempt[];
  evidence_count?: {
    screenshots: number;
    videos: number;
    console_logs: number;
    network_logs: number;
  };
  detailedHealingInfo?: any;
}

interface SelfHealingAttempt {
  step_number: number;
  step_description: string;
  original_error: string;
  healing_strategy: string;
  healing_action: string;
  result: string;
  success: boolean;
  timestamp: string;
  evidence: {
    before_screenshot: string;
    after_screenshot: string;
    healing_screenshots: string[];
  };
}

interface LiveTestSummary {
  total_test_cases: number;
  active_sessions: number;
  completed_sessions: number;
  healing_enabled_cases: number;
  total_healing_attempts: number;
  successful_healings: number;
}

interface EnhancedDynamicLiveViewerProps {
  refreshInterval?: number;
}

const EnhancedDynamicLiveViewer: React.FC<EnhancedDynamicLiveViewerProps> = ({
  refreshInterval = 3000
}) => {
  const [testCases, setTestCases] = useState<TestCase[]>([]);
  const [summary, setSummary] = useState<LiveTestSummary | null>(null);
  const [selectedTestCase, setSelectedTestCase] = useState<TestCase | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'overview' | 'details' | 'healing'>('overview');

  useEffect(() => {
    const fetchLiveTestCases = async () => {
      try {
        const response = await fetch('http://localhost:9000/live-test-cases');
        const data = await response.json();
        
        if (data.success) {
          setTestCases(data.test_cases);
          setSummary(data.summary);
          setError(null);
        } else {
          setError(data.error || 'Failed to fetch live test cases');
        }
      } catch (err) {
        setError('Error fetching live test cases: ' + (err as Error).message);
      } finally {
        setIsLoading(false);
      }
    };

    fetchLiveTestCases();
    const interval = setInterval(fetchLiveTestCases, refreshInterval);
    return () => clearInterval(interval);
  }, [refreshInterval]);

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'passed': return '✅';
      case 'running': case 'executing': return '🔄';
      case 'failed': return '❌';
      case 'pending': return '⏳';
      case 'completed': return summary && summary.successful_healings > 0 ? '🩹✅' : '✅';
      default: return '⚪';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'passed': return 'text-green-600 bg-green-50';
      case 'running': case 'executing': return 'text-blue-600 bg-blue-50';
      case 'failed': return 'text-red-600 bg-red-50';
      case 'pending': return 'text-yellow-600 bg-yellow-50';
      case 'completed': return 'text-green-600 bg-green-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const formatExecutionTime = (timeMs: number) => {
    if (timeMs < 1000) return `${timeMs}ms`;
    return `${(timeMs / 1000).toFixed(1)}s`;
  };

  const handleViewDetails = async (testCase: TestCase) => {
    setSelectedTestCase(testCase);
    
    // Fetch detailed self-healing information
    if (testCase.session_id || testCase.execution_id) {
      const id = testCase.session_id || testCase.execution_id;
      try {
        const response = await fetch(`http://localhost:9000/self-healing-details/${id}`);
        const data = await response.json();
        if (data.success) {
          setSelectedTestCase({
            ...testCase,
            detailedHealingInfo: data
          });
        }
      } catch (err) {
        console.error('Error fetching self-healing details:', err);
      }
    }
  };

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border p-6">
        <div className="flex items-center space-x-3">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"></div>
          <span className="text-lg font-semibold">Loading Live Test Cases...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow-sm border p-6">
        <div className="text-red-600">
          <h3 className="font-semibold">Error Loading Test Cases</h3>
          <p className="text-sm mt-2">{error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Summary Dashboard */}
      {summary && (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          <div className="bg-white rounded-lg shadow-sm border p-4 text-center">
            <div className="text-2xl font-bold text-blue-600">{summary.total_test_cases}</div>
            <div className="text-sm text-gray-600">Total Tests</div>
          </div>
          <div className="bg-white rounded-lg shadow-sm border p-4 text-center">
            <div className="text-2xl font-bold text-green-600">{summary.active_sessions}</div>
            <div className="text-sm text-gray-600">Active</div>
          </div>
          <div className="bg-white rounded-lg shadow-sm border p-4 text-center">
            <div className="text-2xl font-bold text-gray-600">{summary.completed_sessions}</div>
            <div className="text-sm text-gray-600">Completed</div>
          </div>
          <div className="bg-white rounded-lg shadow-sm border p-4 text-center">
            <div className="text-2xl font-bold text-purple-600">{summary.healing_enabled_cases}</div>
            <div className="text-sm text-gray-600">With Healing</div>
          </div>
          <div className="bg-white rounded-lg shadow-sm border p-4 text-center">
            <div className="text-2xl font-bold text-orange-600">{summary.total_healing_attempts}</div>
            <div className="text-sm text-gray-600">Healing Attempts</div>
          </div>
          <div className="bg-white rounded-lg shadow-sm border p-4 text-center">
            <div className="text-2xl font-bold text-teal-600">
              {summary.total_healing_attempts > 0 
                ? Math.round((summary.successful_healings / summary.total_healing_attempts) * 100)
                : 0}%
            </div>
            <div className="text-sm text-gray-600">Success Rate</div>
          </div>
        </div>
      )}

      {/* Test Cases List */}
      <div className="bg-white rounded-lg shadow-sm border">
        <div className="p-4 border-b">
          <h3 className="text-lg font-semibold text-gray-800">All Test Cases - Dynamic Live View</h3>
          <p className="text-sm text-gray-600 mt-1">
            Real-time view of all test executions with self-healing capabilities
          </p>
        </div>

        <div className="divide-y">
          {testCases.length === 0 ? (
            <div className="p-6 text-center text-gray-500">
              No test cases found. Execute some tests to see them here.
            </div>
          ) : (
            testCases.map((testCase, index) => (
              <motion.div
                key={testCase.session_id || testCase.execution_id || index}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="p-4 hover:bg-gray-50 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <div className={`w-3 h-3 rounded-full ${getStatusColor(testCase.status).split(' ')[1]}`}></div>
                    <div>
                      <h4 className="font-medium text-gray-900">{testCase.test_case_title}</h4>
                      <div className="flex items-center space-x-4 text-sm text-gray-600 mt-1">
                        <span>Status: {getStatusIcon(testCase.status)} {testCase.session_status}</span>
                        <span>Steps: {testCase.passed_steps}/{testCase.total_steps}</span>
                        {testCase.healed_steps > 0 && (
                          <span className="text-blue-600">🩹 {testCase.healed_steps} healed</span>
                        )}
                        <span>Time: {formatExecutionTime(testCase.total_execution_time)}</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center space-x-2">
                    {testCase.self_healing_attempts.length > 0 && (
                      <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                        {testCase.self_healing_attempts.length} healing attempts
                      </span>
                    )}
                    {testCase.evidence_count && testCase.evidence_count.screenshots > 0 && (
                      <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                        📸 {testCase.evidence_count.screenshots}
                      </span>
                    )}
                    <button
                      onClick={() => handleViewDetails(testCase)}
                      className="px-3 py-1 bg-blue-600 text-white text-sm rounded hover:bg-blue-700 transition-colors"
                    >
                      View Details
                    </button>
                  </div>
                </div>

                {/* Quick Self-Healing Summary */}
                {testCase.self_healing_attempts.length > 0 && (
                  <div className="mt-3 p-3 bg-blue-50 rounded-lg">
                    <div className="flex items-center justify-between text-sm">
                      <span className="font-medium text-blue-800">
                        Self-Healing Applied: {testCase.self_healing_attempts.filter(a => a.success).length}/{testCase.self_healing_attempts.length} successful
                      </span>
                      <span className="text-blue-600">
                        Success Rate: {Math.round((testCase.self_healing_attempts.filter(a => a.success).length / testCase.self_healing_attempts.length) * 100)}%
                      </span>
                    </div>
                  </div>
                )}
              </motion.div>
            ))
          )}
        </div>
      </div>

      {/* Detailed View Modal */}
      <AnimatePresence>
        {selectedTestCase && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
            onClick={() => setSelectedTestCase(null)}
          >
            <motion.div
              initial={{ scale: 0.95 }}
              animate={{ scale: 1 }}
              exit={{ scale: 0.95 }}
              className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="p-6 border-b">
                <div className="flex items-center justify-between">
                  <h3 className="text-xl font-semibold">{selectedTestCase.test_case_title}</h3>
                  <button
                    onClick={() => setSelectedTestCase(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ✕
                  </button>
                </div>
              </div>

              {/* Tab Navigation */}
              <div className="border-b">
                <nav className="flex space-x-8 px-6">
                  {[
                    { id: 'overview', label: 'Overview' },
                    { id: 'details', label: 'Step Details' },
                    { id: 'healing', label: 'Self-Healing Analysis' }
                  ].map((tab) => (
                    <button
                      key={tab.id}
                      onClick={() => setActiveTab(tab.id as any)}
                      className={`py-3 px-1 border-b-2 font-medium text-sm transition-colors ${
                        activeTab === tab.id
                          ? 'border-blue-500 text-blue-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700'
                      }`}
                    >
                      {tab.label}
                    </button>
                  ))}
                </nav>
              </div>

              <div className="p-6 max-h-[60vh] overflow-y-auto">
                {activeTab === 'overview' && (
                  <div className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-gray-700">Target URL</label>
                        <p className="text-sm text-gray-600">{selectedTestCase.target_url}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">Execution Time</label>
                        <p className="text-sm text-gray-600">{formatExecutionTime(selectedTestCase.total_execution_time)}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">Total Steps</label>
                        <p className="text-sm text-gray-600">{selectedTestCase.total_steps}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700">Healing Success Rate</label>
                        <p className="text-sm text-gray-600">{selectedTestCase.healing_success_rate}%</p>
                      </div>
                    </div>
                  </div>
                )}

                {activeTab === 'healing' && (
                  <div className="space-y-4">
                    {selectedTestCase.self_healing_attempts.length === 0 ? (
                      <p className="text-gray-500 text-center py-8">No self-healing attempts for this test case</p>
                    ) : (
                      selectedTestCase.self_healing_attempts.map((attempt, index) => (
                        <div key={index} className="border rounded-lg p-4">
                          <div className="flex items-center justify-between mb-2">
                            <span className="font-medium">Step {attempt.step_number}: {attempt.step_description}</span>
                            <span className={`px-2 py-1 rounded text-xs ${
                              attempt.success ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                            }`}>
                              {attempt.success ? 'Success' : 'Failed'}
                            </span>
                          </div>
                          <div className="space-y-2 text-sm">
                            <div><strong>Error:</strong> {attempt.original_error}</div>
                            <div><strong>Strategy:</strong> {attempt.healing_strategy}</div>
                            <div><strong>Action:</strong> {attempt.healing_action}</div>
                            <div><strong>Result:</strong> {attempt.result}</div>
                            <div><strong>Timestamp:</strong> {new Date(attempt.timestamp).toLocaleString()}</div>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default EnhancedDynamicLiveViewer;
