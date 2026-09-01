/** Xarita kamerasi hisob-kitoblari. */

import { describe, expect, it } from 'vitest';
import {
  DEFAULT_CAMERA,
  cameraForFeature,
  clampZoom,
  createProjection,
  lerpCamera,
  screenToGeo,
} from '../map/camera';
import type { MapFeature } from '../map/atlas';

const WIDTH = 1200;
const HEIGHT = 700;

/** Sinov uchun soddalashtirilgan hudud (Oʻzbekistonga yaqin chegaralar). */
const uzbekistan: MapFeature = {
  key: '860',
  nameEn: 'Uzbekistan',
  feature: { type: 'Feature', properties: null, geometry: { type: 'Point', coordinates: [64, 41] } },
  bounds: [
    [55.9, 37.2],
    [73.1, 45.6],
  ],
  centroid: [63.6, 41.5],
  area: 0.01,
};

describe('clampZoom', () => {
  it('chegaralarni saqlaydi', () => {
    expect(clampZoom(0.1)).toBe(1);
    expect(clampZoom(1000)).toBe(60);
    expect(clampZoom(4)).toBe(4);
  });
});

describe('cameraForFeature', () => {
  it('tekis xaritada hududni ekran markaziga keltiradi', () => {
    const camera = cameraForFeature('naturalEarth', WIDTH, HEIGHT, uzbekistan, DEFAULT_CAMERA);
    const projection = createProjection('naturalEarth', WIDTH, HEIGHT, camera);
    const point = projection(uzbekistan.centroid);
    expect(point).not.toBeNull();
    expect(point![0]).toBeCloseTo(WIDTH / 2, 0);
    expect(point![1]).toBeCloseTo(HEIGHT / 2, 0);
  });

  it('globusda markazni aylantirish orqali topadi', () => {
    const camera = cameraForFeature('globe', WIDTH, HEIGHT, uzbekistan, DEFAULT_CAMERA);
    expect(camera.rotateLambda).toBeCloseTo(-uzbekistan.centroid[0], 5);
    expect(camera.rotatePhi).toBeCloseTo(-uzbekistan.centroid[1], 5);

    const projection = createProjection('globe', WIDTH, HEIGHT, camera);
    const point = projection(uzbekistan.centroid);
    expect(point![0]).toBeCloseTo(WIDTH / 2, 0);
    expect(point![1]).toBeCloseTo(HEIGHT / 2, 0);
  });

  it('kichik hududda ham masshtab chegaradan oshmaydi', () => {
    const tiny: MapFeature = {
      ...uzbekistan,
      bounds: [
        [7.4, 43.7],
        [7.44, 43.75],
      ],
      centroid: [7.42, 43.73],
    };
    const camera = cameraForFeature('naturalEarth', WIDTH, HEIGHT, tiny, DEFAULT_CAMERA);
    expect(camera.zoom).toBeLessThanOrEqual(12);
    expect(camera.zoom).toBeGreaterThan(1);
  });
});

describe('screenToGeo', () => {
  it('ekran markazi geografik koordinataga aylanadi', () => {
    const projection = createProjection('naturalEarth', WIDTH, HEIGHT, DEFAULT_CAMERA);
    const geo = screenToGeo(projection, WIDTH / 2, HEIGHT / 2);
    expect(geo).not.toBeNull();
    expect(geo![0]).toBeCloseTo(0, 1);
    expect(geo![1]).toBeCloseTo(0, 1);
  });

  it('globusda shar tashqarisidagi nuqta uchun null qaytaradi', () => {
    const projection = createProjection('globe', WIDTH, HEIGHT, DEFAULT_CAMERA);
    expect(screenToGeo(projection, 2, 2)).toBeNull();
  });
});

describe('lerpCamera', () => {
  it('sana chizig‘i orqali qisqa yo‘l bilan aylanadi', () => {
    const from = { ...DEFAULT_CAMERA, rotateLambda: 170 };
    const to = { ...DEFAULT_CAMERA, rotateLambda: -170 };
    const middle = lerpCamera(from, to, 0.5);
    // To'g'ri yo'l: 170 -> 180/-180 -> -170, ya'ni o'rtasi 180 atrofida.
    expect(Math.abs(middle.rotateLambda)).toBeCloseTo(180, 5);
  });

  it('masshtabni chiziqli interpolatsiya qiladi', () => {
    const middle = lerpCamera({ ...DEFAULT_CAMERA, zoom: 1 }, { ...DEFAULT_CAMERA, zoom: 5 }, 0.5);
    expect(middle.zoom).toBe(3);
  });
});
