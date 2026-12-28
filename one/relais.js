// A touch screen has no mouse to start a card. There one card plays at a time: the one that is whole in sight, its title included, and the nearest to the middle of the screen.
// When another one takes over it stops where it is. Once it is out of sight its picture comes back, and it will play again. What is over leaves its turn to the next card in sight that has not played.
// A card is { e: its element, joue(): it starts, or goes on, arrete(): it stops where it is, oublie(): its picture comes back, boucle: it plays again and again }. ajoute gives it bout(), to be called when it is over
const BARRE = 52, ENTIER = .92, MARGE = 60, DELAI = 160      // the menu, how much of a card must be in sight, how much nearer to the middle the next one must be, and for how long, so that a card that only goes by does not start
export default function relais() {
  const L = []; let la = null, veut = null, id = 0, prevu = 0
  const mesure = c => { const r = c.e.getBoundingClientRect(), H = innerHeight, zone = H - BARRE, vu = Math.min(r.bottom, H) - Math.max(r.top, BARRE); c.vu = r.width ? Math.max(0, vu) / Math.min(r.height, zone) : 0; c.entier = c.vu >= ENTIER && (r.top > BARRE - 10 || r.height > zone); c.loin = Math.abs((r.top + r.bottom) / 2 - (H + BARRE) / 2) }
  function meilleure() {
    L.forEach(mesure); let m = null; for (const c of L) if (c.entier && !c.fini && (!m || c.loin < m.loin)) m = c
    return m && la && la !== m && !la.fini && la.entier && m.loin > la.loin - MARGE ? la : m || la
  }
  function choisit() {
    prevu = 0; const m = meilleure(); for (const c of L) if (!c.vu && c.touche) { if (c === la) la = null; c.arrete(); c.oublie(); c.touche = c.fini = false }
    if (la && la.vu < .3) { la.arrete(); la = null }
    if (m === veut) return; veut = m; clearTimeout(id); if (m && m !== la) id = setTimeout(() => { veut = null; const n = meilleure(); if (n !== m) return choisit(); la?.arrete(); la = m; m.touche = true; m.joue() }, DELAI)
  }
  const bientot = () => { prevu ||= setTimeout(choisit, 80) }
  addEventListener('scroll', bientot, { passive: true }); addEventListener('resize', bientot)
  return { ajoute(c) { c.bout = () => { c.fini = true; if (la === c) { if (!c.boucle) la = null; veut = null; bientot() } }; L.push(c); bientot() }, get la() { return la }, L }
}
