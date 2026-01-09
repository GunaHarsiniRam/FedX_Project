import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getProfile: () => api.get('/auth/profile'),
};

export const caseAPI = {
  getCases: (params = {}) => api.get('/cases', { params }),
  createCase: (caseData) => api.post('/cases', caseData),
  getCase: (id) => api.get(`/cases/${id}`),
  updateCase: (id, data) => api.put(`/cases/${id}/update`, data),
  getPrioritizedCases: () => api.get('/cases/prioritized'),
  getCaseAudit: (id) => api.get(`/cases/${id}/audit`),
};

export const dashboardAPI = {
  getAdminDashboard: () => api.get('/dashboard/admin'),
  getDCADashboard: () => api.get('/dashboard/dca'),
  getDCAsPerformance: () => api.get('/dashboard/dcas'),
  getAnalytics: () => api.get('/dashboard/analytics'),
};

export const aiAPI = {
  predictRecovery: (data) => api.post('/ai/predict', data),
  prioritizeCases: (data) => api.post('/ai/prioritize', data),
  getRecommendation: (data) => api.post('/ai/recommend', data),
  getSLAStatus: (data) => api.post('/ai/sla-status', data),
  getModelInfo: () => api.get('/ai/model-info'),
};

export default api;