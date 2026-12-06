import { useRef } from 'react'
import { Link } from 'react-router-dom'
import { FloatingEquipment } from './components/FloatingEquipment'
import { DugoutHero } from './components/DugoutHero'
import { BetaSignupForm } from './components/BetaSignupForm'
import trackmanLogo from './assets/logos/trackman.svg'
import gamechangerLogo from './assets/logos/gamechanger.svg'
import pitchsmartLogo from './assets/logos/pitchsmart.png'
import rapsodoLogo from './assets/logos/rapsodo.svg'

export default function LandingPage() {
  const formRef = useRef(null)

  const scrollToForm = () => {
    formRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  return (
    <div className="relative min-h-screen overflow-hidden bg-background text-foreground">
      <FloatingEquipment />

      <DugoutHero onApply={scrollToForm} />

      {/* Demo video */}
      <section className="relative z-10 px-6 pb-16 pt-24">
        <div className="mx-auto max-w-4xl">
          <h2 className="font-display mb-8 text-4xl font-bold uppercase tracking-wide md:text-5xl">
            Watch a bullpen get charted
          </h2>
          <div className="overflow-hidden rounded-2xl bg-card">
            <div className="relative h-0 pb-[42.1875%]">
              <iframe
                src="https://www.loom.com/embed/4190d9ad4a8a4c7fa61e648bc3ff253a"
                title="All Nine Sports demo"
                frameBorder="0"
                allowFullScreen
                loading="lazy"
                className="absolute inset-0 h-full w-full"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Feature Cards */}
      <section className="relative z-10 px-6 pb-10 pt-6">
        <div className="mx-auto max-w-6xl">
          <div className="mb-10 text-center">
            <h2 className="font-display text-4xl font-bold uppercase tracking-wide md:text-5xl">
              Everything Your Pitching Staff Needs
            </h2>
          </div>

          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
            <FeatureCard
              label="BULLPEN TRACKING"
              title="Every Rep, Recorded"
              description="Capture bullpens with just a phone. No extra hardware. Pitch location, velocity, and an objective command score for every session, charted across the season. TrackMan data drops right in too."
              cta="In Beta Now"
              live={false}
              icon={<BullpenIcon />}
            />
            <FeatureCard
              label="ARM CARE"
              title="Protect Every Arm"
              description="Daily soreness and readiness check-ins, workload tracked across bullpens and game outings, and Pitch Smart alerts that flag when a pitcher needs rest before it becomes an injury."
              cta="In Beta Now"
              live={false}
              icon={<ShieldIcon />}
            />
            <FeatureCard
              label="COACH DASHBOARD"
              title="Run the Whole Staff"
              description="Workload and readiness across your entire roster at a glance. Assign training work with automatic completion tracking, and drill into any pitcher's full development history."
              cta="In Beta Now"
              live={false}
              icon={<StatsIcon />}
            />
            <FeatureCard
              label="COMPARE TO THE BEST"
              title="MLB Comparison Tool"
              description="Enter your pitch data. See which MLB pitcher you compare to. Free."
              cta="Try It Now →"
              href="/pitch-dna"
              live
              icon={<MlbIcon />}
            />
          </div>
        </div>
      </section>

      {/* Integrations */}
      <section className="relative z-10 px-6 py-14">
        <div className="mx-auto max-w-5xl text-center">
          <p className="mb-8 text-xs font-bold uppercase tracking-[0.25em] text-muted-foreground">
            Integrates With
          </p>
          <div className="flex flex-wrap items-center justify-center gap-x-12 gap-y-8">
            <img
              src={trackmanLogo}
              alt="TrackMan"
              className="h-5 w-auto brightness-0 invert opacity-50 transition-opacity duration-200 hover:opacity-90"
            />
            <img
              src={gamechangerLogo}
              alt="GameChanger"
              className="h-4 w-auto brightness-0 invert opacity-50 transition-opacity duration-200 hover:opacity-90"
            />
            <img
              src={pitchsmartLogo}
              alt="MLB Pitch Smart"
              className="h-12 w-auto brightness-0 invert opacity-50 transition-opacity duration-200 hover:opacity-90"
            />
            <img
              src={rapsodoLogo}
              alt="Rapsodo"
              className="h-7 w-auto brightness-0 invert opacity-50 transition-opacity duration-200 hover:opacity-90"
            />
          </div>
        </div>
      </section>

      {/* Beta Signup */}
      <section ref={formRef} className="relative z-10 px-6 py-20">
        <div className="mx-auto max-w-2xl">
          <div className="mb-12 text-center">
            <h2 className="font-display mb-4 text-4xl font-bold uppercase tracking-wide md:text-5xl">
              Join the<br />
              <span className="text-primary">Founding Coaches</span>
            </h2>
            <p className="leading-relaxed text-muted-foreground">
              We&apos;re hand-selecting a small group of serious coaches to become
              Founding Members. Spots are limited and acceptance is not guaranteed.
              We&apos;re looking for programs that are ready to use data to develop
              their players. Founding Members lock in at $10/month, billed annually.
            </p>

            <div className="mt-6 flex flex-wrap justify-center gap-3 text-sm">
              {['Locked-in Founding Member pricing', 'Talk directly with the team', 'Shape what gets built', 'High school & travel ball focus'].map(perk => (
                <span key={perk} className="flex items-center gap-1.5 rounded-full border border-border/50 px-3 py-1 text-xs text-muted-foreground">
                  <span className="text-primary">✓</span> {perk}
                </span>
              ))}
            </div>
          </div>

          <BetaSignupForm />
        </div>
      </section>

      {/* Footer */}
      <footer className="relative z-10 border-t border-border/20 px-6 py-8 text-center text-sm text-muted-foreground">
        <p>
          © 2025 All Nine Sports · Built for the serious game. ·{' '}
          <Link to="/support" className="text-primary no-underline hover:underline">
            Support
          </Link>{' '}
          ·{' '}
          <Link to="/privacy" className="text-primary no-underline hover:underline">
            Privacy
          </Link>
        </p>
      </footer>
    </div>
  )
}

