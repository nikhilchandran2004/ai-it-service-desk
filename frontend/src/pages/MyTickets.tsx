import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { GlassCard } from '../components/ui/GlassCard';
import { NeonButton } from '../components/ui/NeonButton';
import { motion } from 'framer-motion';
import api from '../services/api';
import toast from 'react-hot-toast';
import SimilarTickets from '../components/SimilarTickets';
import { useAuthStore } from '../store/authStore';

interface SimilarTicket {
  ticket_id: string;
  description: string;
  resolution: string;
  similarity_score: number;
  category?: string;
  priority?: string;
}

interface Ticket {
  id: number;
  ticket_id: string;
  description: string;
  status: string;
  category: string;
  priority: string;
  sentiment_level: string;
  tags: string[];
  resolution: string;
  response_text: string;
  created_at: string;
  updated_at: string;
  reopen_count?: number;
  reopen_reason?: string;
  reopened_at?: string;
  is_reopened?: string;
  similar_incidents?: SimilarTicket[];
  escalation_decision?: string;
  root_cause?: string;
}

export const MyTickets = () => {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('all');
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null);
  const [updating, setUpdating] = useState(false);
  const [showReopenModal, setShowReopenModal] = useState(false);
  const [reopenReason, setReopenReason] = useState('');
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user);
  const isAdmin = user?.is_admin || false;

  useEffect(() => {
    fetchTickets();
  }, []);

  const fetchTickets = async () => {
    try {
      const response = await api.get('/api/tickets/my');
      // Backend returns {total: number, tickets: []}
      setTickets(response.data.tickets || []);
    } catch (error: any) {
      toast.error('Failed to fetch tickets');
      console.error('Fetch error:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    const normalizedStatus = status.toLowerCase().replace(' ', '_');
    switch (normalizedStatus) {
      case 'open': return 'bg-blue-500/20 text-blue-300 border-blue-500/30';
      case 'in_progress': return 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30';
      case 'resolved': return 'bg-green-500/20 text-green-300 border-green-500/30';
      case 'closed': return 'bg-gray-500/20 text-gray-300 border-gray-500/30';
      case 'in progress': return 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30';
      default: return 'bg-gray-500/20 text-gray-300 border-gray-500/30';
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

  const filteredTickets = tickets.filter(ticket => {
    if (filter === 'all') return true;
    // Handle both "In Progress" and "in_progress" formats
    const ticketStatus = ticket.status.toLowerCase().replace(' ', '_');
    const filterStatus = filter.toLowerCase().replace(' ', '_');
    return ticketStatus === filterStatus;
  });

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const updateTicketStatus = async (ticketId: string, newStatus: string, resolution?: string) => {
    setUpdating(true);
    try {
      const payload: any = { status: newStatus };
      if (resolution) {
        payload.resolution = resolution;
      }

      await api.patch(`/api/tickets/${ticketId}`, payload);
      
      toast.success(`Ticket ${newStatus.toLowerCase()}!`);
      
      // Refresh tickets
      await fetchTickets();
      
      // Update selected ticket
      if (selectedTicket && selectedTicket.ticket_id === ticketId) {
        const updatedTicket = tickets.find(t => t.ticket_id === ticketId);
        if (updatedTicket) {
          setSelectedTicket({ ...updatedTicket, status: newStatus, resolution: resolution || updatedTicket.resolution });
        }
      }
    } catch (error: any) {
      toast.error('Failed to update ticket status');
      console.error('Update error:', error);
    } finally {
      setUpdating(false);
    }
  };

  const deleteTicket = async (ticketId: string) => {
    if (!window.confirm('Are you sure you want to delete this ticket? This action cannot be undone.')) {
      return;
    }

    setUpdating(true);
    try {
      await api.delete(`/api/tickets/${ticketId}`);
      toast.success('Ticket deleted successfully');
      
      // Remove from local state
      setTickets(tickets.filter(t => t.ticket_id !== ticketId));
      
      // Clear selection if deleted ticket was selected
      if (selectedTicket && selectedTicket.ticket_id === ticketId) {
        setSelectedTicket(null);
      }
    } catch (error: any) {
      toast.error('Failed to delete ticket');
      console.error('Delete error:', error);
    } finally {
      setUpdating(false);
    }
  };

  const reopenTicket = async () => {
    if (!selectedTicket || !reopenReason.trim()) {
      toast.error('Please provide a reason for reopening');
      return;
    }

    setUpdating(true);
    try {
      console.log('Reopening ticket:', selectedTicket.ticket_id);
      console.log('Reason:', reopenReason);
      
      const response = await api.post(
        `/api/tickets/${selectedTicket.ticket_id}/reopen?reopen_reason=${encodeURIComponent(reopenReason)}`
      );
      
      console.log('Reopen response:', response.data);
      
      toast.success('🔄 Ticket reopened and escalated to CRITICAL priority!');
      
      // Close modal first
      setShowReopenModal(false);
      setReopenReason('');
      
      // Refresh tickets
      await fetchTickets();
      
      // Update selected ticket with fresh data
      const updatedTickets = await api.get('/api/tickets/my');
      const updatedTicket = updatedTickets.data.tickets.find((t: Ticket) => t.ticket_id === selectedTicket.ticket_id);
      if (updatedTicket) {
        setSelectedTicket(updatedTicket);
      }
    } catch (error: any) {
      console.error('Reopen error:', error);
      console.error('Error response:', error.response?.data);
      toast.error(error.response?.data?.detail || 'Failed to reopen ticket. Please try again.');
    } finally {
      setUpdating(false);
    }
  };

  const getAvailableActions = (status: string) => {
    const actions = [];
    
    // Note: In production, only admins/IT staff should be able to change status
    // Users should only be able to view and delete their own tickets
    
    if (status === 'Open') {
      actions.push({ label: 'Mark as Resolved', status: 'Resolved', color: 'green', icon: '✅', needsResolution: true });
    } else if (status === 'In Progress') {
      actions.push({ label: 'Mark as Resolved', status: 'Resolved', color: 'green', icon: '✅', needsResolution: true });
    }
    
    return actions;
  };

  const handleStatusAction = (action: any) => {
    if (action.needsResolution && selectedTicket) {
      const resolution = prompt(
        '✅ How was this issue resolved?\n\n' +
        'Examples:\n' +
        '• "Restarted the service and verified it\'s working"\n' +
        '• "Updated software to version 2.5.0"\n' +
        '• "Reset password and user can now login"\n' +
        '• "Replaced faulty network cable"\n\n' +
        'Enter resolution details:'
      );
      if (resolution && resolution.trim()) {
        updateTicketStatus(selectedTicket.ticket_id, action.status, resolution.trim());
      } else if (resolution !== null) {
        toast.error('Please enter resolution details');
      }
    } else if (selectedTicket) {
      updateTicketStatus(selectedTicket.ticket_id, action.status);
    }
  };

  return (
    <div className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <div className="flex justify-between items-center mb-4">
            <div>
              <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                📋 My Tickets
              </h1>
              <p className="text-gray-300">View and manage your support tickets</p>
            </div>
            <NeonButton onClick={() => navigate('/submit-ticket')}>
              ➕ New Ticket
            </NeonButton>
          </div>

          {/* Filter Buttons */}
          <div className="flex gap-2 flex-wrap">
            {['all', 'open', 'in_progress', 'resolved'].map((status) => (
              <button
                key={status}
                onClick={() => setFilter(status)}
                className={`px-4 py-2 rounded-lg transition-all ${
                  filter === status
                    ? 'bg-blue-500/30 text-blue-300 border border-blue-500/50'
                    : 'bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10'
                }`}
              >
                {status.replace('_', ' ').toUpperCase()}
              </button>
            ))}
          </div>
        </motion.div>

        {loading ? (
          <div className="text-center py-12">
            <div className="animate-pulse">
              <div className="text-6xl mb-4">⏳</div>
              <p className="text-blue-400">Loading tickets...</p>
            </div>
          </div>
        ) : filteredTickets.length === 0 ? (
          <GlassCard className="text-center py-12">
            <div className="text-6xl mb-4">📭</div>
            <p className="text-gray-400 mb-4">No tickets found</p>
            <NeonButton onClick={() => navigate('/submit-ticket')}>
              Create Your First Ticket
            </NeonButton>
          </GlassCard>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Tickets List */}
            <div className="space-y-4">
              {filteredTickets.map((ticket, index) => (
                <motion.div
                  key={ticket.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  onClick={() => setSelectedTicket(ticket)}
                  className="cursor-pointer"
                >
                  <GlassCard
                    className={`transition-all ${
                      selectedTicket?.id === ticket.id
                        ? 'ring-2 ring-blue-500'
                        : 'hover:scale-102'
                    }`}
                  >
                    <div className="flex justify-between items-start mb-3">
                      <h3 className="text-lg font-semibold text-blue-400 flex-1">
                        {ticket.ticket_id}
                      </h3>
                      <span className={`px-3 py-1 rounded-full text-xs border ${getStatusColor(ticket.status)}`}>
                        {ticket.status.replace('_', ' ')}
                      </span>
                    </div>
                    
                    <p className="text-sm text-gray-400 mb-3 line-clamp-2">
                      {ticket.description}
                    </p>
                    
                    <div className="flex items-center gap-4 text-sm">
                      <span className="text-gray-400">
                        📁 {ticket.category}
                      </span>
                      <span className={getPriorityColor(ticket.priority)}>
                        ⚡ {ticket.priority}
                      </span>
                      <span className="text-gray-400">
                        {getSentimentEmoji(ticket.sentiment_level || 'neutral')} {ticket.sentiment_level || 'N/A'}
                      </span>
                    </div>
                    
                    <div className="mt-3 text-xs text-gray-500">
                      Created: {formatDate(ticket.created_at)}
                    </div>
                  </GlassCard>
                </motion.div>
              ))}
            </div>

            {/* Ticket Details */}
            <div className="lg:sticky lg:top-8 h-fit">
              {selectedTicket ? (
                <GlassCard>
                  <h2 className="text-2xl font-bold mb-4 text-purple-400">
                    Ticket Details
                  </h2>
                  
                  <div className="space-y-4">
                    <div>
                      <div className="text-sm text-gray-400 mb-1">Ticket ID</div>
                      <div className="text-lg font-semibold">{selectedTicket.ticket_id}</div>
                    </div>

                    <div>
                      <div className="text-sm text-gray-400 mb-1">Description</div>
                      <div className="text-sm text-gray-300 whitespace-pre-wrap">
                        {selectedTicket.description}
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <div className="text-sm text-gray-400 mb-1">Status</div>
                        <span className={`inline-block px-3 py-1 rounded-full text-xs border ${getStatusColor(selectedTicket.status)}`}>
                          {selectedTicket.status.replace('_', ' ')}
                        </span>
                      </div>
                      <div>
                        <div className="text-sm text-gray-400 mb-1">Priority</div>
                        <div className={`font-semibold ${getPriorityColor(selectedTicket.priority)}`}>
                          {selectedTicket.priority}
                        </div>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <div className="text-sm text-gray-400 mb-1">Category</div>
                        <div className="text-sm">{selectedTicket.category}</div>
                      </div>
                      <div>
                        <div className="text-sm text-gray-400 mb-1">Sentiment</div>
                        <div className="text-sm">
                          {getSentimentEmoji(selectedTicket.sentiment_level || 'neutral')} {selectedTicket.sentiment_level || 'N/A'}
                        </div>
                      </div>
                    </div>

                    {selectedTicket.tags && selectedTicket.tags.length > 0 && (
                      <div>
                        <div className="text-sm text-gray-400 mb-2">Tags</div>
                        <div className="flex flex-wrap gap-2">
                          {selectedTicket.tags.map((tag, index) => (
                            <span
                              key={index}
                              className="px-3 py-1 rounded-full bg-purple-500/20 text-purple-300 text-xs"
                            >
                              {tag}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {selectedTicket.response_text && (
                      <div>
                        <div className="text-sm text-gray-400 mb-2">AI Response</div>
                        <div className="p-3 rounded-lg bg-blue-500/10 border border-blue-500/20 text-sm text-gray-300 whitespace-pre-wrap">
                          {selectedTicket.response_text}
                        </div>
                      </div>
                    )}

                    {selectedTicket.resolution && (
                      <div className="space-y-3">
                        {(() => {
                          // Parse resolution to separate initial resolution and admin responses
                          const resolutionText = selectedTicket.resolution;
                          const parts = resolutionText.split(/\[Admin Response\]:/);
                          
                          return (
                            <>
                              {/* Initial Resolution */}
                              {parts[0] && parts[0].trim() && (
                                <div>
                                  <div className="text-sm text-gray-400 mb-2">💡 Initial Resolution</div>
                                  <div className="p-3 rounded-lg bg-green-500/10 border border-green-500/20 text-sm text-gray-300 whitespace-pre-wrap">
                                    {parts[0].trim()}
                                  </div>
                                </div>
                              )}
                              
                              {/* Admin Responses */}
                              {parts.slice(1).map((response, index) => (
                                <div key={index}>
                                  <div className="text-sm text-purple-400 mb-2 font-semibold flex items-center gap-2">
                                    👨‍💼 Admin Response {parts.length > 2 ? `#${index + 1}` : ''}
                                    <span className="text-xs text-gray-500">
                                      {selectedTicket.is_reopened === 'true' ? '(After Reopen)' : ''}
                                    </span>
                                  </div>
                                  <div className="p-4 rounded-lg bg-purple-500/10 border border-purple-500/30 text-sm text-gray-200 whitespace-pre-wrap shadow-lg">
                                    {response.trim()}
                                  </div>
                                </div>
                              ))}
                            </>
                          );
                        })()}
                      </div>
                    )}

                    {/* Similar Tickets from RAG/ChromaDB */}
                    {selectedTicket.similar_incidents && selectedTicket.similar_incidents.length > 0 && (
                      <SimilarTickets similarTickets={selectedTicket.similar_incidents} />
                    )}

                    {/* Reopen Information */}
                    {selectedTicket.is_reopened === 'true' && selectedTicket.reopen_count && selectedTicket.reopen_count > 0 && (
                      <div className="p-3 rounded-lg bg-red-500/10 border border-red-500/30">
                        <div className="flex items-center gap-2 mb-2">
                          <span className="text-red-400 font-semibold">🔄 Reopened {selectedTicket.reopen_count} time(s)</span>
                        </div>
                        {selectedTicket.reopen_reason && (
                          <div className="text-sm text-gray-300 mt-2">
                            <strong>Reason:</strong> {selectedTicket.reopen_reason}
                          </div>
                        )}
                      </div>
                    )}

                    <div className="pt-4 border-t border-white/10 text-xs text-gray-500">
                      <div>Created: {formatDate(selectedTicket.created_at)}</div>
                      <div>Updated: {formatDate(selectedTicket.updated_at)}</div>
                    </div>

                    {/* Status Update Actions */}
                    <div className="pt-4 border-t border-white/10">
                      <div className="text-sm text-gray-400 mb-3">Quick Actions</div>
                      <div className="flex flex-wrap gap-2">
                        {/* Status Update Buttons - Admin Only */}
                        {isAdmin && getAvailableActions(selectedTicket.status).map((action, index) => (
                          <button
                            key={index}
                            onClick={() => handleStatusAction(action)}
                            disabled={updating}
                            className={`px-4 py-2 rounded-lg transition-all ${
                              updating
                                ? 'bg-gray-500/20 text-gray-500 cursor-not-allowed'
                                : action.color === 'green'
                                ? 'bg-green-500/20 text-green-300 border border-green-500/30 hover:bg-green-500/30'
                                : action.color === 'blue'
                                ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30 hover:bg-blue-500/30'
                                : 'bg-gray-500/20 text-gray-300 border border-gray-500/30 hover:bg-gray-500/30'
                            }`}
                          >
                            {action.icon} {action.label}
                          </button>
                        ))}
                        
                        {/* Reopen Button - Only for Resolved tickets */}
                        {selectedTicket.status === 'Resolved' && !isAdmin && (
                          <button
                            onClick={() => setShowReopenModal(true)}
                            disabled={updating}
                            className={`px-4 py-2 rounded-lg transition-all ${
                              updating
                                ? 'bg-gray-500/20 text-gray-500 cursor-not-allowed'
                                : 'bg-orange-500/20 text-orange-300 border border-orange-500/30 hover:bg-orange-500/30'
                            }`}
                          >
                            🔄 Issue Not Resolved
                          </button>
                        )}
                        
                        {/* Delete Button - Always Available */}
                        <button
                          onClick={() => deleteTicket(selectedTicket.ticket_id)}
                          disabled={updating}
                          className={`px-4 py-2 rounded-lg transition-all ${
                            updating
                              ? 'bg-gray-500/20 text-gray-500 cursor-not-allowed'
                              : 'bg-red-500/20 text-red-300 border border-red-500/30 hover:bg-red-500/30'
                          }`}
                        >
                          🗑️ Delete Ticket
                        </button>
                        
                        {/* Admin Badge */}
                        {isAdmin && (
                          <div className="w-full mt-2 text-xs text-purple-400">
                            👑 Admin Mode: You can update ticket status
                          </div>
                        )}
                      </div>
                      {updating && (
                        <div className="mt-2 text-xs text-blue-400 animate-pulse">
                          Updating ticket status...
                        </div>
                      )}
                    </div>
                  </div>
                </GlassCard>
              ) : (
                <GlassCard className="text-center py-12">
                  <div className="text-6xl mb-4">👈</div>
                  <p className="text-gray-400">Select a ticket to view details</p>
                </GlassCard>
              )}
            </div>
          </div>
        )}

        {/* Reopen Ticket Modal */}
        {showReopenModal && selectedTicket && (
          <div className="fixed inset-0 bg-black/70 backdrop-blur-sm flex items-center justify-center z-50 p-4">
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              className="bg-gradient-to-br from-gray-900 to-gray-800 rounded-2xl p-6 max-w-lg w-full border border-orange-500/30 shadow-2xl"
            >
              <h2 className="text-2xl font-bold mb-4 text-orange-400">
                🔄 Reopen Ticket
              </h2>
              
              <div className="mb-4 p-3 bg-yellow-500/10 border border-yellow-500/30 rounded-lg">
                <p className="text-sm text-yellow-300">
                  ⚠️ <strong>Important:</strong> Reopening this ticket will:
                </p>
                <ul className="text-sm text-gray-300 mt-2 ml-4 list-disc space-y-1">
                  <li>Escalate priority to <strong className="text-red-400">CRITICAL</strong></li>
                  <li>Notify admin team immediately via email</li>
                  <li>Move ticket to top of admin queue</li>
                  <li>Require admin to provide a new solution</li>
                </ul>
              </div>

              <div className="mb-4">
                <label className="block text-sm text-gray-400 mb-2">
                  Why didn't the previous solution work? <span className="text-red-400">*</span>
                </label>
                <textarea
                  value={reopenReason}
                  onChange={(e) => setReopenReason(e.target.value)}
                  placeholder="Example: The issue still persists after following the resolution steps. When I try to connect to VPN, it still times out after 10 minutes..."
                  className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-orange-500/50 min-h-[120px]"
                  disabled={updating}
                />
                <p className="text-xs text-gray-500 mt-1">
                  Be specific about what's not working. This helps admin provide a better solution.
                </p>
              </div>

              <div className="flex gap-3">
                <button
                  onClick={() => {
                    setShowReopenModal(false);
                    setReopenReason('');
                  }}
                  disabled={updating}
                  className="flex-1 px-4 py-2 bg-gray-500/20 text-gray-300 rounded-lg hover:bg-gray-500/30 transition-all disabled:opacity-50"
                >
                  Cancel
                </button>
                <button
                  onClick={reopenTicket}
                  disabled={updating || !reopenReason.trim()}
                  className="flex-1 px-4 py-2 bg-orange-500/20 text-orange-300 border border-orange-500/30 rounded-lg hover:bg-orange-500/30 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {updating ? '⏳ Reopening...' : '🔄 Reopen Ticket'}
                </button>
              </div>
            </motion.div>
          </div>
        )}
      </div>
    </div>
  );
};

// Made with Bob
