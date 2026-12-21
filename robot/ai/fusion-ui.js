(() => {
  const d = fusionData,
    $ = (id) => document.getElementById(id);
  const { view, update, reset, zoom } = fusionView($('cloud'), d);
  const labels = ['C1 seul', 'C1 + V01 de face', 'C1 + V01 de face et de côté'];
  const guide = [
    'Coupe horizontale à 15,3 cm. Les pieds de table apparaissent sans le plateau.',
    'La caméra sur S3 regarde à 45° vers le bas. Les surfaces derrière Nano restent peu visibles.',
    'Deux vues à ±90° aux positions dégagées de la carte 04. Les zones vides peuvent être invisibles.',
  ];
  const fmt = (x) => x.toFixed(1).replace('.', ',');
  const rate = (i) => fmt((d.counts[i + 1] * 100) / d.counts[0]) + ' %';
  const layers = [d.lidar, d.vision, d.lateral];
  let playing = false,
    start;
  function show() {
    const mode = view.mode;
    for (const b of $('modes').children) b.setAttribute('aria-pressed', String(+b.dataset.mode === mode));
    $('coverage').textContent = rate(mode);
    $('source').textContent = guide[mode];
    $('clock').textContent = fmt(view.time) + ' s';
    $('time').value = Math.round(view.time * 10);
    $('play').textContent = playing ? 'Pause' : view.time === d.seconds ? 'Rejouer' : 'Lire';
    $('blind').checked = view.blind;
    $('hint').hidden = !view.blind;
  }
  view.onDraw = (n) => ($('total').textContent = n.toLocaleString('fr-FR'));
  function change(changes) {
    playing = false;
    update({ time: d.seconds, route: null, blind: false, ...changes });
    show();
  }
  function focus() {
    document.querySelector('.lab').scrollIntoView({ block: 'start' });
  }
  $('reset').onclick = () => {
    reset();
    change({});
  };
  $('top').onclick = () => {
    reset();
    update({ pitch: Math.PI / 2, yaw: 0 });
  };
  $('pan').onclick = () => {
    update({ pan: !view.pan });
    $('pan').setAttribute('aria-pressed', String(view.pan));
  };
  $('plus').onclick = () => zoom(1.3);
  $('minus').onclick = () => zoom(1 / 1.3);
  $('blind').onchange = () => change({ blind: $('blind').checked });
  $('time').oninput = () => change({ time: +$('time').value / 10 });
  let request;
  function frame(now) {
    if (!playing) return;
    const time = Math.min(d.seconds, Math.max(0, (now - start) * 0.02));
    update({ time });
    playing = time < d.seconds;
    show();
    if (playing) request = requestAnimationFrame(frame);
  }
  $('play').onclick = () => {
    if (playing) {
      playing = false;
      cancelAnimationFrame(request);
      show();
      return;
    }
    if (view.time === d.seconds) change({ time: 0 });
    start = performance.now() - view.time / 0.02;
    playing = true;
    show();
    cancelAnimationFrame(request);
    request = requestAnimationFrame(frame);
  };
  $('export').onclick = () => {
    const points = layers
      .slice(0, view.mode + 1)
      .flat()
      .filter((p) => p[3] <= Math.round(view.time * 10));
    const text =
      [
        'ply',
        'format ascii 1.0',
        'comment Nano S - millimetres',
        'element vertex ' + points.length,
        'property float x',
        'property float y',
        'property float z',
        'end_header',
        ...points.map((p) => p.slice(0, 3).join(' ')),
      ].join('\n') + '\n';
    const link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([text], { type: 'application/octet-stream' }));
    link.download = 'nano-s-' + ['c1', 'face', 'fusion'][view.mode] + '.ply';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
  $('swing').textContent =
    'Le balayage latéral complet rencontrerait un obstacle à ' +
    d.sweep[1] +
    ' des ' +
    d.sweep[0] +
    ' positions testées. La carte du C1 en retient ' +
    d.sweep[2] +
    ' pour l’inspection. Le contrôle géométrique y relève ' +
    d.sweep[3] +
    ' contact.';
  labels.forEach((name, mode) => {
    const b = document.createElement('button');
    b.innerHTML =
      name +
      '<span><i style="width:' +
      (d.counts[mode + 1] * 100) / d.counts[0] +
      '%"></i></span><b>' +
      rate(mode) +
      '</b>';
    $('bars').append(b);
    b.onclick = () => {
      change({ mode });
      focus();
    };
    $('modes').children[mode].onclick = () => change({ mode, blind: view.blind });
  });
  const names = {
    table: 'Table',
    bed: 'Lit',
    sofa: 'Canapé',
    counter: 'Plan de travail',
    bath: 'Baignoire',
    washer: 'Lave-vaisselle',
  };
  const dim = (v) => (v ? v.join(' × ') : '—');
  d.dims.forEach(({ kind, actual, observed }, i) => {
    const ext = d.extended[i].observed,
      row = $('dims').insertRow();
    for (const x of [
      names[kind],
      dim(actual),
      dim(observed),
      dim(ext),
      ext ? ext[0] - actual[0] + ' mm' : '—',
    ])
      row.insertCell().textContent = x;
  });
  d.poses.forEach((label, posture) => {
    const row = $('tests').insertRow();
    row.insertCell().textContent = label;
    for (const route of d.routes) {
      const test = route.tests[posture],
        b = document.createElement('button');
      b.textContent = test.first ? 'Contact · ' + fmt((test.first[0] + 1) / 10) + ' s' : test.margin + ' mm';
      if (test.first) b.className = 'contact';
      b.onclick = () => {
        reset();
        change({ route, posture, mode: 2 });
        $('source').textContent =
          label +
          ' · ' +
          { kitchen: 'Cuisine', bed: 'Chambre', bath: 'Salle de bains' }[route.destination] +
          ' · ' +
          (test.first
            ? 'Premier contact du bras à ' + fmt((test.first[0] + 1) / 10) + ' s.'
            : 'Arrivée sans contact. Marge minimale de ' + test.margin + ' mm.');
        focus();
      };
      row.insertCell().append(b);
    }
  });
  show();
})();
