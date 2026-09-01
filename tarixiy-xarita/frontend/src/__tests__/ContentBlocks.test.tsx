/** Kontent bloklarining ko'rinishi. */

import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ContentBlocks } from '../components/ContentBlocks';
import type { ContentBlock } from '../lib/types';

describe('ContentBlocks', () => {
  it('sarlavha, matn va muhim fakt bloklarini chizadi', () => {
    const blocks: ContentBlock[] = [
      { type: 'heading', text: 'Umumiy maʼlumot', level: 2 },
      { type: 'paragraph', text: 'Oʻzbekiston — Markaziy Osiyodagi davlat.' },
      { type: 'fact', title: 'Muhim fakt', text: 'Amir Temur 1370-yilda hokimiyatni qoʻlga olgan.' },
    ];
    render(<ContentBlocks blocks={blocks} />);
    expect(screen.getByRole('heading', { name: 'Umumiy maʼlumot' })).toBeTruthy();
    expect(screen.getByText(/Markaziy Osiyodagi davlat/)).toBeTruthy();
    expect(screen.getByText('Muhim fakt')).toBeTruthy();
  });

  it('jadval va xronologiyani chizadi', () => {
    const blocks: ContentBlock[] = [
      {
        type: 'table',
        caption: 'Inshootlar',
        headers: ['Inshoot', 'Shahar'],
        rows: [['Oqsaroy', 'Shahrisabz']],
      },
      {
        type: 'timeline',
        title: 'Bosqichlar',
        items: [{ year: '1370', title: 'Amir Temur davlati', text: 'Samarqand poytaxt.' }],
      },
    ];
    const { container } = render(<ContentBlocks blocks={blocks} />);
    expect(screen.getByText('Oqsaroy')).toBeTruthy();
    expect(screen.getByText('1370')).toBeTruthy();
    expect(container.querySelectorAll('table').length).toBe(1);
  });

  it('noma’lum blok turini e’tiborsiz qoldiradi', () => {
    const blocks = [{ type: 'iframe', text: 'zararli' }] as unknown as ContentBlock[];
    const { container } = render(<ContentBlocks blocks={blocks} />);
    expect(container.textContent).toBe('');
  });

  it('bo‘sh kontentda tushunarli xabar ko‘rsatadi', () => {
    render(<ContentBlocks blocks={[]} emptyText="Maʼlumot hali kiritilmagan." />);
    expect(screen.getByText('Maʼlumot hali kiritilmagan.')).toBeTruthy();
  });

  it('bo‘sh kontent va xabarsiz holatda hech nima chizmaydi', () => {
    const { container } = render(<ContentBlocks blocks={null} />);
    expect(container.innerHTML).toBe('');
  });
});
