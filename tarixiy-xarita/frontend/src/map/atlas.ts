/**
 * Xarita geometriyasi (lokal vektor asset).
 *
 * Geometriya loyihaning o'zida — `public/data/countries-*.json` (TopoJSON).
 * Hech qanday tashqi tile-server yoki API kalit talab qilinmaydi, shuning uchun
 * platforma internetsiz ham to'liq ishlaydi.
 *
 * Ikki aniqlik darajasi (LOD):
 *   `110m` — standart, ~108 KB, 177 hudud. Tez yuklanadi, silliq aylanadi.
 *   `50m`  — kattalashtirilganda yuklanadigan aniqroq qatlam, 241 hudud.
 */

import { geoArea, geoBounds, geoCentroid } from 'd3-geo';
import { feature } from 'topojson-client';
import type { Feature, FeatureCollection, Geometry } from 'geojson';
import type { Topology, GeometryCollection } from 'topojson-specification';

export type MapResolution = '110m' | '50m';

export interface MapFeature {
  /** TopoJSON kaliti — bazadagi `map_id` bilan bir xil. */
  key: string;
  /** Asset ichidagi inglizcha nom (zaxira sifatida ishlatiladi). */
  nameEn: string;
  feature: Feature<Geometry>;
  /** [[gʻarb, janub], [sharq, shimol]] */
  bounds: [[number, number], [number, number]];
  centroid: [number, number];
  /** Sfera yuzasidagi maydon — yorliq ko'rsatish tartibi uchun. */
  area: number;
}

export interface Atlas {
  resolution: MapResolution;
  features: MapFeature[];
  byKey: Map<string, MapFeature>;
}

const RESOLUTION_URL: Record<MapResolution, string> = {
  '110m': '/data/countries-110m.json',
  '50m': '/data/countries-50m.json',
};

const cache = new Map<MapResolution, Promise<Atlas>>();

/** TopoJSON obyektidan barqaror kalit yasaydi (ba'zi hududlarda `id` yo'q). */
function featureKey(id: string | number | undefined, nameEn: string): string {
  return id === undefined || id === null || id === '' ? `X-${nameEn}` : String(id);
}

async function fetchAtlas(resolution: MapResolution): Promise<Atlas> {
  const response = await fetch(RESOLUTION_URL[resolution]);
  if (!response.ok) {
    throw new Error(`Xarita ma'lumotlarini yuklab bo'lmadi (${response.status}).`);
  }
  const topology = (await response.json()) as Topology<{ countries: GeometryCollection }>;
  const collection = feature(topology, topology.objects.countries) as FeatureCollection<Geometry>;

  const features: MapFeature[] = collection.features.map((item) => {
    const nameEn = String((item.properties as { name?: string } | null)?.name ?? 'Nomaʼlum');
    return {
      key: featureKey(item.id as string | number | undefined, nameEn),
      nameEn,
      feature: item,
      bounds: geoBounds(item) as [[number, number], [number, number]],
      centroid: geoCentroid(item) as [number, number],
      area: geoArea(item),
    };
  });

  // Kichik hududlar oxirida chizilsin — katta davlatlar ularni bekitib qo'ymasin.
  features.sort((a, b) => b.area - a.area);

  return {
    resolution,
    features,
    byKey: new Map(features.map((item) => [item.key, item])),
  };
}

/** Atlasni yuklaydi (natija keshlanadi — takroriy tarmoq so'rovi bo'lmaydi). */
export function loadAtlas(resolution: MapResolution): Promise<Atlas> {
  let pending = cache.get(resolution);
  if (!pending) {
    pending = fetchAtlas(resolution).catch((error) => {
      cache.delete(resolution);
      throw error;
    });
    cache.set(resolution, pending);
  }
  return pending;
}

/** Hudud koordinata nuqtasini o'z ichiga olishi mumkinmi (tez dastlabki tekshiruv). */
export function boundsContain(item: MapFeature, lon: number, lat: number): boolean {
  const [[west, south], [east, north]] = item.bounds;
  if (lat < south - 0.5 || lat > north + 0.5) return false;
  // Sana chizig'idan o'tuvchi hududlar (masalan Rossiya, Fiji) uchun maxsus holat.
  if (west <= east) return lon >= west - 0.5 && lon <= east + 0.5;
  return lon >= west - 0.5 || lon <= east + 0.5;
}
