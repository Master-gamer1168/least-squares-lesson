// Tests the 3D projection graph against hand calculations (b = (6,0,0), a1 = (1,1,1), a2 = (0,1,2), p = (5,2,-1)).
window.__proj = "running";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const names = { d: "d", dm: "d_{min}", k1: "k_{1}", k2: "k_{2}", s1: "s_{1}", s2: "s_{2}", Cp: "C_{p}", Dp: "D_{p}" };
  const h = Object.fromEntries(Object.entries(names).map(([k, l]) => [k, Calc.HelperExpression({ latex: l })]));
  const r6 = Math.sqrt(6);
  // [C, D, d, k1, k2]; s1 and s2 must both equal d², d_min must stay √6
  const cases = [[2, 1, Math.sqrt(41), -3, -11], [5, -3, r6, 0, 0], [0, 0, 6, 6, 0], [4, -2, Math.sqrt(8), 0, -2], [5.5, -3.2, null, null, null]];
  const out = [];
  for (const [C, D, d, k1, k2] of cases) {
    Calc.setExpression({ id: "C", latex: `C=${C}` });
    Calc.setExpression({ id: "D", latex: `D=${D}` });
    await wait(700);
    const g = Object.fromEntries(Object.keys(h).map((k) => [k, h[k].numericValue]));
    const near = (a, b) => Math.abs(a - b) < 1e-9;
    let ok = near(g.dm, r6) && near(g.s1, g.d * g.d) && near(g.s2, g.d * g.d) && near(g.Cp, 5) && near(g.Dp, -3) && g.d >= g.dm - 1e-12;
    if (d !== null) ok = ok && near(g.d, d);
    if (k1 !== null) ok = ok && near(g.k1, k1) && near(g.k2, k2);
    out.push(`${ok ? "PASS" : "FAIL"} C=${C} D=${D} -> d=${g.d.toFixed(4)} dmin=${g.dm.toFixed(4)} k1=${g.k1} k2=${g.k2} s1=${g.s1.toFixed(4)} s2=${g.s2.toFixed(4)} Cp=${g.Cp} Dp=${g.Dp}`);
  }
  const errs = Object.entries(Calc.expressionAnalysis).filter(([, a]) => a.isError).map(([id, a]) => `${id}: ${a.errorMessage}`);
  out.push(`expression errors: ${errs.length ? errs.join("; ") : "none"}`);
  Calc.setExpression({ id: "C", latex: "C=2" });
  Calc.setExpression({ id: "D", latex: "D=1" });
  await wait(400);
  window.__proj = out.join("\n");
})();
"started";
