import { useState } from 'react'
import { useAutoAnimate } from '@formkit/auto-animate/react'
import Game from '../game/Game'
import { useContent } from '../cms'

/* ---------------- Values ---------------- */
export function Values() {
  const { values } = useContent()
  const [valuesRef] = useAutoAnimate()
  return (
    <section id="empresa" className="section alt">
      <div className="wrap">
        <div className="section-head">
          <p className="eyebrow">{values.eyebrow}</p>
          <h2>{values.title}</h2>
          <p>{values.text}</p>
        </div>
        <div className="values-grid" ref={valuesRef}>
          {values.items.map((v) => (
            <div key={v.title} className="value-card">
              <div className="ico">{v.ico}</div>
              <h3>{v.title}</h3>
              <p>{v.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

/* ---------------- Empreendimentos ---------------- */
export function Empreendimentos() {
  const { empreendimentos } = useContent()
  const [empRef] = useAutoAnimate()
  return (
    <section id="empreendimentos" className="section">
      <div className="wrap">
        <div className="section-head">
          <p className="eyebrow">{empreendimentos.eyebrow}</p>
          <h2>{empreendimentos.title}</h2>
          <p>{empreendimentos.text}</p>
        </div>
        <div className="emp-grid" ref={empRef}>
          {empreendimentos.items.map((e) => (
            <div key={e.name} className="emp-card">
              <img src={e.img} alt={e.name} className="emp-bg" />
              {e.soon && <span className="emp-badge">Em breve</span>}
              <div className="emp-body">
                <h3>{e.name}</h3>
                <span>{e.city}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

/* ---------------- História (second video) ---------------- */
export function Historia() {
  const { historia } = useContent()
  return (
    <section id="historia" className="section alt">
      <div className="wrap historia-grid">
        <div>
          <video
            className="historia-video"
            src="/historia.mp4"
            autoPlay
            muted
            loop
            playsInline
            controls
            preload="metadata"
          />
        </div>
        <div className="historia-text">
          <p className="eyebrow">{historia.eyebrow}</p>
          <h2>{historia.title}</h2>
          {historia.paragraphs.map((p, i) => (
            <p key={i}>{p}</p>
          ))}
          <div className="historia-stats">
            {historia.stats.map((s) => (
              <div className="stat" key={s.label}>
                <strong>{s.value}</strong>
                <span>{s.label}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  )
}

/* ---------------- Game ---------------- */
export function GameSection() {
  const { game } = useContent()
  return (
    <section id="jogo" className="section game-section">
      <div className="wrap">
        <div className="section-head">
          <p className="eyebrow">{game.eyebrow}</p>
          <h2>{game.title}</h2>
          <p>{game.text}</p>
        </div>
        <div>
          <div className="game-frame">
            <Game />
          </div>
        </div>
      </div>
    </section>
  )
}

/* ---------------- Contato ---------------- */
export function Contato() {
  const { contato } = useContent()
  const [sent, setSent] = useState(false)
  return (
    <section id="contato" className="section navy">
      <div className="wrap contato-grid">
        <div className="contato-info">
          <p className="eyebrow">{contato.eyebrow}</p>
          <h2>{contato.title}</h2>
          <p>{contato.text}</p>
          <div className="contact-item"><span className="ico">📞</span> {contato.phone}</div>
          <div className="contact-item"><span className="ico">✉️</span> {contato.email}</div>
          <div className="contact-item"><span className="ico">📍</span> {contato.location}</div>
        </div>
        <div>
          <form
            className="contato-form"
            onSubmit={(e) => { e.preventDefault(); setSent(true) }}
          >
            <input type="text" placeholder="Seu nome" required aria-label="Seu nome" />
            <input type="email" placeholder="Seu email" required aria-label="Seu email" />
            <input type="tel" placeholder="DDD + Seu telefone" aria-label="Seu telefone" />
            <textarea placeholder="Escreva sua mensagem" aria-label="Sua mensagem" />
            <button type="submit" className="btn btn-primary" style={{ justifyContent: 'center' }}>
              {sent ? '✓ Mensagem enviada!' : 'Enviar'}
            </button>
          </form>
        </div>
      </div>
    </section>
  )
}

/* ---------------- Footer ---------------- */
export function Footer() {
  const { footer } = useContent()
  return (
    <footer className="footer">
      <div className="wrap">
        <div className="socials">
          <a href="#" aria-label="Facebook">f</a>
          <a href="#" aria-label="Instagram">◎</a>
          <a href="#" aria-label="LinkedIn">in</a>
        </div>
        <p>{footer.copyright}</p>
      </div>
    </footer>
  )
}
