// Recrystallization slide deck -> recryst_slides.pptx, from the figures of make_figures.py (and the nequip_no_zbl figures in
// recryst/results/nequip_no_zbl/figures) and the numbers in metrics_compare.txt (the same content as recryst_report.pdf). Structured deck (pptx skill), the same theme and
// layouts as phases/report/build_deck.js; figure images for the curves, native tables for the numbers.
// Usage: NODE_PATH=<dir with node_modules/pptxgenjs> PPTX_SKILL=<pptx skill dir> node build_deck.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(path.join(process.env.PPTX_SKILL, "scripts/apply_theme.js"));

const FIG = (n) => { const a = path.join(__dirname, "figures", n + ".png"); return fs.existsSync(a) ? a : path.join(__dirname, "../results/nequip_no_zbl/figures", n + ".png"); };
const ASPECT = (n) => { const b = fs.readFileSync(FIG(n)); return b.readUInt32BE(16) / b.readUInt32BE(20); };
const THEME = {
  name: "Allegro recrystallization", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "0B0B0B", lt1: "FFFFFF", dk2: "104281", lt2: "EEF3FA", accent1: "2A78D6", accent2: "EB6834",
            accent3: "1BAF7A", accent4: "5598E7", accent5: "86B6EF", accent6: "52514E", hlink: "2A78D6", folHlink: "1C5CAB" },
};
const HEX = { ink: "0B0B0B", ink2: "52514E", muted: "898781", grid: "E1E0D9", blue: "2A78D6", navy: "104281", orange: "EB6834", aqua: "1BAF7A", tint: "EEF3FA" };
const W = 13.333, H = 7.5, MX = 0.6, TOP = 1.35;

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Recrystallization of C-doped GST glasses with Allegro potentials";
  const C = pres.SchemeColor;

  pres.defineSlideMaster({
    title: "DARK", background: { color: HEX.navy },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 2.3, w: W - 2 * MX, h: 1.6, fontSize: 38, bold: true, color: C.background1, valign: "bottom" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: MX, y: 4.05, w: W - 2 * MX, h: 2.8, fontSize: 18, color: C.background2, valign: "top" }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT", background: { color: "FFFFFF" },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.35, w: W - 2 * MX, h: 0.85, fontSize: 28, bold: true, color: C.text2, valign: "middle" }, text: "" } },
      { text: { text: "Recrystallization study · nequip_no_zbl (+ nequip_zbl, rushik_zbl_pairwise)", options: { x: MX, y: H - 0.42, w: 9, h: 0.3, fontSize: 10, color: HEX.muted } } },
    ],
    slideNumber: { x: W - MX - 0.6, y: H - 0.42, w: 0.6, h: 0.3, fontSize: 10, color: HEX.muted, align: "right" },
  });

  const content = (section, title) => {
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    return s;
  };
  const bullets = (s, items, opt) => s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { isTextBox: true, fontSize: 16, color: HEX.ink, paraSpaceAfter: 8, valign: "top", margin: 0, ...opt });
  const img = (s, name, x, y, w, objectName, hmax) => {
    const a = ASPECT(name);
    let ww = w, hh = w / a;
    if (hmax && hh > hmax) { hh = hmax; ww = hh * a; }
    s.addImage({ path: FIG(name), x, y, w: ww, h: hh, objectName, altText: objectName });
    return hh;
  };
  const caption = (s, t, y) => s.addText(t, { isTextBox: true, x: MX, y, w: W - 2 * MX, h: 0.4, fontSize: 14, color: HEX.ink2, margin: 0 });
  const tb = (t, o) => ({ text: t, options: { fontSize: 14, color: HEX.ink, ...o } });
  const th = (t) => tb(t, { bold: true, color: "FFFFFF", fill: { color: HEX.navy } });

  // 1. Title
  pres.addSection({ title: "Overview" });
  let s = pres.addSlide({ masterName: "DARK", sectionTitle: "Overview" });
  s.addText("Recrystallization of carbon-doped GST glasses", { placeholder: "title" });
  s.addText("Isothermal anneals 500–700 K, 0–10% C, 4×4×4 cells, 3 replicas\nnequip_no_zbl study; calibration, ramps and GST anneals for all three potentials · December 2026", { placeholder: "body" });
  s.addNotes("Report: recryst/report/recryst_report.pdf. Glasses from the melt-quench study (10 K/ps). Crystallinity: Q4 bond-order criterion 3.9/0.6/4, calibrated per potential.");

  // 2. Main message
  s = content("Overview", "Carbon slows both nucleation and growth");
  const stats = [
    ["5–9×", "later first nucleus at 10% C", "fastest nucleation at 600 K for every composition"],
    ["1.4–3×", "slower interface at 1–2.5% C", "v_flux from segmented grains, 550–650 K"],
    ["~20×", "faster interface from 500 to 650 K", "still rising at 700 K: GST 10.3, 1.07% C 7.2 m/s"],
    ["fewer, larger", "grains with carbon at the 0.65 halt", "C rejected from grains; no refinement in the model"],
  ];
  stats.forEach(([big, lab, sub], i) => {
    const x = MX + (i % 2) * 6.2, y = TOP + 0.15 + Math.floor(i / 2) * 2.75, w = 5.9, h = 2.45;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: HEX.tint }, line: { color: HEX.tint }, objectName: `stat card ${i + 1}` });
    s.addText(big, { isTextBox: true, x: x + 0.35, y: y + 0.25, w: w - 0.7, h: 1.0, fontSize: 40, bold: true, color: HEX.navy, fontFace: "Cambria", margin: 0 });
    s.addText(lab, { isTextBox: true, x: x + 0.35, y: y + 1.3, w: w - 0.7, h: 0.45, fontSize: 17, color: HEX.ink, margin: 0 });
    s.addText(sub, { isTextBox: true, x: x + 0.35, y: y + 1.78, w: w - 0.7, h: 0.45, fontSize: 13, color: HEX.ink2, margin: 0 });
  });
  s.addNotes("nequip_no_zbl. t_nuc GST 47-98 ps, 10% C 315-889 ps. Interface velocity v_flux, not the largest-cluster rate (a coalescence rate, 2.6-20x too high). Grains: 32/28/24 per cell at 600 K, 11/8/6 at 650 K for 0/1.07/2.54% C.");

  // 3. Method
  s = content("Overview", "Method: calibrate, ramp, anneal, segment grains");
  const steps = [["Calibrate", "Q4 criterion", "3.9 / 0.6 / 4 for all three potentials"], ["Ramp", "0.2 K/ps to 900 K", "centres the grid"],
                 ["Anneal", "500–700 K, ≤ 2 ns", "halt at xfracGST 0.65"], ["Grains", "OVITO PTM, Te sublattice", "v_flux: grain growth / area"]];
  const bw = 2.75, gap = (W - 2 * MX - 4 * bw) / 3;
  steps.forEach(([a, b, c], i) => {
    const x = MX + i * (bw + gap), y = TOP + 0.4;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: bw, h: 1.95, rectRadius: 0.12, fill: { color: HEX.tint }, line: { color: HEX.tint }, objectName: `step ${i + 1}` });
    s.addText([{ text: a, options: { bold: true, fontSize: 18, breakLine: true } }, { text: b, options: { fontSize: 14, breakLine: true } }, { text: c, options: { fontSize: 12 } }],
      { isTextBox: true, x: x + 0.15, y: y + 0.2, w: bw - 0.3, h: 1.6, color: HEX.ink, valign: "top", margin: 0 });
  });
  bullets(s, ["t_nuc: largest crystalline cluster passes the nucleated size (2× the glass's largest cluster)",
              "t_inc, t50: xfracGST 5% and 50% of the way to 0.65 (10% C: 0.40)",
              "v_flux: merge-corrected growth of all grains / (n_Te × grain area), up to xfracGST 0.45",
              "Perfect crystal reads 0.95, the glass 0.04–0.09"], { x: MX, y: TOP + 2.75, w: W - 2 * MX, h: 2.6 });
  s.addNotes("Analysis: analysis/recryst_summary.py, analysis/grains.py, analysis/plot_grains.py. Anisotropic barostat, 0 bar.");

  // 4. Calibration
  pres.addSection({ title: "Three potentials" });
  s = content("Three potentials", "All three calibrate to the same criterion");
  img(s, "calib_compare", MX, TOP + 0.05, W - 2 * MX, "calibration references per potential", 3.9);
  s.addTable([
    [th("criterion 3.9/0.6/4"), th("crystal min"), th("glass max"), th("margin")],
    [tb("nequip_no_zbl"), tb("0.808"), tb("0.092"), tb("0.716")],
    [tb("nequip_zbl"), tb("0.807"), tb("0.087"), tb("0.720")],
    [tb("rushik_zbl_pairwise"), tb("0.804"), tb("0.087"), tb("0.717")],
  ], { x: MX, y: TOP + 4.1, w: 7.6, colW: [2.6, 1.7, 1.6, 1.7], rowH: 0.3, border: { type: "solid", pt: 0.75, color: HEX.grid }, valign: "middle", objectName: "calibration table" });
  s.addNotes("Crystal references: rocksalt of each composition (to 5.14% C); glass references: each composition, 300-700 K.");

  // 5. Ramps
  s = content("Three potentials", "Slow ramps crystallize at the same temperatures");
  img(s, "ramp_compare", MX, TOP + 0.05, W - 2 * MX, "xfracGST on the 0.2 K/ps ramp per potential", 3.9);
  bullets(s, ["GST 583–586 K, 5.14% C 650–662 K, 9.96% C none below 900 K, in every potential",
              "The 500–700 K grid brackets fast crystallization; 900 K stays below every apparent melting point"],
          { x: MX, y: TOP + 4.1, w: W - 2 * MX, h: 1.3, fontSize: 15 });
  s.addNotes("20 K running mean. The crystal disorders again above about 850 K.");

  // 6. Phase A
  s = content("Three potentials", "GST anneals: the ZBL potentials match");
  img(s, "phaseA_x0", MX, TOP + 0.05, W - 2 * MX, "x0 anneals per Ta and potential", 2.9);
  img(s, "phaseA_times", MX, TOP + 3.05, 6.4, "t_inc and t50 of the x0 anneals", 2.35);
  bullets(s, ["t50 within 10% at 550–650 K; same incubation", "500 K: t50 998 / 1012 vs 879 ps (13–15% slower)", "700 K: 1 of 3 nucleates; one grain, 10–11 m/s"],
          { x: MX + 6.7, y: TOP + 3.2, w: W - 2 * MX - 6.7, h: 2.2, fontSize: 14 });
  s.addNotes("All 45 runs finished 16 Dec 2026. 700 K single-grain velocity: nequip_zbl 11.0, rushik_zbl_pairwise 10.3 m/s; nequip_no_zbl 10.3 and 12.3 m/s. t_nuc not compared across potentials (different calibrated nucleated sizes). XSTOP = X_END = 0.65 and the 500-700 K grid stand for both ZBL potentials.");

  // 7. Nucleation
  pres.addSection({ title: "nequip_no_zbl" });
  s = content("nequip_no_zbl", "Carbon delays nucleation at every temperature");
  img(s, "growth_times", MX, TOP + 0.05, 7.6, "t_nuc and t50 against Ta per composition", 4.9);
  s.addTable([
    [th("t_nuc (ps)"), th("500 K"), th("600 K"), th("650 K")],
    [tb("GST"), tb("53"), tb("47"), tb("98")],
    [tb("1.07% C"), tb("145"), tb("95"), tb("146")],
    [tb("2.54% C"), tb("227"), tb("138"), tb("340")],
    [tb("5.14% C"), tb("349"), tb("167"), tb("448")],
    [tb("9.96% C"), tb("430"), tb("315"), tb("889")],
  ], { x: MX + 7.9, y: TOP + 0.2, w: W - 2 * MX - 7.9, colW: [1.45, 1.0, 1.0, 0.98], rowH: 0.36, border: { type: "solid", pt: 0.75, color: HEX.grid }, valign: "middle", objectName: "t_nuc table" });
  bullets(s, ["Shortest incubation at 600 K for every composition", "500–650 K: 3 of 3 runs nucleate everywhere"],
          { x: MX + 7.9, y: TOP + 2.6, w: W - 2 * MX - 7.9, h: 2.0, fontSize: 14 });
  s.addNotes("Mean of 3 replicas; stds in the report's Table 1. At 700 K only GST nucleates within 2 ns.");

  // 8. Velocity
  s = content("nequip_no_zbl", "Interface velocity rises 20-fold and is still rising at 700 K");
  img(s, "vflux", MX, TOP + 0.05, 7.4, "v_flux against Ta", 4.9);
  bullets(s, ["GST 0.31 → 5.9 m/s (500 → 650 K), 10.3 at 700 K",
              "Carbon: 1.4–1.8× slower at 1.07%, 2.5–3× at 2.54%",
              "Dashed: largest-cluster rate, a coalescence rate, 2.6–20× too high",
              "Single-nucleus runs at 700 K: the two methods agree"],
          { x: MX + 7.7, y: TOP + 0.3, w: W - 2 * MX - 7.7, h: 4.6, fontSize: 15 });
  s.addNotes("Budget check: with v_flux the predicted crystal fraction is 0.69-0.89 of the observed one; with the cluster rate 3.2-7.3x. Single-grain controls: GST 700 K r3 10.3 vs 9.9, r4 12.3 vs 10.8; 1.07% C 700 K 7.7 vs 7.2 m/s.");

  // 9. Grains
  s = content("nequip_no_zbl", "Carbon gives fewer, larger grains and stays outside them");
  img(s, "grains_count", MX, TOP + 0.05, 5.6, "grains per cell", 4.0);
  img(s, "grains_carbon", MX + 5.9, TOP + 0.3, W - 2 * MX - 5.9, "C in grain interiors relative to Ge/Sb", 2.6);
  bullets(s, ["At the 0.65 halt: 32 / 28 / 24 grains at 600 K, 11 / 8 / 6 at 650 K (0 / 1.07 / 2.54% C)",
              "Equal crystal fraction: same grain sizes; C in grain interiors 2–10% of Ge/Sb"],
          { x: MX, y: TOP + 4.25, w: W - 2 * MX, h: 1.2, fontSize: 15 });
  s.addNotes("Carbon slows nucleation (x1.5-3.5) at least as much as growth (x1.4-3), so the model does not show the grain refinement by carbon seen in experiments.");

  // 10. 700 K
  s = content("nequip_no_zbl", "At 700 K nucleation becomes a rare event");
  img(s, "t700", MX, TOP + 0.05, W - 2 * MX, "xfracGST at 700 K", 3.5);
  bullets(s, ["GST: 2 of 6 runs crystallize in 2 ns; 1.07% C: all 3 by 2.1–3.1 ns; 2.54% C: none in 4 ns",
              "Each run grows from one nucleus: 700 K measures v directly, nucleation only as single events"],
          { x: MX, y: TOP + 3.8, w: W - 2 * MX, h: 1.5, fontSize: 15 });
  s.addNotes("1.07% C t_nuc rises from 0.15 ns at 650 K to 2.1-3.1 ns at 700 K.");

  // 11. Conclusions
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "nequip_no_zbl" });
  s.addText("Conclusions", { placeholder: "title" });
  s.addText([
    { text: "Carbon delays nucleation 5–9× at 10% C and slows the interface 1.4–3× at 1–2.5% C", options: { bullet: true, breakLine: true } },
    { text: "Measure the interface velocity from grains: the largest cluster grows by coalescence", options: { bullet: true, breakLine: true } },
    { text: "Carbon is rejected from the grains but coarsens them", options: { bullet: true, breakLine: true } },
    { text: "Both ZBL potentials anneal GST like nequip_no_zbl", options: { bullet: true } },
  ], { placeholder: "body", paraSpaceAfter: 8 });
  s.addNotes("Caveats: 3 replicas, one cell size; above 650 K one or two nucleation events per cell; v_flux is an early-growth value (up to xfracGST 0.45).");

  const out = path.join(__dirname, "recryst_slides.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
}
main();
