/**
 * Blokli kontent muharriri.
 *
 * Oddiy `textarea` o'rniga blokli muharrir tanlangan sabab: kontent bazada
 * strukturaviy JSON sifatida saqlanadi. Bu XSS'ni konstruktiv ravishda yo'q
 * qiladi, bir xil ma'lumotni turli joyda (panel, projektor rejimi) turlicha
 * ko'rsatish imkonini beradi va sarlavha/iqtibos/jadval/xronologiya kabi
 * bloklarni aniq tiplashtiradi.
 *
 * Matn ichida yengil formatlash qo'llab-quvvatlanadi: **qalin**, *kursiv*,
 * [matn](havola).
 */

import { useState } from 'react';
import type { BlockType, ContentBlock, GalleryItem, TimelineItem } from '../../lib/types';
import { ContentBlocks } from '../ContentBlocks';

const BLOCK_LABELS: Record<BlockType, string> = {
  heading: 'Sarlavha',
  paragraph: 'Matn',
  quote: 'Iqtibos',
  list: 'Roʻyxat',
  fact: 'Muhim fakt',
  note: 'Eslatma',
  timeline: 'Xronologiya',
  table: 'Jadval',
  image: 'Rasm',
  gallery: 'Galereya',
  source: 'Manba',
  divider: 'Ajratuvchi chiziq',
};

const ORDER: BlockType[] = [
  'heading',
  'paragraph',
  'list',
  'fact',
  'quote',
  'timeline',
  'table',
  'image',
  'gallery',
  'note',
  'source',
  'divider',
];

function emptyBlock(type: BlockType): ContentBlock {
  switch (type) {
    case 'heading':
      return { type, text: '', level: 3 };
    case 'list':
      return { type, style: 'bullet', items: [''] };
    case 'fact':
      return { type, title: 'Muhim fakt', text: '' };
    case 'note':
      return { type, variant: 'info', text: '' };
    case 'timeline':
      return { type, title: '', items: [{ year: '', title: '', text: '' }] };
    case 'table':
      return { type, caption: '', headers: ['Ustun 1', 'Ustun 2'], rows: [['', '']] };
    case 'image':
      return { type, url: '', alt: '', caption: '', credit: '' };
    case 'gallery':
      return { type, items: [{ url: '', caption: '' }] };
    case 'divider':
      return { type };
    default:
      return { type, text: '' };
  }
}

interface Props {
  value: ContentBlock[];
  onChange: (blocks: ContentBlock[]) => void;
  label?: string;
}

export function BlockEditor({ value, onChange, label = 'Kontent' }: Props) {
  const [preview, setPreview] = useState(false);

  const update = (index: number, patch: Partial<ContentBlock>) => {
    onChange(value.map((block, i) => (i === index ? { ...block, ...patch } : block)));
  };

  const move = (index: number, direction: -1 | 1) => {
    const target = index + direction;
    if (target < 0 || target >= value.length) return;
    const next = [...value];
    const [item] = next.splice(index, 1);
    next.splice(target, 0, item);
    onChange(next);
  };

  const remove = (index: number) => onChange(value.filter((_, i) => i !== index));

  return (
    <section className="block-editor">
      <header className="block-editor__head">
        <h3>{label}</h3>
        <button type="button" className="btn btn--ghost" onClick={() => setPreview((v) => !v)}>
          {preview ? 'Tahrirlash' : 'Koʻrib chiqish'}
        </button>
      </header>

      {preview ? (
        <div className="block-editor__preview">
          <ContentBlocks blocks={value} emptyText="Kontent hali qoʻshilmagan." />
        </div>
      ) : (
        <>
          <div className="block-editor__list">
            {value.map((block, index) => (
              <article key={index} className="block">
                <header className="block__head">
                  <span className="block__type">{BLOCK_LABELS[block.type] ?? block.type}</span>
                  <div className="block__actions">
                    <button
                      type="button"
                      className="icon-btn"
                      onClick={() => move(index, -1)}
                      disabled={index === 0}
                      aria-label="Yuqoriga"
                    >
                      ↑
                    </button>
                    <button
                      type="button"
                      className="icon-btn"
                      onClick={() => move(index, 1)}
                      disabled={index === value.length - 1}
                      aria-label="Pastga"
                    >
                      ↓
                    </button>
                    <button
                      type="button"
                      className="icon-btn"
                      onClick={() => remove(index)}
                      aria-label="Blokni oʻchirish"
                    >
                      ✕
                    </button>
                  </div>
                </header>
                <BlockFields block={block} onChange={(patch) => update(index, patch)} />
              </article>
            ))}

            {value.length === 0 ? (
              <p className="block-editor__empty">
                Hali blok qoʻshilmagan. Quyidagi tugmalardan birini tanlang.
              </p>
            ) : null}
          </div>

          <div className="block-editor__palette">
            {ORDER.map((type) => (
              <button
                key={type}
                type="button"
                className="chip"
                onClick={() => onChange([...value, emptyBlock(type)])}
              >
                + {BLOCK_LABELS[type]}
              </button>
            ))}
          </div>
        </>
      )}
    </section>
  );
}

