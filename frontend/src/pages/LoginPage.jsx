import { useState } from 'react'
import { ArrowRight, Eye, EyeOff, Lock, Mail } from 'lucide-react'
import Logo from '../components/Logo.jsx'
import { Spinner } from '../components/loaders/Loaders.jsx'
import { useAuth } from '../context/AuthContext.jsx'

export default function LoginPage() {
  const { login } = useAuth()
  const [email, setEmail] = useState('admin@thesystem.llc')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const onSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await login(email.trim().toLowerCase(), password)
    } catch (err) {
      setError(err.message || 'Could not sign in')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen grid lg:grid-cols-[1.05fr_0.95fr] bg-[#f4f7fb]">
      <div className="relative flex flex-col justify-between bg-[#0c1730] text-white px-8 py-8 sm:px-12 sm:py-10 min-h-[220px] lg:min-h-screen overflow-hidden">
        <div
          className="absolute inset-0 pointer-events-none"
          style={{
            background:
              'radial-gradient(circle at 18% 12%, rgba(0,82,255,0.55) 0, transparent 34%), radial-gradient(circle at 88% 88%, rgba(59,125,221,0.22) 0, transparent 28%)',
          }}
        />
        <Logo light className="relative z-10" />
        <div className="relative z-10 max-w-md mt-8 lg:mt-0">
          <p className="text-[11px] font-bold tracking-[0.2em] text-[#8fb4ff] uppercase">Admin workspace</p>
          <h1 className="mt-3 font-serif text-[1.75rem] sm:text-4xl leading-tight">
            Edit the site the way it looks.
          </h1>
          <p className="mt-3 text-sm sm:text-base text-white/65 leading-relaxed max-w-sm">
            Open a page, click any text, write EN and RU, then publish. Layout stays locked. Copy is yours.
          </p>
        </div>
        <p className="relative z-10 hidden lg:block text-xs text-white/35">THE SYSTEM LLC · Admin</p>
      </div>

      <div className="flex items-center justify-center p-5 sm:p-10">
        <form
          onSubmit={onSubmit}
          className="w-full max-w-[440px] bg-white border border-[#e8eef7] rounded-[28px] shadow-[0_18px_50px_rgba(15,31,63,0.08)] p-6 sm:p-8"
        >
          <p className="text-[11px] font-bold tracking-[0.18em] text-primary uppercase">CMS access</p>
          <h2 className="mt-2 text-2xl font-semibold text-navy">Sign in</h2>
          <p className="mt-2 text-sm text-slate-500">Use your admin credentials to open the workspace.</p>

          <label className="block mt-7 text-[13px] font-semibold text-[#1e293b]">Email</label>
          <div className="icon-field mt-1.5">
            <span className="icon-field__icon">
              <Mail className="w-4 h-4" />
            </span>
            <input
              className="input"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="username"
              required
            />
          </div>

          <label className="block mt-4 text-[13px] font-semibold text-[#1e293b]">Password</label>
          <div className="icon-field has-right mt-1.5">
            <span className="icon-field__icon">
              <Lock className="w-4 h-4" />
            </span>
            <input
              className="input"
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              required
            />
            <button
              type="button"
              className="icon-field__action"
              onClick={() => setShowPassword((v) => !v)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
            >
              {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>

          {error && <p className="mt-4 text-sm text-red-600">{error}</p>}

          <button type="submit" className="btn-primary w-full mt-6" disabled={loading}>
            {loading ? 'Signing in…' : 'Continue'}
            {loading ? <Spinner /> : <ArrowRight className="w-4 h-4" />}
          </button>

          <p className="mt-5 text-xs text-slate-400 leading-relaxed">
            Demo: <span className="text-slate-600">admin@thesystem.llc</span>
            {' / '}
            <span className="text-slate-600">Admin12345!</span>
          </p>
        </form>
      </div>
    </div>
  )
}
