// Hook: component ko current user dena, baghair storage ki detail jaane.
import { currentUser, logout } from '../services/authService.js';
export function useAuth() {
  const user = currentUser();
  return { user, isAdmin: user?.role === 'admin', logout };
}
