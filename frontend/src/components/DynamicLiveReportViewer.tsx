import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface StepResult {
  step_number: number;
  description: string;
  status: 'passed' | 'healed' | 'failed';
  execution_time: number;
  healing_applied: boolean;
  healing_details?: any;
  error_details?: string;
  evidence: {
    screenshot_before?: string;
    screenshot_after?: string;
    screenshot_failure?: string;
  };
}

interface HealingEvent {
  step_number: number;
  step_description: string;
  problem: string;
  action: string;
  outcome: string;
  strategy: string;
  alternative_locator: string;
  healing_time: number;
}

interface LiveReport {
  execution_id: string;
  test_case_title: string;
  overall_status: 'passed' | 'passed_with_healing' | 'failed';
  business_summary: {
    test_result: string;
    self_healing: string;
    what_tested: string;
    performance_snapshot: string;
    business_impact: string;
  };
  qa_detailed_report: {
    test_title: string;
    steps: Array<{
      description: string;
      expected: string;
      actual: string;
      error_details?: string;
    }>;
    execution_summary: {
      total_steps: number;
      passed: number;
      healed: number;
      failed: number;
      success_rate: string;
    };
  };
  self_healing_analysis: {
    healing_status: string;
    healing_steps: Array<{
      problem: string;
      action: string;
      success: string;
    }>;
    recovery_outcome: string;
    evidence: {
      screenshots: string[];
      video?: string;
      evidence_folder?: string;
    };
  };
  live_console_logs: Array<{
    timestamp: string;
    level: string;
    message: string;
    step_number?: number;
    execution_time: number;
    formatted_message: string;
  }>;
  evidence_links: {
    video_path: string;
    screenshots: string[];
    has_video: boolean;
    has_screenshots: boolean;
    evidence_folder?: string;
  };
  performance_metrics: {
    total_execution_time: number;
    average_step_time: number;
    healing_success_rate: number;
  };
}

interface DynamicLiveReportViewerProps {
  liveReport: LiveReport | null;
  isExecuting: boolean;
}

