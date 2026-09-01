/**
 * Davlat ma'lumotlari paneli — platformaning asosiy o'qish yuzasi.
 *
 * Desktopda o'ngda ochiladi, mobil qurilmada pastdan ko'tariladigan varaq
 * (bottom sheet) ko'rinishida bo'ladi (uslublar `app.css` da).
 */

import { useEffect, useMemo, useRef, useState } from 'react';
import { formatLifespan, formatNumber, formatYearRange } from '../lib/format';
import { renderInline } from '../lib/inline';
import type { CountryDetail, HistoricalEvent, HistoricalFigure, Source } from '../lib/types';
import { ContentBlocks } from './ContentBlocks';
import { EmptyState, ErrorState, Loading } from './States';
import { Flag } from './Flag';

type TabId = 'tarix' | 'voqealar' | 'shaxslar' | 'manbalar' | 'galereya';

interface Tab {
  id: TabId;
  label: string;
  count?: number;
}

interface Props {
  country: CountryDetail | null;
  loading: boolean;
  error: string | null;
  offline: boolean;
  /** Xaritada tanlangan, lekin bazada mavjud bo'lmagan hudud nomi. */
  fallbackName: string | null;
  onClose: () => void;
  onRetry: () => void;
}

function EventCard({ event }: { event: HistoricalEvent }) {
  const [open, setOpen] = useState(false);
  const hasDetails = event.content.length > 0 || event.sources.length > 0;
  const period = event.date_text || formatYearRange(event.start_year, event.end_year);

  return (
    <article className={`event${open ? ' event--open' : ''}`}>
      <div className="event__marker" data-importance={event.importance} aria-hidden="true" />
      <div className="event__body">
        {period ? <span className="event__date">{period}</span> : null}
        <h4 className="event__title">{event.title}</h4>
        {event.summary ? <p className="event__summary">{renderInline(event.summary)}</p> : null}

        {open ? (
          <div className="event__details">
            <ContentBlocks blocks={event.content} />
            {event.sources.length > 0 ? (
              <p className="event__sources">
                <span className="content__source-label">Manba</span>
                {event.sources.map((source) => source.title).join('; ')}
              </p>
            ) : null}
          </div>
        ) : null}

        <div className="event__footer">
          {event.tags.map((tag) => (
            <span key={tag} className="tag">
              {tag}
            </span>
          ))}
          {hasDetails ? (
            <button type="button" className="event__toggle" onClick={() => setOpen((v) => !v)}>
              {open ? 'Yopish' : 'Batafsil'}
            </button>
          ) : null}
        </div>
      </div>
    </article>
  );
}

function FigureCard({ figure }: { figure: HistoricalFigure }) {
  const [open, setOpen] = useState(false);
  const lifespan =
    figure.birth_date_text || figure.death_date_text
      ? [figure.birth_date_text, figure.death_date_text].filter(Boolean).join(' — ')
      : formatLifespan(figure.birth_year, figure.death_year);

  return (
    <article className="figure">
      <div className="figure__avatar" aria-hidden="true">
        {figure.image ? (
          <img src={figure.image.url} alt="" loading="lazy" />
        ) : (
          <span>{figure.name.slice(0, 1)}</span>
        )}
      </div>
      <div className="figure__body">
        <h4>{figure.name}</h4>
        {figure.role ? <span className="figure__role">{figure.role}</span> : null}
        {lifespan ? <span className="figure__life">{lifespan}</span> : null}
        {figure.summary ? <p>{renderInline(figure.summary)}</p> : null}
        {open ? <ContentBlocks blocks={figure.biography} /> : null}
        {figure.biography.length > 0 ? (
          <button type="button" className="event__toggle" onClick={() => setOpen((v) => !v)}>
            {open ? 'Yopish' : 'Batafsil'}
          </button>
        ) : null}
      </div>
    </article>
  );
}

function SourceItem({ source }: { source: Source }) {
  const meta = [source.author, source.publication, source.year ? `${source.year}-yil` : null]
    .filter(Boolean)
    .join(' · ');
  return (
    <li className="source">
      <span className="source__title">
        {source.url ? (
          <a href={source.url} target="_blank" rel="noreferrer noopener">
            {source.title}
          </a>
        ) : (
          source.title
        )}
      </span>
      {meta ? <span className="source__meta">{meta}</span> : null}
      {source.notes ? <span className="source__notes">{source.notes}</span> : null}
    </li>
  );
}

