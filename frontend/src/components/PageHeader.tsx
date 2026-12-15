import { useLocation } from 'react-router-dom';
import Notifications from './Notifications';
import type { ReactNode } from 'react';

interface PageHeaderProps {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
  leading?: ReactNode;
}

export default function PageHeader({
  eyebrow,
  title,
  description,
  actions,
  leading,
}: PageHeaderProps) {
  const { pathname } = useLocation();
  const showNotifications = ['/inicio', '/dashboard'].includes(pathname);
  return (
    <header className="page-header">
      <div className="page-header-main">
        {leading}
        <div className="page-header-copy">
          {eyebrow && <span className="eyebrow">{eyebrow}</span>}
          <h1>{title}</h1>
          {description && <p>{description}</p>}
        </div>
      </div>
      {(actions || showNotifications) && (
        <div className="page-header-tools">
          {actions && <div className="page-header-actions">{actions}</div>}
          {showNotifications && <Notifications />}
        </div>
      )}
    </header>
  );
}
