/**
 * Canvas renderer.
 *
 * Nima uchun Canvas, SVG emas?
 * 200 ga yaqin ko'p burchakli hududni globus aylanayotganda har kadrda qayta
 * chizish kerak. SVG'da bu 200 ta DOM tugunini yangilashni bildiradi va
 * kadr tezligi keskin tushadi. Canvas 2D bitta rasm sifatida chizadi va
 * `devicePixelRatio` hisobga olingan holda katta ekranlarda ham aniq ko'rinadi.
 */

import { geoGraticule10 } from 'd3-geo';
import type { GeoPath, GeoPermissibleObjects } from 'd3-geo';
import type { MapFeature } from './atlas';
import type { ProjectionKind } from './camera';

export interface MapPalette {
  ocean1: string;
  ocean2: string;
  land: string;
  landEmpty: string;
  border: string;
  hover: string;
  selected: string;
  selectedBorder: string;
  graticule: string;
  glow: string;
  label: string;
  labelHalo: string;
}

export interface RenderOptions {
  path: GeoPath;
  width: number;
  height: number;
  kind: ProjectionKind;
  features: MapFeature[];
  palette: MapPalette;
  /** Kontent kiritilgan davlatlar (ular to'yingan rangda ko'rsatiladi). */
  contentKeys: Set<string>;
  /** Filtr bo'yicha ajratilgan hududlar; `null` — filtr yo'q. */
  highlightKeys: Set<string> | null;
  hoveredKey: string | null;
  selectedKey: string | null;
  zoom: number;
  /** Hudud yorliqlarini chizish (projektor rejimida doim yoqilgan). */
  showLabels: boolean;
  labelScale: number;
  /** `key` -> ko'rsatiladigan nom (o'zbekcha). */
  labels: Map<string, string>;
}

const graticule = geoGraticule10();
const sphere = { type: 'Sphere' } as unknown as GeoPermissibleObjects;

function drawOcean(ctx: CanvasRenderingContext2D, options: RenderOptions): void {
  const { path, width, height, kind, palette } = options;
  if (kind === 'globe') {
    ctx.save();
    ctx.beginPath();
    path(sphere);
    const radius = Math.min(width, height) / 2;
    const gradient = ctx.createRadialGradient(
      width / 2 - radius * 0.3,
      height / 2 - radius * 0.35,
      radius * 0.1,
      width / 2,
      height / 2,
      radius * 1.3,
    );
    gradient.addColorStop(0, palette.ocean2);
    gradient.addColorStop(1, palette.ocean1);
    ctx.fillStyle = gradient;
    ctx.shadowColor = palette.glow;
    ctx.shadowBlur = radius * 0.16;
    ctx.fill();
    ctx.restore();
    return;
  }

  const gradient = ctx.createLinearGradient(0, 0, 0, height);
  gradient.addColorStop(0, options.palette.ocean1);
  gradient.addColorStop(1, options.palette.ocean2);
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, width, height);

  ctx.save();
  ctx.beginPath();
  path(sphere);
  ctx.fillStyle = options.palette.ocean2;
  ctx.fill();
  ctx.restore();
}

function fillFor(item: MapFeature, options: RenderOptions): string {
  const { palette, contentKeys, highlightKeys, hoveredKey, selectedKey } = options;
  if (item.key === selectedKey) return palette.selected;
  if (item.key === hoveredKey) return palette.hover;
  if (highlightKeys && !highlightKeys.has(item.key)) return palette.landEmpty;
  return contentKeys.has(item.key) ? palette.land : palette.landEmpty;
}

