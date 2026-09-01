/**
 * Admin panel resurslari.
 *
 * Har bir jadval uchun alohida sahifa yozish o'rniga shu yerda deklarativ
 * konfiguratsiya beriladi — `ResourcePage` shu konfiguratsiya asosida ro'yxat,
 * forma va CRUD amallarini quradi. Yangi model qo'shish uchun faqat shu faylga
 * bitta yozuv qo'shish kifoya (backendda ham xuddi shunday generator ishlaydi).
 */

import { api } from '../../lib/api';

export type FieldKind =
  | 'text'
  | 'textarea'
  | 'number'
  | 'select'
  | 'checkbox'
  | 'tags'
  | 'blocks'
  | 'password'
  | 'json';

export type OptionSource = 'countries' | 'periods' | 'images' | 'sources';

export interface FieldConfig {
  name: string;
  label: string;
  kind: FieldKind;
  hint?: string;
  required?: boolean;
  options?: { value: string; label: string }[];
  optionsFrom?: OptionSource;
  /** Faqat yaratishda ko'rsatiladi (masalan parol). */
  createOnly?: boolean;
}

export interface ColumnConfig {
  key: string;
  label: string;
}

export interface ResourceConfig {
  title: string;
  singular: string;
  description?: string;
  crud: {
    list: (params?: Record<string, string | number | boolean | undefined>) => Promise<unknown[]>;
    create: (payload: Record<string, unknown>) => Promise<unknown>;
    update: (id: number, payload: Record<string, unknown>) => Promise<unknown>;
    remove: (id: number) => Promise<void>;
  };
  columns: ColumnConfig[];
  fields: FieldConfig[];
  defaults: Record<string, unknown>;
  /** Ro'yxatni davlat bo'yicha filtrlash mumkinmi. */
  filterByCountry?: boolean;
}

const YEAR_HINT = 'Miloddan avvalgi yil uchun manfiy son yozing (masalan −329).';

