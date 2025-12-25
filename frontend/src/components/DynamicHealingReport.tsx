import React, { useState, useEffect } from 'react';
import {
  Play,
  CheckCircle,
  XCircle,
  AlertTriangle,
  Zap,
  Clock,
  Eye,
  FileText,
  ChevronDown,
  ChevronRight,
  Camera,
  Activity,
  Target,
  AlertCircle
} from 'lucide-react';

interface DynamicHealingStep {
  step: number;
  action: string;
  target: string;
  value?: string;
  description: string;
  status: 'passed' | 'healed' | 'failed';
  execution_time: number;
  attempts: number;
  healing_applied: boolean;
  healing_details?: HealingDetail[];
  original_error?: string;
  successful_strategy?: string;
  screenshot_before?: string;
  screenshot_after?: string;
}

interface HealingDetail {
  strategy: string;
  description: string;
  new_target: string;
  status: 'success' | 'failed';
  execution_time: number;
  error?: string;
}

interface ExecutionLog {
  timestamp: string;
  level: 'info' | 'success' | 'warning' | 'error';
  message: string;
}

interface DynamicHealingReportProps {
  executionId: string;
  stepResults: DynamicHealingStep[];
  executionSummary: {
    totalSteps: number;
    passedSteps: number;
    healedSteps: number;
    failedSteps: number;
    successRate: number;
    healingSuccessRate: number;
    totalExecutionTime: number;
  };
  healingAnalysis: any;
  liveLogs: ExecutionLog[];
  evidence: string[];
  testCase: {
    title: string;
    description?: string;
  };
  targetUrl: string;
}

