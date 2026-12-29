import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { isProgressActive, subscribeProgress } from '../../lib/progress.js'
import './loaders.css'

const times = (n) => Array.from({ length: n }, (_, i) => i)

export function Sk({ w = '100%', h = 12, r, inline = false, className = '', style }) {
  return (
    <span
      aria-hidden="true"
      className={`sk ${inline ? 'sk--inline' : ''} ${className}`}
      style={{ width: w, height: h, borderRadius: r, ...style }}
    />
  )
}

function Loading({ label = 'Loading', className = '', children }) {
  return (
    <div role="status" aria-busy="true" className={`sk-reveal ${className}`}>
      <span className="sr-only">{label}</span>
      {children}
    </div>
  )
}

export function Spinner({ className = '' }) {
  return <span aria-hidden="true" className={`spinner ${className}`} />
}

/* Same markup as the splash inside index.html, which also holds its styles. */
export function BootScreen() {
  return (
    <div className="boot" role="status" aria-label="Loading workspace">
      <img className="boot__mark" src="/favicon.svg" alt="" />
      <div className="boot__track"><span /></div>
    </div>
  )
}

export function TopProgress() {
  const active = useSyncExternalStore(subscribeProgress, isProgressActive)
  const [phase, setPhase] = useState('idle')
  const startedAt = useRef(0)

  useEffect(() => {
    if (active) {
      startedAt.current = Date.now()
      setPhase('active')
      return undefined
    }
    // The bar is still invisible during its first 150 ms, so there is nothing to finish.
    if (!startedAt.current || Date.now() - startedAt.current < 150) {
      setPhase('idle')
      return undefined
    }
    setPhase('done')
    const timer = setTimeout(() => setPhase('idle'), 300)
    return () => clearTimeout(timer)
  }, [active])

  if (phase === 'idle') return null
  return <div aria-hidden="true" className={`top-progress is-${phase}`} />
}

export function LoadError({ message, onRetry }) {
  return (
    <div className="load-error" role="alert">
      <p>{message}</p>
      <button type="button" className="btn-ghost !h-10" onClick={onRetry}>Try again</button>
    </div>
  )
}

/* Table body rows: first column is a title with a subtitle, the rest are short values. */
export function SkeletonRows({ columns, rows = 6, avatar = false, checkbox = false }) {
  return times(rows).map((row) => (
    <tr key={row} className="sk-row" aria-hidden="true">
      {checkbox ? <td className="records-check-col"><Sk w={15} h={15} r={4} /></td> : null}
      {times(columns).map((col) => (
        <td key={col}>
          {col === 0 ? (
            <div className="sk-person">
              {avatar ? <Sk w={44} h={44} r={12} /> : null}
              <div className="sk-stack">
                <Sk w={avatar ? 180 - (row % 3) * 24 : 96} h={12} />
                {avatar ? <Sk w={110} h={10} /> : null}
              </div>
            </div>
          ) : (
            <Sk w={72 + ((row + col) % 3) * 18} h={12} />
          )}
        </td>
      ))}
    </tr>
  ))
}

export function CardsSkeleton({ count = 9 }) {
  return (
    <Loading label="Loading pages">
      <Sk w={120} h={13} className="mb-4" />
      <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
        {times(count).map((i) => (
          <div key={i} className="stat-card">
            <Sk w={`${58 - (i % 3) * 10}%`} h={15} />
            <Sk w="36%" h={10} className="mt-3" />
            <div className="mt-6 flex gap-4"><Sk w={64} h={10} /><Sk w={56} h={10} /></div>
            <Sk h={6} r={999} className="mt-5" />
          </div>
        ))}
      </div>
    </Loading>
  )
}

function ChartBars() {
  return (
    <div className="h-56">
      <div className="sk-bars">
        {[42, 66, 50, 82, 60, 92, 72].map((height, i) => <Sk key={i} h={`${height}%`} />)}
      </div>
    </div>
  )
}

function ListLines({ rows = 4 }) {
  return (
    <div className="space-y-4">
      {times(rows).map((i) => (
        <div key={i} className="sk-person">
          <Sk w={30} h={30} r={9} />
          <div className="sk-stack flex-1"><Sk w={`${80 - (i % 3) * 14}%`} h={11} /><Sk w="40%" h={9} /></div>
        </div>
      ))}
    </div>
  )
}

