import { useEffect, useState } from 'react'
import { Link, Navigate, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, Copy, Download, Mail, Paperclip } from 'lucide-react'
import { api, getToken } from '../api/client'
import { DetailSkeleton, Spinner } from '../components/loaders/Loaders.jsx'
import {
  extraFields,
  fileMeta,
  formPipeline,
  formSchema,
  formTypeById,
  formatRecordId,
  resolveField,
  schemaUsedKeys,
  splitDateTime,
  statusLabel,
} from '../constants/forms'
import { notifyFormsChanged } from '../lib/formsNotify'

function formatSize(bytes) {
  if (!bytes) return ''
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

async function downloadStoredFile(formId, stored, name) {
  const token = getToken()
  const res = await fetch(`/api/forms/${formId}/files/${encodeURIComponent(stored)}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  })
  if (!res.ok) throw new Error('Could not download file')
  const blob = await res.blob()
  const href = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = href
  link.download = name || stored
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(href)
}

function downloadBase64(base64, name) {
  const binary = atob(base64)
  const bytes = new Uint8Array(binary.length)
  for (let i = 0; i < binary.length; i += 1) bytes[i] = binary.charCodeAt(i)
  const blob = new Blob([bytes])
  const href = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = href
  link.download = name || 'attachment'
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(href)
}

function resolveFileInfo(fieldKey, raw, value, row) {
  const fromPayload = fileMeta(raw ?? value)
  if (fromPayload?.stored || fromPayload?.content_base64) return fromPayload
  const fromFiles = (row?.files || []).find((item) => item.key === fieldKey)
  if (fromFiles) {
    return {
      name: fromPayload?.name || fromFiles.name,
      stored: fromFiles.stored,
      size: fromFiles.size || 0,
      content_base64: fromPayload?.content_base64 || '',
    }
  }
  return fromPayload
}

function Field({ label, value, raw, file = false, wide = false, fieldKey, row }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const info = file || (raw && typeof raw === 'object') || fileMeta(raw ?? value)
    ? resolveFileInfo(fieldKey, raw, value, row)
    : null
  const canDownload = Boolean(info?.stored || info?.content_base64)

  const onDownload = async () => {
    if (!canDownload) return
    setBusy(true)
    setError('')
    try {
      if (info.content_base64) {
        downloadBase64(info.content_base64, info.name)
      } else {
        await downloadStoredFile(row.id, info.stored, info.name)
      }
    } catch {
      setError('Download failed. Try again.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className={`detail-field ${wide || info ? 'is-wide' : ''}`}>
      <p className="detail-label">{label}</p>
      {info ? (
        <div>
          <div className={`detail-file ${canDownload ? '' : 'is-unavailable'}`}>
            <Paperclip className="w-4 h-4 shrink-0" />
            <div className="min-w-0 flex-1">
              <p className="detail-value">{info.name}</p>
              {info.size ? <p className="detail-file__meta">{formatSize(info.size)}</p> : null}
            </div>
            {canDownload ? (
              <button type="button" className="detail-btn" disabled={busy} onClick={onDownload}>
                {busy ? <Spinner /> : <Download className="w-4 h-4" />}
                Download
              </button>
            ) : (
              <span className="detail-file__badge">Unavailable</span>
            )}
          </div>
          {error ? <p className="detail-file__error">{error}</p> : null}
          {!canDownload ? (
            <p className="detail-file__meta" style={{ marginTop: 6 }}>
              This older submission only kept the file name. Submit the form again with the file to download it here.
            </p>
          ) : null}
        </div>
      ) : (
        <p className="detail-value">{value || '—'}</p>
      )}
    </div>
  )
}

function CopyBox({ label, value }) {
  const [copied, setCopied] = useState(false)
  const text = value && value !== '—' ? String(value) : ''

  const copy = async () => {
    if (!text) return
    await navigator.clipboard.writeText(text).catch(() => {})
    setCopied(true)
    window.setTimeout(() => setCopied(false), 1200)
  }

  return (
    <div className="detail-copy">
      <p className="detail-label">{label}</p>
      <div className="detail-copy__box">
        <code>{text || '—'}</code>
        <button type="button" disabled={!text} onClick={copy}>
          <Copy className="w-3.5 h-3.5" />
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>
    </div>
  )
}

function FieldsGrid({ fields, row }) {
  const payload = row?.payload || {}
  return (
    <div className="detail-fields">
      {fields.map((item) => (
        <Field
          key={item.key}
          label={item.label}
          value={item.value || resolveField(row, item)}
          raw={item.raw ?? payload[item.key]}
          file={item.file}
          wide={item.wide}
          fieldKey={item.key}
          row={row}
        />
      ))}
    </div>
  )
}

export default function FormDetailPage() {
  const { type, id } = useParams()
  const navigate = useNavigate()
  const meta = formTypeById(type)
  const schema = formSchema(type)
  const [item, setItem] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    let cancelled = false
    setItem(null)
    setError('')
    api(`/api/forms/${id}`)
      .then(async (row) => {
        if (cancelled) return
        const isPipeline = row.form_type === 'apply' || row.form_type === 'hire'
        if (row.status === 'new' && !isPipeline) {
          await api(`/api/forms/${id}`, { method: 'PATCH', body: { status: 'read' } }).catch(() => {})
          row = { ...row, status: 'read' }
          notifyFormsChanged()
        }
        setItem(row)
      })
      .catch((err) => {
        if (!cancelled) setError(err.message || 'Submission not found')
      })
    return () => {
      cancelled = true
    }
  }, [id])

  if (!meta) return <Navigate to="/forms/hire" replace />
  if (error) {
    return (
      <div className="detail-page">
        <p className="text-red-500 text-sm">{error}</p>
        <Link to={`/forms/${type}`} className="detail-back">Back to list</Link>
      </div>
    )
  }
  if (!item) return <DetailSkeleton />
  if (item.form_type && item.form_type !== type) {
    return <Navigate to={`/forms/${item.form_type}/${item.id}`} replace />
  }

  const when = splitDateTime(item.created_at)
  const recordId = formatRecordId(item)
  const email = resolveField(item, { key: 'email', row: 'email' })
  const extras = extraFields(item.payload || {}, schemaUsedKeys(schema))
  const pipeline = formPipeline(item.form_type || meta.id)
  const linkedJob = item.payload?.jobTitle || item.payload?.job_title || ''
  const linkedJobId = item.payload?.jobId || item.payload?.job_id || ''

  const setStatus = async (next) => {
    setBusy(true)
    try {
      await api(`/api/forms/${item.id}`, { method: 'PATCH', body: { status: next }, track: true })
      setItem({ ...item, status: next })
      notifyFormsChanged()
    } finally {
      setBusy(false)
    }
  }

  const markUnread = async () => {
    await setStatus('new')
  }

  const copyEmail = async () => {
    if (!email || email === '—') return
    await navigator.clipboard.writeText(email).catch(() => {})
  }

  return (
    <div className="detail-page">
      <button type="button" className="detail-back" onClick={() => navigate(`/forms/${meta.id}`)}>
        <ArrowLeft className="w-4 h-4" />
        {meta.label}
      </button>

      <div className="detail-cols">
          <section className="detail-card">
            <div className="detail-card__head">
              <div>
                <h1>{schema.profileTitle}</h1>
                <p>{schema.profileHint}</p>
              </div>
              <button type="button" className="detail-btn" onClick={copyEmail}>
                <Mail className="w-4 h-4" />
                Copy email
              </button>
            </div>
            <FieldsGrid fields={schema.profile} row={item} />
            <div className="detail-fields" style={{ marginTop: 22 }}>
              <div className="detail-field is-wide">
                <p className="detail-label">Pipeline status</p>
                <div className="pipeline-chips">
                  {pipeline.map((step) => (
                    <button
                      key={step.id}
                      type="button"
                      className={item.status === step.id ? 'is-on' : ''}
                      disabled={busy}
                      onClick={() => setStatus(step.id)}
                    >
                      {step.label}
                    </button>
                  ))}
                </div>
              </div>
              <Field label="Current" value={statusLabel(item.form_type || meta.id, item.status)} row={item} />
              <Field label="Submitted" value={when.stamp} row={item} />
              {linkedJob ? (
                <Field
                  label="Linked opening"
                  value={linkedJobId ? `${linkedJob} (#${linkedJobId})` : linkedJob}
                  row={item}
                />
              ) : null}
            </div>
          </section>

          <section className="detail-card">
            <h1>Record</h1>
            <div className="detail-copy-list">
              <CopyBox label="Record ID" value={recordId} />
              {(schema.copy || []).map((entry) => (
                <CopyBox key={entry.key} label={entry.label} value={resolveField(item, entry)} />
              ))}
            </div>
            {item.status !== 'new' && (
              <button type="button" className="detail-btn detail-btn--ghost" disabled={busy} onClick={markUnread}>
                Mark as unread
              </button>
            )}
          </section>

          {(schema.sections || []).map((section) => (
            <section className="detail-card" key={section.title}>
              <h1>{section.title}</h1>
              <FieldsGrid fields={section.fields} row={item} />
            </section>
          ))}

          {extras.length > 0 && (
            <section className="detail-card">
              <h1>More answers</h1>
              <FieldsGrid fields={extras} row={item} />
            </section>
          )}

          {(schema.consent || []).length > 0 && (
            <section className="detail-card">
              <h1>Consent</h1>
              <p className="detail-card__hint">Communication preferences from this form.</p>
              <FieldsGrid fields={schema.consent} row={item} />
            </section>
          )}
      </div>
    </div>
  )
}
