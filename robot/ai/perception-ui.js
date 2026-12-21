(() => {
  const P = Perception,
    $ = (id) => document.getElementById(id);
  const room = $('room'),
    c = room.getContext('2d'),
    tau = 2 * Math.PI;
  const teal = '#087f79',
    orange = '#d77a19',
    ink = '#30373b',
    blue = '#4455c8';
  const fmt = (n, d = 0) => n.toFixed(d).replace('.', ','),
    mm = (x) => fmt(1000 * x) + ' mm';
  const names = Object.fromEntries([...$('mode').options].map((o) => [o.value, o.text]));
  let scene,
    twin,
    running = false,
    perceived = false,
    drag = null,
    acc = 0,
    stamp = 0,
    frameTick = -1;
  function shape(fill, stroke, w = 0.009) {
    if (fill) {
      c.fillStyle = fill;
      c.fill();
    }
    if (stroke) {
      c.lineWidth = w;
      c.strokeStyle = stroke;
      c.stroke();
    }
  }
  function box(x, y, w, d, r, fill, stroke, l) {
    c.beginPath();
    c.roundRect(x - w / 2, y - d / 2, w, d, r);
    shape(fill, stroke, l);
  }
  function dot(x, y, r, fill, stroke, l) {
    c.beginPath();
    c.arc(x, y, r, 0, tau);
    shape(fill, stroke, l);
  }
  function line(points, color, width = 0.01, dash = []) {
    c.setLineDash(dash);
    c.beginPath();
    points.forEach(({ x, y }, i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
    shape(null, color, width);
    c.setLineDash([]);
  }
  const seg = (x, y, a, b, col, l) =>
    line(
      [
        { x, y },
        { x: a, y: b },
      ],
      col,
      l,
    );
  function label(text, x, y, col = ink, size = 0.113) {
    c.fillStyle = col;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.font = '500 ' + size + 'px system-ui';
    c.fillText(text, x, y);
  }
  function furniture({ kind, x, y, w, d, angle = 0 }) {
    c.save();
    c.translate(x, y);
    const wood = '#e3c9a8',
      edge = '#8e7256',
      metal = '#70818d';
    if (kind === 'partition') box(0, 0, w, d, 0.012, '#657078', ink);
    else if (kind === 'bed') {
      box(0, 0, w, d, 0.08, '#f8f7f1', '#9daba9');
      for (const i of [-1, 1]) box(i * 0.35, -0.67, 0.61, 0.38, 0.07, 'white', '#c7c9c1');
      box(0, 0.27, w - 0.05, 1.32, 0.06, '#c4d6db', '#94acb3');
      seg(-0.72, -0.2, 0.72, -0.2, '#94acb3');
    } else if (kind === 'sofa') {
      box(0, 0, w, d, 0.1, '#789891', '#5b8178');
      for (const i of [-1, 1]) box(-0.08, i * 0.38, 0.59, 0.73, 0.08, '#9fbbb1', '#5b8178');
    } else if (kind === 'bath') {
      box(0, 0, w, d, 0.06, '#e0e9ed', metal);
      box(0, 0, w - 0.17, d - 0.22, 0.21, 'white', metal);
      dot(0, 0.64, 0.04, metal);
    } else if (kind === 'cabinet' || kind === 'counter') {
      box(0, 0, w, d, 0.025, kind === 'cabinet' ? wood : '#e2ded1', metal);
      if (kind === 'counter') {
        box(0, -0.52, 0.42, 0.55, 0.06, '#cad7dc', metal);
        for (const j of [0.31, 0.72]) dot(0, j, 0.16, '#63707a');
      } else seg(0, -d / 2, 0, d / 2, edge);
    } else if (kind === 'plant') {
      dot(0, 0, 0.225, '#d7c6ae', edge);
      dot(0, 0, 0.18, '#8e816b');
      for (let i = 0; i < 11; i++) {
        c.rotate(2.4);
        c.beginPath();
        c.ellipse(0, 0.098, 0.061, 0.14, 0, 0, tau);
        shape(i % 2 ? '#7fa486' : '#527c66', '#426753');
        seg(0, 0, 0, 0.17, '#b1c6a9', 0.006);
      }
    } else if (kind === 'table') {
      box(0, 0, w, d, 0.045, wood, edge);
      for (let i = -6; i < 7; i++) seg(-0.51, i * 0.075, 0.51, i * 0.075, '#ad805b44', 0.006);
      box(0, 0, w - 0.06, d - 0.06, 0.032, null, '#fff6', 0.007);
      dot(-0.22, 0.18, 0.145, '#faf9f2', '#bdb2a1');
      dot(-0.22, 0.18, 0.099, null, '#d8d0bb');
      label('Table', 0, -0.28, '#694d32');
    } else if (kind === 'washer') {
      box(0, 0, w, d, 0.03, '#bccad3', metal);
      box(-0.05, 0, 0.57, 0.72, 0.025, '#dce4e8', metal);
      box(0.65, 0, 0.54, 0.7, 0.018, '#e2edf2', metal);
      for (let i = -4; i <= 4; i++) seg(0.39, i * 0.072, 0.9, i * 0.072, '#9babb8');
      for (let i = 0; i < 5; i++) seg(0.43 + i * 0.11, -0.34, 0.43 + i * 0.11, 0.34, '#9babb8');
      box(0.7, 0, 0.13, 0.13, 0.018, '#278bc7');
      label('Lave-', -0.04, -0.075);
      label('vaisselle', -0.04, 0.075);
    } else if (kind === 'chair') {
      box(0, 0, w, d, 0.045, '#99b6b5', '#4f7575');
      for (let i = -2; i <= 2; i++) seg(i * 0.073, -0.16, i * 0.073, 0.165, '#729897', 0.018);
      box(0, 0.19, 0.45, 0.065, 0.022, '#537573', ink);
    } else if (kind === 'drawer') {
      box(0, 0, w, d, 0.014, wood, edge);
      box(0, -0.02, w - 0.055, d - 0.088, 0, '#c7ab89', edge);
      box(0, 0.085, 0.24, 0.029, 0.01, ink);
    } else if (kind === 'shoe') {
      box(0, 0, w, d, 0.052, '#515477', ink);
      for (let i = -1; i < 2; i++) seg(i * 0.034, -0.04, i * 0.034, 0.04, '#fff');
    } else if (kind === 'toy') {
      box(0, 0, w, d, 0.014, '#efa83f', '#9a5706');
      for (const a of [-1, 1])
        for (const b of [-1, 1]) dot(a * 0.053, b * 0.042, 0.026, '#ffcb71', '#bd7412');
    } else if (kind === 'step') {
      c.rotate(angle);
      box(0, 0, w, d, 0, '#afa89e', '#746b60');
      if (d > w) c.rotate(Math.PI / 2);
      for (let x = -Math.max(w, d) / 2 + 0.08; x < Math.max(w, d) / 2 - 0.06; x += 0.11)
        seg(x - 0.06, Math.min(w, d) * 0.45, x + 0.06, -Math.min(w, d) * 0.45, '#fcf9f0', 0.02);
    } else dot(0, 0, w / 2, '#78583e', ink, 0.015);
    c.restore();
  }
  function instruments() {
    const s = twin.sample || twin.queue[0];
    if (!s) return;
    const p = perceived ? s.pose : s.origin;
    if (!p) return;
    c.save();
    c.translate(p.x, p.y);
    if ($('rays').checked && twin.cfg.lidar) {
      c.beginPath();
      for (let i = 0; i < s.lidar.length; i++) {
        const pt = s.lidar[i],
          ray = P.scanner(twin.cfg).rays[i];
        if (ray.masked) {
          const a = (i * Math.PI) / 180;
          c.moveTo(P.scanner(twin.cfg).x, 0);
          c.arc(P.scanner(twin.cfg).x, 0, 8, a - 0.0088, a + 0.0088);
          c.closePath();
        } else if (pt) {
          c.moveTo(P.scanner(twin.cfg).x, 0);
          c.lineTo(pt.x, pt.y);
        }
      }
      shape('#555b6520', '#14858039', 0.006);
      for (const pt of s.lidar) if (pt) dot(pt.x, pt.y, 0.012, teal);
    }
    if ($('cones').checked) {
      for (const [x, y, a] of P.mounts(twin.cfg.count, twin.cfg.spacing, twin.cfg.yaw)) {
        c.beginPath();
        c.moveTo(x, y);
        c.arc(x, y, 0.8, ((a - 22.5) * tau) / 360, ((a + 22.5) * tau) / 360);
        c.closePath();
        shape('#ffa3341c', '#d9822e99', 0.006);
      }
      for (const q of s.near) {
        seg(q.sx, q.sy, q.x, q.y, '#dc771381');
        dot(q.x, q.y, 0.017, orange);
      }
    }
    for (const q of s.ground) {
      const color = q.alarm ? '#b5271b' : '#6352be';
      seg(q.sx, q.sy, q.x, q.y, color, 0.022);
      dot(q.x, q.y, 0.044, color, 'white', 0.012);
    }
    c.restore();
  }
  function robot(p) {
    c.save();
    c.translate(p.x, p.y);
    box(0, 0, 0.65, 0.27, 0.055, '#fafbfd', ink, 0.016);
    for (const a of [-1, 1])
      for (const b of [-1, 1]) {
        box(a * 0.25, b * 0.104, 0.098, 0.064, 0.013, ink);
        for (let i = -1; i <= 1; i++)
          seg(
            a * 0.25 + i * 0.025 - 0.012,
            b * 0.104 - a * b * 0.02,
            a * 0.25 + i * 0.025 + 0.012,
            b * 0.104 + a * b * 0.02,
            '#bac4c8',
            0.008,
          );
      }
    box(0, 0, 0.36, 0.23, 0.024, '#dee3e6', '#9fa7ad');
    dot(P.scanner(twin.cfg).x, 0, 0.045, ink);
    dot(P.scanner(twin.cfg).x, 0, 0.027, twin.cfg.lidar ? teal : '#737373');
    for (const [x, y] of P.mounts(twin.cfg.count, twin.cfg.spacing, twin.cfg.yaw)) dot(x, y, 0.015, orange);
    const pts = [{ x: -0.15, y: 0 }, ...P.links(twin.q)];
    for (let i = 1; i < pts.length; i++) {
      const pair = pts.slice(i - 1, i + 1);
      line(pair, ink, i === 1 ? 0.107 : 0.061);
      line(pair, 'white', i === 1 ? 0.08 : 0.036);
      dot(pair[0].x, pair[0].y, i === 1 ? 0.052 : 0.035, ink);
      dot(pair[0].x, pair[0].y, 0.017, 'white');
    }
    const end = pts.at(-1);
    for (const sign of [-1, 1]) seg(end.x + 0.023, end.y, end.x - 0.045, end.y + sign * 0.055, ink, 0.02);
    c.restore();
  }
  // Only the most recent scan and the sensor mounts are available in these views.
  function renderScan(canvas, id, sample, cfg) {
    const lidar = id === 'v05',
      large = canvas === room;
    const ctx = canvas.getContext('2d'),
      size = canvas.width;
    const echoes = lidar ? sample.lidar.filter(Boolean) : sample.near;
    const source = P.scanner(cfg).x;
    const range = (p) => Math.hypot(p.x - (lidar ? source : p.sx), p.y - (lidar ? 0 : p.sy));
    const nearest = Math.min(...echoes.map(range));
    const enabled = lidar ? cfg.lidar : cfg.count;
    const color = lidar ? '#45e4cb' : '#ffae52';
    const cm = (d) => fmt(d * 100) + ' cm';
    const status = !enabled ? 'Désactivé' : !echoes.length ? 'Aucun écho' : 'Au plus près · ' + cm(nearest);
    // Keep the entire sweep in frame without using the true position in the room.
    const center = (axis) => {
      const values = echoes.map((q) => q[axis]);
      return (Math.min(0, ...values) + Math.max(0, ...values)) / 2;
    };
    const scale = size / (lidar ? (scene.mode === 'home' ? 8.55 : 5.56) : large ? 2.96 : 2.48);
    const unit = size / scale / (large ? 490 : 154);
    ctx.save();
    ctx.resetTransform();
    ctx.fillStyle = '#13242b';
    ctx.fillRect(0, 0, size, size);
    ctx.translate(size / 2, size / 2);
    ctx.scale(scale, scale);
    if (lidar) ctx.translate(-center('x'), -center('y'));
    function circle(x, y, r, fill, stroke, width = unit) {
      ctx.beginPath();
      ctx.arc(x, y, r, 0, tau);
      if (fill) {
        ctx.fillStyle = fill;
        ctx.fill();
      }
      if (stroke) {
        ctx.lineWidth = width;
        ctx.strokeStyle = stroke;
        ctx.stroke();
      }
    }
    function text(str, x, y, fill) {
      ctx.font = '550 ' + 15 * unit + 'px system-ui';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = fill;
      ctx.fillText(str, x, y);
    }
    if (!enabled) {
      text('Désactivé', 0, 0, '#b7c8cd');
      ctx.restore();
      return status;
    }
    const showRays = !large || $('rays').checked;
    const showCones = !large || $('cones').checked;
    const origin = lidar ? source : 0;
    for (let i = 1; i <= (lidar ? 7 : 5); i++)
      circle(origin, 0, lidar ? i : i * 0.25, null, '#32464f', unit * 0.65);
    const mounts = P.mounts(cfg.count, cfg.spacing, cfg.yaw);
    if (lidar) {
      ctx.fillStyle = '#84929755';
      sample.lidar.forEach((q, i) => {
        if (!P.scanner(twin.cfg).rays[i].masked) return;
        ctx.beginPath();
        ctx.moveTo(source, 0);
        ctx.arc(source, 0, 8, ((i - 0.5) * tau) / 360, ((i + 0.5) * tau) / 360);
        ctx.fill();
      });
    } else if (showCones) {
      for (const [x, y, a] of mounts) {
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.arc(x, y, 0.8, ((a - 22.5) * tau) / 360, ((a + 22.5) * tau) / 360);
        ctx.closePath();
        ctx.fillStyle = '#ffa74014';
        ctx.fill();
        ctx.strokeStyle = '#ffae5266';
        ctx.lineWidth = 0.85 * unit;
        ctx.stroke();
      }
    }
    if (!lidar || showRays) {
      ctx.beginPath();
      for (const q of echoes) {
        ctx.moveTo(lidar ? source : q.sx, lidar ? 0 : q.sy);
        ctx.lineTo(q.x, q.y);
      }
      ctx.strokeStyle = lidar ? '#45e4cb32' : '#ffb25599';
      ctx.lineWidth = unit * (lidar ? 0.56 : 1.35);
      ctx.stroke();
    }
    ctx.beginPath();
    ctx.roundRect(-0.325, -0.135, 0.65, 0.27, 0.045);
    ctx.fillStyle = '#263e49';
    ctx.fill();
    ctx.strokeStyle = '#b8cbd0';
    ctx.lineWidth = unit;
    ctx.stroke();
    if (lidar) circle(source, 0, unit * 3, color, 'white');
    else
      for (const [x, y] of mounts) {
        const hits = echoes.filter((q) => q.sx === x && q.sy === y);
        circle(x, y, unit * (large ? 4 : 2.4), hits.length ? color : '#23343c', color);
        if (large) {
          const d = Math.min(...hits.map(range));
          // Anchor readings by mount order, even when adjacent cones cross.
          const labelX = !y ? Math.sign(x) * 1.29 : Math.sign(x) * (cfg.count === 4 ? 0.94 : 0.44);
          const labelY = Math.sign(y) * (cfg.count === 4 ? 0.99 : 1.08);
          ctx.beginPath();
          ctx.moveTo(x, y);
          ctx.lineTo(labelX, labelY);
          ctx.setLineDash([2 * unit, 4 * unit]);
          ctx.strokeStyle = '#b7c8cd66';
          ctx.lineWidth = unit;
          ctx.stroke();
          ctx.setLineDash([]);
          ctx.fillStyle = '#13242b';
          ctx.fillRect(labelX - 0.17, labelY - 0.07, 0.34, 0.14);
          text(hits.length ? cm(d) : '—', labelX, labelY, hits.length ? color : '#b8cbd0');
        }
      }
    for (const q of echoes) {
      circle(q.x, q.y, unit * (large ? (lidar ? 2.1 : 3.3) : 1.24), color);
      if (large && range(q) === nearest) circle(q.x, q.y, unit * 7, null, '#fff', unit * 1.6);
    }
    ctx.restore();
    return status;
  }
  function scans() {
    const sample = twin.sample || twin.queue[0];
    const active = room.dataset.scan;
    for (const id of ['v05', 'v06']) {
      const status = renderScan($('scan-' + id), id, sample, twin.cfg);
      $('read-' + id).textContent = status;
      if (id === active) {
        renderScan(room, id, sample, twin.cfg);
        const info =
          id === 'v05'
            ? sample.lidar.filter(Boolean).length + ' échos · Cercles de 1 m'
            : twin.cfg.count + ' capteurs · Portée de 80 cm';
        $('scanKey').textContent = status === 'Désactivé' ? '' : info;
        $('hint').textContent = status;
        room.setAttribute('aria-label', id.toUpperCase() + ' · ' + $('scanKey').textContent + ' · ' + status);
      }
    }
    $('returns').textContent = twin.cfg.lidar ? sample.lidar.filter(Boolean).length : '—';
  }
  function draw() {
    scans();
    if (room.dataset.scan) return;
    const { rx = 2.5, ry = 2.5 } = scene;
    const home = scene.mode === 'home';
    const scale = room.width / (2 * rx + 0.46);
    c.setTransform(scale, 0, 0, scale, room.width / 2, room.height / 2);
    c.clearRect(-5, -5, 10, 10);
    c.lineJoin = 'round';
    c.lineCap = 'round';
    box(
      0,
      0,
      rx * 2 + 0.08,
      ry * 2 + 0.08,
      0.04,
      perceived ? '#f2f6f7' : '#f9f8f4',
      perceived ? '#c1cbd2' : '#697175',
      0.022,
    );
    c.save();
    c.beginPath();
    c.rect(-rx, -ry, 2 * rx, 2 * ry);
    c.clip();
    for (let i = -16; i <= 16; i++) {
      const x = i * 0.25,
        col = i % 2 ? '#00000009' : '#00000014';
      seg(-rx, x, rx, x, col, 0.006);
      seg(x, -ry, x, ry, col, 0.006);
    }
    if (!perceived) {
      if (home) {
        box(0, 0, 8, 1.2, 0, '#e5e9e9aa');
        for (const [name, x, y] of [
          ['Chambre', -1, -1.92],
          ['Séjour', -1.73, 2.13],
          ['Cuisine', 2.24, -2],
          ['Bain', 1.45, 1.98],
          ['Couloir', 0, 0.28],
        ])
          label(name, x, y, '#555f62', 0.17);
      }
      for (const obj of scene.objects) if (obj.kind !== 'person') furniture(obj);
      for (const o of twin.walkers) {
        dot(o.x, o.y, 0.2, '#325579', ink);
        dot(o.x, o.y, 0.115, '#f1ccac', ink);
        seg(o.x - 0.08, o.y - 0.07, o.x + 0.08, o.y - 0.07, '#624938', 0.066);
      }
    } else for (const q of twin.map.values()) box(q.x, q.y, 0.045, 0.045, 0, '#40535b');
    instruments();
    const key = perceived ? 'est' : 'p',
      p = twin[key];
    line(
      twin.trail.map((q) => q[key]),
      '#39485499',
      0.022,
    );
    line([twin.est, ...twin.path], blue, 0.022, [0.055, 0.055]);
    const { x, y } = twin.goal;
    dot(x, y, 0.082, '#ffffffaa', blue, 0.016);
    dot(x, y, 0.03, blue);
    robot(p);
    if (!perceived && twin.cup) {
      const t = twin.cup;
      dot(t.x + 0.046, t.y, 0.021, '#fff', '#b83419', 0.015);
      dot(t.x, t.y, 0.047, '#a03522', 'white', 0.027);
      dot(t.x, t.y, 0.049, null, '#e34425', 0.017);
    }
    c.restore();
    if (home) {
      seg(-4, 3.55, -3, 3.55, ink);
      label('1 m', -2.74, 3.55, ink, 0.17);
      label('8 × 6,5 m', 3.43, 3.55, ink, 0.17);
      return;
    }
    seg(-2.5, 2.63, -1.5, 2.63, ink);
    for (const x of [-2.5, -2, -1.5]) seg(x, 2.6, x, 2.66, ink);
    label('1 m', -1.32, 2.63);
    label(perceived ? 'Carte · 5 cm' : 'Vue de dessus', 1.98, 2.63, '#63696e');
  }
  function photos() {
    const frame = twin.frame(160),
      obs = P.observe(frame);
    const { rgb, width, height, depth } = frame;
    const pixels = new Uint8ClampedArray(rgb.length);
    depth.forEach((v, i) => {
      const f = Math.min(1, v / 3);
      pixels.set([246 - 216 * f, 230 - 170 * f, 154 + 92 * Math.sin(f * 3.14) - 62 * f, 255], 4 * i);
    });
    for (const [id, data] of [
      ['rgb', rgb],
      ['depth', pixels],
    ]) {
      const el = $(id);
      el.width = width;
      el.height = height;
      el.getContext('2d').putImageData(new ImageData(data, width, height), 0, 0);
    }
    $('vision').textContent =
      [obs.cup ? 'Tasse détectée' : '', obs.rack ? 'Panier détecté' : ''].filter(Boolean).join(' · ') ||
      'Profondeur claire au premier plan';
    frameTick = twin.ticks;
  }
  function update() {
    draw();
    if (frameTick < 0 || twin.done || Math.abs(frameTick - twin.ticks) >= 3) photos();
    $('surprise').disabled = !!(twin.done || twin.motion || !twin.path.length);
    $('play').textContent = running ? 'Pause' : twin.done ? 'Rejouer' : twin.ticks ? 'Reprendre' : 'Démarrer';
    $('time').textContent = fmt(twin.ticks / 10, 1) + ' s';
    const edge = scene.mode === 'edge',
      home = scene.mode === 'home';
    $('distanceLabel').textContent = edge ? 'Vitesse du socle' : 'Distance au but estimée';
    $('distance').textContent = edge
      ? fmt(Math.hypot(twin.vel.x, twin.vel.y) * 100, 1) + ' cm/s'
      : fmt(P.dist(twin.est, twin.goal), 2) + ' m';
    $('specific').hidden = !(edge || home);
    $('measure').textContent = edge ? 'V11 · Sol' : 'Marge minimale · piétons';
    $('value').textContent = edge
      ? !twin.cfg.v11
        ? 'Désactivé'
        : !twin.sample
          ? 'En attente'
          : twin.braking
            ? 'Vide détecté'
            : 'Sol continu'
      : isFinite(twin.personGap)
        ? mm(twin.personGap)
        : '—';
    $('error').textContent = mm(P.dist(twin.p, twin.est));
    $('gap').textContent = mm(Math.max(0, Math.min(twin.minGap, P.gap(twin.p, twin.shapes))));
    $('verdict').textContent =
      twin.reason ||
      (edge
        ? twin.braking
          ? 'Freinage'
          : 'Approche du bord'
        : home
          ? twin.blocked
            ? 'Passage occupé'
            : 'Rejoindre la cuisine'
          : null) ||
      {
        goal: 'Rejoindre la cible',
        table: twin.motion ? 'Saisir la tasse' : 'Rejoindre la table',
        rack: twin.motion ? 'Déposer la tasse' : 'Rejoindre le panier',
      }[twin.phase];
    $('reason').textContent =
      twin.ok && twin.dropError != null
        ? 'Prise à ' + mm(twin.pickError) + ' · Dépôt à ' + mm(twin.dropError)
        : twin.done
          ? twin.ok
            ? edge
              ? 'Marge de freinage · ' + mm(twin.minGap)
              : 'Trajet réussi'
            : 'Essai interrompu'
          : twin.held
            ? 'Tasse en pince'
            : twin.sample
              ? 'Carte en cours · ' + twin.map.size + ' cellules'
              : 'En attente des mesures';
    if (!room.dataset.scan)
      $('hint').textContent = perceived
        ? 'Cases sombres · impacts mémorisés'
        : edge
          ? 'Violet · sol visible   Rouge · rupture détectée'
          : home
            ? 'Portes de ' + fmt(scene.door * 100) + ' cm · Cap fixe'
            : scene.mode === 'free'
              ? 'Cliquez pour fixer la destination.'
              : 'Faites glisser un obstacle pour le déplacer.';
  }
  function config() {
    const edge = $('mode').value === 'edge';
    const result = {
      lidar: $('lidar').checked,
      c1x: +$('c1x').value,
      c1z: +$('c1z').value,
      v11: edge ? { 0: 0, 2: 2, 4: 4, corners: 4, far: 4 }[$('v11').value] : 0,
      corners: edge && ['corners', 'far'].includes($('v11').value),
      reach: edge && $('v11').value === 'far' ? 190 : 155,
      slow: edge && $('slow').checked,
    };
    for (const key of ['count', 'floor', 'noise', 'delay', 'spacing', 'yaw']) result[key] = +$(key).value;
    return result;
  }
  function start(reset = false) {
    if (reset)
      scene = P.setup($('mode').value, {
        door: +$('door').value,
        people: $('people').checked,
        direction: +$('direction').value,
      });
    $('apartment').hidden = scene.mode !== 'home';
    $('cliff').hidden = scene.mode !== 'edge';
    $('surprise').hidden = ['home', 'edge'].includes(scene.mode);
    $('dimensions').textContent = scene.mode === 'home' ? 'Appartement · 52 m²' : 'Pièce de 5 × 5 m';
    $('shadow').textContent = $('lidar').checked
      ? 'Secteurs masqués · ' + fmt(P.scanner(config()).mask, 1) + '°'
      : 'LiDAR désactivé';
    scene.cupOffset = +$('offset').value / 1000;
    running = false;
    acc = 0;
    frameTick = -1;
    twin = new P.Twin(scene, config());
    $('mission').textContent =
      scene.mode === 'home'
        ? 'Traverser le séjour et le couloir pour rejoindre la cuisine.'
        : scene.mode === 'edge'
          ? 'Freiner avant une marche de 10 cm. Le premier franchissement du socle interrompt le test.'
          : scene.mode === 'cup'
            ? 'Prendre la tasse sur la table et la déposer dans le lave-vaisselle ouvert.'
            : scene.mode === 'free'
              ? 'Rejoindre la destination choisie en contournant les meubles.'
              : 'Parcourir 3,20 m de côté et s’arrêter à moins de 5 cm du but.';
    $('offset').disabled = scene.mode !== 'cup';
    $('spacing').disabled = twin.cfg.count < 6;
    $('yaw').disabled = !twin.cfg.count;
    for (const [key, unit] of Object.entries({
      noise: ' mm',
      delay: ' ms',
      spacing: ' mm',
      yaw: '°',
      offset: ' mm',
    }))
      document.querySelector('output[for="' + key + '"]').textContent = $(key).value + unit;
    update();
  }
  function tick(now) {
    if (running && !drag) {
      acc += Math.min(160, now - stamp) * Number($('speed').value);
      if (acc >= 100) {
        while (acc >= 100 && !twin.done) {
          twin.step();
          acc -= 100;
        }
        if (twin.done) running = false;
        update();
      }
    }
    stamp = now;
    requestAnimationFrame(tick);
  }
  $('play').onclick = () => {
    if (twin.done) start();
    running = !running;
    update();
  };
  $('surprise').onclick = () => {
    if (twin.surprise()) {
      frameTick = -1;
      update();
    } else {
      running = false;
      update();
      $('hint').textContent = 'Pas assez de place. Reprenez le trajet pour réessayer.';
    }
  };
  $('reset').onclick = () => start(true);
  const views = ['map', 'real', 'v05', 'v06'];
  const roomLabel = room.getAttribute('aria-label');
  function selectView(id) {
    perceived = id === 'map';
    const scan = id === 'v05' || id === 'v06';
    if (scan) room.dataset.scan = id;
    else {
      delete room.dataset.scan;
      room.setAttribute('aria-label', roomLabel);
    }
    for (const name of views) $(name).setAttribute('aria-pressed', name === id);
    $('rayToggle').hidden = id === 'v06';
    $('coneToggle').hidden = id === 'v05';
    $('mapKey').hidden = scan;
    $('scanKey').hidden = !scan;
    update();
  }
  for (const id of views) $(id).onclick = () => selectView(id);
  for (const id of ['v05', 'v06'])
    $('open-' + id).onclick = () => {
      selectView(id);
      $(id).focus({ preventScroll: true });
      const bounds = room.getBoundingClientRect();
      if (bounds.top < 55 || bounds.bottom > innerHeight) room.scrollIntoView({ block: 'center' });
    };
  for (const id of ['cones', 'rays']) $(id).onchange = draw;
  for (const el of document.querySelectorAll('aside input,aside select'))
    el.oninput = () => {
      if (!['mode', 'offset', 'count'].includes(el.id)) clearResults();
      start(['mode', 'direction', 'door', 'people'].includes(el.id));
      if (el.id === 'mode') study(['edge', 'home'].includes(el.value) ? el.value : 'cup');
    };
  function pointer(e) {
    const b = room.getBoundingClientRect();
    return {
      x: ((e.clientX - b.left) / b.width - 0.5) * 5.46,
      y: ((e.clientY - b.top) / b.height - 0.5) * 5.46,
    };
  }
  room.onpointerdown = (e) => {
    if (['edge', 'home'].includes(scene.mode) || room.dataset.scan || perceived || twin.motion || drag)
      return;
    const p = pointer(e);
    const o = scene.objects.find(
      (o) => Math.abs(p.x - o.x) < Math.max(0.09, o.w / 2) && Math.abs(p.y - o.y) < Math.max(0.09, o.d / 2),
    );
    if (twin.done) start();
    if (o) {
      drag = { o, x: o.x - p.x, y: o.y - p.y };
      room.setPointerCapture(e.pointerId);
    } else if (scene.mode === 'free' && Math.abs(p.x) < 2.13 && Math.abs(p.y) < 2.25) {
      twin.goal = scene.goal = p;
      twin.path = [];
      update();
    }
  };
  room.onpointermove = (e) => {
    if (!drag) return;
    const { o, x, y } = drag,
      p = pointer(e);
    const limit = (v, min, max) => Math.max(min, Math.min(max, v));
    o.x = limit(p.x + x, -2.48 + o.w / 2, 2.48 - (o.kind === 'washer' ? 0.92 : o.w / 2));
    o.y = limit(p.y + y, -2.48 + o.d / 2, 2.48 - o.d / 2);
    twin.refresh();
    frameTick = -1;
    update();
  };
  room.onlostpointercapture = () => {
    drag = null;
  };
  let results = [];
  function clearResults() {
    results = [];
    $('csv').hidden = true;
    $('results').replaceChildren();
    $('note').textContent = 'Cliquez sur un résultat pour rejouer l’essai.';
    for (const mode of P.trials) {
      const row = $('results').insertRow();
      row.insertCell().textContent = names[mode];
      for (let i = 0; i < 4; i++) row.insertCell().textContent = '—';
    }
  }
  $('batch').onclick = async () => {
    clearResults();
    running = false;
    update();
    const cfg = { ...config(), v11: 0, slow: false },
      rows = results;
    $('batch').disabled = true;
    outer: for (const [i, mode] of P.trials.entries())
      for (const [j, count] of [0, 4, 6, 8].entries()) {
        $('note').textContent = 'Calcul en cours · ' + (rows.length + 1) + ' / 20';
        await new Promise((resolve) => setTimeout(resolve, 16));
        if (rows !== results) break outer;
        const sim = P.run(P.setup(mode), { ...cfg, count });
        rows.push([
          names[mode],
          count,
          +cfg.lidar,
          cfg.floor,
          cfg.noise,
          cfg.delay,
          cfg.spacing,
          cfg.yaw,
          cfg.c1x,
          cfg.c1z,
          sim.reason,
          sim.ticks / 10,
          Math.round(sim.minGap * 1000),
          Math.round(P.dist(sim.p, sim.goal) * 1000),
        ]);
        const btn = document.createElement('button');
        btn.textContent = sim.ok
          ? 'Arrivée'
          : sim.reason.startsWith('Contact')
            ? 'Contact'
            : sim.reason.startsWith('Bord')
              ? 'Bord'
              : 'Arrêt';
        btn.className = sim.ok ? 'ok' : '';
        btn.title = sim.reason + ' · Marge ' + mm(sim.minGap) + ' · Rejouer';
        btn.onclick = () => {
          $('count').value = count;
          $('mode').value = mode;
          start(true);
          running = true;
          update();
          $('mode').scrollIntoView({ block: 'center' });
        };
        $('results').rows[i].cells[j + 1].replaceChildren(btn);
      }
    $('batch').disabled = false;
    if (rows === results) {
      $('note').textContent = '20 essais terminés. Cliquez pour en rejouer un.';
      $('csv').hidden = false;
    }
  };
  $('csv').onclick = () => {
    const text = [
      [
        'Obstacle',
        'V06',
        'C1',
        'Sol',
        'Bruit_mm',
        'Retard_ms',
        'Ecart_mm',
        'Angle_deg',
        'Distance_X_mm',
        'Faisceau_mm',
        'Issue',
        'Temps_s',
        'Marge_mm',
        'Ecart_but_mm',
      ],
      ...results,
    ]
      .map((row) => row.join(';'))
      .join('\n');
    download('nano-perception.csv', text);
  };
  function download(name, text) {
    const a = document.createElement('a');
    a.download = name;
    a.href = URL.createObjectURL(new Blob(['\ufeff', text], { type: 'text/csv;charset=utf-8' }));
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  function replay(run) {
    const settings = { ...P.defaults, offset: 0, ...run.settings };
    $('mode').value = run.mode;
    for (const [key, value] of Object.entries(settings)) {
      if (!$(key) || (run.mode !== 'edge' && ['slow', 'v11'].includes(key))) continue;
      if (typeof value === 'boolean') $(key).checked = value;
      else $(key).value = value;
    }
    if (settings.corners) $('v11').value = settings.reach === 190 ? 'far' : 'corners';
    clearResults();
    start(true);
    selectView('real');
    running = true;
    update();
    document.querySelector('.lab').scrollIntoView({ block: 'start' });
  }
  function study(mode) {
    const rows = homeRuns.filter((r) => r.mode === mode);
    const table = $('runs');
    table.tHead.replaceChildren();
    table.tBodies[0].replaceChildren();
    $('filters').hidden = mode !== 'edge';
    document
      .querySelectorAll('[data-mode]')
      .forEach((btn) => btn.setAttribute('aria-pressed', btn.dataset.mode === mode));
    function headers(...names) {
      const tr = table.tHead.insertRow();
      for (const name of names) {
        const th = document.createElement('th');
        th.textContent = name;
        tr.append(th);
      }
    }
    function entry(values, r, label) {
      const tr = table.tBodies[0].insertRow();
      for (const value of values) tr.insertCell().textContent = value;
      const btn = document.createElement('button');
      btn.textContent = label + ' ↗';
      btn.className = r.ok ? 'ok' : '';
      btn.title = 'Rejouer · ' + r.reason + ' · ' + fmt(r.seconds, 1) + ' s';
      btn.onclick = () => replay(r);
      tr.insertCell().append(btn);
    }
    const length = (value) => value + ' mm';
    if (mode === 'cup') {
      $('finding').textContent = '135 mm pour voir la porte ouverte';
      $('method').textContent =
        'La porte du lave-vaisselle atteint 140 mm. À X −260 mm, descendre le faisceau de 153 à 135 mm donne 46 échos sur son bord avant. Le masque du S reste à 11,1°. À 120 mm, la batterie coupe une partie du champ.';
      $('reading').textContent =
        'Les neuf trajets de la tasse aboutissent. Les échos sont comptés séparément à la position de dépôt, sans bruit. Les 5 mm sous le haut de la porte restent à vérifier avec les tolérances et la pente du sol.';
      headers('X du plan', 'Faisceau', 'Masque', 'Échos', 'Trajet');
      for (const r of rows) {
        entry(
          ['−' + length(r.settings.c1x), length(r.settings.c1z), fmt(r.mask, 1) + '°', r.hits],
          r,
          fmt(r.seconds, 1) + ' s',
        );
      }
    } else if (mode === 'home') {
      $('finding').textContent = 'Du séjour à la cuisine';
      $('method').textContent =
        'Quatre pièces et un couloir de 1,20 m. Deux piétons traversent le trajet à 2 puis 47 s. Le socle garde son cap. Chaque essai démarre sans carte du logement.';
      $('reading').textContent =
        'La marge est la plus petite distance entre le socle et un obstacle. Avec 70 cm d’ouverture, il reste seulement 25 mm de chaque côté du socle centré. Aucun de ces deux essais ne rejoint la cuisine.';
      headers('Portes', 'Piétons', 'Marge', 'Trajet');
      for (const r of rows)
        entry(
          [fmt(r.settings.door * 100) + ' cm', r.settings.people ? '2' : 'Sans', length(r.margin)],
          r,
          r.ok ? fmt(r.seconds, 1) + ' s' : r.reason,
        );
    } else {
      $('finding').textContent = 'Détecter le vide et freiner à temps';
      $('method').textContent =
        'Chaque configuration est testée dans huit directions, sur trois sols avec trois retards. À 9 cm/s, les quatre sondes en milieu de côté échouent en diagonale. Placées aux coins et visant le sol à 190 mm, elles réussissent les 72 arrêts simulés.';
      $('reading').textContent =
        'Les distances de visée sont mesurées à l’horizontale depuis chaque sonde. La plus petite marge au bord est de 23 mm dans la série à 9 cm/s et 190 mm. Les reflets et les pertes de signal restent à tester.';
      headers('V11', 'Vitesse', 'Retard', 'Arrêt');
      for (const r of rows) {
        const s = r.settings;
        if (s.direction !== +$('testDir').value || s.floor !== +$('testFloor').value) continue;
        entry(
          [
            s.corners ? 'Coins · ' + s.reach + ' mm' : s.v11 === 4 ? '4 côtés' : s.v11 || 'Sans',
            s.slow ? '9 cm/s' : 'Normale',
            s.delay + ' ms',
          ],
          r,
          r.ok ? length(r.margin) : 'Franchi',
        );
      }
    }
  }
  document.querySelectorAll('[data-mode]').forEach((btn) => (btn.onclick = () => study(btn.dataset.mode)));
  $('testDir').onchange = $('testFloor').onchange = () => study('edge');
  $('exportRuns').onclick = () => {
    const fields = [
      'mode',
      'X_plan_mm',
      'Z_mm',
      'Porte_cm',
      'Piétons',
      'Direction_deg',
      'Sol',
      'Retard_ms',
      'V11',
      'Coins',
      'Visée_mm',
      'Limite_9_cm_s',
      'Issue',
      'Durée_s',
      'Marge_mm',
      'Marge_piétons_mm',
      'Masque_deg',
      'Échos_porte',
    ];
    const values = homeRuns.map((r) => {
      const s = { ...P.defaults, ...r.settings };
      return [
        r.mode,
        -s.c1x,
        s.c1z,
        s.door ? fmt(s.door * 100) : '',
        s.people ? 2 : 0,
        s.direction,
        s.floor,
        s.delay,
        s.v11,
        +s.corners,
        s.v11 ? s.reach : null,
        +s.slow,
        r.reason,
        r.seconds,
        r.margin,
        r.personGap,
        r.mask,
        r.hits,
      ];
    });
    download('nano-591-essais.csv', [fields, ...values].map((row) => row.join(';')).join('\n'));
  };
  study('cup');
  clearResults();
  start(true);
  requestAnimationFrame(tick);
})();
