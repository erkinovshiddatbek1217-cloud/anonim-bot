/**
 * Universal CRUD sahifasi.
 *
 * `resources.ts` dagi konfiguratsiya asosida ro'yxat, forma va amallarni quradi.
 * Shu tufayli yangi model qo'shilganda alohida sahifa yozish shart emas.
 */

import { useCallback, useEffect, useMemo, useState } from 'react';
import { ApiError, api } from '../../lib/api';
import type { ContentBlock, CountrySummary, ImageRef, Period, Source } from '../../lib/types';
import { BlockEditor } from '../../components/admin/BlockEditor';
import {
  CheckboxField,
  NumberField,
  SelectField,
  TagField,
  TextArea,
  TextField,
  type Option,
} from '../../components/admin/Fields';
import { EmptyState, ErrorState, Loading } from '../../components/States';
import { RESOURCES, type FieldConfig, type OptionSource } from './resources';

type Row = Record<string, unknown> & { id: number };

interface Props {
  resource: keyof typeof RESOURCES;
}

const EMPTY_OPTIONS: Record<OptionSource, Option[]> = {
  countries: [],
  periods: [],
  images: [],
  sources: [],
};

export default function ResourcePage({ resource }: Props) {
  const config = RESOURCES[resource];

  const [rows, setRows] = useState<Row[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [countryFilter, setCountryFilter] = useState<string>('');
  const [options, setOptions] = useState(EMPTY_OPTIONS);
  const [draft, setDraft] = useState<Record<string, unknown> | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);

  const neededSources = useMemo(() => {
    const set = new Set<OptionSource>();
    for (const field of config.fields) if (field.optionsFrom) set.add(field.optionsFrom);
    if (config.filterByCountry) set.add('countries');
    return [...set];
  }, [config]);

  const load = useCallback(() => {
    setLoading(true);
    setError(null);
    const params = config.filterByCountry && countryFilter ? { country_id: Number(countryFilter) } : {};
    config.crud
      .list(params)
      .then((value) => setRows(value as Row[]))
      .catch((cause: unknown) =>
        setError(cause instanceof ApiError ? cause.message : 'Roʻyxatni yuklab boʻlmadi.'),
      )
      .finally(() => setLoading(false));
  }, [config, countryFilter]);

  useEffect(load, [load]);

  // Bog'liq ro'yxatlar (davlatlar, davrlar, rasmlar, manbalar) — select maydonlari uchun.
  useEffect(() => {
    let active = true;
    const tasks: Promise<void>[] = [];
    const next: Record<OptionSource, Option[]> = { ...EMPTY_OPTIONS };

    if (neededSources.includes('countries')) {
      tasks.push(
        api.countries
          .list()
          .then((values: CountrySummary[]) => {
            next.countries = values.map((item) => ({
              value: String(item.id),
              label: item.name,
            }));
          })
          .catch(() => undefined),
      );
    }
    if (neededSources.includes('periods')) {
      tasks.push(
        api.periods
          .list({ limit: 1000 })
          .then((values: Period[]) => {
            next.periods = values.map((item) => ({ value: String(item.id), label: item.name }));
          })
          .catch(() => undefined),
      );
    }
    if (neededSources.includes('images')) {
      tasks.push(
        api.images
          .list({ limit: 500 })
          .then((values: ImageRef[]) => {
            next.images = values.map((item) => ({
              value: String(item.id),
              label: item.title || item.filename || item.url,
            }));
          })
          .catch(() => undefined),
      );
    }
    if (neededSources.includes('sources')) {
      tasks.push(
        api.sources
          .list({ limit: 500 })
          .then((values: Source[]) => {
            next.sources = values.map((item) => ({ value: String(item.id), label: item.title }));
          })
          .catch(() => undefined),
      );
    }

    void Promise.all(tasks).then(() => {
      if (active) setOptions(next);
    });
    return () => {
      active = false;
    };
  }, [neededSources]);

  const startCreate = () => {
    setDraft({ ...config.defaults });
    setEditingId(null);
    setFormError(null);
  };

  const startEdit = (row: Row) => {
    const next: Record<string, unknown> = { ...config.defaults };
    for (const field of config.fields) {
      if (field.kind === 'password') continue;
      if (row[field.name] !== undefined) next[field.name] = row[field.name];
    }
    setDraft(next);
    setEditingId(row.id);
    setFormError(null);
  };

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!draft) return;
    setSaving(true);
    setFormError(null);

    const payload: Record<string, unknown> = {};
    for (const field of config.fields) {
      if (editingId !== null && field.createOnly) continue;
      const value = draft[field.name];
      if (field.kind === 'password' && (!value || value === '')) continue;
      if (field.kind === 'select' && (value === '' || value === null)) {
        payload[field.name] = null;
        continue;
      }
      if (field.kind === 'select' && field.optionsFrom) {
        payload[field.name] = Number(value);
        continue;
      }
      payload[field.name] = value;
    }

    try {
      if (editingId === null) await config.crud.create(payload);
      else await config.crud.update(editingId, payload);
      setDraft(null);
      setEditingId(null);
      load();
    } catch (cause: unknown) {
      setFormError(cause instanceof ApiError ? cause.message : 'Saqlab boʻlmadi.');
    } finally {
      setSaving(false);
    }
  };

  const remove = async (row: Row) => {
    const label = String(row.title ?? row.name ?? row.username ?? row.id);
    if (!window.confirm(`"${label}" oʻchirilsinmi? Bu amalni bekor qilib boʻlmaydi.`)) return;
    try {
      await config.crud.remove(row.id);
      load();
    } catch (cause: unknown) {
      setError(cause instanceof ApiError ? cause.message : 'Oʻchirib boʻlmadi.');
    }
  };

  const uploadFile = async (file: File) => {
    setUploading(true);
    setFormError(null);
    try {
      const image = await api.uploadImage(file);
      setDraft((current) => (current ? { ...current, url: image.url, title: current.title || file.name } : current));
      load();
    } catch (cause: unknown) {
      setFormError(cause instanceof ApiError ? cause.message : 'Faylni yuklab boʻlmadi.');
    } finally {
      setUploading(false);
    }
  };

  const renderField = (field: FieldConfig) => {
    if (editingId !== null && field.createOnly) return null;
    const id = `field-${String(resource)}-${field.name}`;
    const value = draft?.[field.name];

    switch (field.kind) {
      case 'textarea':
        return (
          <TextArea
            key={field.name}
            id={id}
            label={field.label}
            hint={field.hint}
            value={String(value ?? '')}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
      case 'number':
        return (
          <NumberField
            key={field.name}
            id={id}
            label={field.label}
            hint={field.hint}
            value={typeof value === 'number' ? value : value ? Number(value) : null}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
      case 'select':
        return (
          <SelectField
            key={field.name}
            id={id}
            label={field.label}
            hint={field.hint}
            value={value === null || value === undefined ? '' : String(value)}
            options={field.options ?? (field.optionsFrom ? options[field.optionsFrom] : [])}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
      case 'checkbox':
        return (
          <CheckboxField
            key={field.name}
            id={id}
            label={field.label}
            hint={field.hint}
            value={Boolean(value)}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
      case 'tags':
        return (
          <TagField
            key={field.name}
            id={id}
            label={field.label}
            value={Array.isArray(value) ? (value as string[]) : []}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
      case 'blocks':
        return (
          <BlockEditor
            key={field.name}
            label={field.label}
            value={Array.isArray(value) ? (value as ContentBlock[]) : []}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
      case 'json':
        return (
          <TextArea
            key={field.name}
            id={id}
            label={field.label}
            hint={field.hint}
            rows={6}
            value={value ? JSON.stringify(value, null, 2) : ''}
            onChange={(next) => {
              setDraft((current) => {
                if (!next.trim()) return { ...current, [field.name]: null };
                try {
                  return { ...current, [field.name]: JSON.parse(next) };
                } catch {
                  // Yaroqsiz JSON — matn saqlanmaydi, foydalanuvchi davom ettiradi.
                  return current;
                }
              });
            }}
          />
        );
      case 'password':
        return (
          <TextField
            key={field.name}
            id={id}
            label={field.label}
            hint={editingId === null ? field.hint : 'Boʻsh qoldirilsa parol oʻzgarmaydi.'}
            type="password"
            value={String(value ?? '')}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
      default:
        return (
          <TextField
            key={field.name}
            id={id}
            label={field.label}
            hint={field.hint}
            required={field.required}
            value={String(value ?? '')}
            onChange={(next) => setDraft((current) => ({ ...current, [field.name]: next }))}
          />
        );
    }
  };

  const formatCell = (row: Row, key: string): string => {
    const value = row[key];
    if (value === null || value === undefined || value === '') return '—';
    if (typeof value === 'boolean') return value ? 'Ha' : 'Yoʻq';
    return String(value);
  };

  return (
    <div className="admin-page">
      <header className="admin-page__head">
        <div>
          <h2>{config.title}</h2>
          {config.description ? <p className="admin-page__description">{config.description}</p> : null}
        </div>
        <div className="admin-page__head-actions">
          {config.filterByCountry ? (
            <select
              className="input input--narrow"
              value={countryFilter}
              onChange={(event) => setCountryFilter(event.target.value)}
              aria-label="Davlat boʻyicha filtr"
            >
              <option value="">Barcha davlatlar</option>
              {options.countries.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          ) : null}
          <button type="button" className="btn btn--primary" onClick={startCreate}>
            + {config.singular}
          </button>
        </div>
      </header>

      {draft ? (
        <form className="admin-form" onSubmit={submit}>
          <h3>{editingId === null ? `Yangi ${config.singular.toLowerCase()}` : `${config.singular}ni tahrirlash`}</h3>

          {resource === 'images' ? (
            <div className="admin-form__upload">
              <label className="btn" htmlFor="image-upload">
                {uploading ? 'Yuklanmoqda…' : 'Kompyuterdan rasm yuklash'}
              </label>
              <input
                id="image-upload"
                type="file"
                accept="image/jpeg,image/png,image/webp,image/gif"
                className="visually-hidden"
                onChange={(event) => {
                  const file = event.target.files?.[0];
                  if (file) void uploadFile(file);
                  event.target.value = '';
                }}
              />
              {typeof draft.url === 'string' && draft.url ? (
                <img className="admin-form__preview" src={draft.url} alt="" />
              ) : null}
            </div>
          ) : null}

          <div className="admin-form__grid">{config.fields.map(renderField)}</div>

          {formError ? <p className="admin-form__error">{formError}</p> : null}

          <div className="admin-form__actions">
            <button type="submit" className="btn btn--primary" disabled={saving}>
              {saving ? 'Saqlanmoqda…' : 'Saqlash'}
            </button>
            <button type="button" className="btn btn--ghost" onClick={() => setDraft(null)}>
              Bekor qilish
            </button>
          </div>
        </form>
      ) : null}

      {loading ? (
        <Loading />
      ) : error ? (
        <ErrorState message={error} onRetry={load} />
      ) : rows.length === 0 ? (
        <EmptyState
          title="Yozuvlar yoʻq"
          description={`Hozircha birorta ${config.singular.toLowerCase()} qoʻshilmagan.`}
          action={
            <button type="button" className="btn btn--primary" onClick={startCreate}>
              + {config.singular}
            </button>
          }
        />
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                {config.columns.map((column) => (
                  <th key={column.key}>{column.label}</th>
                ))}
                <th aria-label="Amallar" />
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id}>
                  {config.columns.map((column) => (
                    <td key={column.key}>{formatCell(row, column.key)}</td>
                  ))}
                  <td className="table__actions">
                    <button type="button" className="btn btn--ghost" onClick={() => startEdit(row)}>
                      Tahrirlash
                    </button>
                    <button type="button" className="btn btn--danger" onClick={() => void remove(row)}>
                      Oʻchirish
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
