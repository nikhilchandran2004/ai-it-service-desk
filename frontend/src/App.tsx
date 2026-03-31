import { useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { useAuthStore } from './store/authStore';
import { Login } from './pages/Login';
import { Register } from './pages/Register';
import { Home } from './pages/Home';
import { SubmitTicket } from './pages/SubmitTicket';
import { MyTickets } from './pages/MyTickets';
import { Analytics } from './pages/Analytics';
import { AdminPortal } from './pages/AdminPortal';
import { NeonButton } from './components/ui/NeonButton';

// Protected Route Component
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  return <>{children}</>;
};

// Layout Component with Navigation
const Layout = ({ children }: { children: React.ReactNode }) => {
  const { user, logout, isAdminMode } = useAuthStore();
  
  return (
    <div className="min-h-screen">
      {/* Navigation Bar */}
      <nav className="glass-card sticky top-0 z-50 border-b border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-8">
              <a href="/" className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                🤖 AI Service Desk
              </a>
              <div className="hidden md:flex space-x-4">
                {!isAdminMode && (
                  <>
                    <a href="/" className="text-gray-300 hover:text-white transition-colors">
                      Home
                    </a>
                    <a href="/submit-ticket" className="text-gray-300 hover:text-white transition-colors">
                      Submit Ticket
                    </a>
                    <a href="/my-tickets" className="text-gray-300 hover:text-white transition-colors">
                      My Tickets
                    </a>
                    <a href="/analytics" className="text-gray-300 hover:text-white transition-colors">
                      Analytics
                    </a>
                  </>
                )}
                {isAdminMode && (
                  <a href="/admin" className="text-purple-300 hover:text-purple-200 transition-colors">
                    👑 Admin Portal
                  </a>
                )}
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              {user && (
                <>
                  <span className="text-sm text-gray-400">
                    {isAdminMode ? '👑 Admin' : `👤 ${user.username}`}
                  </span>
                  <NeonButton onClick={logout} className="text-sm">
                    Logout
                  </NeonButton>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>
      
      {/* Main Content */}
      <main>{children}</main>
      
      {/* Footer */}
      <footer className="glass-card mt-12 border-t border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-400">
            <p>🤖 AI-Powered IT Service Desk</p>
            <p className="mt-1">Built with React, FastAPI, and Ollama</p>
          </div>
        </div>
      </footer>
    </div>
  );
};

function App() {
  const checkAuth = useAuthStore((state) => state.checkAuth);
  
  useEffect(() => {
    checkAuth();
  }, [checkAuth]);
  
  return (
    <BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 3000,
          style: {
            background: 'rgba(17, 24, 39, 0.8)',
            backdropFilter: 'blur(10px)',
            color: '#fff',
            border: '1px solid rgba(255, 255, 255, 0.1)',
          },
          success: {
            iconTheme: {
              primary: '#10b981',
              secondary: '#fff',
            },
          },
          error: {
            iconTheme: {
              primary: '#ef4444',
              secondary: '#fff',
            },
          },
        }}
      />
      
      <Routes>
        {/* Public Routes */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        
        {/* Protected Routes */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout>
                <Home />
              </Layout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/submit-ticket"
          element={
            <ProtectedRoute>
              <Layout>
                <SubmitTicket />
              </Layout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/my-tickets"
          element={
            <ProtectedRoute>
              <Layout>
                <MyTickets />
              </Layout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/analytics"
          element={
            <ProtectedRoute>
              <Layout>
                <Analytics />
              </Layout>
            </ProtectedRoute>
          }
        />
        
        {/* Admin Route */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute>
              <Layout>
                <AdminPortal />
              </Layout>
            </ProtectedRoute>
          }
        />
        
        {/* Catch all - redirect to home */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;

// Made with Bob
