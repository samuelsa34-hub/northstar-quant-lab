// Génère slides/Options_de_A_a_Z.pptx  —  node slides/build_deck.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");

const FIG = (f) => path.join(__dirname, "..", "figures", f);
const OUT = path.join(__dirname, "Options_de_A_a_Z.pptx");

const THEME = {
  name: "Options Desk",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "14202E", lt1: "FFFFFF", dk2: "0B1F33", lt2: "EEF2F6",
    accent1: "F2A600", accent2: "00A07E", accent3: "E04848", accent4: "257DE0",
    accent5: "6A4CE2", accent6: "5B6B7C", hlink: "257DE0", folHlink: "6A4CE2",
  },
};
const HEX = { navy: "0B1F33", ink: "14202E", mute: "5B6B7C", amber: "F2A600", green: "00A07E", red: "E04848", blue: "257DE0", tint: "EEF2F6", white: "FFFFFF", grid: "D9DFE6" };

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.author = "Samuel SAINT-AIMÉ";
pres.title = "Options de A à Z";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------- Layouts ----------
pres.defineSlideMaster({
  title: "TITLE", background: { color: HEX.navy },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 11.7, h: 1.4, fontSize: 54, bold: true, color: C.background1, fontFace: "Cambria", valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.8, w: 11.7, h: 1.6, fontSize: 22, color: C.accent1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "SECTION", background: { color: HEX.navy },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.6, w: 11.7, h: 1.2, fontSize: 44, bold: true, color: C.background1, fontFace: "Cambria", valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.95, w: 11.7, h: 1.2, fontSize: 20, color: C.accent1, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 11, color: HEX.mute },
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: HEX.white },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.8, fontSize: 32, bold: true, color: C.text2, fontFace: "Cambria", valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Options de A à Z · Samuel SAINT-AIMÉ", options: { x: 0.6, y: 6.95, w: 6, h: 0.35, fontSize: 11, color: HEX.mute, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.35, fontSize: 11, color: HEX.mute },
});

// ---------- Helpers ----------
let section = "Introduction";
function content(title, notes) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function sec(title, sub, notes) {
  section = title;
  pres.addSection({ title });
  const s = pres.addSlide({ masterName: "SECTION", sectionTitle: title });
  s.addText(title, { placeholder: "title" });
  s.addText(sub, { placeholder: "body" });
  if (notes) s.addNotes(notes);
  return s;
}
function card(s, x, y, w, h, head, body, opt = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: opt.fill || HEX.tint }, line: { color: opt.fill || HEX.tint }, objectName: "card " + head });
  s.addText(head, { x: x + 0.2, y: y + 0.15, w: w - 0.4, h: 0.45, fontSize: opt.headSize || 18, bold: true, color: opt.headColor || HEX.navy, margin: 0, isTextBox: true, valign: "top" });
  if (body) s.addText(body, { x: x + 0.2, y: y + 0.65, w: w - 0.4, h: h - 0.8, fontSize: opt.size || 14, color: opt.color || HEX.ink, margin: 0, isTextBox: true, valign: "top", paraSpaceAfter: 4 });
}
function stat(s, x, y, w, big, label, color) {
  s.addText(big, { x, y, w, h: 0.95, fontSize: 48, bold: true, color: color || HEX.navy, fontFace: "Cambria", margin: 0, isTextBox: true });
  s.addText(label, { x, y: y + 0.95, w, h: 0.6, fontSize: 13, color: HEX.mute, margin: 0, isTextBox: true, valign: "top" });
}
function formula(s, x, y, w, h, text, size = 24) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: HEX.navy }, line: { color: HEX.navy }, objectName: "formula box" });
  s.addText(text, { x: x + 0.25, y, w: w - 0.5, h, fontSize: size, color: HEX.white, fontFace: "Cambria", italic: true, margin: 0, isTextBox: true, valign: "middle", align: "center" });
}
function table(s, rows, x, y, w, colW, fs = 13, highlightFirstCol = false) {
  const data = rows.map((r, i) => r.map((c, j) => ({
    text: String(c),
    options: {
      bold: i === 0 || (highlightFirstCol && j === 0),
      color: i === 0 ? HEX.white : HEX.ink,
      fill: { color: i === 0 ? HEX.navy : (i % 2 ? HEX.white : HEX.tint) },
      fontSize: fs, valign: "middle", margin: [3, 6, 3, 6],
    },
  })));
  s.addTable(data, { x, y, w, colW, border: { type: "solid", pt: 0.5, color: HEX.grid }, rowH: 0.36 });
}
function bullets(s, items, x, y, w, h, fs = 16) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
    { x, y, w, h, fontSize: fs, color: HEX.ink, margin: 0, isTextBox: true, valign: "top", paraSpaceAfter: 8 });
}
function img(s, file, x, y, w, h, alt) {
  s.addImage({ path: FIG(file), x, y, w, h, altText: alt, sizing: { type: "contain", w, h } });
}
const chartBase = (title) => ({
  showTitle: true, title, titleFontSize: 14, titleColor: HEX.ink, titleFontFace: "+mn-lt",
  catAxisLabelColor: HEX.mute, valAxisLabelColor: HEX.mute, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, valGridLine: { color: "D9DFE6", size: 0.5 }, catGridLine: { style: "none" },
  dataLabelFontFace: "+mn-lt", dataLabelFontSize: 11, dataLabelColor: HEX.ink, legendFontFace: "+mn-lt", legendFontSize: 11,
});

// =============== 1. Titre ===============
pres.addSection({ title: "Introduction" });
let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Introduction" });
s.addText("Options de A à Z", { placeholder: "title" });
s.addText("Devenir très bon en options, comme un trader\nCours complet · formules expliquées · code Python · études de cas", { placeholder: "body" });
s.addText("Samuel SAINT-AIMÉ · Décembre 2026", { x: 0.8, y: 6.4, w: 8, h: 0.5, fontSize: 16, color: HEX.white, margin: 0, isTextBox: true });
s.addNotes("Présentation du cours. Le dépôt GitHub contient la librairie Python optionslab, 18 modules de cours, un PDF de 108 pages et ces slides.");

// =============== 2. Programme ===============
s = content("Le programme en 9 blocs", "Chaque module suit la même méthode : intuition, schéma, exemple chiffré, formule, lecture trader, couverture, question d'entretien.");
const blocks = [
  ["1 · Fondamentaux", "Long/short, payoffs, parité, arbre binomial"],
  ["2 · Pricing", "Itô, GBM, Black-Scholes-Merton, Black-76, FX"],
  ["3 · Grecques", "Delta → charm, P&L explain, couverture"],
  ["4 · Volatilité", "Réalisée, implicite, smile, SVI, surface"],
  ["5 · Stratégies", "60+ stratégies long et short, dont les rares"],
  ["6 · Delta-hedging", "Gamma vs theta, vol réalisée vs implicite"],
  ["7 · Études de cas", "Pin risk, vol crush, krach, rolls, barrières"],
  ["8 · Exotiques", "Digitales, barrières, worst-of, autocalls"],
  ["9 · Desk & modèles", "Var swaps, Heston, SABR, risk management"],
];
blocks.forEach((b, i) => card(s, 0.6 + (i % 3) * 4.1, 1.45 + Math.floor(i / 3) * 1.75, 3.85, 1.55, b[0], b[1], { size: 15 }));

