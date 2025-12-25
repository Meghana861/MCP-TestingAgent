import axios from 'axios';
import { TestCase, UserStory, Report, ReportSummary } from '../types';

const API_BASE_URL = 'http://localhost:9000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface UploadBRDResponse {
  success: boolean;
  userStories?: UserStory[];
  testCases?: TestCase[];
  message: string;
}

export interface AnalyzeWebsiteResponse {
  success: boolean;
  testCases: TestCase[];
  scriptResults?: any;
  message: string;
}

export interface ExecuteTestsResponse {
  success: boolean;
  results: TestCase[];
  executionId: string;
}

export interface GenerateTestCasesResponse {
  success: boolean;
  testCases: TestCase[];
  message: string;
}

export interface EvidenceFile {
  filename: string;
  size: number;
  created_at: string;
  file_type: 'screenshot' | 'log';
  url: string;
}

export interface EvidenceResponse {
  success: boolean;
  session_id: string;
  files: EvidenceFile[];
}

export interface EnhancedExecutionReport {
  success: boolean;
  executionId: string;
  metadata: {
    url: string;
    timestamp: string;
    duration: string;
    browser: string;
    total_test_cases_generated: number;
  };
  summary: {
    totalTests: number;
    passed: number;
    failed: number;
    successRate: number;
    testCasesWithScreenshots: number;
    categoriesCount: number;
    prioritiesCount: number;
  };
  analytics: {
    categoriesBreakdown: Record<string, { total: number; passed: number; failed: number }>;
    prioritiesBreakdown: Record<string, { total: number; passed: number; failed: number }>;
    avgExecutionTime: string;
    criticalIssues: number;
  };
  testCases: Array<{
    id: number;
    title: string;
    description: string;
    category: string;
    priority: string;
    expected_result: string;
    playwright_script: string;
    status: 'passed' | 'failed';
    execution_result: {
      message: string;
      error?: string;
      execution_time: string;
      timestamp: string;
    };
    screenshot?: string;
    video_path?: string;
    logs: any[];
    browser_info: any;
    performance_metrics: any;
  }>;
  failedTests: any[];
  downloadOptions: {
    pdfReportAvailable: boolean;
    pdfGenerateUrl: string;
    rawDataDownload: string;
  };
}

export interface PDFReportResponse {
  success: boolean;
  message: string;
  filename: string;
  downloadUrl: string;
  reportData: {
    totalTests: number;
    testCasesWithScreenshots: number;
    categories: string[];
    fileSize: string;
  };
}

