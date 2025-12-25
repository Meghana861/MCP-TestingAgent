import { motion } from 'framer-motion';
import {
  Activity,
  BarChart3,
  TestTube,
  Bug,
  Users,
  Menu,
  X,
  Home
} from 'lucide-react';

export type ActiveTab = 'dashboard' | 'logs' | 'userstories' | 'testcases' | 'testresults' | 'reports';

interface SidebarProps {
  isCollapsed?: boolean;
  onToggleCollapse?: () => void;
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
}

export function Sidebar({ 
  isCollapsed = false, 
  onToggleCollapse = () => {}, 
  activeTab, 
  onTabChange 
}: SidebarProps) {
  const tabs = [
    { id: 'dashboard' as const, label: 'Dashboard', icon: Home },
    { id: 'logs' as const, label: 'Logs', icon: Activity },
    { id: 'userstories' as const, label: 'User Stories', icon: Users },
    { id: 'testcases' as const, label: 'Test Cases', icon: TestTube },
    { id: 'testresults' as const, label: 'Test Results', icon: Bug },
    { id: 'reports' as const, label: 'Reports', icon: BarChart3 }
  ];

  return (
    <motion.div
      initial={{ width: isCollapsed ? 60 : 280 }}
      animate={{ width: isCollapsed ? 60 : 280 }}
      transition={{ duration: 0.3 }}
      className="bg-gray-900 border-r border-gray-700 flex flex-col h-screen"
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-gray-700">
        {!isCollapsed && (
          <h2 className="text-lg font-semibold text-white">Testing Agent</h2>
        )}
        <button
          onClick={onToggleCollapse}
          className="p-1 text-gray-400 hover:text-white hover:bg-gray-800 rounded transition-colors"
          title={isCollapsed ? "Expand Sidebar" : "Collapse Sidebar"}
        >
          {isCollapsed ? <Menu className="w-5 h-5" /> : <X className="w-5 h-5" />}
        </button>
      </div>

      {/* Navigation Items */}
      <div className="flex-1 py-4">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => onTabChange(tab.id)}
            className={`w-full flex items-center space-x-3 px-4 py-3 text-sm transition-colors ${
              activeTab === tab.id
                ? 'bg-blue-600 text-white border-r-2 border-blue-400'
                : 'text-gray-400 hover:text-white hover:bg-gray-800'
            }`}
            title={isCollapsed ? tab.label : undefined}
          >
            <tab.icon className="w-5 h-5 flex-shrink-0" />
            {!isCollapsed && <span>{tab.label}</span>}
          </button>
        ))}
      </div>
    </motion.div>
  );
}
