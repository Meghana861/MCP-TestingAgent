import React, { createContext, useContext, useReducer, useEffect, ReactNode } from 'react';
import { TestCase, LogEntry, Agent, ExecutionProgress, TestingMode, UserStory } from '../types';

interface AppState {
  testingMode: TestingMode | null;
  testCases: TestCase[];
  userStories: UserStory[];
  logs: LogEntry[];
  agents: Agent[];
  progress: ExecutionProgress;
  isExecuting: boolean;
  currentStage: string;
  executionId: string | null;
  showUserStories: boolean;
  qaDetailedReport: string | null;
  businessSummaryReport: string | null;
  websiteAnalysis: any | null;
  websiteUrl: string | null;
}

type AppAction =
  | { type: 'SET_TESTING_MODE'; payload: TestingMode }
  | { type: 'SET_TEST_CASES'; payload: TestCase[] }
  | { type: 'SET_USER_STORIES'; payload: UserStory[] }
  | { type: 'ADD_LOG'; payload: LogEntry }
  | { type: 'CLEAR_LOGS' }
  | { type: 'UPDATE_AGENT'; payload: Agent }
  | { type: 'SET_PROGRESS'; payload: ExecutionProgress }
  | { type: 'SET_EXECUTING'; payload: boolean }
  | { type: 'SET_STAGE'; payload: string }
  | { type: 'SET_EXECUTION_ID'; payload: string }
  | { type: 'RESET_STATE' }
  | { type: 'UPDATE_TEST_CASE'; payload: TestCase }
  | { type: 'SET_SHOW_USER_STORIES'; payload: boolean }
  | { type: 'SET_QA_DETAILED_REPORT'; payload: string | null }
  | { type: 'SET_BUSINESS_SUMMARY_REPORT'; payload: string | null }
  | { type: 'SET_WEBSITE_ANALYSIS'; payload: any | null }
  | { type: 'SET_WEBSITE_URL'; payload: string | null };

const initialState: AppState = {
  testingMode: null,
  testCases: [],
  userStories: [],
  logs: [],
  agents: [
    { id: 'analyzer', name: 'Analyzer', status: 'idle', description: 'Analyzes input and requirements' },
    { id: 'generator', name: 'Generator', status: 'idle', description: 'Generates comprehensive test cases' },
    { id: 'executor', name: 'Executor', status: 'idle', description: 'Executes test cases automatically' },
    { id: 'validator', name: 'Validator', status: 'idle', description: 'Validates results and generates reports' },
  ],
  progress: { current: 0, total: 0, percentage: 0, stage: 'Idle' },
  isExecuting: false,
  currentStage: 'Idle - Waiting for input',
  executionId: null,
  showUserStories: false,
  qaDetailedReport: null,
  businessSummaryReport: null,
  websiteAnalysis: null,
  websiteUrl: null,
};

function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case 'SET_TESTING_MODE':
      return { ...state, testingMode: action.payload };
    
    case 'SET_TEST_CASES':
      console.log('🔄 [AppContext] SET_TEST_CASES called with:', action.payload.length, 'test cases');
      console.log('🔄 [AppContext] New test case titles:', action.payload.map(tc => tc.title));
      return { ...state, testCases: action.payload };
    
    case 'SET_USER_STORIES':
      return { ...state, userStories: action.payload };
    
    case 'SET_SHOW_USER_STORIES':
      return { ...state, showUserStories: action.payload };
    
    case 'ADD_LOG':
      return { ...state, logs: [...state.logs, action.payload] };
    
    case 'CLEAR_LOGS':
      return { ...state, logs: [] };
    
    case 'UPDATE_AGENT':
      return {
        ...state,
        agents: state.agents.map(agent =>
          agent.id === action.payload.id ? action.payload : agent
        ),
      };
    
    case 'SET_PROGRESS':
      return { ...state, progress: action.payload };
    
    case 'SET_EXECUTING':
      return { ...state, isExecuting: action.payload };
    
    case 'SET_STAGE':
      return { ...state, currentStage: action.payload };
    
    case 'SET_EXECUTION_ID':
      return { ...state, executionId: action.payload };
    
    case 'UPDATE_TEST_CASE':
      console.log('🔄 [Reducer] UPDATE_TEST_CASE called with:', action.payload);
      console.log('🔄 [Reducer] Looking for test case ID:', action.payload.id);
      console.log('🔄 [Reducer] Current test cases:', state.testCases.map(tc => ({ id: tc.id, status: tc.status })));
      
      const updatedTestCases = state.testCases.map(tc => {
        if (tc.id === action.payload.id) {
          console.log('🔄 [Reducer] Found matching test case, updating:', tc.id, 'from', tc.status, 'to', action.payload.status);
          return action.payload;
        }
        return tc;
      });
      
      console.log('🔄 [Reducer] Updated test cases:', updatedTestCases.map(tc => ({ id: tc.id, status: tc.status })));
      
      return {
        ...state,
        testCases: updatedTestCases,
      };
    
    case 'SET_QA_DETAILED_REPORT':
      return { ...state, qaDetailedReport: action.payload };
    
    case 'SET_BUSINESS_SUMMARY_REPORT':
      return { ...state, businessSummaryReport: action.payload };
    
    case 'SET_WEBSITE_ANALYSIS':
      return { ...state, websiteAnalysis: action.payload };
    
    case 'SET_WEBSITE_URL':
      return { ...state, websiteUrl: action.payload };
    
    case 'RESET_STATE':
      return {
        ...initialState,
        // Ensure agents are reset to idle
        agents: initialState.agents.map(agent => ({ ...agent, status: 'idle' })),
        // Clear all execution data
        testCases: [],
        userStories: [],
        logs: [],
        executionId: null,
        isExecuting: false,
        currentStage: 'Idle - Waiting for input',
        progress: { current: 0, total: 0, percentage: 0, stage: 'Idle' },
        testingMode: null,
        showUserStories: false,
        qaDetailedReport: null,
        businessSummaryReport: null,
        websiteAnalysis: null,
        websiteUrl: null,
      };
    
    default:
      return state;
  }
}

