/** Xarita boshqaruv paneli: masshtab, boshlang'ich holat, rejim va to'liq ekran. */

import { useEffect, useState } from 'react';
import type { MapResolution } from '../map/atlas';
import type { ProjectionKind } from '../map/camera';

interface Props {
  projection: ProjectionKind;
  resolution: MapResolution;
  showLabels: boolean;
  onZoomIn: () => void;
  onZoomOut: () => void;
  onReset: () => void;
  onProjectionChange: (projection: ProjectionKind) => void;
  onResolutionChange: (resolution: MapResolution) => void;
  onLabelsChange: (value: boolean) => void;
}

export function MapControls({
  projection,
  resolution,
  showLabels,
  onZoomIn,
  onZoomOut,
  onReset,
  onProjectionChange,
  onResolutionChange,
  onLabelsChange,
}: Props) {
  const [fullscreen, setFullscreen] = useState(false);

  useEffect(() => {
    const onChange = () => setFullscreen(Boolean(document.fullscreenElement));
    document.addEventListener('fullscreenchange', onChange);
    return () => document.removeEventListener('fullscreenchange', onChange);
  }, []);

  const toggleFullscreen = () => {
    if (document.fullscreenElement) {
      void document.exitFullscreen();
    } else {
      // To'liq ekran faqat foydalanuvchi harakati bilan ochiladi; rad etilsa e'tiborsiz.
      void document.documentElement.requestFullscreen().catch(() => undefined);
    }
  };

  return (
    <div className="map-controls">
      <div className="map-controls__group">
        <button type="button" className="icon-btn" onClick={onZoomIn} aria-label="Kattalashtirish">
          +
        </button>
        <button type="button" className="icon-btn" onClick={onZoomOut} aria-label="Kichraytirish">
          −
        </button>
        <button
          type="button"
          className="icon-btn"
          onClick={onReset}
          aria-label="Boshlangʻich koʻrinish"
          title="Boshlangʻich koʻrinish"
        >
          ⌂
        </button>
        <button
          type="button"
          className="icon-btn"
          onClick={toggleFullscreen}
          aria-pressed={fullscreen}
          aria-label="Toʻliq ekran"
          title="Toʻliq ekran"
        >
          ⛶
        </button>
      </div>

      <div className="map-controls__group map-controls__group--wide">
        <button
          type="button"
          className={`chip${projection === 'naturalEarth' ? ' chip--active' : ''}`}
          onClick={() => onProjectionChange('naturalEarth')}
        >
          Tekis xarita
        </button>
        <button
          type="button"
          className={`chip${projection === 'globe' ? ' chip--active' : ''}`}
          onClick={() => onProjectionChange('globe')}
        >
          Globus
        </button>
      </div>

      <div className="map-controls__group map-controls__group--wide">
        <button
          type="button"
          className="chip"
          aria-pressed={showLabels}
          onClick={() => onLabelsChange(!showLabels)}
        >
          Nomlar
        </button>
        <button
          type="button"
          className="chip"
          aria-pressed={resolution === '50m'}
          onClick={() => onResolutionChange(resolution === '50m' ? '110m' : '50m')}
          title="Yuqori aniqlikdagi chegaralar (kattaroq fayl)"
        >
          Aniqlik: {resolution === '50m' ? 'yuqori' : 'standart'}
        </button>
      </div>
    </div>
  );
}
