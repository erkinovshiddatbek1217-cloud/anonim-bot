/** Bitta davlatni tahrirlash: asosiy ma'lumotlar va tarixiy kontent. */

import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ApiError, api } from '../../lib/api';
import type { ContentBlock, CountryDetail } from '../../lib/types';
import { BlockEditor } from '../../components/admin/BlockEditor';
import { NumberField, TextArea, TextField } from '../../components/admin/Fields';
import { ErrorState, Loading } from '../../components/States';

type Draft = Partial<CountryDetail> & { content: ContentBlock[] };

export default function CountryEditPage() {
  const { countryId } = useParams();
  const navigate = useNavigate();
  const [country, setCountry] = useState<CountryDetail | null>(null);
  const [draft, setDraft] = useState<Draft | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const load = useCallback(() => {
    if (!countryId) return;
    setError(null);
    api.countries
      .get(Number(countryId))
      .then((value) => {
        setCountry(value);
        setDraft({ ...value, content: value.content ?? [] });
      })
      .catch((cause: unknown) =>
        setError(cause instanceof ApiError ? cause.message : 'Davlatni yuklab boʻlmadi.'),
      );
  }, [countryId]);

  useEffect(load, [load]);

  const set = <K extends keyof Draft>(key: K, value: Draft[K]) => {
    setSaved(false);
    setDraft((current) => (current ? { ...current, [key]: value } : current));
  };

  const save = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!draft || !countryId) return;
    setSaving(true);
    setError(null);
    try {
      const updated = await api.countries.update(Number(countryId), {
        name: draft.name,
        official_name: draft.official_name || null,
        name_en: draft.name_en || null,
        capital: draft.capital || null,
        currency: draft.currency || null,
        currency_code: draft.currency_code || null,
        iso2: draft.iso2 || null,
        iso3: draft.iso3 || null,
        map_id: draft.map_id,
        flag_emoji: draft.flag_emoji || null,
        flag_url: draft.flag_url || null,
        continent: draft.continent || null,
        region: draft.region || null,
        languages: draft.languages || null,
        population: draft.population ?? null,
        area_km2: draft.area_km2 ?? null,
        short_description: draft.short_description || null,
        content: draft.content,
        is_published: draft.is_published ?? true,
      });
      setCountry(updated);
      setDraft({ ...updated, content: updated.content ?? [] });
      setSaved(true);
    } catch (cause: unknown) {
      setError(cause instanceof ApiError ? cause.message : 'Saqlab boʻlmadi.');
    } finally {
      setSaving(false);
    }
  };

  const remove = async () => {
    if (!country) return;
    if (!window.confirm(`"${country.name}" va unga bogʻliq barcha kontent oʻchirilsinmi?`)) return;
    try {
      await api.countries.remove(country.id);
      navigate('/admin/davlatlar', { replace: true });
    } catch (cause: unknown) {
      setError(cause instanceof ApiError ? cause.message : 'Oʻchirib boʻlmadi.');
    }
  };

  if (error && !draft) return <ErrorState message={error} onRetry={load} />;
  if (!draft || !country) return <Loading />;

  return (
    <div className="admin-page">
      <header className="admin-page__head">
        <div>
          <Link className="admin-page__back" to="/admin/davlatlar">
            ← Davlatlar
          </Link>
          <h2>
            {draft.flag_emoji ? <span aria-hidden="true">{draft.flag_emoji} </span> : null}
            {draft.name}
          </h2>
          <p className="admin-page__description">
            Xarita kodi: <code>{country.map_id}</code> · {country.events.length} voqea ·{' '}
            {country.figures.length} shaxs · {country.periods.length} davr
          </p>
        </div>
        <div className="admin-page__head-actions">
          <button type="button" className="btn btn--danger" onClick={() => void remove()}>
            Oʻchirish
          </button>
        </div>
      </header>

      <form className="admin-form" onSubmit={save}>
        <h3>Asosiy maʼlumotlar</h3>
        <div className="admin-form__grid">
          <TextField id="c-name" label="Nomi" required value={draft.name ?? ''} onChange={(v) => set('name', v)} />
          <TextField
            id="c-official"
            label="Rasmiy nomi"
            value={draft.official_name ?? ''}
            onChange={(v) => set('official_name', v)}
          />
          <TextField id="c-capital" label="Poytaxt" value={draft.capital ?? ''} onChange={(v) => set('capital', v)} />
          <TextField
            id="c-currency"
            label="Pul birligi"
            value={draft.currency ?? ''}
            onChange={(v) => set('currency', v)}
          />
          <TextField
            id="c-flag"
            label="Bayroq (emoji)"
            hint="Masalan 🇺🇿. Boʻsh qoldirsangiz ISO kodi koʻrsatiladi."
            value={draft.flag_emoji ?? ''}
            onChange={(v) => set('flag_emoji', v)}
          />
          <TextField
            id="c-flag-url"
            label="Bayroq rasmi (havola)"
            hint="Agar emoji oʻrniga rasm ishlatmoqchi boʻlsangiz."
            value={draft.flag_url ?? ''}
            onChange={(v) => set('flag_url', v)}
          />
          <TextField id="c-map" label="Xarita kodi" required value={draft.map_id ?? ''} onChange={(v) => set('map_id', v)} />
          <TextField id="c-continent" label="Qitʼa" value={draft.continent ?? ''} onChange={(v) => set('continent', v)} />
          <TextField id="c-region" label="Mintaqa" value={draft.region ?? ''} onChange={(v) => set('region', v)} />
          <TextField id="c-languages" label="Tillar" value={draft.languages ?? ''} onChange={(v) => set('languages', v)} />
          <TextField id="c-iso3" label="ISO3 kodi" value={draft.iso3 ?? ''} onChange={(v) => set('iso3', v)} />
          <NumberField
            id="c-population"
            label="Aholi soni"
            value={draft.population ?? null}
            onChange={(v) => set('population', v)}
          />
          <NumberField
            id="c-area"
            label="Maydoni (km²)"
            value={draft.area_km2 ?? null}
            onChange={(v) => set('area_km2', v)}
          />
        </div>

        <TextArea
          id="c-description"
          label="Qisqa tavsif"
          hint="Panel yuqorisida koʻrinadigan 1–3 jumlalik matn."
          rows={3}
          value={draft.short_description ?? ''}
          onChange={(v) => set('short_description', v)}
        />

        <BlockEditor
          label="Tarixiy kontent"
          value={draft.content}
          onChange={(blocks) => set('content', blocks)}
        />

        {error ? <p className="admin-form__error">{error}</p> : null}
        {saved ? <p className="admin-form__success">Saqlandi.</p> : null}

        <div className="admin-form__actions admin-form__actions--sticky">
          <button type="submit" className="btn btn--primary" disabled={saving}>
            {saving ? 'Saqlanmoqda…' : 'Saqlash'}
          </button>
          <Link className="btn btn--ghost" to="/">
            Xaritada koʻrish
          </Link>
        </div>
      </form>

      <section className="admin-hint">
        <h3>Shu davlat uchun kontent qoʻshish</h3>
        <p>
          Tarixiy davrlar, voqealar, shaxslar va manbalar alohida boʻlimlarda boshqariladi —
          ularni yaratayotganda “Davlat” maydonida shu davlatni tanlang.
        </p>
        <div className="admin-hint__links">
          <Link className="btn" to="/admin/davrlar">
            Tarixiy davrlar
          </Link>
          <Link className="btn" to="/admin/voqealar">
            Voqealar
          </Link>
          <Link className="btn" to="/admin/shaxslar">
            Shaxslar
          </Link>
          <Link className="btn" to="/admin/manbalar">
            Manbalar
          </Link>
        </div>
      </section>
    </div>
  );
}