export const apiService = {
  uploadBRD: async (file: File): Promise<UploadBRDResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload-brd', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  analyzeWebsite: async (url: string): Promise<AnalyzeWebsiteResponse> => {
    console.log('[API] Analyzing website:', url);
    const response = await api.post('/analyze-website', { url });
    console.log('[API] Website analysis response:', response.data);
    return response.data;
  },

  analyzeWebsiteComprehensive: async (url: string): Promise<AnalyzeWebsiteResponse> => {
    console.log('[API] Comprehensive website analysis:', url);
    const response = await api.post('/analyze-website-comprehensive', { url });
    console.log('[API] Comprehensive analysis response:', response.data);
    return response.data;
  },

  analyzeWebsiteMaximum: async (url: string): Promise<AnalyzeWebsiteResponse> => {
    console.log('[API] MAXIMUM website analysis:', url);
    const response = await api.post('/analyze-website-maximum', { url });
    console.log('[API] Maximum analysis response:', response.data);
    return response.data;
  },

  // NEW: Amazon-specific analysis
  analyzeAmazonWebsite: async (url: string): Promise<AnalyzeWebsiteResponse> => {
    console.log('[API] AMAZON-SPECIFIC website analysis:', url);
    const response = await api.post('/analyze-amazon-website', { url });
    console.log('[API] Amazon analysis response:', response.data);
    return response.data;
  },

  // NEW: Amazon-specific test execution with healing
  executeAmazonTestsWithHealing: async (testCases: TestCase[], baseUrl?: string): Promise<ExecuteTestsResponse> => {
    console.log('[API] Executing Amazon tests with healing:', testCases.length, 'test cases');
    const response = await api.post('/execute-amazon-tests-with-healing', { 
      testCases, 
      baseUrl: baseUrl || 'https://amazon.com' 
    });
    console.log('[API] Amazon test execution response:', response.data);
    return response.data;
  },

  // NEW: Universal website analysis - works for ANY website
  analyzeAnyWebsite: async (url: string): Promise<AnalyzeWebsiteResponse> => {
    console.log('[API] UNIVERSAL website analysis:', url);
    const response = await api.post('/analyze-any-website', { url });
    console.log('[API] Universal analysis response:', response.data);
    return response.data;
  },

  // NEW: Universal test execution with adaptive healing
  executeUniversalTestsWithHealing: async (testCases: TestCase[], baseUrl: string): Promise<ExecuteTestsResponse> => {
    console.log('[API] Executing universal tests with adaptive healing:', testCases.length, 'test cases');
    const response = await api.post('/execute-universal-tests-with-healing', { 
      testCases, 
      baseUrl 
    });
    console.log('[API] Universal test execution response:', response.data);
    return response.data;
  },

  // NEW: Enhanced comprehensive analysis with API discovery
  analyzeWebsiteEnhanced: async (url: string): Promise<AnalyzeWebsiteResponse> => {
    console.log('[API] ENHANCED comprehensive website analysis with API discovery:', url);
    const response = await api.post('/analyze-website', { url });
    console.log('[API] Enhanced analysis response:', response.data);
    return response.data;
  },

  // NEW: Enhanced test execution with categorized results
  executeEnhancedTests: async (testCases: TestCase[], websiteUrl: string): Promise<ExecuteTestsResponse> => {
    console.log('[API] Executing enhanced tests with categorization:', testCases.length, 'test cases');
    const response = await api.post('/execute-enhanced-tests', { 
      testCases, 
      websiteUrl 
    });
    console.log('[API] Enhanced test execution response:', response.data);
    return response.data;
  },

  executeTests: async (testCases: TestCase[]): Promise<ExecuteTestsResponse> => {
    console.log('[API] Executing tests with', testCases.length, 'test cases');
    const response = await api.post('/execute-testcases', { testCases });
    console.log('[API] Test execution response:', response.data);
    return response.data;
  },

  downloadReport: async (format: 'pdf' | 'csv', executionId: string): Promise<Blob> => {
    const response = await api.get(`/download-report/${executionId}`, {
      params: { format },
      responseType: 'blob',
    });
    return response.data;
  },

  getDetailedExecutionReport: async (executionId: string): Promise<any> => {
    console.log('[API] Fetching detailed execution report for:', executionId);
    const response = await api.get(`/execution-report/${executionId}`);
    console.log('[API] Detailed execution report response:', response.data);
    return response.data;
  },

  downloadDetailedReportJSON: async (executionId: string): Promise<Blob> => {
    const response = await api.get(`/execution-report/${executionId}/json`, {
      responseType: 'blob',
    });
    return response.data;
  },

  generateTestCasesFromUserStories: async (userStories: UserStory[]): Promise<GenerateTestCasesResponse> => {
    console.log('[API] Generating test cases from', userStories.length, 'user stories');
    const response = await api.post('/generate-testcases-from-stories', { userStories });
    console.log('[API] Test case generation response:', response.data);
    return response.data;
  },

  downloadUserStories: async (userStories: UserStory[], format: 'csv' | 'json' = 'csv'): Promise<Blob> => {
    const response = await api.post('/download-user-stories', { 
      userStories, 
      format 
    }, {
      responseType: 'blob',
    });
    return response.data;
  },

  getEvidenceFiles: async (sessionId: string): Promise<EvidenceResponse> => {
    console.log('[API] Fetching evidence files for session:', sessionId);
    const response = await api.get(`/evidence/${sessionId}`);
    console.log('[API] Evidence files response:', response.data);
    return response.data;
  },

  getEvidenceFile: async (sessionId: string, filename: string): Promise<Blob> => {
    console.log('[API] Fetching evidence file:', filename, 'for session:', sessionId);
    const response = await api.get(`/evidence/${sessionId}/${filename}`, {
      responseType: 'blob',
    });
    return response.data;
  },

  getEvidenceFileUrl: (sessionId: string, filename: string): string => {
    return `${API_BASE_URL}/evidence/${sessionId}/${filename}`;
  },

  getReports: async (): Promise<{ reports: Report[] }> => {
    const response = await api.get('/reports');
    return response.data;
  },

  getAllTestReports: async (): Promise<{ success: boolean; reports: any[]; totalReports: number; regularReports: number; liveReports: number }> => {
    console.log('[API] Fetching all test reports (regular + live dynamic)');
    const response = await api.get('/all-test-reports');
    console.log('[API] All test reports response:', response.data);
    return response.data;
  },

  getLiveReports: async (): Promise<{ success: boolean; reports: any[]; totalReports: number }> => {
    console.log('[API] Fetching live reports');
    const response = await api.get('/live-reports');
    console.log('[API] Live reports response:', response.data);
    return response.data;
  },

  getReportSummary: async (executionId: string): Promise<ReportSummary> => {
    const response = await api.get(`/report-summary/${executionId}`);
    return response.data;
  },

  executeDynamicSelfHealing: async (testUrl: string): Promise<any> => {
    console.log('[API] Executing dynamic self-healing test for:', testUrl);
    const response = await api.post('/execute-dynamic-self-healing', { test_url: testUrl });
    console.log('[API] Dynamic self-healing response:', response.data);
    return response.data;
  },

  // Enhanced Reporting APIs
  getEnhancedExecutionReport: async (executionId: string): Promise<EnhancedExecutionReport> => {
    console.log('[API] Fetching enhanced execution report for:', executionId);
    const response = await api.get(`/execution-report-enhanced/${executionId}`);
    console.log('[API] Enhanced execution report response:', response.data);
    return response.data;
  },

  generateComprehensivePDFReport: async (executionId: string, reportType: string = 'comprehensive'): Promise<PDFReportResponse> => {
    console.log('[API] Generating comprehensive PDF report for:', executionId);
    const response = await api.post('/generate-comprehensive-pdf', {
      executionId: executionId,
      reportType: reportType
    });
    console.log('[API] PDF report generation response:', response.data);
    return response.data;
  },

  downloadComprehensivePDFReport: async (executionId: string): Promise<Blob> => {
    console.log('[API] Downloading comprehensive PDF report for:', executionId);
    const response = await api.get(`/download-report/${executionId}?format=pdf`, {
      responseType: 'blob',
    });
    return response.data;
  },

  downloadRawExecutionData: async (executionId: string): Promise<Blob> => {
    console.log('[API] Downloading raw execution data for:', executionId);
    const response = await api.get(`/download-raw-data/${executionId}`, {
      responseType: 'blob',
    });
    return response.data;
  },
};
