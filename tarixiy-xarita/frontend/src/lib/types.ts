/** API kontrakti — backend Pydantic sxemalariga mos turlar. */

export type BlockType =
  | 'heading'
  | 'paragraph'
  | 'quote'
  | 'list'
  | 'fact'
  | 'note'
  | 'timeline'
  | 'table'
  | 'image'
  | 'gallery'
  | 'source'
  | 'divider';

export interface TimelineItem {
  year: string;
  title: string;
  text: string;
}

export interface GalleryItem {
  url: string;
  caption?: string;
  credit?: string;
}

/**
 * Boy kontent bloki.
 *
 * Kontent HTML sifatida emas, strukturaviy blok sifatida saqlanadi —
 * shu tufayli `dangerouslySetInnerHTML` umuman ishlatilmaydi va XSS uchun
 * joy qolmaydi.
 */
export interface ContentBlock {
  type: BlockType;
  text?: string;
  level?: number;
  attribution?: string;
  title?: string;
  variant?: 'info' | 'warning' | 'success';
  style?: 'bullet' | 'number';
  items?: string[] | TimelineItem[] | GalleryItem[];
  headers?: string[];
  rows?: string[][];
  caption?: string;
  credit?: string;
  url?: string;
  alt?: string;
}

export interface ImageRef {
  id: number;
  url: string;
  filename?: string | null;
  title?: string | null;
  caption?: string | null;
  credit?: string | null;
  kind: string;
  country_id?: number | null;
  width?: number | null;
  height?: number | null;
}

export interface Source {
  id: number;
  country_id?: number | null;
  title: string;
  author?: string | null;
  publication?: string | null;
  year?: number | null;
  url?: string | null;
  notes?: string | null;
}

export interface Period {
  id: number;
  country_id?: number | null;
  name: string;
  slug?: string | null;
  start_year?: number | null;
  end_year?: number | null;
  description?: string | null;
  color?: string | null;
  sort_order: number;
}

export interface HistoricalEvent {
  id: number;
  country_id: number;
  period_id?: number | null;
  title: string;
  date_text?: string | null;
  start_year?: number | null;
  end_year?: number | null;
  summary?: string | null;
  content: ContentBlock[];
  tags: string[];
  importance: number;
  is_published: boolean;
  image?: ImageRef | null;
  sources: Source[];
}

export interface HistoricalFigure {
  id: number;
  country_id: number;
  period_id?: number | null;
  name: string;
  role?: string | null;
  birth_date_text?: string | null;
  death_date_text?: string | null;
  birth_year?: number | null;
  death_year?: number | null;
  summary?: string | null;
  biography: ContentBlock[];
  tags: string[];
  is_published: boolean;
  image?: ImageRef | null;
  sources: Source[];
}

export interface ArticleSummary {
  id: number;
  country_id: number;
  period_id?: number | null;
  title: string;
  slug?: string | null;
  summary?: string | null;
  tags: string[];
  sort_order: number;
  is_published: boolean;
  cover_image?: ImageRef | null;
}

export interface Article extends ArticleSummary {
  content: ContentBlock[];
  sources: Source[];
}

export interface MapCountry {
  id: number;
  map_id: string;
  name: string;
  name_en?: string | null;
  iso3?: string | null;
  continent?: string | null;
  has_content: boolean;
}

export interface CountrySummary {
  id: number;
  map_id: string;
  name: string;
  name_en?: string | null;
  official_name?: string | null;
  capital?: string | null;
  currency?: string | null;
  currency_code?: string | null;
  iso2?: string | null;
  iso3?: string | null;
  flag_emoji?: string | null;
  flag_url?: string | null;
  continent?: string | null;
  region?: string | null;
  short_description?: string | null;
  latitude?: number | null;
  longitude?: number | null;
  is_published: boolean;
  has_content: boolean;
}

export interface CountryDetail extends Omit<CountrySummary, 'has_content'> {
  iso_numeric?: string | null;
  population?: number | null;
  area_km2?: number | null;
  languages?: string | null;
  content: ContentBlock[];
  periods: Period[];
  events: HistoricalEvent[];
  figures: HistoricalFigure[];
  articles: ArticleSummary[];
  sources: Source[];
  images: ImageRef[];
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  kind: string;
  description?: string | null;
  color?: string | null;
  icon?: string | null;
  sort_order: number;
}

export interface MapSnapshot {
  id: number;
  name: string;
  year: number;
  description?: string | null;
  attribution?: string | null;
  is_published: boolean;
  has_geometry: boolean;
  geojson?: unknown;
}

export interface SearchHit {
  kind: 'country' | 'event' | 'figure' | 'article' | 'period';
  id: number;
  title: string;
  subtitle?: string | null;
  snippet?: string | null;
  country_id?: number | null;
  country_name?: string | null;
  country_map_id?: string | null;
  year_label?: string | null;
}

export interface SearchResponse {
  query: string;
  total: number;
  countries: SearchHit[];
  figures: SearchHit[];
  events: SearchHit[];
  articles: SearchHit[];
  periods: SearchHit[];
}

export interface Stats {
  countries: number;
  countries_with_content: number;
  periods: number;
  events: number;
  figures: number;
  articles: number;
  sources: number;
  images: number;
  map_snapshots: number;
}

export type UserRole = 'admin' | 'editor' | 'viewer';

export interface User {
  id: number;
  username: string;
  email?: string | null;
  full_name?: string | null;
  role: UserRole;
  is_active: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export type SiteSettings = Record<string, unknown>;