// =============== Section 1 ===============
sec("Fondamentaux", "Ce qu'est une option, qui gagne quoi, et pourquoi le prix vient de la réplication");

s = content("Long ou short : quatre positions, deux mondes", "Le long paie la prime et achète de la convexité ; le short encaisse la prime et vend de l'assurance.");
img(s, "01_payoffs_base.png", 0.5, 1.3, 7.0, 4.7, "Payoffs des quatre positions de base");
card(s, 7.8, 1.3, 4.9, 2.3, "Acheteur (long)", "Paie la prime · perte limitée à la prime\nLong gamma, long vega, theta négatif\nGagne si ça bouge (dans le bon sens)", { headColor: HEX.green });
card(s, 7.8, 3.8, 4.9, 2.3, "Vendeur (short)", "Encaisse la prime · risque illimité (call)\nShort gamma, short vega, theta positif\nGagne si rien ne bouge", { headColor: HEX.red });

s = content("La parité call-put : la loi qu'on ne viole pas", "Deux portefeuilles au même payoff max(S_T, K) doivent avoir le même prix. Exemple : S = K = 100, T = 1, r = 3 %, vol 20 %.");
formula(s, 0.6, 1.4, 12.1, 1.1, "C − P = S·e^(−qT) − K·e^(−rT)", 30);
stat(s, 0.8, 2.9, 3.6, "9,41", "Call BS (S = K = 100, 1 an, r 3 %, vol 20 %)");
stat(s, 4.8, 2.9, 3.6, "6,46", "Put BS (même strike, même échéance)");
stat(s, 8.8, 2.9, 3.6, "2,96", "C − P = 100 − 100·e^(−0,03) ✓", HEX.green);
card(s, 0.6, 4.75, 12.1, 1.9, "Si le call cote 10,00 au lieu de 9,41 → conversion", "Vendre le call, acheter le put et l'action, emprunter K·e^(−rT) = 97,05. À l'échéance on détient exactement 100 quel que soit le spot : +0,59 € sans risque.", { size: 15 });

s = content("L'arbre binomial : le prix vient de la réplication", "Le prix ne dépend pas de la probabilité réelle de hausse : on réplique l'option dans les deux états.");
// diagram
s.addShape(pres.shapes.OVAL, { x: 0.9, y: 3.0, w: 1.4, h: 1.0, fill: { color: HEX.navy }, line: { color: HEX.navy }, objectName: "node S0" });
s.addText("S = 100", { x: 0.9, y: 3.0, w: 1.4, h: 1.0, fontSize: 16, bold: true, color: HEX.white, align: "center", valign: "middle", margin: 0, isTextBox: true });
s.addShape(pres.shapes.LINE, { x: 2.3, y: 2.1, w: 1.8, h: 1.2, flipV: true, line: { color: HEX.mute, width: 1.5 } });
s.addShape(pres.shapes.LINE, { x: 2.3, y: 3.7, w: 1.8, h: 1.2, line: { color: HEX.mute, width: 1.5 } });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 4.1, y: 1.55, w: 2.4, h: 1.0, rectRadius: 0.08, fill: { color: HEX.tint }, line: { color: HEX.tint }, objectName: "node up" });
s.addText("110 → call paie 10", { x: 4.1, y: 1.55, w: 2.4, h: 1.0, fontSize: 15, color: HEX.green, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 4.1, y: 4.45, w: 2.4, h: 1.0, rectRadius: 0.08, fill: { color: HEX.tint }, line: { color: HEX.tint }, objectName: "node down" });
s.addText("90 → call paie 0", { x: 4.1, y: 4.45, w: 2.4, h: 1.0, fontSize: 15, color: HEX.red, bold: true, align: "center", valign: "middle", margin: 0, isTextBox: true });
formula(s, 7.0, 1.45, 5.7, 0.95, "Δ = (V_u − V_d) / (S_u − S_d) = 0,5", 22);
formula(s, 7.0, 2.6, 5.7, 0.95, "p = (e^(r·dt) − d) / (u − d) = 0,756", 22);
bullets(s, ["Acheter 0,5 action, emprunter 42,81 → prix = 7,19 €", "Même prix via p : e^(−0,05)·(0,756 × 10) = 7,19", "CRR : u = e^(σ√dt) → converge vers Black-Scholes", "Américaines : V = max(continuation, exercice)"], 7.0, 3.85, 5.7, 2.8, 16);

// =============== Section 2 ===============
sec("Pricing", "Du brownien à Black-Scholes, chaque paramètre expliqué");

s = content("Itô en une idée : le carré du mouvement ne disparaît pas", "Le terme ½Γ(dS)² est la source de toute la convexité des options.");
formula(s, 0.6, 1.4, 12.1, 1.0, "dS/S = μ·dt + σ·dW      →      S_T = S_0·exp[(μ − σ²/2)T + σ√T·Z]", 24);
card(s, 0.6, 2.75, 3.85, 3.85, "(dW)² = dt", "La variance croît comme le temps, l'écart-type comme √t.\n\nRègle des 16 : vol 20 % ≈ 1,25 % par jour (√256 = 16).", { size: 15 });
card(s, 4.72, 2.75, 3.85, 3.85, "Le −σ²/2", "Correction de convexité (Jensen).\n\n+10 % puis −10 % = 99, pas 100.\n\nE[S_T] = 103,05 mais médiane 101,01 (r 3 %, vol 20 %).", { size: 15 });
card(s, 8.85, 2.75, 3.85, 3.85, "Θ paie Γ", "Position couverte :\nd(V − ΔS) = Θ·dt + ½Γ·dS²\n\nSi r = q = 0 :\nΘ = −½σ²S²Γ\nLe theta est le loyer du gamma.", { size: 15 });

