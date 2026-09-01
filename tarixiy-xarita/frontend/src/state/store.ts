/**
 * Global UI holati (zustand).
 *
 * Faqat interfeys holati saqlanadi — server ma'lumotlari komponentlarda
 * so'raladi. Mavzu, rejim va xarita sozlamalari `localStorage` da eslab qolinadi,
 * shunda o'qituvchi darsdan darsga qayta sozlashi shart emas.
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ProjectionKind } from '../map/camera';
import type { MapResolution } from '../map/atlas';

export type Theme = 'dark' | 'light';
/** `student` — minimal o'quv interfeysi, `projector` — dars/ekran rejimi. */
export type ViewMode = 'student' | 'projector';

interface UiState {
  theme: Theme;
  mode: ViewMode;
  projection: ProjectionKind;
  resolution: MapResolution;
  showLabels: boolean;
  /** Qit'a bo'yicha filtr; `null` — barcha davlatlar. */
  continent: string | null;
  /** Vaqt slayderi holati (tarixiy xarita rejimi arxitekturasi). */
  timelineYear: number;
  timelineActive: boolean;

  setTheme: (theme: Theme) => void;
  toggleTheme: () => void;
  setMode: (mode: ViewMode) => void;
  toggleMode: () => void;
  setProjection: (projection: ProjectionKind) => void;
  setResolution: (resolution: MapResolution) => void;
  setShowLabels: (value: boolean) => void;
  setContinent: (continent: string | null) => void;
  setTimelineYear: (year: number) => void;
  setTimelineActive: (active: boolean) => void;
}

export const useUiStore = create<UiState>()(
  persist(
    (set) => ({
      theme: 'dark',
      mode: 'student',
      projection: 'naturalEarth',
      resolution: '110m',
      showLabels: true,
      continent: null,
      timelineYear: 2026,
      timelineActive: false,

      setTheme: (theme) => set({ theme }),
      toggleTheme: () => set((state) => ({ theme: state.theme === 'dark' ? 'light' : 'dark' })),
      setMode: (mode) => set({ mode }),
      toggleMode: () =>
        set((state) => ({ mode: state.mode === 'projector' ? 'student' : 'projector' })),
      setProjection: (projection) => set({ projection }),
      setResolution: (resolution) => set({ resolution }),
      setShowLabels: (showLabels) => set({ showLabels }),
      setContinent: (continent) => set({ continent }),
      setTimelineYear: (timelineYear) => set({ timelineYear }),
      setTimelineActive: (timelineActive) => set({ timelineActive }),
    }),
    { name: 'tarixiy-xarita.ui' },
  ),
);