interface AppContextType {
  state: AppState;
  dispatch: React.Dispatch<AppAction>;
  addLog: (message: string, level?: LogEntry['level'], agent?: string) => void;
  resetExecution: () => void;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export function AppProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(appReducer, initialState);

  const addLog = (message: string, level: LogEntry['level'] = 'info', agent?: string) => {
    const log: LogEntry = {
      id: Date.now().toString(),
      timestamp: new Date().toLocaleTimeString(),
      level,
      message,
      agent,
    };
    dispatch({ type: 'ADD_LOG', payload: log });
  };

  const resetExecution = () => {
    dispatch({ type: 'RESET_STATE' });
    // Clear logs after reset (this will be the only log)
    dispatch({ type: 'CLEAR_LOGS' });
    addLog('System reset - Ready for new execution', 'info');
  };

  useEffect(() => {
    // Enable Socket.IO connection
    import('../services/websocket').then(({ websocketService }) => {
      console.log('Initializing Socket.IO connection');
      
  websocketService.connect('http://localhost:9000')
        .then(() => {
          console.log('Socket.IO connected successfully');
          addLog('Connected to Testing Agent server', 'success', 'System');
          
          // Set up event listeners
          websocketService.onLog((log: LogEntry) => {
            console.log('🔔 [Frontend] Received log:', log);
            dispatch({ type: 'ADD_LOG', payload: log });
          });

          websocketService.onProgress((progress: ExecutionProgress) => {
            console.log('📊 [Frontend] Received progress:', progress);
            dispatch({ type: 'SET_PROGRESS', payload: progress });
          });

          websocketService.onAgentStatus((agent: Agent) => {
            console.log('🤖 [Frontend] Received agent status:', agent);
            dispatch({ type: 'UPDATE_AGENT', payload: agent });
          });

          websocketService.onTestResult((data: { testCase: TestCase; executionId: string }) => {
            console.log('✅ [Frontend] Received test result:', data);
            console.log('✅ [Frontend] Test case ID:', data?.testCase?.id);
            console.log('✅ [Frontend] Test case status:', data?.testCase?.status);
            console.log('✅ [Frontend] Current test cases count:', state.testCases.length);
            
            if (data?.testCase) {
              dispatch({ type: 'UPDATE_TEST_CASE', payload: data.testCase });
              console.log('✅ [Frontend] Dispatched UPDATE_TEST_CASE for:', data.testCase.id);
            } else {
              console.warn('⚠️ [Frontend] Received test result without testCase:', data);
            }
          });
        })
        .catch(error => {
          console.error('Failed to connect Socket.IO:', error);
          addLog('Failed to connect to server - some features may not work', 'warning', 'System');
        });

      // Cleanup on unmount
      return () => {
        console.log('Disconnecting Socket.IO');
        websocketService.disconnect();
      };
    }).catch(error => {
      console.error('Failed to initialize Socket.IO:', error);
      addLog('Failed to connect to server - some features may not work', 'warning', 'System');
    });
    
    // Initialize with a basic log
    addLog('Testing Agent initialized - Connecting to server...', 'info', 'System');
  }, []);

  return (
    <AppContext.Provider value={{ state, dispatch, addLog, resetExecution }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const context = useContext(AppContext);
  if (context === undefined) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
}
