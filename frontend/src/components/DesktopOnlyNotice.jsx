import { Link } from 'react-router-dom'
import { Monitor, Smartphone } from 'lucide-react'

export default function DesktopOnlyNotice({
  title = 'Pages works on laptop & PC only',
  message = 'This CMS section needs a larger screen. Open Pages on a laptop or desktop — mobile and tablet are not supported here. / Bu bo‘lim faqat laptop yoki kompyuterda ishlaydi. Mobil va planshetda ochib bo‘lmaydi.',
}) {
  return (
    <div className="desktop-only">
      <div className="desktop-only__card">
        <div className="desktop-only__icons" aria-hidden="true">
          <span className="desktop-only__icon is-bad">
            <Smartphone className="w-5 h-5" />
          </span>
          <span className="desktop-only__arrow">→</span>
          <span className="desktop-only__icon is-ok">
            <Monitor className="w-5 h-5" />
          </span>
        </div>
        <h1>{title}</h1>
        <p>{message}</p>
        <p className="desktop-only__hint">Minimum width: 1100px</p>
        <Link to="/" className="btn-primary desktop-only__btn">
          Back to Dashboard
        </Link>
      </div>
    </div>
  )
}
