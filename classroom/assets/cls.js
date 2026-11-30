/* Shared drawing helpers for the classroom film. Pure functions: scenes call them from one master
   tween's onUpdate, so every frame is a function of timeline time. Data: window.CLASS (assets/data.js). */
window.CL = (() => {
  const D = window.CLASS, R = D.rows, NS = "http://www.w3.org/2000/svg";
  const clamp = (x) => Math.max(0, Math.min(1, x));
  const smooth = (x) => { x = clamp(x); return x * x * x * (x * (x * 6 - 15) + 10); };
  const seg = (t, a, d) => smooth((t - a) / d);
  const lerp = (a, b, u) => a + (b - a) * u;
  const $ = (id) => document.getElementById(id);
  const attrs = (el, o) => { if (el) for (const k in o) el.setAttribute(k, o[k]); };

  // scatter stage: x px 170→1050 over [xmin, xmax]; score 0–100 on px 940→140
  const stage = (xmin, xmax, x0 = 170, x1 = 1050) => ({
    X: (x) => x0 + ((x - xmin) / (xmax - xmin)) * (x1 - x0),
    Y: (y) => 940 - y * 8,
  });
  const lineF = (c) => (x) => c[0] + c[1] * x;
  const quadF = (c) => (x) => c[0] + c[1] * x + c[2] * x * x;

  /* create n children of one svg group once (untimed decoration of a timed scene) */
  function spawn(groupId, tag, n, base) {
    const g = $(groupId);
    if (g.childElementCount) return g.children;
    for (let i = 0; i < n; i++) { const el = document.createElementNS(NS, tag); attrs(el, base); g.appendChild(el); }
    return g.children;
  }

  /* axis ticks + numbers along x for a stage */
  function xTicks(groupId, P, ticks) {
    const g = $(groupId);
    if (g.childElementCount) return;
    ticks.forEach((v) => {
      const l = document.createElementNS(NS, "line");
      attrs(l, { x1: P.X(v), x2: P.X(v), y1: 940, y2: 954, class: "ax" });
      const t = document.createElementNS(NS, "text");
      attrs(t, { x: P.X(v), y: 992, "text-anchor": "middle", class: "tick" }); t.textContent = v;
      g.appendChild(l); g.appendChild(t);
    });
  }

  const pathOf = (f, P, a, b, n = 90) => {
    let d = "";
    for (let i = 0; i <= n; i++) { const x = a + ((b - a) * i) / n; d += `${i ? "L" : "M"}${P.X(x).toFixed(1)},${P.Y(f(x)).toFixed(1)}`; }
    return d;
  };

  return { D, R, NS, clamp, smooth, seg, lerp, $, attrs, stage, lineF, quadF, spawn, xTicks, pathOf };
})();