s = content("Black-Scholes-Merton : la formule", "Lecture : ce qu'on reçoit (l'action pondérée) moins ce qu'on paie (le strike actualisé pondéré par la probabilité d'exercice).");
formula(s, 0.6, 1.35, 12.1, 0.9, "C = S·e^(−qT)·N(d1) − K·e^(−rT)·N(d2)", 30);
formula(s, 0.6, 2.4, 12.1, 0.8, "d1 = [ln(S/K) + (r − q + σ²/2)T] / (σ√T)        d2 = d1 − σ√T", 22);
table(s, [
  ["Paramètre", "Unité", "Call", "Put", "Pourquoi"],
  ["S spot", "€", "↑", "↓", "Droit d'acheter un actif qui vaut plus"],
  ["K strike", "€", "↓", "↑", "Prix d'achat plus élevé"],
  ["T maturité", "années", "↑", "↑", "Plus d'incertitude = plus d'optionalité"],
  ["σ volatilité", "/√an", "↑", "↑", "Payoff convexe : on garde le bon côté"],
  ["r taux", "/an", "↑", "↓", "Strike payé plus tard vaut moins"],
  ["q dividende", "/an", "↓", "↑", "Le spot baisse du dividende"],
], 0.6, 3.4, 12.1, [2.0, 1.2, 0.9, 0.9, 7.1], 14);

s = content("Exemple chiffré à refaire à la main", "S = K = 100, T = 1 an, r = 3 %, q = 0, vol 20 %. Approximation ATM : 0,4 × S × σ√T.");
stat(s, 0.7, 1.5, 2.8, "0,25", "d1 = 0,05 / 0,20");
stat(s, 3.7, 1.5, 2.8, "0,05", "d2 = d1 − σ√T");
stat(s, 6.7, 1.5, 2.8, "52 %", "N(d2) : probabilité risque-neutre d'exercice");
stat(s, 9.7, 1.5, 2.8, "0,60", "N(d1) : delta du call");
stat(s, 0.7, 3.6, 2.8, "9,41 €", "Prix du call", HEX.green);
stat(s, 3.7, 3.6, 2.8, "6,46 €", "Prix du put", HEX.red);
stat(s, 6.7, 3.6, 2.8, "≈ 8", "0,4 × 100 × 0,2 (r = 0 : 7,97)", HEX.blue);
stat(s, 9.7, 3.6, 2.8, "8,27 €", "Call avec 2 % de dividende");
s.addText("Cousins : Black-76 (futures, q = r) → 7,73 · Garman-Kohlhagen (FX, q = taux étranger)", { x: 0.7, y: 5.9, w: 12, h: 0.5, fontSize: 15, color: HEX.mute, italic: true, margin: 0, isTextBox: true });

// =============== Section 3 ===============
sec("Les grecques", "Le tableau de bord du trader : ce que tu gagnes ou perds quand un paramètre bouge");

s = content("Les cinq grecques de premier ordre", "Valeurs pour le call de référence (100/100/1 an/3 %/20 %). Gamma, vega identiques pour call et put de même strike.");
table(s, [
  ["Grecque", "Mesure", "Formule (call)", "Unité desk", "Valeur", "Couverture"],
  ["Delta Δ", "∂V/∂S", "e^(−qT)·N(d1)", "actions / option", "0,599", "Action, future"],
  ["Gamma Γ", "∂²V/∂S²", "e^(−qT)·n(d1) / (Sσ√T)", "Δ par € de spot", "0,0193", "Une autre option"],
  ["Vega", "∂V/∂σ", "S·e^(−qT)·n(d1)·√T", "€ par point de vol", "0,387", "Option même échéance"],
  ["Theta Θ", "∂V/∂t", "−S·n(d1)σ/(2√T) − rK·e^(−rT)N(d2)", "€ par jour", "−0,0147", "Ne se couvre pas"],
  ["Rho ρ", "∂V/∂r", "K·T·e^(−rT)·N(d2)", "€ par 1 % de taux", "0,505", "Futures de taux"],
], 0.6, 1.4, 12.1, [1.5, 1.3, 3.8, 2.2, 1.2, 2.1], 14, true);
card(s, 0.6, 4.3, 3.85, 2.3, "Gamma ∝ 1/√T", "Call ATM 1 semaine : gamma 0,144, soit 7,4 fois le 1 an.", { size: 15 });
card(s, 4.72, 4.3, 3.85, 2.3, "Vega ∝ √T", "Les options longues sont des produits de vol, les courtes des produits de gamma.", { size: 15 });
card(s, 8.85, 4.3, 3.85, 2.3, "Vega = Γ·σ·S²·T", "Même forme en spot ; l'échéance répartit le risque entre gamma et vega.", { size: 15 });

s = content("Comment les grecques bougent avec le spot et le temps", "Le gamma se concentre près du strike quand l'échéance approche : c'est la source du pin risk.");
img(s, "03_grecques.png", 0.6, 1.25, 8.2, 5.5, "Delta, gamma, vega et theta en fonction du spot pour trois maturités");
bullets(s, ["Delta : de 0 à 1, en marche d'escalier près de l'échéance", "Gamma : pic au strike, explose quand T → 0", "Vega : maximal ATM, croît avec √T", "Theta : le plus négatif ATM, s'accélère en fin de vie"], 9.1, 1.5, 3.6, 5, 16);

s = content("Grecques de second ordre : celles qui font la différence", "En entretien, savoir expliquer vanna et volga distingue un candidat.");
card(s, 0.6, 1.4, 3.85, 3.3, "Vanna = ∂Δ/∂σ", "Le delta bouge quand la vol bouge.\nClé en equity : spot ↓ ⇒ vol ↑.\nInstrument : risk reversal.\nCall 110 : +0,0083", { size: 15 });
card(s, 4.72, 1.4, 3.85, 3.3, "Volga = ∂Vega/∂σ", "Convexité en vol, forte sur les OTM.\nExplique la cherté des ailes du smile.\nInstrument : butterfly.\nCall 110 : 0,0019 vs 0,0002 ATM", { size: 15 });
card(s, 8.85, 1.4, 3.85, 3.3, "Charm = ∂Δ/∂t", "Le delta dérive avec le temps à spot constant.\nPourquoi le hedge « glisse » pendant le week-end.", { size: 15 });
formula(s, 0.6, 5.0, 12.1, 1.5, "dV ≈ Δ·dS + ½Γ·dS² + Vega·dσ + Θ·dt + Vanna·dS·dσ + ½Volga·dσ²", 24);

