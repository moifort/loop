// The gallery at home: one card at a time, and each plays its scene (cartes.js) when it comes to the middle. The bar under it says where we are, how long is left, and stops it.
// As soon as the gesture is over the next one comes, and after the last the first again, as long as half of it is in sight. With reduced motion nothing moves alone: the pictures, the dots and the finger remain
const DUREE = 900, REPOS = .3, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), doucement = u => u < .5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2
export default function galerie(G, { doux, cartes, nom, tour: relais }) {      // relais: on a touch screen it waits for its turn (relais.js)
  const bande = G.querySelector('.bande'), L = [...G.querySelectorAll('li')], N = L.map(nom), points = G.querySelector('.points'), bouton = G.querySelector('.lecture'), fin = L.length - 1, en = window.__EN
  let V = null, i = 0, montre = -1, joue = !doux, vu = false, lu = false, attend = false, tour = 0, anim = 0, repos = 0      // i: the card that plays. lu: it has started. attend: its gesture is over, but a finger holds the cards
  const D = L.map((li, n) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', li.querySelector('b').textContent.replace(/\.$/, '')); b.append(document.createElement('i')); b.addEventListener('click', () => { joue = !doux; va(n) }); points.append(b); return b })

  /* ---------- where the cards are ---------- */
  const pas = () => L[1].offsetLeft - L[0].offsetLeft, ou = () => bande.scrollLeft / pas()
  function suit() {
    const p = ou(), n = clamp(Math.round(p), 0, fin); L.forEach((li, k) => { const e = clamp(k - p, -1, 1).toFixed(3); if (li.e !== e) li.style.setProperty('--e', li.e = e) })
    if (n !== montre) { D[montre]?.removeAttribute('aria-current'); D[montre = n].setAttribute('aria-current', 'true'); for (let k = n - 1; k <= n + 2; k++) if (L[k]) L[k].querySelector('img').loading = 'eager' }
  }
  function pose() { const p = ou(), n = Math.round(p); if (anim || Math.abs(p - n) > .02) return; if (n !== i) arrive(n); else if (attend) suite() }      // the cards have stopped, one is in the middle
  const lache = () => { if (anim) { cancelAnimationFrame(anim); anim = 0; bande.style.scrollSnapType = '' } }
  function va(n) {
    lache(); const x0 = bande.scrollLeft, x1 = n * pas(), t0 = performance.now(), T = DUREE + 200 * Math.max(0, Math.abs(x1 - x0) / pas() - 1); if (doux || Math.abs(x1 - x0) < 2) { bande.scrollLeft = x1; return arrive(n) }
    bande.style.scrollSnapType = 'none'; anim = requestAnimationFrame(function k(t) { const u = clamp((t - t0) / T, 0, 1); bande.scrollLeft = x0 + (x1 - x0) * doucement(u); if (u < 1) return anim = requestAnimationFrame(k); lache(); arrive(n) })
  }
  bande.addEventListener('scroll', () => { suit(); clearTimeout(repos); repos = setTimeout(pose, 120) }, { passive: true })
  for (const e of ['wheel', 'touchstart', 'pointerdown']) bande.addEventListener(e, a => { if (e !== 'wheel' || Math.abs(a.deltaX) > Math.abs(a.deltaY)) lache() }, { passive: true })
  L.forEach((li, n) => li.addEventListener('click', () => { if (n !== montre) va(n) }))      // the edge of the next one is a way to it
  points.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d && D[montre + d]) { e.preventDefault(); D[montre + d].focus(); D[montre + d].click() } })
  let large = bande.clientWidth; new ResizeObserver(() => { if (bande.clientWidth !== large) { large = bande.clientWidth; lache(); bande.scrollLeft = i * pas(); suit() } }).observe(bande)

  /* ---------- what plays ---------- */
  const marche = () => joue && vu
  function etat() {
    G.classList.toggle('arret', !marche()); const m = joue ? 'pause' : 'lire'; if (bouton.dataset.mode === m) return
    bouton.dataset.mode = m; bouton.setAttribute('aria-label', { pause: en ? 'Pause' : 'Mettre en pause', lire: en ? 'Play' : 'Lire' }[m])
  }
  function arrive(n) { i = n; tour++; lu = attend = false; for (const d of D) d.classList.remove('court'); N.forEach((a, k) => { if (k !== n) V?.ferme(a) }); suit(); etat(); if (marche()) debut() }
  async function debut() {
    const k = ++tour, n = i; lu = true
    let s; try { V ??= await cartes(); s = await V.lance(N[n], () => k === tour) } catch { /* the picture stays */ }
    if (k !== tour) return; D[n].style.setProperty('--s', (s || 3) + REPOS + 's'); D[n].classList.add('court'); V?.pause(!marche()); V?.chauffe(N[n < fin ? n + 1 : 0]).catch(() => {})
  }
  function suite() { attend = false; va(i < fin ? i + 1 : 0) }
  function bout(k) { if (k !== tour || anim) return; if (V?.joue || !marche()) return setTimeout(bout, 60, k); if (Math.abs(ou() - i) > .02) attend = true; else suite() }      // the dot is full: never before the gesture is over, on a slow machine it comes after
  points.addEventListener('animationend', () => bout(tour))
  function reprend() { etat(); if (!marche()) V?.pause(true); else if (lu) V?.pause(false, N[i]); else debut() }
  bouton.addEventListener('click', () => { joue = !joue; reprend() })
  const oublie = () => { if (lu) { lu = false; tour++; D[i].classList.remove('court'); V?.ferme(N[i]) } }, voit = v => { if (v !== vu) { vu = v; reprend() } }      // oublie: out of sight, this card will start again
  if (!relais) new IntersectionObserver(l => { const r = l.at(-1).intersectionRatio; if (!r) oublie(); voit(r >= .5) }, { threshold: [0, .5] }).observe(bande)
  suit(); etat(); return { e: bande, boucle: true, joue: () => voit(true), arrete: () => voit(false), oublie }
}
