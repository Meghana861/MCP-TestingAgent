import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Code,
  Download,
  Play,
  FileText,
  Calendar,
  Package,
  ChevronDown,
  ChevronRight,
  Copy,
  Eye,
  DownloadCloud
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiService } from '../services/api';

interface TestScript {
  test_case_id: string;
  title: string;
  script_path: string;
  category: string;
  content?: string;
  size?: number;
  created?: string;
}

interface ExecutionEvidence {
  videos: Array<{
    filename: string;
    path: string;
    size: number;
    created: string;
  }>;
  screenshots: Array<{
    filename: string;
    path: string;
    size: number;
    created: string;
  }>;
  scripts: Array<{
    filename: string;
    path: string;
    size: number;
    created: string;
  }>;
  has_evidence: boolean;
}

export function TestScriptsTab() {
  const { state, addLog } = useApp();
  const [scripts, setScripts] = useState<TestScript[]>([]);
  const [evidence, setEvidence] = useState<ExecutionEvidence | null>(null);
  const [loading, setLoading] = useState(false);
  const [expandedScript, setExpandedScript] = useState<string | null>(null);
  const [expandedSection, setExpandedSection] = useState<string | null>('scripts');

  useEffect(() => {
    if (state.executionId) {
      loadTestScripts();
      loadExecutionEvidence();
    }
  }, [state.executionId]);

  const loadTestScripts = async () => {
    if (!state.executionId) return;
    
    try {
      setLoading(true);
      const response = await fetch(`http://localhost:9000/test-scripts/${state.executionId}`);
      const data = await response.json();
      
      if (data.success) {
        setScripts(data.scripts || []);
        addLog(`Loaded ${data.scripts?.length || 0} test scripts`, 'success');
      } else {
        addLog('Failed to load test scripts', 'error');
      }
    } catch (error) {
      addLog(`Error loading test scripts: ${(error as Error).message}`, 'error');
    } finally {
      setLoading(false);
    }
  };

  const loadExecutionEvidence = async () => {
    if (!state.executionId) return;
    
    try {
      const response = await fetch(`http://localhost:9000/execution-evidence/${state.executionId}`);
      const data = await response.json();
      
      if (data.success) {
        setEvidence(data.evidence);
        addLog(`Loaded evidence: ${data.evidence.videos?.length || 0} videos, ${data.evidence.screenshots?.length || 0} screenshots`, 'success');
      }
    } catch (error) {
      addLog(`Error loading execution evidence: ${(error as Error).message}`, 'error');
    }
  };

  const downloadScript = async (script: TestScript) => {
    try {
      const filename = script.script_path.split(/[\\/]/).pop() || 'script.py';
      const response = await fetch(`http://localhost:9000/download-evidence/${state.executionId}/scripts/${filename}`);
      
      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        
        addLog(`Downloaded script: ${filename}`, 'success');
      } else {
        addLog('Failed to download script', 'error');
      }
    } catch (error) {
      addLog(`Error downloading script: ${(error as Error).message}`, 'error');
    }
  };

  const downloadAllScripts = async () => {
    try {
      const response = await fetch(`http://localhost:9000/download-all-scripts/${state.executionId}`);
      
      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `test_scripts_${state.executionId}.zip`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        
        addLog('Downloaded all scripts as ZIP', 'success');
      } else {
        addLog('Failed to download scripts archive', 'error');
      }
    } catch (error) {
      addLog(`Error downloading scripts archive: ${(error as Error).message}`, 'error');
    }
  };

  const downloadVideo = async (video: any) => {
    try {
      const response = await fetch(`http://localhost:9000/download-evidence/${state.executionId}/videos/${video.filename}`);
      
      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = video.filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        
        addLog(`Downloaded video: ${video.filename}`, 'success');
      } else {
        addLog('Failed to download video', 'error');
      }
    } catch (error) {
      addLog(`Error downloading video: ${(error as Error).message}`, 'error');
    }
  };

  const downloadScreenshot = async (screenshot: any) => {
    try {
      const response = await fetch(`http://localhost:9000/download-evidence/${state.executionId}/screenshots/${screenshot.filename}`);
      
      if (response.ok) {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = screenshot.filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        
        addLog(`Downloaded screenshot: ${screenshot.filename}`, 'success');
      } else {
        addLog('Failed to download screenshot', 'error');
      }
    } catch (error) {
      addLog(`Error downloading screenshot: ${(error as Error).message}`, 'error');
    }
  };

  const copyToClipboard = async (content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      addLog('Script content copied to clipboard', 'success');
    } catch (error) {
      addLog('Failed to copy to clipboard', 'error');
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  if (!state.executionId) {
    return (
      <div className="h-full flex items-center justify-center text-center text-gray-500 p-6">
        <div>
          <Code className="w-16 h-16 mx-auto mb-4 opacity-50" />
          <p className="text-lg">No test execution available</p>
          <p className="text-sm">Execute tests to generate scripts and evidence</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto scroll-container p-6">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-800 mb-2">Test Scripts & Evidence</h1>
            <p className="text-gray-400">Generated test scripts, videos, and screenshots from test execution</p>
          </div>
          {scripts.length > 0 && (
            <button
              onClick={downloadAllScripts}
              className="flex items-center space-x-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white rounded-lg font-medium transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-105"
            >
              <Package className="w-5 h-5" />
              <span>Download All Scripts</span>
            </button>
          )}
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-12">
          <div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
          <span className="ml-3 text-gray-600">Loading scripts and evidence...</span>
        </div>
      ) : (
        <div className="space-y-6">
          {/* Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-blue-600">{scripts.length}</div>
              <div className="text-sm text-gray-400">Test Scripts</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-purple-600">{evidence?.videos?.length || 0}</div>
              <div className="text-sm text-gray-400">Videos</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-green-600">{evidence?.screenshots?.length || 0}</div>
              <div className="text-sm text-gray-400">Screenshots</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-orange-600">
                {(evidence?.videos?.length || 0) + (evidence?.screenshots?.length || 0) + scripts.length}
              </div>
              <div className="text-sm text-gray-400">Total Files</div>
            </div>
          </div>

          {/* Test Scripts Section */}
          <div className="bg-white rounded-lg border border-slate-200">
            <button
              onClick={() => setExpandedSection(expandedSection === 'scripts' ? null : 'scripts')}
              className="w-full p-4 flex items-center justify-between text-left hover:bg-slate-50 transition-colors border-b"
            >
              <div className="flex items-center gap-3">
                <Code className="w-6 h-6 text-blue-600" />
                <h3 className="text-xl font-semibold text-slate-800">Generated Test Scripts ({scripts.length})</h3>
              </div>
              {expandedSection === 'scripts' ? (
                <ChevronDown className="w-5 h-5 text-slate-600" />
              ) : (
                <ChevronRight className="w-5 h-5 text-slate-600" />
              )}
            </button>
            
            <AnimatePresence>
              {expandedSection === 'scripts' && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  className="overflow-hidden"
                >
                  <div className="p-4 space-y-3">
                    {scripts.length === 0 ? (
                      <p className="text-gray-500 text-center py-8">No test scripts generated yet</p>
                    ) : (
                      scripts.map((script, index) => (
                        <div key={index} className="border border-slate-300 rounded-lg overflow-hidden">
                          <button
                            onClick={() => setExpandedScript(
                              expandedScript === script.test_case_id ? null : script.test_case_id
                            )}
                            className="w-full p-4 flex items-center justify-between text-left hover:bg-slate-50 transition-colors"
                          >
                            <div className="flex items-center space-x-3">
                              <FileText className="w-5 h-5 text-blue-600" />
                              <div>
                                <h4 className="font-medium text-slate-800">{script.title}</h4>
                                <p className="text-sm text-gray-500">
                                  Category: {script.category} • 
                                  {script.size && ` Size: ${formatFileSize(script.size)} • `}
                                  {script.created && ` Created: ${new Date(script.created).toLocaleString()}`}
                                </p>
                              </div>
                            </div>
                            <div className="flex items-center space-x-2">
                              <button
                                onClick={(e) => {
                                  e.stopPropagation();
                                  downloadScript(script);
                                }}
                                className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                                title="Download Script"
                              >
                                <Download className="w-4 h-4" />
                              </button>
                              {expandedScript === script.test_case_id ? (
                                <ChevronDown className="w-5 h-5 text-slate-600" />
                              ) : (
                                <ChevronRight className="w-5 h-5 text-slate-600" />
                              )}
                            </div>
                          </button>
                          
                          <AnimatePresence>
                            {expandedScript === script.test_case_id && (
                              <motion.div
                                initial={{ height: 0, opacity: 0 }}
                                animate={{ height: 'auto', opacity: 1 }}
                                exit={{ height: 0, opacity: 0 }}
                                className="border-t border-slate-200 bg-slate-50"
                              >
                                <div className="p-4">
                                  <div className="flex items-center justify-between mb-3">
                                    <h5 className="font-medium text-slate-800">Script Content</h5>
                                    <button
                                      onClick={() => script.content && copyToClipboard(script.content)}
                                      className="flex items-center space-x-1 px-3 py-1 text-sm text-blue-600 hover:bg-blue-50 rounded transition-colors"
                                    >
                                      <Copy className="w-4 h-4" />
                                      <span>Copy</span>
                                    </button>
                                  </div>
                                  <pre className="bg-slate-900 text-slate-100 p-4 rounded-lg overflow-x-auto text-sm max-h-96 overflow-y-auto">
                                    <code>{script.content || '# Loading script content...'}</code>
                                  </pre>
                                </div>
                              </motion.div>
                            )}
                          </AnimatePresence>
                        </div>
                      ))
                    )}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Videos Section */}
          {evidence?.videos && evidence.videos.length > 0 && (
            <div className="bg-white rounded-lg border border-slate-200">
              <button
                onClick={() => setExpandedSection(expandedSection === 'videos' ? null : 'videos')}
                className="w-full p-4 flex items-center justify-between text-left hover:bg-slate-50 transition-colors border-b"
              >
                <div className="flex items-center gap-3">
                  <Play className="w-6 h-6 text-purple-600" />
                  <h3 className="text-xl font-semibold text-slate-800">Test Execution Videos ({evidence.videos.length})</h3>
                </div>
                {expandedSection === 'videos' ? (
                  <ChevronDown className="w-5 h-5 text-slate-600" />
                ) : (
                  <ChevronRight className="w-5 h-5 text-slate-600" />
                )}
              </button>
              
              <AnimatePresence>
                {expandedSection === 'videos' && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="p-4 space-y-4">
                      {evidence.videos.map((video, index) => (
                        <div key={index} className="border border-slate-300 rounded-lg p-4">
                          <div className="flex items-center justify-between mb-3">
                            <div>
                              <h4 className="font-medium text-slate-800">{video.filename}</h4>
                              <p className="text-sm text-gray-500">
                                Size: {formatFileSize(video.size)} • Created: {new Date(video.created).toLocaleString()}
                              </p>
                            </div>
                            <div className="flex items-center space-x-2">
                              <button
                                onClick={() => downloadVideo(video)}
                                className="flex items-center space-x-1 px-3 py-2 text-purple-600 hover:bg-purple-50 rounded-lg transition-colors"
                              >
                                <DownloadCloud className="w-4 h-4" />
                                <span>Download</span>
                              </button>
                            </div>
                          </div>
                          <video
                            controls
                            className="w-full max-h-96 rounded-lg"
                            src={`http://localhost:9000/video-stream/${state.executionId}/${video.filename}`}
                          >
                            Your browser does not support the video tag.
                          </video>
                        </div>
                      ))}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          )}

          {/* Screenshots Section */}
          {evidence?.screenshots && evidence.screenshots.length > 0 && (
            <div className="bg-white rounded-lg border border-slate-200">
              <button
                onClick={() => setExpandedSection(expandedSection === 'screenshots' ? null : 'screenshots')}
                className="w-full p-4 flex items-center justify-between text-left hover:bg-slate-50 transition-colors border-b"
              >
                <div className="flex items-center gap-3">
                  <Eye className="w-6 h-6 text-green-600" />
                  <h3 className="text-xl font-semibold text-slate-800">Test Screenshots ({evidence.screenshots.length})</h3>
                </div>
                {expandedSection === 'screenshots' ? (
                  <ChevronDown className="w-5 h-5 text-slate-600" />
                ) : (
                  <ChevronRight className="w-5 h-5 text-slate-600" />
                )}
              </button>
              
              <AnimatePresence>
                {expandedSection === 'screenshots' && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                      {evidence.screenshots.map((screenshot, index) => (
                        <div key={index} className="border border-slate-300 rounded-lg overflow-hidden">
                          <img
                            src={`http://localhost:9000/download-evidence/${state.executionId}/screenshots/${screenshot.filename}`}
                            alt={screenshot.filename}
                            className="w-full h-48 object-cover cursor-pointer hover:opacity-80 transition-opacity"
                            onClick={() => downloadScreenshot(screenshot)}
                            title="Click to download"
                          />
                          <div className="p-3">
                            <h4 className="font-medium text-slate-800 truncate">{screenshot.filename}</h4>
                            <p className="text-sm text-gray-500">
                              {formatFileSize(screenshot.size)} • {new Date(screenshot.created).toLocaleString()}
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          )}

          {scripts.length === 0 && (!evidence || (!evidence.videos?.length && !evidence.screenshots?.length)) && (
            <div className="text-center text-gray-500 py-12">
              <Code className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p className="text-lg">No test scripts or evidence available</p>
              <p className="text-sm">Execute tests to generate scripts, videos, and screenshots</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
