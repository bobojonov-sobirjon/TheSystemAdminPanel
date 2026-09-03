import { useId } from 'react'

export function LogoMark({ size = 28, className = '' }) {
  const id = useId().replace(/:/g, '')

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
      className={`shrink-0 logo-mark ${className}`}
    >
      <defs>
        <linearGradient id={`logo-stroke-${id}`} x1="6" y1="4" x2="26" y2="28" gradientUnits="userSpaceOnUse">
          <stop stopColor="#7db2ff" />
          <stop offset="1" stopColor="#0052ff" />
        </linearGradient>
      </defs>
      <path
        d="M16 2.75 28.25 9.5v13L16 29.25 3.75 22.5v-13L16 2.75Z"
        stroke={`url(#logo-stroke-${id})`}
        strokeWidth="1.35"
        strokeLinejoin="round"
      />
      <path
        d="M16 7.5 24 12.25v9.5L16 26.5 8 21.75v-9.5L16 7.5Z"
        stroke={`url(#logo-stroke-${id})`}
        strokeWidth="1.15"
        strokeLinejoin="round"
      />
      <path
        d="M16 11v10M11 16h10M12.5 12.5l7 7M19.5 12.5l-7 7"
        stroke={`url(#logo-stroke-${id})`}
        strokeWidth="1.05"
        strokeLinecap="round"
      />
    </svg>
  )
}

export default function Logo({ className = '', light = false }) {
  return (
    <div className={`flex items-center gap-2.5 shrink-0 ${className}`} aria-label="The System">
      <LogoMark size={28} />
      <span className={`logo-brand text-[13px] tracking-[0.16em] ${light ? 'text-white' : 'text-[#0b2f8a]'}`}>
        THE SYSTEM
      </span>
    </div>
  )
}
