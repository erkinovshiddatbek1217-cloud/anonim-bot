/**
 * Davlat bayrog'i.
 *
 * Standart holatda emoji bayroq ishlatiladi — hech qanday tashqi rasm yoki CDN
 * kerak emas (offlayn ishlashi shart). Administrator `flag_url` maydoniga rasm
 * havolasini kiritsa, o'sha rasm ustuvor bo'ladi. Ikkalasi ham bo'lmasa —
 * ISO kodi ko'rsatiladigan zaxira belgi chiziladi.
 */

import { isoBadge } from '../lib/format';

interface Props {
  emoji?: string | null;
  url?: string | null;
  iso2?: string | null;
  iso3?: string | null;
  name: string;
  size?: 'sm' | 'md' | 'lg';
}

export function Flag({ emoji, url, iso2, iso3, name, size = 'md' }: Props) {
  const className = `flag flag--${size}`;

  if (url) {
    return <img className={className} src={url} alt={`${name} bayrogʻi`} loading="lazy" />;
  }
  if (emoji) {
    return (
      <span className={className} role="img" aria-label={`${name} bayrogʻi`}>
        {emoji}
      </span>
    );
  }
  return (
    <span className={`${className} flag--code`} aria-label={`${name} kodi`}>
      {isoBadge({ iso2, iso3 }) || '—'}
    </span>
  );
}
