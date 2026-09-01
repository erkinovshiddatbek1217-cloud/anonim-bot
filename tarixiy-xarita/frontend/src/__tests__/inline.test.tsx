/** Inline formatlash xavfsizligi va to'g'riligi. */

import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { renderInline } from '../lib/inline';

function html(node: React.ReactNode): string {
  return render(<div>{node}</div>).container.innerHTML;
}

describe('renderInline', () => {
  it('qalin va kursiv matnni ajratadi', () => {
    const markup = html(renderInline('Bu **qalin** va *kursiv* matn.'));
    expect(markup).toContain('<strong>qalin</strong>');
    expect(markup).toContain('<em>kursiv</em>');
  });

  it('xavfsiz havolani yaratadi', () => {
    const markup = html(renderInline('Manba: [sayt](https://misol.uz)'));
    expect(markup).toContain('href="https://misol.uz"');
    expect(markup).toContain('rel="noreferrer noopener"');
  });

  it('javascript: havolasini rad etadi va faqat matnni qoldiradi', () => {
    const markup = html(renderInline('[bosing](javascript:alert(1))'));
    expect(markup).not.toContain('javascript:');
    expect(markup).toContain('bosing');
  });

  it('HTML teglarini matn sifatida ko‘rsatadi, bajarmaydi', () => {
    const markup = html(renderInline('<script>alert(1)</script>'));
    expect(markup).not.toContain('<script>');
    expect(markup).toContain('&lt;script&gt;');
  });

  it('bo‘sh qiymatda hech nima qaytarmaydi', () => {
    expect(renderInline('')).toBeNull();
    expect(renderInline(null)).toBeNull();
    expect(renderInline(undefined)).toBeNull();
  });
});
