import { useState, useEffect } from 'react';
import { GlassCard } from '../components/ui/GlassCard';
import { NeonButton } from '../components/ui/NeonButton';
import { motion } from 'framer-motion';
import api from '../services/api';
import toast from 'react-hot-toast';

interface Cluster {
  cluster_id: number;
  ticket_count: number;
  common_theme: string;
  tickets: Array<{
    ticket_id: string;
    description: string;
    category: string;
    priority: string;
    created_at: string;
  }>;
  top_category: string;
  top_priority: string;
}

interface DuplicatePair {
  ticket1: {
    ticket_id: string;
    description: string;
    category: string;
    priority: string;
    status: string;
    created_at: string;
    user_email?: string;
  };
  ticket2: {
    ticket_id: string;
    description: string;
    category: string;
    priority: string;
    status: string;
    created_at: string;
    user_email?: string;
  };
  similarity_score: number;
}

interface AnalyticsInsights {
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  duplicate_count: number;
  cluster_count: number;
  avg_resolution_time_hours: number;
}

export const AdminAnalytics = () => {
  const [activeTab, setActiveTab] = useState<'clusters' | 'duplicates' | 'insights'>('clusters');
  const [clusters, setClusters] = useState<Cluster[]>([]);
  const [duplicates, setDuplicates] = useState<DuplicatePair[]>([]);
  const [insights, setInsights] = useState<AnalyticsInsights | null>(null);
  const [loading, setLoading] = useState(false);
  const [selectedCluster, setSelectedCluster] = useState<Cluster | null>(null);

  useEffect(() => {
    if (activeTab === 'clusters') {
      fetchClusters();
    } else if (activeTab === 'duplicates') {
      fetchDuplicates();
    } else {
      fetchInsights();
    }
  }, [activeTab]);

  const fetchClusters = async () => {
    setLoading(true);
    try {
      const response = await api.get('/api/admin/analytics/clusters');
      setClusters(response.data.clusters || []);
      toast.success(`Found ${response.data.clusters?.length || 0} issue clusters`);
    } catch (error: any) {
      toast.error('Failed to fetch clusters');
      console.error('Cluster fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchDuplicates = async () => {
    setLoading(true);
    try {
      const response = await api.get('/api/admin/analytics/duplicates');
      setDuplicates(response.data.duplicates || []);
      if (response.data.duplicates?.length > 0) {
        toast.success(`Found ${response.data.duplicates.length} potential duplicate pairs`);
      } else {
        toast.success('No duplicate tickets detected');
      }
    } catch (error: any) {
      toast.error('Failed to fetch duplicates');
      console.error('Duplicate fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchInsights = async () => {
    setLoading(true);
    try {
      const response = await api.get('/api/admin/analytics/insights');
      setInsights(response.data);
      toast.success('Analytics insights loaded');
    } catch (error: any) {
      toast.error('Failed to fetch insights');
      console.error('Insights fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'critical': return 'text-red-400 bg-red-500/20 border-red-500/30';
      case 'high': return 'text-orange-400 bg-orange-500/20 border-orange-500/30';
      case 'medium': return 'text-yellow-400 bg-yellow-500/20 border-yellow-500/30';
      case 'low': return 'text-green-400 bg-green-500/20 border-green-500/30';
      default: return 'text-gray-400 bg-gray-500/20 border-gray-500/30';
    }
  };

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
            🔬 Advanced Analytics
          </h1>
          <p className="text-gray-300">AI-powered insights: Root Cause Clustering & Duplicate Detection</p>
        </motion.div>

        {/* Tab Navigation */}
        <div className="flex gap-4 mb-8">
          {[
            { id: 'clusters', label: '🧩 Root Cause Clusters', icon: '🧩' },
            { id: 'duplicates', label: '🔍 Duplicate Detection', icon: '🔍' },
            { id: 'insights', label: '📊 Insights Summary', icon: '📊' }
          ].map((tab) => (
            <NeonButton
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`${
                activeTab === tab.id
                  ? 'bg-purple-500/30 border-purple-500/50'
                  : 'bg-white/5 border-white/10'
              }`}
            >
              {tab.icon} {tab.label}
            </NeonButton>
          ))}
        </div>

        {/* Content */}
        {loading ? (
          <GlassCard className="p-12 text-center">
            <div className="text-6xl mb-4 animate-pulse">🔄</div>
            <p className="text-purple-400 text-xl">Analyzing tickets with AI...</p>
          </GlassCard>
        ) : (
          <>
            {/* Clusters Tab */}
            {activeTab === 'clusters' && (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Cluster List */}
                <div className="lg:col-span-1 space-y-4">
                  <h2 className="text-2xl font-bold text-purple-400 mb-4">
                    📦 Issue Clusters ({clusters.length})
                  </h2>
                  {clusters.length === 0 ? (
                    <GlassCard className="p-6 text-center text-gray-400">
                      <p className="text-4xl mb-2">🤷</p>
                      <p>No clusters found. Need more tickets for analysis.</p>
                    </GlassCard>
                  ) : (
                    clusters.map((cluster) => (
                      <motion.div
                        key={cluster.cluster_id}
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        whileHover={{ scale: 1.02 }}
                        onClick={() => setSelectedCluster(cluster)}
                        className="cursor-pointer"
                      >
                        <GlassCard
                          className={`p-4 transition-all ${
                            selectedCluster?.cluster_id === cluster.cluster_id
                              ? 'border-purple-500/50 bg-purple-500/10'
                              : 'hover:border-purple-500/30'
                          }`}
                        >
                          <div className="flex items-start justify-between mb-2">
                            <h3 className="font-bold text-lg">Cluster #{cluster.cluster_id + 1}</h3>
                            <span className="px-2 py-1 rounded bg-purple-500/20 text-purple-300 text-sm">
                              {cluster.ticket_count} tickets
                            </span>
                          </div>
                          <p className="text-sm text-gray-300 mb-2">{cluster.common_theme}</p>
                          <div className="flex gap-2">
                            <span className={`text-xs px-2 py-1 rounded border ${getPriorityColor(cluster.top_priority)}`}>
                              {cluster.top_priority}
                            </span>
                            <span className="text-xs px-2 py-1 rounded bg-blue-500/20 text-blue-300">
                              {cluster.top_category}
                            </span>
                          </div>
                        </GlassCard>
                      </motion.div>
                    ))
                  )}
                </div>

                {/* Cluster Details */}
                <div className="lg:col-span-2">
                  {selectedCluster ? (
                    <GlassCard className="p-6">
                      <h2 className="text-2xl font-bold mb-4 text-purple-400">
                        Cluster #{selectedCluster.cluster_id + 1} Details
                      </h2>
                      <div className="mb-6 p-4 bg-purple-500/10 border border-purple-500/30 rounded-lg">
                        <p className="text-lg font-semibold mb-2">🎯 Common Theme:</p>
                        <p className="text-gray-300">{selectedCluster.common_theme}</p>
                      </div>
                      <h3 className="text-xl font-bold mb-4">Tickets in this cluster:</h3>
                      <div className="space-y-3 max-h-[600px] overflow-y-auto">
                        {selectedCluster.tickets.map((ticket, idx) => (
                          <div
                            key={idx}
                            className="p-4 bg-white/5 border border-white/10 rounded-lg hover:bg-white/10 transition-all"
                          >
                            <div className="flex items-start justify-between mb-2">
                              <span className="font-mono text-sm text-purple-400">{ticket.ticket_id}</span>
                              <span className={`text-xs px-2 py-1 rounded border ${getPriorityColor(ticket.priority)}`}>
                                {ticket.priority}
                              </span>
                            </div>
                            <p className="text-sm text-gray-300 mb-2">{ticket.description}</p>
                            <div className="flex gap-2 text-xs text-gray-500">
                              <span>📁 {ticket.category}</span>
                              <span>•</span>
                              <span>📅 {new Date(ticket.created_at).toLocaleDateString()}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </GlassCard>
                  ) : (
                    <GlassCard className="p-12 text-center text-gray-400">
                      <p className="text-4xl mb-2">👈</p>
                      <p>Select a cluster to view details</p>
                    </GlassCard>
                  )}
                </div>
              </div>
            )}

            {/* Duplicates Tab */}
            {activeTab === 'duplicates' && (
              <div>
                <h2 className="text-2xl font-bold text-pink-400 mb-4">
                  🔍 Potential Duplicate Tickets ({duplicates.length} pairs)
                </h2>
                {duplicates.length === 0 ? (
                  <GlassCard className="p-12 text-center text-gray-400">
                    <p className="text-6xl mb-4">✅</p>
                    <p className="text-xl">No duplicate tickets detected!</p>
                    <p className="text-sm mt-2">All open tickets appear to be unique.</p>
                  </GlassCard>
                ) : (
                  <div className="space-y-6">
                    {duplicates.map((pair, idx) => (
                      <motion.div
                        key={idx}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: idx * 0.1 }}
                      >
                        <GlassCard className="p-6 border-2 border-red-500/30 bg-red-500/5">
                          <div className="flex items-center justify-between mb-4">
                            <h3 className="text-xl font-bold text-red-400">
                              ⚠️ Duplicate Pair #{idx + 1}
                            </h3>
                            <span className="px-3 py-1 rounded bg-red-500/20 text-red-300 font-semibold">
                              {(pair.similarity_score * 100).toFixed(1)}% Similar
                            </span>
                          </div>
                          
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {/* Ticket 1 */}
                            <div className="p-4 bg-white/5 border border-white/10 rounded-lg">
                              <div className="flex items-center justify-between mb-2">
                                <span className="font-mono text-sm text-blue-400">{pair.ticket1.ticket_id}</span>
                                <span className={`text-xs px-2 py-1 rounded border ${getPriorityColor(pair.ticket1.priority)}`}>
                                  {pair.ticket1.priority}
                                </span>
                              </div>
                              <p className="text-sm text-gray-300 mb-2">{pair.ticket1.description}</p>
                              <div className="flex flex-col gap-1 text-xs text-gray-500">
                                <span>📁 {pair.ticket1.category}</span>
                                <span>👤 {pair.ticket1.user_email || 'Unknown user'}</span>
                                <span>📅 {new Date(pair.ticket1.created_at).toLocaleString()}</span>
                                <span className="text-yellow-400">Status: {pair.ticket1.status}</span>
                              </div>
                            </div>

                            {/* Ticket 2 */}
                            <div className="p-4 bg-white/5 border border-white/10 rounded-lg">
                              <div className="flex items-center justify-between mb-2">
                                <span className="font-mono text-sm text-blue-400">{pair.ticket2.ticket_id}</span>
                                <span className={`text-xs px-2 py-1 rounded border ${getPriorityColor(pair.ticket2.priority)}`}>
                                  {pair.ticket2.priority}
                                </span>
                              </div>
                              <p className="text-sm text-gray-300 mb-2">{pair.ticket2.description}</p>
                              <div className="flex flex-col gap-1 text-xs text-gray-500">
                                <span>📁 {pair.ticket2.category}</span>
                                <span>👤 {pair.ticket2.user_email || 'Unknown user'}</span>
                                <span>📅 {new Date(pair.ticket2.created_at).toLocaleString()}</span>
                                <span className="text-yellow-400">Status: {pair.ticket2.status}</span>
                              </div>
                            </div>
                          </div>

                          <div className="mt-4 p-3 bg-yellow-500/10 border border-yellow-500/30 rounded-lg">
                            <p className="text-sm text-yellow-300">
                              💡 <strong>Recommendation:</strong> These tickets appear to describe the same issue. 
                              Consider merging or closing one as duplicate.
                            </p>
                          </div>
                        </GlassCard>
                      </motion.div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Insights Tab */}
            {activeTab === 'insights' && insights && (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {[
                  { label: 'Total Tickets', value: insights.total_tickets, icon: '🎫', color: 'text-blue-400', bg: 'bg-blue-500/10' },
                  { label: 'Open Tickets', value: insights.open_tickets, icon: '📂', color: 'text-yellow-400', bg: 'bg-yellow-500/10' },
                  { label: 'Resolved Tickets', value: insights.resolved_tickets, icon: '✅', color: 'text-green-400', bg: 'bg-green-500/10' },
                  { label: 'Duplicate Pairs', value: insights.duplicate_count, icon: '🔍', color: 'text-red-400', bg: 'bg-red-500/10' },
                  { label: 'Issue Clusters', value: insights.cluster_count, icon: '🧩', color: 'text-purple-400', bg: 'bg-purple-500/10' },
                  { label: 'Avg Resolution Time', value: `${insights.avg_resolution_time_hours.toFixed(1)}h`, icon: '⏱️', color: 'text-pink-400', bg: 'bg-pink-500/10' }
                ].map((metric, index) => (
                  <motion.div
                    key={metric.label}
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <GlassCard className={`${metric.bg} border-2 border-white/10`}>
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-gray-400 mb-1">{metric.label}</p>
                          <p className={`text-3xl font-bold ${metric.color}`}>{metric.value}</p>
                        </div>
                        <div className="text-5xl opacity-50">{metric.icon}</div>
                      </div>
                    </GlassCard>
                  </motion.div>
                ))}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

// Made with Bob