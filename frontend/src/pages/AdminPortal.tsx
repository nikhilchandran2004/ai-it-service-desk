import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { GlassCard } from '../components/ui/GlassCard';
import { NeonButton } from '../components/ui/NeonButton';
import { motion } from 'framer-motion';
import api from '../services/api';
import toast from 'react-hot-toast';
import { useAuthStore } from '../store/authStore';

interface Ticket {
  ticket_id: string;
  description: string;
  category: string;
  priority: string;
  status: string;
  sentiment_level: string;
  tags: string[];
  resolution: string | null;
  created_at: string;
  updated_at: string;
  user_id: number;
  user_email?: string;
  user_username?: string;
  reopen_count?: number;
  reopen_reason?: string;
  reopened_at?: string;
  is_reopened?: string;
  escalation_decision?: string;
  root_cause?: string;
}

interface AdminStats {
  total_tickets: number;
  open_tickets: number;
  in_progress_tickets: number;
  resolved_tickets: number;
  total_users: number;
  critical_priority: number;
  high_priority: number;
  medium_priority: number;
  low_priority: number;
  reopened_tickets: number;
}

export const AdminPortal = () => {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null);
  const [updating, setUpdating] = useState(false);
  const [newStatus, setNewStatus] = useState('');
  const [adminResponse, setAdminResponse] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const navigate = useNavigate();
  const { isAdminMode, logout } = useAuthStore();

  useEffect(() => {
    if (!isAdminMode) {
      toast.error('Admin access required');
      navigate('/login');
      return;
    }
    fetchData();
  }, [isAdminMode, navigate]);

  const fetchData = async () => {
    try {
      const [ticketsRes, statsRes] = await Promise.all([
        api.get('/api/admin/tickets'),
        api.get('/api/admin/stats')
      ]);
      setTickets(ticketsRes.data);
      setStats(statsRes.data);
    } catch (error: any) {
      toast.error('Failed to load admin data');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateTicket = async () => {
    if (!selectedTicket || !newStatus) {
      toast.error('Please select a status');
      return;
    }

    setUpdating(true);
    try {
      const response = await api.patch(`/api/admin/tickets/${selectedTicket.ticket_id}`, {
        status: newStatus,
        admin_response: adminResponse || null
      });

      // Refresh data to get updated stats and ticket list
      await fetchData();
      
      // Update selected ticket with new data
      setSelectedTicket(response.data);
      toast.success('Ticket updated successfully! Email sent to user.');
      setAdminResponse('');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Failed to update ticket');
    } finally {
      setUpdating(false);
    }
  };

  // Filter tickets based on status
  const filteredTickets = statusFilter === 'all'
    ? tickets
    : tickets.filter(t => t.status === statusFilter);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'Critical': return 'text-red-500 bg-red-500/30 border-red-500/50 animate-pulse';
      case 'High': return 'text-orange-400 bg-orange-500/20 border-orange-500/30';
      case 'Medium': return 'text-yellow-400 bg-yellow-500/20 border-yellow-500/30';
      case 'Low': return 'text-green-400 bg-green-500/20 border-green-500/30';
      default: return 'text-gray-400 bg-gray-500/20 border-gray-500/30';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Open': return 'text-blue-400 bg-blue-500/20 border-blue-500/30';
      case 'In Progress': return 'text-yellow-400 bg-yellow-500/20 border-yellow-500/30';
      case 'Resolved': return 'text-green-400 bg-green-500/20 border-green-500/30';
      default: return 'text-gray-400 bg-gray-500/20 border-gray-500/30';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-2xl">Loading admin portal...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen p-6">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-8">
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-4xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
              👑 Admin Portal
            </h1>
            <p className="text-gray-400 mt-2">Manage all tickets and users</p>
          </div>
          <button
            onClick={handleLogout}
            className="px-4 py-2 rounded-lg bg-red-500/20 border border-red-500/30 text-red-300 hover:bg-red-500/30 transition-all"
          >
            Logout
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      {stats && (
        <>
          <div className="max-w-7xl mx-auto mb-4 grid grid-cols-1 md:grid-cols-4 gap-4">
            <GlassCard className="p-4">
              <div className="text-sm text-gray-400">Total Tickets</div>
              <div className="text-3xl font-bold text-blue-400">{stats.total_tickets}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="text-sm text-gray-400">Open</div>
              <div className="text-3xl font-bold text-yellow-400">{stats.open_tickets}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="text-sm text-gray-400">In Progress</div>
              <div className="text-3xl font-bold text-orange-400">{stats.in_progress_tickets}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="text-sm text-gray-400">Resolved</div>
              <div className="text-3xl font-bold text-green-400">{stats.resolved_tickets}</div>
            </GlassCard>
          </div>
          
          {/* Priority Stats */}
          <div className="max-w-7xl mx-auto mb-8 grid grid-cols-2 md:grid-cols-5 gap-4">
            <GlassCard className="p-4 border-red-500/30 bg-red-500/10">
              <div className="text-sm text-red-400 font-semibold flex items-center gap-2">
                🚨 CRITICAL
              </div>
              <div className="text-3xl font-bold text-red-500 animate-pulse">{stats.critical_priority}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="text-sm text-orange-400">High Priority</div>
              <div className="text-2xl font-bold text-orange-400">{stats.high_priority}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="text-sm text-yellow-400">Medium Priority</div>
              <div className="text-2xl font-bold text-yellow-400">{stats.medium_priority}</div>
            </GlassCard>
            <GlassCard className="p-4">
              <div className="text-sm text-green-400">Low Priority</div>
              <div className="text-2xl font-bold text-green-400">{stats.low_priority}</div>
            </GlassCard>
            <GlassCard className="p-4 border-orange-500/30 bg-orange-500/10">
              <div className="text-sm text-orange-400 font-semibold">🔄 Reopened</div>
              <div className="text-2xl font-bold text-orange-400">{stats.reopened_tickets}</div>
            </GlassCard>
          </div>
        </>
      )}

      {/* Tickets List */}
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: Tickets List */}
        <div className="space-y-4">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-2xl font-bold">All Tickets ({filteredTickets.length})</h2>
          </div>
          
          {/* Status Filter Buttons */}
          <div className="flex gap-2 mb-4 flex-wrap">
            <button
              onClick={() => setStatusFilter('all')}
              className={`px-4 py-2 rounded-lg transition-all ${
                statusFilter === 'all'
                  ? 'bg-purple-500/30 border border-purple-500/50 text-purple-300'
                  : 'bg-white/5 border border-white/10 text-gray-400 hover:bg-white/10'
              }`}
            >
              All ({tickets.length})
            </button>
            <button
              onClick={() => setStatusFilter('Open')}
              className={`px-4 py-2 rounded-lg transition-all ${
                statusFilter === 'Open'
                  ? 'bg-blue-500/30 border border-blue-500/50 text-blue-300'
                  : 'bg-white/5 border border-white/10 text-gray-400 hover:bg-white/10'
              }`}
            >
              Open ({tickets.filter(t => t.status === 'Open').length})
            </button>
            <button
              onClick={() => setStatusFilter('In Progress')}
              className={`px-4 py-2 rounded-lg transition-all ${
                statusFilter === 'In Progress'
                  ? 'bg-yellow-500/30 border border-yellow-500/50 text-yellow-300'
                  : 'bg-white/5 border border-white/10 text-gray-400 hover:bg-white/10'
              }`}
            >
              In Progress ({tickets.filter(t => t.status === 'In Progress').length})
            </button>
            <button
              onClick={() => setStatusFilter('Resolved')}
              className={`px-4 py-2 rounded-lg transition-all ${
                statusFilter === 'Resolved'
                  ? 'bg-green-500/30 border border-green-500/50 text-green-300'
                  : 'bg-white/5 border border-white/10 text-gray-400 hover:bg-white/10'
              }`}
            >
              Resolved ({tickets.filter(t => t.status === 'Resolved').length})
            </button>
          </div>
          
          <div className="space-y-3 max-h-[calc(100vh-400px)] overflow-y-auto pr-2">
            {filteredTickets.map((ticket) => (
              <motion.div
                key={ticket.ticket_id}
                whileHover={{ scale: 1.02 }}
                onClick={() => {
                  setSelectedTicket(ticket);
                  setNewStatus(ticket.status);
                  setAdminResponse('');
                }}
              >
                <GlassCard className={`p-4 cursor-pointer transition-all ${
                  selectedTicket?.ticket_id === ticket.ticket_id 
                    ? 'border-purple-500/50 bg-purple-500/10' 
                    : 'hover:border-white/30'
                }`}>
                  <div className="flex justify-between items-start mb-2">
                    <div className="flex-1">
                      <h3 className="font-semibold text-lg">{ticket.ticket_id}</h3>
                      <p className="text-sm text-blue-400">
                        👤 {ticket.user_username || `User #${ticket.user_id}`}
                      </p>
                      <p className="text-xs text-gray-500">
                        📧 {ticket.user_email || 'No email'}
                      </p>
                    </div>
                    <div className="flex flex-col gap-2">
                      <span className={`px-2 py-1 rounded text-xs border ${getPriorityColor(ticket.priority)}`}>
                        {ticket.priority}
                      </span>
                      <span className={`px-2 py-1 rounded text-xs border ${getStatusColor(ticket.status)}`}>
                        {ticket.status}
                      </span>
                    </div>
                  </div>
                  <p className="text-sm text-gray-300 line-clamp-2">{ticket.description}</p>
                  
                  {/* Reopen Badge */}
                  {ticket.is_reopened === 'true' && ticket.reopen_count && ticket.reopen_count > 0 && (
                    <div className="mt-2 p-2 bg-red-500/20 border border-red-500/40 rounded-lg">
                      <p className="text-xs text-red-300 font-semibold">
                        🔄 REOPENED #{ticket.reopen_count} - User says: "{ticket.reopen_reason?.substring(0, 60)}{(ticket.reopen_reason?.length || 0) > 60 ? '...' : ''}"
                      </p>
                    </div>
                  )}
                  
                  <div className="flex gap-2 mt-2 flex-wrap">
                    <span className="text-xs px-2 py-1 rounded bg-blue-500/20 text-blue-300">
                      {ticket.category}
                    </span>
                    {ticket.tags.map((tag, idx) => (
                      <span key={idx} className="text-xs px-2 py-1 rounded bg-gray-500/20 text-gray-300">
                        {tag}
                      </span>
                    ))}
                  </div>
                  <p className="text-xs text-gray-500 mt-2">
                    {new Date(ticket.created_at).toLocaleString()}
                  </p>
                </GlassCard>
              </motion.div>
            ))}
          </div>
        </div>

        {/* Right: Ticket Details & Update */}
        <div>
          {selectedTicket ? (
            <GlassCard className="p-6 sticky top-6">
              <h2 className="text-2xl font-bold mb-4">Ticket Details</h2>
              
              <div className="space-y-4 mb-6">
                <div>
                  <label className="text-sm text-gray-400">Ticket ID</label>
                  <p className="text-lg font-semibold">{selectedTicket.ticket_id}</p>
                </div>
                
                <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-3">
                  <label className="text-sm text-blue-400 font-semibold">Submitted By</label>
                  <p className="text-sm mt-1">👤 {selectedTicket.user_username || `User #${selectedTicket.user_id}`}</p>
                  <p className="text-xs text-gray-400">📧 {selectedTicket.user_email || 'No email'}</p>
                </div>
                
                <div>
                  <label className="text-sm text-gray-400">Description</label>
                  <p className="text-sm">{selectedTicket.description}</p>
                </div>
                
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm text-gray-400">Category</label>
                    <p className="text-sm font-semibold">{selectedTicket.category}</p>
                  </div>
                  <div>
                    <label className="text-sm text-gray-400">Priority</label>
                    <p className="text-sm font-semibold">{selectedTicket.priority}</p>
                  </div>
                </div>
                
                <div>
                  <label className="text-sm text-gray-400">Sentiment</label>
                  <p className="text-sm">{selectedTicket.sentiment_level || 'N/A'}</p>
                </div>

                {selectedTicket.resolution && (
                  <div>
                    <label className="text-sm text-gray-400">Current Resolution</label>
                    <p className="text-sm bg-white/5 p-3 rounded whitespace-pre-wrap">{selectedTicket.resolution}</p>
                  </div>
                )}
              </div>

              <div className="border-t border-white/10 pt-6 space-y-4">
                <h3 className="text-xl font-bold text-purple-400">Update Ticket</h3>
                
                <div>
                  <label className="block text-sm font-medium mb-2">Status</label>
                  <select
                    value={newStatus}
                    onChange={(e) => setNewStatus(e.target.value)}
                    className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/20 focus:border-purple-500 focus:outline-none"
                  >
                    <option value="Open">Open</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Resolved">Resolved</option>
                  </select>
                </div>
                
                <div>
                  <label className="block text-sm font-medium mb-2">Admin Response (Optional)</label>
                  <textarea
                    value={adminResponse}
                    onChange={(e) => setAdminResponse(e.target.value)}
                    placeholder="Add your response or resolution notes..."
                    className="w-full px-4 py-2 rounded-lg bg-white/10 border border-white/20 focus:border-purple-500 focus:outline-none min-h-[100px]"
                  />
                </div>
                
                <NeonButton
                  onClick={handleUpdateTicket}
                  disabled={updating || newStatus === selectedTicket.status}
                  className="w-full bg-purple-500/20 border-purple-500/30 hover:bg-purple-500/30"
                >
                  {updating ? 'Updating...' : 'Update Ticket'}
                </NeonButton>
              </div>
            </GlassCard>
          ) : (
            <GlassCard className="p-6 text-center text-gray-400">
              <p>Select a ticket to view details and update</p>
            </GlassCard>
          )}
        </div>
      </div>
    </div>
  );
};

// Made with Bob