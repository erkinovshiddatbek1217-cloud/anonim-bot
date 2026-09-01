/** Rasmni to'liq ekranda ko'rsatuvchi oyna. */

import { useEffect, useRef } from 'react';

interface Props {
  url: string;
  caption?: string;
  onClose: () => void;
}

export function Lightbox({ url, caption, onClose }: Props) {
  const closeRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    closeRef.current?.focus();
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [onClose]);

  return (
    <div
      className="lightbox"
      role="dialog"
      aria-modal="true"
      aria-label={caption || 'Rasm'}
      onClick={onClose}
    >
      <button ref={closeRef} type="button" className="lightbox__close" onClick={onClose}>
        Yopish
      </button>
      <figure className="lightbox__frame" onClick={(event) => event.stopPropagation()}>
        <img src={url} alt={caption ?? ''} />
        {caption ? <figcaption>{caption}</figcaption> : null}
      </figure>
    </div>
  );
}
