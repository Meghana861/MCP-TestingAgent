import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Play, Pause, Square, Download, Filter, Search, RefreshCw } from 'lucide-react';

interface LogEntry {
  id: string;
  timestamp: string;
  level: 'info' | 'error' | 'warning' | 'success' | 'debug';
  message: string;
  source: 'backend' | 'frontend' | 'system';
  category?: string;
}

interface LiveExecutionLogsProps {
  isConnected: boolean;
}

const LiveExecutionLogs: React.FC<LiveExecutionLogsProps> = ({ isConnected }) => {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [isPlaying, setIsPlaying] = useState(true);
  const [filter, setFilter] = useState<string>('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [autoScroll, setAutoScroll] = useState(true);
  const logsEndRef = useRef<HTMLDivElement>(null);
  const logsContainerRef = useRef<HTMLDivElement>(null);

  // Simulate backend logs
  useEffect(() => {
    if (!isPlaying) return;

    const interval = setInterval(() => {
      const newLog: LogEntry = {
        id: Date.now() + Math.random().toString(),
        timestamp: new Date().toISOString(),
        level: ['info', 'success', 'warning', 'error', 'debug'][Math.floor(Math.random() * 5)] as any,
        message: generateRandomLogMessage(),
        source: ['backend', 'frontend', 'system'][Math.floor(Math.random() * 3)] as any,
        category: ['test-execution', 'api-discovery', 'self-healing', 'screenshot', 'analysis'][Math.floor(Math.random() * 5)]
      };

      setLogs(prev => [...prev.slice(-499), newLog]); // Keep last 500 logs
    }, Math.random() * 2000 + 500); // Random interval between 0.5-2.5 seconds

    return () => clearInterval(interval);
  }, [isPlaying]);

  // Auto-scroll to bottom
  useEffect(() => {
    if (autoScroll && logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs, autoScroll]);

  const generateRandomLogMessage = (): string => {
    const messages = [
      'Starting test execution for functional test case',
      'Discovered API endpoint: /api/v1/users',
      'Taking screenshot of homepage',
      'Self-healing: Element not found, trying alternative selector',
      'Performance test completed in 2.3s',
      'Security scan detected 0 vulnerabilities',
      'UI test: Checking responsive design at 768px width',
      'Test case passed: Login functionality verification',
      'Accessibility check: Alt text validation complete',
      'Browser automation: Clicking submit button',
      'Network request intercepted: https://api.example.com/data',
      'Test failed: Expected element not visible',
      'Healing applied: Successfully found element using XPath',
      'Database query executed successfully',
      'Cache invalidated for test session',
      'WebSocket connection established',
      'Test suite execution progress: 45%',
      'Screenshot saved: test_result_001.png',
      'PDF report generated successfully',
      'Test environment cleanup completed'
    ];
    return messages[Math.floor(Math.random() * messages.length)];
  };

  const getLogIcon = (level: string) => {
    switch (level) {
      case 'success': return '✅';
      case 'error': return '❌';
      case 'warning': return '⚠️';
      case 'debug': return '🔍';
      default: return 'ℹ️';
    }
  };

  const getLogColor = (level: string) => {
    switch (level) {
      case 'success': return 'text-green-600 bg-green-50 border-green-200';
      case 'error': return 'text-red-600 bg-red-50 border-red-200';
      case 'warning': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'debug': return 'text-purple-600 bg-purple-50 border-purple-200';
      default: return 'text-blue-600 bg-blue-50 border-blue-200';
    }
  };

  const getSourceColor = (source: string) => {
    switch (source) {
      case 'backend': return 'bg-blue-100 text-blue-800';
      case 'frontend': return 'bg-green-100 text-green-800';
      case 'system': return 'bg-gray-100 text-gray-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const filteredLogs = logs.filter(log => {
    const matchesFilter = filter === 'all' || log.level === filter || log.source === filter;
    const matchesSearch = searchTerm === '' || 
      log.message.toLowerCase().includes(searchTerm.toLowerCase()) ||
      log.category?.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesFilter && matchesSearch;
  });

  const handleExportLogs = () => {
    const logsText = filteredLogs.map(log => 
      `[${log.timestamp}] [${log.level.toUpperCase()}] [${log.source.toUpperCase()}] ${log.message}`
    ).join('\n');
    
    const blob = new Blob([logsText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `live-execution-logs-${new Date().toISOString().slice(0, 19)}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const clearLogs = () => {
    setLogs([]);
  };

  return (
    <div className="bg-white border border-slate-200 rounded-lg shadow-sm">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-slate-200 bg-slate-50">
        <div className="flex items-center space-x-4">
          <h3 className="text-lg font-semibold text-slate-800">Live Execution Logs</h3>
          <div className={`flex items-center space-x-2 px-3 py-1 rounded-full text-sm ${
            isConnected ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
          }`}>
            <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}></div>
            <span>{isConnected ? 'Connected' : 'Disconnected'}</span>
          </div>
          <div className="text-sm text-slate-600">
            {filteredLogs.length} / {logs.length} logs
          </div>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => setIsPlaying(!isPlaying)}
            className={`p-2 rounded-lg transition-colors ${
              isPlaying 
                ? 'bg-red-100 text-red-600 hover:bg-red-200' 
                : 'bg-green-100 text-green-600 hover:bg-green-200'
            }`}
            title={isPlaying ? 'Pause' : 'Play'}
          >
            {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          </button>
          
          <button
            onClick={clearLogs}
            className="p-2 bg-gray-100 text-gray-600 hover:bg-gray-200 rounded-lg transition-colors"
            title="Clear logs"
          >
            <Square className="w-4 h-4" />
          </button>
          
          <button
            onClick={() => setAutoScroll(!autoScroll)}
            className={`p-2 rounded-lg transition-colors ${
              autoScroll 
                ? 'bg-blue-100 text-blue-600' 
                : 'bg-gray-100 text-gray-600'
            }`}
            title="Toggle auto-scroll"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
          
          <button
            onClick={handleExportLogs}
            className="p-2 bg-purple-100 text-purple-600 hover:bg-purple-200 rounded-lg transition-colors"
            title="Export logs"
          >
            <Download className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="p-4 border-b border-slate-200 bg-slate-25">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <Filter className="w-4 h-4 text-slate-500" />
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="text-sm border border-slate-300 rounded-md px-2 py-1 bg-white text-slate-700"
            >
              <option value="all">All Logs</option>
              <option value="info">Info</option>
              <option value="success">Success</option>
              <option value="warning">Warning</option>
              <option value="error">Error</option>
              <option value="debug">Debug</option>
              <option value="backend">Backend</option>
              <option value="frontend">Frontend</option>
              <option value="system">System</option>
            </select>
          </div>

          <div className="flex items-center space-x-2 flex-1">
            <Search className="w-4 h-4 text-slate-500" />
            <input
              type="text"
              placeholder="Search logs..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="flex-1 text-sm border border-slate-300 rounded-md px-3 py-1 bg-white text-slate-700 placeholder-slate-400"
            />
          </div>
        </div>
      </div>

      {/* Logs Container */}
      <div 
        ref={logsContainerRef}
        className="h-96 overflow-y-auto p-4 space-y-2 bg-slate-900 font-mono text-sm"
      >
        <AnimatePresence>
          {filteredLogs.map((log) => (
            <motion.div
              key={log.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className={`p-3 rounded-lg border ${getLogColor(log.level)} transition-all duration-200`}
            >
              <div className="flex items-start space-x-3">
                <span className="text-lg">{getLogIcon(log.level)}</span>
                
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-1">
                    <span className="text-xs text-slate-500">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </span>
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${getSourceColor(log.source)}`}>
                      {log.source.toUpperCase()}
                    </span>
                    {log.category && (
                      <span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded-full text-xs">
                        {log.category}
                      </span>
                    )}
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                      log.level === 'success' ? 'bg-green-100 text-green-700' :
                      log.level === 'error' ? 'bg-red-100 text-red-700' :
                      log.level === 'warning' ? 'bg-yellow-100 text-yellow-700' :
                      log.level === 'debug' ? 'bg-purple-100 text-purple-700' :
                      'bg-blue-100 text-blue-700'
                    }`}>
                      {log.level.toUpperCase()}
                    </span>
                  </div>
                  
                  <div className="text-slate-800 break-words">
                    {log.message}
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
        
        {filteredLogs.length === 0 && (
          <div className="text-center text-slate-500 py-8">
            <div className="text-lg mb-2">📋</div>
            <p>No logs match your current filter</p>
            <p className="text-sm">Try adjusting your filters or search term</p>
          </div>
        )}
        
        <div ref={logsEndRef} />
      </div>

      {/* Status Bar */}
      <div className="px-4 py-2 bg-slate-50 border-t border-slate-200 text-xs text-slate-600 flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <span>Status: {isPlaying ? 'Recording' : 'Paused'}</span>
          <span>Auto-scroll: {autoScroll ? 'On' : 'Off'}</span>
          <span>Buffer: {logs.length}/500</span>
        </div>
        <div>
          Last update: {logs.length > 0 ? new Date(logs[logs.length - 1].timestamp).toLocaleTimeString() : 'None'}
        </div>
      </div>
    </div>
  );
};

export default LiveExecutionLogs;
