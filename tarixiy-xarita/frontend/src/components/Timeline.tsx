/**
 * Vaqt slayderi (tarixiy xarita rejimi).
 *
 * Arxitektura shunday tuzilgan: slayder yilni o'zgartiradi, ilova esa shu yilga
 * mos `MapSnapshot` qatlamini so'raydi. Qatlamga GeoJSON yuklangan bo'lsa,
 * xarita zamonaviy chegaralar o'rniga tarixiy chegaralarni ko'rsatadi.
 * Hozircha qatlamlar faqat belgilangan (geometriyasiz), shuning uchun rejim
 * ko'rsatuv holatida ishlaydi va xarita zamonaviy chegaralarda qoladi.
 */

import { useEffect, useMemo, useState } from 'react';
import { api } from '../lib/api';
import { formatYear } from '../lib/format';
import type { MapSnapshot } from '../lib/types';

const MIN_YEAR = -3000;
const MAX_YEAR = 2026;

interface Props {
  year: number;
  active: boolean;
  onYearChange: (year: number) => void;
  onToggle: (active: boolean) => void;
}

export function Timeline({ year, active, onYearChange, onToggle }: Props) {
  const [snapshots, setSnapshots] = useState<MapSnapshot[]>([]);

  useEffect(() => {
    // Qatlamlar ro'yxati yengil (geometriyasiz) — bir marta yuklanadi.
    api.snapshots
      .list(false)
      .then(setSnapshots)
      .catch(() => setSnapshots([]));
  }, []);

  const current = useMemo(() => {
    const eligible = snapshots.filter((item) => item.year <= year);
    return eligible.length > 0 ? eligible[eligible.length - 1] : null;
  }, [snapshots, year]);

  const percent = ((year - MIN_YEAR) / (MAX_YEAR - MIN_YEAR)) * 100;

  return (
    <div className={`timeline${active ? ' timeline--active' : ''}`}>
      <button
        type="button"
        className="timeline__toggle"
        aria-pressed={active}
        onClick={() => onToggle(!active)}
      >
        <span className="timeline__toggle-dot" aria-hidden="true" />
        Vaqt chizigʻi
      </button>

      {active ? (
        <div className="timeline__body">
          <div className="timeline__readout">
            <strong>{formatYear(year)}</strong>
            <span>{current ? current.name : 'Zamonaviy siyosiy xarita'}</span>
          </div>

          <div className="timeline__track">
            <input
              type="range"
              min={MIN_YEAR}
              max={MAX_YEAR}
              step={1}
              value={year}
              onChange={(event) => onYearChange(Number(event.target.value))}
              aria-label="Tarixiy yilni tanlash"
              aria-valuetext={`${formatYear(year)}-yil`}
            />
            <div className="timeline__ticks" aria-hidden="true">
              {snapshots.map((item) => (
                <span
                  key={item.id}
                  className={`timeline__tick${item.has_geometry ? ' timeline__tick--ready' : ''}`}
                  style={{
                    left: `${((item.year - MIN_YEAR) / (MAX_YEAR - MIN_YEAR)) * 100}%`,
                  }}
                  title={item.name}
                />
              ))}
            </div>
          </div>

          <p className="timeline__hint">
            {current?.has_geometry
              ? current.description
              : 'Tanlangan davr uchun tarixiy chegaralar qatlami hali yuklanmagan — xarita zamonaviy chegaralarni koʻrsatmoqda. Qatlamni admin panelning “Xarita qatlamlari” boʻlimidan qoʻshish mumkin.'}
          </p>
          <span className="visually-hidden">{`Slayder holati: ${percent.toFixed(0)}%`}</span>
        </div>
      ) : null}
    </div>
  );
}
