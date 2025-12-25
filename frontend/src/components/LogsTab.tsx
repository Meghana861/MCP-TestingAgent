
import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  Activity,
  CheckCircle,
  XCircle,
  AlertCircle,
  Trash2,
  RefreshCw
} from 'lucide-react';
import type { LogEntry } from '../types';

export function LogsTab() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [clearing, setClearing] = useState(false);

  const fetchLogs = async () => {
    try {
      const response = await fetch('http://localhost:9000/frontend-logs');
      const data = await response.json();
      if (data.success) {
        // Map backend logs to LogEntry type
        setLogs(
          data.logs.map((log: any, idx: number) => ({
            id: `${log.timestamp}-${idx}`,
            timestamp: log.timestamp,
            level: log.level,
            message: log.message,
          }))
        );
        setError(null);
      } else {
        setError(data.error || 'Failed to fetch logs');
      }
    } catch (err) {
      setError('Error fetching logs: ' + (err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const clearLogs = async () => {
    setClearing(true);
    try {
      const response = await fetch('http://localhost:9000/clear-logs', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      const data = await response.json();
      if (data.success) {
        setLogs([]);
        setError(null);
      } else {
        setError(data.error || 'Failed to clear logs');
      }
    } catch (err) {
      setError('Error clearing logs: ' + (err as Error).message);
    } finally {
      setClearing(false);
    }
  };

  useEffect(() => {
    fetchLogs();
    const interval = setInterval(fetchLogs, 3000);
    return () => clearInterval(interval);
  }, []);

  const getLogIcon = (level: LogEntry['level']) => {
    switch (level) {
      case 'info':
        return <Activity className="w-4 h-4 text-blue-400" />;
      case 'success':
        return <CheckCircle className="w-4 h-4 text-green-400" />;
      case 'warning':
        return <AlertCircle className="w-4 h-4 text-yellow-400" />;
      case 'error':
        return <XCircle className="w-4 h-4 text-red-400" />;
      default:
        return <Activity className="w-4 h-4 text-slate-500" />;
    }
  };

  const getLogTextColor = (level: LogEntry['level']) => {
    switch (level) {
      case 'info':
        return 'text-blue-300';
      case 'success':
        return 'text-green-300';
      case 'warning':
        return 'text-yellow-300';
      case 'error':
        return 'text-red-300';
      default:
        return 'text-slate-600';
    }
  };

  return (
    <div className="h-full overflow-y-auto scroll-container p-8">
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-slate-800 mb-3">System Logs</h1>
            <p className="text-lg text-slate-600">Real-time activity and execution logs</p>
          </div>
          <div className="flex items-center space-x-3">
            <button
              onClick={fetchLogs}
              disabled={loading}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors disabled:opacity-50"
              title="Refresh logs"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
              <span>Refresh</span>
            </button>
            <button
              onClick={clearLogs}
              disabled={clearing || logs.length === 0}
              className="flex items-center space-x-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg transition-colors disabled:opacity-50"
              title="Clear all logs"
            >
              <Trash2 className="w-4 h-4" />
              <span>{clearing ? 'Clearing...' : 'Clear Logs'}</span>
            </button>
          </div>
        </div>
      </div>



      <div className="w-full">
        <div className="bg-white rounded-lg border border-slate-200 p-8 w-full">
          <h2 className="text-2xl font-bold text-slate-800 mb-6 text-center">Backend Logs</h2>
          
          {loading ? (
            <div className="text-center text-slate-500 py-16">
              <Activity className="w-20 h-20 mx-auto mb-6 opacity-50" />
              <p className="text-2xl">Loading logs...</p>
            </div>
          ) : error ? (
            <div className="text-center text-red-500 py-16">
              <XCircle className="w-20 h-20 mx-auto mb-6 opacity-50" />
              <p className="text-2xl">{error}</p>
            </div>
          ) : logs.length === 0 ? (
            <div className="text-center text-slate-500 py-16">
              <Activity className="w-20 h-20 mx-auto mb-6 opacity-50" />
              <p className="text-2xl">No logs yet</p>
              <p className="text-lg">System activities will appear here</p>
            </div>
          ) : (
            <div className="space-y-3 max-h-[70vh] overflow-y-auto w-full">
              {logs.map((log, idx) => (
                <motion.div
                  key={log.id}
                  initial={{ opacity: 0, y: 30 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.4, delay: idx * 0.08 }}
                  className="bg-slate-50 rounded-lg p-4 border border-slate-200 shadow-md"
                >
                  <div className="flex items-center space-x-4 mb-2">
                    {getLogIcon(log.level)}
                    <span className="text-sm text-slate-500">{log.timestamp}</span>
                  </div>
                  <p className="text-base font-bold text-black">{log.message}</p>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