function BlockFields({
  block,
  onChange,
}: {
  block: ContentBlock;
  onChange: (patch: Partial<ContentBlock>) => void;
}) {
  switch (block.type) {
    case 'heading':
      return (
        <div className="block__grid">
          <input
            className="input"
            value={block.text ?? ''}
            placeholder="Sarlavha matni"
            onChange={(event) => onChange({ text: event.target.value })}
          />
          <select
            className="input input--narrow"
            value={String(block.level ?? 3)}
            onChange={(event) => onChange({ level: Number(event.target.value) })}
          >
            <option value="2">Katta</option>
            <option value="3">Oʻrta</option>
            <option value="4">Kichik</option>
          </select>
        </div>
      );

    case 'paragraph':
    case 'fact':
    case 'note':
    case 'quote':
    case 'source':
      return (
        <>
          {block.type === 'fact' ? (
            <input
              className="input"
              value={block.title ?? ''}
              placeholder="Sarlavha (masalan: Muhim fakt)"
              onChange={(event) => onChange({ title: event.target.value })}
            />
          ) : null}
          {block.type === 'note' ? (
            <select
              className="input input--narrow"
              value={block.variant ?? 'info'}
              onChange={(event) =>
                onChange({ variant: event.target.value as ContentBlock['variant'] })
              }
            >
              <option value="info">Maʼlumot</option>
              <option value="warning">Ogohlantirish</option>
              <option value="success">Muhim</option>
            </select>
          ) : null}
          <textarea
            className="input input--area"
            rows={block.type === 'paragraph' ? 4 : 3}
            value={block.text ?? ''}
            placeholder="Matn. **qalin**, *kursiv*, [havola](https://...)"
            onChange={(event) => onChange({ text: event.target.value })}
          />
          {block.type === 'quote' ? (
            <input
              className="input"
              value={block.attribution ?? ''}
              placeholder="Muallif yoki manba"
              onChange={(event) => onChange({ attribution: event.target.value })}
            />
          ) : null}
          {block.type === 'source' ? (
            <input
              className="input"
              value={block.url ?? ''}
              placeholder="https://havola (ixtiyoriy)"
              onChange={(event) => onChange({ url: event.target.value })}
            />
          ) : null}
        </>
      );

    case 'list': {
      const items = (block.items as string[] | undefined) ?? [];
      return (
        <>
          <select
            className="input input--narrow"
            value={block.style ?? 'bullet'}
            onChange={(event) => onChange({ style: event.target.value as 'bullet' | 'number' })}
          >
            <option value="bullet">Belgili roʻyxat</option>
            <option value="number">Raqamli roʻyxat</option>
          </select>
          {items.map((item, index) => (
            <div key={index} className="block__row">
              <input
                className="input"
                value={item}
                placeholder={`${index + 1}-band`}
                onChange={(event) => {
                  const next = [...items];
                  next[index] = event.target.value;
                  onChange({ items: next });
                }}
              />
              <button
                type="button"
                className="icon-btn"
                onClick={() => onChange({ items: items.filter((_, i) => i !== index) })}
                aria-label="Bandni oʻchirish"
              >
                ✕
              </button>
            </div>
          ))}
          <button type="button" className="btn btn--ghost" onClick={() => onChange({ items: [...items, ''] })}>
            + Band qoʻshish
          </button>
        </>
      );
    }

    case 'timeline': {
      const items = (block.items as TimelineItem[] | undefined) ?? [];
      return (
        <>
          <input
            className="input"
            value={block.title ?? ''}
            placeholder="Xronologiya sarlavhasi"
            onChange={(event) => onChange({ title: event.target.value })}
          />
          {items.map((item, index) => (
            <div key={index} className="block__timeline-row">
              <input
                className="input input--narrow"
                value={item.year}
                placeholder="Yil"
                onChange={(event) => {
                  const next = [...items];
                  next[index] = { ...item, year: event.target.value };
                  onChange({ items: next });
                }}
              />
              <input
                className="input"
                value={item.title}
                placeholder="Voqea nomi"
                onChange={(event) => {
                  const next = [...items];
                  next[index] = { ...item, title: event.target.value };
                  onChange({ items: next });
                }}
              />
              <input
                className="input"
                value={item.text}
                placeholder="Izoh"
                onChange={(event) => {
                  const next = [...items];
                  next[index] = { ...item, text: event.target.value };
                  onChange({ items: next });
                }}
              />
              <button
                type="button"
                className="icon-btn"
                onClick={() => onChange({ items: items.filter((_, i) => i !== index) })}
                aria-label="Qatorni oʻchirish"
              >
                ✕
              </button>
            </div>
          ))}
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => onChange({ items: [...items, { year: '', title: '', text: '' }] })}
          >
            + Qator qoʻshish
          </button>
        </>
      );
    }

    case 'table': {
      const headers = block.headers ?? [];
      const rows = block.rows ?? [];
      const setCell = (rowIndex: number, cellIndex: number, cellValue: string) => {
        const next = rows.map((row) => [...row]);
        next[rowIndex][cellIndex] = cellValue;
        onChange({ rows: next });
      };
      return (
        <>
          <input
            className="input"
            value={block.caption ?? ''}
            placeholder="Jadval izohi"
            onChange={(event) => onChange({ caption: event.target.value })}
          />
          <div className="block__row">
            {headers.map((header, index) => (
              <input
                key={index}
                className="input"
                value={header}
                placeholder={`Ustun ${index + 1}`}
                onChange={(event) => {
                  const next = [...headers];
                  next[index] = event.target.value;
                  onChange({ headers: next });
                }}
              />
            ))}
            <button
              type="button"
              className="icon-btn"
              onClick={() =>
                onChange({
                  headers: [...headers, `Ustun ${headers.length + 1}`],
                  rows: rows.map((row) => [...row, '']),
                })
              }
              aria-label="Ustun qoʻshish"
            >
              +
            </button>
          </div>
          {rows.map((row, rowIndex) => (
            <div key={rowIndex} className="block__row">
              {row.map((cell, cellIndex) => (
                <input
                  key={cellIndex}
                  className="input"
                  value={cell}
                  onChange={(event) => setCell(rowIndex, cellIndex, event.target.value)}
                />
              ))}
              <button
                type="button"
                className="icon-btn"
                onClick={() => onChange({ rows: rows.filter((_, i) => i !== rowIndex) })}
                aria-label="Qatorni oʻchirish"
              >
                ✕
              </button>
            </div>
          ))}
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => onChange({ rows: [...rows, headers.map(() => '')] })}
          >
            + Qator qoʻshish
          </button>
        </>
      );
    }

    case 'image':
      return (
        <div className="block__grid">
          <input
            className="input"
            value={block.url ?? ''}
            placeholder="/media/rasm.jpg yoki https://..."
            onChange={(event) => onChange({ url: event.target.value })}
          />
          <input
            className="input"
            value={block.caption ?? ''}
            placeholder="Izoh"
            onChange={(event) => onChange({ caption: event.target.value })}
          />
          <input
            className="input"
            value={block.alt ?? ''}
            placeholder="Alternativ matn (skrinriderlar uchun)"
            onChange={(event) => onChange({ alt: event.target.value })}
          />
          <input
            className="input"
            value={block.credit ?? ''}
            placeholder="Muallif / manba"
            onChange={(event) => onChange({ credit: event.target.value })}
          />
        </div>
      );

    case 'gallery': {
      const items = (block.items as GalleryItem[] | undefined) ?? [];
      return (
        <>
          {items.map((item, index) => (
            <div key={index} className="block__row">
              <input
                className="input"
                value={item.url}
                placeholder="Rasm havolasi"
                onChange={(event) => {
                  const next = [...items];
                  next[index] = { ...item, url: event.target.value };
                  onChange({ items: next });
                }}
              />
              <input
                className="input"
                value={item.caption ?? ''}
                placeholder="Izoh"
                onChange={(event) => {
                  const next = [...items];
                  next[index] = { ...item, caption: event.target.value };
                  onChange({ items: next });
                }}
              />
              <button
                type="button"
                className="icon-btn"
                onClick={() => onChange({ items: items.filter((_, i) => i !== index) })}
                aria-label="Rasmni oʻchirish"
              >
                ✕
              </button>
            </div>
          ))}
          <button
            type="button"
            className="btn btn--ghost"
            onClick={() => onChange({ items: [...items, { url: '', caption: '' }] })}
          >
            + Rasm qoʻshish
          </button>
        </>
      );
    }

    case 'divider':
      return <p className="block__note">Bo'limlarni ajratuvchi chiziq.</p>;

    default:
      return null;
  }
}