export const RESOURCES: Record<string, ResourceConfig> = {
  periods: {
    title: 'Tarixiy davrlar',
    singular: 'Tarixiy davr',
    description:
      'Davr nomlari oldindan qotirilmagan — istalgan nomdagi davr yaratishingiz mumkin. Davlat tanlanmasa, davr umumiy hisoblanadi.',
    crud: api.periods as unknown as ResourceConfig['crud'],
    filterByCountry: true,
    columns: [
      { key: 'name', label: 'Nomi' },
      { key: 'start_year', label: 'Boshlanishi' },
      { key: 'end_year', label: 'Tugashi' },
    ],
    fields: [
      { name: 'name', label: 'Nomi', kind: 'text', required: true },
      { name: 'country_id', label: 'Davlat', kind: 'select', optionsFrom: 'countries' },
      { name: 'start_year', label: 'Boshlanish yili', kind: 'number', hint: YEAR_HINT },
      { name: 'end_year', label: 'Tugash yili', kind: 'number' },
      { name: 'description', label: 'Tavsif', kind: 'textarea' },
      { name: 'sort_order', label: 'Tartib raqami', kind: 'number' },
    ],
    defaults: { name: '', country_id: null, start_year: null, end_year: null, description: '', sort_order: 0 },
  },

  events: {
    title: 'Tarixiy voqealar',
    singular: 'Tarixiy voqea',
    crud: api.events as unknown as ResourceConfig['crud'],
    filterByCountry: true,
    columns: [
      { key: 'title', label: 'Nomi' },
      { key: 'date_text', label: 'Sana' },
      { key: 'start_year', label: 'Yil' },
    ],
    fields: [
      { name: 'title', label: 'Nomi', kind: 'text', required: true },
      { name: 'country_id', label: 'Davlat', kind: 'select', optionsFrom: 'countries', required: true },
      { name: 'period_id', label: 'Tarixiy davr', kind: 'select', optionsFrom: 'periods' },
      { name: 'date_text', label: 'Sana (matn)', kind: 'text', hint: 'Masalan: 1370-yil yoki mil.avv. 329-yil' },
      { name: 'start_year', label: 'Boshlanish yili', kind: 'number', hint: YEAR_HINT },
      { name: 'end_year', label: 'Tugash yili', kind: 'number' },
      { name: 'summary', label: 'Qisqa izoh', kind: 'textarea' },
      { name: 'content', label: 'Batafsil kontent', kind: 'blocks' },
      { name: 'image_id', label: 'Rasm', kind: 'select', optionsFrom: 'images' },
      { name: 'tags', label: 'Teglar', kind: 'tags' },
      {
        name: 'importance',
        label: 'Ahamiyati',
        kind: 'select',
        options: [1, 2, 3, 4, 5].map((value) => ({ value: String(value), label: String(value) })),
        hint: 'Xronologiyada belgining kattaligini belgilaydi (1–5).',
      },
      { name: 'is_published', label: 'Chop etilgan', kind: 'checkbox' },
    ],
    defaults: {
      title: '',
      country_id: null,
      period_id: null,
      date_text: '',
      start_year: null,
      end_year: null,
      summary: '',
      content: [],
      image_id: null,
      tags: [],
      importance: 3,
      is_published: true,
    },
  },

  figures: {
    title: 'Tarixiy shaxslar',
    singular: 'Tarixiy shaxs',
    crud: api.figures as unknown as ResourceConfig['crud'],
    filterByCountry: true,
    columns: [
      { key: 'name', label: 'Ismi' },
      { key: 'role', label: 'Faoliyati' },
      { key: 'birth_year', label: 'Tugʻilgan' },
    ],
    fields: [
      { name: 'name', label: 'Ismi', kind: 'text', required: true },
      { name: 'country_id', label: 'Davlat', kind: 'select', optionsFrom: 'countries', required: true },
      { name: 'period_id', label: 'Tarixiy davr', kind: 'select', optionsFrom: 'periods' },
      { name: 'role', label: 'Faoliyati', kind: 'text' },
      { name: 'birth_date_text', label: 'Tugʻilgan sana (matn)', kind: 'text' },
      { name: 'death_date_text', label: 'Vafot sanasi (matn)', kind: 'text' },
      { name: 'birth_year', label: 'Tugʻilgan yili', kind: 'number', hint: YEAR_HINT },
      { name: 'death_year', label: 'Vafot yili', kind: 'number' },
      { name: 'summary', label: 'Qisqa izoh', kind: 'textarea' },
      { name: 'biography', label: 'Tarjimai hol', kind: 'blocks' },
      { name: 'image_id', label: 'Portret', kind: 'select', optionsFrom: 'images' },
      { name: 'tags', label: 'Teglar', kind: 'tags' },
      { name: 'is_published', label: 'Chop etilgan', kind: 'checkbox' },
    ],
    defaults: {
      name: '',
      country_id: null,
      period_id: null,
      role: '',
      birth_date_text: '',
      death_date_text: '',
      birth_year: null,
      death_year: null,
      summary: '',
      biography: [],
      image_id: null,
      tags: [],
      is_published: true,
    },
  },

  articles: {
    title: 'Maqolalar',
    singular: 'Maqola',
    crud: api.articles as unknown as ResourceConfig['crud'],
    filterByCountry: true,
    columns: [
      { key: 'title', label: 'Sarlavha' },
      { key: 'sort_order', label: 'Tartib' },
    ],
    fields: [
      { name: 'title', label: 'Sarlavha', kind: 'text', required: true },
      { name: 'country_id', label: 'Davlat', kind: 'select', optionsFrom: 'countries', required: true },
      { name: 'period_id', label: 'Tarixiy davr', kind: 'select', optionsFrom: 'periods' },
      { name: 'summary', label: 'Qisqa izoh', kind: 'textarea' },
      { name: 'content', label: 'Maqola matni', kind: 'blocks' },
      { name: 'cover_image_id', label: 'Muqova rasmi', kind: 'select', optionsFrom: 'images' },
      { name: 'tags', label: 'Teglar', kind: 'tags' },
      { name: 'sort_order', label: 'Tartib raqami', kind: 'number' },
      { name: 'is_published', label: 'Chop etilgan', kind: 'checkbox' },
    ],
    defaults: {
      title: '',
      country_id: null,
      period_id: null,
      summary: '',
      content: [],
      cover_image_id: null,
      tags: [],
      sort_order: 0,
      is_published: true,
    },
  },

  sources: {
    title: 'Manbalar',
    singular: 'Manba',
    crud: api.sources as unknown as ResourceConfig['crud'],
    filterByCountry: true,
    columns: [
      { key: 'title', label: 'Nomi' },
      { key: 'author', label: 'Muallif' },
      { key: 'year', label: 'Yil' },
    ],
    fields: [
      { name: 'title', label: 'Nomi', kind: 'text', required: true },
      { name: 'country_id', label: 'Davlat', kind: 'select', optionsFrom: 'countries' },
      { name: 'author', label: 'Muallif', kind: 'text' },
      { name: 'publication', label: 'Nashriyot / nashr', kind: 'text' },
      { name: 'year', label: 'Yil', kind: 'number' },
      { name: 'url', label: 'Havola', kind: 'text' },
      { name: 'notes', label: 'Izoh', kind: 'textarea' },
    ],
    defaults: { title: '', country_id: null, author: '', publication: '', year: null, url: '', notes: '' },
  },

  images: {
    title: 'Rasmlar',
    singular: 'Rasm',
    description: 'Rasmni kompyuterdan yuklang yoki tashqi havolani kiriting.',
    crud: api.images as unknown as ResourceConfig['crud'],
    filterByCountry: true,
    columns: [
      { key: 'title', label: 'Nomi' },
      { key: 'url', label: 'Havola' },
      { key: 'kind', label: 'Turi' },
    ],
    fields: [
      { name: 'url', label: 'Havola', kind: 'text', required: true },
      { name: 'title', label: 'Nomi', kind: 'text' },
      { name: 'country_id', label: 'Davlat', kind: 'select', optionsFrom: 'countries' },
      { name: 'caption', label: 'Izoh', kind: 'textarea' },
      { name: 'credit', label: 'Muallif / manba', kind: 'text' },
      {
        name: 'kind',
        label: 'Turi',
        kind: 'select',
        options: [
          { value: 'general', label: 'Umumiy' },
          { value: 'portrait', label: 'Portret' },
          { value: 'building', label: 'Meʼmoriy obida' },
          { value: 'map', label: 'Qadimiy xarita' },
          { value: 'document', label: 'Hujjat' },
          { value: 'artifact', label: 'Arxeologik topilma' },
        ],
      },
    ],
    defaults: { url: '', title: '', country_id: null, caption: '', credit: '', kind: 'general' },
  },

  categories: {
    title: 'Kategoriyalar',
    singular: 'Kategoriya',
    description: 'Erkin taksonomiya — voqealar, shaxslar va maqolalarni guruhlash uchun.',
    crud: api.categories as unknown as ResourceConfig['crud'],
    columns: [
      { key: 'name', label: 'Nomi' },
      { key: 'kind', label: 'Turi' },
      { key: 'slug', label: 'Slug' },
    ],
    fields: [
      { name: 'name', label: 'Nomi', kind: 'text', required: true },
      {
        name: 'kind',
        label: 'Turi',
        kind: 'select',
        options: [
          { value: 'general', label: 'Umumiy' },
          { value: 'event', label: 'Voqealar uchun' },
          { value: 'figure', label: 'Shaxslar uchun' },
          { value: 'article', label: 'Maqolalar uchun' },
          { value: 'period', label: 'Davrlar uchun' },
        ],
      },
      { name: 'description', label: 'Tavsif', kind: 'textarea' },
      { name: 'color', label: 'Rang', kind: 'text', hint: 'Masalan: #d9a441' },
      { name: 'sort_order', label: 'Tartib raqami', kind: 'number' },
    ],
    defaults: { name: '', kind: 'general', description: '', color: '', sort_order: 0 },
  },

  snapshots: {
    title: 'Xarita qatlamlari',
    singular: 'Xarita qatlami',
    description:
      'Tarixiy siyosiy xarita qatlamlari. GeoJSON (FeatureCollection) yuklansa, vaqt slayderi shu qatlamni koʻrsatadi.',
    // Admin panelda chop etilmagan qatlamlar ham ko'rinishi kerak.
    crud: {
      ...api.snapshots,
      list: () => api.snapshots.list(false),
    } as unknown as ResourceConfig['crud'],
    columns: [
      { key: 'name', label: 'Nomi' },
      { key: 'year', label: 'Yil' },
      { key: 'is_published', label: 'Chop etilgan' },
    ],
    fields: [
      { name: 'name', label: 'Nomi', kind: 'text', required: true },
      { name: 'year', label: 'Yil', kind: 'number', required: true, hint: YEAR_HINT },
      { name: 'description', label: 'Tavsif', kind: 'textarea' },
      { name: 'attribution', label: 'Maʼlumot manbasi', kind: 'text' },
      { name: 'geojson', label: 'GeoJSON', kind: 'json', hint: 'FeatureCollection koʻrinishidagi JSON.' },
      { name: 'is_published', label: 'Chop etilgan', kind: 'checkbox' },
    ],
    defaults: { name: '', year: 1000, description: '', attribution: '', geojson: null, is_published: false },
  },

  users: {
    title: 'Foydalanuvchilar',
    singular: 'Foydalanuvchi',
    description: 'Muharrir kontent yarata oladi, administrator esa foydalanuvchilarni ham boshqaradi.',
    crud: api.auth.users as unknown as ResourceConfig['crud'],
    columns: [
      { key: 'username', label: 'Login' },
      { key: 'full_name', label: 'Ismi' },
      { key: 'role', label: 'Roli' },
    ],
    fields: [
      { name: 'username', label: 'Login', kind: 'text', required: true, createOnly: true },
      { name: 'password', label: 'Parol', kind: 'password', hint: 'Kamida 8 belgi.' },
      { name: 'full_name', label: 'Ismi', kind: 'text' },
      { name: 'email', label: 'Email', kind: 'text' },
      {
        name: 'role',
        label: 'Roli',
        kind: 'select',
        options: [
          { value: 'admin', label: 'Administrator' },
          { value: 'editor', label: 'Muharrir' },
          { value: 'viewer', label: 'Kuzatuvchi' },
        ],
      },
      { name: 'is_active', label: 'Faol', kind: 'checkbox' },
    ],
    defaults: { username: '', password: '', full_name: '', email: '', role: 'editor', is_active: true },
  },
};
