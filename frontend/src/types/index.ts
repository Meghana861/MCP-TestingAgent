export interface FailureDetails {
  category: string;
  reason: string;
  userFriendlyMessage?: string;
  errorType: string;
  stackTrace?: string;
  screenshot?: string;
  pageState?: string;
  suggestedFix?: string;
  technicalDetails?: string;
  rootCause?: string;
}

export interface TestStepReport {
  step: string;
  status: 'PASS' | 'FAIL' | 'SKIP';
  details: string;
  expected: string;
  actual: string;
  timestamp: string;
  durationMs: number;
  evidence?: Record<string, any>;
  errorMessage?: string;
}

export interface PerformanceMetrics {
  ttfbMs: number;
  domContentLoadedMs: number;
  lcpMs: number;
  pageLoadTimeMs: number;
  responseTimeMs: number;
}

export interface DetailedTestReport {
  testName: string;
  testId: string;
  category: string;
  priority: string;
  url: string;
  endpoint?: string; // Add missing endpoint field
  status?: 'pending' | 'running' | 'passed' | 'failed'; // Add missing status field
  failureDetails?: FailureDetails; // Add missing failureDetails field
  steps: TestStepReport[];
  summary: {
    stepsExecuted: number;
    passed: number;
    failed: number;
    successRate: string;
  };
  performanceMetrics: PerformanceMetrics;
  consoleErrors: string[];
  networkErrors: string[];
  apiResponses: Array<Record<string, any>>;
  finalVerdict: string;
  actualResult?: string; // User-friendly summary for business users
  executionStartTime: string;
  executionEndTime: string;
  totalDurationMs: number;
  qaDetailedReport?: string; // QA detailed report for developers
  selfHealingAttempted?: boolean;
  selfHealingStatus?: 'Not Required' | 'Success' | 'Partial' | 'Failed';
  selfHealingSteps?: string[];
}

export interface DetailedExecutionReport {
  success: boolean;
  executionId: string;
  summary: {
    totalTests: number;
    passed: number;
    failed: number;
    executionTime: number;
    startTime: string;
    endTime: string;
  };
  detailedReports: DetailedTestReport[];
}

export interface TestCase {
  id: string;
  title: string;
  description: string;
  steps: string[];
  expectedResult: string;
  actualResult?: string;
  status: 'pending' | 'running' | 'passed' | 'failed';
  category: 'functional' | 'ui' | 'edge' | 'validation' | 'security' | 'performance';
  priority?: 'High' | 'Medium' | 'Basic' | 'Edge';
  failureDetails?: FailureDetails;
  executionTime?: number;
  endpoints?: string[];
  detailedReport?: DetailedTestReport;
  selfHealingAttempted?: boolean;
  selfHealingStatus?: 'Not Required' | 'Success' | 'Partial' | 'Failed';
  selfHealingSteps?: string[];
}

export interface ReportSummary {
  executionId: string;
  summary: {
    totalTests: number;
    passedTests: number;
    failedTests: number;
    successRate: number;
  };
  categoryStats: Record<string, Record<string, number>>;
  failureDetails: Array<{
    testId: string;
    title: string;
    category: string;
    reason: string;
    testCategory: string;
  }>;
  createdAt: string;
}

export interface Report {
  executionId: string;
  filename: string;
  format: string;
  size: number;
  createdAt: string;
  modifiedAt: string;
}

export interface UserStory {
  id: string;
  title: string;
  description: string;
  asA: string;
  iWant: string;
  soThat: string;
  acceptanceCriteria: string[];
  priority: 'high' | 'medium' | 'low';
  estimatedEffort?: string;
  category: string;
}

export interface LogEntry {
  id: string;
  timestamp: string;
  level: 'info' | 'success' | 'error' | 'warning';
  message: string;
  agent?: string;
}

export interface Agent {
  id: string;
  name: string;
  status: 'idle' | 'busy' | 'active';
  description: string;
}

export interface ExecutionProgress {
  current: number;
  total: number;
  percentage: number;
  stage: string;
}

export interface TestingMode {
  type: 'brd' | 'website';
  file?: File;
  url?: string;
}

export interface WebSocketMessage {
  type: 'log' | 'progress' | 'agent_status' | 'test_result';
  data: any;
}

export interface LiveReport {
  executionId: string;
  testName: string;
  status: 'passed' | 'passed_with_healing' | 'failed' | 'unknown';
  createdAt: string;
  summary: {
    totalSteps: number;
    passed: number;
    failed: number;
    healed: number;
    successRate: string;
  };
  performance: {
    totalExecutionTime: number;
    averageStepTime: number;
    healingSuccessRate: number;
  };
  selfHealing: {
    status: string;
    stepsCount: number;
    evidence: any;
  };
  evidence: {
    hasVideo: boolean;
    hasScreenshots: boolean;
    screenshotsCount: number;
    videoPath: string;
    evidenceFolder: string;
  };
  businessSummary: any;
  qaDetailedReport: any;
  selfHealingAnalysis: any;
  liveConsoleLogs: any[];
  fullReport: any;
}
