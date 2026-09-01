/** Boshqaruv paneli — umumiy statistika va tezkor havolalar. */

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ApiError, api } from '../../lib/api';
import type { Stats } from '../../lib/types';
import { ErrorState, Loading } from '../../components/States';
import { formatNumber } from '../../lib/format';

const CARDS: { key: keyof Stats; label: string; to?: string }[] = [
  { key: 'countries', label: 'Davlatlar', to: '/admin/davlatlar' },
  { key: 'countries_with_content', label: 'Maʼlumot kiritilgan davlatlar' },
  { key: 'periods', label: 'Tarixiy davrlar', to: '/admin/davrlar' },
  { key: 'events', label: 'Tarixiy voqealar', to: '/admin/voqealar' },
  { key: 'figures', label: 'Tarixiy shaxslar', to: '/admin/shaxslar' },
  { key: 'articles', label: 'Maqolalar', to: '/admin/maqolalar' },
  { key: 'sources', label: 'Manbalar', to: '/admin/manbalar' },
  { key: 'images', label: 'Rasmlar', to: '/admin/rasmlar' },
  { key: 'map_snapshots', label: 'Xarita qatlamlari', to: '/admin/qatlamlar' },
];

export default function DashboardPage() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setError(null);
    api
      .stats()
      .then(setStats)
      .catch((cause: unknown) =>
        setError(cause instanceof ApiError ? cause.message : 'Statistikani yuklab boʻlmadi.'),
      );
  };

  useEffect(load, []);

  if (error) return <ErrorState message={error} onRetry={load} />;
  if (!stats) return <Loading />;

  const coverage = stats.countries
    ? Math.round((stats.countries_with_content / stats.countries) * 100)
    : 0;

  return (
    <div className="admin-page">
      <header className="admin-page__head">
        <div>
          <h2>Boshqaruv paneli</h2>
          <p className="admin-page__description">
            Platformadagi kontent hajmi. Kontent {coverage}% davlat uchun kiritilgan.
          </p>
        </div>
      </header>

      <div className="stat-grid">
        {CARDS.map((card) => {
          const content = (
            <>
              <span className="stat-card__value">{formatNumber(stats[card.key])}</span>
              <span className="stat-card__label">{card.label}</span>
            </>
          );
          return card.to ? (
            <Link key={card.key} className="stat-card stat-card--link" to={card.to}>
              {content}
            </Link>
          ) : (
            <div key={card.key} className="stat-card">
              {content}
            </div>
          );
        })}
      </div>

      <section className="admin-hint">
        <h3>Qayerdan boshlash kerak?</h3>
        <ol>
          <li>
            <Link to="/admin/davlatlar">Davlatlar</Link> boʻlimidan kerakli davlatni oching va
            qisqa tavsif hamda tarixiy kontent bloklarini kiriting.
          </li>
          <li>
            <Link to="/admin/davrlar">Tarixiy davrlar</Link> yarating — masalan “Temuriylar davri”.
            Davr nomlari oldindan belgilanmagan, ularni oʻzingiz aniqlaysiz.
          </li>
          <li>
            <Link to="/admin/voqealar">Voqealar</Link> va{' '}
            <Link to="/admin/shaxslar">shaxslar</Link> qoʻshib, ularni davrlarga bogʻlang.
          </li>
          <li>
            <Link to="/admin/manbalar">Manbalar</Link> boʻlimida foydalanilgan adabiyotlarni
            qayd eting.
          </li>
        </ol>
      </section>
    </div>
  );
}
