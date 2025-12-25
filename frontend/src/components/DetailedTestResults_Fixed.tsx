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
  const [activeTab, setActiveTab] = useState<'user-friendly' | 'qa-detailed'>('user-friendly');

  const formatDuration = (ms: number) => {
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(1)}s`;
  };

  const getStepIcon = (status: string) => {
    switch (status) {
      case 'passed':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'failed':
        return <X className="w-4 h-4 text-red-400" />;
      default:
        return <AlertCircle className="w-4 h-4 text-yellow-400" />;
    }
  };

  const getStepStatusColor = (status: string) => {
    switch (status) {
      case 'passed':
        return 'border-green-600/30 bg-green-900/10';
      case 'failed':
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

  const getSimpleStepDescription = (step: any) => {
    const action = step.step.toLowerCase();
    if (action.includes('navigate') || action.includes('visit')) {
      return 'Page loaded successfully';
    } else if (action.includes('check') || action.includes('verify')) {
      return step.status === 'passed' ? 'Validation passed' : 'Validation failed';
    } else if (action.includes('click') || action.includes('interact')) {
      return 'User interaction completed';
    } else if (action.includes('form') || action.includes('input')) {
      return 'Form submission processed';
    } else {
      return step.status === 'passed' ? 'Step completed' : 'Step failed';
    }
  };

  const getVerdictColor = () => {
    if (report.finalVerdict.includes('PASSED') || report.finalVerdict.includes('✅')) {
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
            <h3 className="font-semibold text-white text-sm">{report.testName}</h3>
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
                  <strong>Endpoint:</strong> <code className="bg-gray-700 px-2 py-1 rounded text-xs">{report.url}</code>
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
              </div>

              {/* User-Friendly Summary */}
              {activeTab === 'user-friendly' && (
                <div className="space-y-4">
                  {/* Final Verdict */}
                  <div className={`p-4 rounded-lg border ${getVerdictColor()}`}>
                    <div className="flex items-center space-x-2 mb-2">
                      {getVerdictIcon()}
                      <h4 className="font-semibold text-white">Test Result</h4>
                    </div>
                    <p className="text-sm mb-3">{report.finalVerdict}</p>
                    
                    {/* Simple Steps Summary */}
                    <div className="space-y-2">
                      {report.steps.map((step, index) => (
                        <div key={index} className="flex items-center space-x-2 text-sm">
                          {getStepIcon(step.status)}
                          <span className="text-gray-300">{getSimpleStepDescription(step)}</span>
                        </div>
                      ))}
                    </div>
                    
                    {/* Performance Summary */}
                    <div className="mt-3 pt-3 border-t border-gray-600">
                      <div className="flex items-center space-x-2 text-sm">
                        <Activity className="w-4 h-4 text-blue-400" />
                        <span className="text-gray-300">
                          Responded in ~{(report.performanceMetrics.pageLoadTimeMs / 1000).toFixed(1)}s
                        </span>
                      </div>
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

            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
