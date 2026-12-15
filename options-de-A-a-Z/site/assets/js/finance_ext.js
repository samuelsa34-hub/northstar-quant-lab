/* finance_ext.js — extensions du moteur : taux, change, dividendes, commodities, marges, backtests, convertibles. */
(function (global) {
  "use strict";
  const F = global.F;
  const N = F.N, n = F.n;

  // ---------- Taux ----------
  F.bachelier = (Fw, K, T, sn, df = 1, type = "call") => { const s = sn * Math.sqrt(T), d = (Fw - K) / s; return type === "call" ? df * ((Fw - K) * N(d) + s * n(d)) : df * ((K - Fw) * N(-d) + s * n(d)); };
  F.blackRate = (Fw, K, T, sb, df = 1, type = "call") => { if (Fw <= 0 || K <= 0) return NaN; const v = sb * Math.sqrt(T), d1 = (Math.log(Fw / K) + 0.5 * v * v) / v, d2 = d1 - v; return type === "call" ? df * (Fw * N(d1) - K * N(d2)) : df * (K * N(-d2) - Fw * N(-d1)); };
  F.solve = (f, a, b) => { let fa = f(a); for (let i = 0; i < 200; i++) { const m = (a + b) / 2, fm = f(m); if (fa * fm <= 0) b = m; else { a = m; fa = fm; } if (b - a < 1e-12) break; } return (a + b) / 2; };
  F.normalFromBlack = (Fw, K, T, sb) => { const t = F.blackRate(Fw, K, T, sb); return F.solve((s) => F.bachelier(Fw, K, T, s) - t, 1e-7, 1); };
  F.futRateOption = (fut, Kp, T, snRate, type, tickValue = 12.5, tick = 0.005) => { const pts = F.bachelier(100 - fut, 100 - Kp, T, snRate * 100, 1, type === "call" ? "put" : "call"); return { points: pts, ticks: pts / tick, value: pts / tick * tickValue }; };

  // ---------- Change ----------
  const d1fx = (S, K, T, rd, rf, s) => (Math.log(S / K) + (rd - rf + 0.5 * s * s) * T) / (s * Math.sqrt(T));
  F.fxDelta = function (S, K, T, rd, rf, s, type, conv, pa) {
    const w = type === "call" ? 1 : -1, d1 = d1fx(S, K, T, rd, rf, s), d2 = d1 - s * Math.sqrt(T), Fw = S * Math.exp((rd - rf) * T);
    const base = pa ? w * (K / Fw) * N(w * d2) : w * N(w * d1);
    return base * (conv === "spot" ? Math.exp(-rf * T) : 1);
  };
  F.fxStrike = function (delta, S, T, rd, rf, s, type, conv, pa) {
    const Fw = S * Math.exp((rd - rf) * T), lo = Fw * Math.exp(-8 * s * Math.sqrt(T)), hi = Fw * Math.exp(8 * s * Math.sqrt(T));
    return F.solve((K) => F.fxDelta(S, K, T, rd, rf, s, type, conv, pa) - delta, lo, hi);
  };
  F.atmDNS = (S, T, rd, rf, s, pa) => S * Math.exp((rd - rf) * T) * Math.exp((pa ? -0.5 : 0.5) * s * s * T);
  F.vannaVolga = function (S, K, T, rd, rf, Ks, vols) {
    const [K1, K2, K3] = Ks, [s1, s2, s3] = vols;
    const vega = (Kx, s) => S * Math.exp(-rf * T) * n(d1fx(S, Kx, T, rd, rf, s)) * Math.sqrt(T);
    const L = Math.log, v = vega(K, s2);
    const x1 = v / vega(K1, s2) * (L(K2 / K) * L(K3 / K)) / (L(K2 / K1) * L(K3 / K1));
    const x2 = v / vega(K2, s2) * (L(K / K1) * L(K3 / K)) / (L(K2 / K1) * L(K3 / K2));
    const x3 = v / vega(K3, s2) * (L(K / K1) * L(K / K2)) / (L(K3 / K1) * L(K3 / K2));
    const bs = (Kx, s) => F.bs(S, Kx, T, rd, rf, s, "call");
    const price = bs(K, s2) + x1 * (bs(K1, s1) - bs(K1, s2)) + x2 * (bs(K2, s2) - bs(K2, s2)) + x3 * (bs(K3, s3) - bs(K3, s2));
    return { price, iv: F.solve((s) => bs(K, s) - price, 1e-4, 3) };
  };

  // ---------- Dividendes ----------
  F.pvDivs = (divs, r, T) => divs.filter((d) => d.t > 0 && d.t <= T).reduce((a, d) => a + d.D * Math.exp(-r * d.t), 0);
  F.crrDivs = function (S, K, T, r, s, divs, N_, type, american) {
    const dt = T / N_, u = Math.exp(s * Math.sqrt(dt)), d = 1 / u, p = (Math.exp(r * dt) - d) / (u - d), disc = Math.exp(-r * dt), sign = type === "call" ? 1 : -1;
    const S0 = S - F.pvDivs(divs, r, T);
    const pvRem = (t) => divs.filter((x) => x.t > t && x.t <= T).reduce((a, x) => a + x.D * Math.exp(-r * (x.t - t)), 0);
    let V = new Float64Array(N_ + 1); for (let j = 0; j <= N_; j++) V[j] = Math.max(sign * (S0 * Math.pow(u, j) * Math.pow(d, N_ - j) - K), 0);
    const ex = new Set();
    for (let i = N_ - 1; i >= 0; i--) { const pr = pvRem(i * dt); for (let j = 0; j <= i; j++) { let v = disc * (p * V[j + 1] + (1 - p) * V[j]); if (american) { const iv = sign * (S0 * Math.pow(u, j) * Math.pow(d, i - j) + pr - K); if (iv > v) { v = iv; ex.add(+(i * dt).toFixed(3)); } } V[j] = v; } }
    return { price: V[0], ex: [...ex].sort((a, b) => a - b) };
  };

  // ---------- Commodities ----------
  F.kirk = function (F1, F2, K, T, r, s1, s2, rho) {
    const a = F2 + K, b = F2 / a, s = Math.sqrt(s1 * s1 - 2 * rho * s1 * s2 * b + (s2 * b) ** 2), v = s * Math.sqrt(T);
    const d1 = (Math.log(F1 / a) + 0.5 * v * v) / v; return { price: Math.exp(-r * T) * (F1 * N(d1) - a * N(d1 - v)), vol: s };
  };
  F.samuelson = (si, s0, lam, Topt, Tfut) => { let acc = 0; const m = 400; for (let i = 0; i < m; i++) { const t = (i + 0.5) / m * Topt; const sg = si + (s0 - si) * Math.exp(-lam * (Tfut - t)); acc += sg * sg; } return Math.sqrt(acc / m); };
  F.apoLevy = function (Fw, K, T, r, s, nFix) {
    let M2 = 0; for (let i = 1; i <= nFix; i++) for (let j = 1; j <= nFix; j++) M2 += Math.exp(s * s * Math.min(i, j) * T / nFix); M2 = Fw * Fw * M2 / (nFix * nFix);
    const se = Math.sqrt(Math.log(M2 / (Fw * Fw)) / T); return { price: F.bs(Fw, K, T, r, r, se, "call"), vol: se };
  };

  // ---------- Marges ----------
  F.portValue = (pos, S, r, dv = 0, dt = 0) => pos.reduce((a, p) => a + (p.kind === "future" ? p.qty * (p.mult || 1) * (S - (p.K || 0)) : p.qty * (p.mult || 1) * F.bs(S, p.K, Math.max(p.T - dt, 1e-8), r, 0, Math.max(p.sigma + dv, 1e-4), p.kind)), 0);
  F.span = function (pos, S, r, scan, vscan, extMult = 2, extCover = 0.35) {
    const base = F.portValue(pos, S, r), rows = [];
    for (const fr of [0, 1 / 3, 2 / 3, 1]) for (const sg of fr === 0 ? [1] : [1, -1]) for (const dv of [vscan, -vscan]) { const ds = sg * fr * scan; rows.push({ dS: ds, dv, pnl: F.portValue(pos, S * (1 + ds), r, dv) - base, ext: false }); }
    for (const sg of [1, -1]) { const ds = sg * extMult * scan; rows.push({ dS: ds, dv: 0, pnl: extCover * (F.portValue(pos, S * (1 + ds), r) - base), ext: true }); }
    return { rows, margin: Math.max(0, -Math.min(...rows.map((x) => x.pnl))) };
  };

  // ---------- Backtests ----------
  F.simMarket = function (o) {
    const R = F.rng(o.seed), dt = 1 / 252, nD = Math.round(o.years * 252);
    const kj = Math.exp(o.jm + 0.5 * o.js * o.js) - 1, jvar = o.jl * (o.jm * o.jm + o.js * o.js);
    const S = [100], iv = []; let v = o.vl * o.vl;
    for (let t = 0; t < nD; t++) {
      const z1 = R.gauss(), z2 = o.rho * z1 + Math.sqrt(1 - o.rho * o.rho) * R.gauss();
      let vp = Math.max(v, 1e-6), jump = 0;
      if (R.uni() < o.jl * dt) { jump = o.jm + o.js * R.gauss(); vp += 0.04; }
      iv.push(Math.sqrt(vp + jvar) + o.vrp);
      S.push(S[t] * Math.exp((o.mu - o.jl * kj - 0.5 * vp) * dt + Math.sqrt(vp * dt) * z1 + jump));
      v = Math.max(vp + o.kappa * (o.vl * o.vl - vp) * dt + o.xi * Math.sqrt(vp * dt) * z2, 1e-6);
    }
    iv.push(Math.sqrt(v + jvar) + o.vrp);
    return { close: S, iv, source: "marché simulé" };
  };
  F.parseCSV = function (text, vrp) {
    const lines = text.trim().split(/\r?\n/); const sep = lines[0].includes(";") ? ";" : ",";
    const head = lines[0].split(sep).map((x) => x.trim().toLowerCase().replace(/"/g, ""));
    const ic = head.findIndex((h) => ["close", "adj close", "cloture", "clôture", "price", "dernier"].includes(h));
    const ii = head.findIndex((h) => ["iv", "vix", "vstoxx", "vol"].includes(h));
    const di = head.findIndex((h) => h.startsWith("date"));
    if (ic < 0) throw new Error("Colonne « close » introuvable (en-têtes trouvés : " + head.join(", ") + ")");
    const close = [], iv = [], dates = [];
    for (const l of lines.slice(1)) { const c = l.split(sep); const x = parseFloat(String(c[ic]).replace(",", ".")); if (!Number.isFinite(x)) continue; close.push(x); dates.push(di >= 0 ? c[di] : ""); iv.push(ii >= 0 ? parseFloat(String(c[ii]).replace(",", ".")) / 100 : NaN); }
    let src = "CSV : vol implicite fournie";
    if (iv.every((x) => !Number.isFinite(x))) {
      src = `CSV : vol implicite APPROCHÉE (réalisée 21 j + ${(vrp * 100).toFixed(1)} pts)`;
      for (let i = 0; i < close.length; i++) { let s = 0, k = 0; for (let j = Math.max(1, i - 20); j <= i; j++) { const lr = Math.log(close[j] / close[j - 1]); s += lr * lr; k++; } iv[i] = (k > 4 ? Math.sqrt(s / k * 252) : 0.18) + vrp; }
    } else { const m = iv.filter(Number.isFinite); const avg = m.reduce((a, b) => a + b, 0) / m.length; for (let i = 0; i < iv.length; i++) if (!Number.isFinite(iv[i])) iv[i] = avg; }
    return { close, iv, dates, source: src };
  };
  const skewVol = (iv, K, S, sk) => Math.max(iv - sk * Math.log(K / S), 0.02);
  F.STRATS = { buy_hold: "Indice seul", putwrite: "Vente de put ATM garantie (type PUT)", buywrite: "Covered call ATM (type BXM)", protective: "Indice + put 95 % (type PPUT)", collar: "Collar 95/105", short_strangle: "Short strangle 90/110 garanti" };
  F.runBacktest = function (mkt, strat, roll = 21, r = 0.02, skew = 0.15, spread = 0.005) {
    const S = mkt.close, IV = mkt.iv, nn = S.length - 1, T = roll / 252;
    if (strat === "buy_hold") return S.map((x) => 100 * x / S[0]);
    const nav = new Array(nn + 1); let legs = [], units = 0, cash = 100;
    for (let t = 0; t <= nn; t++) {
      if (t % roll === 0 && t < nn) {
        for (const [k, K, q] of legs) cash += q * (k === "call" ? Math.max(S[t] - K, 0) : Math.max(K - S[t], 0));
        const value = cash + units * S[t], stock = ["buywrite", "protective", "collar"].includes(strat);
        units = stock ? value / S[t] : 0; cash = value - units * S[t]; const no = value / S[t];
        legs = { putwrite: [["put", S[t], -no]], buywrite: [["call", S[t], -units]], protective: [["put", 0.95 * S[t], units]], collar: [["put", 0.95 * S[t], units], ["call", 1.05 * S[t], -units]], short_strangle: [["put", 0.9 * S[t], -no], ["call", 1.1 * S[t], -no]] }[strat];
        for (const [k, K, q] of legs) { const v = skewVol(IV[t], K, S[t], skew) + (q > 0 ? 0.5 : -0.5) * spread; cash -= q * F.bs(S[t], K, T, r, 0, v, k); }
      }
      cash *= Math.exp(r / 252);
      const tau = Math.max(T - (t % roll) / 252, 1e-6);
      nav[t] = cash + units * S[t] + legs.reduce((a, [k, K, q]) => a + q * F.bs(S[t], K, tau, r, 0, skewVol(IV[t], K, S[t], skew), k), 0);
    }
    return nav;
  };
  F.metrics = function (nav) {
    const rets = []; for (let i = 1; i < nav.length; i++) rets.push(Math.log(nav[i] / nav[i - 1]));
    const yrs = rets.length / 252, cagr = Math.pow(nav[nav.length - 1] / nav[0], 1 / yrs) - 1;
    const m = rets.reduce((a, b) => a + b, 0) / rets.length, sd = Math.sqrt(rets.reduce((a, b) => a + (b - m) ** 2, 0) / rets.length);
    let peak = nav[0], mdd = 0; const dd = nav.map((x) => { peak = Math.max(peak, x); const d = x / peak - 1; mdd = Math.min(mdd, d); return d; });
    return { cagr, vol: sd * Math.sqrt(252), ratio: cagr / (sd * Math.sqrt(252)), mdd, skew: rets.reduce((a, b) => a + (b - m) ** 3, 0) / rets.length / sd ** 3, worst: Math.min(...rets), dd };
  };

  // ---------- Convertible (Tsiveriotis-Fernandes) ----------
  F.convertible = function (S, T, r, s, cs, face, ratio, cpnRate, steps = 200) {
    const dt = T / steps, u = Math.exp(s * Math.sqrt(dt)), d = 1 / u, p = (Math.exp(r * dt) - d) / (u - d), cpn = cpnRate * face * dt;
    let V = [], E = [];
    for (let j = 0; j <= steps; j++) { const cv = ratio * S * Math.pow(u, j) * Math.pow(d, steps - j); V.push(Math.max(face + cpn, cv)); E.push(cv >= face + cpn ? V[j] : 0); }
    let st = null;
    for (let i = steps - 1; i >= 0; i--) {
      const nV = [], nE = [];
      for (let j = 0; j <= i; j++) {
        const Ec = Math.exp(-r * dt) * (p * E[j + 1] + (1 - p) * E[j]);
        const Dc = Math.exp(-(r + cs) * dt) * (p * (V[j + 1] - E[j + 1]) + (1 - p) * (V[j] - E[j])) + cpn;
        const cv = ratio * S * Math.pow(u, j) * Math.pow(d, i - j);
        if (cv > Ec + Dc) { nV.push(cv); nE.push(cv); } else { nV.push(Ec + Dc); nE.push(Ec); }
      }
      V = nV; E = nE; if (i === 1) st = [V.slice(), S * d, S * u];
    }
    let floor = face * Math.exp(-(r + cs) * T); for (let k = 1; k <= steps; k++) floor += cpn * Math.exp(-(r + cs) * k * dt);
    return { price: V[0], delta: (st[0][1] - st[0][0]) / (st[2] - st[1]) / ratio, floor, parity: ratio * S, premium: V[0] / (ratio * S) - 1 };
  };
})(window);
