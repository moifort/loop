// The film is over and the visitor is still on the first screen: after a while One does something for them, on its own, then goes back to where it was, its hand over the sink. A tap on it gets the next one at once.
// Each scene starts and ends at rest. It is a function of its own time only: the angles of the joints (absolute, like the film's), how far the base backs off and turns, and where the ball is.
// The angles were picked on the page, in landscape and upright: the hand stays under the menu, off the tap and the worktop, the elbow within its 135 degrees and the wrist under 100
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u) }, lerp = (a, b, u) => a + (b - a) * u, TAU = 2 * Math.PI
const G = 7000      // mm/s2, as in the fall of the opening
const FONDU = .35      // seconds: the page is scrolled, whatever One was doing goes away while it starts to fold

export default function veille({ R, piste, bras, prise }) {      // R: the angles at rest. prise(q): where the grip is, in One's own frame
  const trajet = (s, k) => { const f = {}; for (const j in k) f[j] = piste([0, R[j]], ...k[j], [s, R[j]]); return t => { const q = { ...R }; for (const j in f) q[j] = f[j](t); return q } }

  /* it waves: the elbow down, the hand up, the fingers wide open. The forearm leads, the wrist follows a little later */
  const leve = trajet(5.4, { j1: [[1.1, 9], [4, 9]], j2: [[1, 20], [4.1, 20]], j3: [[1.15, 46], [4, 46]], j4: [[1.1, -124], [4.05, -124]], j5: [[1.2, -8], [4, -8]], j6: [[.95, 0], [4.2, 0]], j7: [[.8, 88], [4.3, 88]] })
  const coucou = { s: 5.4, q(t) { const q = leve(t), e = sm(.95, 1.35, t) * (1 - sm(3.7, 4.15, t)), w = TAU * 1.55 * (t - .95); q.j4 += 10 * e * Math.sin(w); q.j5 += 27 * e * Math.sin(w - .7); return q } }

  /* it looks at whoever is there: the arm lifts the camera of the hand over the S and turns it to the visitor. The head leans to one side, to the other, bends down closer, blinks twice, and goes back to work */
  const voit = trajet(7.4, {
    j1: [[1.2, 4], [3, 4], [3.8, 12], [5.2, 12]], j2: [[1.15, 50], [5.5, 50]], j3: [[1.2, -5], [3, -5], [3.8, 14], [5.3, 14]], j4: [[1.2, -60], [3, -60], [3.8, -56], [5.3, -56]], j5: [[1.25, 78], [3, 78], [3.8, 60], [5.3, 60]],
    j6: [[1.15, 0], [1.4, 0], [1.75, 27], [2.15, 27], [2.6, -27], [3.05, -27], [3.7, 0], [5.4, 0]], j7: [[1.1, 74], [4.05, 74], [4.17, 4], [4.31, 74], [4.45, 74], [4.57, 4], [4.71, 74], [6.2, 74]] })
  const regard = { s: 7.4, q: voit }

  /* the ball of the opening is back: it falls from above, One catches it, throws it up and catches it again, twice, then sends it out of the picture */
  const T1 = 1.35, VOLS = [[1.95, 2.8], [3.4, 4.35]], ENVOI = 5, S3 = 7.4      // the first catch, the two throws (from, to), the last one
  const haut = (() => {      // how high the hand is: it gives way under the ball, dips, then pushes
    const k = [[0, 1255], [T1 - .12, 1270], [T1 + .22, 1185]]; for (const [a, b] of VOLS) k.push([a - .22, 1170], [a, 1262], [a + .2, 1296], [b - .1, 1275], [b + .22, 1180]); k.push([ENVOI - .26, 1148], [ENVOI, 1270], [ENVOI + .22, 1330], [ENVOI + 1.1, 1318], [S3, 1300]); return piste(...k)
  })()
  const tend = t => { const a = sm(0, 1.05, t) * (1 - sm(6.1, S3, t)), z = haut(t), I = { ...bras({ r: 690, z, f: -86 }), j2: 26, j6: 0 }, q = { ...R }; for (const j in I) q[j] = lerp(R[j], I[j], a); q.j1 = 6 * a; return q }
  const doigts = piste([0, R.j7], [.8, 88], [T1 - .02, 88], [T1 + .12, 63], ...VOLS.flatMap(([a, b]) => [[a - .08, 63], [a + .05, 88], [b - .02, 88], [b + .12, 63]]), [ENVOI - .06, 63], [ENVOI + .06, 88], [6.2, 88], [S3, R.j7])
  let vols = null
  const prepare = () => { const p = t => prise(jongle.q(t)), v = (a, b) => ({ a, b, A: p(a), B: p(b) }); return vols = [{ a: T1 - .75, b: T1, chute: true, B: p(T1) }, ...VOLS.map(l => v(...l)), { a: ENVOI, b: ENVOI + 1, A: p(ENVOI), part: 3600 }] }
  const jongle = {
    s: S3, q: t => { const q = tend(t); q.j7 = doigts(t); return q },
    balle(t) {      // null: not there. 1: in the hand. Otherwise where it is, in One's frame
      if (t < T1 - .75 || t > ENVOI + 1) return null; for (const v of vols || prepare()) if (t >= v.a && t < v.b) {
        const x = t - v.a, d = v.b - v.a; if (v.chute) { const y = v.b - t; return [v.B[0], v.B[1], v.B[2] + 900 * y + G / 2 * y * y] }
        if (v.part) return [v.A[0] - 60 * x, v.A[1], v.A[2] + v.part * x - G / 2 * x * x]
        return [lerp(v.A[0], v.B[0], x / d), lerp(v.A[1], v.B[1], x / d), v.A[2] + (v.B[2] - v.A[2]) * x / d + G / 2 * x * (d - x)]
      } return 1
    } }

  /* it dances: one beat every .52 s, the S from side to side, the arm the other way, the fingers clap, the base backs off from the sink and wiggles */
  const TEMPS = .52, S4 = 1 + 12 * TEMPS + 1.1, debout = trajet(S4, { j2: [[1, 14], [S4 - 1.1, 14]], j3: [[1, 47], [S4 - 1.1, 47]], j4: [[1, -122], [S4 - 1.1, -122]], j5: [[1, -4], [S4 - 1.1, -4]], j6: [[1, 0], [S4 - 1.1, 0]], j7: [[1, 70], [S4 - 1.1, 70]] })
  const danse = {
    s: S4, q(t) {
      const q = debout(t), e = sm(.7, 1.2, t) * (1 - sm(S4 - 1.5, S4 - .8, t)), w = Math.PI * (t - 1) / TEMPS, b = Math.sin(w), c = .5 - .5 * Math.cos(2 * w), tour = sm(1 + 6 * TEMPS, 1 + 7 * TEMPS, t) * (1 - sm(1 + 10 * TEMPS, 1 + 11 * TEMPS, t))
      q.j1 += 15 * e * b; q.j2 -= 24 * e * Math.sin(w - .35); q.j3 += 7 * e * c; q.j4 -= 12 * e * c; q.j5 += 24 * e * Math.sin(w - .6); q.j6 += (50 * tour + 14) * e * Math.sin(w - .3); q.j7 += e * (18 - 70 * Math.max(0, Math.cos(2 * w)) ** 6); return q
    },
    base(t) { const r = sm(.1, 1, t) * (1 - sm(S4 - 1, S4 - .1, t)), e = sm(1, 1.5, t) * (1 - sm(S4 - 1.6, S4 - 1, t)), w = Math.PI * (t - 1) / TEMPS; return [-62 * r + 14 * e * Math.sin(2 * w), 3.4 * e * Math.sin(w)] } }

  /* it dozes off over the sink: the arm gives way breath after breath, the fingers close. Then it starts, looks left and right, as if nothing had happened */
  const S5 = 9.4, somnole = trajet(S5, {
    j1: [[3.6, -5], [4.7, -5], [4.9, 6], [6.3, 3], [8, 0]], j2: [[3.6, -6], [4.7, -7], [4.95, 0], [5.5, 0], [5.95, 40], [6.45, 40], [7, -12], [7.4, -12], [8.4, 0]], j3: [[1.3, 33], [1.9, 32], [3.2, 37], [3.8, 36], [4.68, 38.5], [4.88, 32], [7.4, 34]],
    j4: [[1.3, -65], [1.9, -67], [3.2, -60], [3.8, -62], [4.68, -58], [4.9, -122], [5.2, -113], [7.4, -113]], j5: [[1.3, 91], [3.2, 86], [4.7, 84], [4.92, 34], [5.25, 58], [7.4, 58]], j6: [[4.68, -90], [5.1, 0], [7.4, 0]], j7: [[1.6, 34], [2.2, 40], [3.2, 12], [4.66, 6], [4.82, 88], [5.7, 80], [7.6, 70]] })
  const sieste = { s: S5, q: somnole }

  const SCENES = { coucou, regard, jongle, danse, sieste }, L = Object.values(SCENES); let n = 0, c = null, t = 0, k = 0
  return {
    SCENES, get la() { return !!c }, get vu() { return n > 0 }, get tour() { return n >= L.length },      // vu: one scene has been seen, tour: all of them
    lance(nom) { c = SCENES[nom] || L[n++ % L.length]; t = 0; k = 1 },
    avance(dt, reste) { if (!c) return; if (reste) t += dt; else k -= dt / FONDU; if (t >= c.s || k <= 0) c = null },      // reste: the visitor is still there
    arrete() { c = null },
    montre(nom, x) { c = SCENES[nom]; t = x; k = 1 },      // from the console and for the checks
    applique(q) { if (!c) return null; const Q = c.q(t), p = sm(0, 1, k), b = c.base?.(t) || [0, 0]; for (const j in R) q[j] += p * (Q[j] - R[j]); return { x: b[0] * p, cap: b[1] * p, balle: c.balle?.(t) ?? null, p } }
  }
}
