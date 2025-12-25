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
  Code,
  Shield,
  Eye,
  Zap,
  Accessibility,
  Database,
  Settings
} from 'lucide-react';

interface TestCase {
  id: string;
  title: string;
  description: string;
  category: string;
  priority: string;
  status: string;
  expectedResult: string;
  actualResult: string;
  steps: string[];
  executionTime: number;
  apiResponse?: any;
  performanceMetrics?: any;
  visualDiff?: any;
  securityIssues?: string;
  accessibilityViolations?: string;
  selfHealingAttempted?: boolean;
  selfHealingStatus?: string;
  selfHealingSteps?: string[];
}

interface EnhancedTestResultsProps {
  testCase: TestCase;
  isExpanded: boolean;
  onToggle: () => void;
}

export const EnhancedTestResults: React.FC<EnhancedTestResultsProps> = ({
  testCase,
  isExpanded,
  onToggle
}) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'details' | 'evidence'>('overview');

  const formatDuration = (ms: number) => {
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(1)}s`;
  };

  const getCategoryIcon = (category: string) => {
    switch (category.toLowerCase()) {
      case 'api':
        return <Database className="w-4 h-4" />;
      case 'performance':
        return <Zap className="w-4 h-4" />;
      case 'security':
        return <Shield className="w-4 h-4" />;
      case 'visual':
        return <Eye className="w-4 h-4" />;
      case 'accessibility':
        return <Accessibility className="w-4 h-4" />;
      case 'functional':
        return <Settings className="w-4 h-4" />;
      case 'ui':
        return <User className="w-4 h-4" />;
      default:
        return <FileText className="w-4 h-4" />;
    }
  };

  const getCategoryColor = (category: string) => {
    switch (category.toLowerCase()) {
      case 'api':
        return 'text-blue-400 bg-blue-900/20';
      case 'performance':
        return 'text-yellow-400 bg-yellow-900/20';
      case 'security':
        return 'text-red-400 bg-red-900/20';
      case 'visual':
        return 'text-purple-400 bg-purple-900/20';
      case 'accessibility':
        return 'text-green-400 bg-green-900/20';
      case 'functional':
        return 'text-indigo-400 bg-indigo-900/20';
      case 'ui':
        return 'text-cyan-400 bg-cyan-900/20';
      default:
        return 'text-gray-400 bg-gray-900/20';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical':
        return 'text-red-400 bg-red-900/20';
      case 'high':
        return 'text-orange-400 bg-orange-900/20';
      case 'medium':
        return 'text-yellow-400 bg-yellow-900/20';
      case 'low':
        return 'text-green-400 bg-green-900/20';
      default:
        return 'text-gray-400 bg-gray-900/20';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'passed':
        return <CheckCircle className="w-5 h-5 text-green-400" />;
      case 'failed':
        return <X className="w-5 h-5 text-red-400" />;
      default:
        return <AlertCircle className="w-5 h-5 text-yellow-400" />;
    }
  };

  const renderCategorySpecificDetails = () => {
    switch (testCase.category.toLowerCase()) {
      case 'api':
        return (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold text-blue-400 flex items-center gap-2">
              <Database className="w-5 h-5" />
              API Test Details
            </h4>
            {testCase.apiResponse && (
              <div className="bg-gray-800 rounded-lg p-4">
                <h5 className="text-sm font-medium text-gray-300 mb-2">API Response</h5>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-gray-400">Status Code:</span>
                    <span className={`ml-2 px-2 py-1 rounded text-xs ${
                      testCase.apiResponse.status_code < 400 
                        ? 'bg-green-900/20 text-green-400' 
                        : 'bg-red-900/20 text-red-400'
                    }`}>
                      {testCase.apiResponse.status_code}
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-400">Response Time:</span>
                    <span className="ml-2 text-white">{testCase.apiResponse.response_time_ms}ms</span>
                  </div>
                </div>
                {testCase.apiResponse.body_preview && (
                  <div className="mt-3">
                    <span className="text-gray-400">Response Preview:</span>
                    <pre className="mt-1 text-xs text-gray-300 bg-gray-900 p-2 rounded overflow-x-auto">
                      {testCase.apiResponse.body_preview}
                    </pre>
                  </div>
                )}
              </div>
            )}
          </div>
        );

      case 'performance':
        return (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold text-yellow-400 flex items-center gap-2">
              <Zap className="w-5 h-5" />
              Performance Metrics
            </h4>
            {testCase.performanceMetrics && (
              <div className="bg-gray-800 rounded-lg p-4">
                <div className="grid grid-cols-2 gap-4 text-sm">
                  {testCase.performanceMetrics.pageLoadTimeMs && (
                    <div>
                      <span className="text-gray-400">Page Load Time:</span>
                      <span className="ml-2 text-white">{testCase.performanceMetrics.pageLoadTimeMs}ms</span>
                    </div>
                  )}
                  {testCase.performanceMetrics.ttfbMs && (
                    <div>
                      <span className="text-gray-400">TTFB:</span>
                      <span className="ml-2 text-white">{testCase.performanceMetrics.ttfbMs}ms</span>
                    </div>
                  )}
                  {testCase.performanceMetrics.firstContentfulPaintMs && (
                    <div>
                      <span className="text-gray-400">First Contentful Paint:</span>
                      <span className="ml-2 text-white">{testCase.performanceMetrics.firstContentfulPaintMs}ms</span>
                    </div>
                  )}
                  {testCase.performanceMetrics.lcpMs && (
                    <div>
                      <span className="text-gray-400">Largest Contentful Paint:</span>
                      <span className="ml-2 text-white">{testCase.performanceMetrics.lcpMs}ms</span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        );

      case 'security':
        return (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold text-red-400 flex items-center gap-2">
              <Shield className="w-5 h-5" />
              Security Analysis
            </h4>
            {testCase.securityIssues && (
              <div className="bg-gray-800 rounded-lg p-4">
                <h5 className="text-sm font-medium text-gray-300 mb-2">Security Issues Found</h5>
                <div className="text-red-400 text-sm">
                  {testCase.securityIssues}
                </div>
              </div>
            )}
          </div>
        );

      case 'visual':
        return (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold text-purple-400 flex items-center gap-2">
              <Eye className="w-5 h-5" />
              Visual Regression Results
            </h4>
            {testCase.visualDiff && (
              <div className="bg-gray-800 rounded-lg p-4">
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-gray-400">Difference:</span>
                    <span className="ml-2 text-white">{(testCase.visualDiff.diffPercentage * 100).toFixed(2)}%</span>
                  </div>
                  <div>
                    <span className="text-gray-400">Changed Pixels:</span>
                    <span className="ml-2 text-white">{testCase.visualDiff.changedPixels}</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        );

      case 'accessibility':
        return (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold text-green-400 flex items-center gap-2">
              <Accessibility className="w-5 h-5" />
              Accessibility Compliance
            </h4>
            {testCase.accessibilityViolations && (
              <div className="bg-gray-800 rounded-lg p-4">
                <h5 className="text-sm font-medium text-gray-300 mb-2">Accessibility Violations</h5>
                <div className="text-orange-400 text-sm">
                  {testCase.accessibilityViolations}
                </div>
              </div>
            )}
          </div>
        );

      default:
        return (
          <div className="space-y-4">
            <h4 className="text-lg font-semibold text-gray-400 flex items-center gap-2">
              <Settings className="w-5 h-5" />
              Test Details
            </h4>
            <div className="bg-gray-800 rounded-lg p-4">
              <p className="text-sm text-gray-300">Standard functional test execution</p>
            </div>
          </div>
        );
    }
  };

  return (
    <div className="bg-gray-900 border border-gray-700 rounded-lg overflow-hidden">
      {/* Header */}
      <div 
        className="p-4 cursor-pointer hover:bg-gray-800 transition-colors"
        onClick={onToggle}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            {getStatusIcon(testCase.status)}
            <div>
              <h3 className="text-lg font-semibold text-white">{testCase.title}</h3>
              <div className="flex items-center gap-2 mt-1">
                <span className={`px-2 py-1 rounded-full text-xs font-medium flex items-center gap-1 ${getCategoryColor(testCase.category)}`}>
                  {getCategoryIcon(testCase.category)}
                  {testCase.category.toUpperCase()}
                </span>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getPriorityColor(testCase.priority)}`}>
                  {testCase.priority.toUpperCase()}
                </span>
                <span className="text-xs text-gray-400 flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {formatDuration(testCase.executionTime)}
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
        </div>
      </div>

      {/* Expanded Content */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
            className="border-t border-gray-700"
          >
            <div className="p-4">
              {/* Tab Navigation */}
              <div className="flex space-x-1 mb-4 bg-gray-800 rounded-lg p-1">
                {['overview', 'details', 'evidence'].map((tab) => (
                  <button
                    key={tab}
                    onClick={() => setActiveTab(tab as any)}
                    className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                      activeTab === tab
                        ? 'bg-blue-600 text-white'
                        : 'text-gray-400 hover:text-white'
                    }`}
                  >
                    {tab.charAt(0).toUpperCase() + tab.slice(1)}
                  </button>
                ))}
              </div>

              {/* Tab Content */}
              <AnimatePresence mode="wait">
                <motion.div
                  key={activeTab}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  transition={{ duration: 0.2 }}
                >
                  {activeTab === 'overview' && (
                    <div className="space-y-4">
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="bg-gray-800 rounded-lg p-4">
                          <h4 className="text-sm font-medium text-gray-300 mb-2">Test Description</h4>
                          <p className="text-white text-sm">{testCase.description}</p>
                        </div>
                        <div className="bg-gray-800 rounded-lg p-4">
                          <h4 className="text-sm font-medium text-gray-300 mb-2">Expected Result</h4>
                          <p className="text-white text-sm">{testCase.expectedResult}</p>
                        </div>
                      </div>
                      
                      <div className="bg-gray-800 rounded-lg p-4">
                        <h4 className="text-sm font-medium text-gray-300 mb-2">Actual Result</h4>
                        <p className={`text-sm ${
                          testCase.status === 'passed' ? 'text-green-400' : 'text-red-400'
                        }`}>
                          {testCase.actualResult}
                        </p>
                      </div>

                      {/* Self-Healing Info */}
                      {testCase.selfHealingAttempted && (
                        <div className="bg-blue-900/20 border border-blue-700 rounded-lg p-4">
                          <h4 className="text-sm font-medium text-blue-400 mb-2 flex items-center gap-2">
                            <Activity className="w-4 h-4" />
                            Self-Healing Applied
                          </h4>
                          <p className="text-sm text-blue-300 mb-2">
                            Status: {testCase.selfHealingStatus}
                          </p>
                          {testCase.selfHealingSteps && testCase.selfHealingSteps.length > 0 && (
                            <div>
                              <p className="text-xs text-gray-400 mb-1">Healing Steps:</p>
                              <ul className="text-xs text-blue-300 space-y-1">
                                {testCase.selfHealingSteps.map((step, index) => (
                                  <li key={index} className="flex items-start gap-2">
                                    <span className="text-blue-400">•</span>
                                    {step}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  )}

                  {activeTab === 'details' && (
                    <div className="space-y-4">
                      {/* Test Steps */}
                      {testCase.steps && testCase.steps.length > 0 && (
                        <div className="bg-gray-800 rounded-lg p-4">
                          <h4 className="text-sm font-medium text-gray-300 mb-3">Test Steps</h4>
                          <ol className="space-y-2">
                            {testCase.steps.map((step, index) => (
                              <li key={index} className="flex items-start gap-3 text-sm">
                                <span className="bg-blue-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-xs font-medium flex-shrink-0 mt-0.5">
                                  {index + 1}
                                </span>
                                <span className="text-gray-300">{step}</span>
                              </li>
                            ))}
                          </ol>
                        </div>
                      )}

                      {/* Category-Specific Details */}
                      {renderCategorySpecificDetails()}
                    </div>
                  )}

                  {activeTab === 'evidence' && (
                    <div className="space-y-4">
                      <div className="bg-gray-800 rounded-lg p-4">
                        <h4 className="text-sm font-medium text-gray-300 mb-2">Test Evidence</h4>
                        <p className="text-gray-400 text-sm">
                          Screenshot and additional evidence would be displayed here
                        </p>
                      </div>
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
