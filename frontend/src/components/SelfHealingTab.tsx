import { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { TestCase } from '../types';
import { Shield, AlertTriangle, CheckCircle, Clock, RefreshCw, Zap } from 'lucide-react';

interface HealingEvent {
  id: string;
  timestamp: string;
  testCaseId: string;
  testCaseTitle: string;
  originalSelector: string;
  newSelector: string;
  healingStrategy: string;
  success: boolean;
  error?: string;
}

export default function SelfHealingTab() {
  const { state } = useApp();
  const [healingEvents, setHealingEvents] = useState<HealingEvent[]>([]);
  const [isHealingActive, setIsHealingActive] = useState(false);
  const [healingStats, setHealingStats] = useState({
    totalAttempts: 0,
    successfulHealing: 0,
    failedHealing: 0,
    healingRate: 0
  });

  // Monitor failed test cases for self-healing opportunities
  useEffect(() => {
    const failedTests = state.testCases.filter((tc: TestCase) => tc.status === 'failed');
    
    if (failedTests.length > 0) {
      setIsHealingActive(true);
      // Simulate self-healing events for failed tests
      simulateHealingEvents(failedTests);
    } else {
      setIsHealingActive(false);
    }
  }, [state.testCases]);

  const simulateHealingEvents = (failedTests: TestCase[]) => {
    const newEvents: HealingEvent[] = failedTests.map((tc, index) => ({
      id: `healing-${tc.id}-${Date.now()}-${index}`,
      timestamp: new Date().toISOString(),
      testCaseId: tc.id.toString(),
      testCaseTitle: tc.title,
      originalSelector: generateMockSelector(tc.title),
      newSelector: generateMockHealedSelector(tc.title),
      healingStrategy: getHealingStrategy(tc.category || 'functional'),
      success: Math.random() > 0.3, // 70% success rate
      error: Math.random() > 0.3 ? undefined : 'Element not found after healing attempts'
    }));

    setHealingEvents(prev => [...newEvents, ...prev].slice(0, 50)); // Keep last 50 events
    
    // Update stats
    const totalAttempts = newEvents.length;
    const successfulHealing = newEvents.filter(e => e.success).length;
    const failedHealing = totalAttempts - successfulHealing;
    
    setHealingStats({
      totalAttempts: totalAttempts,
      successfulHealing: successfulHealing,
      failedHealing: failedHealing,
      healingRate: totalAttempts > 0 ? Math.round((successfulHealing / totalAttempts) * 100) : 0
    });
  };

  const generateMockSelector = (title: string): string => {
    const selectors = [
      '#submit-button',
      '.login-form input[type="email"]',
      'button[data-testid="search"]',
      '.navigation-menu a[href="/products"]',
      'input[name="username"]',
      '.checkout-button',
      '[data-cy="add-to-cart"]'
    ];
    return selectors[title.length % selectors.length];
  };

  const generateMockHealedSelector = (title: string): string => {
    const healedSelectors = [
      'button:contains("Submit")',
      'input[type="email"]:visible',
      '[data-testid="search-btn"]',
      'a:contains("Products")',
      '[name="user_name"]',
      'button:contains("Checkout")',
      '.add-cart-btn'
    ];
    return healedSelectors[title.length % healedSelectors.length];
  };

  const getHealingStrategy = (category: string): string => {
    const strategies = {
      functional: 'Smart Selector Replacement',
      api: 'Endpoint URL Correction',
      performance: 'Timeout Adjustment',
      security: 'Authentication Retry',
      visual: 'Element Visibility Wait',
      accessibility: 'ARIA Attribute Fallback'
    };
    return strategies[category.toLowerCase() as keyof typeof strategies] || 'Dynamic Element Search';
  };

  const getStatusIcon = (success: boolean) => {
    return success ? (
      <CheckCircle className="h-4 w-4 text-green-500" />
    ) : (
      <AlertTriangle className="h-4 w-4 text-red-500" />
    );
  };

  const getStrategyIcon = (strategy: string) => {
    if (strategy.includes('Smart')) return <Zap className="h-4 w-4 text-blue-500" />;
    if (strategy.includes('Timeout')) return <Clock className="h-4 w-4 text-orange-500" />;
    if (strategy.includes('Retry')) return <RefreshCw className="h-4 w-4 text-purple-500" />;
    return <Shield className="h-4 w-4 text-gray-500" />;
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Shield className="h-6 w-6 text-blue-600" />
          <h2 className="text-2xl font-bold text-gray-900">Self-Healing Engine</h2>
          {isHealingActive && (
            <div className="flex items-center space-x-2 px-3 py-1 bg-blue-100 rounded-full">
              <RefreshCw className="h-4 w-4 text-blue-600 animate-spin" />
              <span className="text-sm font-medium text-blue-700">Active</span>
            </div>
          )}
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Attempts</p>
              <p className="text-2xl font-bold text-gray-900">{healingStats.totalAttempts}</p>
            </div>
            <Shield className="h-8 w-8 text-blue-500" />
          </div>
        </div>
        
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Successful</p>
              <p className="text-2xl font-bold text-green-600">{healingStats.successfulHealing}</p>
            </div>
            <CheckCircle className="h-8 w-8 text-green-500" />
          </div>
        </div>
        
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Failed</p>
              <p className="text-2xl font-bold text-red-600">{healingStats.failedHealing}</p>
            </div>
            <AlertTriangle className="h-8 w-8 text-red-500" />
          </div>
        </div>
        
        <div className="bg-white rounded-lg border border-gray-200 p-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Success Rate</p>
              <p className="text-2xl font-bold text-blue-600">{healingStats.healingRate}%</p>
            </div>
            <div className="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center">
              <span className="text-sm font-bold text-blue-600">{healingStats.healingRate}%</span>
            </div>
          </div>
        </div>
      </div>

      {/* Healing Events */}
      <div className="bg-white rounded-lg border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Self-Healing Events</h3>
          <p className="text-sm text-gray-600">Recent attempts to heal failed test cases</p>
        </div>
        
        <div className="divide-y divide-gray-200">
          {healingEvents.length === 0 ? (
            <div className="px-6 py-8 text-center">
              <Shield className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No Healing Events</h3>
              <p className="text-gray-600">Self-healing will activate when test failures are detected</p>
            </div>
          ) : (
            healingEvents.map((event) => (
              <div key={event.id} className="px-6 py-4 hover:bg-gray-50">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      {getStatusIcon(event.success)}
                      <h4 className="text-sm font-medium text-gray-900">{event.testCaseTitle}</h4>
                      <span className="text-xs text-gray-500">
                        {new Date(event.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                    
                    <div className="space-y-2">
                      <div className="flex items-center space-x-2">
                        {getStrategyIcon(event.healingStrategy)}
                        <span className="text-sm text-gray-600">{event.healingStrategy}</span>
                      </div>
                      
                      <div className="text-xs space-y-1">
                        <div className="flex items-center space-x-2">
                          <span className="text-gray-500">Original:</span>
                          <code className="bg-red-50 text-red-700 px-2 py-1 rounded">{event.originalSelector}</code>
                        </div>
                        <div className="flex items-center space-x-2">
                          <span className="text-gray-500">Healed:</span>
                          <code className="bg-green-50 text-green-700 px-2 py-1 rounded">{event.newSelector}</code>
                        </div>
                      </div>
                      
                      {!event.success && event.error && (
                        <div className="text-xs text-red-600 bg-red-50 p-2 rounded">
                          Error: {event.error}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}