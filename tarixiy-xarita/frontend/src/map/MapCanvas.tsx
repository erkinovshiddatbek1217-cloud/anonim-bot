/**
 * Interaktiv xarita komponenti.
 *
 * Kamera holati React state'da emas, `useRef` da saqlanadi va `requestAnimationFrame`
 * halqasida chiziladi: aks holda har bir sichqoncha harakati butun daraxtni qayta
 * render qilgan bo'lardi. React'ga faqat foydalanuvchi uchun ahamiyatli o'zgarishlar
 * (hover, tanlov) uzatiladi.
 */

import { geoContains } from 'd3-geo';
import type { GeoProjection } from 'd3-geo';
import { useCallback, useEffect, useImperativeHandle, useRef, useState, forwardRef } from 'react';
import { boundsContain, type Atlas, type MapFeature } from './atlas';
import {
  DEFAULT_CAMERA,
  clampZoom,
  cameraForFeature,
  createPathBuilder,
  createProjection,
  easeInOut,
  lerpCamera,
  screenToGeo,
  type Camera,
  type ProjectionKind,
} from './camera';
import { renderMap, type MapPalette } from './render';

export interface MapController {
  zoomBy(factor: number): void;
  reset(): void;
  flyTo(key: string): void;
}

interface HoverState {
  key: string;
  name: string;
  x: number;
  y: number;
}

interface MapCanvasProps {
  atlas: Atlas;
  projection: ProjectionKind;
  labels: Map<string, string>;
  contentKeys: Set<string>;
  highlightKeys: Set<string> | null;
  selectedKey: string | null;
  showLabels: boolean;
  labelScale: number;
  /** Mavzu almashganda palitrani qayta o'qish uchun. */
  themeKey: string;
  onSelect: (key: string | null, feature: MapFeature | null) => void;
}

function readPalette(element: HTMLElement): MapPalette {
  const styles = getComputedStyle(element);
  const read = (name: string, fallback: string) => styles.getPropertyValue(name).trim() || fallback;
  return {
    ocean1: read('--map-ocean-1', '#060a11'),
    ocean2: read('--map-ocean-2', '#0d1726'),
    land: read('--map-land', '#22304a'),
    landEmpty: read('--map-land-empty', '#1a2334'),
    border: read('--map-border', 'rgba(150,180,225,0.35)'),
    hover: read('--map-hover', '#33456a'),
    selected: read('--map-selected', '#e0b04a'),
    selectedBorder: read('--map-selected-border', '#ffe6a6'),
    graticule: read('--map-graticule', 'rgba(140,175,225,0.08)'),
    glow: read('--map-glow', 'rgba(120,170,255,0.28)'),
    label: read('--text', '#e9eef8'),
    labelHalo: read('--map-ocean-1', '#060a11'),
  };
}

