import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { io, Socket } from 'socket.io-client';

interface LiveTestExecution {
  execution_id: string;
  current_test: string;
  current_step: string;
  progress: {
    current: number;
    total: number;
    percentage: number;
  };
  status: 'idle' | 'running' | 'completed' | 'error';
  logs: LogEntry[];
  test_results: TestResult[];
}

interface LogEntry {
  id: string;
  timestamp: string;
  level: 'info' | 'success' | 'error' | 'warning';
  message: string;
  agent?: string;
}

interface TestResult {
  testCase: any;
  executionId: string;
  status: 'passed' | 'failed' | 'healed';
  healing_attempted?: boolean;
  healing_status?: string;
}

interface LiveTestExecutionViewerProps {
  onExecutionComplete?: (results: any) => void;
}

const LiveTestExecutionViewer: React.FC<LiveTestExecutionViewerProps> = () => {
  const [execution, setExecution] = useState<LiveTestExecution>({
    execution_id: '',
    current_test: '',
    current_step: '',
    progress: { current: 0, total: 0, percentage: 0 },
    status: 'idle',
    logs: [],
    test_results: []
  });
  
  const [isConnected, setIsConnected] = useState(false);
  const [autoScroll, setAutoScroll] = useState(true);
  const logsEndRef = useRef<HTMLDivElement>(null);
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    // Connect to WebSocket
    const socket = io('http://localhost:9000', {
      transports: ['polling', 'websocket'],
      upgrade: true
    });

    socketRef.current = socket;

    socket.on('connect', () => {
      console.log('✅ Connected to live execution feed');
      setIsConnected(true);
    });

    socket.on('disconnect', () => {
      console.log('❌ Disconnected from live execution feed');
      setIsConnected(false);
    });

    // Listen for live logs
    socket.on('log', (logData: any) => {
      console.log('📝 Received log:', logData);
      const newLog: LogEntry = {
        id: Date.now() + Math.random().toString(),
        timestamp: new Date().toISOString(),
        level: logData.level || 'info',
        message: logData.message || logData,
        agent: logData.agent || 'System'
      };

      setExecution(prev => ({
        ...prev,
        logs: [...prev.logs.slice(-50), newLog], // Keep last 50 logs
        status: prev.status === 'idle' ? 'running' : prev.status
      }));
    });

    // Listen for progress updates
    socket.on('progress', (progressData: any) => {
      console.log('📊 Received progress:', progressData);
      setExecution(prev => ({
        ...prev,
        progress: {
          current: progressData.current || 0,
          total: progressData.total || 0,
          percentage: progressData.percentage || 0
        }
      }));
    });

    // Listen for test results
    socket.on('test_result', (resultData: any) => {
      console.log('🧪 Received test result:', resultData);
      const newResult: TestResult = {
        testCase: resultData.testCase || {},
        executionId: resultData.executionId || '',
        status: resultData.testCase?.status || 'passed',
        healing_attempted: resultData.testCase?.selfHealingAttempted || false,
        healing_status: resultData.testCase?.selfHealingStatus || 'Not Required'
      };

      setExecution(prev => ({
        ...prev,
        test_results: [...prev.test_results, newResult],
        current_test: resultData.testCase?.title || prev.current_test
      }));
    });

    // Listen for agent status updates
    socket.on('agent_status', (statusData: any) => {
      console.log('🤖 Agent status:', statusData);
      if (statusData.message) {
        setExecution(prev => ({
          ...prev,
          current_step: statusData.message
        }));
      }
    });

    return () => {
      socket.disconnect();
    };
  }, []);

  useEffect(() => {
    if (autoScroll && logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [execution.logs, autoScroll]);

  const getLogIcon = (level: string) => {
    switch (level) {
      case 'success': return '✅';
      case 'error': return '❌';
      case 'warning': return '⚠️';
      default: return 'ℹ️';
    }
  };

  const getLogColor = (level: string) => {
    switch (level) {
      case 'success': return 'text-green-300';
      case 'error': return 'text-red-300';
      case 'warning': return 'text-yellow-300';
      default: return 'text-blue-300';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'passed': return '✅';
      case 'failed': return '❌';
      case 'healed': return '🩹';
      default: return '⏳';
    }
  };

  const clearLogs = () => {
    setExecution(prev => ({ ...prev, logs: [] }));
  };

  const exportLogs = () => {
    const logsText = execution.logs.map(log => 
      `[${log.timestamp}] [${log.level.toUpperCase()}] ${log.agent}: ${log.message}`
    ).join('\n');
    
    const blob = new Blob([logsText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `test-execution-logs-${new Date().toISOString().slice(0, 19)}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white border border-slate-200 text-slate-800 p-6 rounded-lg shadow-sm">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-4">
          <h2 className="text-2xl font-bold text-slate-800">Live Test Execution</h2>
          <div className={`w-3 h-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}></div>
          <span className="text-sm text-slate-600">
            {isConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
        
        <div className="flex items-center space-x-2">
          <button
            onClick={() => setAutoScroll(!autoScroll)}
            className={`px-3 py-1 rounded text-sm transition-colors ${
              autoScroll ? 'bg-blue-500 text-white hover:bg-blue-600' : 'bg-slate-200 text-slate-700 hover:bg-slate-300'
            }`}
          >
            Auto-scroll: {autoScroll ? 'ON' : 'OFF'}
          </button>
          <button
            onClick={clearLogs}
            className="px-3 py-1 bg-red-500 text-white rounded text-sm hover:bg-red-600 transition-colors"
          >
            Clear Logs
          </button>
          <button
            onClick={exportLogs}
            className="px-3 py-1 bg-green-500 text-white rounded text-sm hover:bg-green-600 transition-colors"
          >
            Export Logs
          </button>
        </div>
      </div>

      {/* Progress Bar */}
      {execution.progress.total > 0 && (
        <div className="mb-6">
          <div className="flex justify-between text-sm mb-2 text-slate-700">
            <span>Progress: {execution.progress.current}/{execution.progress.total}</span>
            <span>{execution.progress.percentage.toFixed(1)}%</span>
          </div>
          <div className="w-full bg-slate-200 rounded-full h-2">
            <motion.div
              className="bg-blue-500 h-2 rounded-full"
              initial={{ width: 0 }}
              animate={{ width: `${execution.progress.percentage}%` }}
              transition={{ duration: 0.5 }}
            />
          </div>
        </div>
      )}

      {/* Current Test & Step */}
      {(execution.current_test || execution.current_step) && (
        <div className="mb-6 p-4 bg-slate-50 border border-slate-200 rounded-lg">
          {execution.current_test && (
            <div className="mb-2">
              <span className="text-amber-600 font-semibold">🧪 Current Test:</span>
              <span className="ml-2 text-slate-800">{execution.current_test}</span>
            </div>
          )}
          {execution.current_step && (
            <div>
              <span className="text-blue-600 font-semibold">⚡ Current Step:</span>
              <span className="ml-2 text-slate-800">{execution.current_step}</span>
            </div>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Live Logs */}
        <div className="bg-slate-50 border border-slate-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold mb-4 text-slate-800">📝 Live Execution Logs</h3>
          <div className="bg-slate-800 rounded p-3 h-96 overflow-y-auto font-mono text-sm">
            <AnimatePresence>
              {execution.logs.map((log) => (
                <motion.div
                  key={log.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className={`mb-1 ${getLogColor(log.level)}`}
                >
                  <span className="text-slate-400">
                    [{new Date(log.timestamp).toLocaleTimeString()}]
                  </span>
                  <span className="ml-2">
                    {getLogIcon(log.level)}
                  </span>
                  <span className="ml-1 text-purple-300">
                    {log.agent}:
                  </span>
                  <span className="ml-2 text-slate-200">
                    {log.message}
                  </span>
                </motion.div>
              ))}
            </AnimatePresence>
            <div ref={logsEndRef} />
          </div>
        </div>

        {/* Test Results */}
        <div className="bg-slate-50 border border-slate-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold mb-4 text-slate-800">🧪 Test Results</h3>
          <div className="space-y-3 h-96 overflow-y-auto">
            <AnimatePresence>
              {execution.test_results.map((result, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  className="bg-white border border-slate-200 rounded-lg p-3 shadow-sm"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <span className="text-lg">
                        {getStatusIcon(result.status)}
                      </span>
                      <span className="font-medium text-slate-800">
                        {result.testCase?.title || `Test ${index + 1}`}
                      </span>
                    </div>
                    <div className="text-sm text-slate-500">
                      {result.testCase?.category || 'functional'}
                    </div>
                  </div>
                  
                  {result.healing_attempted && (
                    <div className="mt-2 text-sm">
                      <span className="text-orange-600">🩹 Self-Healing Applied:</span>
                      <span className="ml-2 text-green-600">{result.healing_status}</span>
                    </div>
                  )}
                  
                  <div className="mt-2 text-xs text-slate-400">
                    ID: {result.executionId.slice(0, 8)}...
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
            
            {execution.test_results.length === 0 && (
              <div className="text-center text-slate-500 py-8">
                No test results yet. Start a test execution to see live results.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Status Footer */}
      <div className="mt-6 text-center">
        <div className={`inline-flex items-center space-x-2 px-4 py-2 rounded-full border ${
          execution.status === 'running' ? 'bg-blue-50 border-blue-200 text-blue-700' :
          execution.status === 'completed' ? 'bg-green-50 border-green-200 text-green-700' :
          execution.status === 'error' ? 'bg-red-50 border-red-200 text-red-700' :
          'bg-slate-50 border-slate-200 text-slate-600'
        }`}>
          <span className="text-lg">
            {execution.status === 'running' ? '⚡' :
             execution.status === 'completed' ? '✅' :
             execution.status === 'error' ? '❌' : '⏸️'}
          </span>
          <span className="font-medium capitalize">
            {execution.status === 'idle' ? 'Ready' : execution.status}
          </span>
        </div>
      </div>
    </div>
  );
};

export default LiveTestExecutionViewer;
