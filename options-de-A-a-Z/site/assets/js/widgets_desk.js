/* widgets_desk.js — couverture, études de cas, méthodes numériques, exotiques, vol, modèles, book, quiz. */
(function (global) {
  "use strict";
  const W = global.W = global.W || {};
  const { makeWidget, kpis, table, formula, note, chartBox, grid, tex, h, fr, sg, tn, range } = UI;
  const CH = Charts;

  /* ======================= COUVERTURE ======================= */
  W["gamma-theta"] = function (el) {
    makeWidget(el, {
      title: "Gamma contre theta : combien faut-il que ça bouge ?",
      params: [{ k: "vol", label: "Vol implicite payée", min: 5, max: 100, step: 0.5, v: 20, unit: "%" }, { k: "days", label: "Maturité", min: 1, max: 365, step: 1, v: 30, unit: "jours" }, { k: "S", label: "Spot", min: 10, max: 300, step: 1, v: 100 }, { k: "move", label: "Mouvement du jour testé", min: 0, max: 8, step: 0.05, v: 2, unit: "%" }, { k: "side", label: "Position", type: "toggle", options: [["1", "Long option (long gamma)"], ["-1", "Short option (short gamma)"]], v: "1" }],
      render(s, out) {
        const v = s.vol / 100, T = s.days / 365, G = F.greeks(s.S, s.S, T, 0, 0, v, "call"), side = +s.side;
        const dS = s.S * s.move / 100, gam = 0.5 * G.gamma * dS * dS, th = G.theta, net = side * (gam + th);
        formula(out, `\\text{P\\&L}_{jour}\\approx\\tfrac12\\Gamma\\,dS^2+\\Theta=\\tfrac12\\times${tn(G.gamma, 5)}\\times${tn(dS, 2)}^2${th < 0 ? "" : "+"}${tn(th, 4)}=${tn(gam + th, 4)}\\text{ € par option (long)}`);
        kpis(out, [{ label: "Point mort quotidien σ/√365", value: fr(s.vol / Math.sqrt(365), 2) + " %" }, { label: "(base 252 jours ouvrés)", value: fr(s.vol / Math.sqrt(252), 2) + " %" }, { label: "Gain de gamma du jour", value: sg(side * gam, 4) + " €" }, { label: "Theta du jour", value: sg(side * th, 4) + " €" }, { label: "P&L net (par option)", value: sg(net, 4) + " €", tone: net >= 0 ? "good" : "bad" }]);
        const ms = range(0, 6, 120);
        CH.line(chartBox(out), { title: "P&L quotidien d'une option ATM couverte selon l'amplitude du mouvement", xLabel: "Mouvement du jour (%)", yLabel: "P&L (€ par option)", zeroFill: true, series: [{ name: side > 0 ? "Long gamma" : "Short gamma", x: ms, y: ms.map((m) => side * (0.5 * G.gamma * (s.S * m / 100) ** 2 + th)) }], vlines: [{ x: s.vol / Math.sqrt(365), label: "point mort" }], points: [{ x: s.move, y: net }], tipDigits: 4 });
      },
    });
  };
  W["hedge-sim"] = function (el) {
    let seed = 1;
    makeWidget(el, {
      badge: "Simulateur de couverture",
      title: "Delta-hedge Monte-Carlo : la vol réalisée décide du P&L",
      intro: "On achète (ou vend) une option à la vol implicite, on la couvre en delta à intervalles réguliers. Change la vol réalisée et regarde la distribution des P&L.",
      params: [{ k: "side", label: "Position sur l'option", type: "toggle", options: [["1", "Achetée (long gamma)"], ["-1", "Vendue (short gamma)"]], v: "1" }, { k: "type", label: "Type", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: "call" },
        { k: "si", label: "Vol implicite (payée/encaissée)", min: 5, max: 80, step: 0.5, v: 20, unit: "%" }, { k: "sr", label: "Vol réalisée", min: 5, max: 80, step: 0.5, v: 25, unit: "%" },
        { k: "days", label: "Maturité", min: 5, max: 365, step: 1, v: 90, unit: "jours" }, { k: "n", label: "Nombre de re-couvertures", min: 2, max: 365, step: 1, v: 63 }, { k: "K", label: "Strike (spot 100)", min: 70, max: 130, step: 1, v: 100 },
        { k: "tc", label: "Frais", min: 0, max: 50, step: 0.5, v: 0, unit: "bp" }, { k: "sims", label: "Simulations", min: 100, max: 3000, step: 100, v: 1000 }],
      actions: [{ label: "↻ Relancer", fn: (a) => { seed += 1000; a.rerender(); } }],
      render(s, out) {
        const T = s.days / 365, pnls = [];
        for (let i = 0; i < s.sims; i++) pnls.push(F.simulateHedge({ S0: 100, K: s.K, T, r: 0, q: 0, sigI: s.si / 100, sigR: s.sr / 100, n: s.n, pos: +s.side, type: s.type, tcBps: s.tc, seed: seed + i }).pnl);
        const mean = pnls.reduce((a, b) => a + b, 0) / pnls.length, sd = Math.sqrt(pnls.reduce((a, b) => a + (b - mean) ** 2, 0) / (pnls.length - 1));
        const G = F.greeks(100, s.K, T, 0, 0, s.si / 100, s.type);
        const theo = +s.side * G.vega * (s.sr - s.si);
        const errTh = Math.sqrt(Math.PI / 4) * G.vegaRaw * (s.si / 100) / Math.sqrt(s.n);
        kpis(out, [{ label: "P&L moyen simulé (par option)", value: sg(mean, 3) + " €", tone: mean >= 0 ? "good" : "bad" }, { label: "Approximation vega × (σr − σi)", value: sg(theo, 3) + " €" }, { label: "Écart-type simulé", value: fr(sd, 3) }, { label: "Écart-type théorique √(π/4)·𝒱σ/√n", value: fr(errTh, 3) }, { label: "Probabilité de perte", value: fr(100 * pnls.filter((x) => x < 0).length / pnls.length, 1) + " %" }, { label: "Prime de l'option", value: fr(G.price, 3) + " €" }]);
        CH.histogram(chartBox(out), { title: `Distribution du P&L sur ${s.sims} trajectoires`, xLabel: "P&L final par option (€)", series: [{ name: "P&L", values: pnls, color: mean >= 0 ? "#00a07e" : "#e04848" }], bins: 45, vlines: [{ x: 0 }, { x: mean, color: "#14202e" }] });
        formula(out, `d\\text{P\\&L}\\approx\\tfrac12\\Gamma S^2(\\sigma_r^2-\\sigma_i^2)dt\\ \\Rightarrow\\ \\mathbb E[\\text{P\\&L}]\\approx\\mathcal V\\,(\\sigma_r-\\sigma_i)=${tn(G.vega, 4)}\\times(${tn(s.sr, 1)}-${tn(s.si, 1)})=${tn(G.vega * (s.sr - s.si), 3)}`);
      },
    });
  };
  W["hedge-freq"] = function (el) {
    makeWidget(el, {
      title: "Fréquence de couverture : l'erreur ne baisse qu'en 1/√n",
      params: [{ k: "vol", label: "Vol (implicite = réalisée)", min: 5, max: 60, step: 1, v: 20, unit: "%" }, { k: "days", label: "Maturité", min: 10, max: 365, step: 5, v: 90, unit: "jours" }, { k: "tc", label: "Frais", min: 0, max: 20, step: 0.5, v: 0, unit: "bp" }],
      render(s, out) {
        const freqs = [4, 8, 16, 32, 63, 126, 252], T = s.days / 365, stds = [], means = [];
        freqs.forEach((n) => { const p = []; for (let i = 0; i < 400; i++) p.push(F.simulateHedge({ S0: 100, K: 100, T, r: 0, q: 0, sigI: s.vol / 100, sigR: s.vol / 100, n, pos: 1, type: "call", tcBps: s.tc, seed: 99 + i }).pnl); const m = p.reduce((a, b) => a + b) / p.length; means.push(m); stds.push(Math.sqrt(p.reduce((a, b) => a + (b - m) ** 2, 0) / (p.length - 1))); });
        const G = F.greeks(100, 100, T, 0, 0, s.vol / 100, "call");
        CH.line(chartBox(out), { title: "Écart-type du P&L de couverture selon le nombre de re-couvertures", xLabel: "Nombre de re-couvertures", yLabel: "Écart-type (€)", series: [{ name: "Simulé", x: freqs, y: stds }, { name: "Théorie √(π/4)·𝒱σ/√n", x: freqs, y: freqs.map((n) => Math.sqrt(Math.PI / 4) * G.vegaRaw * s.vol / 100 / Math.sqrt(n)), dash: true, color: "#f47230" }], tipDigits: 3 });
        if (s.tc > 0) CH.line(chartBox(out), { title: "Avec des frais : P&L moyen (le coût croît avec la fréquence)", xLabel: "Nombre de re-couvertures", yLabel: "P&L moyen (€)", series: [{ name: "P&L moyen", x: freqs, y: means, color: "#e04848" }], tipDigits: 3 });
      },
    });
  };
  W["hedge-walk"] = function (el) {
    let seed = 11;
    makeWidget(el, {
      badge: "Étude de cas",
      title: "Couverture jour par jour : chaque décision du trader",
      intro: "Le market maker vend (ou achète) l'option et ajuste sa couverture chaque jour. Le tableau montre les actions achetées ou vendues, le gamma et le P&L cumulé. Relance pour une autre trajectoire.",
      params: [{ k: "side", label: "Position sur l'option", type: "toggle", options: [["-1", "Vendeur"], ["1", "Acheteur"]], v: "-1" }, { k: "type", label: "Type", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: "call" }, { k: "N", label: "Nombre d'options", min: 100, max: 100000, step: 100, v: 1000 }, { k: "days", label: "Maturité", min: 5, max: 90, step: 1, v: 30, unit: "jours" }, { k: "si", label: "Vol implicite", min: 5, max: 80, step: 0.5, v: 20, unit: "%" }, { k: "sr", label: "Vol réalisée simulée", min: 5, max: 80, step: 0.5, v: 20, unit: "%" }, { k: "K", label: "Strike (spot 100)", min: 80, max: 120, step: 1, v: 100 }],
      actions: [{ label: "↻ Nouvelle trajectoire", fn: (a) => { seed++; a.rerender(); } }],
      render(s, out) {
        const T = s.days / 365, side = +s.side;
        const res = F.simulateHedge({ S0: 100, K: s.K, T, r: 0, q: 0, sigI: s.si / 100, sigR: s.sr / 100, n: s.days, pos: side, type: s.type, seed });
        const t = res.rows.map((r) => r.day);
        CH.line(chartBox(out), { title: "Spot et delta de l'option", xLabel: "Jour", yLabel: "Spot", series: [{ name: "Spot", x: t, y: res.path }], hlines: [{ y: s.K, label: "strike" }], tipDigits: 2 });
        CH.line(chartBox(out), { title: "Actions détenues pour la couverture", xLabel: "Jour", yLabel: "Actions", series: [{ name: "Actions", x: t, y: res.rows.map((r) => r.shares * s.N), color: "#f47230" }], tipDigits: 0 });
        kpis(out, [{ label: (side > 0 ? "Prime payée" : "Prime encaissée"), value: fr(res.premium * s.N, 0) + " €" }, { label: "P&L final", value: sg(res.pnl * s.N, 0) + " €", tone: res.pnl >= 0 ? "good" : "bad" }, { label: "Vol réalisée sur ce chemin", value: fr(100 * Math.sqrt(res.path.slice(1).reduce((acc, x, i) => acc + Math.log(x / res.path[i]) ** 2, 0) / T), 1) + " %" }]);
        table(out, ["Jour", "Spot", "Delta", "Gamma position", "Achat (+) / vente (−)", "Actions", "P&L cumulé", "Lecture"], res.rows.map((r, i) => {
          const tau = T - r.day / 365, g = tau > 1e-9 ? F.greeks(r.S, s.K, tau, 0, 0, s.si / 100, s.type).gamma * s.N * side : 0;
          const tr = r.trade * s.N; let read = "";
          if (i === 0) read = "Couverture initiale";
          else if (i === res.rows.length - 1) read = "Échéance : " + ((s.type === "call" ? r.S > s.K : r.S < s.K) ? "option exercée" : "option expire sans valeur");
          else if (Math.abs(tr) > 0.12 * s.N) read = (side < 0 ? (tr > 0 ? "achète dans la hausse" : "vend dans la baisse") : (tr > 0 ? "rachète dans la baisse" : "vend dans la hausse")) + " (gros ajustement)";
          else if (Math.abs(g) > 0.12 * s.N && tau < 7 / 365) read = "gamma élevé près du strike";
          return { cells: [r.day, fr(r.S, 2), Number.isFinite(r.delta) ? fr(r.delta, 3) : "—", fr(g, 1), sg(tr, 0), fr(r.shares * s.N, 0), sg(r.pnl * s.N, 0), read], _class: Math.abs(tr) > 0.12 * s.N ? "hl" : "" };
        }), { compact: true });
        note(out, side < 0 ? "Vendeur (short gamma) : il achète quand le spot monte et vend quand il baisse ; chaque aller-retour coûte. Il est payé par le theta. Il gagne si la vol réalisée est inférieure à la vol implicite encaissée." : "Acheteur (long gamma) : il vend dans la hausse et rachète dans la baisse (gamma scalping) ; il paie le theta. Il gagne si la vol réalisée dépasse la vol implicite payée.");
      },
    });
  };
  W["leland"] = function (el) {
    makeWidget(el, {
      title: "Frais de transaction : la vol de Leland",
      params: [{ k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 20, unit: "%" }, { k: "k", label: "Coût aller simple", min: 0, max: 100, step: 1, v: 10, unit: "bp" }, { k: "dt", label: "Re-couverture tous les", min: 1, max: 30, step: 1, v: 1, unit: "jours" }],
      render(s, out) {
        const v = s.vol / 100, k = s.k / 1e4, dt = s.dt / 252, vl = Math.sqrt(v * v * (1 + Math.sqrt(2 / Math.PI) * k / (v * Math.sqrt(dt))));
        formula(out, `\\sigma_L=\\sigma\\sqrt{1+\\sqrt{\\tfrac{2}{\\pi}}\\frac{k}{\\sigma\\sqrt{\\delta t}}}=${tn(v, 2)}\\sqrt{1+${tn(Math.sqrt(2 / Math.PI) * k / (v * Math.sqrt(dt)), 4)}}=\\boxed{${tn(100 * vl, 2)}\\,\\%}`);
        note(out, `Le vendeur d'options doit pricer à ${fr(100 * vl, 2)} % au lieu de ${fr(s.vol, 1)} % pour couvrir ses frais : c'est une des raisons du spread bid/ask en vol.`);
      },
    });
  };

  /* ======================= ÉTUDES DE CAS ======================= */
  W["case-pin"] = function (el) {
    makeWidget(el, {
      badge: "Étude de cas", title: "Pin risk : le spot arrive sur le strike à l'échéance",
      params: [{ k: "N", label: "Calls vendus", min: 100, max: 100000, step: 100, v: 10000 }, { k: "hours", label: "Temps restant", min: 0.25, max: 240, step: 0.25, v: 24, unit: "heures" }, { k: "S", label: "Spot", min: 95, max: 105, step: 0.05, v: 100 }, { k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 20, unit: "%" }],
      presets: [{ label: "J-1", set: { hours: 24 } }, { label: "1 heure avant", set: { hours: 1 } }, { label: "15 minutes avant", set: { hours: 0.25 } }, { label: "Spot 100,10", set: { S: 100.1 } }, { label: "Spot 99,90", set: { S: 99.9 } }],
      render(s, out) {
        const T = s.hours / (24 * 365), G = F.greeks(s.S, 100, T, 0, 0, s.vol / 100, "call");
        const sUp = F.greeks(s.S + 0.5, 100, T, 0, 0, s.vol / 100, "call").delta, sDn = F.greeks(s.S - 0.5, 100, T, 0, 0, s.vol / 100, "call").delta;
        kpis(out, [{ label: "Delta du call", value: fr(G.delta, 3) }, { label: "Actions à détenir (couverture)", value: fr(G.delta * s.N, 0) }, { label: "Gamma position (actions par €)", value: fr(-G.gamma * s.N, 0), tone: "bad" }, { label: "Si le spot monte de 0,50 €", value: "acheter " + fr((sUp - G.delta) * s.N, 0) + " actions" }, { label: "Si le spot baisse de 0,50 €", value: "vendre " + fr((G.delta - sDn) * s.N, 0) + " actions" }, { label: "Valeur résiduelle des calls", value: fr(G.price * s.N, 0) + " €" }]);
        const xs = range(95, 105, 300);
        CH.line(chartBox(out), { title: "Delta du call selon le spot", xLabel: "Spot", yLabel: "Delta", series: [{ name: `${fr(s.hours, 2)} h restantes`, x: xs, y: xs.map((x) => F.greeks(x, 100, T, 0, 0, s.vol / 100, "call").delta) }, { name: "10 jours restants", x: xs, y: xs.map((x) => F.greeks(x, 100, 10 / 365, 0, 0, s.vol / 100, "call").delta), dash: true }], vlines: [{ x: 100, label: "K" }], points: [{ x: s.S, y: G.delta }], tipDigits: 3 });
        note(out, `<b>Ce qui se passe :</b> à ${fr(s.hours, 2)} h de l'échéance, le delta passe de presque 0 à presque 1 sur quelques dizaines de centimes. Ta couverture doit basculer entre 0 et ${fr(s.N, 0)} actions selon la clôture. <b>Risques :</b> allers-retours coûteux, assignation incertaine (exercice ou non à 100,02 ?), gap du week-end sur la position résiduelle. <b>Décision :</b> racheter les calls ou les rouler la veille ; à défaut, acheter un call spread serré (99,5/100,5) pour borner le risque.`);
      },
    });
  };
  W["case-volcrush"] = function (el) {
    makeWidget(el, {
      badge: "Étude de cas", title: "Résultats d'entreprise : le vol crush",
      params: [{ k: "side", label: "Position", type: "toggle", options: [["1", "Achète le straddle"], ["-1", "Vend le straddle"]], v: "1" }, { k: "days", label: "Maturité du straddle", min: 2, max: 30, step: 1, v: 7, unit: "jours" }, { k: "pre", label: "Vol avant l'annonce", min: 10, max: 150, step: 1, v: 60, unit: "%" }, { k: "post", label: "Vol après l'annonce", min: 5, max: 100, step: 1, v: 30, unit: "%" }, { k: "move", label: "Mouvement réel le jour J", min: -20, max: 20, step: 0.5, v: 5, unit: "%" }, { k: "wing", label: "Ailes (iron butterfly), 0 = straddle nu", min: 0, max: 20, step: 1, v: 0, unit: "%" }],
      render(s, out) {
        const T0 = s.days / 365, T1 = (s.days - 1) / 365, side = +s.side, r = 0.03;
        const val = (S, T, v) => F.bs(S, 100, T, r, 0, v, "call") + F.bs(S, 100, T, r, 0, v, "put") - (s.wing ? F.bs(S, 100 + s.wing, T, r, 0, v, "call") + F.bs(S, 100 - s.wing, T, r, 0, v, "put") : 0);
        const pre = val(100, T0, s.pre / 100), post = val(100 * (1 + s.move / 100), T1, s.post / 100), pnl = side * (post - pre);
        const ev2 = (s.pre / 100) ** 2 * s.days - (s.post / 100) ** 2 * (s.days - 1);
        kpis(out, [{ label: s.wing ? "Iron butterfly avant" : "Straddle avant", value: fr(pre, 3) + " €" }, { label: "Move implicite (≈ straddle/spot)", value: fr(F.bs(100, 100, T0, r, 0, s.pre / 100, "call") * 2, 2) + " %" }, { label: "Move du jour J pricé", value: ev2 > 0 ? fr(100 * Math.sqrt(ev2 / 365), 2) + " %" : "—" }, { label: "Valeur après", value: fr(post, 3) + " €" }, { label: "P&L", value: sg(pnl, 3) + " €", tone: pnl >= 0 ? "good" : "bad" }]);
        const ms = range(-20, 20, 160);
        CH.line(chartBox(out), { title: "P&L le lendemain selon le mouvement réel (vol retombée)", xLabel: "Mouvement du jour J (%)", yLabel: "P&L (€)", zeroFill: true, series: [{ name: side > 0 ? "Acheteur" : "Vendeur", x: ms, y: ms.map((m) => side * (val(100 * (1 + m / 100), T1, s.post / 100) - pre)) }, { name: "Sans vol crush (vol inchangée)", x: ms, y: ms.map((m) => side * (val(100 * (1 + m / 100), T1, s.pre / 100) - pre)), dash: true, color: "#999" }], points: [{ x: s.move, y: pnl }], tipDigits: 3 });
        note(out, `La courbe pointillée montre le P&L si la vol ne s'effondrait pas : l'écart entre les deux courbes est le coût du vol crush (${fr(pre - val(100, T1, s.post / 100), 2)} € à mouvement nul). ${side > 0 ? "L'acheteur doit battre le move implicite pour gagner." : "Le vendeur gagne si le move réel reste sous le move implicite ; avec des ailes (iron butterfly) sa perte est bornée."}`);
      },
    });
  };
  function bookEditor(out, pos, api) {
    const wrap = h("div", { class: "tbl-wrap" }); const t = h("table", { class: "w-table legs" });
    t.innerHTML = "<thead><tr><th>Type</th><th>Contrats (+/−)</th><th>Strike</th><th>Maturité (j)</th><th>Vol %</th><th></th></tr></thead>";
    const tb = h("tbody");
    pos.forEach((p, i) => {
      const tr = h("tr"); const c = (x) => { const td = h("td"); td.appendChild(x); return td; };
      const sel = h("select"); [["call", "Call"], ["put", "Put"], ["stock", "Action"]].forEach(([v, n]) => { const o = h("option", { value: v }, n); if (v === p.kind) o.selected = true; sel.appendChild(o); });
      sel.addEventListener("change", () => { p.kind = sel.value; api.rerender(); });
      const num = (val, cb, dis) => { const e = h("input", { type: "number", value: val, step: "any" }); if (dis) e.disabled = true; e.addEventListener("change", () => { cb(+String(e.value).replace(",", ".")); api.rerender(); }); return e; };
      tr.append(c(sel), c(num(p.qty, (v) => (p.qty = v))), c(num(p.K, (v) => (p.K = v), p.kind === "stock")), c(num(Math.round(p.T * 365), (v) => (p.T = v / 365), p.kind === "stock")), c(num(+(100 * p.sigma).toFixed(2), (v) => (p.sigma = v / 100), p.kind === "stock")));
      const del = h("button", { type: "button", class: "icon" }, "✕"); del.addEventListener("click", () => { pos.splice(i, 1); api.rerender(); }); tr.appendChild(c(del));
      tb.appendChild(tr);
    });
    t.appendChild(tb); wrap.appendChild(t); out.appendChild(wrap);
    const add = h("button", { type: "button", class: "primary small" }, "+ Ajouter une position");
    add.addEventListener("click", () => { pos.push({ kind: "put", qty: 10, K: 95, T: 0.25, sigma: 0.22, mult: 100 }); api.rerender(); });
    out.appendChild(add);
  }
  W["book-risk"] = function (el, o = {}) {
    const pos = (o.positions || [{ kind: "put", qty: 10, K: 100, T: 0.25, sigma: 0.21 }, { kind: "put", qty: -20, K: 90, T: 0.25, sigma: 0.26 }]).map((p) => Object.assign({ mult: 100 }, p));
    const api = makeWidget(el, {
      badge: o.badge || "Risk management", title: o.title || "Ton book : grecques, matrice de scénarios, P&L explain",
      intro: "Modifie les positions (quotité 100 par contrat). La matrice revalorise complètement le book pour chaque choc de spot et de vol.",
      params: [{ k: "S", label: "Spot", min: 10, max: 300, step: 0.5, v: 100 }, { k: "r", label: "Taux", min: -2, max: 15, step: 0.05, v: 3, unit: "%" }, { k: "dS", label: "Choc de spot testé", min: -50, max: 50, step: 0.5, v: o.dS ?? -15, unit: "%" }, { k: "dV", label: "Choc de vol testé", min: -20, max: 60, step: 0.5, v: o.dV ?? 15, unit: "pts" }, { k: "dd", label: "Jours écoulés", min: 0, max: 60, step: 1, v: 1, unit: "j" }],
      presets: [{ label: "Krach −15 % / vol +15", set: { dS: -15, dV: 15 } }, { label: "Krach −30 % / vol +25", set: { dS: -30, dV: 25 } }, { label: "Rallye +10 % / vol −5", set: { dS: 10, dV: -5 } }, { label: "Lendemain : +3 % / vol +2", set: { dS: 3, dV: 2, dd: 1 } }],
      render(s, out) {
        bookEditor(out, pos, api);
        const r = s.r / 100, G = F.bookGreeks(pos, s.S, r, 0), V0 = F.bookValue(pos, s.S, r, 0, 0, 0);
        kpis(out, [{ label: "Valeur du book", value: sg(V0, 0) + " €" }, { label: "Delta (actions)", value: sg(G.delta, 1) }, { label: "Cash delta", value: sg(G.delta * s.S, 0) + " €" }, { label: "Gamma 1 % (Δ cash)", value: sg(G.gamma * s.S * s.S / 100, 0) + " €" }, { label: "Vega (€/pt)", value: sg(G.vega, 1) }, { label: "Theta (€/jour)", value: sg(G.theta, 1) }]);
        const dS = s.S * s.dS / 100, dv = s.dV, actual = F.bookValue(pos, s.S + dS, r, 0, dv / 100, s.dd / 365) - V0;
        const parts = { Delta: G.delta * dS, Gamma: 0.5 * G.gamma * dS * dS, Vega: G.vega * dv, Theta: G.theta * s.dd, Vanna: G.vanna * dS * dv, Volga: 0.5 * G.volga * dv * dv };
        const expl = Object.values(parts).reduce((a, b) => a + b, 0);
        CH.bar(chartBox(out), { title: `P&L explain du choc (spot ${sg(s.dS, 1)} %, vol ${sg(s.dV, 1)} pts, ${s.dd} j)`, labels: Object.keys(parts).concat(["Expliqué", "Réel", "Inexpliqué"]), values: Object.values(parts).concat([expl, actual, actual - expl]), signColors: true, valueFmt: (v) => sg(v, 0) });
        const sm = [-40, -30, -20, -10, -5, 0, 5, 10, 20], vm = [-5, 0, 5, 10, 20, 30];
        const z = vm.map((v) => sm.map((d) => F.bookValue(pos, s.S * (1 + d / 100), r, 0, v / 100, s.dd / 365) - V0));
        CH.heatmap(chartBox(out), { title: "Matrice de scénarios (full revaluation, P&L €)", xLabels: sm.map((d) => sg(d, 0) + " %"), yLabels: vm.map((v) => sg(v, 0) + " pts"), z, xName: "spot", yName: "vol", xLabel: "Choc de spot", yLabel: "Choc de vol", fmt: (v) => sg(v, 0) });
        const worst = Math.min(...z.flat());
        note(out, `Pire case de la matrice : <b>${sg(worst, 0)} €</b>. Les grecques locales (calculées au spot actuel) ne voient pas forcément ce risque : regarde comment le delta change de signe quand le spot traverse les strikes vendus.`, worst < -5 * Math.abs(V0) ? "bad" : "");
      },
    });
  };
  W["case-strangle"] = function (el) {
    makeWidget(el, {
      badge: "Étude de cas", title: "Le short strangle testé : le spot monte vers le call vendu",
      params: [{ k: "Kp", label: "Put vendu", min: 70, max: 100, step: 1, v: 95 }, { k: "Kc", label: "Call vendu", min: 100, max: 130, step: 1, v: 105 }, { k: "T", label: "Maturité initiale", min: 30, max: 365, step: 1, v: 90, unit: "jours" }, { k: "v0", label: "Vol initiale", min: 5, max: 80, step: 0.5, v: 20, unit: "%" },
        { k: "S", label: "Spot maintenant", min: 70, max: 140, step: 0.5, v: 105 }, { k: "el", label: "Jours écoulés", min: 0, max: 89, step: 1, v: 30 }, { k: "v1", label: "Vol maintenant", min: 5, max: 100, step: 0.5, v: 22, unit: "%" }, { k: "Kroll", label: "Nouveau strike du call (roll)", min: 100, max: 150, step: 1, v: 112 }, { k: "Text", label: "Maturité du roll « up and out »", min: 30, max: 365, step: 1, v: 150, unit: "jours" }],
      render(s, out) {
        const r = 0.03, T0 = s.T / 365, T1 = Math.max((s.T - s.el) / 365, 1e-6), v0 = s.v0 / 100, v1 = s.v1 / 100;
        const credit = F.bs(100, s.Kp, T0, r, 0, v0, "put") + F.bs(100, s.Kc, T0, r, 0, v0, "call");
        const now = F.bs(s.S, s.Kp, T1, r, 0, v1, "put") + F.bs(s.S, s.Kc, T1, r, 0, v1, "call");
        const dlt = -(F.greeks(s.S, s.Kp, T1, r, 0, v1, "put").delta + F.greeks(s.S, s.Kc, T1, r, 0, v1, "call").delta);
        const pnl = credit - now;
        kpis(out, [{ label: "Crédit initial", value: fr(credit, 3) }, { label: "Valeur actuelle", value: fr(now, 3) }, { label: "P&L", value: sg(pnl, 3), tone: pnl >= 0 ? "good" : "bad" }, { label: "P&L / crédit", value: sg(100 * pnl / credit, 0) + " %" }, { label: "Delta de la position", value: sg(dlt, 3), tone: Math.abs(dlt) > 0.3 ? "bad" : "" }]);
        const cBack = F.bs(s.S, s.Kc, T1, r, 0, v1, "call"), cNew = F.bs(s.S, s.Kroll, T1, r, 0, v1, "call"), cOut = F.bs(s.S, s.Kroll, s.Text / 365, r, 0, v1, "call");
        table(out, ["Action", "Mécanique", "Cash", "Delta après", "Commentaire"], [
          ["Couvrir le delta", `Acheter ${fr(-dlt, 3)} action`, "—", "0", "Garde le theta ; perd si le spot redescend"],
          ["Rouler le call", `Racheter ${s.Kc} (${fr(cBack, 2)}), vendre ${s.Kroll} (${fr(cNew, 2)})`, sg(cNew - cBack, 2), sg(-(F.greeks(s.S, s.Kp, T1, r, 0, v1, "put").delta + F.greeks(s.S, s.Kroll, T1, r, 0, v1, "call").delta), 3), "Recentre le strangle"],
          ["Up and out", `Racheter ${s.Kc}, vendre ${s.Kroll} à ${s.Text} j (${fr(cOut, 2)})`, sg(cOut - cBack, 2), sg(-(F.greeks(s.S, s.Kp, T1, r, 0, v1, "put").delta + F.greeks(s.S, s.Kroll, s.Text / 365, r, 0, v1, "call").delta), 3), "Récupère de la prime, allonge le risque"],
          ["Iron condor", `Acheter le call ${s.Kroll}`, sg(-cNew, 2), sg(dlt + F.greeks(s.S, s.Kroll, T1, r, 0, v1, "call").delta, 3), "Borne le risque à la hausse"],
          ["Couper", "Tout racheter", sg(-now, 2), "0", `Matérialise ${sg(pnl, 2)}`],
        ]);
        const xs = range(70, 140, 200);
        CH.line(chartBox(out), { title: "P&L du strangle selon le spot (aujourd'hui et à l'échéance)", xLabel: "Spot", yLabel: "P&L", zeroFill: true, series: [{ name: "Maintenant", x: xs, y: xs.map((x) => credit - F.bs(x, s.Kp, T1, r, 0, v1, "put") - F.bs(x, s.Kc, T1, r, 0, v1, "call")) }, { name: "À l'échéance", x: xs, y: xs.map((x) => credit - Math.max(s.Kp - x, 0) - Math.max(x - s.Kc, 0)), dash: true, color: "#f47230" }], vlines: [{ x: s.S, label: "spot" }], tipDigits: 3 });
        note(out, `Règle de desk : ajuster quand la perte atteint 1 à 2 fois le crédit, ou quand |delta| dépasse 0,30. Ici : perte ${fr(Math.abs(Math.min(pnl, 0)) / credit, 2)} × le crédit, delta ${fr(Math.abs(dlt), 2)} → ${Math.abs(dlt) > 0.3 || -pnl > credit ? "<b>il faut agir</b> (couvrir le delta ou rouler le call)." : "pas encore d'ajustement obligatoire."} Ne jamais « moyenner » en vendant plus de calls.`);
      },
    });
  };
  W["case-rolls"] = function (el, o = {}) {
    const CASES = {
      cc: { title: "Covered call : l'action dépasse le strike", desc: "Tu détiens l'action, tu as vendu un call 105 à 1 mois." },
      lc: { title: "Long call gagnant : que faire du profit ?", desc: "Tu as acheté un call 100 à 3 mois." },
      pp: { title: "Protective put après une baisse : monétiser l'assurance", desc: "Tu détiens l'action et un put 95 à 3 mois." },
    };
    makeWidget(el, {
      badge: "Étude de cas", title: "Rouler une position : trois situations",
      params: [{ k: "c", label: "Situation", type: "select", options: Object.entries(CASES).map(([k, v]) => [k, v.title]), v: o.c || "cc", wide: true }, { k: "S", label: "Spot maintenant", min: 60, max: 140, step: 0.5, v: o.S ?? 110 }, { k: "el", label: "Jours écoulés", min: 0, max: 85, step: 1, v: o.el ?? 23 }, { k: "vol", label: "Vol maintenant", min: 5, max: 80, step: 0.5, v: o.vol ?? 20, unit: "%" }, { k: "K2", label: "Nouveau strike (roll)", min: 60, max: 150, step: 1, v: o.K2 ?? 115 }],
      presets: [{ label: "Covered call, action à 110", set: { c: "cc", S: 110, el: 23, vol: 20, K2: 115 } }, { label: "Long call, action à 112", set: { c: "lc", S: 112, el: 30, vol: 20, K2: 115 } }, { label: "Protective put, action à 85", set: { c: "pp", S: 85, el: 30, vol: 28, K2: 85 } }],
      render(s, out) {
        const r = 0.03, v = s.vol / 100, C = CASES[s.c];
        note(out, `<b>${C.title}</b> — ${C.desc}`);
        if (s.c === "cc") {
          const T = Math.max(30 - s.el, 0.5) / 365, prem = F.bs(100, 105, 30 / 365, r, 0, 0.2, "call"), bb = F.bs(s.S, 105, T, r, 0, v, "call");
          const out1 = F.bs(s.S, s.K2, T + 30 / 365, r, 0, v, "call"), same = F.bs(s.S, Math.max(s.S, 105), T + 60 / 365, r, 0, v, "call");
          kpis(out, [{ label: "Prime encaissée au départ", value: fr(prem, 2) }, { label: "Coût de rachat du call 105", value: fr(bb, 2) }, { label: "Gain si assigné à 105", value: fr(5 + prem, 2) }]);
          table(out, ["Choix", "Cash", "Nouveau plafond", "Lecture"], [["Laisser assigner", "0", "105", `Gain total ${fr(5 + prem, 2)} € par action`], [`Roll up and out vers ${s.K2} (+30 j)`, sg(out1 - bb, 2), String(s.K2), `Tu « rachètes » ${s.K2 - 105} € de hausse potentielle`], [`Roll out à ${fr(Math.max(s.S, 105), 0)} (+60 j)`, sg(same - bb, 2), fr(Math.max(s.S, 105), 0), "Garde l'action, nouveau plafond"]]);
          note(out, "Piège : une option américaine ITM juste avant un dividende sera souvent exercée la veille du détachement si sa valeur temps est inférieure au dividende.");
        } else if (s.c === "lc") {
          const T = Math.max(90 - s.el, 1) / 365, c0 = F.bs(100, 100, 0.25, r, 0, 0.2, "call"), c1 = F.bs(s.S, 100, T, r, 0, v, "call"), g = F.greeks(s.S, 100, T, r, 0, v, "call");
          const sellUp = F.bs(s.S, s.K2, T, r, 0, v, "call"), newAtm = F.bs(s.S, Math.round(s.S), T, r, 0, v, "call"), put = F.bs(s.S, s.K2 - 5, T, r, 0, v, "put");
          kpis(out, [{ label: "Payé", value: fr(c0, 2) }, { label: "Valeur actuelle", value: fr(c1, 2) }, { label: "Gain latent", value: sg(c1 - c0, 2) + " (" + sg(100 * (c1 - c0) / c0, 0) + " %)", tone: c1 > c0 ? "good" : "bad" }, { label: "Delta (≈ action ?)", value: fr(g.delta, 3) }]);
          table(out, ["Choix", "Cash", "Effet"], [["Vendre le call", sg(c1, 2), `Encaisse ${sg(c1 - c0, 2)} de gain`], [`Call spread : vendre le call ${s.K2}`, sg(sellUp, 2), "Verrouille une partie du gain, réduit theta et vega, gain plafonné"], [`Roll up : vendre le 100, acheter le ${Math.round(s.S)}`, sg(c1 - newAtm, 2), "Encaisse l'essentiel, recharge la convexité ATM"], [`Acheter un put ${s.K2 - 5}`, sg(-put, 2), "Protège le gain (collar synthétique)"]]);
        } else {
          const T = Math.max(90 - s.el, 1) / 365, p0 = F.bs(100, 95, 0.25, r, 0, 0.2, "put"), p1 = F.bs(s.S, 95, T, r, 0, v, "put"), pn = F.bs(s.S, s.K2, T, r, 0, v, "put");
          kpis(out, [{ label: "Put payé", value: fr(p0, 2) }, { label: "Put 95 aujourd'hui", value: fr(p1, 2), tone: "good" }, { label: "Delta du put", value: fr(F.greeks(s.S, 95, T, r, 0, v, "put").delta, 3) }, { label: `Put ${s.K2} (roll down)`, value: fr(pn, 2) }]);
          table(out, ["Choix", "Cash", "Effet"], [["Garder", "0", "Protégé sous 95, pas de profit sur le put si rebond"], [`Roll down : vendre le 95, acheter le ${s.K2}`, sg(p1 - pn, 2), "Monétise l'assurance, garde une protection proche du spot"], ["Tout vendre", sg(p1 + s.S, 2), "Sortie complète"]]);
          note(out, "Après le choc, la vol implicite est haute : tu revends cher la vol du put ITM et le nouveau put ATM a plus de gamma pour la suite.");
        }
      },
    });
  };
  W["straddle-shock"] = function (el, o = {}) {
    makeWidget(el, {
      badge: "Étude de cas", title: o.title || "Choc sur un straddle : vol, spot, gap",
      params: [{ k: "side", label: "Position", type: "toggle", options: [["1", "Long straddle"], ["-1", "Short straddle"]], v: o.side || "1" }, { k: "days", label: "Maturité", min: 5, max: 365, step: 1, v: o.days || 90, unit: "jours" }, { k: "v0", label: "Vol initiale", min: 5, max: 80, step: 0.5, v: 20, unit: "%" }, { k: "dS", label: "Mouvement du spot", min: -30, max: 30, step: 0.5, v: o.dS ?? 0, unit: "%" }, { k: "dV", label: "Choc de vol", min: -15, max: 50, step: 0.5, v: o.dV ?? 10, unit: "pts" }, { k: "dd", label: "Jours écoulés", min: 0, max: 30, step: 1, v: 1 }],
      presets: [{ label: "Choc de vol pur (+10 pts)", set: { dS: 0, dV: 10, dd: 1 } }, { label: "Gap −10 %, vol +15", set: { side: "-1", days: 30, dS: -10, dV: 15, dd: 1 } }, { label: "Marché qui s'endort", set: { dS: 0, dV: -5, dd: 10 } }],
      render(s, out) {
        const r = 0.03, side = +s.side, T0 = s.days / 365, T1 = Math.max((s.days - s.dd) / 365, 1e-6), v0 = s.v0 / 100, v1 = Math.max(v0 + s.dV / 100, 0.01), S1 = 100 * (1 + s.dS / 100);
        const st = (S, T, v) => F.bs(S, 100, T, r, 0, v, "call") + F.bs(S, 100, T, r, 0, v, "put");
        const g = F.greeks(100, 100, T0, r, 0, v0, "call"), gp = F.greeks(100, 100, T0, r, 0, v0, "put");
        const p0 = st(100, T0, v0), p1 = st(S1, T1, v1), pnl = side * (p1 - p0), dS = S1 - 100;
        const parts = { Delta: side * (g.delta + gp.delta) * dS, Gamma: side * g.gamma * dS * dS, Vega: side * 2 * g.vega * s.dV, Theta: side * (g.theta + gp.theta) * s.dd };
        kpis(out, [{ label: "Straddle avant", value: fr(p0, 3) }, { label: "Straddle après", value: fr(p1, 3) }, { label: "P&L", value: sg(pnl, 3), tone: pnl >= 0 ? "good" : "bad" }, { label: "P&L / prime", value: sg(100 * pnl / p0, 0) + " %" }]);
        const ex = Object.values(parts).reduce((a, b) => a + b, 0);
        CH.bar(chartBox(out), { title: "D'où vient le P&L ?", labels: Object.keys(parts).concat(["Inexpliqué"]), values: Object.values(parts).concat([pnl - ex]), signColors: true, valueFmt: (v) => sg(v, 2) });
        note(out, side < 0 && Math.abs(s.dS) >= 5 ? "Le delta-hedge n'a pas protégé du gap : on ne couvre pas un saut. Les vendeurs de vol se protègent avec des ailes (iron butterfly) ou des limites de gamma avant les annonces." : side > 0 && s.dV > 0 ? "Le scénario rêvé de l'acheteur de vol : on peut revendre une partie du vega (vendre une échéance plus longue) et garder le gamma court terme." : "Compare la contribution du gamma (mouvement) à celle du theta (temps) et du vega (vol).");
      },
    });
  };
  W["case-autocall"] = function (el) {
    makeWidget(el, {
      badge: "Étude de cas", title: "La barrière d'un autocall approche : le delta du put down-and-in",
      params: [{ k: "H", label: "Barrière", min: 40, max: 90, step: 1, v: 60, unit: "%" }, { k: "K", label: "Strike du put", min: 80, max: 120, step: 1, v: 100, unit: "%" }, { k: "T", label: "Maturité restante", min: 0.1, max: 5, step: 0.1, v: 1, unit: "an" }, { k: "vol", label: "Vol", min: 5, max: 60, step: 1, v: 25, unit: "%" }, { k: "S", label: "Spot", min: 40, max: 120, step: 0.5, v: 70, unit: "%" }, { k: "N", label: "Nominal (M€)", min: 1, max: 5000, step: 1, v: 1000 }],
      render(s, out) {
        const r = 0.03, f = (x) => F.barrier(x, s.K, s.H, s.T, r, 0, s.vol / 100, "put", "down-and-in");
        const dl = (x) => (f(x + 0.01) - f(Math.max(x - 0.01, s.H + 0.001))) / (x + 0.01 - Math.max(x - 0.01, s.H + 0.001));
        const xs = range(s.H + 0.2, 120, 200);
        CH.line(chartBox(out), { title: "Delta selon le spot (en % du niveau initial)", xLabel: "Spot (%)", yLabel: "Delta", series: [{ name: "Put down-and-in", x: xs, y: xs.map(dl), color: "#e04848" }, { name: "Put vanille", x: xs, y: xs.map((x) => F.greeks(x, s.K, s.T, r, 0, s.vol / 100, "put").delta) }], vlines: [{ x: s.H, label: "barrière" }, { x: s.S, label: "spot" }], tipDigits: 3 });
        const dNow = s.S > s.H ? dl(s.S) : F.greeks(s.S, s.K, s.T, r, 0, s.vol / 100, "put").delta, dAfter = F.greeks(s.H, s.K, s.T, r, 0, s.vol / 100, "put").delta, dBefore = dl(s.H + 0.3);
        kpis(out, [{ label: "Prix du DIP", value: fr(s.S > s.H ? f(s.S) : F.bs(s.S, s.K, s.T, r, 0, s.vol / 100, "put"), 2) + " %" }, { label: "Delta actuel", value: fr(dNow, 3) }, { label: "Delta juste au-dessus de la barrière", value: fr(dBefore, 3), tone: "bad" }, { label: "Delta une fois activé", value: fr(dAfter, 3) }, { label: "Actions à vendre au franchissement", value: fr((dAfter - dBefore) * s.N * 1e6 / s.H, 0) + " (≈ " + fr((dAfter - dBefore) * s.N, 0) + " M€)" }]);
        note(out, "La banque est long du put down-and-in (le client d'autocall le lui a vendu) et le couvre en achetant des actions. Juste au-dessus de la barrière, |delta| dépasse 1 ; au franchissement il retombe brutalement : la banque doit vendre d'un coup, ce qui accentue la baisse. Parades : décaler la barrière de couverture (barrier shift), limiter la concentration, acheter des puts OTM.");
      },
    });
  };

  /* ======================= MÉTHODES NUMÉRIQUES ======================= */
  W["mc-lab"] = function (el) {
    let seed = 3;
    makeWidget(el, {
      title: "Monte-Carlo : estimation, intervalle de confiance et convergence",
      params: [{ k: "type", label: "Type", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: "call" }, { k: "M", label: "Trajectoires", min: 100, max: 200000, step: 100, v: 10000 }, { k: "K", label: "Strike", min: 50, max: 150, step: 1, v: 100 }, { k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 20, unit: "%" }],
      actions: [{ label: "↻ Nouvelle graine", fn: (a) => { seed++; a.rerender(); } }],
      render(s, out) {
        const bs = F.bs(100, s.K, 1, 0.05, 0, s.vol / 100, s.type), mc = F.mcEuropean(100, s.K, 1, 0.05, 0, s.vol / 100, s.M, s.type, seed);
        kpis(out, [{ label: "Prix MC", value: fr(mc.price, 4) }, { label: "IC 95 %", value: `[${fr(mc.price - 1.96 * mc.se, 3)} ; ${fr(mc.price + 1.96 * mc.se, 3)}]` }, { label: "Black-Scholes", value: fr(bs, 4) }, { label: "Erreur standard", value: fr(mc.se, 4) }]);
        const Ms = [200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000];
        const est = Ms.map((m) => F.mcEuropean(100, s.K, 1, 0.05, 0, s.vol / 100, m, s.type, seed));
        CH.line(chartBox(out), { title: "Estimation ± 1,96 erreur standard selon M", xLabel: "log10(M)", yLabel: "Prix", series: [{ name: "MC", x: Ms.map(Math.log10), y: est.map((e) => e.price) }, { name: "borne haute", x: Ms.map(Math.log10), y: est.map((e) => e.price + 1.96 * e.se), dash: true, color: "#999" }, { name: "borne basse", x: Ms.map(Math.log10), y: est.map((e) => e.price - 1.96 * e.se), dash: true, color: "#999" }, { name: "Black-Scholes", x: Ms.map(Math.log10), y: Ms.map(() => bs), color: "#f47230" }], tipDigits: 4 });
        formula(out, `\\hat V=e^{-rT}\\frac1M\\sum\\text{payoff}^{(j)},\\quad \\text{ES}=\\frac{\\hat\\sigma}{\\sqrt M}=${tn(mc.se, 4)}\\ \\Rightarrow\\ \\times 100\\text{ trajectoires}\\to \\text{ES}/10`);
      },
    });
  };
  W["asian-cv"] = function (el) {
    makeWidget(el, {
      title: "Asiatique arithmétique : la variable de contrôle divise l'erreur",
      params: [{ k: "n", label: "Nombre de fixings", min: 2, max: 252, step: 1, v: 12 }, { k: "M", label: "Trajectoires", min: 1000, max: 60000, step: 1000, v: 20000 }, { k: "vol", label: "Vol", min: 5, max: 60, step: 1, v: 20, unit: "%" }],
      render(s, out) {
        const a = F.asianMC(100, 100, 1, 0.05, 0, s.vol / 100, s.n, s.M, 2);
        kpis(out, [{ label: "MC simple", value: fr(a.plain, 4) + " ± " + fr(1.96 * a.plainSE, 4) }, { label: "Avec contrôle géométrique", value: fr(a.cv, 4) + " ± " + fr(1.96 * a.cvSE, 4), tone: "good" }, { label: "Réduction de l'erreur", value: "× " + fr(a.plainSE / a.cvSE, 0) }, { label: "Asiatique géométrique (formule)", value: fr(a.geometric, 4) }, { label: "Call vanille", value: fr(F.bs(100, 100, 1, 0.05, 0, s.vol / 100, "call"), 4) }]);
      },
    });
  };

  /* ======================= EXOTIQUES ======================= */
  W["barrier-lab"] = function (el) {
    makeWidget(el, {
      title: "Laboratoire des barrières (8 types)",
      params: [{ k: "type", label: "Option", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: "call" }, { k: "kind", label: "Barrière", type: "select", options: [["down-and-out", "Down-and-out"], ["down-and-in", "Down-and-in"], ["up-and-out", "Up-and-out"], ["up-and-in", "Up-and-in"]], v: "up-and-out" }, { k: "K", label: "Strike", min: 50, max: 150, step: 1, v: 100 }, { k: "H", label: "Barrière", min: 50, max: 170, step: 1, v: 130 }, { k: "T", label: "Maturité", min: 0.05, max: 3, step: 0.05, v: 1, unit: "an" }, { k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 25, unit: "%" }, { k: "S", label: "Spot", min: 50, max: 170, step: 0.5, v: 100 }],
      render(s, out) {
        const r = 0.03, v = s.vol / 100, down = s.kind.startsWith("down");
        const p = F.barrier(s.S, s.K, s.H, s.T, r, 0, v, s.type, s.kind), van = F.bs(s.S, s.K, s.T, r, 0, v, s.type);
        const other = s.kind.endsWith("in") ? s.kind.replace("in", "out") : s.kind.replace("out", "in");
        const po = F.barrier(s.S, s.K, s.H, s.T, r, 0, v, s.type, other);
        const d = (F.barrier(s.S + 0.05, s.K, s.H, s.T, r, 0, v, s.type, s.kind) - F.barrier(s.S - 0.05, s.K, s.H, s.T, r, 0, v, s.type, s.kind)) / 0.1;
        kpis(out, [{ label: "Prix barrière", value: fr(p, 4) }, { label: "Vanille", value: fr(van, 4) }, { label: "Barrière opposée (" + other + ")", value: fr(po, 4) }, { label: "in + out = vanille ?", value: fr(p + po, 4) + " ✓" }, { label: "Delta", value: fr(d, 3), tone: d < 0 && s.type === "call" ? "bad" : "" }, { label: "Remise vs vanille", value: fr(100 * (1 - p / van), 1) + " %" }]);
        const lo = down ? s.H + 0.01 : 40, hi = down ? 180 : s.H - 0.01;
        const xs = range(Math.min(lo, hi - 1), Math.max(hi, lo + 1), 220);
        CH.line(chartBox(out), { title: "Prix selon le spot", xLabel: "Spot", yLabel: "Prix", series: [{ name: s.kind, x: xs, y: xs.map((x) => F.barrier(x, s.K, s.H, s.T, r, 0, v, s.type, s.kind)), color: "#e04848" }, { name: "Vanille", x: xs, y: xs.map((x) => F.bs(x, s.K, s.T, r, 0, v, s.type)) }], vlines: [{ x: s.H, label: "barrière" }, { x: s.K, label: "K" }], tipDigits: 3 });
      },
    });
  };
  W["digital-skew"] = function (el) {
    makeWidget(el, {
      title: "Digitale : prix, delta explosif et effet du skew",
      params: [{ k: "days", label: "Jours restants", min: 1, max: 365, step: 1, v: 365 }, { k: "skew", label: "Skew (pts de vol par unité de log-strike)", min: -40, max: 20, step: 1, v: -15 }, { k: "vol", label: "Vol ATM", min: 5, max: 60, step: 1, v: 25, unit: "%" }, { k: "pay", label: "Montant payé", min: 1, max: 1000, step: 1, v: 100 }],
      render(s, out) {
        const T = s.days / 365, r = 0.03, sk = (K) => Math.max(s.vol / 100 + s.skew / 100 * Math.log(K / 100), 0.01);
        const flat = s.pay * F.digitalCash(100, 100, T, r, 0, s.vol / 100, "call");
        const eps = 0.5, rep = s.pay * (F.bs(100, 100 - eps, T, r, 0, sk(100 - eps), "call") - F.bs(100, 100 + eps, T, r, 0, sk(100 + eps), "call")) / (2 * eps);
        kpis(out, [{ label: "Digitale sans smile", value: fr(flat, 3) }, { label: "Avec skew (call spread)", value: fr(rep, 3), tone: rep > flat ? "bad" : "good" }, { label: "Écart", value: sg(100 * (rep / flat - 1), 1) + " %" }, { label: "Probabilité RN d'exercice", value: fr(100 * F.N(F.d1d2(100, 100, T, r, 0, s.vol / 100)[1]), 1) + " %" }]);
        const xs = range(85, 115, 240);
        CH.line(chartBox(out), { title: "Prix de la digitale selon le spot", xLabel: "Spot", yLabel: "Prix", series: [{ name: `${s.days} j`, x: xs, y: xs.map((x) => s.pay * F.digitalCash(x, 100, T, r, 0, s.vol / 100, "call")) }, { name: "1 jour", x: xs, y: xs.map((x) => s.pay * F.digitalCash(x, 100, 1 / 365, r, 0, s.vol / 100, "call")), dash: true }], vlines: [{ x: 100, label: "K" }], tipDigits: 2 });
        formula(out, `\\text{Digitale}\\approx Qe^{-rT}N(d_2)-Q\\,\\mathcal V(K)\\frac{\\partial\\sigma}{\\partial K}`);
      },
    });
  };
  W["correlation-lab"] = function (el) {
    makeWidget(el, {
      title: "Corrélation : put worst-of et call sur panier",
      params: [{ k: "n", label: "Nombre d'actifs", min: 2, max: 6, step: 1, v: 3 }, { k: "rho", label: "Corrélation", min: -0.2, max: 0.99, step: 0.01, v: 0.5 }, { k: "vol", label: "Vol de chaque actif", min: 5, max: 60, step: 1, v: 25, unit: "%" }, { k: "T", label: "Maturité", min: 0.25, max: 5, step: 0.25, v: 1, unit: "an" }, { k: "K", label: "Strike", min: 70, max: 130, step: 1, v: 100, unit: "%" }],
      render(s, out) {
        const r = 0.03, df = Math.exp(-r * s.T), M = 15000;
        const calc = (rho, MM) => { const sims = F.multiAssetTerminal(s.n, s.T, r, s.vol / 100, rho, MM, 5); let wo = 0, bk = 0, bo = 0; for (const p of sims) { const mn = Math.min(...p), mx = Math.max(...p), avg = p.reduce((a, b) => a + b, 0) / p.length; wo += Math.max(s.K / 100 - mn, 0); bk += Math.max(avg - s.K / 100, 0); bo += Math.max(mx - s.K / 100, 0); } return { wo: 100 * df * wo / MM, bk: 100 * df * bk / MM, bo: 100 * df * bo / MM }; };
        const c = calc(Math.max(s.rho, -1 / (s.n - 1) + 0.01), M);
        kpis(out, [{ label: "Put worst-of", value: fr(c.wo, 2) + " %" }, { label: "Call panier", value: fr(c.bk, 2) + " %" }, { label: "Call best-of", value: fr(c.bo, 2) + " %" }, { label: "Put vanille (1 actif)", value: fr(F.bs(100, s.K, s.T, r, 0, s.vol / 100, "put"), 2) + " %" }]);
        const rhos = [0, 0.2, 0.4, 0.6, 0.8, 0.95].filter((x) => x > -1 / (s.n - 1));
        const cs = rhos.map((x) => calc(x, 6000));
        CH.line(chartBox(out), { title: "Prix selon la corrélation (% du nominal)", xLabel: "Corrélation", yLabel: "Prix (%)", series: [{ name: "Put worst-of", x: rhos, y: cs.map((x) => x.wo), color: "#e04848" }, { name: "Call panier", x: rhos, y: cs.map((x) => x.bk) }, { name: "Call best-of", x: rhos, y: cs.map((x) => x.bo), color: "#00a07e" }], vlines: [{ x: s.rho, label: "toi" }], tipDigits: 2 });
        note(out, "Panier : corrélation ↑ ⇒ moins de diversification ⇒ plus de vol ⇒ call plus cher (acheteur long corrélation). Worst-of : corrélation ↓ ⇒ le pire actif est pire ⇒ put plus cher (la banque qui l'achète au client d'autocall est short corrélation).");
      },
    });
  };
  W["autocall-lab"] = function (el) {
    let seed = 3;
    makeWidget(el, {
      badge: "Produit structuré", title: "Simulateur d'autocall (Athéna / Phoenix)",
      params: [{ k: "kind", label: "Type", type: "toggle", options: [["athena", "Athéna"], ["phoenix", "Phoenix (mémoire)"]], v: "athena" }, { k: "T", label: "Maturité", min: 1, max: 10, step: 1, v: 5, unit: "ans" }, { k: "cpn", label: "Coupon annuel", min: 0, max: 20, step: 0.25, v: 8, unit: "%" }, { k: "ac", label: "Niveau de rappel", min: 70, max: 120, step: 1, v: 100, unit: "%" }, { k: "cb", label: "Barrière de coupon (Phoenix)", min: 40, max: 100, step: 1, v: 70, unit: "%" }, { k: "pdi", label: "Barrière de protection", min: 30, max: 100, step: 1, v: 60, unit: "%" }, { k: "vol", label: "Vol", min: 5, max: 60, step: 0.5, v: 25, unit: "%" }, { k: "r", label: "Taux", min: -1, max: 8, step: 0.1, v: 3, unit: "%" }, { k: "q", label: "Dividende", min: 0, max: 8, step: 0.1, v: 2, unit: "%" }],
      actions: [{ label: "↻ Relancer la simulation", fn: (a) => { seed++; a.rerender(); } }],
      render(s, out) {
        const res = F.autocallMC({ T: s.T, r: s.r / 100, q: s.q / 100, sigma: s.vol / 100, coupon: s.cpn / 100, cpnBarrier: s.kind === "phoenix" ? s.cb / 100 : null, acLevel: s.ac / 100, pdi: s.pdi / 100, M: 30000, seed, memory: true });
        kpis(out, [{ label: "Valeur théorique (pour 100)", value: fr(res.price, 2), tone: res.price < 100 ? "" : "good" }, { label: "Marge implicite émetteur", value: fr(100 - res.price, 2) }, { label: "Durée de vie moyenne", value: fr(res.life, 2) + " ans" }, { label: "Probabilité de perte en capital", value: fr(100 * res.lossProb, 1) + " %", tone: "bad" }]);
        CH.bar(chartBox(out), { title: "Probabilité de rappel à chaque date (%)", labels: res.callProb.map((_, i) => "an " + (i + 1)), values: res.callProb.map((x) => 100 * x), valueFmt: (v) => fr(v, 1) + " %" });
        note(out, "Le client est short d'un put down-and-in (krach), short vol, short dividendes (plus de dividende = forward plus bas = moins de rappels) et, sur un worst-of, long corrélation. Teste : monte la vol ou le dividende et regarde la valeur baisser.");
      },
    });
  };
  W["quanto-margrabe"] = function (el) {
    makeWidget(el, {
      title: "Quanto et option d'échange (Margrabe)",
      params: [{ k: "rho", label: "Corrélation action/change (quanto)", min: -0.9, max: 0.9, step: 0.05, v: -0.3 }, { k: "sx", label: "Vol du change", min: 1, max: 30, step: 0.5, v: 10, unit: "%" }, { k: "ss", label: "Vol de l'action", min: 5, max: 60, step: 0.5, v: 25, unit: "%" }, { k: "rho2", label: "Corrélation entre les 2 actions (Margrabe)", min: -0.9, max: 0.99, step: 0.01, v: 0.5 }, { k: "s2", label: "Vol de l'action 2", min: 5, max: 60, step: 0.5, v: 30, unit: "%" }],
      render(s, out) {
        const qa = F.quanto(100, 100, 1, 0.03, 0.04, s.ss / 100, s.sx / 100, s.rho, 0), mg = F.margrabe(100, 100, 1, s.ss / 100, s.s2 / 100, s.rho2);
        kpis(out, [{ label: "Call quanto", value: fr(qa.price, 3) }, { label: "Forward quanto", value: fr(qa.forward, 3) }, { label: "Call non quanto (même devise)", value: fr(F.bs(100, 100, 1, 0.04, 0, s.ss / 100, "call") * Math.exp(-0.03) / Math.exp(-0.04), 3) }, { label: "Option d'échange", value: fr(mg.price, 3) }, { label: "Vol du ratio", value: fr(100 * mg.vol, 2) + " %" }]);
        formula(out, `q_{eff}=q+\\rho\\sigma_S\\sigma_{FX}=${tn(s.rho * s.ss / 100 * s.sx / 100, 4)}\\qquad \\sigma_{ratio}=\\sqrt{\\sigma_1^2+\\sigma_2^2-2\\rho\\sigma_1\\sigma_2}=${tn(mg.vol, 4)}`);
      },
    });
  };

  /* ======================= VOL COMME ACTIF ======================= */
  W["varswap-lab"] = function (el) {
    makeWidget(el, {
      title: "Variance swap : strike par réplication et payoff convexe",
      params: [{ k: "atm", label: "Vol ATM", min: 5, max: 80, step: 0.5, v: 25, unit: "%" }, { k: "skew", label: "Skew (pts par unité de log-strike)", min: -40, max: 10, step: 1, v: -15 }, { k: "curv", label: "Courbure", min: 0, max: 60, step: 1, v: 0 }, { k: "T", label: "Maturité", min: 0.08, max: 3, step: 0.04, v: 1, unit: "an" }, { k: "Kv", label: "Strike du var swap (en vol)", min: 5, max: 80, step: 0.5, v: 20 }, { k: "vr", label: "Vol réalisée", min: 1, max: 100, step: 0.5, v: 25 }, { k: "nv", label: "Nominal vega", min: 10000, max: 1000000, step: 10000, v: 100000, unit: "€" }],
      render(s, out) {
        const fn = (K) => Math.max(s.atm / 100 + s.skew / 100 * Math.log(K / 100) + s.curv / 100 * Math.log(K / 100) ** 2, 0.01);
        const kv = F.varSwapStrike(100, s.T, 0.03, 0, fn);
        const nvar = s.nv / (2 * s.Kv), pay = nvar * (s.vr * s.vr - s.Kv * s.Kv), lin = s.nv * (s.vr - s.Kv);
        kpis(out, [{ label: "Strike var swap juste", value: fr(100 * kv, 2) + " %", tone: "good" }, { label: "Écart avec la vol ATM", value: sg(100 * kv - s.atm, 2) + " pts" }, { label: "N variance = N vega / 2K", value: fr(nvar, 0) + " € / pt²" }, { label: "Payoff var swap", value: sg(pay, 0) + " €", tone: pay >= 0 ? "good" : "bad" }, { label: "Approximation linéaire N vega × Δσ", value: sg(lin, 0) + " €" }]);
        const vs = range(1, 60, 120);
        CH.line(chartBox(out), { title: "Payoff selon la vol réalisée : la variance est convexe", xLabel: "Vol réalisée", yLabel: "Payoff (€)", zeroFill: true, series: [{ name: "Var swap", x: vs, y: vs.map((v) => nvar * (v * v - s.Kv * s.Kv)) }, { name: "Vol swap (linéaire)", x: vs, y: vs.map((v) => s.nv * (v - s.Kv)), dash: true, color: "#f47230" }], vlines: [{ x: s.Kv, label: "strike" }], tipDigits: 0 });
        formula(out, `K_{var}=\\frac{2e^{rT}}{T}\\left[\\int_0^F\\frac{P(K)}{K^2}dK+\\int_F^\\infty\\frac{C(K)}{K^2}dK\\right]=(${tn(100 * kv, 2)}\\,\\%)^2`);
      },
    });
  };
  W["implied-corr"] = function (el) {
    makeWidget(el, {
      title: "Corrélation implicite et trade de dispersion",
      params: [{ k: "n", label: "Nombre d'actions (équipondérées)", min: 2, max: 50, step: 1, v: 20 }, { k: "vs", label: "Vol implicite des actions", min: 5, max: 80, step: 0.5, v: 30, unit: "%" }, { k: "vi", label: "Vol implicite de l'indice", min: 3, max: 60, step: 0.5, v: 20, unit: "%" }, { k: "rr", label: "Corrélation réalisée anticipée", min: 0, max: 1, step: 0.01, v: 0.35 }],
      render(s, out) {
        const w = 1 / s.n, si = s.vs / 100, sI = s.vi / 100;
        const sumw2 = s.n * w * w * si * si, sumws = (s.n * w * si) ** 2;
        const rho = (sI * sI - sumw2) / (sumws - sumw2);
        const realIdx = Math.sqrt(sumw2 + s.rr * (sumws - sumw2));
        kpis(out, [{ label: "Corrélation implicite", value: fr(rho, 3), tone: rho > 1 || rho < 0 ? "bad" : "" }, { label: "Vol indice si corrélation = " + fr(s.rr, 2), value: fr(100 * realIdx, 2) + " %" }, { label: "Dispersion (short indice / long actions)", value: s.rr < rho ? "favorable" : "défavorable", tone: s.rr < rho ? "good" : "bad" }]);
        formula(out, `\\bar\\rho_{impl}=\\frac{\\sigma_I^2-\\sum w_i^2\\sigma_i^2}{(\\sum w_i\\sigma_i)^2-\\sum w_i^2\\sigma_i^2}=\\frac{${tn(sI * sI, 4)}-${tn(sumw2, 4)}}{${tn(sumws, 4)}-${tn(sumw2, 4)}}=${tn(rho, 3)}`);
      },
    });
  };

  /* ======================= MODÈLES ======================= */
  W["models-smile"] = function (el, o = {}) {
    makeWidget(el, {
      title: "Quel smile produit chaque modèle ?",
      params: [{ k: "m", label: "Modèle", type: "toggle", options: [["heston", "Heston"], ["merton", "Merton (sauts)"], ["sabr", "SABR"]], v: o.m || "heston" }, { k: "T", label: "Maturité", min: 0.08, max: 3, step: 0.04, v: 1, unit: "an" },
        { k: "v0", label: "Heston : vol initiale √v₀", min: 5, max: 60, step: 0.5, v: 20, unit: "%" }, { k: "kappa", label: "Heston : κ (retour à la moyenne)", min: 0.1, max: 8, step: 0.1, v: 2 }, { k: "th", label: "Heston : vol long terme √θ", min: 5, max: 60, step: 0.5, v: 20, unit: "%" }, { k: "xi", label: "Heston/SABR : vol de vol", min: 0.05, max: 1.5, step: 0.05, v: 0.5 }, { k: "rho", label: "Heston/SABR : corrélation ρ", min: -0.95, max: 0.95, step: 0.05, v: -0.7 },
        { k: "lam", label: "Merton : sauts par an", min: 0, max: 5, step: 0.1, v: 1 }, { k: "mj", label: "Merton : saut moyen", min: -40, max: 20, step: 1, v: -10, unit: "%" }, { k: "sj", label: "Merton : dispersion du saut", min: 1, max: 40, step: 1, v: 10, unit: "%" }, { k: "beta", label: "SABR : β", min: 0, max: 1, step: 0.05, v: 0.5 }],
      render(s, out) {
        const Ks = [70, 80, 90, 95, 100, 105, 110, 120, 130], r = 0.03;
        let ivs;
        if (s.m === "heston") ivs = Ks.map((K) => F.impliedVol(F.heston(100, K, s.T, r, 0, (s.v0 / 100) ** 2, s.kappa, (s.th / 100) ** 2, s.xi, s.rho, "call"), 100, K, s.T, r, 0, "call").iv);
        else if (s.m === "merton") ivs = Ks.map((K) => F.impliedVol(F.merton(100, K, s.T, r, 0, s.v0 / 100, s.lam, s.mj / 100, s.sj / 100, "call"), 100, K, s.T, r, 0, "call").iv);
        else { const Fw = 100 * Math.exp(r * s.T), alpha = s.v0 / 100 * Math.pow(Fw, 1 - s.beta); ivs = Ks.map((K) => F.sabr(Fw, K, s.T, alpha, s.beta, s.rho, s.xi)); }
        CH.line(chartBox(out), { title: `Smile implicite du modèle ${s.m === "heston" ? "Heston" : s.m === "merton" ? "Merton" : "SABR"} (T = ${fr(s.T, 2)} an)`, xLabel: "Strike", yLabel: "Vol implicite (%)", series: [{ name: "Vol implicite", x: Ks, y: ivs.map((x) => 100 * x) }], vlines: [{ x: 100, label: "ATM" }], tipDigits: 2 });
        table(out, ["Strike"].concat(Ks.map(String)), [["Vol implicite"].concat(ivs.map((x) => fr(100 * x, 2) + " %"))], { compact: true });
        if (s.m === "heston") note(out, `ρ = ${fr(s.rho, 2)} crée la pente (skew) ; la vol de vol ξ = ${fr(s.xi, 2)} crée la courbure. Condition de Feller 2κθ > ξ² : ${2 * s.kappa * (s.th / 100) ** 2 > s.xi ** 2 ? "respectée" : "violée (la variance peut toucher 0)"}.`);
        if (s.m === "merton") note(out, "Les sauts creusent le skew surtout sur les maturités courtes : réduis T pour le voir s'accentuer.");
      },
    });
  };

  /* ======================= QUIZ ======================= */
  const QUIZ = [
    ["Que représente N(d2) ?", "La probabilité risque-neutre que l'option finisse dans la monnaie."],
    ["Prix approximatif d'un call ATM 1 an, vol 20 %, spot 100 ?", "0,4 × 100 × 0,20 = 8 €."],
    ["Pourquoi gamma call = gamma put (même strike) ?", "Parité : C − P est linéaire en S, sa dérivée seconde est nulle."],
    ["P&L d'une option delta-hedgée ?", "½ Γ S² (σ²réalisée − σ²implicite) dt."],
    ["Vol 32 % : mouvement quotidien ?", "≈ 2 % (règle des 16)."],
    ["Peut-on couvrir le gamma avec l'action ?", "Non, l'action a un gamma nul : il faut une option."],
    ["Pourquoi un skew sur les indices actions ?", "Demande de puts, krachs (sauts), corrélation spot/vol négative."],
    ["Knock-in + knock-out = ?", "La vanille."],
    ["Strike de var swap vs vol ATM en equity ?", "Au-dessus : les puts OTM chers pèsent en 1/K²."],
    ["Taux +1 point : effet sur un call et un put ?", "Call ↑ (rho > 0), put ↓ (rho < 0) ; d'autant plus que la maturité est longue."],
    ["Pourquoi n'exerce-t-on pas un call américain sans dividende avant l'échéance ?", "On perdrait la valeur temps et les intérêts sur K."],
    ["Qu'est-ce que le pin risk ?", "L'incertitude de delta et d'assignation quand le spot finit près du strike."],
    ["Put worst-of et corrélation ?", "Le prix baisse quand la corrélation monte."],
    ["Différence vol locale / vol stochastique ?", "Vol locale : σ(S,t) déterministe calibrée aux vanilles ; vol stochastique : la vol a son propre aléa (Heston)."],
    ["Comment trader la pente du skew sans direction ?", "Risk reversal delta-hedgé."],
  ];
  W["quiz"] = function (el) {
    let i = 0, shown = false, score = 0, seen = 0;
    makeWidget(el, {
      badge: "Entraînement", title: "Flashcards d'entretien",
      actions: [{ label: "Voir la réponse", fn: (a) => { shown = true; a.rerender(); } }, { label: "✓ Je savais", fn: (a) => { score++; seen++; i = (i + 1) % QUIZ.length; shown = false; a.rerender(); } }, { label: "✗ À revoir", fn: (a) => { seen++; i = (i + 1) % QUIZ.length; shown = false; a.rerender(); } }, { label: "🎲 Au hasard", fn: (a) => { i = Math.floor(Math.random() * QUIZ.length); shown = false; a.rerender(); } }],
      render(s, out) {
        const c = h("div", { class: "flash" });
        c.appendChild(h("div", { class: "flash-q" }, `Question ${i + 1} / ${QUIZ.length} — ${QUIZ[i][0]}`));
        c.appendChild(h("div", { class: "flash-a" + (shown ? " on" : "") }, shown ? QUIZ[i][1] : "Réponds à voix haute, puis clique « Voir la réponse »."));
        out.appendChild(c);
        kpis(out, [{ label: "Score", value: `${score} / ${seen}` }]);
      },
    });
  };
})(window);
