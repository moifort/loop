// « 8 hours »: One on its charger, again and again as long as the card is in sight. The ring on the floor, the battery and the hours fill up together, glow once they are full, then run down.
// No 3D here: One is a picture, the green of its battery another one (source/cartes/images.mjs, which gives PILE), and the ring and the waves are worked out from the same camera, VUE. A few flat shapes a picture, on a phone too
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u) }, rad = Math.PI / 180
const L = 1000, H = 760, VUE = { c: [0, 0, 330], az: -72, el: 19, h: 1600 }, PILE = [453.3, 454.7, 65.3, 46], RJ = 640, VERT = '#1fcf74'      // VUE: `autonomie` in cartes.js. PILE: where the battery is on the picture. RJ, VERT: the ring of the film (one.js)
const PLEIN = 4.6, TENU = 6.6, VIDE = 7.5      // full, how long it stays so, empty again (seconds)
const PRET = PLEIN + .3      // on a touch screen a card that waits is full: it says 8 hours, and its battery runs down first when its turn comes
const sol = (() => {      // a point of the floor on the picture
  const A = VUE.az * rad, E = VUE.el * rad, d = VUE.h / 2 / Math.tan(12 * rad), F = H / 2 / Math.tan(12 * rad), v = [Math.cos(A) * Math.cos(E), Math.sin(A) * Math.cos(E), Math.sin(E)], r = [-Math.sin(A), Math.cos(A)], h = [-Math.cos(A) * Math.sin(E), -Math.sin(A) * Math.sin(E), Math.cos(E)]
  return (x, y) => { const z = 5 - VUE.c[2], k = F / (d - x * v[0] - y * v[1] - z * v[2]); return [L / 2 + k * (x * r[0] + y * r[1]), H / 2 - k * (x * h[0] + y * h[1] + z * h[2])] }
})()
const image = async src => { const i = new Image(); i.src = src; await i.decode(); return i }

export default async function autonomie(li, relais) {      // relais: on a touch screen it waits for its turn (relais.js)
  const [nu, pile] = await Promise.all(['images/autonomie-nu.webp', 'images/autonomie-pile.webp'].map(image)), i = li.querySelector('i'), heures = li.querySelector('em'), toile = document.createElement('canvas'), x = toile.getContext('2d'); let k = 0, t = relais ? PRET : 0, avant = 0, id = 0, dite = -1, monte = !relais
  const mot = heures.nextSibling, plusieurs = mot.data, seule = plusieurs.replace(/s(?=\.)/, '')      // 0 heure, 1 heure, 2 heures; 0 hours, 1 hour
  function bande(cx, a, b, part, o, couleur = VERT) {      // a part of a flat ring on the floor, from its back and clockwise, a and b its two edges
    const n = Math.max(2, Math.ceil(120 * part)); x.globalAlpha = o; x.fillStyle = couleur; x.beginPath()
    for (const [r, s] of [[a, 1], [b, -1]]) for (let j = 0; j <= n; j++) { const w = .75 * Math.PI - 2 * Math.PI * part * (s > 0 ? j : n - j) / n; x.lineTo(...sol(cx + r * Math.cos(w), r * Math.sin(w))) }
    x.fill()
  }
  function dessine() {
    const j = t < PLEIN ? sm(0, PLEIN, t) : 1 - sm(TENU, VIDE, t), plein = sm(PLEIN - .5, PLEIN + .25, t) * (1 - sm(TENU - .1, TENU + .4, t)), passe = sm(0, .5, t) * (1 - sm(PLEIN - .3, PLEIN + .5, t)), bat = .5 - .5 * Math.cos((t - PLEIN + .25) * Math.PI * 2 / 1.1), lueur = plein * (.6 + .4 * bat)
    x.setTransform(k, 0, 0, k, 0, 0); x.clearRect(0, 0, L, H)
    bande(0, RJ - 7, RJ + 7, 1, .8, '#cdd3db')
    for (let n = 0; n < 4 && passe; n++) { const u = (t / 2.6 + n / 4) % 1, r = 90 + 500 * u; bande(-60, .94 * r, r, 1, passe * .75 * (1 - u) ** 1.5 * Math.min(1, u * 8)) }      // the current passes
    if (j > .002) for (const [l, o] of [[9, 1], [20, .2], [38, .1], [62, .11 * lueur], [96, .08 * lueur]]) if (o) bande(0, RJ - l, RJ + l, j, o)
    x.globalAlpha = 1; x.drawImage(nu, 0, 0, L, H)
    const [X, Y, l, h] = PILE, halo = .3 * passe * j + .75 * lueur; if (halo > .01) { const g = x.createRadialGradient(X + l / 2, Y + h / 2, 8, X + l / 2, Y + h / 2, 95); g.addColorStop(0, '#36f39a'); g.addColorStop(.4, '#36f39a66'); g.addColorStop(1, '#36f39a00'); x.globalAlpha = halo; x.fillStyle = g; x.fillRect(X - 70, Y - 80, l + 140, h + 160) }
    if (j > .002) { x.globalAlpha = 1; x.drawImage(pile, 0, pile.height * (1 - j), pile.width, pile.height * j, X, Y + h * (1 - j), l, h * j) }      // from the bottom up
    x.globalAlpha = 1; const n = Math.round(heures.dataset.n * j); if (n !== dite) { heures.textContent = dite = n; mot.data = n === 1 || !n && !window.__EN ? seule : plusieurs }
  }
  function mesure() { k = Math.min(1.5, Math.max(i.clientWidth / L, i.clientHeight / H) * devicePixelRatio); toile.width = Math.round(L * k); toile.height = Math.round(H * k); dessine() }
  const boucle = T => { t += Math.min(.05, (T - avant) / 1000); if (t >= VIDE + .3) { t = 0; monte = true } else if (t >= TENU && monte) { monte = false; carte.bout?.() } avant = T; dessine(); id = requestAnimationFrame(boucle) }, arrete = () => { cancelAnimationFrame(id); id = 0 }, joue = () => { if (!id) { if (relais && t === PRET) t = TENU; avant = performance.now(); id = requestAnimationFrame(boucle) } }, oublie = () => { arrete(); monte = !relais; t = relais ? PRET : 0; dessine() }, carte = { e: li, boucle: true, joue, arrete, oublie }
  mesure(); i.querySelector('img').after(toile); i.classList.add('vit'); new ResizeObserver(mesure).observe(i)
  if (!relais) new IntersectionObserver(l => { const r = l.at(-1).intersectionRatio; if (r >= .5) joue(); else if (!r) oublie() }, { threshold: [0, .5] }).observe(li)      // it starts from empty when the card comes in
  return carte
}