function drawLabels(ctx: CanvasRenderingContext2D, options: RenderOptions): void {
  const { path, palette, features, labels, labelScale, selectedKey, hoveredKey } = options;
  const fontSize = Math.round(11 * labelScale);
  ctx.font = `600 ${fontSize}px ${getComputedStyle(document.body).fontFamily}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';

  // Yorliq faqat ekranda yetarlicha joy egallagan hududlar uchun chiziladi.
  // Kattalashtirilganda proyeksiyalangan maydon o'sadi va yorliqlar o'z-o'zidan
  // ko'proq paydo bo'ladi — alohida "zoom darajasi" jadvali kerak emas.
  const minArea = 1600 * labelScale * labelScale;

  // Ustma-ust tushgan yorliqlar xaritani o'qib bo'lmas holga keltiradi, shuning
  // uchun har bir yorliqning to'g'ri to'rtburchagi eslab qolinadi va kesishgan
  // yorliqlar chizilmaydi. Tanlangan/hover hududlar birinchi navbatda joylanadi.
  const placed: [number, number, number, number][] = [];
  const halfHeight = fontSize * 0.62;
  const padding = 2;

  const tryDraw = (item: MapFeature, isAccent: boolean): boolean => {
    const centroid = path.centroid(item.feature);
    if (!Number.isFinite(centroid[0]) || !Number.isFinite(centroid[1])) return false;

    const text = labels.get(item.key) ?? item.nameEn;
    const halfWidth = ctx.measureText(text).width / 2 + padding;
    const box: [number, number, number, number] = [
      centroid[0] - halfWidth,
      centroid[1] - halfHeight,
      centroid[0] + halfWidth,
      centroid[1] + halfHeight,
    ];

    for (const other of placed) {
      const overlaps =
        box[0] < other[2] && box[2] > other[0] && box[1] < other[3] && box[3] > other[1];
      if (overlaps) return false;
    }
    placed.push(box);

    ctx.lineWidth = Math.max(3, fontSize * 0.32);
    ctx.strokeStyle = palette.labelHalo;
    ctx.strokeText(text, centroid[0], centroid[1]);
    ctx.fillStyle = isAccent ? palette.selectedBorder : palette.label;
    ctx.fillText(text, centroid[0], centroid[1]);
    return true;
  };

  for (const item of features) {
    if (item.key === selectedKey || item.key === hoveredKey) tryDraw(item, true);
  }

  let drawn = 0;
  for (const item of features) {
    if (drawn > 80) break;
    if (item.key === selectedKey || item.key === hoveredKey) continue;
    if (path.area(item.feature) < minArea) continue;
    if (tryDraw(item, false)) drawn += 1;
  }
}

/** Bitta kadrni chizadi. */
export function renderMap(ctx: CanvasRenderingContext2D, options: RenderOptions): void {
  const { path, width, height, palette, features, hoveredKey, selectedKey, zoom } = options;

  ctx.clearRect(0, 0, width, height);
  drawOcean(ctx, options);

  // Meridian va parallellar — GIS ko'rinishini beradi.
  ctx.save();
  ctx.beginPath();
  path(graticule);
  ctx.strokeStyle = palette.graticule;
  ctx.lineWidth = 0.6;
  ctx.stroke();
  ctx.restore();

  const borderWidth = Math.min(1.4, 0.45 + zoom * 0.06);

  // 1-qatlam: barcha hududlar to'ldiriladi.
  for (const item of features) {
    if (item.key === selectedKey) continue;
    ctx.beginPath();
    path(item.feature);
    ctx.fillStyle = fillFor(item, options);
    ctx.fill();
    ctx.strokeStyle = palette.border;
    ctx.lineWidth = borderWidth;
    ctx.stroke();
  }

  // 2-qatlam: hover holatidagi hudud chegarasi aniqroq.
  if (hoveredKey && hoveredKey !== selectedKey) {
    const hovered = features.find((item) => item.key === hoveredKey);
    if (hovered) {
      ctx.save();
      ctx.beginPath();
      path(hovered.feature);
      ctx.strokeStyle = palette.selectedBorder;
      ctx.lineWidth = borderWidth + 0.9;
      ctx.stroke();
      ctx.restore();
    }
  }

  // 3-qatlam: tanlangan hudud — yorqin to'ldirish va yorug'lik effekti.
  if (selectedKey) {
    const selected = features.find((item) => item.key === selectedKey);
    if (selected) {
      ctx.save();
      ctx.beginPath();
      path(selected.feature);
      ctx.shadowColor = palette.selected;
      ctx.shadowBlur = 26;
      ctx.fillStyle = palette.selected;
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = palette.selectedBorder;
      ctx.lineWidth = borderWidth + 1.4;
      ctx.stroke();
      ctx.restore();
    }
  }

  if (options.showLabels) {
    drawLabels(ctx, options);
  }

  // Globus qirrasi.
  if (options.kind === 'globe') {
    ctx.save();
    ctx.beginPath();
    path(sphere);
    ctx.strokeStyle = palette.border;
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.restore();
  }
}
