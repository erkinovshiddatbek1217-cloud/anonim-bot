/** Sana va son formatlash. */

import { describe, expect, it } from 'vitest';
import { formatLifespan, formatYear, formatYearRange, isoBadge, truncate } from '../lib/format';

describe('formatYear', () => {
  it('miloddan avvalgi yillarni to‘g‘ri yozadi', () => {
    expect(formatYear(-329)).toBe('mil.avv. 329');
    expect(formatYear(1370)).toBe('1370');
  });

  it('bo‘sh qiymatda bo‘sh satr qaytaradi (NaN yoki undefined emas)', () => {
    expect(formatYear(null)).toBe('');
    expect(formatYear(undefined)).toBe('');
  });
});

describe('formatYearRange', () => {
  it('oraliqni ko‘rsatadi', () => {
    expect(formatYearRange(1370, 1405)).toBe('1370 – 1405');
    expect(formatYearRange(-329, -327)).toBe('mil.avv. 329 – mil.avv. 327');
  });

  it('bir xil yillarda bitta sana chiqaradi', () => {
    expect(formatYearRange(1991, 1991)).toBe('1991-yil');
  });

  it('ochiq oraliqlarni qo‘llab-quvvatlaydi', () => {
    expect(formatYearRange(1991, null)).toBe('1991-yildan');
    expect(formatYearRange(null, 1991)).toBe('1991-yilgacha');
    expect(formatYearRange(null, null)).toBe('');
  });
});

describe('formatLifespan', () => {
  it('noma’lum sanani savol belgisi bilan ko‘rsatadi', () => {
    expect(formatLifespan(1336, 1405)).toBe('1336 – 1405');
    expect(formatLifespan(1336, null)).toBe('1336 – ?');
    expect(formatLifespan(null, null)).toBe('');
  });
});

describe('yordamchilar', () => {
  it('uzun matnni qisqartiradi', () => {
    expect(truncate('abcdefghij', 5)).toBe('abcde…');
    expect(truncate('abc', 5)).toBe('abc');
  });

  it('ISO kodini katta harfda qaytaradi', () => {
    expect(isoBadge({ iso3: 'uzb' })).toBe('UZB');
    expect(isoBadge({})).toBe('');
  });
});
