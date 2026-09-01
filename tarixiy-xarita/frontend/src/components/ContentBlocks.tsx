/**
 * Strukturaviy kontent bloklarini chiroyli ko'rinishga aylantiradi.
 *
 * Har bir blok turi — alohida vizual komponent: sarlavha, xatboshi, iqtibos,
 * "muhim fakt" kartasi, xronologiya, jadval, rasm va galereya.
 */

import { useState } from 'react';
import type { ContentBlock, GalleryItem, TimelineItem } from '../lib/types';
import { renderInline } from '../lib/inline';
import { Lightbox } from './Lightbox';

interface Props {
  blocks: ContentBlock[] | undefined | null;
  /** Kontent bo'sh bo'lganda ko'rsatiladigan matn; berilmasa hech nima chiqmaydi. */
  emptyText?: string;
}

function isTimelineItems(items: unknown): items is TimelineItem[] {
  return Array.isArray(items) && items.every((item) => typeof item === 'object' && item !== null);
}

function isGalleryItems(items: unknown): items is GalleryItem[] {
  return (
    Array.isArray(items) &&
    items.every((item) => typeof item === 'object' && item !== null && 'url' in item)
  );
}

export function ContentBlocks({ blocks, emptyText }: Props) {
  const [preview, setPreview] = useState<{ url: string; caption?: string } | null>(null);

  if (!blocks || blocks.length === 0) {
    return emptyText ? <p className="content__empty">{emptyText}</p> : null;
  }

  return (
    <div className="content">
      {blocks.map((block, index) => {
        const key = `${block.type}-${index}`;

        switch (block.type) {
          case 'heading': {
            const level = Math.min(Math.max(block.level ?? 2, 2), 4);
            const Tag = (['h2', 'h3', 'h4'] as const)[level - 2];
            return (
              <Tag key={key} className={`content__heading content__heading--${level}`}>
                {renderInline(block.text)}
              </Tag>
            );
          }

          case 'paragraph':
            return (
              <p key={key} className="content__paragraph">
                {renderInline(block.text)}
              </p>
            );

          case 'quote':
            return (
              <blockquote key={key} className="content__quote">
                <p>{renderInline(block.text)}</p>
                {block.attribution ? <cite>{block.attribution}</cite> : null}
              </blockquote>
            );

          case 'list': {
            const items = Array.isArray(block.items) ? (block.items as string[]) : [];
            const ListTag = block.style === 'number' ? 'ol' : 'ul';
            return (
              <ListTag key={key} className="content__list">
                {items.map((item, itemIndex) => (
                  <li key={`${key}-${itemIndex}`}>{renderInline(String(item))}</li>
                ))}
              </ListTag>
            );
          }

          case 'fact':
            return (
              <aside key={key} className="content__fact">
                <span className="content__fact-label">{block.title || 'Muhim fakt'}</span>
                <p>{renderInline(block.text)}</p>
              </aside>
            );

          case 'note':
            return (
              <aside key={key} className={`content__note content__note--${block.variant ?? 'info'}`}>
                <p>{renderInline(block.text)}</p>
              </aside>
            );

          case 'timeline': {
            const items = isTimelineItems(block.items) ? block.items : [];
            return (
              <section key={key} className="content__timeline">
                {block.title ? <h4 className="content__timeline-title">{block.title}</h4> : null}
                <ol>
                  {items.map((item, itemIndex) => (
                    <li key={`${key}-${itemIndex}`}>
                      <span className="content__timeline-year">{item.year}</span>
                      <div>
                        {item.title ? <strong>{item.title}</strong> : null}
                        {item.text ? <p>{renderInline(item.text)}</p> : null}
                      </div>
                    </li>
                  ))}
                </ol>
              </section>
            );
          }

          case 'table': {
            const headers = block.headers ?? [];
            const rows = block.rows ?? [];
            return (
              <figure key={key} className="content__table-wrap">
                <div className="content__table-scroll">
                  <table className="content__table">
                    {headers.length > 0 ? (
                      <thead>
                        <tr>
                          {headers.map((header, headerIndex) => (
                            <th key={`${key}-h-${headerIndex}`}>{header}</th>
                          ))}
                        </tr>
                      </thead>
                    ) : null}
                    <tbody>
                      {rows.map((row, rowIndex) => (
                        <tr key={`${key}-r-${rowIndex}`}>
                          {row.map((cell, cellIndex) => (
                            <td key={`${key}-c-${rowIndex}-${cellIndex}`}>{renderInline(cell)}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {block.caption ? <figcaption>{block.caption}</figcaption> : null}
              </figure>
            );
          }

          case 'image':
            return (
              <figure key={key} className="content__figure">
                <button
                  type="button"
                  className="content__figure-button"
                  onClick={() => setPreview({ url: block.url ?? '', caption: block.caption })}
                  aria-label={`${block.alt || block.caption || 'Rasm'} — kattalashtirish`}
                >
                  <img src={block.url} alt={block.alt || block.caption || ''} loading="lazy" />
                </button>
                {block.caption || block.credit ? (
                  <figcaption>
                    {block.caption}
                    {block.credit ? <span className="content__credit">{block.credit}</span> : null}
                  </figcaption>
                ) : null}
              </figure>
            );

          case 'gallery': {
            const items = isGalleryItems(block.items) ? block.items : [];
            return (
              <div key={key} className="content__gallery">
                {items.map((item, itemIndex) => (
                  <button
                    key={`${key}-${itemIndex}`}
                    type="button"
                    className="content__gallery-item"
                    onClick={() => setPreview({ url: item.url, caption: item.caption })}
                    aria-label={`${item.caption || 'Rasm'} — kattalashtirish`}
                  >
                    <img src={item.url} alt={item.caption ?? ''} loading="lazy" />
                    {item.caption ? <span>{item.caption}</span> : null}
                  </button>
                ))}
              </div>
            );
          }

          case 'source':
            return (
              <p key={key} className="content__source">
                <span className="content__source-label">Manba</span>
                {block.url ? (
                  <a href={block.url} target="_blank" rel="noreferrer noopener">
                    {block.text}
                  </a>
                ) : (
                  block.text
                )}
              </p>
            );

          case 'divider':
            return <hr key={key} className="content__divider" />;

          default:
            return null;
        }
      })}

      {preview ? (
        <Lightbox url={preview.url} caption={preview.caption} onClose={() => setPreview(null)} />
      ) : null}
    </div>
  );
}
