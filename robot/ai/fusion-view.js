// Orthographic point-cloud viewer. Coordinates and point radii are in mm.
function fusionView(canvas, data) {
  const c = canvas.getContext('2d'),
    pi = Math.PI;
  const view = {
    mode: 2,
    time: data.seconds,
    yaw: -0.51,
    pitch: 0.68,
    zoom: 1,
    dx: 0,
    dy: 0,
    blind: false,
    route: null,
    posture: 1,
  };
  const layers = [data.lidar, data.vision, data.lateral];
  const ramp = [
    [0, 37, 56, 123],
    [220, 46, 109, 170],
    [430, 19, 155, 162],
    [610, 64, 174, 121],
    [770, 218, 162, 43],
    [1020, 204, 82, 43],
  ];
  function color(z) {
    const n = ramp.findIndex((a) => a[0] >= z);
    if (n <= 0) return 'rgb(199,79,44)';
    const left = ramp[n - 1],
      right = ramp[n],
      t = (z - left[0]) / (right[0] - left[0]);
    return 'rgb(' + [1, 2, 3].map((i) => Math.round(left[i] + t * (right[i] - left[i]))).join(',') + ')';
  }
  const palette = Array.from({ length: 121 }, (_, i) => color(i * 10));
  let queued = false;
  function draw() {
    queued = false;
    const w = (canvas.width = 1440),
      h = (canvas.height = 1040);
    const { mode, time, yaw, pitch, zoom, dx, dy, blind, route, posture } = view;
    const cos = Math.cos(yaw),
      sin = Math.sin(yaw),
      up = Math.sin(pitch),
      forward = Math.cos(pitch);
    const scale =
      zoom *
      Math.min(
        1280 / (8100 * Math.abs(cos) + 6600 * Math.abs(sin)),
        945 / ((8100 * Math.abs(sin) + 6600 * Math.abs(cos)) * up + 1180 * forward),
      );
    const X = w * (0.5 + dx),
      Y = h * (0.5 + dy) + 470 * forward * scale;
    const project = (x, y, z = 0) => [
      X + (x * cos - y * sin) * scale,
      Y + ((x * sin + y * cos) * up - z * forward) * scale,
    ];
    function line(a, b, col, width = 1.6) {
      c.strokeStyle = col;
      c.lineWidth = width;
      c.beginPath();
      c.moveTo(...project(...a));
      c.lineTo(...project(...b));
      c.stroke();
    }
    function dot(p, r, col) {
      c.fillStyle = col;
      c.beginPath();
      c.arc(...project(...p), r, 0, 2 * pi);
      c.fill();
    }
    c.lineCap = 'round';
    for (let i = -4000; i <= 4000; i += 500) line([i, -3250], [i, 3250], i % 1000 ? '#e7ebee' : '#d6dfe4');
    for (let i = -3000; i <= 3000; i += 500) line([-4000, i], [4000, i], i % 1000 ? '#e7ebee' : '#d6dfe4');
    if (route) {
      const test = route.tests[posture],
        last = test.first ? test.first[0] : route.points.length - 1;
      for (let i = 1; i <= last; i++) line(route.points[i - 1], route.points[i], '#6d43d7', 7);
    }
    // Painter's algorithm in 10 mm depth slices.
    const buckets = Array.from({ length: 1460 }, () => []);
    let total = 0;
    function add(p, k) {
      const [x, y, z] = p;
      const depth = 730 + Math.floor(((x * sin + y * cos) * forward + z * up) / 10);
      const [a, b] = project(x, y, z);
      buckets[depth].push(a, b, k);
    }
    for (let j = 0; j <= mode; j++) {
      for (const p of layers[j]) {
        if (p[3] > Math.round(time * 10)) break;
        add(p, j ? Math.round(p[2] / 10) : -1);
        total++;
      }
    }
    if (blind && time === data.seconds) for (const p of data.blind) if (p[3] > mode) add(p, -2);
    const r = Math.max(2, scale * 19);
    for (const row of buckets)
      for (let i = 0; i < row.length; i += 3) {
        const k = row[i + 2],
          size = k === -2 ? r * 0.7 : k === -1 ? r * 1.35 : r;
        c.fillStyle = k === -2 ? '#ce4093a8' : k === -1 ? '#1d3768' : palette[k];
        c.fillRect(row[i] - size, row[i + 1] - size, 2 * size, 2 * size);
      }
    if (route) {
      const test = route.tests[posture],
        model = data.model[posture];
      const [x, y] = test.first ? route.points[test.first[0]] : route.points.at(-1);
      const lift = ([a, b, z]) => [x + a, y + b, z];
      const base = [
        [-325, -135, 100],
        [325, -135, 100],
        [325, 135, 100],
        [-325, 135, 100],
        [-325, -135, 100],
      ];
      for (const [path, size] of [
        [base, 95],
        [model.body, 112],
        [model.links, 55],
      ]) {
        for (const [width, col] of [
          [size * scale + 5, '#182233'],
          [size * scale, '#fbfcff'],
        ])
          for (let i = 1; i < path.length; i++) line(lift(path[i - 1]), lift(path[i]), col, width);
      }
      if (test.first) {
        const p = test.first.slice(1);
        dot(p, 29, '#e0323544');
        dot(p, 15, '#fff');
        dot(p, 11, '#cc252b');
      }
    } else if (time < data.seconds) {
      const i = Math.min(Math.floor(time), data.track.length - 1);
      for (let j = 1; j <= i; j++) line(data.track[j - 1], data.track[j], '#6345cb88', 4);
      dot(data.track[i], 15, '#fff');
      dot(data.track[i], 10, '#6846cb');
    }
    view.onDraw?.(total);
  }
  function update(changes = {}) {
    Object.assign(view, changes);
    if (!queued) {
      queued = true;
      requestAnimationFrame(draw);
    }
  }
  const reset = () => update({ yaw: -0.51, pitch: 0.68, zoom: 1, dx: 0, dy: 0 });
  function zoom(factor) {
    update({ zoom: Math.min(6, Math.max(0.65, view.zoom * factor)) });
  }
  let start;
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    start = { x: e.clientX, y: e.clientY, ...view };
  };
  canvas.onlostpointercapture = () => (start = null);
  canvas.onpointermove = (e) => {
    if (!start) return;
    const x = (e.clientX - start.x) / canvas.clientWidth,
      y = (e.clientY - start.y) / canvas.clientHeight;
    if (e.shiftKey || view.pan) update({ dx: start.dx + x, dy: start.dy + y });
    else update({ yaw: start.yaw + 4 * x, pitch: Math.max(0.05, Math.min(pi / 2, start.pitch + 3 * y)) });
  };
  canvas.ondblclick = reset;
  canvas.onkeydown = (e) => {
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', '+', '-'].includes(e.key)) return;
    e.preventDefault();
    if (e.key === 'Home') reset();
    else if (e.key === '+' || e.key === '-') zoom(e.key === '+' ? 1.25 : 0.8);
    else
      update({
        yaw: view.yaw + (e.key === 'ArrowRight' ? 0.2 : e.key === 'ArrowLeft' ? -0.2 : 0),
        pitch: Math.max(
          0.05,
          Math.min(pi / 2, view.pitch + (e.key === 'ArrowUp' ? 0.15 : e.key === 'ArrowDown' ? -0.15 : 0)),
        ),
      });
  };
  update();
  return { update, reset, view, zoom };
}
