/**
 * API mijozi.
 *
 * Barcha so'rovlar shu yerdan o'tadi: token biriktirish, xatolarni o'zbek tilida
 * normallashtirish va tarmoq uzilishini aniqlash bir joyda hal qilinadi.
 * Shu tufayli komponentlarda `catch` bloklari takrorlanmaydi.
 */

import type {
  Article,
  Category,
  CountryDetail,
  CountrySummary,
  HistoricalEvent,
  HistoricalFigure,
  ImageRef,
  MapCountry,
  MapSnapshot,
  Period,
  SearchResponse,
  SiteSettings,
  Source,
  Stats,
  TokenResponse,
  User,
} from './types';

const API_BASE = '/api';
const TOKEN_KEY = 'tarixiy-xarita.token';

export class ApiError extends Error {
  readonly status: number;
  readonly offline: boolean;

  constructor(message: string, status: number, offline = false) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.offline = offline;
  }
}

let token: string | null = null;
try {
  token = localStorage.getItem(TOKEN_KEY);
} catch {
  token = null;
}

const listeners = new Set<(value: string | null) => void>();

export function getToken(): string | null {
  return token;
}

export function setToken(value: string | null): void {
  token = value;
  try {
    if (value) localStorage.setItem(TOKEN_KEY, value);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    // localStorage mavjud bo'lmasa (private rejim) — token faqat sessiya davomida ishlaydi.
  }
  listeners.forEach((listener) => listener(value));
}

export function onTokenChange(listener: (value: string | null) => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

function messageFor(status: number, payload: unknown): string {
  if (payload && typeof payload === 'object' && 'detail' in payload) {
    const detail = (payload as { detail: unknown }).detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail) && detail.length > 0) {
      const first = detail[0] as { msg?: string; loc?: unknown[] };
      const field = Array.isArray(first.loc) ? first.loc[first.loc.length - 1] : undefined;
      return field ? `Maydon "${String(field)}": ${first.msg ?? 'noto‘g‘ri qiymat'}` : String(first.msg);
    }
  }
  switch (status) {
    case 400:
      return 'So‘rov noto‘g‘ri tuzilgan.';
    case 401:
      return 'Avtorizatsiya talab qilinadi. Qaytadan kiring.';
    case 403:
      return 'Bu amal uchun huquqingiz yetarli emas.';
    case 404:
      return 'Ma’lumot topilmadi.';
    case 409:
      return 'Bunday yozuv allaqachon mavjud.';
    case 413:
      return 'Fayl hajmi juda katta.';
    case 415:
      return 'Fayl formati qo‘llab-quvvatlanmaydi.';
    default:
      return 'Serverda kutilmagan xatolik yuz berdi.';
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (token) headers.set('Authorization', `Bearer ${token}`);
  if (init.body && !(init.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, { ...init, headers });
  } catch {
    throw new ApiError(
      'Serverga ulanib bo‘lmadi. Internet aloqasini yoki serverni tekshiring.',
      0,
      true,
    );
  }

  if (response.status === 401 && token) {
    setToken(null);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const isJson = response.headers.get('content-type')?.includes('application/json');
  const payload = isJson ? await response.json().catch(() => null) : null;

  if (!response.ok) {
    throw new ApiError(messageFor(response.status, payload), response.status);
  }
  return payload as T;
}

function query(params: Record<string, string | number | boolean | undefined | null>): string {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== '') search.set(key, String(value));
  }
  const text = search.toString();
  return text ? `?${text}` : '';
}

/** Generic CRUD — backenddagi umumiy routerga mos. */
function resource<TRead, TWrite>(path: string) {
  return {
    list: (params: Record<string, string | number | boolean | undefined> = {}) =>
      request<TRead[]>(`${path}${query(params)}`),
    get: (id: number) => request<TRead>(`${path}/${id}`),
    create: (payload: TWrite) =>
      request<TRead>(path, { method: 'POST', body: JSON.stringify(payload) }),
    update: (id: number, payload: Partial<TWrite>) =>
      request<TRead>(`${path}/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
    remove: (id: number) => request<void>(`${path}/${id}`, { method: 'DELETE' }),
  };
}

export const api = {
  health: () => request<{ status: string }>('/health'),

  auth: {
    async login(username: string, password: string): Promise<TokenResponse> {
      const result = await request<TokenResponse>('/auth/login-json', {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      });
      setToken(result.access_token);
      return result;
    },
    me: () => request<User>('/auth/me'),
    logout: () => setToken(null),
    users: resource<User, Record<string, unknown>>('/auth/users'),
  },

  countries: {
    ...resource<CountryDetail, Record<string, unknown>>('/countries'),
    list: (params: { q?: string; continent?: string; only_with_content?: boolean } = {}) =>
      request<CountrySummary[]>(`/countries${query(params)}`),
    map: () => request<MapCountry[]>('/countries/map'),
    continents: () => request<string[]>('/countries/continents'),
    byMapId: (mapId: string) =>
      request<CountryDetail>(`/countries/by-map-id/${encodeURIComponent(mapId)}`),
  },

  periods: resource<Period, Record<string, unknown>>('/periods'),
  events: resource<HistoricalEvent, Record<string, unknown>>('/events'),
  figures: resource<HistoricalFigure, Record<string, unknown>>('/figures'),
  articles: resource<Article, Record<string, unknown>>('/articles'),
  sources: resource<Source, Record<string, unknown>>('/sources'),
  images: resource<ImageRef, Record<string, unknown>>('/images'),
  categories: resource<Category, Record<string, unknown>>('/categories'),
  snapshots: {
    ...resource<MapSnapshot, Record<string, unknown>>('/map-snapshots'),
    list: (publishedOnly = true) =>
      request<MapSnapshot[]>(`/map-snapshots${query({ published_only: publishedOnly })}`),
    at: (year: number) => request<MapSnapshot | null>(`/map-snapshots/at${query({ year })}`),
  },

  search: (q: string, limit = 8) => request<SearchResponse>(`/search${query({ q, limit })}`),
  stats: () => request<Stats>('/stats'),
  settings: {
    read: () => request<SiteSettings>('/settings'),
    write: (key: string, value: unknown) =>
      request<{ key: string; value: unknown }>(`/settings/${encodeURIComponent(key)}`, {
        method: 'PUT',
        body: JSON.stringify({ value }),
      }),
  },

  uploadImage(file: File, extra: { country_id?: number; title?: string; caption?: string } = {}) {
    const form = new FormData();
    form.append('file', file);
    for (const [key, value] of Object.entries(extra)) {
      if (value !== undefined && value !== null && value !== '') form.append(key, String(value));
    }
    return request<ImageRef>('/uploads/image', { method: 'POST', body: form });
  },
};