function FeatureCard({ label, title, description, cta, href, live, icon }) {
  return (
    <div className="group relative overflow-hidden rounded-2xl border border-border/40 bg-card p-7 transition-all duration-300 hover:border-primary/30 hover:shadow-[0_0_50px_oklch(0.83_0.17_86_/_0.06)]">
      <div className="absolute inset-x-0 top-0 h-px bg-primary opacity-0 transition-opacity duration-300 group-hover:opacity-100" />

      <div className="mb-5 flex h-11 w-11 items-center justify-center rounded-xl bg-primary/10 text-primary">
        {icon}
      </div>

      <p className="mb-1.5 text-xs font-bold tracking-widest text-primary/60">{label}</p>
      <h3 className="font-display mb-3 text-2xl font-bold uppercase">{title}</h3>
      <p className="mb-6 text-sm leading-relaxed text-muted-foreground">{description}</p>

      {live ? (
        <Link
          to={href}
          className="inline-flex items-center gap-1 text-sm font-semibold text-primary no-underline transition-all hover:gap-2"
        >
          {cta}
        </Link>
      ) : (
        <span className="inline-flex items-center rounded-full border border-border/40 px-3 py-1 text-xs text-muted-foreground">
          {cta}
        </span>
      )}
    </div>
  )
}

function MlbIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round">
      <circle cx="12" cy="12" r="10" />
      <path d="M8.5 8.5c1.5 1.5 3 2.5 3.5 3.5s2-2 3.5-3.5M8.5 15.5c1.5-1.5 2.5-3 3.5-3.5s2 2 3.5 3.5" />
    </svg>
  )
}

function BullpenIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round">
      <circle cx="12" cy="12" r="10" />
      <circle cx="12" cy="12" r="4" />
      <line x1="12" y1="2" x2="12" y2="8" />
      <line x1="12" y1="16" x2="12" y2="22" />
      <line x1="2" y1="12" x2="8" y2="12" />
      <line x1="16" y1="12" x2="22" y2="12" />
    </svg>
  )
}

function ShieldIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 22s8-3.5 8-10V5l-8-3-8 3v7c0 6.5 8 10 8 10z" />
      <polyline points="8 12 10.5 12 12 9.5 13.5 14 15 12 16 12" />
    </svg>
  )
}

function StatsIcon() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <polyline points="22 12 18 8 13 13 9 9 2 16" />
      <line x1="2" y1="20" x2="22" y2="20" />
    </svg>
  )
}
