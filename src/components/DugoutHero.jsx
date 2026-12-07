import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { useUser } from '@clerk/clerk-react'
import { Logo } from './Logo'
import widePlate from '../assets/dugout/dugout-wide.jpg'
import tallPlate from '../assets/dugout/dugout-tall.jpg'
import regions from '../assets/dugout/regions.json'

// The first screen is one rendered plate of a dugout at night (built by
// scripts/dugout/build_dugout.py, which also writes regions.json: where the painted headline and the
// lamp sit in each plate, as fractions). The headline is painted on the wall in the render itself, so
// it shares the picture's focus, light and grain. The plate is pinned to a fixed-aspect stage that always
// covers the screen, so anything placed in percentages stays glued to the picture: the dust
// and the glow under the lamp.
// Everything the lamp lights sits under one multiply layer; fading that layer is the light.

const TALL_QUERY = '(max-aspect-ratio: 4/5)'
const PLATES = {
  wide: { src: widePlate, ...regions.wide },
  tall: { src: tallPlate, ...regions.tall },
}

const pct = (n) => `${n * 100}%`
const place = ([l, t, r, b]) => ({ left: pct(l), top: pct(t), width: pct(r - l), height: pct(b - t) })

export function DugoutHero({ onBookDemo }) {
  const { isSignedIn } = useUser()
  const [variant, setVariant] = useState(() =>
    typeof window !== 'undefined' && window.matchMedia?.(TALL_QUERY).matches ? 'tall' : 'wide',
  )
  const [loaded, setLoaded] = useState(false)
  const [light, setLight] = useState('off')
  const imgRef = useRef(null)
  const darkRef = useRef(null)

  useEffect(() => {
    const mq = window.matchMedia?.(TALL_QUERY)
    if (!mq) return
    const onChange = () => setVariant(mq.matches ? 'tall' : 'wide')
    mq.addEventListener('change', onChange)
    return () => mq.removeEventListener('change', onChange)
  }, [])

  // A cached image can finish before React attaches onLoad.
  useEffect(() => {
    if (imgRef.current?.complete) setLoaded(true)
  }, [variant])

  // The tube catches a moment after the picture arrives.
  useEffect(() => {
    if (!loaded) return
    const t = setTimeout(() => setLight('on'), 900)
    return () => clearTimeout(t)
  }, [loaded])

  // Once lit, the tube stutters now and then: a short dip, sometimes two, at uneven intervals.
  useEffect(() => {
    const dark = darkRef.current
    if (light !== 'on' || !dark) return
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return
    const timers = new Set()
    const later = (fn, ms) => {
      const t = setTimeout(() => { timers.delete(t); fn() }, ms)
      timers.add(t)
    }
    const dip = (depth, ms, then) => {
      dark.style.opacity = depth
      later(() => { dark.style.opacity = ''; then?.() }, ms)
    }
    const schedule = () =>
      later(() => {
        const twice = Math.random() < 0.4
        dip(0.18 + Math.random() * 0.22, 50 + Math.random() * 60, () => {
          if (twice) later(() => dip(0.12 + Math.random() * 0.15, 40 + Math.random() * 40), 70 + Math.random() * 90)
        })
        schedule()
      }, 2500 + Math.random() * 6500)
    later(schedule, 1200)
    return () => {
      timers.forEach(clearTimeout)
      dark.style.opacity = ''
    }
  }, [light])

  const plate = PLATES[variant]
  const [w, h] = plate.aspect
  const [ll, lt, lr, lb] = plate.lamp
  const [sl, , sr, bb] = plate.sign
  const air = [ll - 0.03, lb, lr + 0.03, Math.min(bb + 0.12, 1)]
  // The painted headline isn't always in the middle of the render; slide the picture so it is.
  const signCx = (sl + sr) / 2
  const shift = 0.5 - signCx

  return (
    <section className="dug" data-variant={variant}>
      {/* the headline is painted on the wall inside the picture, so this copy is for readers and search */}
      <h1 className="sr-only">Track the work. See the progress.</h1>
      <div
        className="dug-stage"
        data-light={light}
        data-loaded={loaded ? '' : undefined}
        style={{
          '--plate-ratio': w / h,
          '--shift': shift,
          '--zoom': 1.025 + 2 * Math.abs(shift),
          aspectRatio: `${w} / ${h}`,
        }}
      >
        <img
          ref={imgRef}
          key={variant}
          src={plate.src}
          alt="A dugout at night: a painted block wall, a bench with three baseballs, bats leaning beside it, and one fluorescent light over a slogan painted on the wall: Track the work. See the progress."
          className="dug-plate"
          fetchPriority="high"
          decoding="async"
          onLoad={() => setLoaded(true)}
        />

        <div className="dug-glow" aria-hidden="true" style={place([ll - 0.04, lt - 0.05, lr + 0.04, lb + 0.09])} />
        <Dust on={light === 'on' && loaded} style={place(air)} />
        <div className="dug-grain" aria-hidden="true" />
        <div ref={darkRef} className="dug-dark" aria-hidden="true" />

        {/* the call to action hangs on the wall right under the headline */}
        <div className="dug-action" style={{ left: pct(signCx), top: pct(bb + 0.03) }}>
          <button type="button" className="dug-apply" onClick={onBookDemo}>
            Book a demo
          </button>
        </div>
      </div>

      <nav className="dug-nav" aria-label="Main">
        <Link to="/" className="dug-wordmark">
          <Logo className="h-7 w-auto" title="" />
          All Nine Sports
        </Link>
        <div className="dug-links">
          <Link to="/pitch-dna" className="dug-link dug-link-wide">MLB comp</Link>
          <Link to="/support" className="dug-link dug-link-wide">Support</Link>
          <Link to={isSignedIn ? '/home' : '/sign-in'} className="dug-link">
            {isSignedIn ? 'Dashboard' : 'Sign in'}
          </Link>
        </div>
      </nav>

      <div className="dug-foot">
        <p className="dug-pitch">
          Chart every bullpen with just a phone, keep every arm healthy, and show each pitcher how
          they are improving.
        </p>
      </div>
    </section>
  )
}