export const MapCanvas = forwardRef<MapController, MapCanvasProps>(function MapCanvas(
  {
    atlas,
    projection: kind,
    labels,
    contentKeys,
    highlightKeys,
    selectedKey,
    showLabels,
    labelScale,
    themeKey,
    onSelect,
  },
  ref,
) {
  const containerRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const cameraRef = useRef<Camera>({ ...DEFAULT_CAMERA });
  const projectionRef = useRef<GeoProjection | null>(null);
  const sizeRef = useRef({ width: 0, height: 0 });
  const paletteRef = useRef<MapPalette | null>(null);
  const paletteDirtyRef = useRef(true);
  const dirtyRef = useRef(true);
  const animationRef = useRef<{ from: Camera; to: Camera; start: number; duration: number } | null>(
    null,
  );
  const hoveredKeyRef = useRef<string | null>(null);
  const dragRef = useRef<{ id: number; x: number; y: number; moved: boolean } | null>(null);
  /**
   * Kamera qaysi hududga qaratilgani. Panel ochilganda kanvas kengligi
   * o'zgaradi va proyeksiya masshtabi ham o'zgaradi — shu sababli o'lcham
   * o'zgargach kadr shu hudud bo'yicha qayta hisoblanishi kerak.
   */
  const focusKeyRef = useRef<string | null>(null);
  const kindRef = useRef(kind);
  const atlasRef = useRef(atlas);

  const [hover, setHover] = useState<HoverState | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  kindRef.current = kind;
  atlasRef.current = atlas;

  const invalidate = useCallback(() => {
    dirtyRef.current = true;
  }, []);

  /** Ekran nuqtasi ostidagi hududni topadi. */
  const featureAt = useCallback(
    (x: number, y: number): MapFeature | null => {
      const projection = projectionRef.current;
      if (!projection) return null;
      const geo = screenToGeo(projection, x, y);
      if (!geo) return null;
      const [lon, lat] = geo;
      // Kichik hududlar ro'yxat oxirida turadi — teskari tartibda tekshiramiz,
      // shunda ular katta qo'shnilari ostida "yo'qolmaydi".
      for (let index = atlas.features.length - 1; index >= 0; index -= 1) {
        const item = atlas.features[index];
        if (!boundsContain(item, lon, lat)) continue;
        if (geoContains(item.feature, [lon, lat])) return item;
      }
      return null;
    },
    [atlas],
  );

  const animateTo = useCallback((target: Camera, duration = 620) => {
    animationRef.current = {
      from: { ...cameraRef.current },
      to: target,
      start: performance.now(),
      duration,
    };
    dirtyRef.current = true;
  }, []);

  useImperativeHandle(
    ref,
    () => ({
      zoomBy(factor: number) {
        focusKeyRef.current = null;
        animateTo({ ...cameraRef.current, zoom: clampZoom(cameraRef.current.zoom * factor) }, 280);
      },
      reset() {
        focusKeyRef.current = null;
        animateTo({ ...DEFAULT_CAMERA });
      },
      flyTo(key: string) {
        focusKeyRef.current = key;
        const item = atlas.byKey.get(key);
        const { width, height } = sizeRef.current;
        if (!item || !width) return;
        animateTo(cameraForFeature(kind, width, height, item, cameraRef.current));
      },
    }),
    [animateTo, atlas, kind],
  );

  // O'lcham o'zgarishi — canvas devicePixelRatio bilan qayta o'lchanadi.
  useEffect(() => {
    const container = containerRef.current;
    const canvas = canvasRef.current;
    if (!container || !canvas) return;

    const resize = () => {
      const rect = container.getBoundingClientRect();
      const ratio = Math.min(window.devicePixelRatio || 1, 2);
      sizeRef.current = { width: rect.width, height: rect.height };
      canvas.width = Math.max(1, Math.round(rect.width * ratio));
      canvas.height = Math.max(1, Math.round(rect.height * ratio));
      canvas.style.width = `${rect.width}px`;
      canvas.style.height = `${rect.height}px`;
      const ctx = canvas.getContext('2d');
      ctx?.setTransform(ratio, 0, 0, ratio, 0, 0);

      // Panel ochilishi/yopilishi kanvas kengligini o'zgartiradi. Proyeksiya
      // masshtabi kenglikka bog'liq bo'lgani uchun tanlangan hudud markazi
      // siljib qolmasligi uchun kamerani qayta hisoblaymiz.
      const focusKey = focusKeyRef.current;
      if (focusKey) {
        const item = atlasRef.current.byKey.get(focusKey);
        if (item) {
          const target = cameraForFeature(
            kindRef.current,
            rect.width,
            rect.height,
            item,
            cameraRef.current,
          );
          const animation = animationRef.current;
          if (animation) animation.to = target;
          else cameraRef.current = target;
        }
      }

      dirtyRef.current = true;
    };

    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(container);
    return () => observer.disconnect();
  }, []);

  // Palitra mavzuga bog'liq. Uni shu yerda o'qib bo'lmaydi: React effektlari
  // "farzanddan ota-onaga" tartibida ishlaydi, ya'ni bu effekt `data-theme`
  // atributini o'rnatuvchi yuqoridagi effektdan OLDIN bajariladi va eski
  // ranglarni o'qib qolardi. Shuning uchun faqat "yangilash kerak" belgisini
  // qo'yamiz — haqiqiy o'qish `requestAnimationFrame` ichida, uslublar
  // qo'llanilgandan keyin sodir bo'ladi.
  useEffect(() => {
    paletteDirtyRef.current = true;
    dirtyRef.current = true;
  }, [themeKey]);

  useEffect(invalidate, [
    invalidate,
    atlas,
    kind,
    labels,
    contentKeys,
    highlightKeys,
    selectedKey,
    showLabels,
    labelScale,
  ]);

  // Proyeksiya almashganda kamerani qayta moslash.
  //
  // Tekis xaritadagi siljish (offset) globusda maʼnosiz, aylanish esa tekis
  // xaritada. Shu sababli rejim almashganda kamera yo tanlangan hududga, yo
  // boshlangʻich holatga keltiriladi — aks holda foydalanuvchi globusning
  // ichida "adashib" qoladi.
  const previousKindRef = useRef(kind);
  useEffect(() => {
    if (previousKindRef.current === kind) return;
    previousKindRef.current = kind;
    const { width, height } = sizeRef.current;
    const item = selectedKey ? atlas.byKey.get(selectedKey) : undefined;
    if (item && width) {
      animateTo(cameraForFeature(kind, width, height, item, DEFAULT_CAMERA), 420);
    } else {
      animateTo({ ...DEFAULT_CAMERA }, 420);
    }
  }, [kind, selectedKey, atlas, animateTo]);

  // Tanlangan hududga kamerani olib borish.
  useEffect(() => {
    focusKeyRef.current = selectedKey;
    if (!selectedKey) return;
    const item = atlas.byKey.get(selectedKey);
    const { width, height } = sizeRef.current;
    if (!item || !width) return;
    animateTo(cameraForFeature(kind, width, height, item, cameraRef.current));
  }, [selectedKey, atlas, kind, animateTo]);

  // Asosiy render halqasi.
  useEffect(() => {
    let frame = 0;
    const draw = () => {
      frame = requestAnimationFrame(draw);
      const canvas = canvasRef.current;
      const ctx = canvas?.getContext('2d');
      const { width, height } = sizeRef.current;
      if (!ctx || !width || !height) return;

      const animation = animationRef.current;
      if (animation) {
        const progress = Math.min(1, (performance.now() - animation.start) / animation.duration);
        cameraRef.current = lerpCamera(animation.from, animation.to, easeInOut(progress));
        if (progress >= 1) animationRef.current = null;
        dirtyRef.current = true;
      }

      if (!dirtyRef.current) return;
      dirtyRef.current = false;

      const projection = createProjection(kind, width, height, cameraRef.current);
      projectionRef.current = projection;

      if (paletteDirtyRef.current || !paletteRef.current) {
        paletteRef.current = readPalette(document.body);
        paletteDirtyRef.current = false;
      }
      const palette = paletteRef.current;

      renderMap(ctx, {
        path: createPathBuilder(projection, ctx),
        width,
        height,
        kind,
        features: atlas.features,
        palette,
        contentKeys,
        highlightKeys,
        hoveredKey: hoveredKeyRef.current,
        selectedKey,
        zoom: cameraRef.current.zoom,
        showLabels,
        labelScale,
        labels,
      });
    };

    frame = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(frame);
  }, [atlas, kind, contentKeys, highlightKeys, selectedKey, showLabels, labelScale, labels]);

  const updateHover = useCallback(
    (x: number, y: number) => {
      const item = featureAt(x, y);
      const key = item?.key ?? null;
      if (key !== hoveredKeyRef.current) {
        hoveredKeyRef.current = key;
        dirtyRef.current = true;
      }
      if (item) {
        setHover({ key: item.key, name: labels.get(item.key) ?? item.nameEn, x, y });
      } else {
        setHover(null);
      }
    },
    [featureAt, labels],
  );

  const handlePointerDown = (event: React.PointerEvent<HTMLCanvasElement>) => {
    if (event.button !== 0) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    dragRef.current = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: false };
    animationRef.current = null;
  };

  const handlePointerMove = (event: React.PointerEvent<HTMLCanvasElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    const drag = dragRef.current;

    if (drag && drag.id === event.pointerId) {
      const dx = event.clientX - drag.x;
      const dy = event.clientY - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) > 3) {
        drag.moved = true;
        focusKeyRef.current = null;
        setIsDragging(true);
        setHover(null);
      }
      if (drag.moved) {
        const camera = cameraRef.current;
        if (kind === 'globe') {
          const scale = projectionRef.current?.scale() ?? 300;
          const sensitivity = 57.3 / scale;
          cameraRef.current = {
            ...camera,
            rotateLambda: camera.rotateLambda + dx * sensitivity,
            rotatePhi: Math.max(-89, Math.min(89, camera.rotatePhi - dy * sensitivity)),
          };
        } else {
          cameraRef.current = {
            ...camera,
            offsetX: camera.offsetX + dx,
            offsetY: camera.offsetY + dy,
          };
        }
        drag.x = event.clientX;
        drag.y = event.clientY;
        dirtyRef.current = true;
      }
      return;
    }

    updateHover(event.clientX - rect.left, event.clientY - rect.top);
  };

  const endDrag = (event: React.PointerEvent<HTMLCanvasElement>) => {
    const drag = dragRef.current;
    dragRef.current = null;
    setIsDragging(false);
    if (event.currentTarget.hasPointerCapture(event.pointerId)) {
      event.currentTarget.releasePointerCapture(event.pointerId);
    }
    return drag;
  };

  const handlePointerUp = (event: React.PointerEvent<HTMLCanvasElement>) => {
    const drag = endDrag(event);
    if (!drag || drag.moved) return;
    const rect = event.currentTarget.getBoundingClientRect();
    const item = featureAt(event.clientX - rect.left, event.clientY - rect.top);
    onSelect(item?.key ?? null, item);
  };

  const handleDoubleClick = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    const item = featureAt(event.clientX - rect.left, event.clientY - rect.top);
    const { width, height } = sizeRef.current;
    if (item) {
      focusKeyRef.current = item.key;
      animateTo(cameraForFeature(kind, width, height, item, cameraRef.current));
    } else {
      animateTo({ ...cameraRef.current, zoom: clampZoom(cameraRef.current.zoom * 1.6) }, 320);
    }
  };

  // Wheel — kursor ostidagi nuqtani joyida ushlab turgan holda masshtablash.
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const onWheel = (event: WheelEvent) => {
      event.preventDefault();
      const rect = canvas.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;
      const camera = cameraRef.current;
      const nextZoom = clampZoom(camera.zoom * Math.exp(-event.deltaY * 0.0016));
      if (nextZoom === camera.zoom) return;

      focusKeyRef.current = null;
      animationRef.current = null;
      const { width, height } = sizeRef.current;

      if (kind === 'globe') {
        cameraRef.current = { ...camera, zoom: nextZoom };
      } else {
        const before = projectionRef.current ?? createProjection(kind, width, height, camera);
        const geo = screenToGeo(before, x, y);
        const candidate = { ...camera, zoom: nextZoom };
        if (geo) {
          const after = createProjection(kind, width, height, candidate);
          const point = after(geo);
          if (point) {
            candidate.offsetX += x - point[0];
            candidate.offsetY += y - point[1];
          }
        }
        cameraRef.current = candidate;
      }
      dirtyRef.current = true;
    };

    canvas.addEventListener('wheel', onWheel, { passive: false });
    return () => canvas.removeEventListener('wheel', onWheel);
  }, [kind]);

  // Klaviatura bilan boshqarish.
  const handleKeyDown = (event: React.KeyboardEvent<HTMLCanvasElement>) => {
    const camera = cameraRef.current;
    const step = 40;
    const rotateStep = 6;
    let next: Camera | null = null;

    switch (event.key) {
      case 'ArrowLeft':
      case 'ArrowRight':
      case 'ArrowUp':
      case 'ArrowDown': {
        const dx = event.key === 'ArrowLeft' ? step : event.key === 'ArrowRight' ? -step : 0;
        const dy = event.key === 'ArrowUp' ? step : event.key === 'ArrowDown' ? -step : 0;
        next =
          kind === 'globe'
            ? {
                ...camera,
                rotateLambda: camera.rotateLambda + (dx / step) * rotateStep,
                rotatePhi: Math.max(
                  -89,
                  Math.min(89, camera.rotatePhi - (dy / step) * rotateStep),
                ),
              }
            : { ...camera, offsetX: camera.offsetX + dx, offsetY: camera.offsetY + dy };
        break;
      }
      case '+':
      case '=':
        next = { ...camera, zoom: clampZoom(camera.zoom * 1.35) };
        break;
      case '-':
      case '_':
        next = { ...camera, zoom: clampZoom(camera.zoom / 1.35) };
        break;
      case '0':
        next = { ...DEFAULT_CAMERA };
        break;
      default:
        return;
    }

    event.preventDefault();
    animateTo(next, 220);
  };

  return (
    <div className="map" ref={containerRef}>
      <canvas
        ref={canvasRef}
        className={`map__canvas${isDragging ? ' map__canvas--dragging' : ''}`}
        tabIndex={0}
        role="application"
        aria-label="Interaktiv dunyo xaritasi. Hududni tanlash uchun ustiga bosing. Strelkalar bilan suring, + va - bilan masshtabni o'zgartiring."
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerCancel={endDrag}
        onPointerLeave={() => {
          if (hoveredKeyRef.current) {
            hoveredKeyRef.current = null;
            dirtyRef.current = true;
          }
          setHover(null);
        }}
        onDoubleClick={handleDoubleClick}
        onKeyDown={handleKeyDown}
      />

      {hover && !isDragging ? (
        <div
          className="map__tooltip"
          style={{ transform: `translate3d(${hover.x}px, ${hover.y}px, 0)` }}
          aria-hidden="true"
        >
          <span className="map__tooltip-name">{hover.name}</span>
          {contentKeys.has(hover.key) ? <span className="map__tooltip-dot" /> : null}
        </div>
      ) : null}

      {/* Skrinrider va klaviatura foydalanuvchilari uchun muqobil ro'yxat. */}
      <ul className="visually-hidden">
        {atlas.features.map((item) => (
          <li key={item.key}>
            <button type="button" onClick={() => onSelect(item.key, item)}>
              {labels.get(item.key) ?? item.nameEn}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
});
