/** Admin panel karkasi: yon menyu va kontent maydoni. */

import { useEffect } from 'react';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../../state/auth';
import { useUiStore } from '../../state/store';

const NAV = [
  { to: '/admin', label: 'Boshqaruv paneli', end: true },
  { to: '/admin/davlatlar', label: 'Davlatlar' },
  { to: '/admin/davrlar', label: 'Tarixiy davrlar' },
  { to: '/admin/voqealar', label: 'Tarixiy voqealar' },
  { to: '/admin/shaxslar', label: 'Tarixiy shaxslar' },
  { to: '/admin/maqolalar', label: 'Maqolalar' },
  { to: '/admin/rasmlar', label: 'Rasmlar' },
  { to: '/admin/manbalar', label: 'Manbalar' },
  { to: '/admin/kategoriyalar', label: 'Kategoriyalar' },
  { to: '/admin/qatlamlar', label: 'Xarita qatlamlari' },
];

export default function AdminLayout() {
  const { user, logout, isAdmin } = useAuth();
  const { theme } = useUiStore();
  const navigate = useNavigate();

  // Admin panel doim o'z mavzusida ochiladi (projektor rejimi bu yerda kerak emas).
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.body.dataset.theme = theme;
    document.documentElement.dataset.mode = 'student';
    document.body.dataset.mode = 'student';
    document.title = 'Admin panel — TARIXIY XARITA';
  }, [theme]);

  const items = isAdmin
    ? [...NAV, { to: '/admin/foydalanuvchilar', label: 'Foydalanuvchilar' }, { to: '/admin/sozlamalar', label: 'Sozlamalar' }]
    : [...NAV, { to: '/admin/sozlamalar', label: 'Sozlamalar' }];

  return (
    <div className="admin">
      <aside className="admin__sidebar">
        <div className="admin__brand">
          <span className="topbar__mark" aria-hidden="true" />
          <div>
            <strong>TARIXIY XARITA</strong>
            <span>Admin panel</span>
          </div>
        </div>

        <nav className="admin__nav" aria-label="Admin boʻlimlari">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={'end' in item ? item.end : false}
              className={({ isActive }) => `admin__nav-link${isActive ? ' admin__nav-link--active' : ''}`}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="admin__user">
          <span className="admin__user-name">{user?.full_name || user?.username}</span>
          <span className="admin__user-role">
            {user?.role === 'admin' ? 'Administrator' : user?.role === 'editor' ? 'Muharrir' : 'Kuzatuvchi'}
          </span>
          <div className="admin__user-actions">
            <Link className="btn btn--ghost" to="/">
              Xarita
            </Link>
            <button
              type="button"
              className="btn btn--ghost"
              onClick={() => {
                logout();
                navigate('/admin/kirish', { replace: true });
              }}
            >
              Chiqish
            </button>
          </div>
        </div>
      </aside>

      <main className="admin__main">
        <Outlet />
      </main>
    </div>
  );
}
