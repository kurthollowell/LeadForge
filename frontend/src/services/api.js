import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8001/api/v1';
const API_KEY = process.env.REACT_APP_API_KEY || 'LF_DEV_KEY_CHANGE_ME';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json', 'X-API-KEY': API_KEY },
});

// Attach JWT if logged in
api.interceptors.request.use((cfg) => {
  const token = localStorage.getItem('lf_token');
  if (token) cfg.headers['Authorization'] = `Bearer ${token}`;
  return cfg;
});

// ---- Auth ----
export const register = (email, password, name) =>
  api.post('/auth/register', { email, password, name }).then(r => r.data);
export const login = (email, password) =>
  api.post('/auth/login', { email, password }).then(r => r.data);
export const me = () => api.get('/auth/me').then(r => r.data);

// ---- Industries ----
export const getIndustries = () =>
  api.get('/industries').then(r => r.data);

// ---- Leads ----
export const discoverLeads = (location, radius, industry, minRating, maxResults) =>
  api.post('/leads/discover', { location, radius_meters: radius, industry, min_rating: minRating, max_results: maxResults }).then(r => r.data);

export const listLeads = (params = {}) =>
  api.get('/leads', { params }).then(r => r.data);

export const getLead = (id) =>
  api.get(`/leads/${id}`).then(r => r.data);

export const updateLead = (id, data) =>
  api.put(`/leads/${id}`, data).then(r => r.data);

export const deleteLead = (id) =>
  api.delete(`/leads/${id}`).then(r => r.data);

export const enrichLead = (id) =>
  api.post(`/leads/${id}/enrich`).then(r => r.data);

// ---- Monitor ----
export const scanNewBusinesses = (sinceDays = 7, state = 'CO') =>
  api.post(`/monitor/scan?since_days=${sinceDays}&state=${state}`).then(r => r.data);

// ---- Email ----
export const generateEmail = (businessId, tone = 'professional') =>
  api.post('/email/generate', { business_id: businessId, tone }).then(r => r.data);

export const sendEmail = (businessId, toEmail, subject, body) =>
  api.post('/email/send', { business_id: businessId, to_email: toEmail, subject, body }).then(r => r.data);

export const emailHistory = (businessId) =>
  api.get('/email/history', { params: { business_id: businessId } }).then(r => r.data);

// ---- Dashboard ----
export const getDashboard = () =>
  api.get('/dashboard').then(r => r.data);

export default api;