export function DashboardSkeleton() {
  return (
    <Loading label="Loading dashboard" className="dash max-w-[1400px] mx-auto space-y-5 pb-8">
      <div className="dash-topbar !flex-row !flex-nowrap !items-center">
        <Sk h={40} r={12} className="flex-1" />
        <Sk w={40} h={40} r={12} />
        <Sk w={132} h={40} r={12} />
      </div>
      <div className="flex items-end justify-between gap-4">
        <div className="sk-stack flex-1"><Sk w={260} h={28} r={8} /><Sk w={320} h={12} /></div>
        <div className="hidden sm:block"><Sk w={148} h={40} r={12} /></div>
      </div>
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        {times(6).map((i) => (
          <div key={i} className="stat-card !p-4">
            <Sk w={32} h={32} r={10} />
            <Sk w="70%" h={10} className="mt-4" />
            <Sk w="42%" h={22} className="mt-3" />
            <Sk w="60%" h={9} className="mt-4" />
          </div>
        ))}
      </div>
      <div className="grid xl:grid-cols-12 gap-4">
        <div className="stat-card xl:col-span-5"><Sk w={160} h={14} className="mb-5" /><ChartBars /></div>
        <div className="stat-card xl:col-span-4">
          <Sk w={150} h={14} className="mb-5" />
          <div className="flex items-center gap-6">
            <Sk w={144} h={144} className="sk-ring" r={999} />
            <div className="sk-stack flex-1 !gap-4">{times(4).map((i) => <Sk key={i} w={`${92 - i * 9}%`} h={11} />)}</div>
          </div>
        </div>
        <div className="stat-card xl:col-span-3"><Sk w={120} h={14} className="mb-5" /><ListLines /></div>
      </div>
      <div className="grid lg:grid-cols-3 gap-4">
        {times(3).map((i) => (
          <div key={i} className="stat-card"><Sk w={150} h={14} className="mb-5" /><ListLines rows={3} /></div>
        ))}
      </div>
    </Loading>
  )
}

export function ReportsSkeleton() {
  return (
    <Loading label="Loading reports" className="space-y-6">
      <div className="grid lg:grid-cols-2 gap-4">
        <div className="stat-card"><Sk w={180} h={14} className="mb-5" /><ChartBars /></div>
        <div className="stat-card">
          <Sk w={130} h={14} className="mb-5" />
          <div className="h-56 grid place-items-center"><Sk w={160} h={160} r={999} className="sk-ring" /></div>
        </div>
      </div>
      <div className="stat-card space-y-6">
        {times(5).map((i) => (
          <div key={i} className="flex items-center justify-between gap-6">
            <Sk w={200 - (i % 3) * 30} h={12} />
            <Sk w={48} h={12} />
          </div>
        ))}
      </div>
    </Loading>
  )
}

function FieldLines({ count }) {
  return times(count).map((i) => (
    <div key={i} className="sk-stack"><Sk w={90 + (i % 3) * 16} h={11} /><Sk h={48} r={12} /></div>
  ))
}

export function FormSkeleton() {
  return (
    <Loading className="records-card">
      <div className="grid gap-5 p-5">
        <FieldLines count={1} />
        <div className="grid sm:grid-cols-2 gap-5"><FieldLines count={4} /></div>
        <div className="sk-stack"><Sk w={96} h={11} /><Sk h={140} r={12} /></div>
        <div className="flex gap-2"><Sk w={132} h={44} r={12} /><Sk w={88} h={44} r={12} /></div>
      </div>
    </Loading>
  )
}

export function SettingsSkeleton() {
  return (
    <Loading label="Loading settings" className="space-y-6">
      {times(2).map((i) => (
        <div key={i} className="stat-card grid gap-5">
          <Sk w={130} h={15} />
          <FieldLines count={2} />
          <Sk w={136} h={44} r={12} />
        </div>
      ))}
    </Loading>
  )
}

