// Builds the "Beat the Line" graph on desmos.com/calculator (uses the page's Calc object).
// Paste into the browser console on https://www.desmos.com/calculator, or run with a browser tool.
// Sliders and the score come first so students on phones see them without scrolling;
// the setup lives in a collapsed folder.
(() => {
  Calc.setBlank();
  const setup = "setup";
  Calc.setExpressions([
    { id: "C", latex: "C=40", sliderBounds: { min: "0", max: "100", step: "0.5" } },
    { id: "D", latex: "D=15", sliderBounds: { min: "-10", max: "30", step: "0.1" } },
    { id: "nS", type: "text", text: "S = total squared error (lower is better)" },
    { id: "S", latex: "S=\\operatorname{total}\\left(E^{2}\\right)" },
    { id: "nc", type: "text", text: "Checks: c₁ = e · 1, c₂ = e · t" },
    { id: "c1", latex: "c_{1}=\\operatorname{total}\\left(E\\right)" },
    { id: "c2", latex: "c_{2}=\\operatorname{total}\\left(TE\\right)" },
    { id: setup, type: "folder", title: "Setup: data, line and errors (no need to open)", collapsed: true },
    { id: "T", latex: "T=\\left[1,2,3\\right]", folderId: setup },
    { id: "Y", latex: "Y=\\left[63,64,83\\right]", folderId: setup },
    { id: "pts", latex: "\\left(T,Y\\right)", color: "#000000", pointSize: "14", folderId: setup },
    { id: "line", latex: "y=C+Dx", color: "#2d70b3", lineWidth: "4", folderId: setup },
    { id: "E", latex: "E=Y-\\left(C+DT\\right)", folderId: setup },
    { id: "seg", latex: "\\left(T,Y-tE\\right)", parametricDomain: { min: "0", max: "1" }, color: "#c74440", lineWidth: "4", folderId: setup },
  ]);
  // setExpressions ignores folderId, so put the setup rows into the folder through the saved state.
  const s = Calc.getState();
  const inSetup = ["T", "Y", "pts", "line", "E", "seg"];
  s.expressions.list.forEach((e) => {
    if (inSetup.includes(e.id)) e.folderId = setup;
    if (e.id === setup) e.collapsed = true;
  });
  Calc.setState(s);
  Calc.setMathBounds({ left: -0.5, right: 4, bottom: 40, top: 100 });
  return "built";
})();
