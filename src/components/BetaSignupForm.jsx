import { useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE ?? 'https://backnine-production-eb29.up.railway.app'

const LEVELS = ['High School', 'Travel Ball', 'College', 'Other']

const inputClass =
  'w-full rounded-lg border border-border/50 bg-input px-4 py-2.5 text-sm placeholder:text-muted-foreground focus:border-primary focus:outline-none'

// Book-a-demo form. Posts to the same /beta-signup endpoint the old application used.
export function BetaSignupForm() {
  const [submitted, setSubmitted] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [form, setForm] = useState({ name: '', email: '', teamName: '', level: '' })

  const update = (field, value) => setForm(prev => ({ ...prev, [field]: value }))
  const isValid = form.name.trim() && form.email.trim() && form.email.includes('@')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!isValid) return
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`${API_BASE}/beta-signup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...form, role: 'coach', source: 'demo-request' }),
      })
      if (!res.ok) throw new Error('Submission failed')
      setSubmitted(true)
    } catch {
      setError('Something went wrong. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  if (submitted) {
    return (
      <div
        className="rounded-2xl border border-primary/40 bg-card p-10 text-center"
        style={{ animation: 'fadeInUp 0.4s ease both' }}
      >
        <div className="mb-5 flex justify-center">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/15 text-primary">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
              <polyline points="20 6 9 17 4 12" />
            </svg>
          </div>
        </div>
        <h3 className="font-display mb-2 text-4xl font-bold uppercase text-primary">Demo Requested</h3>
        <p className="leading-relaxed text-muted-foreground">
          Thanks, {form.name.trim().split(' ')[0]}. We&apos;ll email you to set up a time.
        </p>
      </div>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="rounded-2xl border border-border/50 bg-card p-8">
      <div className="mb-6 grid gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor="demo-name" className="mb-2 block text-sm font-semibold">Name *</label>
          <input
            id="demo-name"
            type="text"
            autoComplete="name"
            value={form.name}
            onChange={e => update('name', e.target.value)}
            placeholder="Full name"
            required
            className={inputClass}
          />
        </div>
        <div>
          <label htmlFor="demo-email" className="mb-2 block text-sm font-semibold">Email *</label>
          <input
            id="demo-email"
            type="email"
            autoComplete="email"
            value={form.email}
            onChange={e => update('email', e.target.value)}
            placeholder="you@school.org"
            required
            className={inputClass}
          />
        </div>
        <div className="sm:col-span-2">
          <label htmlFor="demo-team" className="mb-2 block text-sm font-semibold">Team / School</label>
          <input
            id="demo-team"
            type="text"
            autoComplete="organization"
            value={form.teamName}
            onChange={e => update('teamName', e.target.value)}
            placeholder="e.g. Lincoln Mustangs"
            className={inputClass}
          />
        </div>
        <div className="sm:col-span-2">
          <span className="mb-2 block text-sm font-semibold">Level</span>
          <div className="flex flex-wrap gap-2">
            {LEVELS.map(level => (
              <button
                key={level}
                type="button"
                aria-pressed={form.level === level}
                onClick={() => update('level', form.level === level ? '' : level)}
                className={`cursor-pointer rounded-full border px-4 py-1.5 text-sm font-medium transition-all ${
                  form.level === level
                    ? 'border-primary bg-primary/10 text-primary'
                    : 'border-border/50 text-muted-foreground hover:border-border/80'
                }`}
              >
                {level}
              </button>
            ))}
          </div>
        </div>
      </div>

      {error && <p className="mb-4 text-sm text-destructive">{error}</p>}

      <button
        type="submit"
        disabled={!isValid || loading}
        className="w-full cursor-pointer rounded-lg bg-primary px-6 py-3.5 font-bold text-primary-foreground transition-all hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-30"
      >
        {loading ? 'Sending...' : 'Book a Demo →'}
      </button>
    </form>
  )
}
