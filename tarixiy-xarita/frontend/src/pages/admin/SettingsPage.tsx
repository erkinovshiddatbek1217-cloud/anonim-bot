/** Sayt sozlamalari. */

import { useEffect, useState } from 'react';
import { ApiError, api } from '../../lib/api';
import { ErrorState, Loading } from '../../components/States';
import { TextField } from '../../components/admin/Fields';
import { useUiStore } from '../../state/store';

const EDITABLE: { key: string; label: string; hint?: string }[] = [
  { key: 'site_title', label: 'Sayt nomi' },
  { key: 'site_subtitle', label: 'Qisqa izoh' },
  { key: 'author', label: 'Muallif' },
  { key: 'footer_note', label: 'Pastki qism matni' },
];

export default function SettingsPage() {
  const [values, setValues] = useState<Record<string, string> | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [saving, setSaving] = useState(false);
  const { theme, setTheme, projection, setProjection } = useUiStore();

  const load = () => {
    setError(null);
    api.settings
      .read()
      .then((data) => {
        const next: Record<string, string> = {};
        for (const item of EDITABLE) next[item.key] = String(data[item.key] ?? '');
        setValues(next);
      })
      .catch((cause: unknown) =>
        setError(cause instanceof ApiError ? cause.message : 'Sozlamalarni yuklab boʻlmadi.'),
      );
  };

  useEffect(load, []);

  const save = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!values) return;
    setSaving(true);
    setError(null);
    try {
      for (const item of EDITABLE) {
        await api.settings.write(item.key, values[item.key]);
      }
      setSaved(true);
    } catch (cause: unknown) {
      setError(cause instanceof ApiError ? cause.message : 'Saqlab boʻlmadi.');
    } finally {
      setSaving(false);
    }
  };

  if (error && !values) return <ErrorState message={error} onRetry={load} />;
  if (!values) return <Loading />;

  return (
    <div className="admin-page">
      <header className="admin-page__head">
        <div>
          <h2>Sozlamalar</h2>
          <p className="admin-page__description">
            Interfeys matnlari va standart koʻrinish. Mavzu hamda proyeksiya tanlovi shu
            brauzerda eslab qolinadi.
          </p>
        </div>
      </header>

      <form className="admin-form" onSubmit={save}>
        <h3>Sayt maʼlumotlari</h3>
        <div className="admin-form__grid">
          {EDITABLE.map((item) => (
            <TextField
              key={item.key}
              id={`setting-${item.key}`}
              label={item.label}
              hint={item.hint}
              value={values[item.key]}
              onChange={(value) => {
                setSaved(false);
                setValues((current) => ({ ...(current ?? {}), [item.key]: value }));
              }}
            />
          ))}
        </div>

        {error ? <p className="admin-form__error">{error}</p> : null}
        {saved ? <p className="admin-form__success">Saqlandi.</p> : null}

        <div className="admin-form__actions">
          <button type="submit" className="btn btn--primary" disabled={saving}>
            {saving ? 'Saqlanmoqda…' : 'Saqlash'}
          </button>
        </div>
      </form>

      <section className="admin-form">
        <h3>Koʻrinish</h3>
        <div className="admin-form__row">
          <span>Mavzu</span>
          <div className="filters">
            <button
              type="button"
              className={`chip${theme === 'dark' ? ' chip--active' : ''}`}
              onClick={() => setTheme('dark')}
            >
              Qorongʻi
            </button>
            <button
              type="button"
              className={`chip${theme === 'light' ? ' chip--active' : ''}`}
              onClick={() => setTheme('light')}
            >
              Yorugʻ
            </button>
          </div>
        </div>
        <div className="admin-form__row">
          <span>Standart xarita</span>
          <div className="filters">
            <button
              type="button"
              className={`chip${projection === 'naturalEarth' ? ' chip--active' : ''}`}
              onClick={() => setProjection('naturalEarth')}
            >
              Tekis xarita
            </button>
            <button
              type="button"
              className={`chip${projection === 'globe' ? ' chip--active' : ''}`}
              onClick={() => setProjection('globe')}
            >
              Globus
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}
