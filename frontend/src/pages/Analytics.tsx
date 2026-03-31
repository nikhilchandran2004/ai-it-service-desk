import { useState, useEffect } from 'react';
import { GlassCard } from '../components/ui/GlassCard';
import { motion } from 'framer-motion';
import api from '../services/api';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';

interface TicketStats {
  total_tickets: number;
  open_tickets: number;
  resolved_tickets: number;
  closed_tickets: number;
  category_breakdown: Record<string, number>;
}

interface Ticket {
  id: number;
  ticket_id: string;
  category: string;
  priority: string;
  status: string;
  sentiment_level: string;
  created_at: string;
  urgency_level: string;
}

export const Analytics = () => {
  const [stats, setStats] = useState<TicketStats | null>(null);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [statsRes, ticketsRes] = await Promise.all([
        api.get('/api/tickets/stats/summary'),
        api.get('/api/tickets/my')
      ]);
      setStats(statsRes.data);
      setTickets(ticketsRes.data.tickets || []);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  // Calculate sentiment distribution
  const sentimentStats = tickets.reduce((acc, ticket) => {
    const sentiment = ticket.sentiment_level || 'Neutral';
    acc[sentiment] = (acc[sentiment] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  // Calculate urgency distribution
  const urgencyStats = tickets.reduce((acc, ticket) => {
    const urgency = ticket.urgency_level || 'Medium';
    acc[urgency] = (acc[urgency] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  // Calculate resolution rate
  const resolutionRate = stats?.total_tickets 
    ? ((stats.resolved_tickets / stats.total_tickets) * 100).toFixed(1)
    : '0';

  // Calculate daily ticket trends (last 30 days)
  const getLast30Days = () => {
    const days = [];
    for (let i = 29; i >= 0; i--) {
      const date = new Date();
      date.setDate(date.getDate() - i);
      days.push(date.toISOString().split('T')[0]);
    }
    return days;
  };

  const dailyTrends = getLast30Days().map(date => {
    const count = tickets.filter(ticket =>
      ticket.created_at.startsWith(date)
    ).length;
    return {
      date: new Date(date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
      tickets: count
    };
  });

  // Category data for pie chart
  const categoryData = Object.entries(stats?.category_breakdown || {}).map(([name, value]) => ({
    name,
    value
  }));

  // Sentiment data for bar chart
  const sentimentData = Object.entries(sentimentStats).map(([name, value]) => ({
    name,
    count: value
  }));

  // Colors for charts
  const COLORS = ['#3b82f6', '#8b5cf6', '#ec4899', '#10b981', '#f59e0b', '#ef4444'];

  // Recent activity (last 7 days)
  const recentTickets = tickets.filter(ticket => {
    const created = new Date(ticket.created_at);
    const weekAgo = new Date();
    weekAgo.setDate(weekAgo.getDate() - 7);
    return created >= weekAgo;
  });

  if (loading) {
    return (
      <div className="min-h-screen p-8 flex items-center justify-center">
        <div className="text-center">
          <div className="text-6xl mb-4 animate-pulse">📊</div>
          <p className="text-blue-400 text-xl">Loading analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            📊 Analytics Dashboard
          </h1>
          <p className="text-gray-300">Comprehensive insights into your support tickets</p>
        </motion.div>

        {/* Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          {[
            { label: 'Total Tickets', value: stats?.total_tickets || 0, icon: '🎫', color: 'text-blue-400', bg: 'bg-blue-500/10' },
            { label: 'Open', value: stats?.open_tickets || 0, icon: '📂', color: 'text-yellow-400', bg: 'bg-yellow-500/10' },
            { label: 'Resolved', value: stats?.resolved_tickets || 0, icon: '✅', color: 'text-green-400', bg: 'bg-green-500/10' },
            { label: 'Resolution Rate', value: `${resolutionRate}%`, icon: '📈', color: 'text-purple-400', bg: 'bg-purple-500/10' }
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

        {/* Trend Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Ticket Submission Trend (Line Chart) */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-4 text-blue-400">📈 Ticket Submission Trend (30 Days)</h2>
            {dailyTrends.some(d => d.tickets > 0) ? (
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={dailyTrends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                  <XAxis
                    dataKey="date"
                    stroke="#9ca3af"
                    tick={{ fill: '#9ca3af', fontSize: 12 }}
                  />
                  <YAxis
                    stroke="#9ca3af"
                    tick={{ fill: '#9ca3af' }}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'rgba(17, 24, 39, 0.9)',
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      borderRadius: '8px',
                      color: '#fff'
                    }}
                  />
                  <Legend wrapperStyle={{ color: '#9ca3af' }} />
                  <Line
                    type="monotone"
                    dataKey="tickets"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    dot={{ fill: '#3b82f6', r: 4 }}
                    activeDot={{ r: 6 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-gray-400 text-center py-20">No ticket data for the last 30 days</p>
            )}
          </GlassCard>

          {/* Category Distribution (Pie Chart) */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-4 text-purple-400">🥧 Category Distribution</h2>
            {categoryData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={categoryData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${((percent || 0) * 100).toFixed(0)}%`}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {categoryData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'rgba(17, 24, 39, 0.9)',
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      borderRadius: '8px',
                      color: '#fff'
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-gray-400 text-center py-20">No category data available</p>
            )}
          </GlassCard>
        </div>

        {/* Sentiment Bar Chart */}
        <GlassCard className="mb-8">
          <h2 className="text-2xl font-bold mb-4 text-pink-400">😊 Sentiment Distribution</h2>
          {sentimentData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={sentimentData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                <XAxis
                  dataKey="name"
                  stroke="#9ca3af"
                  tick={{ fill: '#9ca3af' }}
                />
                <YAxis
                  stroke="#9ca3af"
                  tick={{ fill: '#9ca3af' }}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'rgba(17, 24, 39, 0.9)',
                    border: '1px solid rgba(255, 255, 255, 0.1)',
                    borderRadius: '8px',
                    color: '#fff'
                  }}
                />
                <Legend wrapperStyle={{ color: '#9ca3af' }} />
                <Bar dataKey="count" fill="#ec4899" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-400 text-center py-20">No sentiment data available</p>
          )}
        </GlassCard>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Category Distribution */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-4 text-blue-400">📁 Category Distribution</h2>
            {Object.keys(stats?.category_breakdown || {}).length > 0 ? (
              <div className="space-y-3">
                {Object.entries(stats?.category_breakdown || {})
                  .sort(([, a], [, b]) => b - a)
                  .map(([category, count]) => {
                    const percentage = ((count / (stats?.total_tickets || 1)) * 100).toFixed(1);
                    return (
                      <div key={category}>
                        <div className="flex justify-between mb-1">
                          <span className="text-gray-300">{category}</span>
                          <span className="text-blue-400 font-semibold">{count} ({percentage}%)</span>
                        </div>
                        <div className="w-full bg-white/5 rounded-full h-2">
                          <div 
                            className="bg-gradient-to-r from-blue-500 to-purple-500 h-2 rounded-full transition-all duration-500"
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-8">No tickets yet</p>
            )}
          </GlassCard>

          {/* Sentiment Analysis */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-4 text-pink-400">😊 Sentiment Analysis</h2>
            {Object.keys(sentimentStats).length > 0 ? (
              <div className="space-y-3">
                {Object.entries(sentimentStats)
                  .sort(([, a], [, b]) => b - a)
                  .map(([sentiment, count]) => {
                    const percentage = ((count / tickets.length) * 100).toFixed(1);
                    const emoji = sentiment === 'Positive' ? '😊' : sentiment === 'Negative' ? '😟' : sentiment === 'Frustrated' ? '😤' : '😐';
                    const color = sentiment === 'Positive' ? 'from-green-500 to-emerald-500' : sentiment === 'Negative' ? 'from-orange-500 to-red-500' : sentiment === 'Frustrated' ? 'from-red-500 to-pink-500' : 'from-gray-500 to-slate-500';
                    return (
                      <div key={sentiment}>
                        <div className="flex justify-between mb-1">
                          <span className="text-gray-300">{emoji} {sentiment}</span>
                          <span className="text-pink-400 font-semibold">{count} ({percentage}%)</span>
                        </div>
                        <div className="w-full bg-white/5 rounded-full h-2">
                          <div 
                            className={`bg-gradient-to-r ${color} h-2 rounded-full transition-all duration-500`}
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-8">No sentiment data yet</p>
            )}
          </GlassCard>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Urgency Levels */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-4 text-yellow-400">⚡ Urgency Levels</h2>
            {Object.keys(urgencyStats).length > 0 ? (
              <div className="space-y-3">
                {Object.entries(urgencyStats)
                  .sort(([, a], [, b]) => b - a)
                  .map(([urgency, count]) => {
                    const percentage = ((count / tickets.length) * 100).toFixed(1);
                    const color = urgency === 'High' ? 'from-red-500 to-orange-500' : urgency === 'Medium' ? 'from-yellow-500 to-amber-500' : 'from-green-500 to-emerald-500';
                    return (
                      <div key={urgency}>
                        <div className="flex justify-between mb-1">
                          <span className="text-gray-300">{urgency}</span>
                          <span className="text-yellow-400 font-semibold">{count} ({percentage}%)</span>
                        </div>
                        <div className="w-full bg-white/5 rounded-full h-2">
                          <div 
                            className={`bg-gradient-to-r ${color} h-2 rounded-full transition-all duration-500`}
                            style={{ width: `${percentage}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-8">No urgency data yet</p>
            )}
          </GlassCard>

          {/* Recent Activity */}
          <GlassCard>
            <h2 className="text-2xl font-bold mb-4 text-green-400">📅 Recent Activity (7 Days)</h2>
            <div className="space-y-4">
              <div className="flex justify-between items-center p-3 rounded-lg bg-white/5">
                <span className="text-gray-300">New Tickets</span>
                <span className="text-2xl font-bold text-green-400">{recentTickets.length}</span>
              </div>
              <div className="flex justify-between items-center p-3 rounded-lg bg-white/5">
                <span className="text-gray-300">Most Common</span>
                <span className="text-lg font-semibold text-purple-400">
                  {Object.entries(stats?.category_breakdown || {}).sort(([, a], [, b]) => b - a)[0]?.[0] || 'N/A'}
                </span>
              </div>
            </div>
          </GlassCard>
        </div>

        {/* Status Overview */}
        <GlassCard>
          <h2 className="text-2xl font-bold mb-4 text-purple-400">📊 Status Overview</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {[
              { status: 'Open', count: stats?.open_tickets || 0, icon: '📂', color: 'text-yellow-400' },
              { status: 'In Progress', count: (stats?.total_tickets || 0) - (stats?.open_tickets || 0) - (stats?.resolved_tickets || 0) - (stats?.closed_tickets || 0), icon: '⚙️', color: 'text-blue-400' },
              { status: 'Resolved', count: stats?.resolved_tickets || 0, icon: '✅', color: 'text-green-400' }
            ].map((item) => (
              <div key={item.status} className="p-4 rounded-lg bg-white/5 border border-white/10 text-center">
                <div className="text-4xl mb-2">{item.icon}</div>
                <div className={`text-3xl font-bold ${item.color} mb-1`}>{item.count}</div>
                <div className="text-sm text-gray-400">{item.status}</div>
              </div>
            ))}
          </div>
        </GlassCard>
      </div>
    </div>
  );
};

// Made with Bob