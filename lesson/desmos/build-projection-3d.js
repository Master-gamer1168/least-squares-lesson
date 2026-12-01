// Builds "Closest point = projection" on desmos.com/3d (uses the page's Calc object).
// Paste into the browser console on https://www.desmos.com/3d, or run with a browser tool.
// Col A is the plane spanned by the columns a1 = (1,1,1) and a2 = (0,1,2); b = (6,0,0)
// (the practice data (0,6), (1,0), (2,0)). Drag C and D to move Ax = C·a1 + D·a2 around the plane:
// the distance |b − Ax| is smallest exactly at p = proj(b), where b − Ax is perpendicular to the plane.
(() => {
  Calc.setBlank();
  const setup = "setup";
  const L = (id, latex, more = {}) => ({ id, latex, ...more });
  Calc.setExpressions([
    { id: "n0", type: "text", text: "Drag C and D to move Ax (orange) around Col A (the blue plane). Make the red distance as short as you can." },
    L("C", "C=2", { sliderBounds: { min: "-5", max: "10", step: "0.1" } }),
    L("D", "D=1", { sliderBounds: { min: "-10", max: "5", step: "0.1" } }),
    L("d", "d=\\left|b-P\\right|"),
    { id: "n1", type: "text", text: "Shortest possible distance, at p = proj(b):" },
    L("dm", "d_{min}=\\left|b-p\\right|"),
    { id: "n2", type: "text", text: "Checks: (b − Ax) · a₁ and (b − Ax) · a₂. Both are 0 only at p." },
    L("k1", "k_{1}=I\\left(b-P,a_{1}\\right)"),
    L("k2", "k_{2}=I\\left(b-P,a_{2}\\right)"),
    { id: "n3", type: "text", text: "Why p wins (Pythagoras): s₁ = d² always equals s₂ = d_min² + |p − Ax|², so d ≥ d_min." },
    L("s1", "s_{1}=d^{2}"),
    L("s2", "s_{2}=d_{min}^{2}+\\left|p-P\\right|^{2}"),
    L("snap", "C\\to C_{p},D\\to D_{p}"),
    { id: "n4", type: "text", text: "↑ Click the arrow button on that row to jump straight to the projection (C_p, D_p = x̂ from the normal equations)." },
    { id: "n5", type: "text", text: "Drag empty space in the 3D view to rotate it. Turn it until you see the plane edge-on: the green dashed line from p to b meets the plane at a right angle." },

    { id: setup, type: "folder", title: "Setup: A, b, the plane and the normal equations", collapsed: true },
    L("a1", "a_{1}=\\left(1,1,1\\right)", { hidden: true }),
    L("a2", "a_{2}=\\left(0,1,2\\right)", { hidden: true }),
    L("b", "b=\\left(6,0,0\\right)", { color: "#000000", label: "b", showLabel: true }),
    L("I", "I\\left(u,v\\right)=u.x\\cdot v.x+u.y\\cdot v.y+u.z\\cdot v.z"),
    L("P", "P=Ca_{1}+Da_{2}", { color: "#fa7e19", label: "Ax", showLabel: true }),
    // normal equations AᵀA x̂ = Aᵀb, solved with the 2×2 inverse
    L("m11", "m_{11}=I\\left(a_{1},a_{1}\\right)"),
    L("m12", "m_{12}=I\\left(a_{1},a_{2}\\right)"),
    L("m22", "m_{22}=I\\left(a_{2},a_{2}\\right)"),
    L("h1", "h_{1}=I\\left(a_{1},b\\right)"),
    L("h2", "h_{2}=I\\left(a_{2},b\\right)"),
    L("Ch", "C_{p}=\\frac{m_{22}h_{1}-m_{12}h_{2}}{m_{11}m_{22}-m_{12}^{2}}"),
    L("Dh", "D_{p}=\\frac{m_{11}h_{2}-m_{12}h_{1}}{m_{11}m_{22}-m_{12}^{2}}"),
    L("p", "p=C_{p}a_{1}+D_{p}a_{2}", { color: "#388c46", label: "p = proj(b)", showLabel: true }),
    // the plane Col A, drawn as a parallelogram patch: corners s·a1 + t·a2 for s in [-2, 8], t in [-5, 3]
    L("q1", "q_{1}=-2a_{1}-5a_{2}", { hidden: true }),
    L("q2", "q_{2}=8a_{1}-5a_{2}", { hidden: true }),
    L("q3", "q_{3}=8a_{1}+3a_{2}", { hidden: true }),
    L("q4", "q_{4}=-2a_{1}+3a_{2}", { hidden: true }),
    L("plane", "\\operatorname{triangle}\\left(\\left[q_{1},q_{1}\\right],\\left[q_{2},q_{3}\\right],\\left[q_{3},q_{4}\\right]\\right)", { color: "#2d70b3" }),
    L("va1", "\\operatorname{vector}\\left(\\left(0,0,0\\right),a_{1}\\right)", { color: "#6042a6" }),
    L("va2", "\\operatorname{vector}\\left(\\left(0,0,0\\right),a_{2}\\right)", { color: "#6042a6" }),
    L("vb", "\\operatorname{vector}\\left(\\left(0,0,0\\right),b\\right)", { color: "#000000" }),
    L("err", "\\operatorname{segment}\\left(P,b\\right)", { color: "#c74440" }),
    L("perp", "\\operatorname{segment}\\left(p,b\\right)", { color: "#388c46", lineStyle: "DASHED" }),
    L("leg", "\\operatorname{segment}\\left(p,P\\right)", { color: "#707070", lineStyle: "DOTTED" }),
  ]);
  // setExpressions ignores folderId, so move the setup rows into the folder through the saved state.
  const s = Calc.getState();
  let inFolder = false;
  s.expressions.list.forEach((e) => {
    if (e.id === setup) { inFolder = true; e.collapsed = true; return; }
    if (inFolder) e.folderId = setup;
  });
  // 3D keeps the box in a latex stash that overrides viewport, so set both.
  const box = { xmin: -2, xmax: 8, ymin: -4, ymax: 6, zmin: -4, zmax: 6 };
  s.graph.viewport = { ...box };
  s.graph.__v12ViewportLatexStash = Object.fromEntries(Object.entries(box).map(([k, v]) => [k, String(v)]));
  Calc.setState(s);
  return "built";
})();