export function DetailSkeleton() {
  return (
    <Loading label="Loading submission" className="detail-page">
      <Sk w={110} h={13} className="mb-4" />
      <div className="detail-cols">
        {[6, 4].map((count) => (
          <div key={count} className="detail-card">
            <Sk w={190} h={20} r={8} />
            <Sk w="62%" h={11} className="mt-3" />
            <div className="detail-fields">
              {times(count).map((i) => (
                <div key={i} className="sk-stack"><Sk w={74} h={10} /><Sk w={`${84 - (i % 3) * 14}%`} h={15} /></div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </Loading>
  )
}

export function ChatSkeleton() {
  return (
    <Loading label="Loading chat" className="flex-1 min-h-0 grid lg:grid-cols-[300px_1fr] gap-4">
      <div className="stat-card !p-4 min-h-[280px]">
        <div className="flex gap-2 mb-6">{times(4).map((i) => <Sk key={i} w="22%" h={28} r={8} />)}</div>
        <div className="space-y-7">
          {times(5).map((i) => (
            <div key={i} className="sk-stack"><Sk w={`${62 - (i % 3) * 10}%`} h={12} /><Sk w="88%" h={10} /></div>
          ))}
        </div>
      </div>
      <div className="stat-card hidden lg:flex flex-col !p-6">
        <div className="sk-person pb-5 border-b border-[#eef2f8]">
          <Sk w={40} h={40} r={999} />
          <div className="sk-stack"><Sk w={140} h={13} /><Sk w={190} h={10} /></div>
        </div>
        <div className="flex-1 pt-6 space-y-5">
          <Sk w="46%" h={42} r={16} />
          <Sk w="34%" h={42} r={16} className="ml-auto" />
          <Sk w="54%" h={60} r={16} />
          <Sk w="28%" h={42} r={16} className="ml-auto" />
        </div>
        <Sk h={46} r={999} />
      </div>
    </Loading>
  )
}

function SitePageLines() {
  return (
    <div className="p-10 lg:p-14">
      <div className="flex items-center justify-between gap-8">
        <Sk w={130} h={24} />
        <div className="flex gap-6 min-w-0 overflow-hidden">{times(4).map((i) => <Sk key={i} w={64} h={11} />)}</div>
        <Sk w={120} h={38} r={10} />
      </div>
      <div className="mt-16 grid lg:grid-cols-2 gap-14 items-center">
        <div>
          <Sk w={150} h={12} />
          <Sk w="92%" h={38} r={10} className="mt-6" />
          <Sk w="70%" h={38} r={10} className="mt-3" />
          <Sk w="86%" h={12} className="mt-8" />
          <Sk w="74%" h={12} className="mt-3" />
          <div className="mt-8 flex gap-3"><Sk w={150} h={46} r={10} /><Sk w={130} h={46} r={10} /></div>
        </div>
        <Sk h={300} r={22} />
      </div>
      <div className="mt-16 grid sm:grid-cols-3 gap-6">{times(3).map((i) => <Sk key={i} h={150} r={18} />)}</div>
    </div>
  )
}

/* Covers the live preview until the page inside the iframe has painted. */
export function CanvasSkeleton({ active }) {
  return (
    <div className={`sk-canvas ${active ? 'is-on' : ''}`} aria-hidden={!active} aria-busy={active}>
      <SitePageLines />
    </div>
  )
}

export function EditorSkeleton() {
  return (
    <Loading label="Opening page" className="h-full flex flex-col">
      <div className="h-16 shrink-0 bg-white border-b border-[#e8eef7] px-4 flex items-center gap-3">
        <Sk w={42} h={40} r={12} />
        <div className="sk-stack"><Sk w={80} h={9} /><Sk w={140} h={13} /></div>
        <div className="ml-auto flex gap-2"><Sk w={96} h={40} r={12} /><Sk w={104} h={40} r={12} /><Sk w={124} h={40} r={12} /></div>
      </div>
      <div className="flex-1 min-h-0 grid grid-cols-[1fr_360px]">
        <div className="overflow-hidden bg-[#eef2f7] p-6">
          <div className="canvas-page rounded-[28px] overflow-hidden max-w-[1440px] mx-auto"><SitePageLines /></div>
        </div>
        <div className="bg-white border-l border-[#e8eef7] p-4 overflow-hidden">
          <Sk w={90} h={10} />
          <Sk w={150} h={14} className="mt-3" />
          <div className="mt-8 space-y-3">{times(8).map((i) => <Sk key={i} h={54} r={12} />)}</div>
        </div>
      </div>
    </Loading>
  )
}