s = content("P&L explain : spot 100 → 102, vol 20 → 21 %, un jour", "L'inexpliqué faible confirme que les grecques capturent le risque. Un gros inexpliqué = grecque manquante ou erreur de marquage.");
table(s, [["Contribution", "Calcul", "€"], ["Delta", "0,5987 × 2", "+1,197"], ["Gamma", "½ × 0,01933 × 2²", "+0,039"], ["Vega", "0,3867 × 1", "+0,387"], ["Theta", "−0,0147 × 1", "−0,015"], ["Vanna", "−0,00097 × 2 × 1", "−0,002"], ["Total expliqué", "", "+1,606"], ["Full revaluation", "BS recalculé", "+1,603"]], 0.6, 1.4, 7.4, [2.6, 3.2, 1.6], 15, true);
s.addChart(pres.charts.BAR, [{ name: "P&L (€)", labels: ["Delta", "Gamma", "Vega", "Theta", "Vanna"], values: [1.197, 0.039, 0.387, -0.015, -0.002] }], Object.assign(chartBase("Contributions au P&L (€)"), { x: 8.3, y: 1.4, w: 4.4, h: 4.6, barDir: "col", chartColors: [THEME.colors.accent4], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", showLegend: false, valAxisHidden: true }));

// =============== Section 4 ===============
sec("Volatilité", "Réalisée, implicite, smile, surface : le seul paramètre non observable");

s = content("Trois volatilités à ne jamais confondre", "Le métier : acheter la vol implicite si on attend plus de vol réalisée, la vendre sinon.");
card(s, 0.6, 1.4, 3.85, 2.6, "Réalisée", "Ce que le marché a fait.\nσ = √252 × écart-type des log-rendements.\nParkinson, Garman-Klass, Yang-Zhang, GARCH.", { size: 15 });
card(s, 4.72, 1.4, 3.85, 2.6, "Implicite", "Ce que le marché price.\nInversion de BS (Newton + Brent).\nCall 100/100 à 10,00 € → 21,5 %.", { size: 15 });
card(s, 8.85, 1.4, 3.85, 2.6, "Future réalisée", "Ce qui va se passer.\nC'est elle qui décide du P&L d'un delta-hedger.", { size: 15 });
stat(s, 0.8, 4.4, 3.6, "÷ 16", "Vol annuelle → mouvement quotidien (20 % ≈ 1,25 %/jour)", HEX.blue);
stat(s, 4.9, 4.4, 3.6, "140 %", "Vol implicite du jour des résultats (straddle 7 j à 60 %)", HEX.amber);
stat(s, 9.0, 4.4, 3.6, "≈ 7,4 %", "Mouvement pricé le jour de l'annonce", HEX.red);

s = content("Le smile et le skew : la carte des peurs du marché", "Un skew négatif = une queue gauche plus épaisse que la log-normale.");
img(s, "06_smile_skew.png", 0.6, 1.3, 7.6, 4.3, "Smile SVI pour trois maturités");
bullets(s, ["Equity : puts OTM chers (krach, demande d'assurance, spot ↓ ⇒ vol ↑)", "FX : smile plus symétrique", "Commodities : calls parfois chers (pénurie)", "SVI : w(k) = a + b[ρ(k−m) + √((k−m)² + s²)]", "Sans arbitrage : densité ≥ 0, variance totale croissante en T"], 8.5, 1.4, 4.2, 5.3, 15);

// =============== Section 5 ===============
sec("Stratégies", "Chaque stratégie existe en version long et en version short");

s = content("Quelle stratégie pour quelle vue ?", "Deux dimensions : direction (haussier/neutre/baissier) et volatilité (vendre/neutre/acheter).");
const gx = 2.6, gy = 1.75, cw = 3.35, ch = 1.55;
["Vendre de la vol", "Neutre en vol", "Acheter de la vol"].forEach((t, j) => s.addText(t, { x: gx + j * (cw + 0.12), y: 1.3, w: cw, h: 0.4, fontSize: 15, bold: true, color: HEX.navy, align: "center", margin: 0, isTextBox: true }));
["Haussier", "Neutre", "Baissier"].forEach((t, i) => s.addText(t, { x: 0.6, y: gy + i * (ch + 0.12), w: 1.9, h: ch, fontSize: 16, bold: true, color: HEX.navy, valign: "middle", margin: 0, isTextBox: true }));
const grid = [
  ["Short put, bull put spread, covered call, jade lizard", "Bull call spread, risk reversal, seagull", "Long call, call backspread, strap"],
  ["Short straddle/strangle, iron condor, butterfly, calendar", "—", "Long straddle/strangle, short butterfly"],
  ["Short call, bear call spread, twisted sister", "Bear put spread, short risk reversal", "Long put, put backspread, strip"],
];
grid.forEach((row, i) => row.forEach((t, j) => {
  const fill = j === 0 ? "FDF1D6" : j === 2 ? "DDF3EE" : HEX.tint;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: gx + j * (cw + 0.12), y: gy + i * (ch + 0.12), w: cw, h: ch, rectRadius: 0.06, fill: { color: fill }, line: { color: fill }, objectName: `grid ${i}${j}` });
  s.addText(t, { x: gx + j * (cw + 0.12) + 0.15, y: gy + i * (ch + 0.12), w: cw - 0.3, h: ch, fontSize: 14, color: HEX.ink, valign: "middle", margin: 0, isTextBox: true });
}));

s = content("Les stratégies classiques : à l'échéance et aujourd'hui", "En bleu le P&L à l'échéance, en orange la valeur aujourd'hui (3 mois avant).");
img(s, "07_strategies_classiques.png", 2.0, 1.2, 9.3, 5.6, "P&L de neuf stratégies classiques");

s = content("Long vs short : les chiffres (S = 100, T = 3 mois, vol 20 %)", "Le short est le miroir exact du long : mêmes points morts, gain max et perte max inversés, grecques de signe opposé.");
table(s, [
  ["Stratégie (long)", "Prime", "Points morts", "Gain max", "Perte max", "Γ", "Vega", "Θ/jour"],
  ["Long call 100", "−4,36", "104,36", "illimité", "4,36", "+", "+0,20", "−0,026"],
  ["Bull call spread 100/105", "−2,05", "102,05", "2,95", "2,05", "≈0", "+0,01", "−0,003"],
  ["Long straddle 100", "−7,97", "92,03 / 107,97", "illimité", "7,97", "+", "+0,40", "−0,044"],
  ["Long strangle 95/105", "−3,98", "91,02 / 108,98", "illimité", "3,98", "+", "+0,35", "−0,039"],
  ["Long butterfly 95/100/105", "−0,97", "95,97 / 104,03", "4,03", "0,97", "−", "−0,05", "+0,005"],
  ["Iron condor vendeur 90/95/105/110", "+2,27", "92,73 / 107,27", "2,27", "2,73", "−", "−0,11", "+0,012"],
  ["Collar 95/105 (avec action)", "coût 99,36", "99,36", "5,64", "4,36", "−", "−0,02", "+0,008"],
], 0.6, 1.4, 12.1, [3.4, 1.3, 2.0, 1.3, 1.2, 0.7, 1.0, 1.2], 14, true);
s.addText("Version short : inverser chaque ligne — ex. short straddle : +7,97 encaissé, gain max 7,97, perte illimitée, Γ −, vega −0,40, Θ +0,044/jour.", { x: 0.6, y: 4.65, w: 12.1, h: 0.9, fontSize: 15, color: HEX.mute, italic: true, margin: 0, isTextBox: true });

s = content("Stratégies rares : supprimer un risque précis", "Jade lizard : si le crédit dépasse la largeur du call spread, aucune perte possible à la hausse.");
img(s, "08_strategies_rares.png", 0.5, 1.2, 7.2, 5.6, "P&L de neuf stratégies rares");
table(s, [["Stratégie", "Idée"], ["Jade lizard", "Short put + short call spread"], ["Twisted sister", "Short call + short put spread"], ["Broken-wing", "Papillon gratuit, aile décalée"], ["Christmas tree", "+1 / −3 / +2 calls"], ["ZEBRA", "Delta ≈ 1 sans valeur temps"], ["Batman", "Double ratio, deux oreilles"], ["Jelly roll", "Arbitrage de portage"], ["Double diagonal", "Machine à theta financée"]], 7.95, 1.3, 4.75, [1.8, 2.95], 13, true);

// =============== Section 6 ===============
sec("Delta-hedging", "D'où vient vraiment le P&L d'un trader d'options");

s = content("La formule la plus importante du cours", "Le P&L d'une option couverte dépend de l'écart entre vol réalisée et vol implicite, pondéré par le gamma au moment des mouvements.");
formula(s, 0.6, 1.4, 12.1, 1.2, "dP&L ≈ ½·Γ·S²·(σ²_réalisée − σ²_implicite)·dt", 32);
stat(s, 0.8, 3.0, 3.8, "1,26 %", "Mouvement quotidien qui équilibre gamma et theta à 20 % de vol");
stat(s, 4.9, 3.0, 3.8, "≈ Vega × Δσ", "P&L moyen ≈ vega × (vol réalisée − vol implicite)", HEX.blue);
stat(s, 9.0, 3.0, 3.8, "1/√n", "Erreur de couverture discrète (n re-couvertures)", HEX.amber);
bullets(s, ["Long gamma : vend les hausses, rachète les baisses (gamma scalping), paie le theta", "Short gamma : achète haut, vend bas, encaisse le theta — perd sur les gros mouvements", "Le P&L dépend du chemin : un move ATM en fin de vie pèse bien plus qu'un move loin du strike"], 0.8, 4.85, 12, 1.9, 16);

s = content("La vol réalisée décide : 2 000 simulations", "Call ATM 3 mois acheté à 20 % de vol, couvert chaque jour.");
img(s, "09_delta_hedge_pnl.png", 0.5, 1.25, 7.6, 4.4, "Histogramme du P&L de couverture pour trois niveaux de vol réalisée");
s.addChart(pres.charts.BAR, [{ name: "P&L moyen", labels: ["Réalisée 15 %", "Réalisée 20 %", "Réalisée 25 %"], values: [-1.00, 0.00, 1.01] }], Object.assign(chartBase("P&L moyen par option (€)"), { x: 8.4, y: 1.3, w: 4.3, h: 4.3, barDir: "col", chartColors: [THEME.colors.accent4], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.00;-0.00;0.00", showLegend: false, valAxisHidden: true }));
s.addText("Vérification : vega 0,199 × 5 points ≈ 1,00 €", { x: 0.6, y: 5.9, w: 12, h: 0.5, fontSize: 16, color: HEX.green, bold: true, margin: 0, isTextBox: true });

s = content("30 jours de couverture d'un call vendu", "Market maker short 1 000 calls ATM 1 mois à 20 % ; prime encaissée 2 287 €. P&L final +122 €.");
table(s, [
  ["Jour", "Spot", "Delta", "Trade", "Actions", "P&L cumulé", "Lecture"],
  ["0", "100,00", "0,511", "+511", "511", "0", "Couverture initiale"],
  ["9", "102,65", "0,715", "+60", "715", "+164", "Le theta s'accumule"],
  ["10", "100,68", "0,566", "−149", "566", "+66", "Vend bas…"],
  ["11", "102,34", "0,702", "+135", "702", "−3", "…rachète haut : coût du short gamma"],
  ["21", "103,16", "0,843", "−48", "843", "+292", "Tendance lente : le theta gagne"],
  ["25", "99,21", "0,371", "−316", "371", "+118", "Gamma maximal près du strike"],
  ["30", "95,18", "0,000", "0", "0", "+122", "Call expire OTM"],
], 0.6, 1.4, 7.9, [0.7, 1.0, 0.9, 0.9, 1.0, 1.2, 2.2], 13);
img(s, "16_cas_hedge_trajectoire.png", 8.7, 1.4, 4.1, 3.0, "Trajectoire du spot et du delta");
card(s, 8.7, 4.6, 4.0, 2.0, "Leçon", "Le vendeur gagne quand le marché « trende » doucement, perd quand il oscille violemment.", { size: 14 });

s = content("Quand re-couvrir ?", "Aucune méthode n'est parfaite : on arbitre entre risque résiduel et coûts de transaction.");
table(s, [
  ["Méthode", "Règle", "Avantage", "Limite"],
  ["Temps fixe", "Chaque jour / chaque heure", "Simple, auditable", "Ignore la taille des moves"],
  ["Bande de delta", "Si |Δ book| > seuil", "S'adapte à l'activité", "Réagit au bruit"],
  ["Bande de prix", "Tous les ±k % de spot", "Lié au gamma", "Paramétrage"],
  ["Whalley-Wilmott", "Bande ∝ (coût·Γ²·S)^(1/3)", "Optimise coût vs risque", "Plus complexe"],
  ["Delta ajusté du skew", "Δ_BS + Vega·∂σ/∂S", "Réaliste en equity", "Dépend du modèle"],
], 0.6, 1.4, 12.1, [2.4, 3.6, 3.0, 3.1], 15, true);
bullets(s, ["Short gamma : couvrir plus souvent, toujours avant le week-end et les annonces", "Gamma et vega se couvrent avec des options, le delta avec le sous-jacent en dernier"], 0.6, 4.4, 12.1, 1.6, 16);

// =============== Section 7 ===============
sec("Études de cas", "Ce qui se passe sur l'option, et ce que fait le trader ensuite");

s = content("Cas 1 · Le spot arrive sur le strike à l'échéance", "Short 10 000 calls strike 100. Une heure avant l'échéance, le delta passe de 0 à 1 en 1 € de spot.");
img(s, "11_pin_risk.png", 0.5, 1.3, 7.6, 3.1, "Delta et gamma d'un call proche de l'échéance");
table(s, [["Spot", "Δ J-1", "Δ 1 h avant"], ["99,0", "0,170", "0,000"], ["99,5", "0,318", "0,010"], ["100,0", "0,502", "0,500"], ["100,5", "0,685", "0,990"], ["101,0", "0,830", "1,000"]], 8.4, 1.4, 4.3, [1.3, 1.5, 1.5], 14, true);
card(s, 0.6, 4.65, 12.1, 2.0, "Décision : réduire le gamma short avant le dernier jour", "Risques : couverture qui oscille, assignation incertaine, gap du week-end. Solutions : racheter les calls, rouler sur l'échéance suivante, acheter un call spread serré 99,5/100,5.", { size: 15 });

s = content("Cas 2 · Résultats d'entreprise : le vol crush", "Straddle ATM 7 jours à 60 % de vol (6,63 €) ; le lendemain, vol 30 %.");
s.addChart(pres.charts.BAR, [{ name: "P&L acheteur", labels: ["0 %", "±3 %", "±5 %", "+8 %", "−8 %"], values: [-3.56, -2.61, -1.20, 1.49, 1.37] }], Object.assign(chartBase("P&L de l'acheteur du straddle selon le mouvement (€)"), { x: 0.6, y: 1.3, w: 7.4, h: 5.3, barDir: "col", chartColors: [THEME.colors.accent3, THEME.colors.accent3, THEME.colors.accent3, THEME.colors.accent2, THEME.colors.accent2], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.00;-0.00", showLegend: false, valAxisHidden: true }));
card(s, 8.3, 1.3, 4.4, 2.5, "Lecture", "Même un move de 5 % fait perdre l'acheteur : la vol divisée par deux efface la moitié de la prime. Il faut battre le move implicite (~7 %).", { size: 14 });
card(s, 8.3, 4.0, 4.4, 2.6, "Stratégies", "Move surestimé → iron butterfly vendu\nMove sous-estimé → straddle acheté\nVol courte trop chère → calendar", { size: 14 });

s = content("Cas 3 · Krach sur un put spread 1x2 vendu", "Long 10 puts 100, short 20 puts 90. Les grecques à 100 semblent inoffensives ; la matrice de scénarios dit le contraire.");
img(s, "15_matrice_scenarios.png", 0.5, 1.3, 7.8, 3.6, "Matrice de P&L spot × vol");
stat(s, 8.6, 1.4, 4.1, "−4 092 €", "Spot −15 %, vol +15 points", HEX.red);
stat(s, 8.6, 3.0, 4.1, "−13 657 €", "Spot −30 %, vol +25 points", HEX.red);
card(s, 0.6, 5.1, 12.1, 1.55, "Leçon", "Une stratégie à crédit « qui ne peut pas perdre » finance souvent un risque de queue. Toujours connaître la perte au scénario extrême.", { size: 15 });

s = content("Cas 4 · Le short strangle testé : le spot monte à 105", "Strangle 95/105 vendu 3,98 € ; un mois plus tard spot 105, vol 22 % : P&L −0,58 €, delta −0,43.");
table(s, [
  ["Action", "Mécanique", "Avantage", "Inconvénient"],
  ["Couvrir le delta", "Acheter 0,43 action", "Garde le theta", "Perd si le spot redescend"],
  ["Rouler le call", "Racheter 105 (4,02), vendre 112 (1,48)", "Recentre la position", "Décaisse 2,54"],
  ["Up and out", "Vendre le 115 à 5 mois (2,82)", "Récupère de la prime", "Allonge le risque"],
  ["Iron condor", "Acheter le call 112", "Borne le risque", "Coûte 1,48"],
  ["Couper", "Tout racheter", "Perte limitée à 0,58", "Matérialise la perte"],
], 0.6, 1.4, 12.1, [2.3, 4.0, 2.8, 3.0], 15, true);
card(s, 0.6, 4.5, 12.1, 2.1, "Règle de desk", "Ajuster quand la perte atteint 1 à 2 fois le crédit, ou quand |delta| > 0,30. Ici la perte est faible mais le delta trop grand : couvrir le delta ou rouler le call. Jamais vendre plus de calls pour « moyenner ».", { size: 15 });

s = content("Cas 5 · La barrière d'un autocall approche", "La banque est long d'un put down-and-in (strike 100, barrière 60, 1 an, vol 25 %) et le couvre en achetant des actions.");
s.addChart(pres.charts.LINE, [
  { name: "Delta put down-and-in", labels: ["90", "80", "70", "65", "62", "61", "60 (activé)"], values: [-0.365, -0.78, -1.401, -1.706, -1.842, -1.874, -0.958] },
  { name: "Delta put vanille", labels: ["90", "80", "70", "65", "62", "61", "60 (activé)"], values: [-0.57, -0.741, -0.881, -0.93, -0.952, -0.958, -0.958] },
], Object.assign(chartBase("Delta selon le spot"), { x: 0.6, y: 1.3, w: 7.6, h: 5.3, chartColors: [THEME.colors.accent3, THEME.colors.accent4], lineSize: 2, lineDataSymbolSize: 8, showLegend: true, legendPos: "b" }));
card(s, 8.5, 1.3, 4.2, 2.5, "Ce qui se passe", "Près de la barrière, |delta| dépasse 1 (1,87 action par put). À l'activation, il retombe à 0,96 : vente brutale d'environ 0,9 action par put.", { size: 14 });
card(s, 8.5, 4.0, 4.2, 2.6, "Ce que fait le desk", "Décaler la barrière de couverture (barrier shift), limiter la concentration, acheter des puts OTM.", { size: 14 });

// =============== Section 8 ===============
sec("Exotiques et structurés", "Digitales, barrières, corrélation, autocalls : les risques du desk qui les couvre");

s = content("Barrières et digitales : moins chères, plus dangereuses", "S = K = 100, T = 1, r = 3 %, vol 25 % ; call vanille 11,35.");
stat(s, 0.7, 1.4, 2.9, "10,96", "Down-and-out call, H = 80");
stat(s, 3.7, 1.4, 2.9, "2,18", "Up-and-out call, H = 130", HEX.amber);
stat(s, 6.7, 1.4, 2.9, "48,33", "Digitale payant 100 (sans smile)");
stat(s, 9.7, 1.4, 2.9, "54,14", "Même digitale avec skew (+12 %)", HEX.red);
bullets(s, ["Knock-in + knock-out = vanille", "Up-and-out : delta négatif et gamma très négatif près de la barrière", "Digitale : delta infini au strike à l'échéance → couverture en call spread surcouvert", "Barrière discrète ≈ continue décalée de H·e^(±0,5826σ√dt)"], 0.7, 3.6, 12, 3, 16);

s = content("La corrélation : basket contre worst-of", "3 actifs, vol 25 %, 1 an, ATM (en % du nominal).");
s.addChart(pres.charts.LINE, [
  { name: "Put worst-of", labels: ["ρ = 0,2", "ρ = 0,5", "ρ = 0,8"], values: [17.12, 15.07, 12.44] },
  { name: "Call basket", labels: ["ρ = 0,2", "ρ = 0,5", "ρ = 0,8"], values: [8.31, 9.57, 10.67] },
], Object.assign(chartBase("Prix (% du nominal) selon la corrélation"), { x: 0.6, y: 1.3, w: 7.6, h: 5.3, chartColors: [THEME.colors.accent3, THEME.colors.accent4], lineSize: 2, lineDataSymbolSize: 9, showValue: true, dataLabelPosition: "t", dataLabelFormatCode: "0.0", showLegend: true, legendPos: "b" }));
card(s, 8.5, 1.3, 4.2, 2.5, "Basket = long corrélation", "Plus la corrélation monte, moins la diversification réduit la vol : le call basket monte.", { size: 14 });
card(s, 8.5, 4.0, 4.2, 2.6, "Worst-of = short corrélation", "Corrélation basse → le pire actif est pire : le put worst-of est plus cher. Les banques qui l'achètent aux clients d'autocalls sont short corrélation.", { size: 14 });

s = content("L'autocall : mécanique et risques", "Simulation : 5 ans, vol 25 %, r 3 %, q 2 %, rappel à 100 %, protection à 60 %.");
stat(s, 0.7, 1.4, 2.9, "93,05", "Valeur théorique Athéna 8 %/an (pour 100)");
stat(s, 3.7, 1.4, 2.9, "46,6 %", "Probabilité de rappel dès l'an 1", HEX.green);
stat(s, 6.7, 1.4, 2.9, "2,6 ans", "Durée de vie moyenne", HEX.blue);
stat(s, 9.7, 1.4, 2.9, "16,6 %", "Probabilité de perte en capital", HEX.red);
table(s, [["Le client est…", "Parce que…"], ["Short put down-and-in", "Il perd la baisse sous 60 % à l'échéance"], ["Short vol", "Le put vendu finance le coupon"], ["Short dividendes", "Un forward plus bas favorise la baisse"], ["Long corrélation (worst-of)", "Corrélation basse = pire actif pire"]], 0.7, 3.6, 12, [4.5, 7.5], 15, true);

// =============== Section 9 ===============
sec("Desk et modèles", "Variance swaps, modèles de smile et gestion d'un book");

s = content("Variance swaps et modèles de smile", "Le var swap paie la variance réalisée sans dépendance au chemin ; les modèles expliquent la forme du smile.");
card(s, 0.6, 1.4, 5.9, 2.4, "Variance swap", "Payoff : N_var × (σ²_réalisée − K_var)\nRéplication : options OTM pondérées en 1/K²\nSmile plat 25 % → K = 25,0 %\nAvec skew → K = 26,1 % (> vol ATM)", { size: 15 });
card(s, 6.8, 1.4, 5.9, 2.4, "Vol swap et VIX", "Vol swap < var swap (Jensen) : 24,6 % vs 26 %\nVIX = √ strike de var swap 30 jours S&P 500\nFutures VIX en contango → érosion des ETP long vol", { size: 15 });
table(s, [["Modèle", "Idée", "Ce qu'il explique", "Usage"], ["Dupire (vol locale)", "σ(S, t) unique", "Reprice toutes les vanilles", "Barrières, américaines"], ["Heston", "Variance stochastique, ρ < 0", "Skew (ρ), smile (vol of vol)", "Cliquets, forward-start"], ["Merton", "Diffusion + sauts", "Skew court terme très pentu", "Options courtes, krachs"], ["SABR", "F^β, vol stochastique", "Smile des taux", "Swaptions, caps"]], 0.6, 4.05, 12.1, [2.6, 3.2, 3.5, 2.8], 14, true);

s = content("Le book d'un desk : ce qu'on regarde chaque matin", "Les grecques sont locales ; la matrice de scénarios et la VaR full reval montrent le risque réel.");
card(s, 0.6, 1.4, 3.85, 2.6, "7h · P&L explain", "Delta, gamma, vega, theta, vanna, volga, nouveaux deals, inexpliqué.", { size: 15 });
card(s, 4.72, 1.4, 3.85, 2.6, "7h30 · Risques", "Cash delta, gamma 1 %, vega par maturité, matrice spot × vol, événements du jour.", { size: 15 });
card(s, 8.85, 1.4, 3.85, 2.6, "Journée · Couverture", "Flux clients, re-couverture à seuils, échéances, pin risk, marquage de la surface.", { size: 15 });
table(s, [["Limite", "Exemple"], ["Delta", "±5 M€ de cash delta par sous-jacent"], ["Gamma 1 %", "±2 M€"], ["Vega par bucket", "±200 k€ par point"], ["Stress", "Perte max 10 M€ au pire scénario"], ["VaR / ES", "3 M€ / 5 M€ à 1 jour"]], 0.6, 4.25, 12.1, [3.0, 9.1], 14, true);

s = content("Dix questions d'entretien à maîtriser", "Le module 17 en contient 60 avec les réponses.");
table(s, [
  ["Question", "Réponse courte"],
  ["Démontre la parité call-put", "Deux portefeuilles au payoff max(S_T, K)"],
  ["Que vaut un call ATM 1 an, vol 20 %, S = 100 ?", "≈ 0,4 × 100 × 0,2 = 8"],
  ["Que représente N(d2) ?", "Probabilité risque-neutre d'exercice"],
  ["Pourquoi gamma call = gamma put ?", "Parité linéaire en S"],
  ["P&L d'une option couverte ?", "½ΓS²(σ²_r − σ²_i)dt"],
  ["Vol 32 % : mouvement quotidien ?", "2 % (règle des 16)"],
  ["Peut-on couvrir le gamma avec l'action ?", "Non : il faut une option"],
  ["Pourquoi un skew en equity ?", "Krachs, demande de puts, spot ↓ ⇒ vol ↑"],
  ["Comment couvrir une digitale ?", "Call spread serré surcouvert"],
  ["Var swap au-dessus de la vol ATM ?", "Puts OTM pondérés en 1/K²"],
], 0.6, 1.35, 12.1, [5.6, 6.5], 14, true);


// =============== Section 10 : marchés et pratique ===============
sec("Marchés, pratique et sujets avancés", "Options listées, backtests, taux, change, dividendes, matières premières, convertibles, CVA");

s = content("Options listées : du ticket à la marge", "OESX : 10 € par point, règlement sur la moyenne 11h50-12h00 CET. La chambre appelle une marge calculée sur des scénarios.");
stat(s, 0.7, 1.4, 2.9, "101,02", "Put OESX 4800, spot 5000, 3 mois, vol 20 % (points)");
stat(s, 3.7, 1.4, 2.9, "10 €", "Valeur d'un point d'indice par contrat", HEX.blue);
stat(s, 6.7, 1.4, 2.9, "35,1 k€", "Marge SPAN de 10 puts vendus (35 119 €, balayage ±12 %)", HEX.red);
stat(s, 9.7, 1.4, 2.9, "14,0 k€", "Même position en put spread 4800/4500 (14 042 €)", HEX.green);
table(s, [["Notion", "À retenir"], ["Exercice / assignation", "Américaines : assignation possible chaque soir ; pin risk à l'échéance"], ["Futures-style (OGBL)", "Prime non payée d'avance, appels de marge quotidiens, pas d'intérêt à exercer tôt"], ["Prisma (Eurex)", "Simulation historique filtrée + stress, par groupe de liquidation"], ["Combos", "Spreads, straddles et cotations « vs future » s'exécutent en un seul ordre"]], 0.7, 3.6, 12, [3.6, 8.4], 14, true);

s = content("Backtests : ce que disent les stratégies systématiques", "Marché simulé (20 tirages de 15 ans), prime de risque de vol 3,5 pts. Les indices Cboe réels (PUT, BXM) montrent le même profil.");
table(s, [["Stratégie", "CAGR", "Vol", "Rdt / vol", "Max DD", "Asymétrie"], ["Indice seul", "4,9 %", "17,9 %", "0,29", "−51,1 %", "−0,33"], ["Put-write / covered call ATM", "7,3 %", "11,4 %", "0,68", "−33,3 %", "−0,81"], ["Indice + put 95 %", "3,7 %", "13,2 %", "0,29", "−43,5 %", "+0,07"], ["Collar 95/105", "6,9 %", "9,9 %", "0,70", "−27,2 %", "−0,12"], ["Short strangle couvert", "3,7 %", "4,9 %", "0,84", "−15,3 %", "−2,37"]], 0.6, 1.35, 7.6, [2.6, 0.9, 0.9, 1.0, 1.0, 1.2], 13, true);
card(s, 8.5, 1.35, 4.2, 5.2, "Comment lire", "Vendre des options améliore le rendement par unité de risque tant que la vol implicite est plus chère que la vol réalisée.\n\nLe prix à payer : une asymétrie négative et des pertes concentrées dans les krachs.\n\nRègle d'honnêteté : marché simulé = mécanismes, pas prédiction. Le labo accepte ton propre CSV.", { size: 14 });

s = content("Options de taux : caplets, swaptions, futures", "Le marché cote en vol normale (bp) parce que les taux peuvent être proches de zéro ou négatifs.");
formula(s, 0.6, 1.35, 12.1, 0.9, "C = A · [ (F − K) N(d) + σN √T n(d) ],   d = (F − K) / (σN √T)", 22);
stat(s, 0.7, 2.6, 3.8, "165 162 €", "Swaption payeuse 1y5y ATM, 10 M€, 90 bp, annuité 4,6");
stat(s, 4.8, 2.6, 3.8, "0,4·σ√T", "Approximation de tête ATM (× annuité × nominal)", HEX.blue);
stat(s, 8.9, 2.6, 3.8, "Call = floor", "Call sur future Euribor/SOFR (cote 100 − taux)", HEX.green);
bullets(s, ["Caplet : option sur un taux forward, payée en fin de période (τ·DF)", "Swaption : option sur un taux de swap, numéraire = annuité", "Bund (OGBL) : américaine mais futures-style, donc jamais exercée tôt"], 0.7, 4.9, 12, 1.6, 15);

s = content("Change : conventions et smile en trois cotations", "ATM, risk reversal et butterfly 25 delta suffisent pour reconstruire tout le smile (vanna-volga).");
formula(s, 0.6, 1.35, 12.1, 0.9, "σ25C = ATM + BF + RR/2      σ25P = ATM + BF − RR/2", 22);
table(s, [["Convention", "Quand", "Effet"], ["Delta spot", "Paires G10, échéances courtes", "e^{−rf T} N(d1)"], ["Delta forward", "Échéances longues", "N(d1)"], ["Prime ajustée", "Prime payée en devise étrangère (USDJPY…)", "Delta plus petit, strike call plus bas"], ["ATM delta neutre (DNS)", "Standard interbancaire", "K = F · e^{σ²T/2}"]], 0.6, 2.5, 7.6, [2.2, 3.0, 2.4], 13, true);
card(s, 8.5, 2.5, 4.2, 4.0, "Exemple EURUSD 6 mois", "ATM 8 %, RR −1,2, BF 0,35\nPut 25Δ : 8,95 % · K 1,0480\nATM DNS : 8,00 % · K 1,0926\nCall 25Δ : 7,75 % · K 1,1314\n(prime ajustée : 1,1314 → strike call plus bas)", { size: 14 });

s = content("Dividendes, matières premières et sujets avancés", "Trois familles de risques qu'on oublie dans Black-Scholes.");
card(s, 0.6, 1.35, 3.9, 5.2, "Dividendes et repo", "Dividende discret : on retire sa valeur actuelle du spot.\nCall américain : exercer la veille si D > K(1 − e^{−rδt}).\nDividende implicite : S − Ke^{−rT} − (C − P).\nCoût d'emprunt : baisse le forward comme un dividende.", { size: 14 });
card(s, 4.72, 1.35, 3.9, 5.2, "Matières premières", "Courbe en contango ou backwardation (rendement d'opportunité).\nKirk : option sur spread (crack, spark), prix ↓ quand la corrélation ↑.\nSamuelson : la vol monte quand l'échéance approche.\nAPO (asiatique) : ≈ 38 % moins chère que la vanille.", { size: 14 });
card(s, 8.85, 1.35, 3.85, 5.2, "Sujets avancés", "Convertible : max(plancher, parité) + option, risque crédit (Tsiveriotis-Fernandes).\nSLV : vol locale × stochastique, calibrée par particules.\nAttribution du skew : sticky strike vs moneyness.\nCVA ≈ (1 − R)·V₀·(1 − e^{−hT}).", { size: 14 });

s = content("S'entraîner : 24 exercices corrigés et un entraîneur", "Module 25 : du niveau ★ au ★★★★. Chaque exercice a un indice puis une solution détaillée ; le site tire des chiffres au hasard.");
table(s, [["Niveau", "Exemples"], ["★ Bases", "P&L à l'échéance, parité call-put, règle des 16"], ["★★ Pricing et grecques", "Call ATM de tête, nombre d'actions pour couvrir, effet d'un vega"], ["★★★ Desk", "P&L gamma/theta d'une journée, vol d'événement, vega × (σr − σi)"], ["★★★★ Exotiques et marchés", "Parité des barrières, pivots FX, variance swap, swaption de tête"]], 0.6, 1.35, 12.1, [3.4, 8.7], 15, true);

// =============== Fin ===============
pres.addSection({ title: "Conclusion" });
s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Conclusion" });
s.addText("Tout est dans le dépôt", { placeholder: "title" });
s.addText("cours/ : 26 modules + formulaire + glossaire · pdf/ : le cours complet\nsite/ : la version interactive (68 laboratoires)\noptionslab/ : la librairie Python testée · examples/ : tous les chiffres et les figures", { placeholder: "body" });
s.addText("Hull · Bouzoubaa & Osseiran · Kakushadze & Serur", { x: 0.8, y: 6.4, w: 11, h: 0.5, fontSize: 16, color: HEX.white, margin: 0, isTextBox: true });

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("OK", OUT);
})();
