/* Shared geometry for the least-squares film. Pure functions of their inputs: scenes call them
   from a single master tween's onUpdate, so every frame is a function of timeline time. */
window.LS = (() => {
  // ---- the data and the 2D home stage (SPEC: 16 px = 1 score point, both axes)
  const T = [1, 2, 3], B = [63, 64, 83];
  const PX = 880 / 3.5;                                  // px per hour
  const X = (t) => 170 + t * PX;
  const Y = (s) => 940 - (s - 40) * 16;
  const UNIT = 16;                                       // px per score point (vertical)

  const clamp = (x) => Math.max(0, Math.min(1, x));
  const smooth = (x) => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
  const seg = (t, start, dur) => smooth((t - start) / dur);  // eased 0→1 window
  const lerp = (a, b, u) => a + (b - a) * u;
  const $ = (id) => document.getElementById(id);
  const attrs = (el, o) => { if (el) for (const k in o) el.setAttribute(k, o[k]); };

  function setLine(id, C, D, t0 = 0, t1 = 3.5) {
    attrs($(id), { x1: X(t0), y1: Y(C + D * t0), x2: X(t1), y2: Y(C + D * t1) });
  }

  /* red misses and their squares for the line C + D t; returns the total squared error */
  function misses(prefix, C, D) {
    let total = 0;
    T.forEach((t, i) => {
      const p = C + D * t, e = B[i] - p, side = Math.abs(e) * UNIT;
      total += e * e;
      attrs($(`${prefix}-miss-${i}`), { x1: X(t), x2: X(t), y1: Y(p), y2: Y(B[i]) });
      attrs($(`${prefix}-sq-${i}`), { x: X(t), y: Math.min(Y(p), Y(B[i])), width: side, height: side });
    });
    return total;
  }

  // ---- 3D: ℝ³ drawn as the column-space "floor", seen 20° above its surface
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
  const unit = (a) => mul(a, 1 / Math.hypot(...a));
  const U1 = unit([1, 1, 1]), U2 = unit([-1, 0, 1]), N = unit([1, -2, 1]);   // plane basis + normal
  const Bv = [63, 64, 83], P = [60, 70, 80], E = sub(Bv, P);                 // b, its shadow, the error
  const pred = (C, D) => [C + D, C + 2 * D, C + 3 * D];
  const ELEV = (20 * Math.PI) / 180;

  /* cam: {tgt:[x,y,z], s: px per unit, phi: yaw in the plane, cx, cy} → world → screen [x, y] */
  function projector(cam) {
    const c = Math.cos(cam.phi), s = Math.sin(cam.phi);
    const H = add(mul(U1, c), mul(U2, s)), Dp = add(mul(U1, -s), mul(U2, c));
    const up = add(mul(N, Math.cos(ELEV)), mul(Dp, Math.sin(ELEV)));
    return (v) => { const w = sub(v, cam.tgt); return [cam.cx + cam.s * dot(w, H), cam.cy - cam.s * dot(w, up)]; };
  }

  /* chalk arrow: line id + head id (polygon), screen coords */
  function arrow(prefix, a, b, head = 24) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
    const h = Math.min(head, L * 0.45), bx = b[0] - ux * h * 0.8, by = b[1] - uy * h * 0.8;
    attrs($(`${prefix}-line`), { x1: a[0], y1: a[1], x2: bx, y2: by });
    attrs($(`${prefix}-head`), {
      points: `${b[0]},${b[1]} ${b[0] - ux * h - uy * h * 0.45},${b[1] - uy * h + ux * h * 0.45} ` +
              `${b[0] - ux * h + uy * h * 0.45},${b[1] - uy * h - ux * h * 0.45}`,
    });
  }

  /* draws the plane patch and grid around the camera target; h1/h2 are half-sizes in world units */
  function floor(prefix, pr, centre, h1, h2, lines = 8) {
    const c0 = sub(centre, mul(N, dot(sub(centre, P), N)));          // centre projected onto the plane
    const at = (a, b) => pr(add(add(c0, mul(U1, a)), mul(U2, b)));
    const corners = [at(-h1, -h2), at(h1, -h2), at(h1, h2), at(-h1, h2)];
    attrs($(`${prefix}-plane`), { points: corners.map((p) => p.join(",")).join(" ") });
    let d = "";
    for (let i = 0; i <= lines; i++) {
      const k = -1 + (2 * i) / lines, p1 = at(k * h1, -h2), p2 = at(k * h1, h2), q1 = at(-h1, k * h2), q2 = at(h1, k * h2);
      d += `M${p1[0]},${p1[1]}L${p2[0]},${p2[1]}M${q1[0]},${q1[1]}L${q2[0]},${q2[1]}`;
    }
    attrs($(`${prefix}-grid`), { d });
  }

  /* right-angle mark at the shadow p, between the error (up) and an in-plane direction */
  function rightAngle(id, pr, k) {
    const dirIn = unit(sub(pred(52, 8), P));
    const a = pr(add(P, mul(dirIn, k))), b = pr(add(add(P, mul(dirIn, k)), mul(N, k))), c = pr(add(P, mul(N, k)));
    attrs($(id), { points: `${a.join(",")} ${b.join(",")} ${c.join(",")}` });
  }

  function place(id, xy, dx = 0, dy = 0) {
    const el = $(id);
    if (el) { el.style.left = `${xy[0] + dx}px`; el.style.top = `${xy[1] + dy}px`; }
  }

  return { T, B, X, Y, UNIT, clamp, smooth, seg, lerp, $, attrs, setLine, misses,
           dot, add, sub, mul, unit, U1, U2, N, Bv, P, E, pred, projector, arrow, floor, rightAngle, place };
})();
