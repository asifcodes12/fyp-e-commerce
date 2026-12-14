// Service: sirf login/register/logout aur current user. Page ko API ki detail nahi pata.
import api from './api.js';
import { STORAGE_KEYS } from '../config.js';
function saveSession(data) {
  localStorage.setItem(STORAGE_KEYS.token, data.token);
  localStorage.setItem(STORAGE_KEYS.user, JSON.stringify(data.user));
  return data.user;
}
export async function login(form) { const { data } = await api.post('/api/auth/login', form); return saveSession(data); }
export async function register(form) { const { data } = await api.post('/api/auth/register', form); return saveSession(data); }
export function logout() {
  localStorage.removeItem(STORAGE_KEYS.token);
  localStorage.removeItem(STORAGE_KEYS.user);
}
export function currentUser() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEYS.user)); } catch { return null; }
}
