/**
 * Xarita kamerasi va proyeksiyalari.
 *
 * Ikki ko'rinish rejimi:
 *   `naturalEarth` — klassik siyosiy dunyo xaritasi (Natural Earth proyeksiyasi);
 *   `globe`        — ortografik globus, sichqoncha bilan aylantiriladi.
 *
 * Kamera holati minimal: masshtab koeffitsiyenti, siljish va aylanish. Shu uchta
 * qiymatdan d3-geo proyeksiyasi qayta quriladi — animatsiya ham shu qiymatlarni
 * interpolatsiya qilish orqali amalga oshiriladi.
 */

import { geoNaturalEarth1, geoOrthographic, geoPath, type GeoProjection } from 'd3-geo';
import type { MapFeature } from './atlas';

export type ProjectionKind = 'naturalEarth' | 'globe';

export interface Camera {
  /** Masshtab koeffitsiyenti (1 = butun dunyo ko'rinadi). */
  zoom: number;
  /** Piksellardagi siljish (faqat tekis xaritada). */
  offsetX: number;
  offsetY: number;
  /** Globus aylanishi: [longitude, latitude]. */
  rotateLambda: number;
  rotatePhi: number;
}

export const DEFAULT_CAMERA: Camera = {
  zoom: 1,
  offsetX: 0,
  offsetY: 0,
  rotateLambda: -64,
  rotatePhi: -20,
};

export const MIN_ZOOM = 1;
export const MAX_ZOOM = 60;

export function clampZoom(value: number): number {
  return Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, value));
}

/** Tanlangan rejim uchun "butun dunyo sig'adigan" bazaviy masshtabni hisoblaydi. */
function baseScale(kind: ProjectionKind, width: number, height: number): number {
  if (kind === 'globe') {
    return Math.min(width, height) / 2.2;
  }
  // d3.geoNaturalEarth1 standart holatda 960x500 maydonga 161.14 masshtabda
  // sig'adi, ya'ni kenglik ≈ 5.96·scale, balandlik ≈ 3.10·scale. Kichik zaxira
  // qoldiramiz, aks holda Antarktida va Grenlandiya chetlari kesiladi.
  return Math.min(width / 6.05, height / 3.2);
}

export function createProjection(
  kind: ProjectionKind,
  width: number,
  height: number,
  camera: Camera,
): GeoProjection {
  const scale = baseScale(kind, width, height) * camera.zoom;
  if (kind === 'globe') {
    return geoOrthographic()
      .scale(scale)
      .translate([width / 2, height / 2])
      .rotate([camera.rotateLambda, camera.rotatePhi, 0])
      .clipAngle(90)
      .precision(0.4);
  }
  return geoNaturalEarth1()
    .scale(scale)
    .translate([width / 2 + camera.offsetX, height / 2 + camera.offsetY])
    .precision(0.4);
}

/**
 * Hududni ekran markaziga keltiruvchi kamerani hisoblaydi.
 * Tekis xaritada — siljish orqali, globusda — aylantirish orqali.
 */
export function cameraForFeature(
  kind: ProjectionKind,
  width: number,
  height: number,
  item: MapFeature,
  current: Camera,
): Camera {
  const [[west, south], [east, north]] = item.bounds;
  const spanLon = east >= west ? east - west : 360 - west + east;
  const spanLat = north - south;
  // Zoom 1 da butun dunyo (360°) ekran kengligiga sig'adi, shuning uchun hudud
  // ekranning ~45% ini egallashi uchun kerakli koeffitsiyent quyidagicha.
  const fit = Math.min(162 / Math.max(spanLon, 6), 81 / Math.max(spanLat, 5));
  const zoom = clampZoom(Math.max(1.6, Math.min(fit, 12)));

  if (kind === 'globe') {
    return {
      ...current,
      zoom,
      rotateLambda: -item.centroid[0],
      rotatePhi: -item.centroid[1],
    };
  }

  const projection = createProjection('naturalEarth', width, height, {
    ...current,
    zoom,
    offsetX: 0,
    offsetY: 0,
  });
  const point = projection(item.centroid);
  if (!point) return { ...current, zoom };
  return {
    ...current,
    zoom,
    offsetX: width / 2 - point[0],
    offsetY: height / 2 - point[1],
  };
}

/**
 * Ekrandagi nuqtani geografik koordinataga aylantiradi.
 *
 * `invert` o'zi yetarli emas: ortografik proyeksiyada globus tashqarisidagi
 * nuqta ham "chekka" koordinataga aylantiriladi, tekis xaritada esa dunyo
 * konturidan tashqaridagi nuqta ham qiymat qaytaradi. Shu sababli natija
 * qaytadan proyeksiya qilinib, dastlabki nuqtaga tushishi tekshiriladi —
 * aks holda xarita tashqarisiga bosilganda tasodifiy davlat tanlanardi.
 */
export function screenToGeo(
  projection: GeoProjection,
  x: number,
  y: number,
): [number, number] | null {
  const inverted = projection.invert?.([x, y]);
  if (!inverted) return null;
  const [lon, lat] = inverted;
  if (!Number.isFinite(lon) || !Number.isFinite(lat)) return null;
  if (lat < -90 || lat > 90 || lon < -180.5 || lon > 180.5) return null;

  const projected = projection([lon, lat]);
  if (!projected) return null;
  if (Math.hypot(projected[0] - x, projected[1] - y) > 1) return null;

  return [lon, lat];
}

/** Globusda nuqta ko'rinadigan yarim sharda joylashganini tekshiradi. */
export function isVisibleOnGlobe(camera: Camera, lon: number, lat: number): boolean {
  const toRad = Math.PI / 180;
  const centerLon = -camera.rotateLambda * toRad;
  const centerLat = -camera.rotatePhi * toRad;
  const cosine =
    Math.sin(centerLat) * Math.sin(lat * toRad) +
    Math.cos(centerLat) * Math.cos(lat * toRad) * Math.cos(lon * toRad - centerLon);
  return cosine > 0;
}

export function createPathBuilder(projection: GeoProjection, context: CanvasRenderingContext2D) {
  return geoPath(projection, context);
}

export function lerpCamera(from: Camera, to: Camera, t: number): Camera {
  const mix = (a: number, b: number) => a + (b - a) * t;
  // Aylanishda qisqa yo'l bo'yicha interpolatsiya (masalan 170° → -170°).
  let deltaLambda = to.rotateLambda - from.rotateLambda;
  while (deltaLambda > 180) deltaLambda -= 360;
  while (deltaLambda < -180) deltaLambda += 360;
  return {
    zoom: mix(from.zoom, to.zoom),
    offsetX: mix(from.offsetX, to.offsetX),
    offsetY: mix(from.offsetY, to.offsetY),
    rotateLambda: from.rotateLambda + deltaLambda * t,
    rotatePhi: mix(from.rotatePhi, to.rotatePhi),
  };
}

export function easeInOut(t: number): number {
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}
