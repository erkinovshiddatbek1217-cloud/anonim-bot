/** Davlatlar ro'yxati va yangi davlat yaratish. */

import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { ApiError, api } from '../../lib/api';
import type { CountrySummary } from '../../lib/types';
import { EmptyState, ErrorState, Loading } from '../../components/States';
import { TextField } from '../../components/admin/Fields';

export default function CountriesPage() {
  const [countries, setCountries] = useState<CountrySummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState('');
  const [creating, setCreating] = useState(false);
  const [draft, setDraft] = useState({ name: '', map_id: '', capital: '', currency: '' });
  const [formError, setFormError] = useState<string | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    api.countries
      .list()
      .then(setCountries)
      .catch((cause: unknown) =>
        setError(cause instanceof ApiError ? cause.message : 'Roʻyxatni yuklab boʻlmadi.'),
      )
      .finally(() => setLoading(false));
  }, []);

  useEffect(load, [load]);

  const filtered = useMemo(() => {
    const term = query.trim().toLowerCase();
    if (!term) return countries;
    return countries.filter(
      (country) =>
        country.name.toLowerCase().includes(term) ||
        (country.name_en ?? '').toLowerCase().includes(term) ||
        (country.capital ?? '').toLowerCase().includes(term),
    );
  }, [countries, query]);

  const create = async (event: React.FormEvent) => {
    event.preventDefault();
    setFormError(null);
    try {
      await api.countries.create({
        name: draft.name,
        map_id: draft.map_id,
        capital: draft.capital || null,
        currency: draft.currency || null,
      });
      setDraft({ name: '', map_id: '', capital: '', currency: '' });
      setCreating(false);
      load();
    } catch (cause: unknown) {
      setFormError(cause instanceof ApiError ? cause.message : 'Davlatni yaratib boʻlmadi.');
    }
  };

  return (
    <div className="admin-page">
      <header className="admin-page__head">
        <div>
          <h2>Davlatlar</h2>
          <p className="admin-page__description">
            Jami {countries.length} ta yozuv. Xaritadagi hudud bilan bogʻlanish uchun
            “Xarita kodi” (ISO 3166-1 raqamli kod, masalan 860) ishlatiladi.
          </p>
        </div>
        <div className="admin-page__head-actions">
          <input
            className="input input--narrow"
            type="search"
            placeholder="Qidirish…"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            aria-label="Davlatlar orasidan qidirish"
          />
          <button type="button" className="btn btn--primary" onClick={() => setCreating((v) => !v)}>
            + Davlat
          </button>
        </div>
      </header>

      {creating ? (
        <form className="admin-form" onSubmit={create}>
          <h3>Yangi davlat</h3>
          <div className="admin-form__grid">
            <TextField
              id="country-name"
              label="Nomi"
              required
              value={draft.name}
              onChange={(value) => setDraft((d) => ({ ...d, name: value }))}
            />
            <TextField
              id="country-map-id"
              label="Xarita kodi"
              required
              hint="TopoJSON obyekti kaliti — ISO 3166-1 raqamli kod (masalan 860)."
              value={draft.map_id}
              onChange={(value) => setDraft((d) => ({ ...d, map_id: value }))}
            />
            <TextField
              id="country-capital"
              label="Poytaxt"
              value={draft.capital}
              onChange={(value) => setDraft((d) => ({ ...d, capital: value }))}
            />
            <TextField
              id="country-currency"
              label="Pul birligi"
              value={draft.currency}
              onChange={(value) => setDraft((d) => ({ ...d, currency: value }))}
            />
          </div>
          {formError ? <p className="admin-form__error">{formError}</p> : null}
          <div className="admin-form__actions">
            <button type="submit" className="btn btn--primary">
              Yaratish
            </button>
            <button type="button" className="btn btn--ghost" onClick={() => setCreating(false)}>
              Bekor qilish
            </button>
          </div>
        </form>
      ) : null}

      {loading ? (
        <Loading />
      ) : error ? (
        <ErrorState message={error} onRetry={load} />
      ) : filtered.length === 0 ? (
        <EmptyState title="Topilmadi" description="Qidiruv shartiga mos davlat yoʻq." />
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Bayroq</th>
                <th>Nomi</th>
                <th>Poytaxt</th>
                <th>Qitʼa</th>
                <th>Kod</th>
                <th>Kontent</th>
                <th aria-label="Amallar" />
              </tr>
            </thead>
            <tbody>
              {filtered.map((country) => (
                <tr key={country.id}>
                  <td className="table__flag">{country.flag_emoji ?? '—'}</td>
                  <td>
                    <Link to={`/admin/davlatlar/${country.id}`}>{country.name}</Link>
                  </td>
                  <td>{country.capital ?? '—'}</td>
                  <td>{country.continent ?? '—'}</td>
                  <td>{country.map_id}</td>
                  <td>
                    {country.has_content ? (
                      <span className="badge badge--ok">bor</span>
                    ) : (
                      <span className="badge">yoʻq</span>
                    )}
                  </td>
                  <td className="table__actions">
                    <Link className="btn btn--ghost" to={`/admin/davlatlar/${country.id}`}>
                      Tahrirlash
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
