import { create } from 'zustand';
import api from '../services/api';

interface User {
  id: number;
  email: string;
  username: string;
  full_name: string | null;
  is_admin: boolean;
  is_active: boolean;
}

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isAdminMode: boolean;
  login: (username: string, password: string) => Promise<void>;
  adminLogin: (password: string) => Promise<void>;
  register: (data: any) => Promise<void>;
  logout: () => void;
  checkAuth: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: !!localStorage.getItem('token'),
  isAdminMode: localStorage.getItem('adminMode') === 'true',

  login: async (username, password) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    const response = await api.post('/api/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    
    const { access_token } = response.data;
    localStorage.setItem('token', access_token);
    
    // Set token in axios default headers immediately
    api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
    
    // Get user info
    const userResponse = await api.get('/api/auth/me');
    set({
      token: access_token,
      user: userResponse.data,
      isAuthenticated: true
    });
  },

  adminLogin: async (password: string) => {
    const response = await api.post('/api/auth/admin-login', { password });
    
    const { access_token } = response.data;
    localStorage.setItem('token', access_token);
    localStorage.setItem('adminMode', 'true');
    
    // Set token in axios default headers
    api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;
    
    // Set admin user (special admin user object)
    set({
      token: access_token,
      user: {
        id: 0,
        email: 'admin@system',
        username: 'Admin',
        full_name: 'System Administrator',
        is_admin: true,
        is_active: true
      },
      isAuthenticated: true,
      isAdminMode: true
    });
  },

  register: async (data) => {
    await api.post('/api/auth/register', data);
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('adminMode');
    set({ user: null, token: null, isAuthenticated: false, isAdminMode: false });
  },

  checkAuth: async () => {
    const token = localStorage.getItem('token');
    if (!token) {
      set({ isAuthenticated: false });
      return;
    }
    
    try {
      const response = await api.get('/api/auth/me');
      set({ user: response.data, isAuthenticated: true });
    } catch {
      localStorage.removeItem('token');
      set({ user: null, token: null, isAuthenticated: false });
    }
  },
}));

// Made with Bob
