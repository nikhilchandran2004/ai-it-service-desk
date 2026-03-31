import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { GlassCard } from '../components/ui/GlassCard';
import { NeonButton } from '../components/ui/NeonButton';
import { motion } from 'framer-motion';
import api from '../services/api';
import toast from 'react-hot-toast';

interface AnalysisResult {
  category: string;
  priority: string;
  sentiment: string;
  tags: string[];
  resolution: string;
  response: string;
}

export const SubmitTicket = () => {
  const [formData, setFormData] = useState({
    title: '',
    description: ''
  });
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setAnalysis(null);
    
    try {
      const response = await api.post('/api/tickets/', formData);
      const ticket = response.data;
      
      // Extract AI analysis from ticket
      const analysisData: AnalysisResult = {
        category: ticket.category || 'Unknown',
        priority: ticket.priority || 'Medium',
        sentiment: ticket.sentiment || 'Neutral',
        tags: ticket.tags || [],
        resolution: ticket.resolution || 'Processing...',
        response: ticket.ai_response || 'Analyzing...'
      };
      
      setAnalysis(analysisData);
      toast.success('Ticket submitted successfully!');
      
      // Reset form
      setFormData({ title: '', description: '' });
      
      // Navigate to tickets after 3 seconds
      setTimeout(() => {
        navigate('/my-tickets');
      }, 3000);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to submit ticket');
    } finally {
      setLoading(false);
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical': return 'text-red-400';
      case 'high': return 'text-orange-400';
      case 'medium': return 'text-yellow-400';
      case 'low': return 'text-green-400';
      default: return 'text-gray-400';
    }
  };

  const getSentimentEmoji = (sentiment: string) => {
    switch (sentiment.toLowerCase()) {
      case 'positive': return '😊';
      case 'negative': return '😟';
      case 'neutral': return '😐';
      default: return '🤔';
    }
  };

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            🎫 Submit New Ticket
          </h1>
          <p className="text-gray-300">AI will analyze and categorize your ticket automatically</p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Ticket Form */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-6 text-blue-400">Ticket Details</h2>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div>
                <label className="block text-sm font-medium mb-2">Title *</label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={(e) => setFormData({...formData, title: e.target.value})}
                  className="w-full px-4 py-3 rounded-lg bg-white/10 border border-white/20 focus:border-blue-500 focus:outline-none transition-colors"
                  placeholder="Brief description of the issue"
                  required
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium mb-2">Description *</label>
                <textarea
                  value={formData.description}
                  onChange={(e) => setFormData({...formData, description: e.target.value})}
                  className="w-full px-4 py-3 rounded-lg bg-white/10 border border-white/20 focus:border-blue-500 focus:outline-none transition-colors resize-none"
                  rows={8}
                  placeholder="Detailed description of your issue..."
                  required
                />
              </div>
              
              <NeonButton type="submit" disabled={loading} className="w-full">
                {loading ? (
                  <span className="flex items-center justify-center">
                    <svg className="animate-spin h-5 w-5 mr-2" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    Analyzing with AI...
                  </span>
                ) : (
                  '🚀 Submit Ticket'
                )}
              </NeonButton>
            </form>
          </GlassCard>

          {/* AI Analysis Results */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-6 text-purple-400">🤖 AI Analysis</h2>
            
            {!analysis && !loading && (
              <div className="text-center py-12 text-gray-400">
                <div className="text-6xl mb-4">🔮</div>
                <p>Submit a ticket to see AI analysis</p>
              </div>
            )}

            {loading && (
              <div className="text-center py-12">
                <div className="animate-pulse">
                  <div className="text-6xl mb-4">🤖</div>
                  <p className="text-blue-400">AI is analyzing your ticket...</p>
                </div>
              </div>
            )}

            {analysis && (
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="space-y-4"
              >
                <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                  <div className="text-sm text-gray-400 mb-1">Category</div>
                  <div className="text-xl font-semibold text-blue-400">{analysis.category}</div>
                </div>

                <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                  <div className="text-sm text-gray-400 mb-1">Priority</div>
                  <div className={`text-xl font-semibold ${getPriorityColor(analysis.priority)}`}>
                    {analysis.priority}
                  </div>
                </div>

                <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                  <div className="text-sm text-gray-400 mb-1">Sentiment</div>
                  <div className="text-xl font-semibold">
                    {getSentimentEmoji(analysis.sentiment)} {analysis.sentiment}
                  </div>
                </div>

                {analysis.tags.length > 0 && (
                  <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                    <div className="text-sm text-gray-400 mb-2">Tags</div>
                    <div className="flex flex-wrap gap-2">
                      {analysis.tags.map((tag, index) => (
                        <span
                          key={index}
                          className="px-3 py-1 rounded-full bg-purple-500/20 text-purple-300 text-sm"
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                <div className="p-4 rounded-lg bg-white/5 border border-white/10">
                  <div className="text-sm text-gray-400 mb-2">AI Response</div>
                  <div className="text-sm text-gray-300 whitespace-pre-wrap">{analysis.response}</div>
                </div>

                <div className="p-4 rounded-lg bg-green-500/10 border border-green-500/20">
                  <div className="text-sm text-green-400 mb-2">💡 Suggested Resolution</div>
                  <div className="text-sm text-gray-300 whitespace-pre-wrap">{analysis.resolution}</div>
                </div>

                <div className="text-center text-sm text-gray-400 mt-4">
                  Redirecting to My Tickets in 3 seconds...
                </div>
              </motion.div>
            )}
          </GlassCard>
        </div>
      </div>
    </div>
  );
};

// Made with Bob
