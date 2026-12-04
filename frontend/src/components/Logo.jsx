import brandLogo from '../assets/brand-logo.svg'

export default function Logo({ className = '', light = false }) {
  return (
    <img
      src={brandLogo}
      alt="THE SYSTEM"
      className={`h-9 w-auto shrink-0 ${light ? 'brightness-0 invert' : ''} ${className}`}
    />
  )
}
