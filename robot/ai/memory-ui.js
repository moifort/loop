(() => {
  const M = MemoryLab,
    P = Perception,
    $ = (id) => document.getElementById(id);
  const fmt = (n, d = 1) => n.toFixed(d).replace('.', ',');
  const phases = {
    explorer: [
      'Explorer sans plan',
      'Nano cherche les zones inconnues, puis revient au séjour. Le retour enregistre la carte automatiquement.',
    ],
    memoire: [
      'Carte enregistrée',
      'Les cases vertes ont été vues par le C1. Masquer le décor permet de lire uniquement la carte mémorisée.',
    ],
    navigation: [
      'Rejoindre une pièce',
      'Choisir une destination et refaire le même trajet sans carte pour comparer les détours.',
    ],
    adaptation: [
      'Rejoindre la cuisine',
      'Nano vérifie le passage à chaque trajet. Les obstacles nouveaux sur la carte apparaissent en orange.',
    ],
  };
  for (const [key, d] of Object.entries(M.destinations)) $('destination').add(new Option(d.name, key));
  for (const [key, name] of Object.entries(M.variations))
    if (key !== 'still') $('variation').add(new Option(name, key));
  for (const o of $('speed').options) {
    o.value = o.text;
    o.text = '× ' + o.value;
  }
  const key = 'nano.s.home.c1.v1';
  const reference = M.load(JSON.stringify(memoryData.map));
  let personal = null,
    volatile = false,
    phase,
    m,
    playing = false,
    previous,
    remaining,
    replay = false;
  function read() {
    try {
      const data = localStorage.getItem(key);
      personal = data ? M.load(data) : null;
    } catch {
      personal = null;
    }
  }
  read();
  function save() {
    const raw = M.save(m);
    personal = M.load(raw);
    try {
      localStorage.setItem(key, raw);
      volatile = false;
    } catch {
      volatile = true;
    }
  }
  function download(name, content) {
    const link = document.createElement('a');
    link.download = name;
    link.href = URL.createObjectURL(
      new Blob([content], { type: name.endsWith('csv') ? 'text/csv;charset=utf-8' : 'application/json' }),
    );
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  }
  const c = $('flat').getContext('2d'),
    { box, line, seg, dot, label, furniture, robot } = roomArt(c);
  const { N, pos } = P.grid,
    layer = document.createElement('canvas');
  layer.width = layer.height = N;
  const g = layer.getContext('2d'),
    pixels = g.createImageData(N, N);
  const colors = [
    [236, 238, 238, 255],
    [210, 241, 232, 255],
    [19, 92, 89, 255],
    [207, 89, 28, 255],
  ];
  const area = (grid) => grid.reduce((a, b) => a + Number(b === 1), 0) / 400;
  function draw() {
    const saved = phase === 'memoire',
      grid = saved ? m.memory.grid : m.grid;
    c.setTransform(180, 0, 0, 180, 738, 603);
    c.clearRect(-4.1, -3.35, 8.2, 6.7);
    c.save();
    c.beginPath();
    c.rect(-4.04, -3.29, 8.08, 6.58);
    c.clip();
    for (let i = 0; i < grid.length; i++)
      pixels.data.set(colors[grid[i] === 2 && m.changed.has(i) ? 3 : grid[i]], 4 * i);
    g.putImageData(pixels, 0, 0);
    c.imageSmoothingEnabled = false;
    c.drawImage(layer, -N / 40, -N / 40, N / 20, N / 20);
    if ($('decor').checked) {
      c.globalAlpha = 0.78;
      for (const obj of m.scene.objects) if (obj.kind !== 'person') furniture(obj);
      for (const p of m.walkers) {
        dot(p.x, p.y, 0.2, '#597397', '#263d58');
        dot(p.x, p.y, 0.115, '#fad7b5', '#624c3a');
      }
      c.globalAlpha = 1;
      for (const [name, x, y] of [
        ['Chambre', -1.23, -1.47],
        ['Séjour', -1.68, 1.9],
        ['Cuisine', 1.64, -2.16],
        ['Salle de bains', 1.64, 2.2],
      ]) {
        label(name, x, y, '#485c5d', 0.155);
      }
    }
    for (const i of m.changed) {
      const p = pos(i);
      dot(p.x, p.y, 0.032, '#cf591c');
    }
    const s = m.sample;
    if (s && !saved) {
      if ($('beams').checked) {
        c.beginPath();
        s.lidar.forEach((v, i) => {
          if (v && i % 3 === 0) {
            c.moveTo(s.pose.x + 0.26, s.pose.y);
            c.lineTo(s.pose.x + v.x, s.pose.y + v.y);
          }
        });
        c.lineWidth = 0.009;
        c.strokeStyle = '#008f8760';
        c.stroke();
      }
      for (const k of m.extra.keys()) {
        const p = pos(k);
        dot(p.x, p.y, 0.018, '#135c59');
      }
      line(
        m.trail.map((q) => q.est),
        '#4555cb',
        0.035,
      );
      line([m.est, ...m.path], '#4555cb', 0.026, [0.075, 0.055]);
      if (m.goal) {
        dot(m.goal.x, m.goal.y, 0.105, 'white', '#4555cb', 0.028);
        dot(m.goal.x, m.goal.y, 0.046, '#4555cb');
      }
    }
    if (!saved) robot(m.est, m);
    else {
      dot(m.est.x, m.est.y, 0.07, '#4555cb', 'white', 0.015);
      label('Départ', m.est.x, m.est.y + 0.21, '#4555cb', 0.14);
    }
    c.restore();
    box(0, 0, 8.1, 6.6, 0.02, null, '#3c4a4b', 0.025);
  }
  function render() {
    const saved = phase === 'memoire',
      survey = phase === 'explorer';
    const local = personal && !replay;
    $('source').textContent =
      survey && !m.ok
        ? 'Carte vide au départ · Adhérence normale'
        : !survey && !saved && !m.memory
          ? 'Carte construite pendant le trajet'
          : local
            ? volatile
              ? 'Carte de cette session · Stockage indisponible'
              : 'Votre exploration · Enregistrée sur cet appareil'
            : 'Carte de référence · Exploration simulée fournie';
    $('play').textContent = playing ? 'Pause' : m.done ? 'Rejouer' : m.ticks > 1 ? 'Reprendre' : 'Lancer';
    $('state').textContent = saved
      ? 'Carte au retour de Nano'
      : m.done
        ? m.reason
        : !playing
          ? m.ticks > 1
            ? 'En pause'
            : 'Prêt au départ'
          : !m.path.length
            ? 'Attente · Passage à vérifier'
            : m.returning
              ? 'Retour vers le séjour'
              : survey
                ? 'Exploration en cours'
                : 'En route';
    const rows = [
      ['Temps simulé', fmt(saved ? m.memory.seconds : m.ticks / 10) + ' s'],
      ['Parcours', fmt(saved ? m.memory.length : m.length, 2) + ' m'],
      ['Surface libre à 153 mm', fmt(area(m.grid)) + ' m²'],
    ];
    if (saved) rows.push(['Maille de la carte', '5 cm'], ['Balayage du C1', '10 Hz']);
    else {
      if (!survey) rows.push(['Écart à la cible', fmt(P.dist(m.p, m.goal) * 1000, 0) + ' mm']);
      rows.push(
        ['Marge minimale', fmt(m.minGap * 1000, 0) + ' mm'],
        ['Contacts', Number(m.minGap === 0)],
        ['Arrêts intermédiaires', m.pauses],
      );
    }
    $('values').innerHTML = rows.map(([k, v]) => '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>').join('');
    draw();
  }
  function reset() {
    playing = false;
    remaining = 0;
    const saved = phase === 'memoire',
      survey = phase === 'explorer',
      dynamic = phase === 'adaptation';
    const memory = replay ? reference : personal || reference;
    m = new M.Mission({
      survey,
      variation: dynamic ? $('variation').value : 'still',
      floor: saved || survey ? 0 : +$('floor').value,
      destination: dynamic ? 'kitchen' : $('destination').value,
      memory: saved || $('prior').value === 'with' ? memory : null,
    });
    if (!saved) m.step();
    $('settings').hidden = survey || saved;
    $('place').hidden = dynamic;
    $('setting').hidden = !dynamic;
    $('controls').hidden = saved;
    $('storage').hidden = !saved;
    $('reload').disabled = !personal || volatile;
    $('forget').hidden = !personal;
    $('beams').parentNode.hidden = saved;
    [$('title').textContent, $('guide').textContent] = phases[phase];
    for (const a of document.querySelectorAll('#phases a')) {
      if (a.hash === '#' + phase) a.setAttribute('aria-current', 'step');
      else a.removeAttribute('aria-current');
    }
    const next = {
      explorer: ['memoire', 'Voir la carte'],
      memoire: ['navigation', 'Tester un trajet'],
      navigation: ['adaptation', 'Modifier l’appartement'],
      adaptation: ['resultats', 'Comparer les trajets'],
    }[phase];
    $('next').href = '#' + next[0];
    $('next').textContent = next[1] + ' →';
    render();
  }
  function navigate() {
    const hash = location.hash.slice(1);
    if (hash === 'resultats' && phase) {
      playing = false;
      render();
      return;
    }
    if (phase) $('phases').scrollIntoView({ block: 'start' });
    phase = Object.hasOwn(phases, hash) ? hash : 'explorer';
    replay = false;
    reset();
  }
  function play() {
    playing = true;
    previous = performance.now();
    render();
  }
  function frame(now) {
    if (playing) {
      remaining += (Math.max(0, Math.min(150, now - previous)) * Number($('speed').value)) / 100;
      previous = now;
      if (remaining >= 1) {
        while (remaining >= 1 && !m.done) {
          remaining--;
          m.step();
        }
        if (m.done) {
          playing = false;
          if (m.survey && m.ok) save();
        }
        render();
      }
    }
    requestAnimationFrame(frame);
  }
  $('play').onclick = () => {
    if (playing) {
      playing = false;
      render();
    } else {
      if (m.done) reset();
      play();
    }
  };
  $('restart').onclick = reset;
  for (const id of ['destination', 'variation', 'floor', 'prior'])
    $(id).onchange = () => {
      replay = false;
      reset();
    };
  $('decor').onchange = $('beams').onchange = draw;
  $('reload').onclick = () => {
    read();
    reset();
    $('state').textContent = personal ? 'Carte locale rechargée' : 'Carte locale indisponible';
  };
  $('forget').onclick = () => {
    try {
      localStorage.removeItem(key);
    } catch {}
    personal = null;
    volatile = false;
    reset();
  };
  $('download').onclick = () =>
    download('nano-s-carte.json', JSON.stringify({ ...m.memory, grid: m.grid.join('') }));
  function rerun(t) {
    phase = t.variation === 'still' ? 'navigation' : 'adaptation';
    history.replaceState(null, '', '#' + phase);
    $('floor').value = t.floor;
    $('destination').value = t.destination;
    if (t.variation !== 'still') $('variation').value = t.variation;
    $('prior').value = t.known ? 'with' : 'empty';
    replay = true;
    reset();
    play();
    $('phases').scrollIntoView({ block: 'start' });
  }
  const cases = memoryData.cases;
  function results() {
    const trials = cases.filter((t) => t.floor === +$('group').value);
    const table = $('results');
    table.replaceChildren();
    let before = 0,
      after = 0;
    for (let i = 0; i < trials.length; i += 2) {
      const a = trials[i],
        b = trials[i + 1],
        row = table.insertRow();
      const name = a.variation === 'still' ? M.destinations[a.destination].name : M.variations[a.variation];
      row.insertCell().textContent = name;
      for (const t of [a, b]) {
        const cell = row.insertCell(),
          btn = document.createElement('button');
        btn.textContent = fmt(t.seconds) + ' s';
        btn.setAttribute(
          'aria-label',
          'Rejouer ' + name + (t.known ? ' avec' : ' sans') + ' carte en ' + btn.textContent,
        );
        btn.onclick = () => rerun(t);
        const info = document.createElement('small');
        info.textContent =
          fmt(t.metres, 2) + ' m · ' + (t.ok ? t.error + ' mm' : t.reason) + ' · ' + t.contacts + ' contact';
        cell.append(btn, info);
      }
      const diff = row.insertCell();
      if (a.ok && b.ok) {
        before += a.seconds;
        after += b.seconds;
        const gain = a.seconds - b.seconds;
        diff.textContent = (gain > 0 ? '+' : '') + fmt(gain) + ' s';
        if (gain > 0) diff.className = 'good';
      } else diff.textContent = '—';
    }
    $('overview').textContent =
      'Sur les six trajets accessibles à cette adhérence, Nano gagne ' +
      fmt(before - after) +
      ' s au total avec la carte. L’exploration initiale de ' +
      fmt(reference.seconds) +
      ' s est comptée à part. Les quatre dernières missions visent la cuisine.';
  }
  $('group').onchange = results;
  $('csv').onclick = () => {
    const columns = Object.keys(cases[0]);
    download(
      'nano-s-trajets.csv',
      [columns, ...cases.map((t) => columns.map((k) => t[k]))].map((row) => row.join(',')).join('\n'),
    );
  };
  window.addEventListener('hashchange', navigate);
  navigate();
  results();
  requestAnimationFrame(frame);
})();
