// Admin navigation: every button navigates explicitly (no dead links).
import { useLocation, useNavigate } from 'react-router-dom';
import { logout } from '../../services/authService.js';

const ITEMS = [
  { label: 'Dashboard', to: '/admin' },
  { label: 'Products', to: '/admin/products' },
  { label: 'Orders', to: '/admin/orders' },
  { label: 'View Store', to: '/' },
];

export default function AdminNav() {
  const navigate = useNavigate();
  const { pathname } = useLocation();

  function go(to) {
    navigate(to);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function handleLogout() {
    logout();
    navigate('/', { replace: true });
    window.scrollTo({ top: 0 });
  }

  return (
    <nav className="row admin-nav" aria-label="Admin">
      {ITEMS.map((item) => (
        <button
          key={item.to}
          type="button"
          className={'chip admin-chip' + (pathname === item.to ? ' active' : '')}
          aria-current={pathname === item.to ? 'page' : undefined}
          onClick={() => go(item.to)}
        >
          {item.label}
        </button>
      ))}
      <button type="button" className="chip admin-chip" onClick={handleLogout}>
        Logout
      </button>
    </nav>
  );
}
