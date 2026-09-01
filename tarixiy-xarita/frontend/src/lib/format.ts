/** Matn va sanalarni o'zbekcha ko'rinishga keltirish. */

/** Manfiy yil — miloddan avvalgi. */
export function formatYear(year: number | null | undefined): string {
  if (year === null || year === undefined) return '';
  return year < 0 ? `mil.avv. ${Math.abs(year)}` : String(year);
}

export function formatYearRange(
  start: number | null | undefined,
  end: number | null | undefined,
): string {
  if (start === null || start === undefined) {
    return end === null || end === undefined ? '' : `${formatYear(end)}-yilgacha`;
  }
  if (end === null || end === undefined) return `${formatYear(start)}-yildan`;
  if (start === end) return `${formatYear(start)}-yil`;
  return `${formatYear(start)} – ${formatYear(end)}`;
}

export function formatLifespan(
  birth: number | null | undefined,
  death: number | null | undefined,
): string {
  if (birth === null || birth === undefined) {
    return death === null || death === undefined ? '' : `? – ${formatYear(death)}`;
  }
  return `${formatYear(birth)} – ${death === null || death === undefined ? '?' : formatYear(death)}`;
}

export function formatNumber(value: number | null | undefined): string {
  if (value === null || value === undefined) return '';
  return new Intl.NumberFormat('uz-UZ').format(value);
}

/** So'zni o'zbekcha son bilan qo'shib yozish uchun oddiy yordamchi. */
export function plural(count: number, word: string): string {
  return `${count} ${word}`;
}

export function truncate(text: string, limit = 160): string {
  if (text.length <= limit) return text;
  return `${text.slice(0, limit).trimEnd()}…`;
}

/** Davlat bayrog'i uchun zaxira belgi (emoji ko'rsatilmaganda). */
export function isoBadge(country: { iso3?: string | null; iso2?: string | null }): string {
  return (country.iso3 || country.iso2 || '').toUpperCase();
}
