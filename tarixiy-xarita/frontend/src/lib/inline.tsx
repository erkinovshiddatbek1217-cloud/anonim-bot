/**
 * Matn ichidagi yengil formatlashni xavfsiz React elementlariga aylantiradi.
 *
 * Qo'llab-quvvatlanadi: `**qalin**`, `*kursiv*`, `[matn](https://havola)`.
 *
 * Bu yerda ataylab `dangerouslySetInnerHTML` ishlatilmaydi — natija har doim
 * React tugunlari bo'ladi, shuning uchun administrator kiritgan matn orqali
 * skript yuborish mumkin emas.
 */

import { Fragment, type ReactNode } from 'react';

const PATTERN = /(\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\([^)\s]+\))/g;
const SAFE_LINK = /^(https?:\/\/|\/)/i;

export function renderInline(text: string | null | undefined): ReactNode {
  if (!text) return null;
  const parts = text.split(PATTERN).filter((part) => part !== '');

  return parts.map((part, index) => {
    const key = `${index}-${part.slice(0, 8)}`;

    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return <strong key={key}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith('*') && part.endsWith('*') && part.length > 2) {
      return <em key={key}>{part.slice(1, -1)}</em>;
    }

    const link = /^\[([^\]]+)\]\(([^)\s]+)\)$/.exec(part);
    if (link) {
      const [, label, href] = link;
      if (!SAFE_LINK.test(href)) return <Fragment key={key}>{label}</Fragment>;
      return (
        <a key={key} href={href} target="_blank" rel="noreferrer noopener">
          {label}
        </a>
      );
    }

    return <Fragment key={key}>{part}</Fragment>;
  });
}
