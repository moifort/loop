(() => {
  const $ = (id) => document.getElementById(id);
  const P = Perception,
    M = MemoryLab,
    { N, pos } = P.grid;
  const fmt = (n, d = 1) => n.toFixed(d).replace('.', ',');
  const key = 'nano.s.discovery.v1';
  const c = $('flat').getContext('2d'),
    { box, dot, line, furniture, label } = roomArt(c);
  const tile = document.createElement('canvas');
  tile.width = tile.height = N;
  const ctx = tile.getContext('2d'),
    raster = ctx.createImageData(N, N);
  const colors = [
    [236, 238, 238, 255],
    [210, 241, 232, 255],
    [19, 92, 89, 255],
  ];
  let discovery,
    sim,
    volume,
    saved,
    active = false,
    restored = false,
    three = false,
    storageOK = true;
  let remaining = 0,
    stamp = 0,
    lastPaint = 0,
    frameId;
  function load() {
    try {
      const value = localStorage.getItem(key);
      if (!value) return;
      const record = JSON.parse(value);
      M.load(record.map);
      if (
        !['lidar', 'vision', 'lateral', 'track'].every((k) => Array.isArray(record.cloud[k])) ||
        !Array.isArray(record.stations)
      )
        return;
      saved = record;
    } catch {
      storageOK = false;
    }
  }
  function save() {
    discovery.cloud.seconds = sim.ticks / 10;
    saved = { map: M.save(sim), stations: discovery.stations, cloud: discovery.cloud };
    try {
      localStorage.setItem(key, JSON.stringify(saved));
      storageOK = true;
    } catch {
      storageOK = false;
    }
  }
  function fresh() {
    cancelAnimationFrame(frameId);
    active = false;
    restored = false;
    remaining = 0;
    discovery = new DiscoveryLab.Discovery();
    sim = discovery.survey;
    volume = fusionView($('volume'), discovery.cloud);
    setView(false);
  }
  function restore() {
    if (!saved) return;
    fresh();
    const map = M.load(saved.map);
    Object.assign(sim, {
      grid: map.grid,
      ok: true,
      done: true,
      length: map.length,
      ticks: Math.round(map.seconds * 10),
      reason: 'Carte rechargée',
    });
    discovery.cloud = saved.cloud;
    discovery.stations = saved.stations;
    volume = fusionView($('volume'), saved.cloud);
    restored = true;
    render();
  }
  function draw() {
    c.setTransform(180, 0, 0, 180, 738, 603);
    c.clearRect(-4.1, -3.35, 8.2, 6.7);
    c.save();
    c.beginPath();
    c.rect(-4.04, -3.29, 8.08, 6.58);
    c.clip();
    for (let i = 0; i < sim.grid.length; i++) raster.data.set(colors[sim.grid[i]], 4 * i);
    ctx.putImageData(raster, 0, 0);
    c.imageSmoothingEnabled = false;
    c.drawImage(tile, -N / 40, -N / 40, N / 20, N / 20);
    if ($('decor').checked) {
      c.globalAlpha = 0.72;
      for (const obj of sim.scene.objects) if (obj.kind !== 'person') furniture(obj);
      for (const p of sim.walkers) dot(p.x, p.y, 0.2, '#597397', '#263d58');
      c.globalAlpha = 1;
      for (const [name, x, y] of [
        ['Chambre', -1.23, -1.47],
        ['Séjour', -1.68, 1.9],
        ['Cuisine', 1.64, -2.16],
        ['Salle de bains', 1.64, 2.2],
      ])
        label(name, x, y, '#485c5d', 0.155);
    }
    if (sim.sample && !sim.done) {
      const { lidar, pose } = sim.sample;
      c.beginPath();
      lidar.forEach((v, i) => {
        if (v && i % 4 === 0) {
          c.moveTo(pose.x + 0.26, pose.y);
          c.lineTo(pose.x + v.x, pose.y + v.y);
        }
      });
      c.lineWidth = 0.009;
      c.strokeStyle = '#008f8760';
      c.stroke();
    }
    for (const k of sim.changed) {
      const p = pos(k);
      dot(p.x, p.y, 0.04, '#d05b13');
    }
    const trail = restored
      ? discovery.cloud.track.map(([x, y]) => ({ x: x / 1000, y: y / 1000 }))
      : sim.trail.map((q) => q.est);
    line(trail, '#4555cb', 0.035);
    if (sim.survey) for (const p of discovery.stations) dot(p.x, p.y, 0.05, '#c66a12', 'white', 0.012);
    if (!sim.done && sim.goal) {
      line([sim.est, ...sim.path], '#4555cb', 0.026, [0.075, 0.055]);
      dot(sim.goal.x, sim.goal.y, 0.091, 'white', '#4555cb', 0.025);
    }
    const { x, y } = sim.est;
    box(x, y, 0.65, 0.27, 0.055, '#fff', '#283238', 0.019);
    for (const a of [-1, 1])
      for (const b of [-1, 1]) box(x + a * 0.25, y + b * 0.104, 0.098, 0.064, 0.013, '#283238');
    dot(x, y, 0.085, '#4555cb');
    dot(x + 0.26, y, 0.039, '#135c59');
    c.restore();
    box(0, 0, 8.1, 6.6, 0.02, null, '#3c4a4b', 0.025);
  }
  function setView(show) {
    three = show;
    $('flat').hidden = $('legend').hidden = $('decoration').hidden = show;
    $('volume').hidden = $('angle').hidden = $('spin').hidden = !show;
    $('two').setAttribute('aria-pressed', String(!show));
    $('three').setAttribute('aria-pressed', String(show));
    render();
  }
  function render() {
    const { done, ticks, survey } = sim;
    const { cloud, stations } = discovery;
    const points = cloud.lidar.length + cloud.vision.length + cloud.lateral.length;
    $('three').disabled = !points || !survey;
    $('three').title = survey
      ? 'Disponible dès les premières mesures'
      : 'Revoir la carte pour afficher le volume';
    $('marker').textContent = survey ? 'Inspection' : 'Changement';
    $('heading').textContent = survey ? 'Appartement de 52 m²' : 'Trajet vers la cuisine';
    $('guide').textContent = survey
      ? 'Le décor sert de repère à l’écran. Nano choisit son chemin à partir des mesures du C1 et cherche où regarder sur les côtés avec V01.'
      : 'Nano navigue sur une copie de la carte. Les nouveaux obstacles détectés apparaissent en orange.';
    $('play').textContent = active
      ? 'Pause'
      : done
        ? 'Nouvelle découverte'
        : ticks
          ? 'Reprendre'
          : 'Lancer la découverte';
    $('reset').hidden = done || !ticks;
    $('restore').hidden = !saved || active || restored || (survey && done && sim.ok);
    $('follow').hidden = !(saved && done);
    $('forget').hidden = !saved || active;
    $('state').textContent = done
      ? sim.reason
      : active
        ? !survey
          ? 'Navigation en cours'
          : sim.returning
            ? 'Retour au séjour'
            : 'Exploration en cours'
        : ticks
          ? 'En pause'
          : 'Prêt au départ';
    $('elapsed').textContent = fmt(ticks / 10) + ' s';
    $('travel').textContent = fmt(sim.length, 2) + ' m';
    $('stations').textContent = stations.length;
    $('points').textContent = points.toLocaleString('fr-FR');
    $('hits').textContent = sim.minGap === 0 ? '1' : '0';
    $('storage').textContent = saved
      ? storageOK
        ? 'Carte 2D et points 3D conservés sur cet appareil.'
        : 'Stockage indisponible. Carte conservée pour cette session.'
      : 'Après le retour, le navigateur conserve la carte 2D et les points 3D sur cet appareil.';
    if (three) volume.update({ time: sim.ticks / 10 });
    else draw();
  }
  function start() {
    active = true;
    stamp = performance.now();
    lastPaint = 0;
    render();
    frameId = requestAnimationFrame(frame);
  }
  function frame(now) {
    if (!active) return;
    remaining += (Math.max(0, Math.min(150, now - stamp)) * Number($('speed').value)) / 100;
    stamp = now;
    const limit = performance.now() + 20;
    while (remaining >= 1 && !sim.done && performance.now() < limit) {
      remaining--;
      if (sim.survey) discovery.step();
      else sim.step();
    }
    if (sim.done) {
      active = false;
      if (sim.survey && sim.ok) save();
      render();
      return;
    }
    if (now - lastPaint >= 70) {
      lastPaint = now;
      render();
    }
    frameId = requestAnimationFrame(frame);
  }
  $('play').onclick = () => {
    if (active) {
      cancelAnimationFrame(frameId);
      active = false;
      render();
      return;
    }
    if (sim.done) fresh();
    start();
  };
  $('reset').onclick = fresh;
  $('restore').onclick = restore;
  $('mission').onclick = () => {
    sim = new M.Mission({ memory: M.load(saved.map), variation: $('change').value });
    restored = false;
    remaining = 0;
    setView(false);
    start();
  };
  $('forget').onclick = () => {
    try {
      localStorage.removeItem(key);
    } catch {}
    saved = null;
    fresh();
  };
  $('two').onclick = () => setView(false);
  $('three').onclick = () => setView(true);
  $('angle').onclick = () => volume.reset();
  $('decor').onchange = draw;
  load();
  fresh();
})();
