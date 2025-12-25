import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  BarChart3,
  FileBarChart,
  Download,
  X,
  Bug,
  FileText,
  Image,
  Play,
  CheckCircle,
  XCircle,
  AlertTriangle,
  Eye,
  FileDown,
  Database,
  Activity,
  Zap,
  Video
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiService, type EnhancedExecutionReport, type PDFReportResponse } from '../services/api';
import type { Report, ReportSummary, LiveReport } from '../types';
import DynamicLiveReportViewer from './DynamicLiveReportViewer';

export function ReportsTab() {
  const { state, addLog } = useApp();
  const [allReports, setAllReports] = useState<any[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [liveReports, setLiveReports] = useState<LiveReport[]>([]);
  const [selectedReport, setSelectedReport] = useState<ReportSummary | null>(null);
  const [selectedLiveReport, setSelectedLiveReport] = useState<LiveReport | null>(null);
  const [enhancedReport, setEnhancedReport] = useState<EnhancedExecutionReport | null>(null);
  const [loadingReports, setLoadingReports] = useState(false);
  const [loadingLiveReports, setLoadingLiveReports] = useState(false);
  const [loadingEnhanced, setLoadingEnhanced] = useState(false);
  const [generatingPDF, setGeneratingPDF] = useState(false);
  const [selectedScreenshot, setSelectedScreenshot] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'summary' | 'detailed' | 'analytics'>('summary');
  const [activeReportType, setActiveReportType] = useState<'unified' | 'regular' | 'live'>('unified');
  const [reportStats, setReportStats] = useState({ total: 0, regular: 0, live: 0 });

  const downloadReport = async (format: 'pdf' | 'csv', executionId?: string) => {
    try {
      const execId = executionId || state.executionId;
      if (!execId) {
        addLog('No execution ID available for report download', 'error');
        return;
      }
      
      const response = await fetch(`http://localhost:9000/download-report/${execId}?format=${format}`);
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = `test-report-${execId}.${format}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        addLog(`Report downloaded successfully as ${format.toUpperCase()}`, 'success');
      } else {
        addLog('Failed to download report', 'error');
      }
    } catch (error) {
      addLog('Error downloading report: ' + (error as Error).message, 'error');
    }
  };

  const loadEnhancedReport = async (executionId: string) => {
    setLoadingEnhanced(true);
    try {
      addLog(`Loading enhanced report for execution: ${executionId}`, 'info');
      const enhancedData = await apiService.getEnhancedExecutionReport(executionId);
      setEnhancedReport(enhancedData);
      addLog(`Enhanced report loaded with ${enhancedData.summary.totalTests} test cases`, 'success');
    } catch (error) {
      addLog('Error loading enhanced report: ' + (error as Error).message, 'error');
      setEnhancedReport(null);
    } finally {
      setLoadingEnhanced(false);
    }
  };

  const generateComprehensivePDF = async (executionId: string, reportType: string = 'comprehensive') => {
    setGeneratingPDF(true);
    try {
      addLog('Generating comprehensive PDF report with evidence and business summary...', 'info');
      const pdfResponse: PDFReportResponse = await apiService.generateComprehensivePDFReport(executionId, reportType);
      
      if (pdfResponse.success) {
        addLog(`PDF report generated: ${pdfResponse.filename}`, 'success');
        
        // Automatically download the PDF
        const blob = await apiService.downloadComprehensivePDFReport(executionId);
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.style.display = 'none';
        a.href = url;
        a.download = pdfResponse.filename;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        
        addLog(`PDF downloaded: ${pdfResponse.reportData.totalTests} test cases, ${pdfResponse.reportData.testCasesWithScreenshots} with evidence`, 'success');
      }
    } catch (error) {
      addLog('Error generating comprehensive PDF: ' + (error as Error).message, 'error');
    } finally {
      setGeneratingPDF(false);
    }
  };

  const downloadRawData = async (executionId: string) => {
    try {
      addLog('Downloading raw execution data...', 'info');
      const blob = await apiService.downloadRawExecutionData(executionId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `raw-execution-data-${executionId}.json`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      addLog('Raw data downloaded successfully', 'success');
    } catch (error) {
      addLog('Error downloading raw data: ' + (error as Error).message, 'error');
    }
  };

  const loadAllTestReports = async () => {
    setLoadingReports(true);
    try {
      const response = await apiService.getAllTestReports();
      if (response.success) {
        setAllReports(response.reports);
        
        // Separate regular and live reports
        const regularReports = response.reports.filter((r: any) => r.reportType === 'comprehensive');
        const liveReports = response.reports.filter((r: any) => r.reportType === 'live_dynamic');
        
        setReports(regularReports);
        setLiveReports(liveReports);
        setReportStats({
          total: response.totalReports,
          regular: response.regularReports,
          live: response.liveReports
        });
        addLog(`Loaded ${response.totalReports} total reports (${response.regularReports} regular, ${response.liveReports} live dynamic)`, 'info');
      } else {
        addLog('Failed to load all test reports', 'error');
      }
    } catch (error) {
      addLog('Error loading all test reports: ' + (error as Error).message, 'error');
      console.error('Error loading all test reports:', error);
    } finally {
      setLoadingReports(false);
    }
  };

  const loadReports = async () => {
    setLoadingReports(true);
    try {
      const response = await apiService.getReports();
      setReports(response.reports);
      addLog(`Loaded ${response.reports.length} reports`, 'info');
    } catch (error) {
      addLog('Error loading reports: ' + (error as Error).message, 'error');
      console.error('Error loading reports:', error);
    } finally {
      setLoadingReports(false);
    }
  };

  const loadLiveReports = async () => {
    setLoadingLiveReports(true);
    try {
      const response = await apiService.getLiveReports();
      if (response.success) {
        setLiveReports(response.reports);
        addLog(`Loaded ${response.totalReports} live dynamic reports`, 'info');
      } else {
        addLog('Failed to load live reports', 'error');
      }
    } catch (error) {
      addLog('Error loading live reports: ' + (error as Error).message, 'error');
      console.error('Error loading live reports:', error);
    } finally {
      setLoadingLiveReports(false);
    }
  };

  const loadReportSummary = async (executionId: string) => {
    try {
      addLog(`Loading report summary for execution ${executionId.substring(0, 8)}...`, 'info');
      const summary = await apiService.getReportSummary(executionId);
      setSelectedReport(summary);
      addLog('Report summary loaded successfully', 'success');
    } catch (error) {
      addLog('Error loading report summary: ' + (error as Error).message, 'error');
      console.error('Error loading report summary:', error);
    }
  };

  // Load reports when component mounts or tab changes
  useEffect(() => {
    if (activeReportType === 'unified') {
      loadAllTestReports();
    } else if (activeReportType === 'regular') {
      loadReports();
    } else if (activeReportType === 'live') {
      loadLiveReports();
    }
  }, [activeReportType]);

  return (
    <div className="h-full overflow-y-auto scroll-container p-6">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-900 mb-2">Test Reports</h1>
            <p className="text-slate-700 font-medium">All test case reports - regular execution and dynamic live reports</p>
          </div>
          <div className="flex space-x-2">
            <button
              onClick={() => {
                if (activeReportType === 'unified') {
                  loadAllTestReports();
                } else if (activeReportType === 'regular') {
                  loadReports();
                } else {
                  loadLiveReports();
                }
              }}
              disabled={loadingReports || loadingLiveReports}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white font-semibold rounded-lg text-sm transition-colors"
            >
              {(loadingReports || loadingLiveReports) ? 'Loading...' : 'Refresh'}
            </button>
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="mb-6">
        <nav className="flex space-x-8">
          <button
            onClick={() => setActiveReportType('unified')}
            className={`py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
              activeReportType === 'unified'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-slate-600 hover:text-slate-800'
            }`}
          >
            <div className="flex items-center space-x-2">
              <Database className="w-4 h-4" />
              <span>All Test Reports ({reportStats.total})</span>
            </div>
          </button>
          <button
            onClick={() => setActiveReportType('regular')}
            className={`py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
              activeReportType === 'regular'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-slate-600 hover:text-slate-800'
            }`}
          >
            <div className="flex items-center space-x-2">
              <FileBarChart className="w-4 h-4" />
              <span>Regular Reports ({reportStats.regular})</span>
            </div>
          </button>
          <button
            onClick={() => setActiveReportType('live')}
            className={`py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
              activeReportType === 'live'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-slate-600 hover:text-slate-800'
            }`}
          >
            <div className="flex items-center space-x-2">
              <Activity className="w-4 h-4" />
              <span>Live Dynamic Reports ({reportStats.live})</span>
            </div>
          </button>
        </nav>
      </div>

      {/* Unified All Test Reports */}
      {activeReportType === 'unified' && (
        <>
          {allReports.length > 0 ? (
            <div className="space-y-4">
              {/* Unified Reports Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
                {allReports.map((report) => (
                  <motion.div
                    key={report.executionId || report.reportId}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className={`bg-white rounded-lg p-4 border-2 transition-all duration-300 hover:shadow-lg ${
                      report.reportType === 'live_dynamic'
                        ? 'border-green-200 hover:border-green-400 bg-gradient-to-br from-green-50 to-white'
                        : 'border-blue-200 hover:border-blue-400 bg-gradient-to-br from-blue-50 to-white'
                    }`}
                  >
                    {/* Report Type Badge */}
                    <div className="flex items-center justify-between mb-3">
                      <div className={`px-2 py-1 rounded-full text-xs font-semibold ${
                        report.reportType === 'live_dynamic'
                          ? 'bg-green-100 text-green-800 border border-green-200'
                          : 'bg-blue-100 text-blue-800 border border-blue-200'
                      }`}>
                        {report.reportType === 'live_dynamic' ? (
                          <div className="flex items-center space-x-1">
                            <Zap className="w-3 h-3" />
                            <span>Live Dynamic</span>
                          </div>
                        ) : (
                          <div className="flex items-center space-x-1">
                            <FileBarChart className="w-3 h-3" />
                            <span>Regular</span>
                          </div>
                        )}
                      </div>
                      <div className="text-xs text-slate-600 font-medium">
                        {new Date(report.createdAt).toLocaleDateString()}
                      </div>
                    </div>

                    {/* Report Title */}
                    <h3 className="text-lg font-bold text-slate-900 mb-2 truncate">
                      {report.testName}
                    </h3>

                    {/* Status and Summary */}
                    <div className="space-y-2 mb-4">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium text-slate-700">Status:</span>
                        <span className={`px-2 py-1 rounded text-xs font-semibold ${
                          report.status === 'completed' || report.status === 'success'
                            ? 'bg-green-100 text-green-800'
                            : report.status === 'partial' || report.status === 'warning'
                            ? 'bg-yellow-100 text-yellow-800'
                            : 'bg-red-100 text-red-800'
                        }`}>
                          {report.status}
                        </span>
                      </div>

                      {/* Test Summary */}
                      <div className="text-sm text-slate-600">
                        {report.reportType === 'live_dynamic' ? (
                          <div className="grid grid-cols-2 gap-2">
                            <div>Steps: <span className="font-semibold text-slate-800">{report.summary.totalSteps || 0}</span></div>
                            <div>Passed: <span className="font-semibold text-green-600">{report.summary.passed || 0}</span></div>
                            <div>Failed: <span className="font-semibold text-red-600">{report.summary.failed || 0}</span></div>
                            <div>Healed: <span className="font-semibold text-blue-600">{report.summary.healed || 0}</span></div>
                          </div>
                        ) : (
                          <div className="grid grid-cols-2 gap-2">
                            <div>Tests: <span className="font-semibold text-slate-800">{report.summary.totalTests || 0}</span></div>
                            <div>Passed: <span className="font-semibold text-green-600">{report.summary.passed || 0}</span></div>
                            <div>Failed: <span className="font-semibold text-red-600">{report.summary.failed || 0}</span></div>
                            <div>Live Reports: <span className="font-semibold text-blue-600">{report.liveReportsCount || 0}</span></div>
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Action Buttons */}
                    <div className="flex items-center justify-between">
                      <button
                        onClick={() => {
                          if (report.reportType === 'live_dynamic') {
                            // Handle live report viewing
                            console.log('View live dynamic report:', report);
                            addLog(`Viewing live dynamic report: ${report.testName}`, 'info');
                          } else {
                            loadReportSummary(report.executionId);
                          }
                        }}
                        className="text-sm text-blue-600 hover:text-blue-800 flex items-center space-x-1 transition-colors font-medium"
                      >
                        <Eye className="w-4 h-4" />
                        <span>View Details</span>
                      </button>
                      
                      <div className="flex space-x-1">
                        {report.reportType !== 'live_dynamic' && (
                          <>
                            <button
                              onClick={() => downloadReport('pdf', report.executionId)}
                              className="text-xs bg-red-600 hover:bg-red-700 text-white px-2 py-1 rounded transition-colors font-semibold"
                              title="Download PDF"
                            >
                              PDF
                            </button>
                            <button
                              onClick={() => downloadReport('csv', report.executionId)}
                              className="text-xs bg-green-600 hover:bg-green-700 text-white px-2 py-1 rounded transition-colors font-semibold"
                              title="Download CSV"
                            >
                              CSV
                            </button>
                          </>
                        )}
                        {report.reportType === 'live_dynamic' && report.evidence?.hasScreenshots && (
                          <button
                            className="text-xs bg-purple-600 hover:bg-purple-700 text-white px-2 py-1 rounded transition-colors font-semibold"
                            title={`${report.evidence.screenshotsCount} Screenshots`}
                          >
                            📸 {report.evidence.screenshotsCount}
                          </button>
                        )}
                      </div>
                    </div>

                    {/* Execution Time */}
                    <div className="mt-3 pt-3 border-t border-slate-200">
                      <div className="text-xs text-slate-500">
                        <div>Execution ID: <span className="font-mono">{(report.executionId || report.reportId).substring(0, 8)}...</span></div>
                        <div className="mt-1">
                          Time: {new Date(report.createdAt).toLocaleTimeString()}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </div>
          ) : (
            <div className="text-center text-slate-500 py-12">
              <Database className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p className="text-lg font-semibold">No test reports available</p>
              <p className="text-sm">Execute tests to generate reports</p>
              {loadingReports && (
                <div className="mt-4 flex items-center justify-center space-x-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                  <span className="text-sm">Loading reports...</span>
                </div>
              )}
            </div>
          )}
        </>
      )}

      {/* Regular Reports */}
      {activeReportType === 'regular' && (
        <>
          {reports.length > 0 ? (
        <div className="space-y-4">
          {/* Reports Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
            {reports.map((report) => (
              <motion.div
                key={report.executionId}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-white rounded-lg p-4 border border-slate-200 hover:border-gray-600 transition-colors"
              >
                <div className="flex items-center justify-between mb-3">
                  <div className="text-sm font-medium text-slate-800">
                    {new Date(report.createdAt).toLocaleDateString()}
                  </div>
                  <div className="text-xs text-gray-400">
                    {new Date(report.createdAt).toLocaleTimeString()}
                  </div>
                </div>
                
                <div className="text-xs text-gray-400 mb-3">
                  <div>ID: {report.executionId.substring(0, 8)}...</div>
                  <div className="mt-1">
                    Created: {new Date(report.createdAt).toLocaleString()}
                  </div>
                </div>
                
                <div className="flex items-center justify-between">
                  <button
                    onClick={() => loadReportSummary(report.executionId)}
                    className="text-sm text-blue-400 hover:text-blue-300 flex items-center space-x-1 transition-colors"
                  >
                    <BarChart3 className="w-4 h-4" />
                    <span>View Summary</span>
                  </button>
                  
                  <div className="flex space-x-1">
                    <button
                      onClick={() => downloadReport('pdf', report.executionId)}
                      className="text-xs bg-red-600 hover:bg-red-700 text-slate-800 px-2 py-1 rounded transition-colors"
                      title="Download PDF"
                    >
                      PDF
                    </button>
                    <button
                      onClick={() => downloadReport('csv', report.executionId)}
                      className="text-xs bg-green-600 hover:bg-green-700 text-slate-800 px-2 py-1 rounded transition-colors"
                      title="Download CSV"
                    >
                      CSV
                    </button>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      ) : (
        <div className="text-center text-gray-500 py-12">
          <FileBarChart className="w-16 h-16 mx-auto mb-4 opacity-50" />
          <p className="text-lg">No reports available</p>
          <p className="text-sm">Execute tests to generate reports</p>
          {loadingReports && (
            <div className="mt-4 flex items-center justify-center space-x-2">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-400"></div>
              <span className="text-sm text-blue-400">Loading reports...</span>
            </div>
          )}
        </div>
      )}
        </>
      )}

      {/* Live Dynamic Reports */}
      {activeReportType === 'live' && (
        <>
          {liveReports.length > 0 ? (
            <div className="space-y-4">
              {/* Live Reports Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
                {liveReports.map((report) => (
                  <motion.div
                    key={report.executionId}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="bg-white rounded-lg p-4 border border-slate-200 hover:border-gray-600 transition-colors"
                  >
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center space-x-2">
                        <Activity className="w-4 h-4 text-blue-400" />
                        <div className="text-sm font-medium text-slate-800">
                          {report.testName}
                        </div>
                      </div>
                      <div className="flex items-center space-x-1">
                        {report.status === 'passed' && <CheckCircle className="w-4 h-4 text-green-400" />}
                        {report.status === 'passed_with_healing' && <Activity className="w-4 h-4 text-blue-400" />}
                        {report.status === 'failed' && <XCircle className="w-4 h-4 text-red-400" />}
                        <span className={`text-xs font-medium ${
                          report.status === 'passed' ? 'text-green-400' :
                          report.status === 'passed_with_healing' ? 'text-blue-400' :
                          'text-red-400'
                        }`}>
                          {report.status.replace('_', ' ').toUpperCase()}
                        </span>
                      </div>
                    </div>
                    
                    <div className="text-xs text-gray-400 mb-3">
                      <div>ID: {report.executionId.substring(0, 8)}...</div>
                      <div className="mt-1">
                        Duration: {report.performance.totalExecutionTime.toFixed(2)}s
                      </div>
                      <div className="flex items-center justify-between mt-2">
                        <span>Steps: {report.summary.totalSteps}</span>
                        <span>Success: {report.summary.successRate}</span>
                      </div>
                      {report.selfHealing.stepsCount > 0 && (
                        <div className="flex items-center mt-1 text-blue-400">
                          <Zap className="w-3 h-3 mr-1" />
                          <span>Self-Healing Applied ({report.selfHealing.stepsCount})</span>
                        </div>
                      )}
                    </div>
                    
                    <div className="flex items-center justify-between">
                      <button
                        onClick={() => setSelectedLiveReport(report)}
                        className="text-sm text-blue-400 hover:text-blue-300 flex items-center space-x-1 transition-colors"
                      >
                        <Eye className="w-4 h-4" />
                        <span>View Details</span>
                      </button>
                      
                      <div className="flex space-x-1">
                        {report.evidence.hasVideo && (
                          <button
                            className="text-xs bg-purple-600 hover:bg-purple-700 text-slate-800 px-2 py-1 rounded transition-colors flex items-center space-x-1"
                            title="Has Video"
                          >
                            <Video className="w-3 h-3" />
                            <span>Video</span>
                          </button>
                        )}
                        {report.evidence.hasScreenshots && (
                          <button
                            className="text-xs bg-orange-600 hover:bg-orange-700 text-slate-800 px-2 py-1 rounded transition-colors flex items-center space-x-1"
                            title={`${report.evidence.screenshotsCount} Screenshots`}
                          >
                            <Image className="w-3 h-3" />
                            <span>{report.evidence.screenshotsCount}</span>
                          </button>
                        )}
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </div>
          ) : (
            <div className="text-center text-gray-500 py-12">
              <Activity className="w-16 h-16 mx-auto mb-4 opacity-50" />
              <p className="text-lg">No live reports available</p>
              <p className="text-sm">Execute dynamic tests to generate live reports</p>
              {loadingLiveReports && (
                <div className="mt-4 flex items-center justify-center space-x-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-400"></div>
                  <span className="text-sm text-blue-400">Loading live reports...</span>
                </div>
              )}
            </div>
          )}
        </>
      )}

      {/* Live Report Detail Modal */}
      {selectedLiveReport && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-white rounded-lg max-w-7xl w-full mx-4 max-h-[95vh] overflow-hidden border border-slate-200"
          >
            <div className="flex items-center justify-between p-6 border-b border-slate-200 bg-slate-50">
              <div>
                <h3 className="text-2xl font-bold text-slate-800">{selectedLiveReport.testName}</h3>
                <p className="text-slate-600 mt-1">Live Dynamic Test Report with Evidence & Analysis</p>
              </div>
              <div className="flex items-center space-x-3">
                {/* PDF Download Button */}
                <button
                  onClick={() => generateComprehensivePDF(selectedLiveReport.executionId, 'live_dynamic')}
                  disabled={generatingPDF}
                  className="flex items-center space-x-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50"
                >
                  {generatingPDF ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      <span>Generating...</span>
                    </>
                  ) : (
                    <>
                      <FileDown className="w-4 h-4" />
                      <span>Download PDF</span>
                    </>
                  )}
                </button>
                <button
                  onClick={() => setSelectedLiveReport(null)}
                  className="text-gray-400 hover:text-slate-800 transition-colors"
                >
                  <X className="w-6 h-6" />
                </button>
              </div>
            </div>
            
            <div className="max-h-[calc(95vh-100px)] overflow-y-auto">
              <div className="p-6 space-y-8">
                
                {/* Status Overview */}
                <div className="bg-slate-50 rounded-lg p-6">
                  <div className="flex items-center justify-between mb-4">
                    <h4 className="text-xl font-bold text-slate-800">Test Execution Overview</h4>
                    <div className={`px-3 py-1 rounded-full text-sm font-semibold ${
                      selectedLiveReport.status === 'passed' ? 'bg-green-100 text-green-800' :
                      selectedLiveReport.status === 'passed_with_healing' ? 'bg-blue-100 text-blue-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {selectedLiveReport.status.replace('_', ' ').toUpperCase()}
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                    <div className="text-center">
                      <div className="text-3xl font-bold text-slate-800 mb-2">{selectedLiveReport.summary.totalSteps}</div>
                      <div className="text-sm text-slate-600">Total Steps</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-green-600 mb-2">{selectedLiveReport.summary.passed}</div>
                      <div className="text-sm text-slate-600">Passed</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-blue-600 mb-2">{selectedLiveReport.summary.healed}</div>
                      <div className="text-sm text-slate-600">Self-Healed</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-purple-600 mb-2">{selectedLiveReport.summary.successRate}</div>
                      <div className="text-sm text-slate-600">Success Rate</div>
                    </div>
                  </div>
                </div>

                {/* Business Summary */}
                {selectedLiveReport.businessSummary && (
                  <div className="bg-blue-50 rounded-lg p-6">
                    <h4 className="text-xl font-bold text-slate-800 mb-4 flex items-center">
                      <BarChart3 className="w-5 h-5 mr-2 text-blue-600" />
                      Business Impact Summary
                    </h4>
                    <div className="space-y-4">
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-2">Test Result</h5>
                          <p className="text-slate-700">{selectedLiveReport.businessSummary.test_result}</p>
                        </div>
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-2">Self-Healing Applied</h5>
                          <p className="text-slate-700">{selectedLiveReport.businessSummary.self_healing}</p>
                        </div>
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-2">What Was Tested</h5>
                          <p className="text-slate-700">{selectedLiveReport.businessSummary.what_tested}</p>
                        </div>
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-2">Performance Snapshot</h5>
                          <p className="text-slate-700">{selectedLiveReport.businessSummary.performance_snapshot}</p>
                        </div>
                      </div>
                      <div className="bg-white rounded-lg p-4">
                        <h5 className="font-semibold text-slate-800 mb-2">Business Impact</h5>
                        <p className="text-slate-700">{selectedLiveReport.businessSummary.business_impact}</p>
                      </div>
                    </div>
                  </div>
                )}

                {/* QA Detailed Report */}
                {selectedLiveReport.qaDetailedReport && (
                  <div className="bg-green-50 rounded-lg p-6">
                    <h4 className="text-xl font-bold text-slate-800 mb-4 flex items-center">
                      <Bug className="w-5 h-5 mr-2 text-green-600" />
                      QA Detailed Analysis
                    </h4>
                    <div className="space-y-4">
                      <div className="bg-white rounded-lg p-4">
                        <h5 className="font-semibold text-slate-800 mb-2">Test Title</h5>
                        <p className="text-slate-700">{selectedLiveReport.qaDetailedReport.test_title}</p>
                      </div>
                      
                      {selectedLiveReport.qaDetailedReport.steps && selectedLiveReport.qaDetailedReport.steps.length > 0 && (
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-3">Test Steps Executed</h5>
                          <div className="space-y-2">
                            {selectedLiveReport.qaDetailedReport.steps.map((step, index) => (
                              <div key={index} className="flex items-start space-x-3 p-2 bg-slate-50 rounded">
                                <div className="w-6 h-6 bg-blue-100 text-blue-800 rounded-full flex items-center justify-center text-xs font-semibold">
                                  {index + 1}
                                </div>
                                <div className="flex-1">
                                  <p className="text-slate-700">{step.description || step}</p>
                                  {step.status && (
                                    <span className={`inline-block mt-1 px-2 py-1 text-xs rounded-full ${
                                      step.status === 'passed' ? 'bg-green-100 text-green-800' :
                                      step.status === 'healed' ? 'bg-blue-100 text-blue-800' :
                                      'bg-red-100 text-red-800'
                                    }`}>
                                      {step.status.toUpperCase()}
                                    </span>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* Evidence Section - Screenshots and Videos */}
                {selectedLiveReport.evidence && (selectedLiveReport.evidence.hasScreenshots || selectedLiveReport.evidence.hasVideo) && (
                  <div className="bg-purple-50 rounded-lg p-6">
                    <h4 className="text-xl font-bold text-slate-800 mb-4 flex items-center">
                      <Image className="w-5 h-5 mr-2 text-purple-600" />
                      Test Evidence & Media
                    </h4>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      {/* Screenshots */}
                      {selectedLiveReport.evidence.hasScreenshots && (
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-3 flex items-center">
                            <Image className="w-4 h-4 mr-2" />
                            Screenshots ({selectedLiveReport.evidence.screenshotsCount})
                          </h5>
                          <div className="space-y-3">
                            {/* Mock screenshot thumbnails - in real implementation, these would come from backend */}
                            {Array.from({ length: Math.min(selectedLiveReport.evidence.screenshotsCount, 3) }).map((_, index) => (
                              <div key={index} className="bg-slate-100 rounded-lg p-3 border-2 border-dashed border-slate-300">
                                <div className="flex items-center justify-between">
                                  <span className="text-sm text-slate-600">Screenshot {index + 1}</span>
                                  <button
                                    onClick={() => setSelectedScreenshot(`screenshot-${index + 1}`)}
                                    className="text-xs bg-purple-600 hover:bg-purple-700 text-white px-2 py-1 rounded transition-colors"
                                  >
                                    View
                                  </button>
                                </div>
                                <div className="text-xs text-slate-500 mt-1">
                                  Step {index + 1} - {new Date().toLocaleTimeString()}
                                </div>
                              </div>
                            ))}
                            {selectedLiveReport.evidence.screenshotsCount > 3 && (
                              <div className="text-center text-sm text-slate-600">
                                +{selectedLiveReport.evidence.screenshotsCount - 3} more screenshots
                              </div>
                            )}
                          </div>
                        </div>
                      )}

                      {/* Video */}
                      {selectedLiveReport.evidence.hasVideo && (
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-3 flex items-center">
                            <Video className="w-4 h-4 mr-2" />
                            Test Execution Video
                          </h5>
                          <div className="bg-slate-100 rounded-lg p-4 border-2 border-dashed border-slate-300">
                            <div className="text-center">
                              <Video className="w-12 h-12 mx-auto text-slate-400 mb-3" />
                              <p className="text-sm text-slate-600 mb-3">Full test execution recording</p>
                              <button className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center space-x-2 mx-auto">
                                <Play className="w-4 h-4" />
                                <span>Play Video</span>
                              </button>
                              {selectedLiveReport.evidence.videoPath && (
                                <p className="text-xs text-slate-500 mt-2">
                                  Path: {selectedLiveReport.evidence.videoPath}
                                </p>
                              )}
                            </div>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* Self-Healing Analysis */}
                {selectedLiveReport.selfHealingAnalysis && (
                  <div className="bg-yellow-50 rounded-lg p-6">
                    <h4 className="text-xl font-bold text-slate-800 mb-4 flex items-center">
                      <Zap className="w-5 h-5 mr-2 text-yellow-600" />
                      Self-Healing Analysis
                    </h4>
                    <div className="space-y-4">
                      <div className="bg-white rounded-lg p-4">
                        <h5 className="font-semibold text-slate-800 mb-2">Healing Status</h5>
                        <p className="text-slate-700">{selectedLiveReport.selfHealingAnalysis.healing_status}</p>
                      </div>
                      
                      {selectedLiveReport.selfHealingAnalysis.healing_steps && selectedLiveReport.selfHealingAnalysis.healing_steps.length > 0 && (
                        <div className="bg-white rounded-lg p-4">
                          <h5 className="font-semibold text-slate-800 mb-3">Healing Steps Applied</h5>
                          <div className="space-y-2">
                            {selectedLiveReport.selfHealingAnalysis.healing_steps.map((step, index) => (
                              <div key={index} className="flex items-start space-x-3 p-2 bg-yellow-50 rounded">
                                <Zap className="w-4 h-4 text-yellow-600 mt-1" />
                                <p className="text-slate-700">{step.description || step}</p>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* Performance Metrics */}
                <div className="bg-slate-50 rounded-lg p-6">
                  <h4 className="text-xl font-bold text-slate-800 mb-4 flex items-center">
                    <Activity className="w-5 h-5 mr-2 text-slate-600" />
                    Performance Metrics
                  </h4>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="bg-white rounded-lg p-4 text-center">
                      <div className="text-2xl font-bold text-slate-800 mb-2">
                        {selectedLiveReport.performance.totalExecutionTime.toFixed(2)}s
                      </div>
                      <div className="text-sm text-slate-600">Total Execution Time</div>
                    </div>
                    <div className="bg-white rounded-lg p-4 text-center">
                      <div className="text-2xl font-bold text-slate-800 mb-2">
                        {selectedLiveReport.performance.averageStepTime.toFixed(2)}s
                      </div>
                      <div className="text-sm text-slate-600">Average Step Time</div>
                    </div>
                    <div className="bg-white rounded-lg p-4 text-center">
                      <div className="text-2xl font-bold text-slate-800 mb-2">
                        {(selectedLiveReport.performance.healingSuccessRate * 100).toFixed(1)}%
                      </div>
                      <div className="text-sm text-slate-600">Healing Success Rate</div>
                    </div>
                  </div>
                </div>

                {/* Live Console Logs */}
                {selectedLiveReport.liveConsoleLogs && selectedLiveReport.liveConsoleLogs.length > 0 && (
                  <div className="bg-slate-800 rounded-lg p-6">
                    <h4 className="text-xl font-bold text-white mb-4 flex items-center">
                      <Database className="w-5 h-5 mr-2" />
                      Live Console Logs
                    </h4>
                    <div className="bg-black rounded-lg p-4 max-h-64 overflow-y-auto">
                      <div className="space-y-1">
                        {selectedLiveReport.liveConsoleLogs.map((log, index) => (
                          <div key={index} className="text-sm font-mono">
                            <span className="text-green-400">{log.timestamp}</span>
                            <span className="text-yellow-400 ml-2">[{log.level}]</span>
                            <span className="text-white ml-2">{log.message}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        </div>
      )}

      {/* Screenshot Modal */}
      {selectedScreenshot && (
        <div className="fixed inset-0 bg-black bg-opacity-80 flex items-center justify-center z-50">
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="relative max-w-5xl max-h-[90vh] w-full mx-4"
          >
            <button
              onClick={() => setSelectedScreenshot(null)}
              className="absolute top-4 right-4 z-10 bg-black bg-opacity-50 text-white p-2 rounded-full hover:bg-opacity-70 transition-colors"
            >
              <X className="w-6 h-6" />
            </button>
            <div className="bg-white rounded-lg overflow-hidden">
              <div className="p-4 border-b bg-slate-50">
                <h3 className="text-lg font-semibold text-slate-800">Test Evidence Screenshot</h3>
                <p className="text-sm text-slate-600">{selectedScreenshot}</p>
              </div>
              <div className="p-4 bg-slate-100 flex items-center justify-center min-h-[400px]">
                {/* Placeholder for screenshot - in real implementation, this would load actual screenshot */}
                <div className="bg-white border-2 border-dashed border-slate-300 rounded-lg p-8 text-center">
                  <Image className="w-16 h-16 mx-auto text-slate-400 mb-4" />
                  <p className="text-slate-600 mb-2">Screenshot: {selectedScreenshot}</p>
                  <p className="text-sm text-slate-500">
                    In production, this would display the actual test screenshot
                  </p>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      )}

      {/* Report Summary Modal */}
      {selectedReport && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto scroll-container border border-slate-200"
          >
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold text-slate-800">Report Summary</h3>
              <button
                onClick={() => setSelectedReport(null)}
                className="text-gray-400 hover:text-slate-800 transition-colors"
              >
                <X className="w-6 h-6" />
              </button>
            </div>
            
            <div className="space-y-6">
              {/* Overview Section */}
              <div className="bg-slate-100 rounded-lg p-4">
                <h4 className="text-lg font-medium text-slate-800 mb-4">Overview</h4>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-slate-800 mb-1">
                      {selectedReport.summary.totalTests}
                    </div>
                    <div className="text-sm text-gray-400">Total Tests</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-green-400 mb-1">
                      {selectedReport.summary.passedTests}
                    </div>
                    <div className="text-sm text-gray-400">Passed</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-red-400 mb-1">
                      {selectedReport.summary.failedTests}
                    </div>
                    <div className="text-sm text-gray-400">Failed</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-purple-400 mb-1">
                      {selectedReport.summary.successRate}%
                    </div>
                    <div className="text-sm text-gray-400">Success Rate</div>
                  </div>
                </div>
              </div>
              
              {/* Failure Analysis */}
              {selectedReport.failureDetails.length > 0 && (
                <div className="bg-slate-100 rounded-lg p-4">
                  <h4 className="text-lg font-medium text-slate-800 mb-4 flex items-center">
                    <Bug className="w-5 h-5 mr-2 text-red-400" />
                    Failure Analysis
                  </h4>
                  <div className="space-y-3 max-h-60 overflow-y-auto scroll-container">
                    {selectedReport.failureDetails.map((failure, index) => (
                      <div key={index} className="bg-red-900/20 border border-red-700/50 rounded-lg p-3">
                        <div className="font-medium text-red-300 mb-2">{failure.title}</div>
                        <div className="space-y-1 text-sm">
                          <div>
                            <span className="font-medium text-red-200">Type:</span>
                            <span className="ml-2 text-red-400">{failure.category}</span>
                          </div>
                          <div>
                            <span className="font-medium text-red-200">Reason:</span>
                            <div className="text-red-400 mt-1">{failure.reason}</div>
                          </div>
                          {failure.reason && (
                            <div className="mt-2 p-2 bg-blue-900/30 border border-blue-700/50 rounded">
                              <span className="font-medium text-blue-200">Details:</span>
                              <div className="text-blue-300 text-xs mt-1">{failure.reason}</div>
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Action Buttons */}
              <div className="flex space-x-3 pt-4 border-t border-gray-600">
                <button
                  onClick={() => setSelectedReport(null)}
                  className="flex-1 px-4 py-2 bg-gray-600 hover:bg-slate-100 text-slate-800 rounded-lg transition-colors"
                >
                  Close
                </button>
                <button
                  onClick={() => downloadReport('pdf', selectedReport.executionId)}
                  className="flex items-center space-x-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-slate-800 rounded-lg transition-colors"
                >
                  <Download className="w-4 h-4" />
                  <span>PDF</span>
                </button>
                <button
                  onClick={() => downloadReport('csv', selectedReport.executionId)}
                  className="flex items-center space-x-2 px-4 py-2 bg-green-600 hover:bg-green-700 text-slate-800 rounded-lg transition-colors"
                >
                  <Download className="w-4 h-4" />
                  <span>CSV</span>
                </button>
              </div>
            </div>
          </motion.div>
        </div>
      )}
    </div>
  );
}
