import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ChevronDown, 
  CheckCircle, 
  X, 
  AlertCircle, 
  Clock, 
  Activity, 
  FileText, 
  TrendingUp,
  Globe,
  User,
  Code
} from 'lucide-react';
import { DetailedTestReport } from '../types';

interface DetailedTestResultsProps {
  report: DetailedTestReport;
  isExpanded: boolean;
  onToggle: () => void;
}

export const DetailedTestResults: React.FC<DetailedTestResultsProps> = ({
  report,
  isExpanded,
  onToggle
}) => {
  const [activeTab, setActiveTab] = useState<'user-friendly' | 'qa-detailed' | 'self-healing'>('user-friendly');

  const formatDuration = (ms: number) => {
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(1)}s`;
  };

  const getStepIcon = (status: string) => {
    switch (status) {
      case 'passed':
      case 'PASS':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'failed':
      case 'FAIL':
        return <X className="w-4 h-4 text-red-400" />;
      default:
        return <AlertCircle className="w-4 h-4 text-yellow-400" />;
    }
  };

  const getStepStatusColor = (status: string) => {
    switch (status) {
      case 'passed':
      case 'PASS':
        return 'border-green-600/30 bg-green-900/10';
      case 'failed':
      case 'FAIL':
        return 'border-red-600/30 bg-red-900/10';
      default:
        return 'border-yellow-600/30 bg-yellow-900/10';
    }
  };

  const getVerdictIcon = () => {
    const passed = report.summary.passed;
    const failed = report.summary.failed;
    
    if (failed > 0) {
      return <X className="w-5 h-5 text-red-400" />;
    } else if (passed > 0) {
      return <CheckCircle className="w-5 h-5 text-green-400" />;
    } else {
      return <AlertCircle className="w-5 h-5 text-yellow-400" />;
    }
  };

  const getVerdictColor = () => {
    if (report.finalVerdict && (report.finalVerdict.includes('PASSED') || report.finalVerdict.includes('✅')) ) {
      return 'text-green-300 border-green-700/50 bg-green-900/10';
    } else {
      return 'text-red-300 border-red-700/50 bg-red-900/10';
    }
  };

  return (
    <div className={`border rounded-lg ${getVerdictColor()}`}>
      {/* Header - Clickable to expand/collapse */}
      <button
        onClick={onToggle}
        className="w-full p-4 flex items-center justify-between text-left hover:bg-gray-800/30 transition-colors"
      >
        <div className="flex items-center space-x-3">
          {getVerdictIcon()}
          <div className="min-w-0 flex-1">
            <div className="flex items-center space-x-2 mb-1">
              <h3 className="font-semibold text-white text-sm">{report.testName}</h3>
              {/* Self-Healing Indicator */}
              {report.selfHealingAttempted && (
                <span className="flex items-center px-2 py-0.5 bg-blue-900 border border-blue-400 text-blue-300 rounded-full text-xs font-semibold ml-2">
                  <Activity className="w-3 h-3 mr-1 text-blue-300" />
                  Self-Healing Applied
                </span>
              )}
            </div>
            <div className="flex items-center space-x-4 text-xs text-gray-400 mt-1">
              <span className="capitalize">{report.category}</span>
              <span className="capitalize">{report.priority}</span>
              <span className="flex items-center">
                <Clock className="w-3 h-3 mr-1" />
                {formatDuration(report.totalDurationMs)}
              </span>
              <span className="flex items-center">
                <Activity className="w-3 h-3 mr-1" />
                {report.summary.passed}/{report.summary.stepsExecuted} passed
              </span>
            </div>
          </div>
        </div>
        <motion.div
          animate={{ rotate: isExpanded ? 180 : 0 }}
          transition={{ duration: 0.2 }}
        >
          <ChevronDown className="w-5 h-5 text-gray-400" />
        </motion.div>
      </button>

      {/* Expanded Content */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t border-gray-700"
          >
            <div className="p-4 space-y-4">
              
              {/* Test Info Header */}
              <div className="bg-gray-800 rounded-lg p-3">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-semibold text-white flex items-center">
                    <Globe className="w-4 h-4 mr-2 text-blue-400" />
                    {report.testName}
                  </h4>
                  <span className="text-xs text-gray-400">{report.category}</span>
                </div>
                <div className="text-sm text-gray-300 mb-1">
                  <strong>Endpoint:</strong> <code className="bg-gray-700 px-2 py-1 rounded text-xs">{report.endpoint || report.url}</code>
                </div>
                <div className="text-xs text-gray-400">
                  Executed: {new Date(report.executionStartTime).toLocaleString()}
                </div>
              </div>

              {/* Report Type Tabs */}
              <div className="flex bg-gray-800 rounded-lg p-1">
                <button
                  onClick={() => setActiveTab('user-friendly')}
                  className={`flex-1 flex items-center justify-center px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    activeTab === 'user-friendly'
                      ? 'bg-blue-600 text-white'
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  <User className="w-4 h-4 mr-2" />
                  Business Summary
                </button>
                <button
                  onClick={() => setActiveTab('qa-detailed')}
                  className={`flex-1 flex items-center justify-center px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    activeTab === 'qa-detailed'
                      ? 'bg-blue-600 text-white'
                      : 'text-gray-400 hover:text-white'
                  }`}
                >
                  <Code className="w-4 h-4 mr-2" />
                  QA Detailed
                </button>
                {/* Self-Healing Tab - Show only if self-healing was attempted */}
                {report.selfHealingAttempted && (
                  <button
                    onClick={() => setActiveTab('self-healing')}
                    className={`flex-1 flex items-center justify-center px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                      activeTab === 'self-healing'
                        ? 'bg-blue-600 text-white'
                        : 'text-gray-400 hover:text-white'
                    }`}
                  >
                    <Activity className="w-4 h-4 mr-2" />
                    Self-Healing
                  </button>
                )}
              </div>

              {/* User-Friendly Summary */}
              {activeTab === 'user-friendly' && (
                <div className="space-y-4">
                  {/* Final Verdict */}
                  <div className={`p-4 rounded-lg border ${getVerdictColor()}`}>
                    <div className="flex items-center space-x-2 mb-3">
                      {getVerdictIcon()}
                      <h4 className="font-semibold text-white">Test Result</h4>
                    </div>
                    

                    
                    {/* Show specific failure reason and fix if failed */}
                    {report.status === 'failed' && report.failureDetails && (
                      <div className="mb-2">
                        <div className="text-red-400 font-bold">Reason: {report.failureDetails.reason}</div>
                        {report.failureDetails.suggestedFix && (
                          <div className="text-yellow-300 font-medium">Suggested Fix: {report.failureDetails.suggestedFix}</div>
                        )}
                      </div>
                    )}
                    {/* Display formatted actualResult */}
                    <div className="text-sm space-y-2">
                      {report.actualResult?.split('\n').map((line: string, index: number) => (
                        <div key={index} className="flex items-start space-x-2">
                          {line.startsWith('✅') && <span className="text-green-400 font-bold">{line}</span>}
                          {line.startsWith('❌') && <span className="text-red-400 font-bold">{line}</span>}
                          {line.startsWith('•') && (
                            <>
                              <CheckCircle className="w-4 h-4 text-green-400 mt-0.5 flex-shrink-0" />
                              <span className="text-gray-300">{line.substring(1).trim()}</span>
                            </>
                          )}
                          {line.startsWith('⚡') && (
                            <>
                              <Activity className="w-4 h-4 text-blue-400 mt-0.5 flex-shrink-0" />
                              <span className="text-blue-300 font-medium">{line.substring(1).trim()}</span>
                            </>
                          )}
                          {!line.startsWith('✅') && !line.startsWith('❌') && !line.startsWith('•') && !line.startsWith('⚡') && line.trim() && (
                            <span className="text-gray-300">{line}</span>
                          )}
                        </div>
                      )) || (
                        <p className="text-sm text-gray-300">{report.finalVerdict}</p>
                      )}
                    </div>
                  </div>
                </div>
              )}

              {/* QA Detailed Report */}
              {activeTab === 'qa-detailed' && (
                <div className="space-y-4">
                  

                  
                  {/* QA Report Content */}
                  {report.qaDetailedReport ? (
                    <div className="bg-gray-900 rounded-lg p-4">
                      <pre className="text-xs text-gray-300 whitespace-pre-wrap font-mono">
                        {report.qaDetailedReport}
                      </pre>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {/* Quick Stats */}
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                        <div className="bg-gray-800 rounded-lg p-3 text-center">
                          <div className="text-lg font-bold text-green-400">{report.summary.passed}</div>
                          <div className="text-xs text-gray-400">Steps Passed</div>
                        </div>
                        <div className="bg-gray-800 rounded-lg p-3 text-center">
                          <div className="text-lg font-bold text-red-400">{report.summary.failed}</div>
                          <div className="text-xs text-gray-400">Steps Failed</div>
                        </div>
                        <div className="bg-gray-800 rounded-lg p-3 text-center">
                          <div className="text-lg font-bold text-blue-400">{formatDuration(report.totalDurationMs)}</div>
                          <div className="text-xs text-gray-400">Total Time</div>
                        </div>
                        <div className="bg-gray-800 rounded-lg p-3 text-center">
                          <div className="text-lg font-bold text-purple-400">{report.summary.successRate}</div>
                          <div className="text-xs text-gray-400">Success Rate</div>
                        </div>
                      </div>

                      {/* Step-by-Step Execution */}
                      <div className="space-y-3">
                        <h4 className="font-semibold text-white flex items-center">
                          <FileText className="w-4 h-4 mr-2" />
                          Step-by-Step Execution
                        </h4>
                        {report.steps.map((step, index) => (
                          <div key={index} className={`p-3 rounded-lg border ${getStepStatusColor(step.status)}`}>
                            <div className="flex items-center justify-between mb-2">
                              <div className="flex items-center space-x-2">
                                {getStepIcon(step.status)}
                                <span className="font-medium text-white">
                                  Step {index + 1}: {step.step}
                                </span>
                              </div>
                              <span className="text-xs text-gray-400">
                                {step.durationMs}ms
                              </span>
                            </div>
                            <div className="text-sm space-y-1">
                              <div><strong>Expected:</strong> {step.expected}</div>
                              <div><strong>Actual:</strong> {step.actual}</div>
                              {step.errorMessage && (
                                <div className="text-red-400">
                                  <strong>Error:</strong> {step.errorMessage}
                                </div>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>

                      {/* Performance Metrics */}
                      <div className="bg-gray-800 rounded-lg p-4">
                        <h4 className="font-semibold text-white flex items-center mb-3">
                          <TrendingUp className="w-4 h-4 mr-2" />
                          Performance Metrics
                        </h4>
                        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
                          <div>
                            <span className="text-gray-400">TTFB:</span>
                            <span className="ml-2 font-mono">{report.performanceMetrics.ttfbMs}ms</span>
                          </div>
                          <div>
                            <span className="text-gray-400">DOM Loaded:</span>
                            <span className="ml-2 font-mono">{report.performanceMetrics.domContentLoadedMs}ms</span>
                          </div>
                          <div>
                            <span className="text-gray-400">LCP:</span>
                            <span className="ml-2 font-mono">{report.performanceMetrics.lcpMs}ms</span>
                          </div>
                          <div>
                            <span className="text-gray-400">Page Load:</span>
                            <span className="ml-2 font-mono">{report.performanceMetrics.pageLoadTimeMs}ms</span>
                          </div>
                          <div>
                            <span className="text-gray-400">Response:</span>
                            <span className="ml-2 font-mono">{report.performanceMetrics.responseTimeMs}ms</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Self-Healing Tab */}
              {activeTab === 'self-healing' && report.selfHealingAttempted && (
                <div className="space-y-4">
                  {/* Self-Healing Header */}
                  <div className="bg-blue-900/20 border border-blue-600/30 rounded-lg p-4">
                    <div className="flex items-center space-x-3 mb-3">
                      <div className="flex items-center justify-center w-10 h-10 bg-blue-600 rounded-full">
                        <Activity className="w-5 h-5 text-white" />
                      </div>
                      <div>
                        <h3 className="text-lg font-semibold text-white">Self-Healing Report</h3>
                        <p className="text-sm text-blue-300">Automated recovery attempts for failed test steps</p>
                      </div>
                    </div>
                    
                    {/* Healing Status */}
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                      <div className="bg-gray-800 rounded-lg p-3">
                        <div className="text-sm text-gray-400">Healing Status</div>
                        <div className={`text-lg font-bold ${
                          report.selfHealingStatus === 'Success' ? 'text-green-400' :
                          report.selfHealingStatus === 'Partial' ? 'text-yellow-400' : 'text-red-400'
                        }`}>
                          {report.selfHealingStatus}
                        </div>
                      </div>
                      <div className="bg-gray-800 rounded-lg p-3">
                        <div className="text-sm text-gray-400">Strategies Used</div>
                        <div className="text-lg font-bold text-blue-400">
                          {report.selfHealingSteps ? report.selfHealingSteps.length : 0}
                        </div>
                      </div>
                      <div className="bg-gray-800 rounded-lg p-3">
                        <div className="text-sm text-gray-400">Recovery Mode</div>
                        <div className="text-lg font-bold text-purple-400">Automatic</div>
                      </div>
                    </div>
                  </div>

                  {/* Healing Steps Timeline */}
                  {report.selfHealingSteps && report.selfHealingSteps.length > 0 && (
                    <div className="bg-gray-800 rounded-lg p-4">
                      <h4 className="font-semibold text-white mb-4 flex items-center">
                        <Clock className="w-4 h-4 mr-2" />
                        Healing Steps Timeline
                      </h4>
                      <div className="space-y-3">
                        {report.selfHealingSteps.map((step: string, index: number) => {
                          const isSuccess = step.toLowerCase().includes('success');
                          const isFailed = step.toLowerCase().includes('failed');
                          const isAttempting = step.toLowerCase().includes('attempting');
                          
                          return (
                            <div key={index} className="flex items-start space-x-3">
                              <div className={`flex items-center justify-center w-6 h-6 rounded-full text-xs font-bold ${
                                isSuccess ? 'bg-green-600 text-white' :
                                isFailed ? 'bg-red-600 text-white' :
                                isAttempting ? 'bg-blue-600 text-white' : 'bg-gray-600 text-white'
                              }`}>
                                {index + 1}
                              </div>
                              <div className={`flex-1 p-3 rounded-lg ${
                                isSuccess ? 'bg-green-900/20 border border-green-600/30' :
                                isFailed ? 'bg-red-900/20 border border-red-600/30' :
                                isAttempting ? 'bg-blue-900/20 border border-blue-600/30' : 'bg-gray-700/20 border border-gray-600/30'
                              }`}>
                                <div className={`text-sm ${
                                  isSuccess ? 'text-green-300' :
                                  isFailed ? 'text-red-300' :
                                  isAttempting ? 'text-blue-300' : 'text-gray-300'
                                }`}>
                                  {step}
                                </div>
                                <div className="text-xs text-gray-500 mt-1">
                                  Step {index + 1} of {report.selfHealingSteps?.length || 0}
                                </div>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Healing Strategies Explanation */}
                  <div className="bg-gray-800 rounded-lg p-4">
                    <h4 className="font-semibold text-white mb-3 flex items-center">
                      <FileText className="w-4 h-4 mr-2" />
                      Self-Healing Strategies
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
                      <div className="p-3 bg-gray-700/50 rounded-lg">
                        <div className="font-medium text-blue-300 mb-1">Element Recovery</div>
                        <div className="text-gray-400">CSS/XPath selector retry, alternative locators</div>
                      </div>
                      <div className="p-3 bg-gray-700/50 rounded-lg">
                        <div className="font-medium text-blue-300 mb-1">Timing Adjustments</div>
                        <div className="text-gray-400">Wait strategy optimization, dynamic content handling</div>
                      </div>
                      <div className="p-3 bg-gray-700/50 rounded-lg">
                        <div className="font-medium text-blue-300 mb-1">UI Interactions</div>
                        <div className="text-gray-400">Popup handling, iframe navigation</div>
                      </div>
                      <div className="p-3 bg-gray-700/50 rounded-lg">
                        <div className="font-medium text-blue-300 mb-1">Network Recovery</div>
                        <div className="text-gray-400">Request retry, cache clearing</div>
                      </div>
                    </div>
                  </div>

                  {/* Failure Logs for Failed Tests */}
                  {report.selfHealingStatus === 'Failed' && (
                    <div className="bg-red-900/10 border border-red-600/30 rounded-lg p-4">
                      <h4 className="font-semibold text-white mb-3 flex items-center">
                        <X className="w-4 h-4 mr-2 text-red-400" />
                        Failure Analysis & Logs
                      </h4>
                      
                      {/* Failed Steps Details */}
                      {report.steps && report.steps.filter(step => step.status === 'FAIL').length > 0 && (
                        <div className="space-y-3 mb-4">
                          <h5 className="text-sm font-medium text-red-300">Failed Test Steps:</h5>
                          {report.steps.filter(step => step.status === 'FAIL').map((step, index) => (
                            <div key={index} className="bg-red-900/20 border border-red-600/20 rounded p-3">
                              <div className="flex items-center space-x-2 mb-2">
                                <X className="w-4 h-4 text-red-400" />
                                <span className="font-medium text-red-300">Step: {step.step}</span>
                              </div>
                              <div className="text-sm space-y-2">
                                <div><strong className="text-gray-300">Expected:</strong> <span className="text-gray-400">{step.expected}</span></div>
                                <div><strong className="text-gray-300">Actual:</strong> <span className="text-gray-400">{step.actual}</span></div>
                                {step.errorMessage && (
                                  <div className="bg-red-950/50 border border-red-600/20 rounded p-2 mt-2">
                                    <strong className="text-red-300">Error Details:</strong>
                                    <pre className="text-xs text-red-200 mt-1 whitespace-pre-wrap font-mono">{step.errorMessage}</pre>
                                  </div>
                                )}
                              </div>
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Failure Reason and Suggested Fix */}
                      {report.status === 'failed' && report.failureDetails && (
                        <div className="space-y-3">
                          <div className="bg-red-950/50 border border-red-600/20 rounded p-3">
                            <h5 className="text-sm font-medium text-red-300 mb-2">Root Cause Analysis:</h5>
                            <div className="text-red-400 font-medium mb-2">{report.failureDetails.reason}</div>
                            {report.failureDetails.suggestedFix && (
                              <div>
                                <span className="text-yellow-300 font-medium">Recommended Fix:</span>
                                <div className="text-yellow-200 mt-1">{report.failureDetails.suggestedFix}</div>
                              </div>
                            )}
                          </div>
                        </div>
                      )}

                      {/* Additional Debug Information */}
                      <div className="mt-4 p-3 bg-gray-900/50 border border-gray-600/30 rounded">
                        <h5 className="text-sm font-medium text-gray-300 mb-2">Debug Information:</h5>
                        <div className="text-xs text-gray-400 space-y-1">
                          <div>Test execution started: {new Date(report.executionStartTime).toLocaleString()}</div>
                          <div>Total duration: {formatDuration(report.totalDurationMs)}</div>
                          <div>Failed steps: {report.summary.failed} / {report.summary.stepsExecuted}</div>
                          <div>Success rate: {report.summary.successRate}</div>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Healing Outcome */}
                  <div className={`p-4 rounded-lg border ${
                    report.selfHealingStatus === 'Success' ? 'border-green-600/30 bg-green-900/10' :
                    report.selfHealingStatus === 'Partial' ? 'border-yellow-600/30 bg-yellow-900/10' : 
                    'border-red-600/30 bg-red-900/10'
                  }`}>
                    <div className="flex items-center space-x-2 mb-2">
                      {report.selfHealingStatus === 'Success' && <CheckCircle className="w-5 h-5 text-green-400" />}
                      {report.selfHealingStatus === 'Partial' && <AlertCircle className="w-5 h-5 text-yellow-400" />}
                      {report.selfHealingStatus === 'Failed' && <X className="w-5 h-5 text-red-400" />}
                      <span className="font-semibold text-white">Healing Outcome</span>
                    </div>
                    <div className={`text-sm ${
                      report.selfHealingStatus === 'Success' ? 'text-green-300' :
                      report.selfHealingStatus === 'Partial' ? 'text-yellow-300' : 'text-red-300'
                    }`}>
                      {report.selfHealingStatus === 'Success' && 'All failed steps were successfully recovered. Test execution continued normally.'}
                      {report.selfHealingStatus === 'Partial' && 'Some failed steps were recovered, but issues remain. Manual intervention may be required.'}
                      {report.selfHealingStatus === 'Failed' && 'Self-healing attempts were unsuccessful. Manual debugging and fixes are required.'}
                    </div>
                  </div>
                </div>
              )}

            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
