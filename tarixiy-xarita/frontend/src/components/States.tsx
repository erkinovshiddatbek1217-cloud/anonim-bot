/**
 * Bo'sh holat, xatolik va yuklanish ko'rsatkichlari.
 *
 * Foydalanuvchi hech qachon "undefined" yoki "NaN" ko'rmasligi kerak —
 * har bir holat uchun tushunarli o'zbekcha xabar mavjud.
 */

import type { ReactNode } from 'react';

export function Loading({ label = 'Yuklanmoqda…' }: { label?: string }) {
  return (
    <div className="state state--loading" role="status" aria-live="polite">
      <span className="spinner" />
      <span>{label}</span>
    </div>
  );
}

export function EmptyState({
  title,
  description,
  icon = '◦',
  action,
}: {
  title: string;
  description?: string;
  icon?: ReactNode;
  action?: ReactNode;
}) {
  return (
    <div className="state state--empty">
      <span className="state__icon" aria-hidden="true">
        {icon}
      </span>
      <h3>{title}</h3>
      {description ? <p>{description}</p> : null}
      {action}
    </div>
  );
}

export function ErrorState({
  message,
  onRetry,
  offline = false,
}: {
  message: string;
  onRetry?: () => void;
  offline?: boolean;
}) {
  return (
    <div className="state state--error" role="alert">
      <span className="state__icon" aria-hidden="true">
        !
      </span>
      <h3>{offline ? 'Aloqa yo‘q' : 'Xatolik yuz berdi'}</h3>
      <p>{message}</p>
      {onRetry ? (
        <button type="button" className="btn" onClick={onRetry}>
          Qayta urinish
        </button>
      ) : null}
    </div>
  );
}
