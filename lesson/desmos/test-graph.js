// Tests the Beat the Line graph: no expression errors, and S and both checks match hand calculations.
window.__lsq = "running";
(async () => {
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  const h = { S: Calc.HelperExpression({ latex: "S" }), c1: Calc.HelperExpression({ latex: "c_{1}" }),
              c2: Calc.HelperExpression({ latex: "c_{2}" }), E: Calc.HelperExpression({ latex: "E" }) };
  const read = () => ({ S: h.S.numericValue, c1: h.c1.numericValue, c2: h.c2.numericValue, E: h.E.listValue });
  const cases = [[40, 15, 104, 0, -10], [50, 10, 54, 0, 0], [70, 0, 254, 0, 20], [45, 12, 65, 3, 2], [55, 8, 65, -3, -2], [52, 10, 66, -6, -12]];
  const out = [];
  for (const [C, D, S, c1, c2] of cases) {
    Calc.setExpression({ id: "C", latex: `C=${C}` });
    Calc.setExpression({ id: "D", latex: `D=${D}` });
    await wait(600);
    const got = read();
    const ok = Math.abs(got.S - S) < 1e-9 && Math.abs(got.c1 - c1) < 1e-9 && Math.abs(got.c2 - c2) < 1e-9;
    out.push(`${ok ? "PASS" : "FAIL"} C=${C} D=${D} -> S=${got.S} c1=${got.c1} c2=${got.c2} E=[${got.E}] (want S=${S} c1=${c1} c2=${c2})`);
  }
  // slider steps reach the best line exactly
  const st = Calc.getState().expressions.list;
  const sb = (id) => JSON.stringify(st.find((e) => e.id === id).sliderBounds);
  out.push(`sliders C ${sb("C")} D ${sb("D")}`);
  const errs = Object.entries(Calc.expressionAnalysis).filter(([, a]) => a.isError).map(([id, a]) => `${id}: ${a.errorMessage}`);
  out.push(`expression errors: ${errs.length ? errs.join("; ") : "none"}`);
  // leave the graph at its classroom starting line
  Calc.setExpression({ id: "C", latex: "C=40" });
  Calc.setExpression({ id: "D", latex: "D=15" });
  await wait(400);
  window.__lsq = out.join("\n");
})();
"started";
