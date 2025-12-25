import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Wrench, 
  Play, 
  Camera, 
  Video, 
  FileText, 
  Globe, 
  CheckCircle, 
  X, 
  AlertTriangle,
  Clock,
  Download,
  Eye,
  Zap
} from 'lucide-react';

interface AdvancedHealingInterfaceProps {
  onExecuteHealing: (url: string, testType: string) => void;
  healingResults?: any;
  isLoading?: boolean;
}

export const AdvancedHealingInterface: React.FC<AdvancedHealingInterfaceProps> = ({
  onExecuteHealing,
  healingResults,
  isLoading = false
}) => {
  const [healingUrl, setHealingUrl] = useState('https://httpbin.org');
  const [testType, setTestType] = useState('comprehensive');

  const popularTestSites = [
    { url: 'https://httpbin.org', name: 'HTTPBin API Testing', type: 'API Testing Site' },
    { url: 'https://jsonplaceholder.typicode.com', name: 'JSON Placeholder', type: 'REST API Service' },
    { url: 'https://reqres.in', name: 'ReqRes API', type: 'API Documentation' },
    { url: 'https://httpstat.us', name: 'HTTP Status Codes', type: 'HTTP Testing' },
    { url: 'https://mockapi.io', name: 'MockAPI', type: 'Mock API Service' }
  ];

  const handleExecuteHealing = () => {
    onExecuteHealing(healingUrl, testType);
  };

  const renderHealingResults = () => {
    if (!healingResults) return null;

    const { healingReport, liveValidation } = healingResults;

    return (
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="mt-6 space-y-4"
      >
        {/* Status Banner */}
        <div className={`p-4 rounded-lg border ${
          liveValidation?.final_result?.includes('Healed') ? 'border-green-600/30 bg-green-900/10' :
          liveValidation?.final_result?.includes('Passed') ? 'border-blue-600/30 bg-blue-900/10' :
          'border-red-600/30 bg-red-900/10'
        }`}>
          <div className="flex items-center space-x-3">
            {liveValidation?.final_result?.includes('Healed') && <CheckCircle className="w-6 h-6 text-green-400" />}
            {liveValidation?.final_result?.includes('Passed') && <CheckCircle className="w-6 h-6 text-blue-400" />}
            {liveValidation?.final_result?.includes('Failed') && <X className="w-6 h-6 text-red-400" />}
            <div>
              <h3 className="font-semibold text-white text-lg">
                {liveValidation?.validation_status === 'PROOF_OF_DYNAMIC_CAPABILITIES' ? 
                  '🎉 Dynamic Self-Healing Capabilities Proven!' : 
                  'Live Healing Test Results'
                }
              </h3>
              <p className="text-gray-300">
                Final Status: <span className="font-medium">{liveValidation?.final_result}</span>
              </p>
            </div>
          </div>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-gray-800/50 border border-gray-600/30 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-blue-400">
              {liveValidation?.validation_metrics?.dynamic_elements_found || 0}
            </div>
            <div className="text-sm text-gray-400">Healing Attempts</div>
          </div>
          
          <div className="bg-gray-800/50 border border-gray-600/30 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-green-400">
              {liveValidation?.validation_metrics?.healing_success_rate?.toFixed(1) || 0}%
            </div>
            <div className="text-sm text-gray-400">Success Rate</div>
          </div>
          
          <div className="bg-gray-800/50 border border-gray-600/30 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-purple-400">
              {liveValidation?.validation_metrics?.adaptation_strategies_used || 0}
            </div>
            <div className="text-sm text-gray-400">Strategies Used</div>
          </div>
          
          <div className="bg-gray-800/50 border border-gray-600/30 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-yellow-400">
              {liveValidation?.validation_metrics?.live_evidence_captured?.screenshots || 0}
            </div>
            <div className="text-sm text-gray-400">Screenshots</div>
          </div>
        </div>

        {/* Evidence Summary */}
        {liveValidation?.validation_metrics?.live_evidence_captured && (
          <div className="bg-gray-800/50 border border-gray-600/30 rounded-lg p-4">
            <h4 className="font-semibold text-white mb-3 flex items-center">
              <Camera className="w-5 h-5 mr-2 text-blue-400" />
              Live Evidence Captured
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="flex items-center space-x-2">
                <Camera className="w-4 h-4 text-green-400" />
                <span className="text-sm text-gray-300">
                  Screenshots: {liveValidation.validation_metrics.live_evidence_captured.screenshots}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <Video className="w-4 h-4 text-green-400" />
                <span className="text-sm text-gray-300">
                  Video: {liveValidation.validation_metrics.live_evidence_captured.video_recording ? 'Captured' : 'None'}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <FileText className="w-4 h-4 text-green-400" />
                <span className="text-sm text-gray-300">
                  Metrics: {liveValidation.validation_metrics.live_evidence_captured.performance_metrics ? 'Available' : 'None'}
                </span>
              </div>
            </div>
          </div>
        )}

        {/* Healing Summary */}
        {liveValidation?.healing_summary && (
          <div className="bg-gray-800/50 border border-gray-600/30 rounded-lg p-4">
            <h4 className="font-semibold text-white mb-3">Healing Analysis Summary</h4>
            <pre className="text-sm text-gray-300 whitespace-pre-wrap font-mono bg-gray-900/50 p-3 rounded">
              {liveValidation.healing_summary}
            </pre>
          </div>
        )}

        {/* Report Links */}
        {liveValidation?.evidence_paths && (
          <div className="bg-gray-800/50 border border-gray-600/30 rounded-lg p-4">
            <h4 className="font-semibold text-white mb-3 flex items-center">
              <FileText className="w-5 h-5 mr-2 text-blue-400" />
              Generated Reports
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              <button className="flex items-center space-x-2 p-2 bg-blue-600/20 border border-blue-400/30 rounded hover:bg-blue-600/30 transition-colors">
                <Eye className="w-4 h-4 text-blue-400" />
                <span className="text-sm text-blue-300">View HTML Report</span>
              </button>
              <button className="flex items-center space-x-2 p-2 bg-purple-600/20 border border-purple-400/30 rounded hover:bg-purple-600/30 transition-colors">
                <Camera className="w-4 h-4 text-purple-400" />
                <span className="text-sm text-purple-300">Evidence Gallery</span>
              </button>
              <button className="flex items-center space-x-2 p-2 bg-green-600/20 border border-green-400/30 rounded hover:bg-green-600/30 transition-colors">
                <Download className="w-4 h-4 text-green-400" />
                <span className="text-sm text-green-300">Download JSON</span>
              </button>
            </div>
          </div>
        )}
      </motion.div>
    );
  };

  return (
    <div className="bg-gray-900/50 border border-gray-600/30 rounded-lg p-6">
      <div className="flex items-center space-x-3 mb-6">
        <div className="flex items-center space-x-2">
          <Wrench className="w-6 h-6 text-blue-400" />
          <h2 className="text-xl font-bold text-white">Advanced Self-Healing Test</h2>
        </div>
        <div className="flex items-center space-x-1 px-3 py-1 bg-blue-900/30 border border-blue-400/30 rounded-full">
          <Zap className="w-4 h-4 text-blue-400" />
          <span className="text-sm font-medium text-blue-300">Live Website Validation</span>
        </div>
      </div>

      <div className="space-y-4">
        {/* URL Input */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Test Website URL
          </label>
          <div className="flex space-x-2">
            <input
              type="url"
              value={healingUrl}
              onChange={(e) => setHealingUrl(e.target.value)}
              placeholder="https://example.com"
              className="flex-1 bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <select
              value={testType}
              onChange={(e) => setTestType(e.target.value)}
              className="bg-gray-800 border border-gray-600 rounded-lg px-3 py-2 text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="comprehensive">Comprehensive</option>
              <option value="login">Login Form</option>
              <option value="search">Search Function</option>
              <option value="form">Form Validation</option>
            </select>
          </div>
        </div>

        {/* Popular Test Sites */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Or choose a popular test site:
          </label>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
            {popularTestSites.map((site) => (
              <button
                key={site.url}
                onClick={() => setHealingUrl(site.url)}
                className={`p-3 border rounded-lg text-left transition-colors ${
                  healingUrl === site.url
                    ? 'border-blue-400/50 bg-blue-900/20'
                    : 'border-gray-600/30 bg-gray-800/30 hover:border-gray-500/50'
                }`}
              >
                <div className="flex items-center space-x-2">
                  <Globe className="w-4 h-4 text-blue-400" />
                  <div className="min-w-0 flex-1">
                    <div className="text-sm font-medium text-white truncate">
                      {site.name}
                    </div>
                    <div className="text-xs text-gray-400">
                      {site.type}
                    </div>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Execute Button */}
        <button
          onClick={handleExecuteHealing}
          disabled={isLoading || !healingUrl}
          className="w-full flex items-center justify-center space-x-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 disabled:from-gray-600 disabled:to-gray-700 text-white font-semibold py-3 px-6 rounded-lg transition-all duration-200 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <>
              <Clock className="w-5 h-5 animate-spin" />
              <span>Executing Live Healing Test...</span>
            </>
          ) : (
            <>
              <Play className="w-5 h-5" />
              <span>Execute Advanced Self-Healing Test</span>
            </>
          )}
        </button>

        {/* Info Box */}
        <div className="bg-blue-900/20 border border-blue-400/30 rounded-lg p-4">
          <div className="flex items-start space-x-3">
            <AlertTriangle className="w-5 h-5 text-blue-400 mt-0.5" />
            <div>
              <h4 className="font-medium text-blue-300 mb-1">What This Test Does:</h4>
              <ul className="text-sm text-blue-200 space-y-1">
                <li>• Dynamically adapts to changed UI elements and finds new locators</li>
                <li>• Captures live screenshots and video evidence of healing attempts</li>
                <li>• Generates comprehensive reports with visual galleries</li>
                <li>• Marks successfully healed steps as "Healed & Passed"</li>
                <li>• Proves dynamic capabilities on real public websites</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* Results */}
      {renderHealingResults()}
    </div>
  );
};
