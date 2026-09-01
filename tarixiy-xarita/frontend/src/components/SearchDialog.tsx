/**
 * Global qidiruv oynasi (Ctrl/Cmd + K).
 *
 * Natijalar turlarga ajratiladi: davlatlar, tarixiy shaxslar, voqealar,
 * maqolalar va davrlar. Klaviatura bilan to'liq boshqariladi.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ApiError, api } from '../lib/api';
import type { SearchHit, SearchResponse } from '../lib/types';
import { truncate } from '../lib/format';
import { Loading } from './States';

const GROUPS: { key: keyof Omit<SearchResponse, 'query' | 'total'>; label: string }[] = [
  { key: 'countries', label: 'Davlatlar' },
  { key: 'figures', label: 'Tarixiy shaxslar' },
  { key: 'events', label: 'Tarixiy voqealar' },
  { key: 'articles', label: 'Maqolalar' },
  { key: 'periods', label: 'Tarixiy davrlar' },
];

interface Props {
  open: boolean;
  onClose: () => void;
  onPick: (hit: SearchHit) => void;
}

export function SearchDialog({ open, onClose, onPick }: Props) {
  const [query, setQuery] = useState('');
  const [result, setResult] = useState<SearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [cursor, setCursor] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  const flat = useMemo(() => {
    if (!result) return [] as SearchHit[];
    return GROUPS.flatMap((group) => result[group.key]);
  }, [result]);

  useEffect(() => {
    if (open) {
      setCursor(0);
      // Oyna ochilganda kiritish maydoni darhol fokusda bo'lsin.
      const timer = window.setTimeout(() => inputRef.current?.focus(), 30);
      return () => window.clearTimeout(timer);
    }
    setQuery('');
    setResult(null);
    setError(null);
    return undefined;
  }, [open]);

  // Qidiruv debounce bilan — har bir harfda so'rov yuborilmaydi.
  useEffect(() => {
    if (!open) return undefined;
    const term = query.trim();
    if (term.length < 2) {
      setResult(null);
      setLoading(false);
      return undefined;
    }
    setLoading(true);
    const timer = window.setTimeout(() => {
      api
        .search(term)
        .then((value) => {
          setResult(value);
          setError(null);
          setCursor(0);
        })
        .catch((cause: unknown) => {
          setError(cause instanceof ApiError ? cause.message : 'Qidiruvda xatolik yuz berdi.');
          setResult(null);
        })
        .finally(() => setLoading(false));
    }, 220);
    return () => window.clearTimeout(timer);
  }, [query, open]);

  const pick = useCallback(
    (hit: SearchHit) => {
      onPick(hit);
      onClose();
    },
    [onPick, onClose],
  );

  const onKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'Escape') {
      event.preventDefault();
      onClose();
    } else if (event.key === 'ArrowDown') {
      event.preventDefault();
      setCursor((value) => Math.min(value + 1, Math.max(flat.length - 1, 0)));
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      setCursor((value) => Math.max(value - 1, 0));
    } else if (event.key === 'Enter' && flat[cursor]) {
      event.preventDefault();
      pick(flat[cursor]);
    }
  };

  if (!open) return null;

  let index = -1;

  return (
    <div className="search" role="dialog" aria-modal="true" aria-label="Qidiruv" onKeyDown={onKeyDown}>
      <div className="search__backdrop" onClick={onClose} />
      <div className="search__panel">
        <div className="search__field">
          <span aria-hidden="true">⌕</span>
          <input
            ref={inputRef}
            type="search"
            value={query}
            placeholder="Davlat, shaxs yoki voqea nomini yozing…"
            onChange={(event) => setQuery(event.target.value)}
            aria-label="Qidiruv soʻrovi"
          />
          <kbd>Esc</kbd>
        </div>

        <div className="search__results">
          {loading ? <Loading label="Qidirilmoqda…" /> : null}
          {error ? <p className="search__message">{error}</p> : null}
          {!loading && !error && query.trim().length < 2 ? (
            <p className="search__message">
              Kamida ikki harf kiriting. Masalan: <em>Amir Temur</em>, <em>Misr</em>,{' '}
              <em>Usmonlilar</em>.
            </p>
          ) : null}
          {!loading && result && result.total === 0 ? (
            <p className="search__message">Hech narsa topilmadi.</p>
          ) : null}

          {result
            ? GROUPS.map((group) => {
                const hits = result[group.key];
                if (hits.length === 0) return null;
                return (
                  <section key={group.key} className="search__group">
                    <h3>{group.label}</h3>
                    <ul>
                      {hits.map((hit) => {
                        index += 1;
                        const active = index === cursor;
                        const position = index;
                        return (
                          <li key={`${hit.kind}-${hit.id}`}>
                            <button
                              type="button"
                              className={`search__hit${active ? ' search__hit--active' : ''}`}
                              onMouseEnter={() => setCursor(position)}
                              onClick={() => pick(hit)}
                            >
                              <span className="search__hit-title">{hit.title}</span>
                              <span className="search__hit-meta">
                                {[hit.subtitle, hit.country_name, hit.year_label]
                                  .filter(Boolean)
                                  .join(' · ')}
                              </span>
                              {hit.snippet ? (
                                <span className="search__hit-snippet">
                                  {truncate(hit.snippet, 120)}
                                </span>
                              ) : null}
                            </button>
                          </li>
                        );
                      })}
                    </ul>
                  </section>
                );
              })
            : null}
        </div>

        <footer className="search__footer">
          <span>
            <kbd>↑</kbd> <kbd>↓</kbd> tanlash
          </span>
          <span>
            <kbd>Enter</kbd> ochish
          </span>
        </footer>
      </div>
    </div>
  );
}
