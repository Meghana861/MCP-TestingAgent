import { motion } from 'framer-motion';
import { Bot, Loader2, CheckCircle } from 'lucide-react';
import { Agent } from '../types';

interface AgentCardProps {
  agent: Agent;
}

export function AgentCard({ agent }: AgentCardProps) {
  const getStatusIcon = () => {
    switch (agent.status) {
      case 'idle':
        return <Bot className="w-6 h-6 text-gray-400" />;
      case 'busy':
        return <Loader2 className="w-6 h-6 text-yellow-500 animate-spin" />;
      case 'active':
        return <CheckCircle className="w-6 h-6 text-green-500" />;
      default:
        return <Bot className="w-6 h-6 text-gray-400" />;
    }
  };

  const getStatusColor = () => {
    switch (agent.status) {
      case 'idle':
        return 'border-gray-300 bg-gradient-to-br from-gray-50 to-gray-100';
      case 'busy':
        return 'border-yellow-400 bg-gradient-to-br from-yellow-50 to-orange-50';
      case 'active':
        return 'border-green-400 bg-gradient-to-br from-green-50 to-emerald-50 agent-glow';
      default:
        return 'border-gray-300 bg-gradient-to-br from-gray-50 to-gray-100';
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`
        p-4 rounded-lg border-2 transition-all duration-300
        ${getStatusColor()}
        ${agent.status === 'active' ? 'shadow-lg shadow-green-400/25' : 'shadow-md'}
      `}
    >
      <div className="flex items-center space-x-3">
        <div className="flex-shrink-0">
          {getStatusIcon()}
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="text-lg font-bold text-slate-900">{agent.name}</h3>
          <p className="text-sm text-slate-700 font-medium truncate">{agent.description}</p>
        </div>
      </div>
      
      <div className="mt-3">
        <div className="flex items-center space-x-2">
          <div className={`
            w-2 h-2 rounded-full
            ${agent.status === 'idle' ? 'bg-gray-500' : ''}
            ${agent.status === 'busy' ? 'bg-yellow-500 animate-pulse' : ''}
            ${agent.status === 'active' ? 'bg-green-500 animate-pulse' : ''}
          `} />
          <span className="text-xs font-semibold text-slate-700 capitalize">
            {agent.status === 'busy' ? 'Processing...' : agent.status}
          </span>
        </div>
      </div>
    </motion.div>
  );
}
