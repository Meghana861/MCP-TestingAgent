import { motion } from 'framer-motion';
import { Loader2, Bot, Zap, Brain, Shield } from 'lucide-react';

interface LoadingScreenProps {
  message?: string;
  stage?: string;
}

export function LoadingScreen({ message = "Initializing Testing Agent...", stage }: LoadingScreenProps) {
  const icons = [Bot, Zap, Brain, Shield];

  return (
    <div className="fixed inset-0 bg-gray-900 flex items-center justify-center z-50">
      <div className="text-center">
        {/* Main Loading Animation */}
        <motion.div
          className="relative mb-8"
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          <div className="relative">
            <Loader2 className="w-16 h-16 text-blue-500 animate-spin mx-auto" />
            <motion.div
              className="absolute inset-0 w-16 h-16 border-2 border-blue-500 rounded-full mx-auto"
              animate={{ 
                scale: [1, 1.2, 1],
                opacity: [0.5, 0, 0.5]
              }}
              transition={{ 
                duration: 2,
                repeat: Infinity,
                ease: "easeInOut"
              }}
            />
          </div>
        </motion.div>

        {/* Agent Icons */}
        <div className="flex space-x-4 mb-8 justify-center">
          {icons.map((Icon, index) => (
            <motion.div
              key={index}
              className="p-3 bg-gray-800 rounded-lg"
              initial={{ y: 20, opacity: 0 }}
              animate={{ y: 0, opacity: 1 }}
              transition={{ 
                delay: index * 0.1,
                duration: 0.5
              }}
            >
              <motion.div
                animate={{ 
                  scale: [1, 1.1, 1],
                  opacity: [0.6, 1, 0.6]
                }}
                transition={{ 
                  duration: 1.5,
                  delay: index * 0.2,
                  repeat: Infinity,
                  ease: "easeInOut"
                }}
              >
                <Icon className="w-6 h-6 text-blue-400" />
              </motion.div>
            </motion.div>
          ))}
        </div>

        {/* Loading Messages */}
        <motion.div
          className="space-y-2"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.3 }}
        >
          <h2 className="text-2xl font-bold text-white mb-2">Testing Agent</h2>
          <p className="text-blue-400 text-lg">{message}</p>
          {stage && (
            <motion.p
              className="text-gray-400"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              key={stage}
            >
              {stage}
            </motion.p>
          )}
        </motion.div>

        {/* Progress Dots */}
        <div className="flex space-x-2 mt-8 justify-center">
          {[0, 1, 2].map((index) => (
            <motion.div
              key={index}
              className="w-2 h-2 bg-blue-500 rounded-full"
              animate={{
                scale: [1, 1.5, 1],
                opacity: [0.5, 1, 0.5]
              }}
              transition={{
                duration: 1,
                delay: index * 0.2,
                repeat: Infinity,
                ease: "easeInOut"
              }}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
