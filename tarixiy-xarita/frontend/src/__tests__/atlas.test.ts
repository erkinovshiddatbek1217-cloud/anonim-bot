/** Xarita geometriyasi yordamchilari. */

import { describe, expect, it } from 'vitest';
import { boundsContain } from '../map/atlas';
import type { MapFeature } from '../map/atlas';

function feature(bounds: MapFeature['bounds']): MapFeature {
  return {
    key: 'x',
    nameEn: 'X',
    feature: { type: 'Feature', properties: null, geometry: { type: 'Point', coordinates: [0, 0] } },
    bounds,
    centroid: [0, 0],
    area: 0,
  };
}

describe('boundsContain', () => {
  const uzbekistan = feature([
    [55.9, 37.2],
    [73.1, 45.6],
  ]);

  it('chegara ichidagi nuqtani qabul qiladi', () => {
    expect(boundsContain(uzbekistan, 64, 41)).toBe(true);
  });

  it('chegaradan tashqaridagi nuqtani rad etadi', () => {
    expect(boundsContain(uzbekistan, 10, 41)).toBe(false);
    expect(boundsContain(uzbekistan, 64, 10)).toBe(false);
  });

  it('sana chizig‘idan o‘tuvchi hududlarni to‘g‘ri qamrab oladi', () => {
    // Rossiya kabi hududlarda g'arbiy chegara sharqiy chegaradan katta bo'ladi.
    const acrossDateline = feature([
      [19.6, 41.2],
      [-169.0, 81.9],
    ]);
    expect(boundsContain(acrossDateline, 175, 60)).toBe(true);
    expect(boundsContain(acrossDateline, -175, 65)).toBe(true);
    expect(boundsContain(acrossDateline, 0, 60)).toBe(false);
  });
});
