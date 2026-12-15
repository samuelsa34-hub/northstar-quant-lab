/* widgets_ext.js — labos des modules 18 à 25 : options listées, marges, backtests, taux, FX, dividendes,
   commodities, convertibles, attribution du skew, CVA, entraîneur d'exercices. */
(function (global) {
  "use strict";
  const W = global.W = global.W || {};
  const { makeWidget, kpis, table, formula, note, chartBox, h, fr, sg, tn, range } = UI;
  const CH = Charts;

  /* ---------- 18. Ticket d'ordre OESX ---------- */
  W["listed-ticket"] = function (el) {
    makeWidget(el, {
      badge: "Desk listé", title: "Ticket d'ordre sur options Euro Stoxx 50 (OESX) : prime, exposition, coût du spread",
      params: [{ k: "type", label: "Type", type: "toggle", options: [["put", "Put"], ["call", "Call"]], v: "put" }, { k: "side", label: "Sens", type: "toggle", options: [["-1", "Vente"], ["1", "Achat"]], v: "-1" },
        { k: "S", label: "Euro Stoxx 50", min: 2000, max: 7000, step: 5, v: 5000, unit: "pts" }, { k: "K", label: "Strike (pas de 25 pts)", min: 2000, max: 7000, step: 25, v: 4800, unit: "pts" },
        { k: "days", label: "Maturité", min: 1, max: 730, step: 1, v: 91, unit: "jours" }, { k: "vol", label: "Vol implicite", min: 5, max: 80, step: 0.1, v: 20, unit: "%" },
        { k: "r", label: "Taux", min: -1, max: 8, step: 0.05, v: 2.5, unit: "%" }, { k: "n", label: "Contrats", min: 1, max: 5000, step: 1, v: 10 }, { k: "spr", label: "Spread acheteur-vendeur", min: 0, max: 3, step: 0.1, v: 0.6, unit: "pts de vol" }],
      render(s, out) {
        const T = s.days / 365, g = F.greeks(s.S, s.K, T, s.r / 100, 0, s.vol / 100, s.type), m = 10, side = +s.side;
        kpis(out, [{ label: "Prime (points d'indice)", value: fr(g.price, 2) }, { label: "Prime par contrat", value: fr(g.price * m, 2) + " €" }, { label: side < 0 ? "Encaissé" : "Payé", value: fr(g.price * m * s.n, 0) + " €" },
          { label: "Exposition delta (€ d'indice)", value: sg(side * g.delta * m * s.n * s.S, 0) + " €" }, { label: "Vega position (€/pt de vol)", value: sg(side * g.vega * m * s.n, 0) + " €" }, { label: "Theta position (€/jour)", value: sg(side * g.theta * m * s.n, 0) + " €" },
          { label: "Coût du spread (aller-retour)", value: fr(s.spr * g.vega * m * s.n, 0) + " €", tone: "bad" }, { label: "Futures pour couvrir le delta", value: sg(-side * g.delta * s.n, 1) + " FESX" }]);
        note(out, `Valeur du contrat : 10 € par point. Règlement final : moyenne de l'indice entre 11h50 et 12h00 CET le 3e vendredi. Pour coter en vol entre professionnels : « ${s.n} ${s.type === "put" ? "P" : "C"} ${s.K} à ${fr(s.vol, 1)} vs future ${fr(s.S * Math.exp(s.r / 100 * T), 0)}, delta ${fr(Math.abs(g.delta) * 100, 0)} » — la couverture de ${fr(Math.abs(g.delta) * s.n, 0)} futures FESX s'échange dans le même ordre.`);
      },
    });
  };

  /* ---------- 18. Marge SPAN ---------- */
  W["span-lab"] = function (el) {
    const pos = [{ kind: "put", qty: -10, K: 4800, T: 0.25, sigma: 0.2, mult: 10 }];
    const api = makeWidget(el, {
      badge: "Marges", title: "Calcule ta marge SPAN (16 scénarios)",
      intro: "Compose ton portefeuille d'options OESX (10 € par point) et regarde le pire scénario. Ajoute une jambe achetée pour voir la marge baisser.",
      params: [{ k: "S", label: "Indice", min: 2000, max: 7000, step: 5, v: 5000 }, { k: "scan", label: "Intervalle de balayage", min: 2, max: 30, step: 0.5, v: 12, unit: "%" }, { k: "vs", label: "Choc de vol", min: 0, max: 15, step: 0.5, v: 4, unit: "pts" }],
      presets: [{ label: "Put vendu seul", set: () => { pos.splice(0, pos.length, { kind: "put", qty: -10, K: 4800, T: 0.25, sigma: 0.2, mult: 10 }); return {}; } }, { label: "Put spread 4800/4500", set: () => { pos.splice(0, pos.length, { kind: "put", qty: -10, K: 4800, T: 0.25, sigma: 0.2, mult: 10 }, { kind: "put", qty: 10, K: 4500, T: 0.25, sigma: 0.23, mult: 10 }); return {}; } }, { label: "Short straddle", set: () => { pos.splice(0, pos.length, { kind: "put", qty: -10, K: 5000, T: 0.25, sigma: 0.19, mult: 10 }, { kind: "call", qty: -10, K: 5000, T: 0.25, sigma: 0.19, mult: 10 }); return {}; } }, { label: "Long call seul", set: () => { pos.splice(0, pos.length, { kind: "call", qty: 10, K: 5100, T: 0.25, sigma: 0.18, mult: 10 }); return {}; } }],
      render(s, out) {
        const wrap = h("div", { class: "tbl-wrap" }), t = h("table", { class: "w-table legs" });
        t.innerHTML = "<thead><tr><th>Type</th><th>Contrats</th><th>Strike</th><th>Jours</th><th>Vol %</th><th></th></tr></thead>";
        const tb = h("tbody");
        pos.forEach((p, i) => {
          const tr = h("tr"), c = (x) => { const td = h("td"); td.appendChild(x); return td; };
          const sel = h("select"); [["call", "Call"], ["put", "Put"], ["future", "Future"]].forEach(([v, l]) => { const o = h("option", { value: v }, l); if (v === p.kind) o.selected = true; sel.appendChild(o); });
          sel.addEventListener("change", () => { p.kind = sel.value; api.rerender(); });
          const num = (val, cb) => { const e = h("input", { type: "number", value: val, step: "any" }); e.addEventListener("change", () => { cb(+e.value); api.rerender(); }); return e; };
          const del = h("button", { type: "button", class: "icon" }, "✕"); del.addEventListener("click", () => { pos.splice(i, 1); api.rerender(); });
          tr.append(c(sel), c(num(p.qty, (v) => (p.qty = v))), c(num(p.K, (v) => (p.K = v))), c(num(Math.round(p.T * 365), (v) => (p.T = v / 365))), c(num(+(p.sigma * 100).toFixed(1), (v) => (p.sigma = v / 100))), c(del));
          tb.appendChild(tr);
        });
        t.appendChild(tb); wrap.appendChild(t); out.appendChild(wrap);
        const add = h("button", { type: "button", class: "primary small" }, "+ Ajouter une jambe"); add.addEventListener("click", () => { pos.push({ kind: "put", qty: 10, K: s.S * 0.9, T: 0.25, sigma: 0.23, mult: 10 }); api.rerender(); }); out.appendChild(add);
        if (!pos.length) return;
        const res = F.span(pos, s.S, 0.025, s.scan / 100, s.vs / 100);
        kpis(out, [{ label: "Marge (risque de balayage)", value: fr(res.margin, 0) + " €", tone: "bad" }, { label: "Valeur du portefeuille", value: sg(F.portValue(pos, s.S, 0.025), 0) + " €" }]);
        CH.bar(chartBox(out), { title: "P&L des 16 scénarios (€)", labels: res.rows.map((x) => (x.ext ? "extr. " : "") + sg(100 * x.dS, 0) + "%" + (x.ext ? "" : x.dv > 0 ? " v+" : " v−")), values: res.rows.map((x) => x.pnl), signColors: true, valueFmt: (v) => sg(v / 1000, 1) + "k" });
        note(out, "Simplification pédagogique de SPAN (sans crédits inter-échéances). Eurex utilise Prisma, une approche portefeuille (simulation historique filtrée + périodes de stress) : les ordres de grandeur et la logique « jambe achetée = marge réduite » sont les mêmes.");
      },
    });
  };

  /* ---------- 19. Backtester ---------- */
  W["backtest-lab"] = function (el) {
    let csv = null, seed = 1, csvErr = "";
    const api = makeWidget(el, {
      badge: "Backtest", title: "Backtester de stratégies d'options : marché simulé ou tes données",
      intro: "Par défaut, un marché simulé (vol stochastique, krachs, prime de risque de vol). Charge un CSV (colonnes <b>date, close</b> et si possible <b>iv</b> en %, ex. VSTOXX/VIX) pour tester sur des données réelles : tout reste dans ton navigateur.",
      params: [{ k: "years", label: "Années simulées", min: 3, max: 30, step: 1, v: 15 }, { k: "vrp", label: "Prime de risque de vol", min: -5, max: 10, step: 0.5, v: 3.5, unit: "pts" }, { k: "jl", label: "Krachs par an", min: 0, max: 2, step: 0.05, v: 0.3 }, { k: "jm", label: "Taille moyenne d'un krach", min: -20, max: 0, step: 0.5, v: -5, unit: "%" },
        { k: "roll", label: "Roulement", min: 5, max: 63, step: 1, v: 21, unit: "jours" }, { k: "skew", label: "Skew (pente de vol)", min: 0, max: 0.5, step: 0.01, v: 0.15 }, { k: "spr", label: "Spread acheteur-vendeur", min: 0, max: 3, step: 0.1, v: 0.5, unit: "pts de vol" }],
      actions: [{ label: "↻ Autre marché simulé", fn: (a) => { csv = null; seed++; a.rerender(); } }],
      render(s, out) {
        const file = h("input", { type: "file", accept: ".csv,text/csv" });
        file.addEventListener("change", () => { const f = file.files[0]; if (!f) return; const rd = new FileReader(); rd.onload = () => { try { csv = F.parseCSV(rd.result, s.vrp / 100); csvErr = ""; } catch (e) { csvErr = e.message; } api.rerender(); }; rd.readAsText(f); });
        const lab = h("label", { class: "w-inline" }); lab.append(h("span", {}, "Charger un CSV : "), file); out.appendChild(lab);
        if (csvErr) note(out, "⚠️ " + csvErr, "bad");
        if (csv) { const b = h("button", { type: "button", class: "small" }, "Revenir au marché simulé"); b.addEventListener("click", () => { csv = null; api.rerender(); }); out.appendChild(b); }
        const mkt = csv || F.simMarket({ seed, years: s.years, mu: 0.07, vl: 0.15, kappa: 3, xi: 0.6, rho: -0.7, jl: s.jl, jm: s.jm / 100, js: 0.04, vrp: s.vrp / 100 });
        note(out, `<b>Source : ${mkt.source}</b> — ${mkt.close.length} jours. ${csv ? "" : "Données simulées : elles illustrent les mécanismes, elles ne prédisent rien."}`, csv ? "good" : "");
        const res = {}; for (const k in F.STRATS) { const nav = F.runBacktest(mkt, k, s.roll, 0.02, s.skew, s.spr / 100); res[k] = { nav, m: F.metrics(nav) }; }
        const x = mkt.close.map((_, i) => i / 252);
        CH.line(chartBox(out), { title: "Valeur de chaque stratégie (base 100)", xLabel: "Années", yLabel: "Valeur", series: Object.keys(F.STRATS).map((k) => ({ name: F.STRATS[k], x, y: res[k].nav, width: k === "buy_hold" ? 2.6 : 1.6 })), tipDigits: 1 });
        CH.line(chartBox(out), { title: "Drawdown (perte depuis le plus haut)", xLabel: "Années", yLabel: "Drawdown (%)", series: ["buy_hold", "putwrite", "collar", "short_strangle"].map((k) => ({ name: F.STRATS[k], x, y: res[k].m.dd.map((d) => 100 * d), width: 1.4 })), tipDigits: 1 });
        table(out, ["Stratégie", "CAGR", "Volatilité", "Rendement / vol", "Max drawdown", "Asymétrie", "Pire jour"], Object.keys(F.STRATS).map((k) => { const m = res[k].m; return [F.STRATS[k], fr(100 * m.cagr, 1) + " %", fr(100 * m.vol, 1) + " %", fr(m.ratio, 2), fr(100 * m.mdd, 1) + " %", fr(m.skew, 2), fr(100 * m.worst, 1) + " %"]; }));
        note(out, "À lire : la vente d'options (put-write ≡ covered call par la parité) améliore le rendement par unité de risque quand la vol implicite est chère, mais rend la distribution asymétrique à gauche. Mets la prime de risque de vol à 0 ou négative : l'avantage disparaît.");
      },
    });
  };

  /* ---------- 20. Taux ---------- */
  W["rates-lab"] = function (el, o = {}) {
    makeWidget(el, {
      badge: "Taux", title: "Pricer d'options de taux : caplet, swaption, option sur future, Black contre Bachelier",
      params: [{ k: "prod", label: "Produit", type: "select", options: [["caplet", "Caplet / floorlet"], ["swaption", "Swaption"], ["fut", "Option sur future Euribor/SOFR"]], v: o.prod || "swaption", wide: true },
        { k: "Fw", label: "Taux forward (caplet/swaption)", min: -1, max: 8, step: 0.01, v: 3, unit: "%" }, { k: "K", label: "Strike en taux", min: -1, max: 8, step: 0.01, v: 3, unit: "%" },
        { k: "T", label: "Expiry", min: 0.1, max: 10, step: 0.05, v: 1, unit: "ans" }, { k: "sn", label: "Vol normale", min: 10, max: 250, step: 1, v: 90, unit: "bp" },
        { k: "A", label: "Annuité (swaption) / τ·DF (caplet)", min: 0.05, max: 20, step: 0.05, v: 4.6 }, { k: "N", label: "Nominal", min: 1, max: 1000, step: 1, v: 10, unit: "M€" },
        { k: "kind", label: "Sens", type: "toggle", options: [["call", "Payeuse / cap / call"], ["put", "Receveuse / floor / put"]], v: "call" },
        { k: "fut", label: "Prix du future", min: 94, max: 101, step: 0.005, v: 97.5 }, { k: "Kf", label: "Strike du future", min: 94, max: 101, step: 0.125, v: 97.75 }],
      presets: [{ label: "Swaption 1y5y ATM", set: { prod: "swaption", Fw: 3, K: 3, T: 1, sn: 90, A: 4.6, N: 10 } }, { label: "Caplet 3M ATM", set: { prod: "caplet", Fw: 2.5, K: 2.5, T: 0.25, sn: 80, A: 0.2475, N: 10 } }, { label: "Taux négatifs (2019)", set: { prod: "caplet", Fw: -0.4, K: -0.5, T: 1, sn: 30, A: 0.25, kind: "put" } }, { label: "Call Euribor 97,75", set: { prod: "fut", fut: 97.5, Kf: 97.75, T: 0.5, sn: 90, kind: "call" } }],
      render(s, out) {
        const Fw = s.Fw / 100, K = s.K / 100, sn = s.sn / 1e4;
        if (s.prod === "fut") {
          const o = F.futRateOption(s.fut, s.Kf, s.T, sn, s.kind);
          kpis(out, [{ label: "Prix (points de future)", value: fr(o.points, 4) }, { label: "En ticks (0,005)", value: fr(o.ticks, 1) }, { label: "Par contrat (12,50 €/tick)", value: fr(o.value, 0) + " €" }, { label: "Taux implicite du future", value: fr(100 - s.fut, 3) + " %" }]);
          note(out, `Le future cote 100 − taux. Un <b>${s.kind}</b> sur le future = un <b>${s.kind === "call" ? "floor" : "cap"}</b> sur le taux : il gagne si les taux ${s.kind === "call" ? "baissent" : "montent"}.`);
          const fs = range(95, 100.5, 120);
          CH.line(chartBox(out), { title: "Valeur selon le prix du future", xLabel: "Prix du future", yLabel: "€ par contrat", series: [{ name: "Option", x: fs, y: fs.map((f) => F.futRateOption(f, s.Kf, s.T, sn, s.kind).value) }], vlines: [{ x: s.fut, label: "aujourd'hui" }], tipDigits: 0 });
          return;
        }
        const pn = F.bachelier(Fw, K, s.T, sn, s.A, s.kind) * s.N * 1e6;
        const sb = Fw > 0 && K > 0 ? F.solve((x) => F.blackRate(Fw, K, s.T, x) - F.bachelier(Fw, K, s.T, sn), 1e-4, 5) : NaN;
        kpis(out, [{ label: "Prix (modèle normal)", value: fr(pn, 0) + " €" }, { label: "En bp du nominal", value: fr(pn / (s.N * 1e6) * 1e4, 1) + " bp" }, { label: "Vol Black équivalente", value: Number.isFinite(sb) ? fr(100 * sb, 2) + " %" : "impossible (taux ≤ 0)", tone: Number.isFinite(sb) ? "" : "bad" }, { label: "Approximation ATM 0,4·σN·√T·A·N", value: fr(0.4 * sn * Math.sqrt(s.T) * s.A * s.N * 1e6, 0) + " €" }]);
        formula(out, `${s.kind === "call" ? "C" : "P"}=A\\left[${s.kind === "call" ? "(F-K)N(d)" : "(K-F)N(-d)"}+\\sigma_N\\sqrt T\\,n(d)\\right],\\ d=\\frac{F-K}{\\sigma_N\\sqrt T}=\\frac{${tn(Fw * 1e4, 1)}-${tn(K * 1e4, 1)}}{${tn(s.sn, 0)}\\sqrt{${tn(s.T, 2)}}}=${tn((Fw - K) / (sn * Math.sqrt(s.T)), 4)}`);
        const fs = range(Fw - 0.03, Fw + 0.03, 160);
        CH.line(chartBox(out), { title: "Valeur selon le taux forward (en %)", xLabel: "Taux forward (%)", yLabel: "€", series: [{ name: "Normal (Bachelier)", x: fs.map((x) => 100 * x), y: fs.map((f) => F.bachelier(f, K, s.T, sn, s.A, s.kind) * s.N * 1e6) }, { name: "Black (vol figée)", x: fs.map((x) => 100 * x), y: fs.map((f) => Number.isFinite(sb) ? F.blackRate(f, K, s.T, sb, s.A, s.kind) * s.N * 1e6 : NaN), dash: true, color: "#f47230" }], vlines: [{ x: s.Fw, label: "forward" }], tipDigits: 0 });
        note(out, "Avec des taux proches de zéro ou négatifs, la courbe Black s'arrête (log impossible) : c'est pourquoi le marché cote en vol normale (bp).");
      },
    });
  };

  /* ---------- 21. FX ---------- */
  W["fx-lab"] = function (el) {
    makeWidget(el, {
      badge: "Change", title: "Du triplet ATM / RR / BF au smile complet (vanna-volga)",
      params: [{ k: "S", label: "Spot (DOM par FOR)", min: 0.5, max: 200, step: 0.0005, v: 1.08 }, { k: "days", label: "Maturité", min: 7, max: 730, step: 1, v: 182, unit: "jours" }, { k: "rd", label: "Taux domestique", min: -1, max: 10, step: 0.05, v: 4.5, unit: "%" }, { k: "rf", label: "Taux étranger", min: -1, max: 10, step: 0.05, v: 2.5, unit: "%" },
        { k: "atm", label: "Vol ATM", min: 2, max: 40, step: 0.05, v: 8, unit: "%" }, { k: "rr", label: "Risk reversal 25Δ", min: -6, max: 6, step: 0.05, v: -1.2, unit: "pts" }, { k: "bf", label: "Butterfly 25Δ", min: 0, max: 3, step: 0.05, v: 0.35, unit: "pts" },
        { k: "conv", label: "Convention de delta", type: "toggle", options: [["spot", "Spot"], ["forward", "Forward"], ["pa", "Spot, prime ajustée"]], v: "spot" }, { k: "Kx", label: "Strike à pricer", min: 0.5, max: 200, step: 0.0005, v: 1.1 }],
      render(s, out) {
        const T = s.days / 365, rd = s.rd / 100, rf = s.rf / 100, pa = s.conv === "pa", conv = s.conv === "forward" ? "forward" : "spot";
        const vp = (s.atm + s.bf - s.rr / 2) / 100, va = s.atm / 100, vc = (s.atm + s.bf + s.rr / 2) / 100;
        const Kp = F.fxStrike(-0.25, s.S, T, rd, rf, vp, "put", conv, pa), Ka = F.atmDNS(s.S, T, rd, rf, va, pa), Kc = F.fxStrike(0.25, s.S, T, rd, rf, vc, "call", conv, pa);
        table(out, ["Pivot", "Vol", "Strike", "Prix call (% DOM)"], [["Put 25Δ", fr(100 * vp, 2) + " %", fr(Kp, 5), fr(100 * F.bs(s.S, Kp, T, rd, rf, vp, "call") / s.S, 3)], ["ATM (DNS)", fr(100 * va, 2) + " %", fr(Ka, 5), fr(100 * F.bs(s.S, Ka, T, rd, rf, va, "call") / s.S, 3)], ["Call 25Δ", fr(100 * vc, 2) + " %", fr(Kc, 5), fr(100 * F.bs(s.S, Kc, T, rd, rf, vc, "call") / s.S, 3)]]);
        const Ks = range(Kp * 0.95, Kc * 1.05, 80), ivs = Ks.map((K) => 100 * F.vannaVolga(s.S, K, T, rd, rf, [Kp, Ka, Kc], [vp, va, vc]).iv);
        CH.line(chartBox(out), { title: "Smile vanna-volga", xLabel: "Strike", yLabel: "Vol implicite (%)", series: [{ name: "Vol", x: Ks, y: ivs }], points: [{ x: Kp, y: 100 * vp, label: "25P" }, { x: Ka, y: 100 * va, label: "ATM" }, { x: Kc, y: 100 * vc, label: "25C" }], tipDigits: 3 });
        const vv = F.vannaVolga(s.S, s.Kx, T, rd, rf, [Kp, Ka, Kc], [vp, va, vc]);
        kpis(out, [{ label: `Vol au strike ${fr(s.Kx, 4)}`, value: fr(100 * vv.iv, 3) + " %" }, { label: "Prix vanna-volga (call)", value: fr(vv.price, 5) }, { label: "Prix BS à la vol ATM", value: fr(F.bs(s.S, s.Kx, T, rd, rf, va, "call"), 5) }, { label: "Forward", value: fr(s.S * Math.exp((rd - rf) * T), 5) }]);
        formula(out, `\\sigma_{25C}=ATM+BF+\\tfrac{RR}{2}=${tn(s.atm, 2)}+${tn(s.bf, 2)}${s.rr >= 0 ? "+" : ""}${tn(s.rr / 2, 2)}=${tn(100 * vc, 2)}\\,\\%\\qquad \\sigma_{25P}=ATM+BF-\\tfrac{RR}{2}=${tn(100 * vp, 2)}\\,\\%`);
      },
    });
  };

  /* ---------- 22. Dividendes ---------- */
  W["dividend-lab"] = function (el) {
    makeWidget(el, {
      badge: "Dividendes", title: "Dividende discret : exercice anticipé, prix, forward et dividende implicite",
      params: [{ k: "S", label: "Spot", min: 10, max: 300, step: 0.5, v: 100 }, { k: "K", label: "Strike du call américain", min: 10, max: 300, step: 0.5, v: 90 }, { k: "T", label: "Maturité", min: 0.1, max: 3, step: 0.05, v: 1, unit: "an" }, { k: "vol", label: "Vol", min: 5, max: 80, step: 0.5, v: 20, unit: "%" }, { k: "r", label: "Taux", min: 0, max: 10, step: 0.05, v: 3, unit: "%" },
        { k: "D", label: "Dividende", min: 0, max: 20, step: 0.1, v: 8, unit: "€" }, { k: "tD", label: "Date du dividende", min: 0.05, max: 2.95, step: 0.05, v: 0.5, unit: "an" }, { k: "b", label: "Coût d'emprunt des titres", min: 0, max: 30, step: 0.25, v: 0, unit: "%" },
        { k: "C", label: "Call marché (pour le dividende implicite)", min: 0, max: 50, step: 0.01, v: 8.1 }, { k: "P", label: "Put marché même strike", min: 0, max: 50, step: 0.01, v: 7.9 }],
      render(s, out) {
        const r = s.r / 100, v = s.vol / 100, divs = s.tD < s.T ? [{ t: s.tD, D: s.D }] : [];
        const am = F.crrDivs(s.S, s.K, s.T, r, v, divs, 300, "call", true), eu = F.crrDivs(s.S, s.K, s.T, r, v, divs, 300, "call", false);
        const thr = s.K * (1 - Math.exp(-r * (s.T - s.tD)));
        const Fw = (s.S - F.pvDivs(divs, r, s.T)) * Math.exp((r - s.b / 100) * s.T);
        kpis(out, [{ label: "Call européen", value: fr(eu.price, 4) }, { label: "Call américain", value: fr(am.price, 4) }, { label: "Prime d'exercice anticipé", value: fr(am.price - eu.price, 4), tone: am.price - eu.price > 1e-3 ? "good" : "" }, { label: "Exercice optimal à", value: am.ex.length ? fr(am.ex[0], 3) + " an (veille du dividende)" : "jamais" },
          { label: "Seuil de Merton K(1−e^{−rδt})", value: fr(thr, 3) + " €" }, { label: "Forward (avec emprunt)", value: fr(Fw, 3) }, { label: "Call sans dividende", value: fr(F.bs(s.S, s.K, s.T, r, 0, v, "call"), 4) }]);
        const impl = s.S - s.K * Math.exp(-r * s.T) - (s.C - s.P);
        formula(out, `PV(\\text{div})_{impl}=S-Ke^{-rT}-(C-P)=${tn(s.S, 2)}-${tn(s.K * Math.exp(-r * s.T), 3)}-(${tn(s.C, 2)}-${tn(s.P, 2)})=\\boxed{${tn(impl, 3)}}`);
        const Ds = range(0, 20, 60);
        CH.line(chartBox(out), { title: "Prix du call selon la taille du dividende", xLabel: "Dividende (€)", yLabel: "Prix", series: [{ name: "Américain", x: Ds, y: Ds.map((D) => F.crrDivs(s.S, s.K, s.T, r, v, s.tD < s.T ? [{ t: s.tD, D }] : [], 150, "call", true).price) }, { name: "Européen", x: Ds, y: Ds.map((D) => F.crrDivs(s.S, s.K, s.T, r, v, s.tD < s.T ? [{ t: s.tD, D }] : [], 150, "call", false).price), color: "#f47230" }], vlines: [{ x: thr, label: "seuil" }, { x: s.D }], tipDigits: 3 });
        note(out, `${s.D > thr ? "Le dividende dépasse le seuil de Merton : exercer la veille du détachement peut être optimal (l'arbre le confirme si la date d'exercice s'affiche)." : "Dividende sous le seuil : garder le call vaut mieux que de l'exercer."} L'écart entre les deux courbes est la valeur du droit d'exercer avant le dividende.`);
      },
    });
  };

  /* ---------- 23. Commodities ---------- */
  W["commodity-lab"] = function (el) {
    makeWidget(el, {
      badge: "Matières premières", title: "Spread de Kirk, effet Samuelson et option asiatique (APO)",
      params: [{ k: "F1", label: "Future 1 (produit)", min: 10, max: 200, step: 0.5, v: 95 }, { k: "F2", label: "Future 2 (brut)", min: 10, max: 200, step: 0.5, v: 85 }, { k: "K", label: "Strike du spread", min: -20, max: 40, step: 0.5, v: 5 }, { k: "T", label: "Maturité", min: 0.05, max: 3, step: 0.05, v: 0.5, unit: "an" },
        { k: "s1", label: "Vol 1", min: 5, max: 100, step: 1, v: 35, unit: "%" }, { k: "s2", label: "Vol 2", min: 5, max: 100, step: 1, v: 30, unit: "%" }, { k: "rho", label: "Corrélation", min: -0.5, max: 0.99, step: 0.01, v: 0.85 },
        { k: "sinf", label: "Samuelson : vol long terme", min: 5, max: 80, step: 1, v: 25, unit: "%" }, { k: "s0", label: "Samuelson : vol à l'échéance", min: 5, max: 150, step: 1, v: 60, unit: "%" }, { k: "lam", label: "Samuelson : vitesse λ", min: 0.2, max: 10, step: 0.1, v: 3 }, { k: "nfix", label: "APO : fixings", min: 2, max: 252, step: 1, v: 12 }],
      render(s, out) {
        const r = 0.03, k = F.kirk(s.F1, s.F2, s.K, s.T, r, s.s1 / 100, s.s2 / 100, s.rho);
        kpis(out, [{ label: "Call sur spread (Kirk)", value: fr(k.price, 4) }, { label: "Vol effective du spread", value: fr(100 * k.vol, 2) + " %" }, { label: "Spread actuel F1 − F2", value: fr(s.F1 - s.F2, 2) }]);
        const rh = range(-0.5, 0.99, 60);
        CH.line(chartBox(out), { title: "Prix de l'option sur spread selon la corrélation", xLabel: "Corrélation", yLabel: "Prix", series: [{ name: "Kirk", x: rh, y: rh.map((x) => F.kirk(s.F1, s.F2, s.K, s.T, r, s.s1 / 100, s.s2 / 100, x).price) }], vlines: [{ x: s.rho, label: "toi" }], tipDigits: 3 });
        const tf = range(0.09, 2, 60);
        CH.line(chartBox(out), { title: "Effet Samuelson : vol implicite d'une option 1 mois selon l'échéance du future", xLabel: "Échéance du future (années)", yLabel: "Vol (%)", series: [{ name: "Vol implicite", x: tf, y: tf.map((t) => 100 * F.samuelson(s.sinf / 100, s.s0 / 100, s.lam, 0.08, t)), color: "#d99000" }], tipDigits: 2 });
        const a = F.apoLevy(s.F2, s.F2, s.T, r, s.s2 / 100, s.nfix), van = F.bs(s.F2, s.F2, s.T, r, r, s.s2 / 100, "call");
        kpis(out, [{ label: `APO ATM (${s.nfix} fixings, Lévy)`, value: fr(a.price, 4) }, { label: "Vanille ATM", value: fr(van, 4) }, { label: "Remise de l'asiatique", value: fr(100 * (1 - a.price / van), 1) + " %", tone: "good" }, { label: "Vol effective de la moyenne", value: fr(100 * a.vol, 2) + " %" }]);
      },
    });
  };

  /* ---------- 24. Convertible ---------- */
  W["convertible-lab"] = function (el) {
    makeWidget(el, {
      badge: "Avancé", title: "Obligation convertible (Tsiveriotis-Fernandes)",
      params: [{ k: "S", label: "Cours de l'action", min: 10, max: 250, step: 1, v: 100 }, { k: "ratio", label: "Ratio de conversion", min: 0.1, max: 5, step: 0.05, v: 1 }, { k: "T", label: "Maturité", min: 0.5, max: 10, step: 0.5, v: 5, unit: "ans" }, { k: "vol", label: "Vol de l'action", min: 5, max: 80, step: 1, v: 30, unit: "%" },
        { k: "cs", label: "Spread de crédit", min: 0, max: 15, step: 0.1, v: 3, unit: "%" }, { k: "cpn", label: "Coupon", min: 0, max: 10, step: 0.25, v: 1, unit: "%" }, { k: "r", label: "Taux", min: 0, max: 8, step: 0.1, v: 3, unit: "%" }],
      render(s, out) {
        const c = F.convertible(s.S, s.T, s.r / 100, s.vol / 100, s.cs / 100, 100, s.ratio, s.cpn / 100);
        kpis(out, [{ label: "Prix de la convertible", value: fr(c.price, 2) }, { label: "Delta (actions)", value: fr(c.delta, 3) }, { label: "Plancher obligataire", value: fr(c.floor, 2) }, { label: "Parité", value: fr(c.parity, 2) }, { label: "Prime de conversion", value: fr(100 * c.premium, 1) + " %" }]);
        const xs = range(10, 250, 70);
        CH.line(chartBox(out), { title: "Prix selon le cours de l'action", xLabel: "Action", yLabel: "Prix", series: [{ name: "Convertible", x: xs, y: xs.map((x) => F.convertible(x, s.T, s.r / 100, s.vol / 100, s.cs / 100, 100, s.ratio, s.cpn / 100, 120).price), width: 2.6 }, { name: "Parité", x: xs, y: xs.map((x) => s.ratio * x), dash: true, color: "#f47230" }, { name: "Plancher", x: xs, y: xs.map(() => c.floor), dash: true, color: "#00a07e" }], vlines: [{ x: s.S }], tipDigits: 2 });
        note(out, "Action basse : la convertible colle au plancher obligataire (profil défensif, sensible au crédit). Action haute : elle suit la parité (delta → 1). Augmente le spread de crédit pour voir le plancher s'effondrer.");
      },
    });
  };

  /* ---------- 24. Attribution du skew ---------- */
  W["skew-attrib"] = function (el) {
    makeWidget(el, {
      badge: "Avancé", title: "Sticky strike ou sticky moneyness : d'où vient ton P&L ?",
      params: [{ k: "type", label: "Type", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: "call" }, { k: "K", label: "Strike", min: 70, max: 130, step: 1, v: 100 }, { k: "days", label: "Maturité", min: 7, max: 365, step: 1, v: 91, unit: "jours" }, { k: "atm", label: "Vol ATM", min: 5, max: 60, step: 0.5, v: 20, unit: "%" }, { k: "skew", label: "Skew", min: 0, max: 0.5, step: 0.01, v: 0.15 }, { k: "dS", label: "Mouvement du spot", min: -20, max: 20, step: 0.5, v: -5, unit: "%" }],
      render(s, out) {
        const T = s.days / 365, S1 = 100 * (1 + s.dS / 100), r = 0.03, T1 = Math.max(T - 1 / 365, 1e-6);
        const v0 = s.atm / 100 - s.skew * Math.log(s.K / 100), g = F.greeks(100, s.K, T, r, 0, v0, s.type), p0 = F.bs(100, s.K, T, r, 0, v0, s.type);
        const rows = [["Sticky strike", 100], ["Sticky moneyness", S1]].map(([name, ref]) => {
          const v1 = s.atm / 100 - s.skew * Math.log(s.K / ref), p1 = F.bs(S1, s.K, T1, r, 0, v1, s.type), dS = S1 - 100;
          return [name, fr(100 * v1, 2) + " %", sg(p1 - p0, 3), sg(g.delta * dS + 0.5 * g.gamma * dS * dS, 3), sg(g.vega * (v1 - v0) * 100, 3), sg(g.theta, 4)];
        });
        table(out, ["Régime", "Vol du strike après", "P&L total", "Delta + gamma", "Vega (glissement du smile)", "Theta"], rows);
        note(out, `Vol du strike avant : ${fr(100 * v0, 2)} %. En sticky strike, la vol de ton strike ne bouge pas. En sticky moneyness, le smile glisse avec le spot : ${s.dS < 0 ? "après une baisse, ton strike devient relativement plus haut sur le smile, sa vol baisse" : "après une hausse, ton strike devient relativement plus bas sur le smile, sa vol monte"}. Le même mouvement de marché donne deux P&L différents.`);
      },
    });
  };

  /* ---------- 24. CVA ---------- */
  W["cva-lab"] = function (el) {
    makeWidget(el, {
      badge: "Avancé", title: "CVA : le prix du risque de défaut de ta contrepartie",
      params: [{ k: "type", label: "Type", type: "toggle", options: [["call", "Call"], ["put", "Put"]], v: "call" }, { k: "T", label: "Maturité", min: 0.25, max: 10, step: 0.25, v: 1, unit: "ans" }, { k: "vol", label: "Vol", min: 5, max: 80, step: 1, v: 20, unit: "%" }, { k: "h", label: "Intensité de défaut", min: 0, max: 20, step: 0.1, v: 3, unit: "%/an" }, { k: "R", label: "Recouvrement", min: 0, max: 90, step: 5, v: 40, unit: "%" }],
      render(s, out) {
        const V0 = F.bs(100, 100, s.T, 0.03, 0, s.vol / 100, s.type), h_ = s.h / 100, cva = (1 - s.R / 100) * V0 * (1 - Math.exp(-h_ * s.T));
        kpis(out, [{ label: "Prix sans risque", value: fr(V0, 4) }, { label: "CVA", value: fr(cva, 4), tone: "bad" }, { label: "Prix ajusté du risque", value: fr(V0 - cva, 4) }, { label: "CVA en % du prix", value: fr(100 * cva / V0, 2) + " %" }, { label: "Probabilité de défaut avant T", value: fr(100 * (1 - Math.exp(-h_ * s.T)), 2) + " %" }]);
        formula(out, `\\text{CVA}=(1-R)\\,V_0\\,(1-e^{-hT})=${tn(1 - s.R / 100, 2)}\\times${tn(V0, 4)}\\times(1-e^{-${tn(h_, 3)}\\times${tn(s.T, 2)}})=${tn(cva, 4)}`);
        note(out, "Raccourci valable pour une option achetée : sa valeur actualisée est une martingale, donc l'exposition attendue actualisée reste égale au prix d'aujourd'hui. Le collatéral (CSA) ou la compensation centrale réduisent fortement la CVA.");
      },
    });
  };

  /* ---------- 25. Entraîneur ---------- */
  const R2 = (a, b, st = 1) => Math.round((a + Math.random() * (b - a)) / st) * st;
  const GEN = [
    () => { const K = R2(40, 120, 5), prem = R2(1, 6, 0.05), n = R2(1, 10), ST = K + R2(-8, 12, 0.1); const ans = (Math.max(ST - K, 0) - prem) * 100 * n; return { lvl: "★", q: `Tu achètes ${n} contrat(s) de call strike ${K} (quotité 100) à ${fr(prem, 2)} €. À l'échéance l'action vaut ${fr(ST, 2)} €. Ton P&L en € ?`, ans, tol: 0.5, hint: "(payoff par action − prime) × 100 × nombre de contrats ; payoff = max(S_T − K, 0).", sol: `(max(${fr(ST, 2)} − ${K}, 0) − ${fr(prem, 2)}) × 100 × ${n} = ${fr(ans, 2)} €` }; },
    () => { const S = 100, K = R2(90, 110, 5), T = R2(0.25, 2, 0.25), r = R2(1, 6, 0.5) / 100, v = R2(15, 35) / 100; const C = F.bs(S, K, T, r, 0, v, "call"), P = F.bs(S, K, T, r, 0, v, "put"); return { lvl: "★", q: `S = 100, K = ${K}, T = ${T} an, r = ${fr(100 * r, 1)} %. Le call vaut ${fr(C, 4)}. Combien vaut le put (parité) ?`, ans: P, tol: 0.01, hint: "C − P = S − K·e^{−rT}.", sol: `P = C − S + Ke^{−rT} = ${fr(C, 4)} − 100 + ${fr(K * Math.exp(-r * T), 4)} = ${fr(P, 4)}` }; },
    () => { const v = R2(12, 64, 4); return { lvl: "★", q: `Vol annuelle de ${v} %. Quel mouvement quotidien « normal » en % (règle des 16) ?`, ans: v / 16, tol: 0.06, hint: "Divise par 16 ≈ √256.", sol: `${v} / 16 = ${fr(v / 16, 2)} %` }; },
    () => { const S = R2(50, 300, 10), v = R2(15, 45) / 100, T = R2(0.25, 1, 0.25); return { lvl: "★★", q: `Estime de tête un call ATM : spot ${S}, vol ${fr(100 * v, 0)} %, maturité ${T} an, taux 0.`, ans: 0.4 * S * v * Math.sqrt(T), tol: 0.04 * S * v * Math.sqrt(T) + 0.05, hint: "0,4 × S × σ × √T.", sol: `0,4 × ${S} × ${fr(v, 2)} × √${T} = ${fr(0.4 * S * v * Math.sqrt(T), 2)} (exact BS : ${fr(F.bs(S, S, T, 0, 0, v, "call"), 2)})` }; },
    () => { const S = 100, K = R2(90, 115, 5), T = R2(0.1, 1, 0.05), v = R2(15, 40) / 100, n = R2(10, 300, 10); const d = F.greeks(S, K, T, 0.02, 0, v, "call").delta; return { lvl: "★★", q: `Tu VENDS ${n} calls (quotité 100) strike ${K}, spot 100, ${fr(T * 12, 1)} mois, vol ${fr(100 * v, 0)} %, taux 2 %. Combien d'actions achètes-tu pour être delta-neutre ?`, ans: d * n * 100, tol: Math.max(0.02 * d * n * 100, 2), hint: "Calcule le delta du call N(d1), puis delta × nombre d'options.", sol: `delta = ${fr(d, 4)} → ${fr(d, 4)} × ${n * 100} = ${fr(d * n * 100, 0)} actions` }; },
    () => { const vg = R2(0.05, 0.6, 0.01), dv = R2(-5, 8, 0.5); return { lvl: "★★", q: `Une option a un vega de ${fr(vg, 2)} € par point. La vol varie de ${sg(dv, 1)} points. Variation du prix ?`, ans: vg * dv, tol: 0.005, hint: "vega × variation de vol (en points).", sol: `${fr(vg, 2)} × ${sg(dv, 1)} = ${sg(vg * dv, 3)} €` }; },
    () => { const days = R2(10, 60), v = R2(15, 40) / 100, mv = R2(0.5, 3, 0.1); const g = F.greeks(100, 100, days / 365, 0, 0, v, "call"); const ans = 0.5 * g.gamma * mv * mv + g.theta; return { lvl: "★★★", q: `Long call ATM ${days} jours, vol ${fr(100 * v, 0)} %, spot 100, couvert en delta : gamma ${fr(g.gamma, 5)}, theta ${fr(g.theta, 4)} €/jour. Le spot bouge de ${fr(mv, 1)} %. P&L net de la journée ?`, ans, tol: 0.003, hint: "½ × gamma × (dS)² + theta, avec dS en € (= % du spot de 100).", sol: `½ × ${fr(g.gamma, 5)} × ${fr(mv, 1)}² ${g.theta < 0 ? "−" : "+"} ${fr(Math.abs(g.theta), 4)} = ${sg(ans, 4)} €` }; },
    () => { const vg = R2(0.1, 0.8, 0.01), si = R2(14, 30), sr = si + R2(-6, 8); return { lvl: "★★★", q: `Straddle acheté à ${si} % de vol implicite, vega ${fr(vg, 2)} € par point, couvert en delta. La vol réalisée est ${sr} %. P&L moyen attendu ?`, ans: vg * (sr - si), tol: 0.01, hint: "P&L ≈ vega × (vol réalisée − vol implicite).", sol: `${fr(vg, 2)} × (${sr} − ${si}) = ${sg(vg * (sr - si), 2)} €` }; },
    () => { const pre = R2(40, 90, 5), nv = R2(20, 35), d = R2(5, 10); const ev = Math.sqrt((pre / 100) ** 2 * d - (nv / 100) ** 2 * (d - 1)) / Math.sqrt(365) * 100; return { lvl: "★★★", q: `Résultats demain. Straddle ${d} jours à ${pre} % de vol ; vol « normale » du titre ${nv} %. Quel mouvement (en %) est pricé pour le jour de l'annonce ?`, ans: ev, tol: 0.1, hint: "Variance totale (σ²·jours) − variance des jours normaux = variance du jour J ; puis racine et ÷ √365.", sol: `√(${fr(pre / 100, 2)}²×${d} − ${fr(nv / 100, 2)}²×${d - 1}) / √365 = ${fr(ev, 2)} %` }; },
    () => { const ko = R2(1, 5, 0.01), van = ko + R2(3, 12, 0.01); return { lvl: "★★★★", q: `Un up-and-out call vaut ${fr(ko, 2)} ; le call vanille ${fr(van, 2)}. Que vaut l'up-and-in de mêmes caractéristiques ?`, ans: van - ko, tol: 0.005, hint: "Knock-in + knock-out = vanille.", sol: `${fr(van, 2)} − ${fr(ko, 2)} = ${fr(van - ko, 2)}` }; },
    () => { const atm = R2(5, 15, 0.25), rr = R2(-3, 1, 0.1), bf = R2(0.1, 1, 0.05); return { lvl: "★★★★", q: `FX : ATM ${fr(atm, 2)} %, RR 25Δ ${sg(rr, 1)} %, BF 25Δ ${fr(bf, 2)} %. Vol du PUT 25Δ (en %) ?`, ans: atm + bf - rr / 2, tol: 0.006, hint: "σ_P = ATM + BF − RR/2.", sol: `${fr(atm, 2)} + ${fr(bf, 2)} − (${sg(rr, 1)})/2 = ${fr(atm + bf - rr / 2, 3)} %` }; },
    () => { const nv = R2(50, 500, 10) * 1000, K = R2(14, 30), vr = R2(10, 45); const pay = nv / (2 * K) * (vr * vr - K * K); return { lvl: "★★★★", q: `Variance swap : nominal vega ${fr(nv, 0)} €, strike ${K}, vol réalisée ${vr}. Payoff en € ?`, ans: pay, tol: Math.abs(pay) * 0.001 + 1, hint: "N_var = N_vega / (2K) ; payoff = N_var × (σ_r² − K²).", sol: `${fr(nv, 0)} / (2×${K}) × (${vr}² − ${K}²) = ${fr(pay, 0)} €` }; },
    () => { const F_ = R2(1, 4, 0.05), K = F_, sn = R2(50, 130), T = R2(0.5, 5, 0.5), A = R2(1, 9, 0.1), N_ = 10; const p = 0.4 * sn / 1e4 * Math.sqrt(T) * A * N_ * 1e6; return { lvl: "★★★★", q: `Swaption payeuse ATM : vol normale ${sn} bp, expiry ${T} an(s), annuité ${fr(A, 1)}, nominal 10 M€. Estime le prix de tête (en €).`, ans: p, tol: p * 0.02, hint: "0,4 × σ_N × √T × annuité × nominal (vol en décimal : 90 bp = 0,009).", sol: `0,4 × ${fr(sn / 1e4, 4)} × √${T} × ${fr(A, 1)} × 10 000 000 = ${fr(p, 0)} € (exact : ${fr(F.bachelier(F_ / 100, K / 100, T, sn / 1e4, A) * 1e7, 0)} €)` }; },
  ];
  W["trainer"] = function (el) {
    let cur = GEN[0](), tries = 0, score = 0, seen = 0, level = "all", msg = "";
    const pick = () => { const pool = GEN.map((g) => g).filter((g) => level === "all" || g().lvl === level); cur = pool[Math.floor(Math.random() * pool.length)](); tries = 0; msg = ""; };
    const api = makeWidget(el, {
      badge: "Entraînement", title: "Entraîneur : une question à la fois, indice puis solution",
      intro: "Chiffres tirés au hasard à chaque question. Réponds, valide : au premier essai faux tu reçois un indice, au deuxième la solution détaillée.",
      params: [{ k: "lvl", label: "Niveau", type: "toggle", options: [["all", "Tous"], ["★", "★"], ["★★", "★★"], ["★★★", "★★★"], ["★★★★", "★★★★"]], v: "all" }],
      render(s, out) {
        if (s.lvl !== level) { level = s.lvl; pick(); }
        const card = h("div", { class: "flash" });
        card.appendChild(h("div", { class: "flash-q" }, `${cur.lvl} — ${cur.q}`));
        const row = h("div", { class: "w-inline", style: "margin-top:12px" });
        const inp = h("input", { type: "number", step: "any", inputmode: "decimal", placeholder: "Ta réponse", style: "padding:8px;border-radius:8px;border:0;font-size:16px;width:12em" });
        const ok = h("button", { type: "button", class: "primary" }, "Valider");
        const nx = h("button", { type: "button" }, "Question suivante →");
        row.append(inp, ok, nx); card.appendChild(row);
        const fb = h("div", { class: "flash-a on", style: "margin-top:12px" }, msg); card.appendChild(fb);
        ok.addEventListener("click", () => {
          const x = +String(inp.value).replace(",", ".");
          if (!Number.isFinite(x)) { fb.textContent = "Entre un nombre."; return; }
          if (Math.abs(x - cur.ans) <= cur.tol) { if (tries === 0) score++; seen++; msg = "✓ Juste ! " + cur.sol; tries = 99; }
          else if (tries === 0) { tries = 1; msg = "✗ Pas encore. Indice : " + cur.hint; }
          else { if (tries === 1) seen++; tries = 2; msg = "Solution : " + cur.sol; }
          api.rerender();
        });
        nx.addEventListener("click", () => { pick(); api.rerender(); });
        out.appendChild(card);
        kpis(out, [{ label: "Bonnes réponses du premier coup", value: `${score} / ${seen}` }]);
      },
    });
  };
})(window);
