// Melt-quench comparison slide deck -> meltquench_slides.pptx, from the figures of make_figures.py and the numbers in
// metrics_compare.txt (the same content as meltquench_report.pdf). Structured deck (pptx skill), the same theme and
// layouts as phases/report/build_deck.js; figure images for the curves, native tables for the numbers.
// Usage: NODE_PATH=<dir with node_modules/pptxgenjs> PPTX_SKILL=<pptx skill dir> node build_deck.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(path.join(process.env.PPTX_SKILL, "scripts/apply_theme.js"));

const FIG = (n) => path.join(__dirname, "figures", n + ".png");
const ASPECT = (n) => { const b = fs.readFileSync(FIG(n)); return b.readUInt32BE(16) / b.readUInt32BE(20); };
const THEME = {
  name: "Allegro melt-quench comparison", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "0B0B0B", lt1: "FFFFFF", dk2: "104281", lt2: "EEF3FA", accent1: "2A78D6", accent2: "EB6834",
            accent3: "1BAF7A", accent4: "5598E7", accent5: "86B6EF", accent6: "52514E", hlink: "2A78D6", folHlink: "1C5CAB" },
};
const HEX = { ink: "0B0B0B", ink2: "52514E", muted: "898781", grid: "E1E0D9", blue: "2A78D6", navy: "104281", orange: "EB6834", aqua: "1BAF7A", tint: "EEF3FA" };
const W = 13.333, H = 7.5, MX = 0.6, TOP = 1.35;

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = "Three Allegro potentials: melt-quenched glasses and melting";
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
      { text: { text: "Melt-quench study · nequip_no_zbl, nequip_zbl, rushik_zbl_pairwise", options: { x: MX, y: H - 0.42, w: 9, h: 0.3, fontSize: 10, color: HEX.muted } } },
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
  s.addText("Three Allegro potentials: melt-quenched glasses and melting", { placeholder: "title" });
  s.addText("Ge₂Sb₂Te₅ + 0–10% C, 4×4×4 cells, 10 K/ps, 3 replicas; rocksalt and trigonal melting\nnequip_no_zbl · nequip_zbl · rushik_zbl_pairwise · December 2026", { placeholder: "body" });
  s.addNotes("Same three potentials as the phases comparison: no short-range term (nequip_no_zbl), ZBL for every pair to the 6 A cutoff (nequip_zbl), per-pair ZBL at the edge of the training data (rushik_zbl_pairwise). Report: meltquench/report/meltquench_report.pdf.");

  // 2. Main message
  s = content("Overview", "The three potentials make the same glass");
  const stats = [
    ["≤ 0.005 g/cm³", "glass density, every composition", "about the replica scatter; −2.3% from 0 to 10% C for all"],
    ["≤ 24 K", "apparent melting point gap", "within 11 K at 0–5% C; trigonal 1299–1304 K for all"],
    ["0.15–0.37%", "nequip_zbl liquid lighter at 1500 K", "the one property ZBL moves beyond the scatter"],
    ["1.09 Å", "closest C–C in the liquid, every potential", "ZBL changes neither the contacts nor the glass"],
  ];
  stats.forEach(([big, lab, sub], i) => {
    const x = MX + (i % 2) * 6.2, y = TOP + 0.15 + Math.floor(i / 2) * 2.75, w = 5.9, h = 2.45;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: HEX.tint }, line: { color: HEX.tint }, objectName: `stat card ${i + 1}` });
    s.addText(big, { isTextBox: true, x: x + 0.35, y: y + 0.25, w: w - 0.7, h: 1.0, fontSize: 40, bold: true, color: HEX.navy, fontFace: "Cambria", margin: 0 });
    s.addText(lab, { isTextBox: true, x: x + 0.35, y: y + 1.3, w: w - 0.7, h: 0.45, fontSize: 17, color: HEX.ink, margin: 0 });
    s.addText(sub, { isTextBox: true, x: x + 0.35, y: y + 1.78, w: w - 0.7, h: 0.45, fontSize: 13, color: HEX.ink2, margin: 0 });
  });
  s.addNotes("Glass density differs by at most 0.005 g/cc; Tm_app by at most 24 K (nequip_zbl at 10% C, 954 +- 17 vs 978 +- 5 K). The only resolved differences: nequip_zbl's lighter liquid and slightly more C-C bonding at 2.5-5% C in both ZBL potentials.");

  // 3. Method
  s = content("Overview", "Method: one protocol, the same seeds, three potentials");
  const steps = [["Build", "4×4×4 rocksalt", "0, 1.07, 2.54, 5.14, 9.96% C; 29.5k–32.8k atoms"], ["Melt", "10 K/ps to 1500 K", "100 ps hold; MSD gate ≥ 100 Å²"],
                 ["Quench", "10 K/ps to 300 K", "50 ps at 300 K for structure"], ["Trigonal", "31 104 atoms", "heated at 10 K/ps; C at SbTe3 sites"]];
  const bw = 2.75, gap = (W - 2 * MX - 4 * bw) / 3;
  steps.forEach(([a, b, c], i) => {
    const x = MX + i * (bw + gap), y = TOP + 0.4;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: bw, h: 1.95, rectRadius: 0.12, fill: { color: HEX.tint }, line: { color: HEX.tint }, objectName: `step ${i + 1}` });
    s.addText([{ text: a, options: { bold: true, fontSize: 18, breakLine: true } }, { text: b, options: { fontSize: 14, breakLine: true } }, { text: c, options: { fontSize: 12 } }],
      { isTextBox: true, x: x + 0.15, y: y + 0.2, w: bw - 0.3, h: 1.6, color: HEX.ink, valign: "top", margin: 0 });
  });
  bullets(s, ["3 replicas per composition and potential, the same seeds; mean ± sample std",
              "Tm_app: steepest density drop on the heat, a superheating limit (upper bound on Tm)",
              "Tg: bilinear fit to the quench; coordination with fixed bond cutoffs over the last 50 ps",
              "All 45 runs pass the MSD gate (smallest per-species MSD 318–651 Å²)"], { x: MX, y: TOP + 2.75, w: W - 2 * MX, h: 2.6 });
  s.addNotes("Protocol: meltquench/README.md; settings meltquench/params/<MODEL_ID>.sh, identical for the three potentials. Analysis: analysis/mq_summary.py and analysis/mq_structure.py.");

  // 4. Properties
  pres.addSection({ title: "Glass and liquid" });
  s = content("Glass and liquid", "Densities and melting points against carbon");
  img(s, "properties_vs_C", MX, TOP + 0.05, W - 2 * MX, "glass and liquid density, Tm_app and Tg against C", 3.6);
  bullets(s, ["Glass density within 0.005 g/cm³; Tm_app within 11 K at 0–5% C (largest gap at 10% C: 954 ± 17 vs 978 ± 5 K)",
              "Carbon lowers Tm_app by 160–190 K at 10% C in every potential; Tg not resolved (scatter up to 53 K, no trend)"],
          { x: MX, y: TOP + 3.85, w: W - 2 * MX, h: 1.5, fontSize: 15 });
  s.addNotes("Mean +- sample std of 3 replicas. Numbers: metrics_compare.txt and the report's Table 1.");

  // 5. Differences
  s = content("Glass and liquid", "Only the liquid density separates the potentials");
  img(s, "diff_vs_noz", MX, TOP + 0.05, W - 2 * MX, "differences from nequip_no_zbl", 3.6);
  s.addTable([
    [th("ρ liquid, 1500 K (g/cm³)"), th("0% C"), th("2.54% C"), th("9.96% C")],
    [tb("nequip_no_zbl"), tb("5.472"), tb("5.463"), tb("5.388")],
    [tb("nequip_zbl"), tb("5.464"), tb("5.450"), tb("5.368")],
    [tb("rushik_zbl_pairwise"), tb("5.476"), tb("5.464"), tb("5.388")],
  ], { x: MX, y: TOP + 3.85, w: 7.0, colW: [2.95, 1.35, 1.35, 1.35], rowH: 0.36, border: { type: "solid", pt: 0.75, color: HEX.grid }, valign: "middle", objectName: "liquid density table" });
  bullets(s, ["nequip_zbl: −0.15% to −0.37%, growing with C; scatter ≤ 0.001", "Gone in the glass (≤ 0.005 g/cm³)"],
          { x: MX + 7.4, y: TOP + 3.9, w: W - 2 * MX - 7.4, h: 1.4, fontSize: 15 });
  s.addNotes("Error bars in the figure: the two replica stds in quadrature. Presumably the repulsion for every pair out to 6 A adds a little pressure in the hot liquid. rushik_zbl_pairwise reads 40-55 K lower Tg at 1-2.5% C, about two combined stds.");

  // 6. Density vs T
  s = content("Glass and liquid", "Heat and quench curves lie on top of each other");
  img(s, "density_vs_T", MX, TOP + 0.05, W - 2 * MX, "density on the heat and quench, x0 and x10", 4.6);
  caption(s, "The only visible gap: the nequip_zbl liquid at 9.96% C. Thick: heat; thin: quench; mean of 3 replicas.", TOP + 4.8);
  s.addNotes("10 K/ps heat 300 -> 1500 K and quench 1500 -> 300 K.");

  // 7. Coordination
  pres.addSection({ title: "Structure" });
  s = content("Structure", "Coordination within 0.02; ZBL bonds a little more C to C");
  img(s, "coordination", MX, TOP + 0.05, W - 2 * MX, "coordination and C-C bonding against C", 3.5);
  bullets(s, ["Z_Ge, Z_Sb, Z_Te within 0.02 (rushik_zbl_pairwise ~0.01 higher, about one replica std)",
              "C bonded to C at 2.54% C: 0.59 (nequip_zbl), 0.57 (rushik) vs 0.51; at 5.14%: 0.75, 0.76 vs 0.70"],
          { x: MX, y: TOP + 3.75, w: W - 2 * MX, h: 1.5, fontSize: 15 });
  s.addNotes("Fixed bond cutoffs, glass at 300 K, last 50 ps. At 1.07% and 9.96% C the three agree on C-C bonding.");

  // 8. S(q), angles, DFT
  s = content("Structure", "Same S(q) and bond angles; all consistent with DFT");
  img(s, "glass_structure", MX, TOP + 0.05, W - 2 * MX, "S_NN(q), Ge and C bond angles", 3.3);
  s.addTable([
    [th("glass vs DFT (x0)"), th("density"), th("largest |ΔZ|"), th("verdict")],
    [tb("nequip_no_zbl"), tb("+0.01%"), tb("0.14"), tb("CONSISTENT")],
    [tb("nequip_zbl"), tb("−0.02%"), tb("0.12"), tb("CONSISTENT")],
    [tb("rushik_zbl_pairwise"), tb("+0.02%"), tb("0.11"), tb("CONSISTENT")],
  ], { x: MX, y: TOP + 3.55, w: 7.6, colW: [2.6, 1.5, 1.7, 1.8], rowH: 0.36, border: { type: "solid", pt: 0.75, color: HEX.grid }, valign: "middle", objectName: "DFT glass table" });
  bullets(s, ["Criterion: |Δρ| < 2%, every |ΔZ| < 0.15", "Against the DFT reference's own coldest melt-quench frames"],
          { x: MX + 8.0, y: TOP + 3.6, w: W - 2 * MX - 8.0, h: 1.5, fontSize: 14 });
  s.addNotes("tests/dft_glass. C bond angles at 10% C: the same two peaks near 109 and 120 degrees; nequip_zbl weighted slightly toward 120.");

  // 9. Close contacts
  s = content("Structure", "No close contacts in the liquid, with or without ZBL");
  img(s, "closest_approach", MX, TOP + 0.05, W - 2 * MX, "closest approach per pair in the 1500 K liquid", 3.6);
  bullets(s, ["Closest C–C 1.09–1.13 Å, Ge–C 1.61–1.65 Å, Te–C 1.73–1.77 Å; Ge/Sb/Te pairs ≥ 2.0 Å",
              "The same within 0.02 Å for all three: melt-quenching does not exercise the short-range term"],
          { x: MX, y: TOP + 3.85, w: W - 2 * MX, h: 1.5, fontSize: 15 });
  s.addNotes("Mean +- std of the three replicas' minima over the 1500 K hold.");

  // 10. Trigonal
  pres.addSection({ title: "Melting" });
  s = content("Melting", "Trigonal GST superheats 160 K more; carbon leaves SbTe3");
  img(s, "trig", MX, TOP + 0.05, W - 2 * MX, "trigonal and rocksalt Tm_app, and C sites on heating", 3.4);
  bullets(s, ["Trigonal Tm_app 1304 / 1299 / 1299 K (rocksalt 1139 / 1143 / 1138 K)",
              "nequip_no_zbl with C: −22 K at 1.07%, −61 K at 2.54% (rocksalt −1, −27 K)",
              "C at SbTe3: 0.4 after 20 ps at 300 K, 0.03 by 900 K; ~0.8 at M3Te, the model's preferred site (~1 eV lower)"],
          { x: MX, y: TOP + 3.6, w: W - 2 * MX, h: 1.8, fontSize: 15 });
  s.addNotes("Trigonal: orthohexagonal 6x3x6 supercell of the DFT Kooi cell, 31 104 atoms; C at SbTe3 sites following Appleton et al. 2024. The C-containing trigonal cells were run with nequip_no_zbl only, so their Tm_app describe C at the model's own site.");

  // 11. Conclusions
  s = pres.addSlide({ masterName: "DARK", sectionTitle: "Melting" });
  s.addText("Conclusions", { placeholder: "title" });
  s.addText([
    { text: "The three potentials give the same glasses and melting points: any can stand for the others", options: { bullet: true, breakLine: true } },
    { text: "ZBL shows only in the hot liquid (nequip_zbl 0.15–0.37% lighter) and in slightly more C–C bonding", options: { bullet: true, breakLine: true } },
    { text: "Carbon at SbTe3 is not stable in the model; trigonal C results are for its own M3Te site", options: { bullet: true } },
  ], { placeholder: "body", paraSpaceAfter: 8 });
  s.addNotes("Caveats: Tm_app is a superheating limit; Tg is not resolved; only nequip_no_zbl has the 5 and 1 K/ps quenches (meltquench/results/nequip_no_zbl/report); one cell size, three replicas.");

  const out = path.join(__dirname, "meltquench_slides.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
}
main();
