import type { ThemeId } from '../types';

export interface SlideTheme {
  id: ThemeId;
  name: string;
  preview: [string, string];
  headerBg: string;
  headerText: string;
  background: string;
  bodyText: string;
  accent: string;
  slideNumberColor: string;
}

export const THEMES: SlideTheme[] = [
  {
    id: 'corporate',
    name: 'Corporate',
    preview: ['#172554', '#38bdf8'],
    headerBg: '172554',
    headerText: 'f8fafc',
    background: 'f8fafc',
    bodyText: '334155',
    accent: '2563eb',
    slideNumberColor: '64748b',
  },
  {
    id: 'dark',
    name: 'Dark',
    preview: ['#0f172a', '#818cf8'],
    headerBg: '0f172a',
    headerText: 'f8fafc',
    background: '1e293b',
    bodyText: 'e2e8f0',
    accent: '818cf8',
    slideNumberColor: '94a3b8',
  },
  {
    id: 'emerald',
    name: 'Emerald',
    preview: ['#064e3b', '#34d399'],
    headerBg: '064e3b',
    headerText: 'ecfdf5',
    background: 'f0fdf4',
    bodyText: '14532d',
    accent: '059669',
    slideNumberColor: '4b7a63',
  },
  {
    id: 'minimal',
    name: 'Minimal',
    preview: ['#ffffff', '#475569'],
    headerBg: 'ffffff',
    headerText: '0f172a',
    background: 'ffffff',
    bodyText: '334155',
    accent: '475569',
    slideNumberColor: '94a3b8',
  },
];

export function getTheme(id: ThemeId) {
  return THEMES.find((theme) => theme.id === id) ?? THEMES[0];
}