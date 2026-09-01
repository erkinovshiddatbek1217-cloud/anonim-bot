/** Administrator kirish sahifasi. */

import { useEffect, useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { ApiError } from '../../lib/api';
import { useAuth } from '../../state/auth';

export default function AdminLoginPage() {
  const { login, user, loading } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    document.title = 'Kirish — TARIXIY XARITA';
  }, []);

  if (!loading && user) return <Navigate to="/admin" replace />;

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(username.trim(), password);
      navigate('/admin', { replace: true });
    } catch (cause: unknown) {
      setError(cause instanceof ApiError ? cause.message : 'Kirishda xatolik yuz berdi.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="login">
      <form className="login__card" onSubmit={submit}>
        <span className="eyebrow">Tarixiy xarita</span>
        <h1>Admin panelga kirish</h1>
        <p className="login__hint">Kontentni tahrirlash uchun hisobingiz bilan kiring.</p>

        <label className="field__label" htmlFor="login-username">
          Login
        </label>
        <input
          id="login-username"
          className="input"
          value={username}
          autoComplete="username"
          required
          onChange={(event) => setUsername(event.target.value)}
        />

        <label className="field__label" htmlFor="login-password">
          Parol
        </label>
        <input
          id="login-password"
          className="input"
          type="password"
          value={password}
          autoComplete="current-password"
          required
          onChange={(event) => setPassword(event.target.value)}
        />

        {error ? (
          <p className="admin-form__error" role="alert">
            {error}
          </p>
        ) : null}

        <button type="submit" className="btn btn--primary login__submit" disabled={busy}>
          {busy ? 'Tekshirilmoqda…' : 'Kirish'}
        </button>

        <Link className="login__back" to="/">
          ← Xaritaga qaytish
        </Link>
      </form>
    </div>
  );
}
