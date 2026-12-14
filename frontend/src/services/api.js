// Service (base): sirf backend se baat karne wala axios instance.
// Konsi API call karni hai, ye auth/product/order services batati hain.
import axios from 'axios';
import { API_URL, STORAGE_KEYS } from '../config.js';
const api = axios.create({ baseURL: API_URL, timeout: 8000 });
api.interceptors.request.use((config) => {
  const token = localStorage.getItem(STORAGE_KEYS.token);
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
export default api;
