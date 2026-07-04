import { useEffect, useState } from 'react'
import { useContent } from '../cms'

export default function Hero() {
  const { hero } = useContent()
  const [heroVisible, setHeroVisible] = useState(false)

  useEffect(() => {
    const onScroll = () => {
      if (window.scrollY > 100) {
        setHeroVisible(true)
      }
    }
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <header id="top" className="hero">
      <video
        className="hero-video"
        src="/hero.mp4"
        autoPlay
        muted
        loop
        playsInline
        preload="metadata"
      />
      <div className="hero-overlay" />

      <div className={`wrap hero-content ${heroVisible ? 'visible' : ''}`}>
        <p className="eyebrow">{hero.eyebrow}</p>
        <h1>{hero.title} <span className="accent">{hero.titleAccent}</span></h1>
        <p className="hero-lead">{hero.lead}</p>
        <div className="hero-actions">
          <a href="#empreendimentos" className="btn btn-primary">{hero.primaryCta}</a>
          <a href="#contato" className="btn btn-ghost">{hero.ghostCta}</a>
        </div>
      </div>

      <div className="scroll-cue">
        <span>Role</span>
        <span>↓</span>
      </div>
    </header>
  )
}
