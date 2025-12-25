import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Users,
  ChevronDown,
  ChevronRight,
  Download
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiService } from '../services/api';

export function UserStoriesTab() {
  const { state, addLog } = useApp();
  const [expandedStory, setExpandedStory] = useState<string | null>(null);

  const handleDownloadUserStories = async (format: 'csv' | 'json' = 'csv') => {
    if (state.userStories.length === 0) {
      addLog('No user stories available to download', 'error');
      return;
    }

    try {
      addLog(`Downloading user stories as ${format.toUpperCase()}...`, 'info');
      const blob = await apiService.downloadUserStories(state.userStories, format);
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.style.display = 'none';
      a.href = url;
      a.download = `user_stories_${new Date().toISOString().split('T')[0]}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      addLog(`User stories downloaded successfully as ${format.toUpperCase()}`, 'success');
    } catch (error) {
      addLog('Error downloading user stories: ' + (error as Error).message, 'error');
    }
  };

  return (
    <div className="h-full overflow-y-auto scroll-container p-6">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-800 mb-2">User Stories</h1>
            <p className="text-gray-400">Generated user stories from business requirements</p>
          </div>
          {state.userStories.length > 0 && (
            <div className="flex space-x-2">
              <button
                onClick={() => handleDownloadUserStories('csv')}
                className="flex items-center space-x-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-slate-800 rounded-lg transition-colors text-sm"
              >
                <Download className="w-4 h-4" />
                <span>CSV</span>
              </button>
              <button
                onClick={() => handleDownloadUserStories('json')}
                className="flex items-center space-x-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-slate-800 rounded-lg transition-colors text-sm"
              >
                <Download className="w-4 h-4" />
                <span>JSON</span>
              </button>
            </div>
          )}
        </div>
      </div>

      {state.userStories.length === 0 ? (
        <div className="text-center text-gray-500 py-12">
          <Users className="w-16 h-16 mx-auto mb-4 opacity-50" />
          <p className="text-lg">No user stories available</p>
          <p className="text-sm">Upload a BRD document to generate user stories</p>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Summary Card */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-slate-800">{state.userStories.length}</div>
              <div className="text-sm text-gray-400">Total Stories</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-red-400">
                {state.userStories.filter(story => story.priority === 'high').length}
              </div>
              <div className="text-sm text-gray-400">High Priority</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-yellow-400">
                {state.userStories.filter(story => story.priority === 'medium').length}
              </div>
              <div className="text-sm text-gray-400">Medium Priority</div>
            </div>
            <div className="bg-white rounded-lg p-4 text-center border border-slate-200">
              <div className="text-2xl font-bold text-green-400">
                {state.userStories.filter(story => story.priority === 'low').length}
              </div>
              <div className="text-sm text-gray-400">Low Priority</div>
            </div>
          </div>

          {/* User Stories List */}
          <div className="space-y-3">
            {state.userStories.map((story, idx) => (
              <div key={`${story.id}-${idx}`} className="bg-white border border-slate-200 rounded-lg overflow-hidden">
                <button
                  onClick={() => setExpandedStory(
                    expandedStory === story.id ? null : story.id
                  )}
                  className="w-full p-4 flex items-center justify-between text-left hover:bg-slate-100 transition-colors"
                >
                  <div className="flex items-center space-x-3">
                    <span className={`w-3 h-3 rounded-full ${
                      story.priority === 'high' ? 'bg-red-400' :
                      story.priority === 'medium' ? 'bg-yellow-400' :
                      'bg-green-400'
                    }`}></span>
                    <div>
                      <h3 className="text-lg font-semibold text-slate-800">{story.title}</h3>
                      <p className="text-sm text-gray-400">#{idx + 1} • {story.category} • {story.priority} priority</p>
                    </div>
                  </div>
                  {expandedStory === story.id ? (
                    <ChevronDown className="w-5 h-5 text-gray-400" />
                  ) : (
                    <ChevronRight className="w-5 h-5 text-gray-400" />
                  )}
                </button>
                <AnimatePresence>
                  {expandedStory === story.id && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      className="border-t border-slate-200 p-4 space-y-4"
                    >
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                        <div className="space-y-2">
                          <h4 className="font-medium text-blue-300">As a:</h4>
                          <p className="text-sm text-slate-600">{story.asA}</p>
                        </div>
                        <div className="space-y-2">
                          <h4 className="font-medium text-green-300">I want:</h4>
                          <p className="text-sm text-slate-600">{story.iWant}</p>
                        </div>
                        <div className="space-y-2">
                          <h4 className="font-medium text-yellow-300">So that:</h4>
                          <p className="text-sm text-slate-600">{story.soThat}</p>
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        <h4 className="font-medium text-purple-300">Acceptance Criteria:</h4>
                        <ul className="list-disc list-inside space-y-1 text-sm text-slate-600 ml-4">
                          {story.acceptanceCriteria.map((criteria, idx) => (
                            <li key={idx}>{criteria}</li>
                          ))}
                        </ul>
                      </div>
                      
                      {story.estimatedEffort && (
                        <div className="space-y-2">
                          <h4 className="font-medium text-orange-300">Estimated Effort:</h4>
                          <p className="text-sm text-slate-600">{story.estimatedEffort}</p>
                        </div>
                      )}
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
