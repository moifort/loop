// Shared metric drawing primitives for the two apartment exercises.
function roomArt(c) {
  const P = Perception,
    tau = 2 * Math.PI,
    ink = '#30373b',
    teal = '#087f79',
    orange = '#d77a19';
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
  function robot(p, twin) {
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
  return { shape, box, dot, line, seg, label, furniture, robot };
}
