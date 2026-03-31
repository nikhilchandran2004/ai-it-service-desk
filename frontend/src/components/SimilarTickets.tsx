import { motion } from 'framer-motion';

interface SimilarTicket {
  ticket_id: string;
  description: string;
  resolution: string;
  similarity_score: number;
  category?: string;
  priority?: string;
}

interface SimilarTicketsProps {
  similarTickets: SimilarTicket[];
}

const SimilarTickets = ({ similarTickets }: SimilarTicketsProps) => {
  if (!similarTickets || similarTickets.length === 0) {
    return null;
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="mt-6"
    >
      <div className="bg-gradient-to-r from-purple-50 to-blue-50 rounded-xl p-6 border border-purple-200 shadow-lg">
        <div className="flex items-center gap-3 mb-4">
          <div className="p-2 bg-purple-500 rounded-lg">
            <svg
              className="w-6 h-6 text-white"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"
              />
            </svg>
          </div>
          <div>
            <h3 className="text-xl font-bold text-gray-800">
              📚 Similar Resolved Tickets
            </h3>
            <p className="text-sm text-gray-600">
              Found {similarTickets.length} similar issue{similarTickets.length !== 1 ? 's' : ''} from our knowledge base
            </p>
          </div>
        </div>

        <div className="space-y-4">
          {similarTickets.map((ticket, idx) => (
            <motion.div
              key={ticket.ticket_id || idx}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3, delay: idx * 0.1 }}
              className="bg-white rounded-lg p-4 border border-gray-200 hover:border-purple-300 hover:shadow-md transition-all duration-200"
            >
              {/* Header */}
              <div className="flex justify-between items-start mb-3">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono text-gray-500 bg-gray-100 px-2 py-1 rounded">
                    #{ticket.ticket_id}
                  </span>
                  {ticket.category && (
                    <span className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                      {ticket.category}
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-1">
                  <div className="relative w-16 h-16">
                    <svg className="w-16 h-16 transform -rotate-90">
                      <circle
                        cx="32"
                        cy="32"
                        r="28"
                        stroke="#e5e7eb"
                        strokeWidth="4"
                        fill="none"
                      />
                      <circle
                        cx="32"
                        cy="32"
                        r="28"
                        stroke={
                          ticket.similarity_score >= 0.8
                            ? '#10b981'
                            : ticket.similarity_score >= 0.6
                            ? '#f59e0b'
                            : '#6366f1'
                        }
                        strokeWidth="4"
                        fill="none"
                        strokeDasharray={`${ticket.similarity_score * 175.93} 175.93`}
                        strokeLinecap="round"
                      />
                    </svg>
                    <div className="absolute inset-0 flex items-center justify-center">
                      <span className="text-xs font-bold text-gray-700">
                        {(ticket.similarity_score * 100).toFixed(0)}%
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Description */}
              <div className="mb-3">
                <p className="text-sm text-gray-700 leading-relaxed">
                  {ticket.description}
                </p>
              </div>

              {/* Resolution */}
              <div className="bg-gradient-to-r from-green-50 to-emerald-50 p-3 rounded-lg border border-green-200">
                <div className="flex items-start gap-2">
                  <svg
                    className="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                    />
                  </svg>
                  <div className="flex-1">
                    <p className="text-xs font-semibold text-green-800 mb-1">
                      ✅ Solution Applied:
                    </p>
                    <p className="text-sm text-gray-700 whitespace-pre-wrap">
                      {ticket.resolution}
                    </p>
                  </div>
                </div>
              </div>

              {/* Match Quality Indicator */}
              <div className="mt-3 flex items-center gap-2 text-xs text-gray-500">
                <svg
                  className="w-4 h-4"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
                <span>
                  {ticket.similarity_score >= 0.8
                    ? 'Highly similar - This solution likely applies to your issue'
                    : ticket.similarity_score >= 0.6
                    ? 'Moderately similar - May provide useful insights'
                    : 'Somewhat similar - Consider as reference'}
                </span>
              </div>
            </motion.div>
          ))}
        </div>

        {/* RAG Info Footer */}
        <div className="mt-4 pt-4 border-t border-purple-200">
          <div className="flex items-center gap-2 text-xs text-gray-600">
            <svg
              className="w-4 h-4 text-purple-500"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
              />
            </svg>
            <span>
              Powered by <strong>ChromaDB RAG</strong> - Semantic similarity search using AI embeddings
            </span>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default SimilarTickets;

// Made with Bob