// Dust drifting through the light under the lamp. Brightest near the tube, gone by the bench.
function Dust({ on, style }) {
  const ref = useRef(null)

  useEffect(() => {
    const canvas = ref.current
    if (!canvas || !on) return
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return
    const ctx = canvas.getContext?.('2d')
    if (!ctx) return

    const motes = Array.from({ length: 46 }, () => ({
      x: Math.random(),
      y: Math.random(),
      r: 0.5 + Math.random() * 1.2,
      vx: (Math.random() - 0.5) * 0.006,
      vy: 0.002 + Math.random() * 0.006,
      phase: Math.random() * Math.PI * 2,
    }))
    let frame = 0
    let last = performance.now()
    let width = 0
    let height = 0

    const resize = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      width = canvas.clientWidth
      height = canvas.clientHeight
      canvas.width = Math.round(width * dpr)
      canvas.height = Math.round(height * dpr)
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }
    resize()
    const observer = typeof ResizeObserver !== 'undefined' ? new ResizeObserver(resize) : null
    observer?.observe(canvas)

    const tick = (now) => {
      const dt = Math.min((now - last) / 1000, 0.05)
      last = now
      ctx.clearRect(0, 0, width, height)
      for (const m of motes) {
        m.phase += dt * 0.6
        m.x += (m.vx + Math.sin(m.phase) * 0.004) * dt
        m.y += m.vy * dt
        if (m.y > 1) { m.y = 0; m.x = Math.random() }
        if (m.x < 0) m.x += 1
        if (m.x > 1) m.x -= 1
        const edge = Math.min(m.x, 1 - m.x) * 5
        const alpha = Math.max(0, 1 - m.y) ** 1.6 * Math.min(1, edge) * (0.35 + 0.25 * Math.sin(m.phase * 2.3))
        if (alpha <= 0.01) continue
        ctx.fillStyle = `rgba(214, 235, 255, ${alpha.toFixed(3)})`
        ctx.beginPath()
        ctx.arc(m.x * width, m.y * height, m.r, 0, Math.PI * 2)
        ctx.fill()
      }
      frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)

    return () => {
      cancelAnimationFrame(frame)
      observer?.disconnect()
      ctx.clearRect(0, 0, width, height)
    }
  }, [on])

  return <canvas ref={ref} aria-hidden="true" className="dug-dust" style={style} />
}