const DynamicLiveReportViewer: React.FC<DynamicLiveReportViewerProps> = ({
  liveReport,
  isExecuting
}) => {
  const [activeTab, setActiveTab] = useState<'business' | 'qa' | 'healing' | 'console' | 'evidence'>('business');
  const [expandedSteps, setExpandedSteps] = useState<Set<number>>(new Set());
  const [isVideoModalOpen, setIsVideoModalOpen] = useState(false);

  const toggleStepExpansion = (stepNumber: number) => {
    const newExpanded = new Set(expandedSteps);
    if (newExpanded.has(stepNumber)) {
      newExpanded.delete(stepNumber);
    } else {
      newExpanded.add(stepNumber);
    }
    setExpandedSteps(newExpanded);
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'passed': return '✅';
      case 'passed_with_healing': return '🩹✅';
      case 'healed': return '🩹';
      case 'failed': return '❌';
      default: return '⏳';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'passed': return 'text-green-600';
      case 'passed_with_healing': return 'text-blue-600';
      case 'healed': return 'text-blue-600';
      case 'failed': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  if (!liveReport && !isExecuting) {
    return (
      <div className="bg-white rounded-lg shadow-sm border p-6 text-center">
        <h3 className="text-lg font-semibold text-slate-800 mb-2">Dynamic Live Reports</h3>
        <p className="text-slate-600">Execute test cases to see live dynamic reports with self-healing analysis</p>
      </div>
    );
  }

  if (isExecuting && !liveReport) {
    return (
      <div className="bg-white rounded-lg shadow-sm border p-6">
        <div className="flex items-center space-x-3">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-blue-500"></div>
          <h3 className="text-lg font-semibold text-slate-800">Executing Tests with Dynamic Self-Healing...</h3>
        </div>
        <p className="text-slate-600 mt-2">Capturing live evidence and applying intelligent healing strategies</p>
      </div>
    );
  }

  if (!liveReport) return null;

  return (
    <div className="bg-white rounded-lg shadow-sm border">
      {/* Header */}
      <div className={`p-4 border-b ${getStatusColor(liveReport.overall_status)} bg-gradient-to-r from-gray-50 to-white`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <span className="text-2xl">{getStatusIcon(liveReport.overall_status)}</span>
            <div>
              <h3 className="text-lg font-semibold">{liveReport.test_case_title}</h3>
              <p className="text-sm text-slate-600">
                Execution ID: {liveReport.execution_id} • 
                {liveReport.performance_metrics.total_execution_time.toFixed(2)}s • 
                {liveReport.qa_detailed_report.execution_summary.success_rate} Success Rate
              </p>
            </div>
          </div>
          {liveReport.evidence_links.has_video && (
            <button
              onClick={() => setIsVideoModalOpen(true)}
              className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center space-x-2 shadow-sm"
            >
              <span>🎥</span>
              <span>View Video</span>
            </button>
          )}
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="border-b">
        <nav className="flex space-x-8 px-4">
          {[
            { id: 'business', label: 'Business Summary', icon: '📊' },
            { id: 'qa', label: 'QA-Detailed Report', icon: '🔍' },
            { id: 'healing', label: 'Self-Healing Analysis', icon: '🩹' },
            { id: 'console', label: 'Live Console Logs', icon: '📋' },
            { id: 'evidence', label: 'Evidence & Screenshots', icon: '📸' }
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`py-3 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-slate-500 hover:text-slate-700'
              }`}
            >
              <span className="mr-2">{tab.icon}</span>
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="p-6">
        <AnimatePresence mode="wait">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            {/* Business Summary Tab */}
            {activeTab === 'business' && (
              <div className="space-y-4">
                <h4 className="text-lg font-semibold text-slate-800 mb-4">Business Summary</h4>
                
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <h5 className="font-semibold text-green-800 mb-2">Test Result:</h5>
                  <p className="text-green-700">{liveReport.business_summary.test_result}</p>
                </div>

                {liveReport.business_summary.self_healing && (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <h5 className="font-semibold text-blue-800 mb-2">Self-Healing:</h5>
                    <p className="text-blue-700">{liveReport.business_summary.self_healing}</p>
                  </div>
                )}

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="bg-slate-50 border border-slate-200 rounded-lg p-4">
                    <h5 className="font-semibold text-slate-800 mb-2">What we tested:</h5>
                    <p className="text-slate-700">{liveReport.business_summary.what_tested}</p>
                  </div>

                  <div className="bg-slate-50 border border-slate-200 rounded-lg p-4">
                    <h5 className="font-semibold text-slate-800 mb-2">Performance Snapshot:</h5>
                    <p className="text-slate-700">{liveReport.business_summary.performance_snapshot}</p>
                  </div>
                </div>

                <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                  <h5 className="font-semibold text-purple-800 mb-2">Business Impact:</h5>
                  <p className="text-purple-700">{liveReport.business_summary.business_impact}</p>
                </div>
              </div>
            )}

            {/* QA Detailed Report Tab */}
            {activeTab === 'qa' && (
              <div className="space-y-4">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="text-lg font-semibold text-slate-800">QA-Detailed Report</h4>
                  <div className="text-sm text-slate-600">
                    {liveReport.qa_detailed_report.execution_summary.total_steps} steps • 
                    {liveReport.qa_detailed_report.execution_summary.success_rate} success rate
                  </div>
                </div>

                <div className="bg-slate-50 border border-slate-200 rounded-lg p-4 mb-4">
                  <h5 className="font-semibold text-slate-800 mb-2">{liveReport.qa_detailed_report.test_title}</h5>
                </div>

                {/* Steps */}
                <div className="space-y-3">
                  <h5 className="font-semibold text-slate-800">Steps:</h5>
                  {liveReport.qa_detailed_report.steps.map((step, index) => (
                    <div key={index} className="border border-slate-200 rounded-lg">
                      <div
                        className="p-4 cursor-pointer hover:bg-slate-50"
                        onClick={() => toggleStepExpansion(index)}
                      >
                        <div className="flex items-center justify-between">
                          <p className="font-medium text-slate-800">{step.description}</p>
                          <span className="text-slate-400">
                            {expandedSteps.has(index) ? '▼' : '▶'}
                          </span>
                        </div>
                      </div>
                      
                      <AnimatePresence>
                        {expandedSteps.has(index) && (
                          <motion.div
                            initial={{ opacity: 0, height: 0 }}
                            animate={{ opacity: 1, height: 'auto' }}
                            exit={{ opacity: 0, height: 0 }}
                            className="border-t border-slate-200 p-4 bg-slate-50"
                          >
                            <div className="space-y-2 text-sm">
                              <div>
                                <span className="font-medium text-gray-700">Expected:</span>
                                <span className="ml-2 text-gray-600">{step.expected}</span>
                              </div>
                              <div>
                                <span className="font-medium text-gray-700">Actual:</span>
                                <span className="ml-2 text-gray-600">{step.actual}</span>
                              </div>
                              {step.error_details && (
                                <div>
                                  <span className="font-medium text-red-700">Error Details:</span>
                                  <span className="ml-2 text-red-600">{step.error_details}</span>
                                </div>
                              )}
                            </div>
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </div>
                  ))}
                </div>

                {/* Execution Summary */}
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h5 className="font-semibold text-blue-800 mb-3">Execution Summary:</h5>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <span className="font-medium text-blue-700">Total Steps:</span>
                      <span className="ml-2">{liveReport.qa_detailed_report.execution_summary.total_steps}</span>
                    </div>
                    <div>
                      <span className="font-medium text-green-700">Passed:</span>
                      <span className="ml-2">{liveReport.qa_detailed_report.execution_summary.passed}</span>
                    </div>
                    <div>
                      <span className="font-medium text-blue-700">Healed:</span>
                      <span className="ml-2">{liveReport.qa_detailed_report.execution_summary.healed}</span>
                    </div>
                    <div>
                      <span className="font-medium text-red-700">Failed:</span>
                      <span className="ml-2">{liveReport.qa_detailed_report.execution_summary.failed}</span>
                    </div>
                  </div>
                  <div className="mt-2">
                    <span className="font-medium text-blue-700">Success Rate:</span>
                    <span className="ml-2">{liveReport.qa_detailed_report.execution_summary.success_rate}</span>
                  </div>
                </div>
              </div>
            )}

            {/* Self-Healing Analysis Tab */}
            {activeTab === 'healing' && (
              <div className="space-y-4">
                <h4 className="text-lg font-semibold text-gray-800 mb-4">Self-Healing Analysis</h4>
                
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <h5 className="font-semibold text-green-800 mb-2">Healing Status:</h5>
                  <p className="text-green-700">{liveReport.self_healing_analysis.healing_status}</p>
                </div>

                {liveReport.self_healing_analysis.healing_steps.length > 0 && (
                  <div className="space-y-3">
                    <h5 className="font-semibold text-gray-800">Healing Steps:</h5>
                    {liveReport.self_healing_analysis.healing_steps.map((step, index) => (
                      <div key={index} className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                        <div className="space-y-2">
                          <p className="text-blue-800">{step.problem}</p>
                          <p className="text-blue-700">{step.action}</p>
                          <p className="text-green-700">{step.success}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}

                <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                  <h5 className="font-semibold text-purple-800 mb-2">Recovery Outcome:</h5>
                  <p className="text-purple-700">{liveReport.self_healing_analysis.recovery_outcome}</p>
                </div>
              </div>
            )}

            {/* Live Console Logs Tab */}
            {activeTab === 'console' && (
              <div className="space-y-4">
                <h4 className="text-lg font-semibold text-gray-800 mb-4">Live Console Logs</h4>
                
                <div className="bg-black rounded-lg p-4 max-h-96 overflow-y-auto">
                  <div className="space-y-1 font-mono text-sm">
                    {liveReport.live_console_logs.map((log, index) => (
                      <div key={index} className="text-gray-300">
                        <span className="text-gray-500 text-xs">
                          [{new Date(log.timestamp).toLocaleTimeString()}]
                        </span>
                        <span className="ml-2">{log.formatted_message}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Evidence Tab */}
            {activeTab === 'evidence' && (
              <div className="space-y-4">
                <h4 className="text-lg font-semibold text-gray-800 mb-4">Evidence & Screenshots</h4>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {liveReport.evidence_links.has_video && (
                    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                      <h5 className="font-semibold text-blue-800 mb-2">📹 Video Recording</h5>
                      <p className="text-blue-700 mb-3">Full test execution video captured</p>
                      <button
                        onClick={() => setIsVideoModalOpen(true)}
                        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                      >
                        View Video
                      </button>
                    </div>
                  )}

                  {liveReport.evidence_links.has_screenshots && (
                    <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                      <h5 className="font-semibold text-green-800 mb-2">📸 Screenshots</h5>
                      <p className="text-green-700 mb-3">
                        {liveReport.evidence_links.screenshots.length} screenshots captured
                      </p>
                      <div className="grid grid-cols-2 gap-2">
                        {liveReport.evidence_links.screenshots.slice(0, 4).map((screenshot, index) => (
                          <div key={index} className="relative group">
                            <img
                              src={screenshot}
                              alt={`Screenshot ${index + 1}`}
                              className="w-full h-20 object-cover rounded border"
                            />
                            <div className="absolute inset-0 bg-black bg-opacity-50 opacity-0 group-hover:opacity-100 transition-opacity rounded flex items-center justify-center">
                              <span className="text-white text-xs">View</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>

                <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                  <h5 className="font-semibold text-gray-800 mb-2">Evidence Folder</h5>
                  <p className="text-gray-600 text-sm">
                    All evidence stored in: {liveReport.evidence_links.evidence_folder || 'evidence_folder'}
                  </p>
                </div>
              </div>
            )}
          </motion.div>
        </AnimatePresence>
      </div>

      {/* Video Modal */}
      {isVideoModalOpen && liveReport.evidence_links.video_path && (
        <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-4 max-w-4xl max-h-full overflow-auto">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-semibold">Test Execution Video</h3>
              <button
                onClick={() => setIsVideoModalOpen(false)}
                className="text-gray-500 hover:text-gray-700"
              >
                ✕
              </button>
            </div>
            <video
              src={liveReport.evidence_links.video_path}
              controls
              className="w-full max-h-96"
            >
              Your browser does not support the video tag.
            </video>
          </div>
        </div>
      )}
    </div>
  );
};

export default DynamicLiveReportViewer;
