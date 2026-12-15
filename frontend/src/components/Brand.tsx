import React from 'react';

interface BrandProps {
  compact?: boolean;
  className?: string;
}

export const BrandMark: React.FC<{ size?: number; className?: string }> = ({
  size = 38,
  className,
}) => (
  <svg
    className={className}
    width={size}
    height={size}
    viewBox="0 0 64 64"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
  >
    <path
      d="M32 10.8C24.7 6.1 14.1 7.2 9.4 14.4C3.2 23.9 8 36.4 12.2 46.5c2.3 5.6 4.4 9.1 6.9 9.1 2.1 0 3.1-3.1 4.4-7.4 1.4-4.8 3.3-9 6.5-9s5.1 4.2 6.5 9c1.3 4.3 2.3 7.4 4.4 7.4 2.5 0 4.6-3.5 6.9-9.1 4.2-10.1 9-22.6 2.8-32.1-4.7-7.2-15.3-8.3-22.6-3.6Z"
      stroke="currentColor"
      strokeWidth="4.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
    <path d="m31 22 8 4.6 13-7.3" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" />
    <path d="m35.5 29.9 5.2 3 8.8-5" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" opacity=".7" />
    <path d="m39.4 37.2 3 1.8 4.2-2.4" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round" opacity=".4" />
  </svg>
);

const Brand: React.FC<BrandProps> = ({ compact = false, className = '' }) => (
  <div className={`brand ${compact ? 'brand-compact' : ''} ${className}`.trim()}>
    <BrandMark size={compact ? 34 : 44} />
    <div className="brand-copy">
      <span className="brand-name">CADIFY</span>
      {!compact && <span className="brand-tagline">Fluxo protético digital</span>}
    </div>
  </div>
);

export default Brand;
