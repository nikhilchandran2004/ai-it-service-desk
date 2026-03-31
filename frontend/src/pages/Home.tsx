import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { GlassCard } from '../components/ui/GlassCard';
import { NeonButton } from '../components/ui/NeonButton';
import { motion } from 'framer-motion';
import api from '../services/api';

interface TicketStats {
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  category_breakdown: Record<string, number>;
}

export const Home = () => {
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user);
  const [stats, setStats] = useState<TicketStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get('/api/tickets/stats/summary');
      setStats(response.data);
    } catch (error) {
      console.error('Failed to fetch stats:', error);
    } finally {
      setLoading(false);
    }
  };

  const quickActions = [
    {
      icon: '🎫',
      title: 'Submit Ticket',
      description: 'Create a new support ticket with AI-powered analysis',
      action: () => navigate('/submit-ticket'),
      color: 'from-blue-500 to-cyan-500'
    },
    {
      icon: '📋',
      title: 'My Tickets',
      description: 'View and manage your submitted tickets',
      action: () => navigate('/my-tickets'),
      color: 'from-purple-500 to-pink-500'
    },
    {
      icon: '📊',
      title: 'Analytics Dashboard',
      description: 'View detailed ticket statistics and insights',
      action: () => navigate('/analytics'),
      color: 'from-green-500 to-emerald-500'
    }
  ];

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        {/* Welcome Section */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-12"
        >
          <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
            Welcome back, {user?.username || 'User'}! 👋
          </h1>
          <p className="text-xl text-gray-300">
            Your AI-powered IT Service Desk is ready to assist you
          </p>
        </motion.div>

        {/* Quick Actions Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12">
          {quickActions.map((action, index) => (
            <motion.div
              key={action.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
            >
              <GlassCard className="h-full hover:scale-105 transition-transform cursor-pointer">
                <div onClick={action.action} className="text-center">
                  <div className="text-6xl mb-4">{action.icon}</div>
                  <h3 className={`text-2xl font-bold mb-2 bg-gradient-to-r ${action.color} bg-clip-text text-transparent`}>
                    {action.title}
                  </h3>
                  <p className="text-gray-300 mb-6">{action.description}</p>
                  <NeonButton className="w-full">
                    Get Started
                  </NeonButton>
                </div>
              </GlassCard>
            </motion.div>
          ))}
        </div>

        {/* Features Section */}
        <GlassCard>
          <h2 className="text-3xl font-bold mb-6 text-center bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            🤖 AI-Powered Features
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div className="p-4 rounded-lg bg-white/5 border border-white/10">
              <h3 className="text-xl font-semibold mb-2 text-blue-400">🎯 Smart Classification</h3>
              <p className="text-gray-300">Automatically categorizes tickets using ML models</p>
            </div>
            <div className="p-4 rounded-lg bg-white/5 border border-white/10">
              <h3 className="text-xl font-semibold mb-2 text-green-400">💡 AI Resolutions</h3>
              <p className="text-gray-300">Generates solutions using local Ollama LLM</p>
            </div>
            <div className="p-4 rounded-lg bg-white/5 border border-white/10">
              <h3 className="text-xl font-semibold mb-2 text-pink-400">😊 Sentiment Analysis</h3>
              <p className="text-gray-300">Detects user frustration and urgency levels</p>
            </div>
            <div className="p-4 rounded-lg bg-white/5 border border-white/10">
              <h3 className="text-xl font-semibold mb-2 text-purple-400">🏷️ Auto-Tagging</h3>
              <p className="text-gray-300">Extracts keywords and metadata automatically</p>
            </div>
            <div className="p-4 rounded-lg bg-white/5 border border-white/10">
              <h3 className="text-xl font-semibold mb-2 text-yellow-400">🔍 Similar Tickets</h3>
              <p className="text-gray-300">Finds related incidents using RAG retrieval</p>
            </div>
            <div className="p-4 rounded-lg bg-white/5 border border-white/10">
              <h3 className="text-xl font-semibold mb-2 text-cyan-400">📝 Draft Responses</h3>
              <p className="text-gray-300">AI-generated professional user responses</p>
            </div>
          </div>
        </GlassCard>

        {/* Stats Section */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mt-8">
          {loading ? (
            <div className="col-span-4 text-center py-8">
              <div className="animate-pulse text-blue-400">Loading stats...</div>
            </div>
          ) : (
            [
              { label: 'Total Tickets', value: stats?.total_tickets || 0, icon: '🎫', color: 'text-blue-400' },
              { label: 'Open', value: stats?.open_tickets || 0, icon: '📂', color: 'text-yellow-400' },
              { label: 'Resolved', value: stats?.resolved_tickets || 0, icon: '✅', color: 'text-green-400' }
            ].map((stat, index) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.3 + index * 0.1 }}
              >
                <GlassCard className="text-center">
                  <div className="text-4xl mb-2">{stat.icon}</div>
                  <div className={`text-3xl font-bold ${stat.color} mb-1`}>{stat.value}</div>
                  <div className="text-sm text-gray-400">{stat.label}</div>
                </GlassCard>
              </motion.div>
            ))
          )}
        </div>

        {/* Category Breakdown */}
        {stats && Object.keys(stats.category_breakdown).length > 0 && (
          <GlassCard className="mt-8">
            <h2 className="text-2xl font-bold mb-4 text-purple-400">📊 Tickets by Category</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {Object.entries(stats.category_breakdown).map(([category, count]) => (
                <div key={category} className="p-4 rounded-lg bg-white/5 border border-white/10">
                  <div className="text-2xl font-bold text-blue-400">{count}</div>
                  <div className="text-sm text-gray-400">{category}</div>
                </div>
              ))}
            </div>
          </GlassCard>
        )}
      </div>
    </div>
  );
};

// Made with Bob
