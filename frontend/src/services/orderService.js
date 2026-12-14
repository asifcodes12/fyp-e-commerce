// Service: sirf orders ki API calls + backend band ho to demo order browser mein save karna.
import api from './api.js';
import { STORAGE_KEYS } from '../config.js';
export async function createOrder(payload) { const { data } = await api.post('/api/orders', payload); return data; }
export async function getOrders() { const { data } = await api.get('/api/orders'); return data; }
export async function updateOrderStatus(id, status) {
  const { data } = await api.put(`/api/orders/${id}/status`, { status }); return data;
}
export function getLocalOrders() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEYS.orders)) || []; } catch { return []; }
}
export function saveDemoOrder(payload) {
  const local = { _id: 'DEMO-' + Date.now(), ...payload, status: 'Pending', demo: true };
  localStorage.setItem(STORAGE_KEYS.orders, JSON.stringify([local, ...getLocalOrders()]));
  return local;
}