export function CountryPanel({
  country,
  loading,
  error,
  offline,
  fallbackName,
  onClose,
  onRetry,
}: Props) {
  const [tab, setTab] = useState<TabId>('tarix');
  const [periodId, setPeriodId] = useState<number | null>(null);
  const panelRef = useRef<HTMLElement>(null);

  // Davlat almashganda holatni tiklaymiz va panelni tepaga qaytaramiz.
  useEffect(() => {
    setTab('tarix');
    setPeriodId(null);
    panelRef.current?.scrollTo({ top: 0 });
  }, [country?.id]);

  const events = useMemo(
    () =>
      (country?.events ?? []).filter(
        (event) => periodId === null || event.period_id === periodId,
      ),
    [country, periodId],
  );
  const figures = useMemo(
    () =>
      (country?.figures ?? []).filter(
        (figure) => periodId === null || figure.period_id === periodId,
      ),
    [country, periodId],
  );

  const images = useMemo(() => {
    if (!country) return [];
    const collected = [...country.images];
    for (const figure of country.figures) if (figure.image) collected.push(figure.image);
    for (const event of country.events) if (event.image) collected.push(event.image);
    const seen = new Set<number>();
    return collected.filter((image) => !seen.has(image.id) && seen.add(image.id));
  }, [country]);

  const tabs: Tab[] = useMemo(
    () => [
      { id: 'tarix', label: 'Tarix' },
      { id: 'voqealar', label: 'Voqealar', count: country?.events.length ?? 0 },
      { id: 'shaxslar', label: 'Shaxslar', count: country?.figures.length ?? 0 },
      { id: 'galereya', label: 'Galereya', count: images.length },
      { id: 'manbalar', label: 'Manbalar', count: country?.sources.length ?? 0 },
    ],
    [country, images.length],
  );

  if (loading) {
    return (
      <aside className="panel panel--busy" aria-live="polite">
        <Loading label="Maʼlumotlar yuklanmoqda…" />
      </aside>
    );
  }

  if (error) {
    return (
      <aside className="panel panel--busy">
        <button type="button" className="panel__close" onClick={onClose} aria-label="Yopish">
          ✕
        </button>
        {offline || !fallbackName ? (
          <ErrorState message={error} offline={offline} onRetry={onRetry} />
        ) : (
          <EmptyState
            title={fallbackName}
            description="Bu hudud uchun maʼlumotlar bazasida yozuv yaratilmagan. Administrator panelidan qoʻshishingiz mumkin."
            icon="◌"
          />
        )}
      </aside>
    );
  }

  if (!country) return null;

  const meta = [
    { label: 'Poytaxt', value: country.capital },
    { label: 'Pul birligi', value: country.currency },
    { label: 'Qitʼa', value: country.continent },
    { label: 'Til', value: country.languages },
    { label: 'Aholi', value: country.population ? formatNumber(country.population) : null },
    { label: 'Maydon', value: country.area_km2 ? `${formatNumber(country.area_km2)} km²` : null },
    { label: 'Kod', value: country.iso3 },
  ].filter((item) => Boolean(item.value));

  return (
    <aside className="panel" ref={panelRef} aria-label={`${country.name} haqida maʼlumot`}>
      <button type="button" className="panel__close" onClick={onClose} aria-label="Panelni yopish">
        ✕
      </button>

      <header className="panel__header">
        <Flag
          emoji={country.flag_emoji}
          url={country.flag_url}
          iso2={country.iso2}
          iso3={country.iso3}
          name={country.name}
          size="lg"
        />
        <div>
          <h2 className="panel__title">{country.name}</h2>
          {country.official_name ? (
            <p className="panel__official">{country.official_name}</p>
          ) : null}
        </div>
      </header>

      <dl className="panel__meta">
        {meta.map((item) => (
          <div key={item.label}>
            <dt>{item.label}</dt>
            <dd>{item.value}</dd>
          </div>
        ))}
      </dl>

      <nav className="panel__tabs" role="tablist" aria-label="Boʻlimlar">
        {tabs.map((item) => (
          <button
            key={item.id}
            type="button"
            role="tab"
            id={`tab-${item.id}`}
            aria-selected={tab === item.id}
            aria-controls={`panel-${item.id}`}
            className={`panel__tab${tab === item.id ? ' panel__tab--active' : ''}`}
            onClick={() => setTab(item.id)}
          >
            {item.label}
            {item.count ? <span className="panel__tab-count">{item.count}</span> : null}
          </button>
        ))}
      </nav>

      {country.periods.length > 0 && (tab === 'voqealar' || tab === 'shaxslar') ? (
        <div className="panel__periods" role="group" aria-label="Tarixiy davrlar boʻyicha filtr">
          <button
            type="button"
            className={`chip${periodId === null ? ' chip--active' : ''}`}
            onClick={() => setPeriodId(null)}
          >
            Barcha davrlar
          </button>
          {country.periods.map((period) => (
            <button
              key={period.id}
              type="button"
              className={`chip${periodId === period.id ? ' chip--active' : ''}`}
              onClick={() => setPeriodId(period.id)}
              title={formatYearRange(period.start_year, period.end_year)}
            >
              {period.name}
            </button>
          ))}
        </div>
      ) : null}

      <div className="panel__content" role="tabpanel" id={`panel-${tab}`} aria-labelledby={`tab-${tab}`}>
        {tab === 'tarix' ? (
          <>
            {country.short_description ? (
              <p className="panel__lead">{renderInline(country.short_description)}</p>
            ) : null}
            <ContentBlocks blocks={country.content} />
            {country.periods.length > 0 ? (
              <section className="panel__section">
                <h3 className="panel__section-title">Tarixiy davrlar</h3>
                <ol className="periods">
                  {country.periods.map((period) => (
                    <li key={period.id}>
                      <span className="periods__years">
                        {formatYearRange(period.start_year, period.end_year) || '—'}
                      </span>
                      <div>
                        <strong>{period.name}</strong>
                        {period.description ? <p>{period.description}</p> : null}
                      </div>
                    </li>
                  ))}
                </ol>
              </section>
            ) : null}
            {country.articles.length > 0 ? (
              <section className="panel__section">
                <h3 className="panel__section-title">Maqolalar</h3>
                <ul className="articles">
                  {country.articles.map((article) => (
                    <li key={article.id}>
                      <strong>{article.title}</strong>
                      {article.summary ? <p>{article.summary}</p> : null}
                    </li>
                  ))}
                </ul>
              </section>
            ) : null}
            {!country.short_description &&
            country.content.length === 0 &&
            country.periods.length === 0 &&
            country.articles.length === 0 ? (
              <EmptyState
                title="Maʼlumot hali kiritilmagan"
                description="Bu davlat uchun tarixiy maʼlumotlar hali kiritilmagan."
                icon="◌"
              />
            ) : null}
          </>
        ) : null}

        {tab === 'voqealar' ? (
          events.length > 0 ? (
            <div className="events">
              {events.map((event) => (
                <EventCard key={event.id} event={event} />
              ))}
            </div>
          ) : (
            <EmptyState
              title="Voqealar yoʻq"
              description="Bu davlat uchun tarixiy voqealar hali kiritilmagan."
              icon="◌"
            />
          )
        ) : null}

        {tab === 'shaxslar' ? (
          figures.length > 0 ? (
            <div className="figures">
              {figures.map((figure) => (
                <FigureCard key={figure.id} figure={figure} />
              ))}
            </div>
          ) : (
            <EmptyState
              title="Shaxslar yoʻq"
              description="Bu davlat uchun tarixiy shaxslar hali kiritilmagan."
              icon="◌"
            />
          )
        ) : null}

        {tab === 'galereya' ? (
          images.length > 0 ? (
            <ContentBlocks
              blocks={[
                {
                  type: 'gallery',
                  items: images.map((image) => ({
                    url: image.url,
                    caption: image.caption ?? image.title ?? '',
                    credit: image.credit ?? '',
                  })),
                },
              ]}
            />
          ) : (
            <EmptyState
              title="Rasmlar yoʻq"
              description="Bu davlat uchun rasmlar hali yuklanmagan."
              icon="◌"
            />
          )
        ) : null}

        {tab === 'manbalar' ? (
          country.sources.length > 0 ? (
            <ul className="sources">
              {country.sources.map((source) => (
                <SourceItem key={source.id} source={source} />
              ))}
            </ul>
          ) : (
            <EmptyState
              title="Manbalar yoʻq"
              description="Bu davlat uchun manbalar hali kiritilmagan."
              icon="◌"
            />
          )
        ) : null}
      </div>
    </aside>
  );
}