export function DynamicHealingReport({
  executionId,
  stepResults,
  executionSummary,
  healingAnalysis,
  liveLogs,
  evidence,
  testCase,
  targetUrl
}: DynamicHealingReportProps) {
  const [expandedSteps, setExpandedSteps] = useState<Set<number>>(new Set());
  const [activeTab, setActiveTab] = useState<'execution' | 'healing' | 'logs' | 'evidence'>('execution');
  const [selectedScreenshot, setSelectedScreenshot] = useState<string | null>(null);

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
      case 'passed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'healed':
        return <Zap className="w-5 h-5 text-yellow-500" />;
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-500" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-500" />;
    }
  };

  const getStatusDisplay = (status: string) => {
    switch (status) {
      case 'passed':
        return '✅ PASS';
      case 'healed':
        return '⚡ PASS (after healing)';
      case 'failed':
        return '❌ FAIL';
      default:
        return '❓ UNKNOWN';
    }
  };

  const getLevelColor = (level: string) => {
    switch (level) {
      case 'success':
        return 'text-green-400';
      case 'warning':
        return 'text-yellow-400';
      case 'error':
        return 'text-red-400';
      default:
        return 'text-blue-400';
    }
  };

  const getLevelEmoji = (level: string) => {
    switch (level) {
      case 'success':
        return '✅';
      case 'warning':
        return '⚠️';
      case 'error':
        return '❌';
      default:
        return 'ℹ️';
    }
  };

  return (
    <div className="bg-gray-900 text-white p-6 rounded-lg space-y-6">
      {/* Header */}
      <div className="border-b border-gray-700 pb-4">
        <h2 className="text-2xl font-bold text-white mb-2">
          Dynamic Self-Healing Test Report
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <p><span className="text-gray-400">Test Case:</span> {testCase.title}</p>
            <p><span className="text-gray-400">Target URL:</span> {targetUrl}</p>
            <p><span className="text-gray-400">Execution ID:</span> {executionId}</p>
          </div>
          <div>
            <p><span className="text-gray-400">Total Steps:</span> {executionSummary.totalSteps}</p>
            <p><span className="text-gray-400">Success Rate:</span> {executionSummary.successRate.toFixed(1)}%</p>
            <p><span className="text-gray-400">Execution Time:</span> {executionSummary.totalExecutionTime.toFixed(2)}s</p>
          </div>
        </div>
      </div>

      {/* Summary Cards */}
      <div className=\"grid grid-cols-2 md:grid-cols-4 gap-4\">
        <div className=\"bg-green-900/20 border border-green-700/50 rounded-lg p-4 text-center\">
          <CheckCircle className=\"w-6 h-6 text-green-500 mx-auto mb-2\" />
          <div className=\"text-2xl font-bold text-green-400\">{executionSummary.passedSteps}</div>
          <div className=\"text-sm text-gray-400\">Passed</div>
        </div>
        <div className=\"bg-yellow-900/20 border border-yellow-700/50 rounded-lg p-4 text-center\">
          <Zap className=\"w-6 h-6 text-yellow-500 mx-auto mb-2\" />
          <div className=\"text-2xl font-bold text-yellow-400\">{executionSummary.healedSteps}</div>
          <div className=\"text-sm text-gray-400\">Healed</div>
        </div>
        <div className=\"bg-red-900/20 border border-red-700/50 rounded-lg p-4 text-center\">
          <XCircle className=\"w-6 h-6 text-red-500 mx-auto mb-2\" />
          <div className=\"text-2xl font-bold text-red-400\">{executionSummary.failedSteps}</div>
          <div className=\"text-sm text-gray-400\">Failed</div>
        </div>
        <div className=\"bg-blue-900/20 border border-blue-700/50 rounded-lg p-4 text-center\">
          <Activity className=\"w-6 h-6 text-blue-500 mx-auto mb-2\" />
          <div className=\"text-2xl font-bold text-blue-400\">{executionSummary.healingSuccessRate.toFixed(0)}%</div>
          <div className=\"text-sm text-gray-400\">Healing Rate</div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className=\"flex space-x-1 bg-gray-800 rounded-lg p-1\">
        {[
          { id: 'execution', label: 'Test Execution', icon: Play },
          { id: 'healing', label: 'Self-Healing Analysis', icon: Zap },
          { id: 'logs', label: 'Live Logs', icon: FileText },
          { id: 'evidence', label: 'Evidence', icon: Camera }
        ].map(tab => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`flex items-center space-x-2 px-4 py-2 rounded-md transition-colors ${
                activeTab === tab.id
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-400 hover:text-white hover:bg-gray-700'
              }`}
            >
              <Icon className=\"w-4 h-4\" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      <div className=\"min-h-[400px]\">
        {activeTab === 'execution' && (
          <div className=\"space-y-4\">
            <h3 className=\"text-xl font-semibold mb-4\">Step-by-Step Execution Results</h3>
            {stepResults.map((step) => (
              <div key={step.step} className=\"border border-gray-700 rounded-lg overflow-hidden\">
                <div
                  className=\"flex items-center justify-between p-4 bg-gray-800 cursor-pointer hover:bg-gray-750 transition-colors\"
                  onClick={() => toggleStepExpansion(step.step)}
                >
                  <div className=\"flex items-center space-x-3\">
                    {getStatusIcon(step.status)}
                    <div>
                      <div className=\"font-medium\">
                        Step {step.step}: {step.description}
                      </div>
                      <div className=\"text-sm text-gray-400\">
                        {getStatusDisplay(step.status)} • {step.execution_time.toFixed(2)}s
                        {step.healing_applied && (
                          <span className=\"ml-2 px-2 py-1 bg-yellow-600/20 text-yellow-400 rounded text-xs\">
                            Self-Healing Applied
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  {expandedSteps.has(step.step) ? (
                    <ChevronDown className=\"w-5 h-5 text-gray-400\" />
                  ) : (
                    <ChevronRight className=\"w-5 h-5 text-gray-400\" />
                  )}
                </div>

                {expandedSteps.has(step.step) && (
                  <div className=\"p-4 bg-gray-900 border-t border-gray-700\">
                    <div className=\"grid grid-cols-1 md:grid-cols-2 gap-4 mb-4\">
                      <div>
                        <h4 className=\"font-medium text-gray-300 mb-2\">Step Details</h4>
                        <div className=\"space-y-1 text-sm\">
                          <p><span className=\"text-gray-400\">Action:</span> {step.action}</p>
                          <p><span className=\"text-gray-400\">Target:</span> <code className=\"bg-gray-800 px-1 rounded\">{step.target}</code></p>
                          {step.value && <p><span className=\"text-gray-400\">Value:</span> {step.value}</p>}
                          <p><span className=\"text-gray-400\">Attempts:</span> {step.attempts}</p>
                        </div>
                      </div>
                      
                      {step.healing_applied && step.healing_details && (
                        <div>
                          <h4 className=\"font-medium text-yellow-400 mb-2\">🔧 Self-Healing Details</h4>
                          <div className=\"space-y-2\">
                            {step.healing_details.map((detail, index) => (
                              <div key={index} className=\"bg-gray-800 p-2 rounded text-sm\">
                                <div className=\"flex items-center space-x-2\">
                                  {detail.status === 'success' ? (
                                    <CheckCircle className=\"w-4 h-4 text-green-500\" />
                                  ) : (
                                    <XCircle className=\"w-4 h-4 text-red-500\" />
                                  )}
                                  <span className=\"font-medium\">{detail.strategy}</span>
                                </div>
                                <p className=\"text-gray-400 mt-1\">{detail.description}</p>
                                <p className=\"text-xs text-gray-500\">
                                  Target: <code>{detail.new_target}</code> • {detail.execution_time.toFixed(2)}s
                                </p>
                                {detail.error && (
                                  <p className=\"text-red-400 text-xs mt-1\">❌ {detail.error}</p>
                                )}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>

                    {step.original_error && (
                      <div className=\"bg-red-900/20 border border-red-700/50 rounded p-3 mb-4\">
                        <h4 className=\"font-medium text-red-400 mb-2\">❌ Original Error</h4>
                        <p className=\"text-sm text-red-300\">{step.original_error}</p>
                      </div>
                    )}

                    {(step.screenshot_before || step.screenshot_after) && (
                      <div className=\"grid grid-cols-1 md:grid-cols-2 gap-4\">
                        {step.screenshot_before && (
                          <div>
                            <h4 className=\"font-medium text-gray-300 mb-2\">Before Step</h4>
                            <img
                              src={step.screenshot_before}
                              alt={`Before Step ${step.step}`}
                              className=\"w-full h-32 object-cover rounded border border-gray-700 cursor-pointer hover:opacity-80\"
                              onClick={() => setSelectedScreenshot(step.screenshot_before!)}
                            />
                          </div>
                        )}
                        {step.screenshot_after && (
                          <div>
                            <h4 className=\"font-medium text-gray-300 mb-2\">After Step</h4>
                            <img
                              src={step.screenshot_after}
                              alt={`After Step ${step.step}`}
                              className=\"w-full h-32 object-cover rounded border border-gray-700 cursor-pointer hover:opacity-80\"
                              onClick={() => setSelectedScreenshot(step.screenshot_after!)}
                            />
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {activeTab === 'healing' && (
          <div className=\"space-y-4\">
            <h3 className=\"text-xl font-semibold mb-4\">Self-Healing Analysis</h3>
            {healingAnalysis.healing_occurred ? (
              <div className=\"space-y-4\">
                <div className=\"bg-yellow-900/20 border border-yellow-700/50 rounded-lg p-4\">
                  <h4 className=\"font-medium text-yellow-400 mb-2\">⚡ Healing Summary</h4>
                  <div className=\"grid grid-cols-2 gap-4 text-sm\">
                    <div>
                      <p><span className=\"text-gray-400\">Total Healing Attempts:</span> {healingAnalysis.total_healing_attempts}</p>
                      <p><span className=\"text-gray-400\">Successful Healings:</span> {healingAnalysis.successful_healings}</p>
                    </div>
                    <div>
                      <p><span className=\"text-gray-400\">Healing Success Rate:</span> {healingAnalysis.healing_success_rate.toFixed(1)}%</p>
                    </div>
                  </div>
                </div>

                {healingAnalysis.healing_details && healingAnalysis.healing_details.map((detail: any, index: number) => (
                  <div key={index} className=\"border border-gray-700 rounded-lg p-4\">
                    <h4 className=\"font-medium text-white mb-3\">
                      🔍 Step {detail.step_number} Healing Analysis
                    </h4>
                    
                    <div className=\"space-y-3\">
                      <div className=\"bg-red-900/20 border border-red-700/50 rounded p-3\">
                        <p className=\"text-red-300 text-sm\">{detail.problem_description}</p>
                        <p className=\"text-xs text-red-400 mt-1\">Original Error: {detail.original_error}</p>
                      </div>

                      <div className=\"space-y-2\">
                        <h5 className=\"font-medium text-gray-300\">⚡ Healing Strategies Attempted:</h5>
                        {detail.strategies_attempted.map((strategy: any, stratIndex: number) => (
                          <div key={stratIndex} className=\"bg-gray-800 p-3 rounded\">
                            <div className=\"flex items-center space-x-2 mb-1\">
                              {strategy.result === 'success' ? (
                                <CheckCircle className=\"w-4 h-4 text-green-500\" />
                              ) : (
                                <XCircle className=\"w-4 h-4 text-red-500\" />
                              )}
                              <span className=\"font-medium text-sm\">{strategy.strategy_name}</span>
                            </div>
                            <p className=\"text-sm text-gray-400 mb-1\">{strategy.action_taken}</p>
                            <p className=\"text-xs text-gray-500\">
                              New Target: <code>{strategy.new_target}</code>
                            </p>
                            {strategy.success_message && (
                              <p className=\"text-green-400 text-sm mt-1\">{strategy.success_message}</p>
                            )}
                            {strategy.failure_message && (
                              <p className=\"text-red-400 text-sm mt-1\">{strategy.failure_message}</p>
                            )}
                          </div>
                        ))}
                      </div>

                      <div className={`p-3 rounded ${
                        detail.overall_result.status === 'Success' 
                          ? 'bg-green-900/20 border border-green-700/50' 
                          : 'bg-red-900/20 border border-red-700/50'
                      }`}>
                        <h5 className={`font-medium ${
                          detail.overall_result.status === 'Success' ? 'text-green-400' : 'text-red-400'
                        }`}>
                          {detail.overall_result.status === 'Success' ? '✅' : '❌'} Overall Result
                        </h5>
                        <p className={`text-sm ${
                          detail.overall_result.status === 'Success' ? 'text-green-300' : 'text-red-300'
                        }`}>
                          {detail.overall_result.message}
                        </p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className=\"bg-gray-800 rounded-lg p-6 text-center\">
                <CheckCircle className=\"w-12 h-12 text-green-500 mx-auto mb-3\" />
                <h4 className=\"font-medium text-green-400 mb-2\">No Healing Required</h4>
                <p className=\"text-gray-400\">All test steps executed successfully without requiring self-healing.</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'logs' && (
          <div className=\"space-y-4\">
            <h3 className=\"text-xl font-semibold mb-4\">Live Execution Logs</h3>
            <div className=\"bg-black rounded-lg p-4 font-mono text-sm max-h-96 overflow-y-auto\">
              {liveLogs.map((log, index) => (
                <div key={index} className=\"flex items-start space-x-2 mb-1\">
                  <span className=\"text-gray-500 text-xs w-20 flex-shrink-0\">
                    {new Date(log.timestamp).toLocaleTimeString()}
                  </span>
                  <span className=\"text-xs\">{getLevelEmoji(log.level)}</span>
                  <span className={`${getLevelColor(log.level)} flex-1`}>
                    {log.message}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'evidence' && (
          <div className=\"space-y-4\">
            <h3 className=\"text-xl font-semibold mb-4\">Test Evidence</h3>
            {evidence.length > 0 ? (
              <div className=\"grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4\">
                {evidence.map((screenshot, index) => (
                  <div key={index} className=\"border border-gray-700 rounded-lg overflow-hidden\">
                    <img
                      src={screenshot}
                      alt={`Evidence ${index + 1}`}
                      className=\"w-full h-32 object-cover cursor-pointer hover:opacity-80\"
                      onClick={() => setSelectedScreenshot(screenshot)}
                    />
                    <div className=\"p-2 bg-gray-800\">
                      <p className=\"text-xs text-gray-400\">Evidence {index + 1}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className=\"bg-gray-800 rounded-lg p-6 text-center\">
                <Camera className=\"w-12 h-12 text-gray-500 mx-auto mb-3\" />
                <p className=\"text-gray-400\">No visual evidence captured during this execution.</p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Screenshot Modal */}
      {selectedScreenshot && (
        <div 
          className=\"fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50 p-4\"
          onClick={() => setSelectedScreenshot(null)}
        >
          <div className=\"max-w-4xl max-h-full\">
            <img
              src={selectedScreenshot}
              alt=\"Full size screenshot\"
              className=\"max-w-full max-h-full object-contain\"
            />
          </div>
        </div>
      )}
    </div>
  );
}
