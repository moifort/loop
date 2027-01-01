// The wires: their colours, their list, and how to write them. Shared by the robot and by the page of details
import { FICHES } from './fiches.js'
export const COULEURS = { rouge: '#d0201d', noir: '#141518', blanc: '#f0efec', jaune: '#f3c516', orange: '#ff7000', bleu: '#1f62c9', vert: '#2c9a4b', etain: '#c4c6ca', gaine: '#17181b' }
export let FILS = { noms: {}, fils: [] }
export const charge = async () => { FILS = await (await fetch('fils.json')).json() }
export const nb = (x, d = 2) => x.toLocaleString('fr-FR', { maximumFractionDigits: d }), long = m => m < 1 ? `${Math.round(m * 100)} cm` : `${nb(m)} m`, amp = a => a === 0 ? '–' : a < .1 ? `${Math.round(a * 1000)} mA` : `${nb(a)} A`
export const teinte = c => COULEURS[c] || (c === 'USB' ? '#3b3e45' : c.startsWith('patte') ? COULEURS.etain : '#999'), el = (n, t, c) => { const e = document.createElement(n); if (t != null) e.textContent = t; if (c) e.className = c; return e }, puce = c => { const i = el('i', null, 'c'); i.style.background = teinte(c); return i }
export const vers = r => { const k = r.split('.')[0]; for (const i in FICHES) if (FICHES[i].r.includes(k)) return i; return null }, nomDe = r => FILS.noms[r.split('.')[0]] || r
