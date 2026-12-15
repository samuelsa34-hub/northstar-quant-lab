/* widgets_core.js — laboratoires interactifs : scénarios, Black-Scholes, grecques, payoffs, parité,
   arbre binomial, brownien, volatilité, stratégies. */
(function (global) {
  "use strict";
  const W = global.W = global.W || {};
  const { makeWidget, kpis, table, formula, note, chartBox, grid, tex, h, fr, sg, tn, range } = UI;
  const CH = Charts;
  const TYPE = { k: "type", label: "Type d'option", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: "call" };
  const yrs = (d) => d / 365;

  /* =====================================================================
     1. LABORATOIRE DE SCÉNARIOS — « et si les taux montaient de 5 % ? »
     ===================================================================== */
  W["scenario-lab"] = function (el, opt = {}) {
    const scenarios = [
      { name: "Taux +5 points", dS: 0, dVol: 0, dR: 5, dQ: 0, dDays: 0 },
      { name: "Taux +10 points", dS: 0, dVol: 0, dR: 10, dQ: 0, dDays: 0 },
      { name: "Taux −5 points", dS: 0, dVol: 0, dR: -5, dQ: 0, dDays: 0 },
      { name: "Vol +10 points", dS: 0, dVol: 10, dR: 0, dQ: 0, dDays: 0 },
      { name: "Krach −20 % et vol +15", dS: -20, dVol: 15, dR: -1, dQ: 0, dDays: 1 },
      { name: "1 mois passe, rien ne bouge", dS: 0, dVol: 0, dR: 0, dQ: 0, dDays: 30 },
    ].concat(opt.extra || []);
    const api = makeWidget(el, {
      badge: "Labo de scénarios",
      title: opt.title || "Que devient mon option si… ? (taux, vol, spot, temps, dividendes)",
      intro: "Choisis ton option, puis modifie, ajoute ou supprime des scénarios dans le tableau. Chaque ligne est revalorisée par Black-Scholes (« full reval ») et décomposée grecque par grecque. Les chocs de taux peuvent être en <b>points</b> (3 % → 8 % pour « +5 ») ou en <b>relatif</b> (3 % → 3,15 % pour « +5 % »).",
      params: [
        TYPE,
        { k: "side", label: "Position", type: "toggle", options: [["1", "Acheteur (long)"], ["-1", "Vendeur (short)"]], v: "1" },
        { k: "qty", label: "Nombre d'options", min: 1, max: 10000, step: 1, v: opt.qty || 100 },
        { k: "S", label: "Spot S", min: 1, max: 500, step: 0.5, v: 100, unit: "€" },
        { k: "K", label: "Strike K", min: 1, max: 500, step: 0.5, v: 100, unit: "€" },
        { k: "T", label: "Maturité", min: 1, max: 3650, step: 1, v: 365, unit: "jours" },
        { k: "r", label: "Taux r", min: -2, max: 20, step: 0.05, v: 3, unit: "%" },
        { k: "q", label: "Dividende q", min: 0, max: 15, step: 0.05, v: 0, unit: "%" },
        { k: "vol", label: "Vol σ", min: 1, max: 150, step: 0.5, v: 20, unit: "%" },
        { k: "rmode", label: "Choc de taux exprimé en", type: "toggle", options: [["pts", "points"], ["rel", "% relatif"]], v: "pts" },
        { k: "xvar", label: "Courbe de sensibilité selon", type: "select", options: [["r", "le taux r"], ["vol", "la vol σ"], ["S", "le spot S"], ["T", "la maturité T"], ["q", "le dividende q"]], v: opt.xvar || "r" },
      ],
      render(s, out) {
        const side = +s.side, Q = s.qty * side, T = s.T / 365, r = s.r / 100, q = s.q / 100, v = s.vol / 100;
        const base = F.greeks(s.S, s.K, T, r, q, v, s.type);
        const posName = (side > 0 ? "Long " : "Short ") + (s.type === "call" ? "call" : "put");
        kpis(out, [
          { label: `Prix unitaire (${posName})`, value: fr(base.price, 4) + " €" },
          { label: "Valeur de la position", value: sg(Q * base.price, 2) + " €" },
          { label: "Delta position (actions)", value: sg(Q * base.delta, 1) },
          { label: "Rho position (€ / +1 pt de taux)", value: sg(Q * base.rho, 2) },
          { label: "Vega position (€ / pt de vol)", value: sg(Q * base.vega, 2) },
          { label: "Theta position (€ / jour)", value: sg(Q * base.theta, 2) },
        ]);
        // ---- tableau éditable des scénarios
        const wrap = h("div", { class: "tbl-wrap" });
        const t = h("table", { class: "w-table scen" });
        t.innerHTML = `<thead><tr><th>Scénario</th><th>Spot %</th><th>Vol pts</th><th>Taux ${s.rmode === "pts" ? "pts" : "% rel."}</th><th>Div. pts</th><th>Jours</th><th>Nouveau prix</th><th>P&L position</th><th>P&L %</th><th></th></tr></thead>`;
        const tb = h("tbody");
        const results = [];
        scenarios.forEach((sc, i) => {
          const S2 = s.S * (1 + sc.dS / 100), v2 = Math.max(v + sc.dVol / 100, 0.001);
          const r2 = s.rmode === "pts" ? r + sc.dR / 100 : r * (1 + sc.dR / 100);
          const q2 = Math.max(q + sc.dQ / 100, 0), T2 = Math.max(T - sc.dDays / 365, 0);
          const p2 = F.bs(S2, s.K, T2, r2, q2, v2, s.type);
          const pnl = Q * (p2 - base.price);
          // décomposition par grecques
          const dS = S2 - s.S, dv = (v2 - v) * 100, dr = (r2 - r) * 100;
          const parts = { Delta: base.delta * dS, Gamma: 0.5 * base.gamma * dS * dS, Vega: base.vega * dv, Theta: base.theta * sc.dDays, Rho: base.rho * dr, Vanna: base.vanna * dS * dv, Volga: 0.5 * base.volga * dv * dv };
          results.push({ sc, p2, pnl, parts, r2, T2 });
          const tr = h("tr");
          const inp = (key, w) => { const td = h("td"); const e = h("input", { type: key === "name" ? "text" : "number", value: sc[key], step: "any", style: `width:${w}` }); e.addEventListener("change", () => { sc[key] = key === "name" ? e.value : +String(e.value).replace(",", ".") || 0; api.rerender(); }); td.appendChild(e); return td; };
          tr.append(inp("name", "12em"), inp("dS", "4.5em"), inp("dVol", "4.5em"), inp("dR", "4.5em"), inp("dQ", "4em"), inp("dDays", "4.5em"));
          tr.appendChild(h("td", {}, fr(p2, 4)));
          tr.appendChild(h("td", { class: pnl >= 0 ? "pos" : "neg" }, sg(pnl, 2) + " €"));
          tr.appendChild(h("td", { class: pnl >= 0 ? "pos" : "neg" }, base.price > 1e-9 ? sg(100 * (p2 - base.price) / base.price * side, 1) + " %" : "—"));
          const del = h("button", { type: "button", class: "icon", title: "Supprimer" }, "✕");
          del.addEventListener("click", () => { scenarios.splice(i, 1); api.rerender(); });
          const td = h("td"); td.appendChild(del); tr.appendChild(td);
          tb.appendChild(tr);
        });
        t.appendChild(tb); wrap.appendChild(t);
        const add = h("button", { type: "button", class: "primary small" }, "+ Ajouter un scénario");
        add.addEventListener("click", () => { scenarios.push({ name: "Mon scénario", dS: 0, dVol: 0, dR: 1, dQ: 0, dDays: 0 }); api.rerender(); });
        out.appendChild(h("h4", {}, "Tes scénarios (modifie n'importe quelle case)"));
        out.appendChild(wrap); out.appendChild(add);
        // ---- détail d'un scénario sélectionné
        const sel = h("select", { class: "inline" });
        results.forEach((x, i) => sel.appendChild(h("option", { value: i }, x.sc.name)));
        const detail = h("div");
        const draw = () => {
          detail.innerHTML = "";
          const x = results[+sel.value]; if (!x) return;
          const lbl = Object.keys(x.parts).concat(["Inexpliqué"]);
          const vals = Object.values(x.parts).map((v) => Q * v);
          const expl = vals.reduce((a, b) => a + b, 0);
          vals.push(x.pnl - expl);
          CH.bar(chartBox(detail), { labels: lbl, values: vals, signColors: true, title: `Décomposition du P&L : « ${x.sc.name} » (€)`, valueFmt: (v) => sg(v, 0) });
          const dRtxt = s.rmode === "pts" ? `${sg(x.sc.dR, 2)} points (r : ${fr(s.r, 2)} % → ${fr(100 * x.r2, 2)} %)` : `${sg(x.sc.dR, 1)} % relatif (r : ${fr(s.r, 2)} % → ${fr(100 * x.r2, 3)} %)`;
          const why = [];
          if (x.sc.dR) why.push(`<b>Taux ${dRtxt}</b> : ${s.type === "call" ? "un call est un achat à terme : le strike payé plus tard vaut moins aujourd'hui (Ke<sup>−rT</sup> baisse) et le forward S·e<sup>(r−q)T</sup> monte, donc le call " + (x.sc.dR > 0 ? "gagne" : "perd") : "un put est une vente à terme : le strike encaissé plus tard vaut moins aujourd'hui, donc le put " + (x.sc.dR > 0 ? "perd" : "gagne")}. Effet estimé par le rho : ${sg(Q * x.parts.Rho, 2)} €. L'effet croît avec la maturité (rho ∝ T) : sur ${fr(s.T, 0)} jours il ${s.T < 90 ? "reste faible" : "devient significatif"}.`);
          if (x.sc.dVol) why.push(`<b>Vol ${sg(x.sc.dVol, 1)} points</b> : effet vega ${sg(Q * x.parts.Vega, 2)} € (+ volga ${sg(Q * x.parts.Volga, 2)} €). L'acheteur d'options est long vol.`);
          if (x.sc.dS) why.push(`<b>Spot ${sg(x.sc.dS, 1)} %</b> : delta ${sg(Q * x.parts.Delta, 2)} €, gamma ${sg(Q * x.parts.Gamma, 2)} € (la convexité ${Q > 0 ? "aide" : "coûte"} quel que soit le sens).`);
          if (x.sc.dDays) why.push(`<b>${fr(x.sc.dDays, 0)} jours passent</b> : theta ≈ ${sg(Q * x.parts.Theta, 2)} € (approximation linéaire ; le theta s'accélère près de l'échéance, d'où l'écart avec la revalorisation complète).`);
          if (x.sc.dQ) why.push(`<b>Dividende ${sg(x.sc.dQ, 2)} points</b> : le forward ${x.sc.dQ > 0 ? "baisse" : "monte"}, ${s.type === "call" ? "le call " + (x.sc.dQ > 0 ? "perd" : "gagne") : "le put " + (x.sc.dQ > 0 ? "gagne" : "perd")}.`);
          why.push(`<b>Revalorisation complète</b> : ${sg(x.pnl, 2)} € ; somme des grecques : ${sg(expl, 2)} € ; écart (ordres supérieurs) : ${sg(x.pnl - expl, 2)} €.`);
          note(detail, why.join("<br>"));
        };
        sel.addEventListener("change", draw);
        const lab = h("div", { class: "w-inline" }); lab.append(h("span", {}, "Expliquer le scénario : "), sel);
        out.appendChild(lab); out.appendChild(detail); draw();
        // ---- courbe de sensibilité
        const xv = s.xvar;
        const cfgs = {
          r: { a: Math.min(-2, s.r - 10), b: s.r + 10, lab: "Taux r (%)", f: (x) => F.bs(s.S, s.K, T, x / 100, q, v, s.type), cur: s.r },
          vol: { a: 1, b: Math.max(60, s.vol * 2), lab: "Volatilité σ (%)", f: (x) => F.bs(s.S, s.K, T, r, q, x / 100, s.type), cur: s.vol },
          S: { a: s.S * 0.5, b: s.S * 1.5, lab: "Spot S (€)", f: (x) => F.bs(x, s.K, T, r, q, v, s.type), cur: s.S },
          T: { a: 1, b: Math.max(730, s.T * 2), lab: "Maturité (jours)", f: (x) => F.bs(s.S, s.K, x / 365, r, q, v, s.type), cur: s.T },
          q: { a: 0, b: Math.max(10, s.q * 2), lab: "Dividende q (%)", f: (x) => F.bs(s.S, s.K, T, r, x / 100, v, s.type), cur: s.q },
        }[xv];
        const xs = range(cfgs.a, cfgs.b, 160);
        const ys = xs.map((x) => Q * (cfgs.f(x) - base.price));
        CH.line(chartBox(out), {
          title: `P&L de la position selon ${cfgs.lab.split(" (")[0].toLowerCase()} (tout le reste inchangé)`,
          series: [{ name: "P&L (€)", x: xs, y: ys }], xLabel: cfgs.lab, yLabel: "P&L (€)", zeroFill: true,
          vlines: [{ x: cfgs.cur, label: "aujourd'hui" }], tipDigits: 2,
        });
        // ---- heatmap taux x vol
        const dRs = [-10, -5, -2, 0, 2, 5, 10], dVs = [-10, -5, 0, 5, 10, 20];
        const z = dVs.map((dv) => dRs.map((dr) => Q * (F.bs(s.S, s.K, T, s.rmode === "pts" ? r + dr / 100 : r * (1 + dr / 100), q, Math.max(v + dv / 100, 0.001), s.type) - base.price)));
        CH.heatmap(chartBox(out), { title: "Grille de stress : choc de taux × choc de vol (P&L €)", xLabels: dRs.map((d) => sg(d, 0) + (s.rmode === "pts" ? " pt" : " %")), yLabels: dVs.map((d) => sg(d, 0) + " vol"), z, xName: "taux", yName: "vol", xLabel: "Choc de taux", yLabel: "Choc de vol", fmt: (v) => sg(v, 0) });
      },
    });
    return api;
  };

  /* =====================================================================
     2. BLACK-SCHOLES PAS À PAS (formules avec tes chiffres)
     ===================================================================== */
  const bsParams = (o = {}) => [
    TYPE,
    { k: "S", label: "Spot S", min: 1, max: 300, step: 0.5, v: o.S ?? 100, unit: "€" },
    { k: "K", label: "Strike K", min: 1, max: 300, step: 0.5, v: o.K ?? 100, unit: "€" },
    { k: "T", label: "Maturité T", min: 0.01, max: 5, step: 0.01, v: o.T ?? 1, unit: "ans" },
    { k: "r", label: "Taux r", min: -2, max: 15, step: 0.05, v: o.r ?? 3, unit: "%" },
    { k: "q", label: "Dividende q", min: 0, max: 10, step: 0.05, v: o.q ?? 0, unit: "%" },
    { k: "vol", label: "Vol σ", min: 1, max: 120, step: 0.5, v: o.vol ?? 20, unit: "%" },
  ];
  W["bs-steps"] = function (el, o = {}) {
    makeWidget(el, {
      title: "La formule de Black-Scholes calculée sous tes yeux",
      intro: "Chaque ligne affiche la formule avec <b>tes</b> valeurs. Bouge un curseur : tout se recalcule.",
      params: bsParams(o),
      presets: [{ label: "Exemple Hull (42/40/6 mois/10 %)", set: { S: 42, K: 40, T: 0.5, r: 10, q: 0, vol: 20, type: "call" } }, { label: "Référence du cours", set: { S: 100, K: 100, T: 1, r: 3, q: 0, vol: 20 } }, { label: "Taux +5 points", set: (s) => ({ r: +(s.r + 5).toFixed(2) }) }, { label: "Taux −5 points", set: (s) => ({ r: +(s.r - 5).toFixed(2) }) }],
      render(s, out) {
        const T = s.T, r = s.r / 100, q = s.q / 100, v = s.vol / 100;
        const g = F.greeks(s.S, s.K, T, r, q, v, s.type);
        const sqT = Math.sqrt(T);
        formula(out, `d_1=\\frac{\\ln(S/K)+(r-q+\\sigma^2/2)T}{\\sigma\\sqrt T}=\\frac{\\ln(${tn(s.S, 2)}/${tn(s.K, 2)})+(${tn(r, 4)}-${tn(q, 4)}+${tn(v * v / 2, 4)})\\times${tn(T, 2)}}{${tn(v, 4)}\\times${tn(sqT, 4)}}=\\boxed{${tn(g.d1, 4)}}`);
        formula(out, `d_2=d_1-\\sigma\\sqrt T=${tn(g.d1, 4)}-${tn(v * sqT, 4)}=\\boxed{${tn(g.d2, 4)}}`);
        formula(out, `N(d_1)=${tn(g.Nd1, 4)}\\qquad N(d_2)=${tn(g.Nd2, 4)}\\qquad e^{-rT}=${tn(Math.exp(-r * T), 4)}\\qquad e^{-qT}=${tn(Math.exp(-q * T), 4)}`);
        if (s.type === "call") formula(out, `C=Se^{-qT}N(d_1)-Ke^{-rT}N(d_2)=${tn(s.S * Math.exp(-q * T) * g.Nd1, 4)}-${tn(s.K * Math.exp(-r * T) * g.Nd2, 4)}=\\boxed{${tn(g.price, 4)}\\text{ €}}`, "hl");
        else formula(out, `P=Ke^{-rT}N(-d_2)-Se^{-qT}N(-d_1)=${tn(s.K * Math.exp(-r * T) * (1 - g.Nd2), 4)}-${tn(s.S * Math.exp(-q * T) * (1 - g.Nd1), 4)}=\\boxed{${tn(g.price, 4)}\\text{ €}}`, "hl");
        const other = F.bs(s.S, s.K, T, r, q, v, s.type === "call" ? "put" : "call");
        kpis(out, [
          { label: "Probabilité risque-neutre d'exercice", value: fr(100 * g.probITM, 1) + " %" },
          { label: "Delta", value: fr(g.delta, 4) },
          { label: s.type === "call" ? "Put de même strike (parité)" : "Call de même strike (parité)", value: fr(other, 4) + " €" },
          { label: "Approximation 0,4·S·σ·√T", value: fr(0.4 * s.S * v * sqT, 3) + " €" },
          { label: "Valeur intrinsèque", value: fr(Math.max(s.type === "call" ? s.S - s.K : s.K - s.S, 0), 3) + " €" },
          { label: "Valeur temps", value: fr(g.price - Math.max(s.type === "call" ? s.S - s.K : s.K - s.S, 0), 3) + " €" },
        ]);
        note(out, `Lecture : ${s.type === "call" ? "tu recevras l'action (valeur pondérée " + fr(s.S * Math.exp(-q * T) * g.Nd1, 2) + " €) et tu paieras le strike actualisé pondéré par la probabilité de devoir le payer (" + fr(s.K * Math.exp(-r * T) * g.Nd2, 2) + " €)." : "tu recevras le strike actualisé pondéré (" + fr(s.K * Math.exp(-r * T) * (1 - g.Nd2), 2) + " €) et tu livreras l'action pondérée (" + fr(s.S * Math.exp(-q * T) * (1 - g.Nd1), 2) + " €)."}`);
      },
    });
  };

  W["time-value"] = function (el) {
    makeWidget(el, {
      title: "Valeur temps : prix Black-Scholes contre valeur intrinsèque",
      params: [TYPE, { k: "K", label: "Strike", min: 50, max: 150, step: 1, v: 100, unit: "€" }, { k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 20, unit: "%" }, { k: "r", label: "Taux", min: -1, max: 10, step: 0.25, v: 3, unit: "%" }, { k: "d", label: "Jours restants (courbe 3)", min: 1, max: 365, step: 1, v: 7, unit: "j" }],
      render(s, out) {
        const xs = range(50, 150, 200), r = s.r / 100, v = s.vol / 100;
        const intr = xs.map((x) => Math.max(s.type === "call" ? x - s.K : s.K - x, 0));
        CH.line(chartBox(out), { title: "Prix de l'option selon le spot", xLabel: "Spot S", yLabel: "Prix", series: [
          { name: "T = 1 an", x: xs, y: xs.map((x) => F.bs(x, s.K, 1, r, 0, v, s.type)) },
          { name: "T = 3 mois", x: xs, y: xs.map((x) => F.bs(x, s.K, 0.25, r, 0, v, s.type)) },
          { name: `T = ${s.d} jours`, x: xs, y: xs.map((x) => F.bs(x, s.K, s.d / 365, r, 0, v, s.type)) },
          { name: "Valeur intrinsèque", x: xs, y: intr, dash: true, color: "#14202e" }], vlines: [{ x: s.K, label: "K" }] });
        const tv = xs.map((x, i) => F.bs(x, s.K, 0.25, r, 0, v, s.type) - intr[i]);
        CH.line(chartBox(out), { title: "Valeur temps (3 mois) : maximale à la monnaie", xLabel: "Spot S", yLabel: "Valeur temps", series: [{ name: "Valeur temps", x: xs, y: tv, color: "#00a07e" }], vlines: [{ x: s.K, label: "K" }] });
      },
    });
  };

  W["black76-gk"] = function (el) {
    makeWidget(el, {
      title: "Les cousins : Black-76 (futures) et Garman-Kohlhagen (change)",
      params: [
        { k: "model", label: "Modèle", type: "toggle", options: [["b76", "Black-76 (future)"], ["gk", "Garman-Kohlhagen (FX)"]], v: "gk" }, TYPE,
        { k: "F", label: "Future / spot FX", min: 0.5, max: 200, step: 0.005, v: 1.08 },
        { k: "K", label: "Strike", min: 0.5, max: 200, step: 0.005, v: 1.10 },
        { k: "T", label: "Maturité", min: 0.02, max: 3, step: 0.01, v: 0.5, unit: "ans" },
        { k: "rd", label: "Taux domestique", min: -1, max: 10, step: 0.05, v: 4.5, unit: "%" },
        { k: "rf", label: "Taux étranger (GK)", min: -1, max: 10, step: 0.05, v: 2.5, unit: "%" },
        { k: "vol", label: "Vol", min: 1, max: 80, step: 0.25, v: 8, unit: "%" },
      ],
      presets: [{ label: "EURUSD 1,08 / 1,10", set: { model: "gk", F: 1.08, K: 1.1, T: 0.5, rd: 4.5, rf: 2.5, vol: 8 } }, { label: "Future Brent 80 / 85", set: { model: "b76", F: 80, K: 85, T: 0.25, rd: 4, vol: 35 } }],
      render(s, out) {
        const rd = s.rd / 100, rf = s.rf / 100, v = s.vol / 100;
        const q = s.model === "b76" ? rd : rf;
        const p = F.bs(s.F, s.K, s.T, rd, q, v, s.type), g = F.greeks(s.F, s.K, s.T, rd, q, v, s.type);
        if (s.model === "b76") formula(out, `C=e^{-rT}[F N(d_1)-K N(d_2)],\\ d_{1,2}=\\frac{\\ln(F/K)\\pm\\sigma^2T/2}{\\sigma\\sqrt T}\\ \\Rightarrow\\ ${s.type === "call" ? "C" : "P"}=\\boxed{${tn(p, 4)}}`);
        else formula(out, `C=Se^{-r_fT}N(d_1)-Ke^{-r_dT}N(d_2),\\ \\ q=r_f=${tn(rf, 4)}\\ \\Rightarrow\\ ${s.type === "call" ? "C" : "P"}=\\boxed{${tn(p, 5)}}`);
        kpis(out, [{ label: "Prix (devise domestique)", value: fr(p, 5) }, { label: "En % du nominal", value: fr(100 * p / s.F, 3) + " %" }, { label: "Delta", value: fr(g.delta, 4) }, { label: "Forward", value: fr(s.model === "b76" ? s.F : s.F * Math.exp((rd - rf) * s.T), 5) }]);
        note(out, s.model === "gk" ? "La devise étrangère rapporte son taux r<sub>f</sub> comme une action verse un dividende : on applique BSM avec q = r<sub>f</sub>. Si r<sub>d</sub> > r<sub>f</sub>, le forward est au-dessus du spot." : "Un future ne coûte rien à acheter : son drift risque-neutre est nul. C'est BSM avec q = r ; le prix ne dépend que du future, du strike, de la vol et de l'actualisation.");
      },
    });
  };

  /* =====================================================================
     3. GRECQUES
     ===================================================================== */
  W["greeks-live"] = function (el) {
    makeWidget(el, {
      title: "Les grecques en direct : formules, valeurs et courbes",
      params: bsParams().concat([{ k: "g", label: "Grecque tracée", type: "select", options: [["delta", "Delta"], ["gamma", "Gamma"], ["vega", "Vega"], ["theta", "Theta"], ["rho", "Rho"], ["vanna", "Vanna"], ["volga", "Volga"], ["charm", "Charm"], ["price", "Prix"]], v: "gamma" }]),
      presets: [{ label: "1 semaine avant l'échéance", set: { T: 0.02 } }, { label: "1 an", set: { T: 1 } }, { label: "Vol de crise 60 %", set: { vol: 60 } }, { label: "Taux à 10 %", set: { r: 10 } }],
      render(s, out) {
        const r = s.r / 100, q = s.q / 100, v = s.vol / 100, G = F.greeks(s.S, s.K, s.T, r, q, v, s.type);
        const sq = Math.sqrt(s.T), dq = Math.exp(-q * s.T);
        table(out, ["Grecque", "Formule avec tes chiffres", "Valeur", "Lecture"], [
          ["Delta Δ", `<span class="tx" data-tex="${s.type === "call" ? `e^{-qT}N(d_1)=${tn(dq, 4)}\\times${tn(G.Nd1, 4)}` : `e^{-qT}(N(d_1)-1)=${tn(dq, 4)}\\times(${tn(G.Nd1, 4)}-1)`}"></span>`, fr(G.delta, 4), `+1 € de spot → ${sg(G.delta, 3)} € ; couvrir avec ${fr(Math.abs(G.delta) * 100, 0)} actions pour 100 options`],
          ["Gamma Γ", `<span class="tx" data-tex="\\frac{e^{-qT}n(d_1)}{S\\sigma\\sqrt T}=\\frac{${tn(dq * F.n(G.d1), 4)}}{${tn(s.S, 1)}\\times${tn(v, 3)}\\times${tn(sq, 3)}}"></span>`, fr(G.gamma, 5), `+1 € de spot → delta ${sg(G.gamma, 4)}`],
          ["Vega", `<span class="tx" data-tex="\\frac{Se^{-qT}n(d_1)\\sqrt T}{100}=\\frac{${tn(s.S, 1)}\\times${tn(dq * F.n(G.d1), 4)}\\times${tn(sq, 3)}}{100}"></span>`, fr(G.vega, 4), `+1 point de vol → ${sg(G.vega, 3)} €`],
          ["Theta Θ", `<span class="tx" data-tex="\\Theta/365"></span>`, fr(G.theta, 5), `un jour passe → ${sg(G.theta, 4)} €`],
          ["Rho ρ", `<span class="tx" data-tex="${s.type === "call" ? `KTe^{-rT}N(d_2)/100` : `-KTe^{-rT}N(-d_2)/100`}"></span>`, fr(G.rho, 4), `+1 point de taux → ${sg(G.rho, 3)} € ; +5 points → ${sg(5 * G.rho, 3)} € (approx.)`],
          ["Vanna", `<span class="tx" data-tex="-e^{-qT}n(d_1)d_2/\\sigma"></span>`, fr(G.vanna, 5), "variation du delta pour +1 pt de vol"],
          ["Volga", `<span class="tx" data-tex="\\mathcal V d_1d_2/\\sigma"></span>`, fr(G.volga, 5), "variation du vega pour +1 pt de vol"],
          ["Charm", `<span class="tx" data-tex="\\partial\\Delta/\\partial t"></span>`, fr(G.charm, 5), "dérive du delta par jour"],
        ]);
        out.querySelectorAll(".tx").forEach((e) => tex(e, e.dataset.tex, false));
        formula(out, `\\Theta+(r-q)S\\Delta+\\tfrac12\\sigma^2S^2\\Gamma=${tn(G.thetaYear, 4)}+${tn((r - q) * s.S * G.delta, 4)}+${tn(0.5 * v * v * s.S * s.S * G.gamma, 4)}=${tn(G.thetaYear + (r - q) * s.S * G.delta + 0.5 * v * v * s.S * s.S * G.gamma, 4)}=rV=${tn(r * G.price, 4)}\\ ✓`);
        const xs = range(s.K * 0.5, s.K * 1.5, 200);
        const Ts = [1, 0.25, 0.04, s.T].filter((x, i, a) => a.indexOf(x) === i);
        CH.line(chartBox(out), { title: `${s.g === "price" ? "Prix" : s.g[0].toUpperCase() + s.g.slice(1)} selon le spot, pour plusieurs maturités`, xLabel: "Spot S", yLabel: s.g, tipDigits: 5,
          series: Ts.map((T, i) => ({ name: T === s.T ? `ta maturité (${fr(T, 2)} an)` : `T = ${fr(T, 2)} an`, x: xs, y: xs.map((x) => F.greeks(x, s.K, T, r, q, v, s.type)[s.g]), width: T === s.T ? 3 : 1.6 })),
          vlines: [{ x: s.K, label: "K" }], points: [{ x: s.S, y: G[s.g], label: "toi" }] });
      },
    });
  };

  /* =====================================================================
     4. PAYOFFS DE BASE
     ===================================================================== */
  W["payoff-basics"] = function (el) {
    makeWidget(el, {
      title: "Long ou short, call ou put : ton P&L à l'échéance",
      params: [TYPE, { k: "side", label: "Position", type: "toggle", options: [["1", "Acheteur"], ["-1", "Vendeur"]], v: "1" },
        { k: "K", label: "Strike", min: 50, max: 150, step: 1, v: 100, unit: "€" }, { k: "prem", label: "Prime", min: 0.1, max: 30, step: 0.05, v: 4, unit: "€" },
        { k: "n", label: "Contrats (quotité 100)", min: 1, max: 100, step: 1, v: 1 }, { k: "ST", label: "Spot à l'échéance testé", min: 50, max: 150, step: 0.5, v: 120, unit: "€" }],
      render(s, out) {
        const side = +s.side, m = s.n * 100;
        const pay = (x) => s.type === "call" ? Math.max(x - s.K, 0) : Math.max(s.K - x, 0);
        const pnl = (x) => side * m * (pay(x) - s.prem);
        const xs = range(50, 150, 300);
        const be = s.type === "call" ? s.K + s.prem : s.K - s.prem;
        kpis(out, [
          { label: "P&L au spot testé", value: sg(pnl(s.ST), 0) + " €", tone: pnl(s.ST) >= 0 ? "good" : "bad" },
          { label: "Point mort", value: fr(be, 2) + " €" },
          { label: side > 0 ? "Perte maximale" : "Gain maximal", value: fr(m * s.prem, 0) + " €" },
          { label: side > 0 ? "Gain maximal" : "Perte maximale", value: s.type === "call" ? "illimité" : fr(m * (s.K - s.prem), 0) + " €" },
          { label: "Rendement sur prime", value: side > 0 ? sg(100 * (pay(s.ST) - s.prem) / s.prem, 0) + " %" : "—" },
          { label: "Même mise en actions", value: sg(100 * (s.ST - 100) / 100, 1) + " %" },
        ]);
        CH.line(chartBox(out), { title: `${side > 0 ? "Achat" : "Vente"} de ${s.n} ${s.type} strike ${s.K}`, xLabel: "Spot à l'échéance S_T", yLabel: "P&L (€)", zeroFill: true, tipDigits: 0,
          series: [{ name: "P&L", x: xs, y: xs.map(pnl) }], vlines: [{ x: s.K, label: "K" }, { x: be, label: "point mort" }], points: [{ x: s.ST, y: pnl(s.ST), label: sg(pnl(s.ST), 0) + " €" }] });
        formula(out, `\\text{P\\&L}=${side > 0 ? "" : "-"}${s.n}\\times100\\times\\left[${s.type === "call" ? "(S_T-K)^+" : "(K-S_T)^+"}-\\text{prime}\\right]=${side > 0 ? "" : "-"}${s.n * 100}\\times[${tn(pay(s.ST), 2)}-${tn(s.prem, 2)}]=${tn(pnl(s.ST), 0)}\\text{ €}`);
      },
    });
  };

  /* =====================================================================
     5. PARITÉ, BORNES, ARBITRAGES
     ===================================================================== */
  W["parity"] = function (el) {
    makeWidget(el, {
      title: "Détecteur d'arbitrage : parité call-put, bornes et box",
      intro: "Entre des prix de marché. L'outil vérifie la parité et te dit quelle opération faire, avec les montants.",
      params: [{ k: "C", label: "Prix du call (marché)", min: 0, max: 50, step: 0.01, v: 10 }, { k: "P", label: "Prix du put (marché)", min: 0, max: 50, step: 0.01, v: 6.458 },
        { k: "S", label: "Spot", min: 1, max: 300, step: 0.5, v: 100 }, { k: "K", label: "Strike", min: 1, max: 300, step: 0.5, v: 100 },
        { k: "T", label: "Maturité", min: 0.01, max: 5, step: 0.01, v: 1, unit: "ans" }, { k: "r", label: "Taux", min: -2, max: 15, step: 0.05, v: 3, unit: "%" }, { k: "q", label: "Dividende", min: 0, max: 10, step: 0.05, v: 0, unit: "%" }, { k: "n", label: "Nombre d'arbitrages", min: 1, max: 10000, step: 1, v: 1000 }],
      presets: [{ label: "Prix BS justes", set: (s) => ({ C: +F.bs(s.S, s.K, s.T, s.r / 100, s.q / 100, 0.2, "call").toFixed(4), P: +F.bs(s.S, s.K, s.T, s.r / 100, s.q / 100, 0.2, "put").toFixed(4) }) }, { label: "Call trop cher (10,00)", set: { C: 10, P: 6.458 } }, { label: "Put trop cher", set: { C: 9.4134, P: 7.2 } }],
      render(s, out) {
        const r = s.r / 100, q = s.q / 100, Fd = s.S * Math.exp(-q * s.T), Kd = s.K * Math.exp(-r * s.T);
        const gap = (s.C - s.P) - (Fd - Kd);
        formula(out, `C-P=${tn(s.C - s.P, 4)}\\quad\\text{vs}\\quad Se^{-qT}-Ke^{-rT}=${tn(Fd, 4)}-${tn(Kd, 4)}=${tn(Fd - Kd, 4)}\\quad\\Rightarrow\\quad\\text{écart}=${tn(gap, 4)}`);
        const ok = Math.abs(gap) < 0.005;
        kpis(out, [{ label: "Écart de parité", value: sg(gap, 4) + " €", tone: ok ? "good" : "bad" }, { label: `Gain sans risque (${s.n} unités)`, value: ok ? "0 €" : fr(Math.abs(gap) * s.n, 2) + " €", tone: ok ? "" : "good" },
          { label: "Bornes du call", value: `[${fr(Math.max(Fd - Kd, 0), 2)} ; ${fr(Fd, 2)}]` }, { label: "Bornes du put", value: `[${fr(Math.max(Kd - Fd, 0), 2)} ; ${fr(Kd, 2)}]` }]);
        const steps = ok ? ["La parité est respectée (à 0,5 centime près) : pas d'arbitrage."] : gap > 0 ? [
          `<b>Conversion</b> (le call est trop cher relativement au put) :`, `1. Vendre ${s.n} calls : +${fr(s.C * s.n, 2)} €`, `2. Acheter ${s.n} puts : −${fr(s.P * s.n, 2)} €`, `3. Acheter ${s.n} actions : −${fr(s.S * s.n, 2)} €`, `4. Emprunter K·e<sup>−rT</sup> × ${s.n} = +${fr(Kd * s.n, 2)} €`,
          `Solde aujourd'hui : <b>+${fr(gap * s.n, 2)} €</b>. À l'échéance : action + put − call = K quoi qu'il arrive, ce qui rembourse exactement l'emprunt.`] : [
          `<b>Reversal</b> (le put est trop cher relativement au call) :`, `1. Acheter ${s.n} calls : −${fr(s.C * s.n, 2)} €`, `2. Vendre ${s.n} puts : +${fr(s.P * s.n, 2)} €`, `3. Vendre à découvert ${s.n} actions : +${fr(s.S * s.n, 2)} €`, `4. Prêter K·e<sup>−rT</sup> × ${s.n} = −${fr(Kd * s.n, 2)} €`, `Solde aujourd'hui : <b>+${fr(-gap * s.n, 2)} €</b>, position nulle à l'échéance.`];
        note(out, steps.join("<br>"), ok ? "" : "good");
        const bad = s.C > Fd || s.C < Math.max(Fd - Kd, 0) || s.P > Kd || s.P < Math.max(Kd - Fd, 0);
        if (bad) note(out, "⚠️ Un des prix est hors des bornes d'arbitrage : il n'a pas de vol implicite.", "bad");
        else {
          const ivc = F.impliedVol(s.C, s.S, s.K, s.T, r, q, "call").iv, ivp = F.impliedVol(s.P, s.S, s.K, s.T, r, q, "put").iv;
          note(out, `Vols implicites : call <b>${fr(100 * ivc, 2)} %</b>, put <b>${fr(100 * ivp, 2)} %</b>. Sans arbitrage elles sont égales : un écart de vol entre call et put de même strike est la même information que l'écart de parité.`);
        }
        formula(out, `\\text{Box}(K_1,K_2)=(K_2-K_1)e^{-rT}\\ \\Rightarrow\\ \\text{box }90/110 = 20\\times e^{-${tn(r, 4)}\\times${tn(s.T, 2)}}=${tn(20 * Math.exp(-r * s.T), 4)}`);
      },
    });
  };

  /* =====================================================================
     6. ARBRE BINOMIAL
     ===================================================================== */
  W["binomial-one"] = function (el) {
    makeWidget(el, {
      title: "Réplication sur une période : trouve le prix sans probabilité réelle",
      params: [TYPE, { k: "S", label: "Spot", min: 10, max: 200, step: 1, v: 100 }, { k: "u", label: "Hausse u", min: 1.01, max: 2, step: 0.01, v: 1.1 }, { k: "d", label: "Baisse d", min: 0.3, max: 0.99, step: 0.01, v: 0.9 },
        { k: "K", label: "Strike", min: 10, max: 200, step: 1, v: 100 }, { k: "r", label: "Taux", min: -2, max: 20, step: 0.25, v: 5, unit: "%" }, { k: "dt", label: "Durée", min: 0.1, max: 2, step: 0.05, v: 1, unit: "an" }, { k: "preal", label: "Probabilité « réelle » de hausse (pour voir qu'elle ne compte pas)", min: 1, max: 99, step: 1, v: 70, unit: "%", wide: true }],
      render(s, out) {
        const pay = (x) => s.type === "call" ? Math.max(x - s.K, 0) : Math.max(s.K - x, 0);
        const Su = s.S * s.u, Sd = s.S * s.d, Vu = pay(Su), Vd = pay(Sd), r = s.r / 100, g = Math.exp(r * s.dt);
        const delta = (Vu - Vd) / (Su - Sd), B = (Vu - delta * Su) / g, price = delta * s.S + B, p = (g - s.d) / (s.u - s.d);
        if (!(s.d < g && g < s.u)) note(out, `⚠️ Arbitrage : il faut d < e<sup>r·dt</sup> = ${fr(g, 4)} < u. Sinon l'action domine (ou est dominée par) le cash dans les deux états.`, "bad");
        const svg = `<svg viewBox="0 0 520 200" class="tree1"><line x1="90" y1="100" x2="330" y2="40"/><line x1="90" y1="100" x2="330" y2="160"/>
          <circle cx="80" cy="100" r="46"/><text x="80" y="96">S = ${fr(s.S, 1)}</text><text x="80" y="114">V = ${fr(price, 3)}</text>
          <rect x="330" y="12" width="180" height="56" rx="8"/><text x="420" y="36">S·u = ${fr(Su, 2)}</text><text x="420" y="56">payoff ${fr(Vu, 2)}</text>
          <rect x="330" y="132" width="180" height="56" rx="8"/><text x="420" y="156">S·d = ${fr(Sd, 2)}</text><text x="420" y="176">payoff ${fr(Vd, 2)}</text></svg>`;
        out.appendChild(h("div", { class: "w-svg" }, svg));
        formula(out, `\\Delta=\\frac{V_u-V_d}{S_u-S_d}=\\frac{${tn(Vu, 2)}-${tn(Vd, 2)}}{${tn(Su, 2)}-${tn(Sd, 2)}}=\\boxed{${tn(delta, 4)}}\\qquad B=\\frac{V_u-\\Delta S_u}{e^{r\\,dt}}=${tn(B, 4)}`);
        formula(out, `V=\\Delta S+B=${tn(delta * s.S, 4)}${B < 0 ? "" : "+"}${tn(B, 4)}=\\boxed{${tn(price, 4)}}\\qquad p=\\frac{e^{r\\,dt}-d}{u-d}=${tn(p, 4)}\\Rightarrow e^{-r\\,dt}[pV_u+(1-p)V_d]=${tn((p * Vu + (1 - p) * Vd) / g, 4)}`, "hl");
        const naive = (s.preal / 100 * Vu + (1 - s.preal / 100) * Vd) / g;
        note(out, `Avec ta probabilité « réelle » de ${s.preal} %, une espérance actualisée naïve donnerait ${fr(naive, 4)} €. Mais le portefeuille (${fr(delta, 3)} action ${B < 0 ? "+ emprunt de " + fr(-B, 2) : "+ prêt de " + fr(B, 2)} €) reproduit <b>exactement</b> le payoff dans les deux états : le seul prix sans arbitrage est ${fr(price, 4)} €, quelle que soit l'opinion sur la hausse.`);
      },
    });
  };
  W["crr-tree"] = function (el, o = {}) {
    makeWidget(el, {
      title: "Arbre CRR complet (européen ou américain)",
      intro: "Les nœuds où l'exercice anticipé est optimal sont en rouge.",
      params: [{ k: "type", label: "Type", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: o.type || "put" }, { k: "am", label: "Exercice", type: "toggle", options: [["1", "Américain"], ["0", "Européen"]], v: "1" },
        { k: "N", label: "Nombre de pas", min: 1, max: 7, step: 1, v: 3 }, { k: "S", label: "Spot", min: 50, max: 150, step: 1, v: 100 }, { k: "K", label: "Strike", min: 50, max: 150, step: 1, v: 100 },
        { k: "T", label: "Maturité", min: 0.1, max: 3, step: 0.1, v: 1, unit: "an" }, { k: "r", label: "Taux", min: 0, max: 15, step: 0.25, v: 5, unit: "%" }, { k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 20, unit: "%" }, { k: "q", label: "Dividende", min: 0, max: 10, step: 0.25, v: 0, unit: "%" }],
      render(s, out) {
        const res = F.crr(s.S, s.K, s.T, s.r / 100, s.q / 100, s.vol / 100, s.N, s.type, s.am === "1", true);
        const N = s.N, Wd = 140 + N * 120, Ht = Math.max(220, (N + 1) * 62);
        let svg = `<svg viewBox="0 0 ${Wd} ${Ht}" class="tree">`;
        const pos = (i, j) => [60 + i * 120, Ht / 2 - (j - i / 2) * (Ht - 60) / Math.max(N, 1)];
        for (let i = 0; i < N; i++) for (let j = 0; j <= i; j++) { const [x, y] = pos(i, j), [x1, y1] = pos(i + 1, j), [x2, y2] = pos(i + 1, j + 1); svg += `<line x1="${x}" y1="${y}" x2="${x1}" y2="${y1}"/><line x1="${x}" y1="${y}" x2="${x2}" y2="${y2}"/>`; }
        res.tree.forEach((lvl, i) => lvl.S.forEach((Sv, j) => { const [x, y] = pos(i, j); const ex = lvl.ex[j]; svg += `<g class="${ex ? "ex" : ""}"><rect x="${x - 48}" y="${y - 20}" width="96" height="40" rx="7"/><text x="${x}" y="${y - 3}">S ${fr(Sv, 2)}</text><text x="${x}" y="${y + 13}">V ${fr(lvl.V[j], 3)}</text></g>`; }));
        svg += "</svg>";
        out.appendChild(h("div", { class: "w-svg scroll" }, svg));
        const eu = F.crr(s.S, s.K, s.T, s.r / 100, s.q / 100, s.vol / 100, 500, s.type, false).price, am = F.crr(s.S, s.K, s.T, s.r / 100, s.q / 100, s.vol / 100, 500, s.type, true).price;
        formula(out, `u=e^{\\sigma\\sqrt{dt}}=${tn(res.u, 4)}\\quad d=1/u=${tn(res.d, 4)}\\quad p=\\frac{e^{(r-q)dt}-d}{u-d}=${tn(res.p, 4)}`);
        kpis(out, [{ label: `Prix (${N} pas)`, value: fr(res.price, 4) }, { label: "Européen (500 pas)", value: fr(eu, 4) }, { label: "Américain (500 pas)", value: fr(am, 4) }, { label: "Prime d'exercice anticipé", value: fr(am - eu, 4), tone: am - eu > 1e-6 ? "good" : "" }, { label: "Black-Scholes", value: fr(F.bs(s.S, s.K, s.T, s.r / 100, s.q / 100, s.vol / 100, s.type), 4) }]);
        if (s.type === "call" && s.q === 0) note(out, "Call sans dividende : la prime d'exercice anticipé est nulle (on n'exerce jamais un call américain sans dividende avant l'échéance). Mets un dividende pour la voir apparaître.");
      },
    });
  };
  W["crr-convergence"] = function (el) {
    makeWidget(el, {
      title: "Convergence de l'arbre vers Black-Scholes",
      params: [TYPE, { k: "Nmax", label: "Nombre de pas max", min: 20, max: 500, step: 10, v: 200 }, { k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 20, unit: "%" }, { k: "K", label: "Strike", min: 70, max: 130, step: 1, v: 100 }],
      render(s, out) {
        const ns = range(2, s.Nmax, Math.min(s.Nmax - 2, 249)).map(Math.round), bs = F.bs(100, s.K, 1, 0.05, 0, s.vol / 100, s.type);
        const ys = ns.map((n) => F.crr(100, s.K, 1, 0.05, 0, s.vol / 100, n, s.type, false).price);
        const avg = ns.map((n) => 0.5 * (F.crr(100, s.K, 1, 0.05, 0, s.vol / 100, n, s.type, false).price + F.crr(100, s.K, 1, 0.05, 0, s.vol / 100, n + 1, s.type, false).price));
        CH.line(chartBox(out), { title: "Prix CRR selon le nombre de pas (S = 100, T = 1, r = 5 %)", xLabel: "Nombre de pas N", yLabel: "Prix", tipDigits: 4, series: [{ name: "CRR", x: ns, y: ys, width: 1.2 }, { name: "Moyenne N et N+1", x: ns, y: avg, color: "#00a07e" }, { name: "Black-Scholes", x: ns, y: ns.map(() => bs), dash: true, color: "#f47230" }] });
        kpis(out, [{ label: "Black-Scholes", value: fr(bs, 4) }, { label: `CRR ${s.Nmax} pas`, value: fr(ys[ys.length - 1], 4) }, { label: "Erreur", value: sg(ys[ys.length - 1] - bs, 4) }]);
      },
    });
  };

  /* =====================================================================
     7. BROWNIEN GÉOMÉTRIQUE
     ===================================================================== */
  W["gbm"] = function (el) {
    let seed = 7;
    makeWidget(el, {
      title: "Simule le mouvement brownien géométrique",
      params: [{ k: "mu", label: "Drift μ", min: -20, max: 30, step: 0.5, v: 3, unit: "%" }, { k: "vol", label: "Vol σ", min: 1, max: 100, step: 1, v: 20, unit: "%" }, { k: "T", label: "Horizon", min: 0.1, max: 5, step: 0.1, v: 1, unit: "ans" }, { k: "n", label: "Trajectoires affichées", min: 1, max: 30, step: 1, v: 10 }],
      actions: [{ label: "↻ Nouvelles trajectoires", fn: (api) => { seed++; api.rerender(); } }],
      render(s, out) {
        const mu = s.mu / 100, v = s.vol / 100, steps = 120;
        const paths = F.gbmPaths(100, s.T, mu, 0, v, steps, s.n, seed);
        const t = range(0, s.T, steps);
        CH.line(chartBox(out), { title: "Trajectoires du spot (S₀ = 100)", xLabel: "Temps (années)", yLabel: "Spot", series: paths.map((p, i) => ({ name: "trajectoire " + (i + 1), x: t, y: Array.from(p), width: 1.3 })), tipDigits: 2 });
        const big = F.gbmPaths(100, s.T, mu, 0, v, 1, 20000, seed + 100).map((p) => p[1]);
        const mean = big.reduce((a, b) => a + b, 0) / big.length, sorted = big.slice().sort((a, b) => a - b), med = sorted[Math.floor(big.length / 2)];
        CH.histogram(chartBox(out), { title: "Distribution de S_T sur 20 000 simulations : log-normale, asymétrique à droite", xLabel: "S_T", series: [{ name: "S_T", values: big.filter((x) => x < sorted[Math.floor(big.length * 0.995)]) }], bins: 50, vlines: [{ x: mean, color: "#f47230" }, { x: med, color: "#00a07e" }] });
        kpis(out, [{ label: "E[S_T] théorique = 100·e^{μT}", value: fr(100 * Math.exp(mu * s.T), 2) }, { label: "Moyenne simulée (orange)", value: fr(mean, 2) }, { label: "Médiane théorique 100·e^{(μ−σ²/2)T}", value: fr(100 * Math.exp((mu - v * v / 2) * s.T), 2) }, { label: "Médiane simulée (verte)", value: fr(med, 2) }, { label: "Mouvement quotidien typique (σ/16)", value: fr(100 * v / 16, 2) + " %" }]);
        formula(out, `S_T=S_0\\exp\\left[\\left(\\mu-\\tfrac{\\sigma^2}{2}\\right)T+\\sigma\\sqrt T Z\\right],\\quad \\mu-\\tfrac{\\sigma^2}{2}=${tn(mu, 3)}-${tn(v * v / 2, 4)}=${tn(mu - v * v / 2, 4)}`);
        note(out, `Le « −σ²/2 » : +${fr(s.vol, 0)} % puis −${fr(s.vol, 0)} % ne ramène pas à 100 mais à ${fr(100 * (1 + v) * (1 - v), 2)}. Plus la vol est élevée, plus la médiane s'éloigne sous la moyenne.`);
      },
    });
  };

  /* =====================================================================
     8. VOLATILITÉ
     ===================================================================== */
  W["iv-solver"] = function (el) {
    makeWidget(el, {
      title: "Solveur de vol implicite (Newton-Raphson pas à pas)",
      params: [TYPE, { k: "price", label: "Prix de marché", min: 0.01, max: 60, step: 0.01, v: 10 }, { k: "S", label: "Spot", min: 1, max: 300, step: 0.5, v: 100 }, { k: "K", label: "Strike", min: 1, max: 300, step: 0.5, v: 100 }, { k: "T", label: "Maturité", min: 0.01, max: 5, step: 0.01, v: 1, unit: "ans" }, { k: "r", label: "Taux", min: -2, max: 15, step: 0.05, v: 3, unit: "%" }, { k: "q", label: "Dividende", min: 0, max: 10, step: 0.05, v: 0, unit: "%" }],
      render(s, out) {
        const res = F.impliedVol(s.price, s.S, s.K, s.T, s.r / 100, s.q / 100, s.type);
        if (res.error) { note(out, "⚠️ " + res.error, "bad"); return; }
        kpis(out, [{ label: "Vol implicite", value: fr(100 * res.iv, 3) + " %", tone: "good" }, { label: "Méthode", value: res.method }, { label: "Départ Brenner-Subrahmanyam", value: fr(100 * s.price / (0.4 * s.S * Math.sqrt(s.T)), 2) + " %" }, { label: "Mouvement quotidien pricé", value: fr(100 * res.iv / Math.sqrt(252), 2) + " %" }]);
        formula(out, `\\sigma_{n+1}=\\sigma_n-\\frac{\\text{BS}(\\sigma_n)-P_{\\text{marché}}}{\\mathcal V(\\sigma_n)}`);
        table(out, ["Itération", "σ", "Prix BS(σ)", "Écart", "Vega brut"], res.steps.map((x) => [x.i, fr(100 * x.sigma, 6) + " %", fr(x.price, 6), sg(x.diff, 8), fr(x.vega, 4)]), { compact: true });
        const xs = range(1, 100, 200);
        CH.line(chartBox(out), { title: "Le prix croît avec la vol : une seule vol donne le prix de marché", xLabel: "Volatilité (%)", yLabel: "Prix BS", series: [{ name: "BS(σ)", x: xs, y: xs.map((x) => F.bs(s.S, s.K, s.T, s.r / 100, s.q / 100, x / 100, s.type)) }], hlines: [{ y: s.price, label: "prix de marché" }], vlines: [{ x: 100 * res.iv, label: "vol implicite" }] });
      },
    });
  };
  W["vol-tools"] = function (el) {
    makeWidget(el, {
      title: "Calculettes de vol : règle des 16, vol forward, vol d'un événement",
      params: [{ k: "vol", label: "Vol annuelle", min: 1, max: 150, step: 0.5, v: 20, unit: "%" }, { k: "T1", label: "Maturité courte", min: 1, max: 365, step: 1, v: 7, unit: "jours" }, { k: "v1", label: "Vol courte", min: 1, max: 200, step: 0.5, v: 60, unit: "%" }, { k: "T2", label: "Maturité longue", min: 2, max: 730, step: 1, v: 30, unit: "jours" }, { k: "v2", label: "Vol longue", min: 1, max: 200, step: 0.5, v: 35, unit: "%" }, { k: "vn", label: "Vol « normale » hors événement", min: 1, max: 100, step: 0.5, v: 30, unit: "%" }],
      render(s, out) {
        const w1 = (s.v1 / 100) ** 2 * s.T1, w2 = (s.v2 / 100) ** 2 * s.T2;
        const fwd = s.T2 > s.T1 && w2 > w1 ? Math.sqrt((w2 - w1) / (s.T2 - s.T1)) : NaN;
        const ev2 = (s.v1 / 100) ** 2 * s.T1 - (s.vn / 100) ** 2 * (s.T1 - 1);
        const ev = ev2 > 0 ? Math.sqrt(ev2) : NaN;
        kpis(out, [{ label: "Mouvement quotidien (÷√252 ≈ ÷16)", value: fr(s.vol / Math.sqrt(252), 2) + " %" }, { label: "Mouvement hebdo", value: fr(s.vol / Math.sqrt(52), 2) + " %" }, { label: "Mouvement mensuel", value: fr(s.vol / Math.sqrt(12), 2) + " %" },
          { label: `Vol forward ${s.T1}→${s.T2} j`, value: Number.isFinite(fwd) ? fr(100 * fwd, 2) + " %" : "arbitrage !", tone: Number.isFinite(fwd) ? "" : "bad" },
          { label: "Vol du jour de l'événement (annualisée, base 365)", value: fr(100 * ev, 1) + " %" }, { label: "Mouvement pricé le jour J", value: fr(100 * ev / Math.sqrt(365), 2) + " %" }]);
        formula(out, `\\sigma_{fwd}=\\sqrt{\\frac{\\sigma_2^2T_2-\\sigma_1^2T_1}{T_2-T_1}}=\\sqrt{\\frac{${tn(s.v2 / 100, 2)}^2\\times${s.T2}-${tn(s.v1 / 100, 2)}^2\\times${s.T1}}{${s.T2 - s.T1}}}${Number.isFinite(fwd) ? "=" + tn(100 * fwd, 2) + "\\,\\%" : "\\ (\\text{variance totale décroissante : arbitrage calendaire})"}`);
        formula(out, `\\text{move}_{J}=\\sqrt{\\sigma_{court}^2\\tfrac{${s.T1}}{365}-\\sigma_{normale}^2\\tfrac{${s.T1 - 1}}{365}}=\\sqrt{${tn(s.v1 / 100, 2)}^2\\tfrac{${s.T1}}{365}-${tn(s.vn / 100, 2)}^2\\tfrac{${s.T1 - 1}}{365}}=${tn(100 * ev / Math.sqrt(365), 2)}\\,\\%`);
      },
    });
  };
  W["smile-svi"] = function (el) {
    makeWidget(el, {
      title: "Construis ton smile SVI et vérifie l'absence d'arbitrage",
      intro: "w(k) = a + b[ρ(k − m) + √((k − m)² + s²)], variance totale en fonction du log-strike k = ln(K/F).",
      params: [{ k: "T", label: "Maturité", min: 0.02, max: 3, step: 0.01, v: 0.5, unit: "an" }, { k: "a", label: "a (niveau)", min: -0.05, max: 0.2, step: 0.001, v: 0.015 }, { k: "b", label: "b (ailes)", min: 0, max: 0.6, step: 0.005, v: 0.12 }, { k: "rho", label: "ρ (skew)", min: -0.99, max: 0.99, step: 0.01, v: -0.6 }, { k: "m", label: "m (translation)", min: -0.4, max: 0.4, step: 0.005, v: 0.03 }, { k: "sg", label: "s (courbure ATM)", min: 0.005, max: 0.6, step: 0.005, v: 0.12 }],
      presets: [{ label: "Indice actions (skew)", set: { a: 0.015, b: 0.12, rho: -0.6, m: 0.03, sg: 0.12 } }, { label: "Change (smile)", set: { a: 0.004, b: 0.06, rho: 0, m: 0, sg: 0.15 } }, { label: "Matières premières (skew +)", set: { a: 0.02, b: 0.1, rho: 0.4, m: -0.02, sg: 0.1 } }, { label: "Arbitrage (b trop fort)", set: { a: -0.02, b: 0.5, rho: -0.2, m: 0, sg: 0.02 } }],
      render(s, out) {
        const ks = range(-0.6, 0.6, 200);
        const w = ks.map((k) => F.svi(k, s.a, s.b, s.rho, s.m, s.sg));
        const iv = w.map((x) => x > 0 ? 100 * Math.sqrt(x / s.T) : NaN);
        const g = ks.map((k) => F.sviG(k, s.a, s.b, s.rho, s.m, s.sg));
        const neg = g.some((x) => x < 0) || w.some((x) => x <= 0);
        CH.line(chartBox(out), { title: "Vol implicite selon le strike (en % du forward)", xLabel: "Strike / Forward (%)", yLabel: "Vol implicite (%)", series: [{ name: "Vol implicite", x: ks.map((k) => 100 * Math.exp(k)), y: iv }], vlines: [{ x: 100, label: "ATM" }], tipDigits: 2 });
        CH.line(chartBox(out), { title: "Fonction g(k) de Gatheral : doit rester ≥ 0 (densité positive)", xLabel: "log-strike k", yLabel: "g(k)", zeroFill: true, series: [{ name: "g(k)", x: ks, y: g, color: "#6a4ce2" }] });
        const atm = F.svi(0, s.a, s.b, s.rho, s.m, s.sg);
        kpis(out, [{ label: "Vol ATM", value: atm > 0 ? fr(100 * Math.sqrt(atm / s.T), 2) + " %" : "—" }, { label: "Vol 90 %", value: fr(100 * Math.sqrt(Math.max(F.svi(Math.log(0.9), s.a, s.b, s.rho, s.m, s.sg), 0) / s.T), 2) + " %" }, { label: "Vol 110 %", value: fr(100 * Math.sqrt(Math.max(F.svi(Math.log(1.1), s.a, s.b, s.rho, s.m, s.sg), 0) / s.T), 2) + " %" }, { label: "Arbitrage papillon ?", value: neg ? "OUI" : "non", tone: neg ? "bad" : "good" }]);
        if (neg) note(out, "La densité implicite devient négative quelque part : un butterfly aurait un prix négatif. Une surface utilisée pour pricer doit être corrigée.", "bad");
      },
    });
  };

  /* =====================================================================
     9. CONSTRUCTEUR DE STRATÉGIES (long / short, éditable)
     ===================================================================== */
  W["strategy-builder"] = function (el, o = {}) {
    let legs = null, lastKey = null;
    const groups = {};
    Object.entries(F.CATALOG).forEach(([k, v]) => { (groups[v.group] = groups[v.group] || []).push([k, v.name]); });
    const options = Object.entries(groups).flatMap(([g, arr]) => arr.map(([k, n]) => [k, `${g} · ${n}`]));
    const api = makeWidget(el, {
      badge: "Constructeur de stratégies",
      title: "Construis, inverse (long ↔ short) et stresse n'importe quelle stratégie",
      intro: "Choisis une stratégie du catalogue (classiques et rares), puis modifie chaque jambe : type, quantité (négative = vendue), strike, maturité, vol. Ajoute tes propres jambes. Les courbes montrent le P&L à l'échéance, aujourd'hui, et à la date de ton choix.",
      params: [
        { k: "key", label: "Stratégie", type: "select", options, v: o.preset || "iron_condor_short", wide: true },
        { k: "S0", label: "Spot", min: 10, max: 500, step: 1, v: 100 }, { k: "w", label: "Écart entre strikes", min: 1, max: 20, step: 0.5, v: 5, unit: "%" },
        { k: "Td", label: "Maturité", min: 5, max: 730, step: 1, v: 90, unit: "jours" }, { k: "vol", label: "Vol", min: 5, max: 100, step: 0.5, v: 20, unit: "%" },
        { k: "r", label: "Taux", min: -2, max: 15, step: 0.05, v: 3, unit: "%" }, { k: "t", label: "Date d'évaluation (jours écoulés)", min: 0, max: 729, step: 1, v: 45, unit: "j" },
        { k: "dvol", label: "Choc de vol à cette date", min: -30, max: 50, step: 1, v: 0, unit: "pts" }, { k: "mult", label: "Quotité", min: 1, max: 1000, step: 1, v: 100 },
      ],
      actions: [
        { label: "⇄ Inverser (version short / long)", fn: (a) => { legs.forEach((l) => (l.qty = -l.qty)); a.rerender(); } },
        { label: "+ Ajouter une jambe", fn: (a) => { legs.push({ kind: "call", qty: 1, K: a.state.S0, T: a.state.Td / 365, sigma: a.state.vol / 100 }); a.rerender(); } },
        { label: "↺ Recharger le modèle", fn: (a) => { lastKey = null; a.rerender(); } },
      ],
      render(s, out) {
        const sig = `${s.key}|${s.S0}|${s.w}|${s.Td}|${s.vol}`;
        if (sig !== lastKey) { legs = F.buildStrategy(s.key, s.S0, s.w / 100, s.Td / 365, s.vol / 100); lastKey = sig; }
        const info = F.CATALOG[s.key];
        const r = s.r / 100, m = s.mult;
        note(out, `<b>${info.name}</b> — vue : <b>${info.view}</b>. ${info.desc}`);
        // éditeur de jambes
        const wrap = h("div", { class: "tbl-wrap" }); const t = h("table", { class: "w-table legs" });
        t.innerHTML = "<thead><tr><th>Type</th><th>Quantité</th><th>Strike</th><th>Maturité (j)</th><th>Vol %</th><th>Prix unitaire</th><th></th></tr></thead>";
        const tb = h("tbody");
        legs.forEach((l, i) => {
          const tr = h("tr");
          const sel = h("select"); [["call", "Call"], ["put", "Put"], ["stock", "Action"]].forEach(([v, n]) => { const op = h("option", { value: v }, n); if (v === l.kind) op.selected = true; sel.appendChild(op); });
          sel.addEventListener("change", () => { l.kind = sel.value; api.rerender(); });
          const num = (val, cb, dis) => { const e = h("input", { type: "number", value: val, step: "any" }); if (dis) e.disabled = true; e.addEventListener("change", () => { cb(+String(e.value).replace(",", ".")); api.rerender(); }); return e; };
          const c = (x) => { const td = h("td"); td.appendChild(x); return td; };
          tr.append(c(sel), c(num(l.qty, (v) => (l.qty = v))), c(num(l.K, (v) => (l.K = v), l.kind === "stock")), c(num(Math.round(l.T * 365), (v) => (l.T = v / 365), l.kind === "stock")), c(num(+(100 * l.sigma).toFixed(2), (v) => (l.sigma = v / 100), l.kind === "stock")));
          tr.appendChild(h("td", {}, l.kind === "stock" ? fr(s.S0, 2) : fr(F.bs(s.S0, l.K, l.T, r, 0, l.sigma, l.kind), 3)));
          const del = h("button", { type: "button", class: "icon" }, "✕"); del.addEventListener("click", () => { legs.splice(i, 1); api.rerender(); }); tr.appendChild(c(del));
          tb.appendChild(tr);
        });
        t.appendChild(tb); wrap.appendChild(t); out.appendChild(wrap);
        if (!legs.length) return;
        const A = F.analyzeStrategy(legs, s.S0, r, 0);
        const g = A.greeks;
        kpis(out, [
          { label: A.premium >= 0 ? "Prime payée (débit)" : "Prime encaissée (crédit)", value: fr(Math.abs(A.premium) * m, 2) + " €" },
          { label: "Point(s) mort(s)", value: A.breakevens.length ? A.breakevens.map((x) => fr(x, 2)).join(" · ") : "aucun" },
          { label: "Gain max", value: A.maxProfit === Infinity ? "illimité" : fr(A.maxProfit * m, 0) + " €", tone: "good" },
          { label: "Perte max", value: A.maxLoss === -Infinity ? "illimitée" : fr(A.maxLoss * m, 0) + " €", tone: "bad" },
          { label: "Delta (actions)", value: sg(g.delta * m, 1) }, { label: "Gamma", value: sg(g.gamma * m, 2) },
          { label: "Vega (€/pt)", value: sg(g.vega * m, 2) }, { label: "Theta (€/jour)", value: sg(g.theta * m, 2) },
        ]);
        const xs = range(s.S0 * 0.6, s.S0 * 1.4, 240);
        const tEval = Math.min(s.t / 365, A.Tmin - 1e-6);
        const val = (x, tt, dv) => legs.reduce((a, l) => a + F.legValue(l, x, tt, r, 0, dv), 0);
        const series = [
          { name: A.sameT ? "À l'échéance" : "À la 1re échéance", x: xs, y: xs.map((x) => m * (A.sameT ? legs.reduce((a, l) => a + F.legPayoff(l, x), 0) - A.premium : val(x, A.Tmin, 0) - A.premium)), width: 2.5 },
          { name: "Aujourd'hui", x: xs, y: xs.map((x) => m * (val(x, 0, 0) - A.premium)), color: "#f47230", width: 1.6 },
          { name: `Dans ${s.t} j${s.dvol ? ", vol " + sg(s.dvol, 0) : ""}`, x: xs, y: xs.map((x) => m * (val(x, Math.max(tEval, 0), s.dvol / 100) - A.premium)), color: "#6a4ce2", dash: true },
        ];
        CH.line(chartBox(out), { title: `P&L de « ${info.name} » (quotité ${m})`, xLabel: "Spot", yLabel: "P&L (€)", series, zeroFill: true, vlines: [{ x: s.S0, label: "spot" }].concat(A.breakevens.map((b) => ({ x: b, color: "#999" }))), tipDigits: 0 });
        CH.line(chartBox(out), { title: "Grecques de la position selon le spot (aujourd'hui)", xLabel: "Spot", yLabel: "valeur", series: [
          { name: "Delta (actions)", x: xs, y: xs.map((x) => m * F.stratGreeks(legs, x, 0, r, 0).delta) },
          { name: "Gamma × 10", x: xs, y: xs.map((x) => 10 * m * F.stratGreeks(legs, x, 0, r, 0).gamma) },
          { name: "Vega (€/pt)", x: xs, y: xs.map((x) => m * F.stratGreeks(legs, x, 0, r, 0).vega) }], vlines: [{ x: s.S0 }], tipDigits: 2 });
      },
    });
    return api;
  };
})(window);
