import { createContext, useContext, useEffect, useState } from 'react'

// Copy is managed in the Claude CMS. These defaults are the fallback if the
// CMS is unreachable — the site always renders.
const CMS_URL =
  import.meta.env.VITE_CMS_URL ||
  (import.meta.env.DEV ? 'http://localhost:3040' : 'https://claude-cms-brown.vercel.app')
const SITE_SLUG = 'construction-adler-game'

export const DEFAULTS = {
  meta: {
    title: 'Adler Incorporadora — Realizando o sonho de morar bem',
    description:
      'Incorporadora com qualidade, evolução e comprometimento em cada empreendimento — do terreno ao acabamento final, em São Paulo.',
    keyphrase: 'incorporadora',
  },
  nav: {
    links: [
      { label: 'Empreendimentos', href: '#empreendimentos' },
      { label: 'História', href: '#historia' },
      { label: 'Jogo', href: '#jogo' },
      { label: 'Empresa', href: '#empresa' },
    ],
    cta: 'Contato',
  },
  hero: {
    eyebrow: 'Adler Incorporadora',
    title: 'Realizando o sonho de',
    titleAccent: 'morar bem',
    lead: 'Qualidade, evolução e comprometimento em cada empreendimento — do terreno ao acabamento final, com a tranquilidade e a segurança que sua família merece.',
    primaryCta: 'Ver empreendimentos',
    ghostCta: 'Fale conosco',
  },
  values: {
    eyebrow: 'Nosso objetivo',
    title: 'Melhorar a sua qualidade de vida',
    text: 'Realizamos o seu sonho de morar com tranquilidade, segurança e felicidade.',
    items: [
      { ico: '◆', title: 'Qualidade', text: 'Priorizamos a qualidade desde a escolha do terreno até o acabamento final do imóvel, visando a satisfação dos nossos clientes.' },
      { ico: '↗', title: 'Evolução', text: 'Processos de melhoria contínua em técnicas construtivas e no desenvolvimento do nosso capital humano.' },
      { ico: '✓', title: 'Comprometimento', text: 'Comprometidos com o resultado final, com o cumprimento de prazos e das metas estabelecidas.' },
    ],
  },
  empreendimentos: {
    eyebrow: 'Conheça todos os nossos',
    title: 'Empreendimentos',
    text: 'Projetos pensados para quem busca conforto, segurança e contato com a natureza.',
    items: [
      { name: 'Califórnia Residencial', city: 'Condomínio residencial', img: 'https://www.adlerincorporadora.com.br/wp-content/uploads/2018/02/Adler-Incorporadora_California-Residencial-768x512.png', soon: false },
      { name: 'Flórida Residencial', city: 'Condomínio residencial', img: 'https://www.adlerincorporadora.com.br/wp-content/uploads/2022/02/Adler_Empreendimentos_Florida-Residencial-768x512.jpg', soon: false },
      { name: 'Reserva Ilhas Açores', city: 'Eco condomínio', img: 'https://www.adlerincorporadora.com.br/wp-content/uploads/2022/02/Adler_Empreendimentos_Ilha-Acores-768x512.jpg', soon: false },
      { name: 'Reserva Munique Eco Club', city: 'Eco club', img: 'https://www.adlerincorporadora.com.br/wp-content/uploads/2022/02/Adler-Empreendimentos_Munique-768x512.jpg', soon: false },
      { name: 'Condomínio Green Life', city: 'Vida ao ar livre', img: 'https://www.adlerincorporadora.com.br/wp-content/uploads/2024/02/Adler.jpg', soon: false },
      { name: 'Residencial Maranello', city: 'Condomínio residencial', img: 'https://www.adlerincorporadora.com.br/wp-content/uploads/2025/04/Adler-Residencial-Maranello_previa-maranello-1-768x513.jpg', soon: false },
      { name: 'Reserva Algarve Eco Club', city: 'Eco club', img: 'https://www.adlerincorporadora.com.br/wp-content/uploads/2022/02/Adler-Empreendimentos_Algarve-768x513.jpg', soon: true },
    ],
  },
  historia: {
    eyebrow: 'Nossa história',
    title: 'Construindo confiança, entrega após entrega',
    paragraphs: [
      'A Adler Incorporadora nasceu do compromisso de transformar terrenos em lares — unindo técnica construtiva, planejamento e cuidado com cada detalhe. Ao longo dos anos, evoluímos em processos e pessoas para entregar empreendimentos que valorizam quem mora e a região onde estão.',
      'Cada projeto carrega a mesma promessa: qualidade do terreno ao acabamento, prazos cumpridos e a tranquilidade de morar bem.',
    ],
    stats: [
      { value: '7+', label: 'Empreendimentos' },
      { value: '100%', label: 'Foco em qualidade' },
      { value: '∞', label: 'Compromisso' },
    ],
  },
  game: {
    eyebrow: 'Enquanto você decide',
    title: 'Excavator Rally',
    text: 'Um joguinho da casa: pilote a escavadeira por terrenos variados, salte nas rampas e bata o tempo da medalha. 🏗️',
  },
  contato: {
    eyebrow: 'Contato',
    title: 'Vamos realizar o seu sonho',
    text: 'Entre em contato para conhecer nossos empreendimentos e tirar suas dúvidas. Nossa equipe está pronta para ajudar.',
    phone: '11 97679-1667',
    email: 'contato@adlerincorporadora.com.br',
    location: 'São Paulo · SP',
  },
  footer: {
    copyright: '© 2026 Adler Incorporadora — Realizando o sonho de morar bem.',
  },
}

const ContentContext = createContext(DEFAULTS)

export function ContentProvider({ children }) {
  const [content, setContent] = useState(DEFAULTS)

  useEffect(() => {
    const isPreview = new URLSearchParams(window.location.search).get('cmsPreview') === '1'
    fetch(`${CMS_URL}/api/content/${SITE_SLUG}${isPreview ? '?draft=1' : ''}`)
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (!data || !data.hero) return // CMS empty/unreachable -> keep defaults
        setContent(data)
        if (data.meta?.title) document.title = data.meta.title
        if (data.meta?.description) {
          document
            .querySelector('meta[name="description"]')
            ?.setAttribute('content', data.meta.description)
        }
      })
      .catch(() => {})
  }, [])

  return <ContentContext.Provider value={content}>{children}</ContentContext.Provider>
}

export const useContent = () => useContext(ContentContext)
