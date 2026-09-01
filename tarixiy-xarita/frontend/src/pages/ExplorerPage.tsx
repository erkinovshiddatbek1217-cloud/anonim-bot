/**
 * Asosiy sahifa — xarita va davlat paneli.
 *
 * Ma'lumot oqimi:
 *   1. Lokal TopoJSON asset → xarita geometriyasi;
 *   2. `/api/countries/map` → o'zbekcha nomlar va "kontent bor" belgisi;
 *   3. hudud tanlanganda `/api/countries/by-map-id/{map_id}` → to'liq panel.
 */

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { ApiError, api } from '../lib/api';
import type { CountryDetail, MapCountry, SearchHit } from '../lib/types';
import { loadAtlas, type Atlas } from '../map/atlas';
import { MapCanvas, type MapController } from '../map/MapCanvas';
import { ContinentFilter } from '../components/ContinentFilter';
import { CountryPanel } from '../components/CountryPanel';
import { MapControls } from '../components/MapControls';
import { SearchDialog } from '../components/SearchDialog';
import { Timeline } from '../components/Timeline';
import { ErrorState, Loading } from '../components/States';
import { useUiStore } from '../state/store';
import { useAuth } from '../state/auth';

export default function ExplorerPage() {
  const {
    theme,
    mode,
    projection,
    resolution,
    showLabels,
    continent,
    timelineYear,
    timelineActive,
    toggleTheme,
    toggleMode,
    setProjection,
    setResolution,
    setShowLabels,
    setContinent,
    setTimelineYear,
    setTimelineActive,
  } = useUiStore();
  const { user } = useAuth();

  const controllerRef = useRef<MapController>(null);

  const [atlas, setAtlas] = useState<Atlas | null>(null);
  const [atlasError, setAtlasError] = useState<string | null>(null);
  const [countries, setCountries] = useState<MapCountry[]>([]);
  const [countriesError, setCountriesError] = useState<string | null>(null);

  const [selectedKey, setSelectedKey] = useState<string | null>(null);
  const [fallbackName, setFallbackName] = useState<string | null>(null);
  const [detail, setDetail] = useState<CountryDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState<string | null>(null);
  const [offline, setOffline] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);

  // 1. Xarita geometriyasi.
  useEffect(() => {
    let active = true;
    setAtlasError(null);
    loadAtlas(resolution)
      .then((value) => {
        if (active) setAtlas(value);
      })
      .catch((error: unknown) => {
        if (active) {
          setAtlasError(
            error instanceof Error ? error.message : 'Xarita maʼlumotlarini yuklab boʻlmadi.',
          );
        }
      });
    return () => {
      active = false;
    };
  }, [resolution]);

  // 2. Davlatlar reyestri.
  const loadCountries = useCallback(() => {
    setCountriesError(null);
    api.countries
      .map()
      .then(setCountries)
      .catch((error: unknown) => {
        setCountriesError(
          error instanceof ApiError ? error.message : 'Davlatlar roʻyxatini yuklab boʻlmadi.',
        );
      });
  }, []);

  useEffect(loadCountries, [loadCountries]);

  const labels = useMemo(
    () => new Map(countries.map((country) => [country.map_id, country.name])),
    [countries],
  );
  const contentKeys = useMemo(
    () => new Set(countries.filter((country) => country.has_content).map((c) => c.map_id)),
    [countries],
  );
  const continents = useMemo(() => {
    const values = new Set<string>();
    for (const country of countries) if (country.continent) values.add(country.continent);
    return [...values].sort((a, b) => a.localeCompare(b, 'uz'));
  }, [countries]);
  const highlightKeys = useMemo(() => {
    if (!continent) return null;
    return new Set(
      countries.filter((country) => country.continent === continent).map((c) => c.map_id),
    );
  }, [countries, continent]);

  // 3. Tanlangan davlat tafsilotlari.
  const loadDetail = useCallback((mapId: string) => {
    setDetailLoading(true);
    setDetailError(null);
    setOffline(false);
    api.countries
      .byMapId(mapId)
      .then((value) => {
        setDetail(value);
        setDetailError(null);
      })
      .catch((error: unknown) => {
        setDetail(null);
        if (error instanceof ApiError) {
          setDetailError(error.message);
          setOffline(error.offline);
        } else {
          setDetailError('Maʼlumotni yuklab boʻlmadi.');
        }
      })
      .finally(() => setDetailLoading(false));
  }, []);

  useEffect(() => {
    if (!selectedKey) {
      setDetail(null);
      setDetailError(null);
      return;
    }
    loadDetail(selectedKey);
  }, [selectedKey, loadDetail]);

  const handleSelect = useCallback(
    (key: string | null, feature: { nameEn: string } | null) => {
      setSelectedKey(key);
      setFallbackName(key ? labels.get(key) ?? feature?.nameEn ?? null : null);
    },
    [labels],
  );

  const handleSearchPick = useCallback(
    (hit: SearchHit) => {
      if (hit.country_map_id) {
        setSelectedKey(hit.country_map_id);
        setFallbackName(hit.country_name ?? null);
      }
    },
    [],
  );

  // Mavzu va rejim atributlari — CSS tokenlari shularga tayanadi.
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    document.body.dataset.theme = theme;
    document.documentElement.dataset.mode = mode;
    document.body.dataset.mode = mode;
  }, [theme, mode]);

  // Klaviatura yorliqlari.
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        setSearchOpen(true);
      } else if (event.key === 'Escape' && !searchOpen) {
        setSelectedKey(null);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [searchOpen]);

  const panelOpen = Boolean(selectedKey);

  return (
    <div className={`explorer${panelOpen ? ' explorer--panel' : ''}`}>
      <a className="skip-link" href="#xarita">
        Xaritaga oʻtish
      </a>

      <header className="topbar">
        <div className="topbar__brand">
          <span className="topbar__mark" aria-hidden="true" />
          <div>
            <h1>TARIXIY XARITA</h1>
            <span className="topbar__subtitle">Interaktiv tarixiy xarita platformasi</span>
          </div>
        </div>

        <div className="topbar__actions">
          <button type="button" className="topbar__search" onClick={() => setSearchOpen(true)}>
            <span aria-hidden="true">⌕</span>
            Qidirish
            <kbd>Ctrl K</kbd>
          </button>
          <button
            type="button"
            className="icon-btn"
            onClick={toggleTheme}
            aria-label={theme === 'dark' ? 'Yorugʻ rejim' : 'Qorongʻi rejim'}
            title={theme === 'dark' ? 'Yorugʻ rejim' : 'Qorongʻi rejim'}
          >
            {theme === 'dark' ? '☾' : '☀'}
          </button>
          <button
            type="button"
            className="icon-btn"
            onClick={toggleMode}
            aria-pressed={mode === 'projector'}
            aria-label="Projektor rejimi"
            title="Projektor rejimi (dars uchun yirik interfeys)"
          >
            ▣
          </button>
          <Link className="btn btn--ghost topbar__admin" to={user ? '/admin' : '/admin/kirish'}>
            {user ? 'Admin panel' : 'Kirish'}
          </Link>
        </div>
      </header>

      <main className="explorer__stage" id="xarita">
        {atlasError ? (
          <ErrorState
            message={atlasError}
            onRetry={() => {
              setAtlas(null);
              setAtlasError(null);
              void loadAtlas(resolution).then(setAtlas).catch(() => undefined);
            }}
          />
        ) : !atlas ? (
          <Loading label="Xarita yuklanmoqda…" />
        ) : (
          <MapCanvas
            ref={controllerRef}
            atlas={atlas}
            projection={projection}
            labels={labels}
            contentKeys={contentKeys}
            highlightKeys={highlightKeys}
            selectedKey={selectedKey}
            showLabels={showLabels}
            labelScale={mode === 'projector' ? 1.6 : 1}
            themeKey={`${theme}-${mode}`}
            onSelect={handleSelect}
          />
        )}

        {countriesError ? (
          <div className="explorer__banner" role="alert">
            {countriesError}
            <button type="button" className="btn btn--ghost" onClick={loadCountries}>
              Qayta urinish
            </button>
          </div>
        ) : null}

        {mode === 'student' ? (
          <div className="explorer__overlay explorer__overlay--top">
            <ContinentFilter continents={continents} value={continent} onChange={setContinent} />
          </div>
        ) : null}

        <div className="explorer__overlay explorer__overlay--right">
          <MapControls
            projection={projection}
            resolution={resolution}
            showLabels={showLabels}
            onZoomIn={() => controllerRef.current?.zoomBy(1.5)}
            onZoomOut={() => controllerRef.current?.zoomBy(1 / 1.5)}
            onReset={() => {
              controllerRef.current?.reset();
              setSelectedKey(null);
            }}
            onProjectionChange={setProjection}
            onResolutionChange={setResolution}
            onLabelsChange={setShowLabels}
          />
        </div>

        <div className="explorer__overlay explorer__overlay--bottom">
          <Timeline
            year={timelineYear}
            active={timelineActive}
            onYearChange={setTimelineYear}
            onToggle={setTimelineActive}
          />
          <p className="explorer__legend">
            <span className="explorer__legend-swatch explorer__legend-swatch--content" />
            Maʼlumot kiritilgan
            <span className="explorer__legend-swatch explorer__legend-swatch--empty" />
            Maʼlumot yoʻq
          </p>
        </div>
      </main>

      {panelOpen ? (
        <CountryPanel
          country={detail}
          loading={detailLoading}
          error={detailError}
          offline={offline}
          fallbackName={fallbackName}
          onClose={() => setSelectedKey(null)}
          onRetry={() => selectedKey && loadDetail(selectedKey)}
        />
      ) : null}

      <footer className="footer">
        <span>© 2026 TARIXIY XARITA</span>
        <span>Muallif: Shiddat Erkinov</span>
      </footer>

      <SearchDialog
        open={searchOpen}
        onClose={() => setSearchOpen(false)}
        onPick={handleSearchPick}
      />
    </div>
  );
}
