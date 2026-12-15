/* finance.js — moteur de calcul du site (port JavaScript de la librairie Python optionslab).
   Toutes les fonctions sont pures et documentées. Conventions : T en années, taux/vols en décimal,
   vega par point de vol, theta par jour calendaire, rho par 1 % de taux. */
(function (global) {
  "use strict";
  const F = {};

  // ---------- Loi normale ----------
  // Fonction de répartition (algorithme de Hart / Graeme West, précision ~1e-14)
  F.N = function (x) {
    const z = Math.abs(x);
    let c;
    if (z > 37) c = 0;
    else {
      const e = Math.exp(-z * z / 2);
      if (z < 7.07106781186547) {
        let n = 3.52624965998911e-02 * z + 0.700383064443688;
        n = n * z + 6.37396220353165; n = n * z + 33.912866078383; n = n * z + 112.079291497871;
        n = n * z + 221.213596169931; n = n * z + 220.206867912376;
        let d = 8.83883476483184e-02 * z + 1.75566716318264;
        d = d * z + 16.064177579207; d = d * z + 86.7807322029461; d = d * z + 296.564248779674;
        d = d * z + 637.333633378831; d = d * z + 793.826512519948; d = d * z + 440.413735824752;
        c = e * n / d;
      } else {
        let d = z + 0.65; d = z + 4 / d; d = z + 3 / d; d = z + 2 / d; d = z + 1 / d;
        c = e / d / 2.506628274631;
      }
    }
    return x <= 0 ? c : 1 - c;
  };
  F.n = (x) => Math.exp(-x * x / 2) / Math.sqrt(2 * Math.PI);

  // ---------- Générateur aléatoire reproductible ----------
  F.rng = function (seed) {
    let a = (seed >>> 0) || 1;
    const uni = () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    let spare = null;
    const gauss = () => {
      if (spare !== null) { const s = spare; spare = null; return s; }
      let u, v, s;
      do { u = uni() * 2 - 1; v = uni() * 2 - 1; s = u * u + v * v; } while (s >= 1 || s === 0);
      const m = Math.sqrt(-2 * Math.log(s) / s); spare = v * m; return u * m;
    };
    return { uni, gauss };
  };

  // ---------- Black-Scholes-Merton ----------
  F.d1d2 = function (S, K, T, r, q, s) {
    const v = s * Math.sqrt(T);
    const d1 = (Math.log(S / K) + (r - q + 0.5 * s * s) * T) / v;
    return [d1, d1 - v];
  };
  F.bs = function (S, K, T, r, q, s, type) {
    if (T <= 1e-12 || s <= 1e-12) {
      const fwd = S * Math.exp(-q * Math.max(T, 0)), kd = K * Math.exp(-r * Math.max(T, 0));
      return type === "call" ? Math.max(fwd - kd, 0) : Math.max(kd - fwd, 0);
    }
    const [d1, d2] = F.d1d2(S, K, T, r, q, s);
    const dq = Math.exp(-q * T), dr = Math.exp(-r * T);
    return type === "call" ? S * dq * F.N(d1) - K * dr * F.N(d2) : K * dr * F.N(-d2) - S * dq * F.N(-d1);
  };
  F.greeks = function (S, K, T, r, q, s, type) {
    T = Math.max(T, 1e-8);
    const [d1, d2] = F.d1d2(S, K, T, r, q, s);
    const dq = Math.exp(-q * T), dr = Math.exp(-r * T), sq = Math.sqrt(T), pd = F.n(d1);
    const call = type === "call";
    const gamma = dq * pd / (S * s * sq);
    const vegaRaw = S * dq * pd * sq;
    const common = -S * dq * pd * s / (2 * sq);
    const theta = call ? common - r * K * dr * F.N(d2) + q * S * dq * F.N(d1)
                       : common + r * K * dr * F.N(-d2) - q * S * dq * F.N(-d1);
    const core = dq * pd * (2 * (r - q) * T - d2 * s * sq) / (2 * T * s * sq);
    const charm = call ? q * dq * F.N(d1) - core : -q * dq * F.N(-d1) - core;
    return {
      price: F.bs(S, K, T, r, q, s, type), d1, d2, Nd1: F.N(d1), Nd2: F.N(d2),
      delta: call ? dq * F.N(d1) : dq * (F.N(d1) - 1),
      gamma, vega: vegaRaw / 100, vegaRaw,
      theta: theta / 365, thetaYear: theta,
      rho: (call ? K * T * dr * F.N(d2) : -K * T * dr * F.N(-d2)) / 100,
      vanna: -dq * pd * d2 / s / 100,
      volga: vegaRaw * d1 * d2 / s / 1e4,
      charm: charm / 365,
      speed: -gamma / S * (1 + d1 / (s * sq)),
      probITM: call ? F.N(d2) : F.N(-d2),
    };
  };
  F.black76 = (Fw, K, T, r, s, type) => F.bs(Fw, K, T, r, r, s, type);

  // ---------- Vol implicite ----------
  F.bounds = function (S, K, T, r, q, type) {
    const Fd = S * Math.exp(-q * T), Kd = K * Math.exp(-r * T);
    return type === "call" ? [Math.max(Fd - Kd, 0), Fd] : [Math.max(Kd - Fd, 0), Kd];
  };
  F.impliedVol = function (price, S, K, T, r, q, type, log) {
    const [lo, hi] = F.bounds(S, K, T, r, q, type);
    if (price < lo - 1e-10 || price > hi + 1e-10) return { iv: NaN, error: `Prix hors des bornes d'arbitrage [${lo.toFixed(4)} ; ${hi.toFixed(4)}]`, steps: [] };
    let s = Math.min(Math.max(price / (0.4 * S * Math.sqrt(T)), 0.05), 2);
    const steps = [];
    for (let i = 0; i < 50; i++) {
      const p = F.bs(S, K, T, r, q, s, type), diff = p - price;
      const v = F.greeks(S, K, T, r, q, s, type).vegaRaw;
      steps.push({ i, sigma: s, price: p, diff, vega: v });
      if (Math.abs(diff) < 1e-10) return { iv: s, steps, method: "Newton-Raphson" };
      if (v < 1e-10) break;
      const ns = s - diff / v;
      if (!(ns > 1e-6 && ns < 5)) break;
      s = ns;
    }
    let a = 1e-6, b = 5;
    for (let i = 0; i < 200; i++) {
      const m = (a + b) / 2;
      if (F.bs(S, K, T, r, q, m, type) > price) b = m; else a = m;
      if (b - a < 1e-12) break;
    }
    return { iv: (a + b) / 2, steps, method: "bissection" };
  };

  // ---------- Arbre binomial CRR ----------
  F.crr = function (S, K, T, r, q, s, N, type, american, keepTree) {
    const dt = T / N, u = Math.exp(s * Math.sqrt(dt)), d = 1 / u;
    const p = (Math.exp((r - q) * dt) - d) / (u - d), disc = Math.exp(-r * dt);
    const sign = type === "call" ? 1 : -1;
    let V = new Float64Array(N + 1);
    for (let j = 0; j <= N; j++) V[j] = Math.max(sign * (S * Math.pow(u, j) * Math.pow(d, N - j) - K), 0);
    const tree = keepTree ? [{ S: Array.from({ length: N + 1 }, (_, j) => S * Math.pow(u, j) * Math.pow(d, N - j)), V: Array.from(V), ex: new Array(N + 1).fill(false) }] : null;
    for (let i = N - 1; i >= 0; i--) {
      const ex = [];
      for (let j = 0; j <= i; j++) {
        let v = disc * (p * V[j + 1] + (1 - p) * V[j]);
        let e = false;
        if (american) { const iv = sign * (S * Math.pow(u, j) * Math.pow(d, i - j) - K); if (iv > v) { v = iv; e = true; } }
        V[j] = v; ex.push(e);
      }
      if (keepTree) tree.unshift({ S: Array.from({ length: i + 1 }, (_, j) => S * Math.pow(u, j) * Math.pow(d, i - j)), V: Array.from(V.slice(0, i + 1)), ex });
    }
    return { price: V[0], u, d, p, tree };
  };

  // ---------- Monte-Carlo ----------
  F.gbmPaths = function (S0, T, r, q, s, steps, nPaths, seed) {
    const R = F.rng(seed), dt = T / steps, drift = (r - q - 0.5 * s * s) * dt, vol = s * Math.sqrt(dt);
    const paths = [];
    for (let k = 0; k < nPaths; k++) {
      const p = new Float64Array(steps + 1); p[0] = S0;
      for (let i = 1; i <= steps; i++) p[i] = p[i - 1] * Math.exp(drift + vol * R.gauss());
      paths.push(p);
    }
    return paths;
  };
  F.mcEuropean = function (S, K, T, r, q, s, M, type, seed) {
    const R = F.rng(seed); let sum = 0, sum2 = 0;
    const a = (r - q - 0.5 * s * s) * T, b = s * Math.sqrt(T), df = Math.exp(-r * T);
    for (let i = 0; i < M; i++) {
      const z = R.gauss();
      const ST = S * Math.exp(a + b * z);
      const x = df * (type === "call" ? Math.max(ST - K, 0) : Math.max(K - ST, 0));
      sum += x; sum2 += x * x;
    }
    const mean = sum / M, sd = Math.sqrt(Math.max(sum2 / M - mean * mean, 0));
    return { price: mean, se: sd / Math.sqrt(M) };
  };
  F.asianMC = function (S, K, T, r, q, s, nFix, M, seed) {
    const R = F.rng(seed), dt = T / nFix, drift = (r - q - 0.5 * s * s) * dt, vol = s * Math.sqrt(dt), df = Math.exp(-r * T);
    const X = new Float64Array(M), Y = new Float64Array(M);
    for (let k = 0; k < M; k++) {
      let x = S, sa = 0, sl = 0;
      for (let i = 0; i < nFix; i++) { x *= Math.exp(drift + vol * R.gauss()); sa += x; sl += Math.log(x); }
      X[k] = df * Math.max(sa / nFix - K, 0); Y[k] = df * Math.max(Math.exp(sl / nFix) - K, 0);
    }
    const n = nFix, sa = s * Math.sqrt((n + 1) * (2 * n + 1) / (6 * n * n));
    const mu = (r - q - 0.5 * s * s) * (n + 1) / (2 * n) + 0.5 * sa * sa;
    const EY = F.bs(S, K, T, r, r - mu, sa, "call");
    const mX = X.reduce((a, b) => a + b, 0) / M, mY = Y.reduce((a, b) => a + b, 0) / M;
    let cxy = 0, cyy = 0, cxx = 0;
    for (let k = 0; k < M; k++) { cxy += (X[k] - mX) * (Y[k] - mY); cyy += (Y[k] - mY) ** 2; cxx += (X[k] - mX) ** 2; }
    const bcoef = cxy / cyy;
    let s2 = 0; const adj = [];
    for (let k = 0; k < M; k++) { const v = X[k] - bcoef * (Y[k] - EY); adj.push(v); }
    const mA = mX - bcoef * (mY - EY);
    for (const v of adj) s2 += (v - mA) ** 2;
    return { plain: mX, plainSE: Math.sqrt(cxx / (M - 1) / M), cv: mA, cvSE: Math.sqrt(s2 / (M - 1) / M), geometric: EY };
  };
  F.cholesky = function (A) {
    const n = A.length, L = A.map(() => new Array(n).fill(0));
    for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) {
      let sum = A[i][j]; for (let k = 0; k < j; k++) sum -= L[i][k] * L[j][k];
      L[i][j] = i === j ? Math.sqrt(Math.max(sum, 1e-14)) : sum / L[j][j];
    }
    return L;
  };
  F.multiAssetTerminal = function (n, T, r, sig, rho, M, seed) {
    const C = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => i === j ? 1 : rho));
    const L = F.cholesky(C), R = F.rng(seed), out = [];
    for (let k = 0; k < M; k++) {
      const z = Array.from({ length: n }, () => R.gauss());
      const perf = [];
      for (let i = 0; i < n; i++) { let x = 0; for (let j = 0; j <= i; j++) x += L[i][j] * z[j];
        perf.push(Math.exp((r - 0.5 * sig * sig) * T + sig * Math.sqrt(T) * x)); }
      out.push(perf);
    }
    return out;
  };

  // ---------- Exotiques ----------
  F.digitalCash = (S, K, T, r, q, s, type) => { const [, d2] = F.d1d2(S, K, T, r, q, s); return Math.exp(-r * T) * (type === "call" ? F.N(d2) : F.N(-d2)); };
  F.barrier = function (S, K, H, T, r, q, s, type, kind) {
    const vanilla = F.bs(S, K, T, r, q, s, type), down = kind.startsWith("down"), isIn = kind.endsWith("in");
    if ((down && S <= H) || (!down && S >= H)) return isIn ? vanilla : 0;
    const b = r - q, sq = s * Math.sqrt(T), mu = (b - 0.5 * s * s) / (s * s), phi = type === "call" ? 1 : -1, eta = down ? 1 : -1;
    const x1 = Math.log(S / K) / sq + (1 + mu) * sq, x2 = Math.log(S / H) / sq + (1 + mu) * sq;
    const y1 = Math.log(H * H / (S * K)) / sq + (1 + mu) * sq, y2 = Math.log(H / S) / sq + (1 + mu) * sq;
    const dq = Math.exp((b - r) * T), dr = Math.exp(-r * T), N = F.N;
    const A = phi * S * dq * N(phi * x1) - phi * K * dr * N(phi * x1 - phi * sq);
    const B = phi * S * dq * N(phi * x2) - phi * K * dr * N(phi * x2 - phi * sq);
    const Cc = phi * S * dq * Math.pow(H / S, 2 * (mu + 1)) * N(eta * y1) - phi * K * dr * Math.pow(H / S, 2 * mu) * N(eta * y1 - eta * sq);
    const D = phi * S * dq * Math.pow(H / S, 2 * (mu + 1)) * N(eta * y2) - phi * K * dr * Math.pow(H / S, 2 * mu) * N(eta * y2 - eta * sq);
    let kin;
    if (type === "call" && down) kin = K > H ? Cc : A - B + D;
    else if (type === "call") kin = K > H ? A : B - Cc + D;
    else if (down) kin = K > H ? B - Cc + D : A;
    else kin = K > H ? A - B + D : Cc;
    kin = Math.max(kin, 0);
    return isIn ? kin : Math.max(vanilla - kin, 0);
  };
  F.lookbackCall = function (S, T, r, q, s) {
    const b = r - q, sq = s * Math.sqrt(T), k = s * s / (2 * b);
    const a1 = (b + 0.5 * s * s) * T / sq, a2 = a1 - sq, a3 = (-b + 0.5 * s * s) * T / sq;
    return S * Math.exp(-q * T) * F.N(a1) - S * Math.exp(-q * T) * k * F.N(-a1) - S * Math.exp(-r * T) * (F.N(a2) - k * F.N(-a3));
  };
  F.margrabe = function (S1, S2, T, s1, s2, rho) {
    const s = Math.sqrt(s1 * s1 + s2 * s2 - 2 * rho * s1 * s2), d1 = (Math.log(S2 / S1) + 0.5 * s * s * T) / (s * Math.sqrt(T));
    return { price: S2 * F.N(d1) - S1 * F.N(d1 - s * Math.sqrt(T)), vol: s };
  };
  F.quanto = function (S, K, T, rd, rf, sS, sX, rho, q) {
    const Fq = S * Math.exp((rf - q - rho * sS * sX) * T);
    return { price: F.bs(Fq, K, T, rd, rd, sS, "call"), forward: Fq };
  };
  F.chooser = (S, K, T, t, r, q, s) => { const tau = T - t; return F.bs(S, K, T, r, q, s, "call") + F.bs(S * Math.exp(-q * tau), K * Math.exp(-r * tau), t, r, q, s, "put"); };
  F.autocallMC = function (o) {
    const { T, r, q, sigma, coupon, cpnBarrier, acLevel, pdi, M, seed, memory } = o;
    const nObs = Math.round(T), R = F.rng(seed), dt = 1, drift = (r - q - 0.5 * sigma * sigma) * dt, vol = sigma;
    let pv = 0, lossCount = 0, life = 0; const callCount = new Array(nObs).fill(0); const payoffs = [];
    for (let k = 0; k < M; k++) {
      let x = 1, missed = 0, v = 0, done = false;
      for (let j = 1; j <= nObs; j++) {
        x *= Math.exp(drift + vol * R.gauss());
        const df = Math.exp(-r * j);
        if (cpnBarrier !== null && x >= cpnBarrier) { v += coupon * 100 * (1 + (memory ? missed : 0)) * df; missed = 0; }
        else if (cpnBarrier !== null) missed++;
        if (x >= acLevel) { v += (cpnBarrier === null ? 100 + coupon * 100 * j : 100) * df; callCount[j - 1]++; life += j; done = true; break; }
        if (j === nObs) { life += nObs; if (x >= pdi) v += 100 * df; else { v += 100 * x * df; lossCount++; } }
      }
      pv += v; payoffs.push(v);
    }
    return { price: pv / M, callProb: callCount.map((c) => c / M), life: life / M, lossProb: lossCount / M };
  };

  // ---------- Volatilité ----------
  F.svi = (k, a, b, rho, m, s) => a + b * (rho * (k - m) + Math.sqrt((k - m) ** 2 + s * s));
  F.sviG = function (k, a, b, rho, m, s) {
    const x = k - m, sq = Math.sqrt(x * x + s * s), w = a + b * (rho * x + sq), w1 = b * (rho + x / sq), w2 = b * s * s / sq ** 3;
    return (1 - k * w1 / (2 * w)) ** 2 - w1 * w1 / 4 * (1 / w + 0.25) + w2 / 2;
  };
  F.varSwapStrike = function (S, T, r, q, volFn) {
    const Fw = S * Math.exp((r - q) * T), n = 1500; let integ = 0, prev = null;
    for (let i = 0; i <= n; i++) {
      const K = Fw * (0.05 + (5 - 0.05) * i / n), v = volFn(K);
      const otm = K < Fw ? F.bs(S, K, T, r, q, v, "put") : F.bs(S, K, T, r, q, v, "call");
      const y = otm / (K * K);
      if (prev) integ += 0.5 * (y + prev.y) * (K - prev.K);
      prev = { K, y };
    }
    return Math.sqrt(2 * Math.exp(r * T) / T * integ);
  };

  // ---------- Modèles ----------
  // Nombres complexes minimalistes
  const cx = (re, im = 0) => ({ re, im });
  const add = (a, b) => cx(a.re + b.re, a.im + b.im), sub = (a, b) => cx(a.re - b.re, a.im - b.im);
  const mul = (a, b) => cx(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re);
  const div = (a, b) => { const d = b.re * b.re + b.im * b.im; return cx((a.re * b.re + a.im * b.im) / d, (a.im * b.re - a.re * b.im) / d); };
  const cexp = (a) => { const e = Math.exp(a.re); return cx(e * Math.cos(a.im), e * Math.sin(a.im)); };
  const clog = (a) => cx(Math.log(Math.hypot(a.re, a.im)), Math.atan2(a.im, a.re));
  const csqrt = (a) => { const m = Math.hypot(a.re, a.im); const re = Math.sqrt((m + a.re) / 2); const im = Math.sign(a.im || 1) * Math.sqrt(Math.max((m - a.re) / 2, 0)); return cx(re, im); };
  const sc = (a, k) => cx(a.re * k, a.im * k);
  F.heston = function (S, K, T, r, q, v0, kappa, theta, xi, rho, type) {
    const lnS = Math.log(S), lnK = Math.log(K);
    function cf(u, j) {
      const b = j === 1 ? kappa - rho * xi : kappa, uj = j === 1 ? 0.5 : -0.5;
      const iu = cx(0, u);
      const t1 = sub(sc(iu, rho * xi), cx(b));
      const d = csqrt(sub(mul(t1, t1), sc(sub(sc(iu, 2 * uj), cx(u * u)), xi * xi)));
      const bm = sub(cx(b), sc(iu, rho * xi));
      const g = div(sub(bm, d), add(bm, d));
      const edt = cexp(sc(d, -T));
      const C = add(sc(iu, (r - q) * T), sc(sub(sc(sub(bm, d), T), sc(clog(div(sub(cx(1), mul(g, edt)), sub(cx(1), g))), 2)), kappa * theta / (xi * xi)));
      const D = mul(sc(sub(bm, d), 1 / (xi * xi)), div(sub(cx(1), edt), sub(cx(1), mul(g, edt))));
      return cexp(add(add(C, sc(D, v0)), sc(iu, lnS)));
    }
    function P(j) {
      // Règle du point milieu (évite la singularité numérique en u = 0)
      let sum = 0; const n = 2000, umax = 200, h = umax / n;
      for (let i = 0; i < n; i++) {
        const u = (i + 0.5) * h;
        sum += div(mul(cexp(cx(0, -u * lnK)), cf(u, j)), cx(0, u)).re;
      }
      return 0.5 + sum * h / Math.PI;
    }
    const call = S * Math.exp(-q * T) * P(1) - K * Math.exp(-r * T) * P(2);
    return type === "call" ? call : call - S * Math.exp(-q * T) + K * Math.exp(-r * T);
  };
  F.merton = function (S, K, T, r, q, s, lam, mj, sj, type) {
    const k = Math.exp(mj + 0.5 * sj * sj) - 1, lp = lam * (1 + k);
    let tot = 0, fact = 1;
    for (let n = 0; n < 60; n++) {
      if (n > 0) fact *= n;
      const rn = r - lam * k + n * Math.log(1 + k) / T, sn = Math.sqrt(s * s + n * sj * sj / T);
      tot += Math.exp(-lp * T) * Math.pow(lp * T, n) / fact * F.bs(S, K, T, rn, q, sn, type);
    }
    return tot;
  };
  F.sabr = function (Fw, K, T, alpha, beta, rho, nu) {
    if (Math.abs(Fw - K) < 1e-10) {
      const Fb = Math.pow(Fw, 1 - beta);
      return alpha / Fb * (1 + ((1 - beta) ** 2 / 24 * alpha * alpha / (Fb * Fb) + rho * beta * nu * alpha / (4 * Fb) + (2 - 3 * rho * rho) / 24 * nu * nu) * T);
    }
    const lfk = Math.log(Fw / K), fkb = Math.pow(Fw * K, (1 - beta) / 2), z = nu / alpha * fkb * lfk;
    const x = Math.log((Math.sqrt(1 - 2 * rho * z + z * z) + z - rho) / (1 - rho));
    const pre = alpha / (fkb * (1 + (1 - beta) ** 2 / 24 * lfk * lfk + (1 - beta) ** 4 / 1920 * lfk ** 4));
    return pre * z / x * (1 + ((1 - beta) ** 2 / 24 * alpha * alpha / (fkb * fkb) + rho * beta * nu * alpha / (4 * fkb) + (2 - 3 * rho * rho) / 24 * nu * nu) * T);
  };

  // ---------- Couverture ----------
  F.simulateHedge = function (o) {
    // o: S0,K,T,r,q,sigI,sigR,n,pos(+1 long option/-1 short),type,tcBps,seed,mu
    const R = F.rng(o.seed), dt = o.T / o.n, path = [o.S0];
    for (let i = 1; i <= o.n; i++) path.push(path[i - 1] * Math.exp(((o.mu || 0) - o.q - 0.5 * o.sigR * o.sigR) * dt + o.sigR * Math.sqrt(dt) * R.gauss()));
    const V0 = F.bs(o.S0, o.K, o.T, o.r, o.q, o.sigI, o.type);
    let d = F.greeks(o.S0, o.K, o.T, o.r, o.q, o.sigI, o.type).delta;
    let shares = -o.pos * d, cash = -o.pos * V0 - shares * o.S0 - (o.tcBps || 0) * 1e-4 * Math.abs(shares) * o.S0;
    const rows = [{ day: 0, S: o.S0, delta: d, trade: shares, shares, pnl: 0 }];
    for (let i = 1; i <= o.n; i++) {
      cash *= Math.exp(o.r * dt);
      cash += shares * path[i - 1] * (Math.exp(o.q * dt) - 1);
      const tau = o.T - i * dt;
      let trade = 0;
      if (tau > 1e-10) {
        d = F.greeks(path[i], o.K, tau, o.r, o.q, o.sigI, o.type).delta;
        const ns = -o.pos * d; trade = ns - shares;
        cash -= trade * path[i] + (o.tcBps || 0) * 1e-4 * Math.abs(trade) * path[i];
        shares = ns;
      }
      const optV = tau > 1e-10 ? F.bs(path[i], o.K, tau, o.r, o.q, o.sigI, o.type) : (o.type === "call" ? Math.max(path[i] - o.K, 0) : Math.max(o.K - path[i], 0));
      rows.push({ day: i, S: path[i], delta: tau > 1e-10 ? d : NaN, trade, shares, pnl: o.pos * optV + shares * path[i] + cash });
    }
    return { path, rows, pnl: rows[rows.length - 1].pnl, premium: V0 };
  };

  // ---------- Stratégies ----------
  // Une jambe : {kind:'call'|'put'|'stock', qty, K, T, sigma}
  F.legValue = function (leg, S, t, r, q, dvol) {
    if (leg.kind === "stock") return leg.qty * S;
    const tau = Math.max(leg.T - t, 0);
    return leg.qty * F.bs(S, leg.K, tau, r, q, Math.max(leg.sigma + (dvol || 0), 0.001), leg.kind);
  };
  F.legPayoff = (leg, ST) => leg.kind === "stock" ? leg.qty * ST : leg.qty * (leg.kind === "call" ? Math.max(ST - leg.K, 0) : Math.max(leg.K - ST, 0));
  F.stratGreeks = function (legs, S, t, r, q) {
    const g = { delta: 0, gamma: 0, vega: 0, theta: 0, rho: 0, vanna: 0, volga: 0 };
    for (const l of legs) {
      if (l.kind === "stock") { g.delta += l.qty; continue; }
      const G = F.greeks(S, l.K, Math.max(l.T - t, 1e-6), r, q, l.sigma, l.kind);
      for (const k in g) g[k] += l.qty * G[k];
    }
    return g;
  };
  const C = (qty, K, T, s) => ({ kind: "call", qty, K, T, sigma: s }), P = (qty, K, T, s) => ({ kind: "put", qty, K, T, sigma: s }), STK = (qty) => ({ kind: "stock", qty, K: 0, T: 0, sigma: 0 });
  const mk = (name, group, view, desc, fn) => ({ name, group, view, desc, fn });
  F.CATALOG = {
    long_call: mk("Achat de call", "Base", "haussier", "Pari directionnel à perte limitée à la prime.", (k, T, s) => [C(1, k(0), T, s)]),
    short_call: mk("Vente de call", "Base", "short vol", "Encaisse la prime ; risque illimité à la hausse.", (k, T, s) => [C(-1, k(1), T, s)]),
    long_put: mk("Achat de put", "Base", "baissier", "Pari baissier ou assurance.", (k, T, s) => [P(1, k(0), T, s)]),
    short_put: mk("Vente de put", "Base", "haussier", "« Je veux bien acheter à K − prime ».", (k, T, s) => [P(-1, k(-1), T, s)]),
    covered_call: mk("Covered call", "Couverture", "short vol", "Action + call OTM vendu.", (k, T, s) => [STK(1), C(-1, k(1), T, s)]),
    covered_put: mk("Covered put", "Couverture", "baissier", "Vente à découvert + put OTM vendu.", (k, T, s) => [STK(-1), P(-1, k(-1), T, s)]),
    protective_put: mk("Protective put", "Couverture", "couverture", "Action + put acheté (assurance).", (k, T, s) => [STK(1), P(1, k(-1), T, s)]),
    protective_call: mk("Protective call", "Couverture", "couverture", "Vente à découvert + call acheté.", (k, T, s) => [STK(-1), C(1, k(1), T, s)]),
    collar: mk("Collar (tunnel)", "Couverture", "couverture", "Action + put acheté + call vendu.", (k, T, s) => [STK(1), P(1, k(-1), T, s), C(-1, k(1), T, s)]),
    bull_call_spread: mk("Bull call spread", "Spreads", "haussier", "Call K1 acheté, call K2 vendu (débit).", (k, T, s) => [C(1, k(0), T, s), C(-1, k(1), T, s)]),
    bear_call_spread: mk("Bear call spread", "Spreads", "baissier", "Call K1 vendu, call K2 acheté (crédit).", (k, T, s) => [C(-1, k(0), T, s), C(1, k(1), T, s)]),
    bull_put_spread: mk("Bull put spread", "Spreads", "haussier", "Put K2 vendu, put K1 acheté (crédit).", (k, T, s) => [P(-1, k(0), T, s), P(1, k(-1), T, s)]),
    bear_put_spread: mk("Bear put spread", "Spreads", "baissier", "Put K2 acheté, put K1 vendu (débit).", (k, T, s) => [P(1, k(0), T, s), P(-1, k(-1), T, s)]),
    synthetic_long_forward: mk("Forward synthétique long", "Synthétiques", "haussier", "Call acheté + put vendu même strike.", (k, T, s) => [C(1, k(0), T, s), P(-1, k(0), T, s)]),
    synthetic_short_forward: mk("Forward synthétique court", "Synthétiques", "baissier", "Call vendu + put acheté.", (k, T, s) => [C(-1, k(0), T, s), P(1, k(0), T, s)]),
    risk_reversal_long: mk("Risk reversal long", "Synthétiques", "haussier", "Call OTM acheté, put OTM vendu.", (k, T, s) => [C(1, k(1), T, s), P(-1, k(-1), T, s)]),
    risk_reversal_short: mk("Risk reversal court", "Synthétiques", "baissier", "Put OTM acheté, call OTM vendu.", (k, T, s) => [C(-1, k(1), T, s), P(1, k(-1), T, s)]),
    long_straddle: mk("Long straddle", "Volatilité", "long vol", "Call + put ATM achetés.", (k, T, s) => [C(1, k(0), T, s), P(1, k(0), T, s)]),
    short_straddle: mk("Short straddle", "Volatilité", "short vol", "Call + put ATM vendus.", (k, T, s) => [C(-1, k(0), T, s), P(-1, k(0), T, s)]),
    long_strangle: mk("Long strangle", "Volatilité", "long vol", "Put OTM + call OTM achetés.", (k, T, s) => [C(1, k(1), T, s), P(1, k(-1), T, s)]),
    short_strangle: mk("Short strangle", "Volatilité", "short vol", "Put OTM + call OTM vendus.", (k, T, s) => [C(-1, k(1), T, s), P(-1, k(-1), T, s)]),
    long_guts: mk("Long guts", "Volatilité", "long vol", "Call ITM + put ITM achetés.", (k, T, s) => [C(1, k(-1), T, s), P(1, k(1), T, s)]),
    short_guts: mk("Short guts", "Volatilité", "short vol", "Call ITM + put ITM vendus.", (k, T, s) => [C(-1, k(-1), T, s), P(-1, k(1), T, s)]),
    strap: mk("Strap", "Volatilité", "long vol", "2 calls + 1 put ATM.", (k, T, s) => [C(2, k(0), T, s), P(1, k(0), T, s)]),
    strip: mk("Strip", "Volatilité", "long vol", "1 call + 2 puts ATM.", (k, T, s) => [C(1, k(0), T, s), P(2, k(0), T, s)]),
    call_ratio_backspread: mk("Call ratio backspread", "Ratios", "long vol", "1 call vendu, 2 calls plus hauts achetés.", (k, T, s) => [C(-1, k(0), T, s), C(2, k(1), T, s)]),
    put_ratio_backspread: mk("Put ratio backspread", "Ratios", "long vol", "1 put vendu, 2 puts plus bas achetés.", (k, T, s) => [P(-1, k(0), T, s), P(2, k(-1), T, s)]),
    ratio_call_spread: mk("Ratio call spread", "Ratios", "short vol", "1 call acheté, 2 calls plus hauts vendus.", (k, T, s) => [C(1, k(0), T, s), C(-2, k(1), T, s)]),
    ratio_put_spread: mk("Ratio put spread", "Ratios", "short vol", "1 put acheté, 2 puts plus bas vendus.", (k, T, s) => [P(1, k(0), T, s), P(-2, k(-1), T, s)]),
    bull_call_ladder: mk("Bull call ladder", "Ratios", "short vol", "+1 / −1 / −1 calls croissants.", (k, T, s) => [C(1, k(0), T, s), C(-1, k(1), T, s), C(-1, k(2), T, s)]),
    bear_put_ladder: mk("Bear put ladder", "Ratios", "short vol", "+1 / −1 / −1 puts décroissants.", (k, T, s) => [P(1, k(0), T, s), P(-1, k(-1), T, s), P(-1, k(-2), T, s)]),
    long_call_butterfly: mk("Long call butterfly", "Papillons & condors", "short vol", "+1 / −2 / +1.", (k, T, s) => [C(1, k(-1), T, s), C(-2, k(0), T, s), C(1, k(1), T, s)]),
    short_call_butterfly: mk("Short call butterfly", "Papillons & condors", "long vol", "−1 / +2 / −1.", (k, T, s) => [C(-1, k(-1), T, s), C(2, k(0), T, s), C(-1, k(1), T, s)]),
    long_put_butterfly: mk("Long put butterfly", "Papillons & condors", "short vol", "Même profil en puts.", (k, T, s) => [P(1, k(-1), T, s), P(-2, k(0), T, s), P(1, k(1), T, s)]),
    iron_butterfly_short: mk("Iron butterfly vendeur", "Papillons & condors", "short vol", "Short straddle + ailes achetées.", (k, T, s) => [P(1, k(-1), T, s), P(-1, k(0), T, s), C(-1, k(0), T, s), C(1, k(1), T, s)]),
    iron_butterfly_long: mk("Iron butterfly acheteur", "Papillons & condors", "long vol", "Long straddle financé par les ailes.", (k, T, s) => [P(-1, k(-1), T, s), P(1, k(0), T, s), C(1, k(0), T, s), C(-1, k(1), T, s)]),
    long_call_condor: mk("Long call condor", "Papillons & condors", "short vol", "+K1 −K2 −K3 +K4.", (k, T, s) => [C(1, k(-2), T, s), C(-1, k(-1), T, s), C(-1, k(1), T, s), C(1, k(2), T, s)]),
    short_call_condor: mk("Short call condor", "Papillons & condors", "long vol", "−K1 +K2 +K3 −K4.", (k, T, s) => [C(-1, k(-2), T, s), C(1, k(-1), T, s), C(1, k(1), T, s), C(-1, k(2), T, s)]),
    iron_condor_short: mk("Iron condor vendeur", "Papillons & condors", "short vol", "Bull put spread + bear call spread.", (k, T, s) => [P(1, k(-2), T, s), P(-1, k(-1), T, s), C(-1, k(1), T, s), C(1, k(2), T, s)]),
    iron_condor_long: mk("Iron condor acheteur", "Papillons & condors", "long vol", "Inverse : gagne si cassure.", (k, T, s) => [P(-1, k(-2), T, s), P(1, k(-1), T, s), C(1, k(1), T, s), C(-1, k(2), T, s)]),
    long_box: mk("Long box", "Arbitrage", "couverture", "Zéro-coupon de nominal K2 − K1.", (k, T, s) => [C(1, k(-1), T, s), C(-1, k(1), T, s), P(1, k(1), T, s), P(-1, k(-1), T, s)]),
    conversion: mk("Conversion", "Arbitrage", "couverture", "Action + put − call = K certain.", (k, T, s) => [STK(1), P(1, k(0), T, s), C(-1, k(0), T, s)]),
    reversal: mk("Reversal", "Arbitrage", "couverture", "−action + call − put.", (k, T, s) => [STK(-1), C(1, k(0), T, s), P(-1, k(0), T, s)]),
    seagull_bullish: mk("Seagull haussier", "Seagulls", "haussier", "Put vendu finance un call spread.", (k, T, s) => [P(-1, k(-1), T, s), C(1, k(0), T, s), C(-1, k(1), T, s)]),
    seagull_bearish: mk("Seagull baissier", "Seagulls", "baissier", "Call vendu finance un put spread.", (k, T, s) => [C(-1, k(1), T, s), P(1, k(0), T, s), P(-1, k(-1), T, s)]),
    calendar_call_spread: mk("Calendar call (long)", "Calendaires", "short vol", "Vend court terme, achète long terme.", (k, T, s) => [C(-1, k(0), T, s), C(1, k(0), 2 * T, s)]),
    calendar_call_short: mk("Calendar call (short)", "Calendaires", "long vol", "Achète court terme, vend long terme.", (k, T, s) => [C(1, k(0), T, s), C(-1, k(0), 2 * T, s)]),
    diagonal_call_spread: mk("Diagonal call", "Calendaires", "haussier", "Calendaire à strikes différents.", (k, T, s) => [C(-1, k(1), T, s), C(1, k(0), 2 * T, s)]),
    // Rares
    jade_lizard: mk("Jade lizard", "Rares", "haussier", "Put vendu + call spread vendu : sans risque à la hausse si crédit ≥ largeur.", (k, T, s) => [P(-1, k(-0.5), T, s), C(-1, k(1), T, s), C(1, k(1.4), T, s)]),
    twisted_sister: mk("Twisted sister", "Rares", "baissier", "Call vendu + put spread vendu.", (k, T, s) => [C(-1, k(0.5), T, s), P(-1, k(-1), T, s), P(1, k(-1.5), T, s)]),
    big_lizard: mk("Big lizard", "Rares", "short vol", "Short straddle + call OTM acheté.", (k, T, s) => [C(-1, k(0), T, s), P(-1, k(0), T, s), C(1, k(2), T, s)]),
    broken_wing_butterfly: mk("Broken-wing butterfly", "Rares", "haussier", "Papillon à aile décalée, souvent à crédit.", (k, T, s) => [C(1, k(-1), T, s), C(-2, k(0), T, s), C(1, k(2), T, s)]),
    christmas_tree_call: mk("Christmas tree", "Rares", "haussier", "+1 / −3 / +2 calls.", (k, T, s) => [C(1, k(-1), T, s), C(-3, k(1), T, s), C(2, k(2), T, s)]),
    zebra_call: mk("ZEBRA", "Rares", "haussier", "2 calls ITM achetés, 1 ATM vendu : delta ≈ 1.", (k, T, s) => [C(2, k(-2), T, s), C(-1, k(0), T, s)]),
    batman: mk("Batman", "Rares", "short vol", "Double ratio : deux oreilles de gain.", (k, T, s) => [P(1, k(-1), T, s), P(-2, k(-2), T, s), C(1, k(1), T, s), C(-2, k(2), T, s)]),
    double_diagonal: mk("Double diagonal", "Rares", "short vol", "Strangle court vendu + strangle long acheté.", (k, T, s) => [P(-1, k(-1), T, s), C(-1, k(1), T, s), P(1, k(-2), 2 * T, s), C(1, k(2), 2 * T, s)]),
    ratio_calendar: mk("Ratio calendar", "Rares", "short vol", "2 calls courts vendus, 1 call long acheté.", (k, T, s) => [C(-2, k(1), T, s), C(1, k(1), 2 * T, s)]),
    jelly_roll: mk("Jelly roll", "Rares", "couverture", "Forward synthétique court T1 + long T2.", (k, T, s) => [C(-1, k(0), T, s), P(1, k(0), T, s), C(1, k(0), 2 * T, s), P(-1, k(0), 2 * T, s)]),
    put_1x2_spread: mk("Put spread 1x2", "Rares", "haussier", "1 put ATM acheté, 2 puts OTM vendus.", (k, T, s) => [P(1, k(0), T, s), P(-2, k(-2), T, s)]),
    synthetic_covered_call: mk("Covered call synthétique", "Rares", "haussier", "Short put = covered call.", (k, T, s) => [P(-1, k(0), T, s)]),
    put_spread_collar: mk("Put spread collar", "Rares", "couverture", "Action + put spread acheté + call vendu.", (k, T, s) => [STK(1), P(1, k(-1), T, s), P(-1, k(-3), T, s), C(-1, k(2), T, s)]),
  };
  F.buildStrategy = function (key, S0, w, T, sigma) {
    const k = (m) => Math.round(S0 * (1 + m * w) * 1e4) / 1e4;
    return F.CATALOG[key].fn(k, T, sigma).map((l) => Object.assign({}, l));
  };
  F.analyzeStrategy = function (legs, S0, r, q) {
    const premium = legs.reduce((a, l) => a + F.legValue(l, S0, 0, r, q), 0);
    const opts = legs.filter((l) => l.kind !== "stock");
    const Tmin = opts.length ? Math.min(...opts.map((l) => l.T)) : 0;
    const sameT = opts.every((l) => Math.abs(l.T - Tmin) < 1e-12);
    const pnlAt = (x) => sameT ? legs.reduce((a, l) => a + F.legPayoff(l, x), 0) - premium : legs.reduce((a, l) => a + F.legValue(l, x, Tmin, r, q), 0) - premium;
    const xs = [], ys = []; const lo = 0.01 * S0, hi = 3 * S0, n = 6000;
    for (let i = 0; i <= n; i++) { const x = lo + (hi - lo) * i / n; xs.push(x); ys.push(pnlAt(x)); }
    const be = [];
    for (let i = 0; i < n; i++) if (ys[i] === 0 || ys[i] * ys[i + 1] < 0) be.push(xs[i] - ys[i] * (xs[i + 1] - xs[i]) / (ys[i + 1] - ys[i]));
    const slopeHi = (ys[n] - ys[n - 1]) / (xs[n] - xs[n - 1]);
    const ymax = Math.max(...ys), ymin = Math.min(...ys);
    return { premium, breakevens: be, maxProfit: slopeHi > 1e-6 ? Infinity : ymax, maxLoss: slopeHi < -1e-6 ? -Infinity : ymin, Tmin, sameT, greeks: F.stratGreeks(legs, S0, 0, r, q) };
  };

  // ---------- Book ----------
  F.bookValue = function (pos, S, r, q, dvol, dt) {
    return pos.reduce((a, p) => a + (p.kind === "stock" ? p.qty * S : p.qty * (p.mult || 100) * F.bs(S, p.K, Math.max(p.T - (dt || 0), 1e-10), r, q, Math.max(p.sigma + (dvol || 0), 0.001), p.kind)), 0);
  };
  F.bookGreeks = function (pos, S, r, q) {
    const g = { delta: 0, gamma: 0, vega: 0, theta: 0, rho: 0, vanna: 0, volga: 0 };
    for (const p of pos) {
      if (p.kind === "stock") { g.delta += p.qty; continue; }
      const G = F.greeks(S, p.K, p.T, r, q, p.sigma, p.kind), m = p.qty * (p.mult || 100);
      for (const k in g) g[k] += m * G[k];
    }
    return g;
  };

  // ---------- Formatage ----------
  F.fmt = function (x, d = 2) {
    if (x === Infinity) return "illimité"; if (x === -Infinity) return "illimitée";
    if (x === null || x === undefined || Number.isNaN(x)) return "—";
    return x.toLocaleString("fr-FR", { minimumFractionDigits: d, maximumFractionDigits: d });
  };
  F.pct = (x, d = 2) => F.fmt(100 * x, d) + " %";
  F.sgn = (x, d = 2) => (x > 0 ? "+" : x < 0 ? "−" : "") + F.fmt(Math.abs(x), d);

  global.F = F;
})(typeof window !== "undefined" ? window : globalThis);
if (typeof module !== "undefined") module.exports = globalThis.F;
