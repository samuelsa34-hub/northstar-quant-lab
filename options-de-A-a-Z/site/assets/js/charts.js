/* charts.js — petits graphiques interactifs (d3) : lignes, barres, histogrammes, heatmaps.
   Tous les graphiques sont responsives, ont un curseur/infobulle au survol (ou au toucher). */
(function (global) {
  "use strict";
  const PALETTE = ["#257de0", "#f47230", "#00a07e", "#d99000", "#d6589b", "#6a4ce2", "#e04848", "#008a17"];
  const fr = (x, d = 2) => (x === null || x === undefined || Number.isNaN(x)) ? "—" : x.toLocaleString("fr-FR", { minimumFractionDigits: d, maximumFractionDigits: d });

  function frame(el, cfg) {
    el.innerHTML = "";
    el.classList.add("chart");
    const W = Math.max(el.clientWidth || 600, 260);
    const H = cfg.height || Math.max(240, Math.min(380, W * 0.55));
    const m = { top: cfg.title ? 34 : 14, right: 16, bottom: cfg.xLabel ? 46 : 30, left: cfg.yLabel ? 62 : 50 };
    const svg = d3.select(el).append("svg").attr("viewBox", `0 0 ${W} ${H}`).attr("width", "100%").attr("height", H).attr("role", "img")
      .attr("aria-label", cfg.title || "graphique");
    if (cfg.title) svg.append("text").attr("x", m.left).attr("y", 20).attr("class", "ch-title").text(cfg.title);
    const tip = d3.select(el).append("div").attr("class", "ch-tip").style("opacity", 0);
    return { svg, W, H, m, iw: W - m.left - m.right, ih: H - m.top - m.bottom, tip };
  }
  function axes(f, x, y, cfg) {
    const g = f.svg.append("g").attr("transform", `translate(${f.m.left},${f.m.top})`);
    g.append("g").attr("class", "ch-grid").call(d3.axisLeft(y).ticks(5).tickSize(-f.iw).tickFormat(""));
    g.append("g").attr("class", "ch-axis").attr("transform", `translate(0,${f.ih})`).call(d3.axisBottom(x).ticks(Math.max(3, Math.floor(f.iw / 90))).tickFormat(cfg.xFmt || ((v) => fr(v, Math.abs(v) < 10 && v % 1 ? 2 : 0))));
    g.append("g").attr("class", "ch-axis").call(d3.axisLeft(y).ticks(5).tickFormat(cfg.yFmt || ((v) => fr(v, Math.abs(v) < 1 && v !== 0 ? 3 : Math.abs(v) < 10 ? 2 : 0))));
    if (cfg.xLabel) f.svg.append("text").attr("class", "ch-label").attr("x", f.m.left + f.iw / 2).attr("y", f.H - 8).attr("text-anchor", "middle").text(cfg.xLabel);
    if (cfg.yLabel) f.svg.append("text").attr("class", "ch-label").attr("transform", `translate(14,${f.m.top + f.ih / 2}) rotate(-90)`).attr("text-anchor", "middle").text(cfg.yLabel);
    return g;
  }
  function legend(el, series) {
    if (series.length < 2) return;
    const lg = d3.select(el).insert("div", ":first-child").attr("class", "ch-legend");
    series.forEach((s, i) => {
      const it = lg.append("span").attr("class", "ch-leg-item");
      it.append("i").style("background", s.color || PALETTE[i % PALETTE.length]).classed("dash", !!s.dash);
      it.append("span").text(s.name);
    });
  }

  // Ligne(s) : cfg = {series:[{name,x,y,color,dash,width}], xLabel,yLabel,title, vlines:[{x,label,color}], hlines:[{y,label}], points:[{x,y,label,color}], zeroFill:bool}
  function line(el, cfg) {
    const f = frame(el, cfg);
    const all = cfg.series.flatMap((s) => s.y.filter((v) => Number.isFinite(v)));
    const xs = cfg.series.flatMap((s) => s.x);
    let [y0, y1] = d3.extent(all.concat(cfg.yInclude || []));
    if (y0 === y1) { y0 -= 1; y1 += 1; }
    const pad = (y1 - y0) * 0.08;
    const x = d3.scaleLinear().domain(cfg.xDomain || d3.extent(xs)).range([0, f.iw]);
    const y = d3.scaleLinear().domain(cfg.yDomain || [y0 - pad, y1 + pad]).nice().range([f.ih, 0]);
    const g = axes(f, x, y, cfg);
    if (y.domain()[0] < 0 && y.domain()[1] > 0) g.append("line").attr("class", "ch-zero").attr("x1", 0).attr("x2", f.iw).attr("y1", y(0)).attr("y2", y(0));
    (cfg.vlines || []).forEach((v) => {
      if (v.x < x.domain()[0] || v.x > x.domain()[1]) return;
      g.append("line").attr("class", "ch-ref").attr("x1", x(v.x)).attr("x2", x(v.x)).attr("y1", 0).attr("y2", f.ih).style("stroke", v.color || null);
      if (v.label) g.append("text").attr("class", "ch-reflabel").attr("x", x(v.x) + 4).attr("y", 12).text(v.label);
    });
    (cfg.hlines || []).forEach((h) => {
      g.append("line").attr("class", "ch-ref").attr("x1", 0).attr("x2", f.iw).attr("y1", y(h.y)).attr("y2", y(h.y));
      if (h.label) g.append("text").attr("class", "ch-reflabel").attr("x", 4).attr("y", y(h.y) - 4).text(h.label);
    });
    const defs = f.svg.append("defs");
    cfg.series.forEach((s, i) => {
      const col = s.color || PALETTE[i % PALETTE.length];
      const ln = d3.line().defined((d) => Number.isFinite(d[1])).x((d) => x(d[0])).y((d) => y(d[1]));
      const data = s.x.map((xx, k) => [xx, s.y[k]]);
      if (cfg.zeroFill && i === 0 && y.domain()[0] < 0 && y.domain()[1] > 0) {
        const id = "clip" + Math.random().toString(36).slice(2);
        defs.append("clipPath").attr("id", id + "p").append("rect").attr("x", 0).attr("y", 0).attr("width", f.iw).attr("height", y(0));
        defs.append("clipPath").attr("id", id + "n").append("rect").attr("x", 0).attr("y", y(0)).attr("width", f.iw).attr("height", f.ih - y(0));
        const area = d3.area().defined((d) => Number.isFinite(d[1])).x((d) => x(d[0])).y0(y(0)).y1((d) => y(d[1]));
        g.append("path").attr("d", area(data)).attr("fill", "#00a07e").attr("opacity", 0.12).attr("clip-path", `url(#${id}p)`);
        g.append("path").attr("d", area(data)).attr("fill", "#e04848").attr("opacity", 0.12).attr("clip-path", `url(#${id}n)`);
      }
      g.append("path").attr("d", ln(data)).attr("fill", "none").attr("stroke", col).attr("stroke-width", s.width || 2)
        .attr("stroke-dasharray", s.dash ? "6 4" : null).attr("opacity", s.opacity || 1);
    });
    (cfg.points || []).forEach((p) => {
      g.append("circle").attr("cx", x(p.x)).attr("cy", y(p.y)).attr("r", 5).attr("fill", p.color || "#14202e").attr("stroke", "#fff").attr("stroke-width", 2);
      if (p.label) g.append("text").attr("class", "ch-reflabel").attr("x", x(p.x) + 8).attr("y", y(p.y) - 8).text(p.label);
    });
    // Crosshair + infobulle
    const cross = g.append("line").attr("class", "ch-cross").attr("y1", 0).attr("y2", f.ih).style("opacity", 0);
    const dots = cfg.series.map((s, i) => g.append("circle").attr("r", 4).attr("fill", s.color || PALETTE[i % PALETTE.length]).style("opacity", 0));
    const ov = g.append("rect").attr("width", f.iw).attr("height", f.ih).attr("fill", "transparent");
    const move = (ev) => {
      const [mx] = d3.pointer(ev, ov.node()); const xv = x.invert(mx);
      cross.attr("x1", mx).attr("x2", mx).style("opacity", 1);
      let html = `<b>${cfg.xName || cfg.xLabel || "x"} : ${fr(xv, Math.abs(xv) < 10 ? 3 : 2)}</b>`;
      cfg.series.forEach((s, i) => {
        const k = d3.bisectCenter(s.x, xv); const yy = s.y[k];
        if (Number.isFinite(yy)) { dots[i].attr("cx", x(s.x[k])).attr("cy", y(yy)).style("opacity", 1); }
        html += `<br><i style="background:${s.color || PALETTE[i % PALETTE.length]}"></i>${s.name || "valeur"} : ${fr(yy, cfg.tipDigits ?? 3)}`;
      });
      f.tip.html(html).style("opacity", 1);
      const tw = f.tip.node().offsetWidth; const left = f.m.left + mx + 14;
      f.tip.style("left", (left + tw > f.W ? f.m.left + mx - tw - 14 : left) + "px").style("top", (f.m.top + 6) + "px");
    };
    ov.on("mousemove touchmove", move).on("mouseleave touchend", () => { cross.style("opacity", 0); dots.forEach((d) => d.style("opacity", 0)); f.tip.style("opacity", 0); });
    legend(el, cfg.series);
  }

  // Barres : cfg = {labels, values, colors?, valueFmt, title, yLabel, signColors}
  function bar(el, cfg) {
    const f = frame(el, cfg);
    const x = d3.scaleBand().domain(cfg.labels).range([0, f.iw]).padding(0.3);
    const lo = Math.min(0, d3.min(cfg.values)), hi = Math.max(0, d3.max(cfg.values));
    const y = d3.scaleLinear().domain([lo - (hi - lo) * 0.1, hi + (hi - lo) * 0.15]).nice().range([f.ih, 0]);
    const g = f.svg.append("g").attr("transform", `translate(${f.m.left},${f.m.top})`);
    g.append("g").attr("class", "ch-grid").call(d3.axisLeft(y).ticks(5).tickSize(-f.iw).tickFormat(""));
    g.append("g").attr("class", "ch-axis").attr("transform", `translate(0,${f.ih})`).call(d3.axisBottom(x).tickSize(0)).selectAll("text").attr("dy", "1em");
    g.append("line").attr("class", "ch-zero").attr("x1", 0).attr("x2", f.iw).attr("y1", y(0)).attr("y2", y(0));
    g.append("g").attr("class", "ch-axis").call(d3.axisLeft(y).ticks(5).tickFormat((v) => fr(v, Math.abs(v) < 10 ? 1 : 0)));
    const fmt = cfg.valueFmt || ((v) => fr(v, 2));
    cfg.values.forEach((v, i) => {
      const col = cfg.colors ? cfg.colors[i] : (cfg.signColors ? (v >= 0 ? "#00a07e" : "#e04848") : PALETTE[0]);
      const rect = g.append("rect").attr("x", x(cfg.labels[i])).attr("width", x.bandwidth()).attr("y", y(Math.max(0, v))).attr("height", Math.max(1, Math.abs(y(v) - y(0)))).attr("fill", col).attr("rx", 3);
      g.append("text").attr("class", "ch-val").attr("x", x(cfg.labels[i]) + x.bandwidth() / 2).attr("y", v >= 0 ? y(v) - 5 : y(v) + 14).attr("text-anchor", "middle").text(fmt(v));
      rect.on("mousemove", (ev) => { const [mx, my] = d3.pointer(ev, el); f.tip.html(`<b>${cfg.labels[i]}</b><br>${fmt(v)}`).style("opacity", 1).style("left", (mx + 12) + "px").style("top", (my - 10) + "px"); })
        .on("mouseleave", () => f.tip.style("opacity", 0));
    });
    if (cfg.yLabel) f.svg.append("text").attr("class", "ch-label").attr("transform", `translate(14,${f.m.top + f.ih / 2}) rotate(-90)`).attr("text-anchor", "middle").text(cfg.yLabel);
  }

  // Histogramme superposé : cfg = {series:[{name,values,color}], bins, xLabel, title, vlines}
  function histogram(el, cfg) {
    const f = frame(el, cfg);
    const allv = cfg.series.flatMap((s) => s.values);
    const x = d3.scaleLinear().domain(cfg.xDomain || d3.extent(allv)).nice().range([0, f.iw]);
    const bin = d3.bin().domain(x.domain()).thresholds(x.ticks(cfg.bins || 40));
    const hs = cfg.series.map((s) => bin(s.values));
    const y = d3.scaleLinear().domain([0, d3.max(hs.flat(), (b) => b.length) * 1.1]).range([f.ih, 0]);
    const g = axes(f, x, y, Object.assign({}, cfg, { yFmt: (v) => fr(v, 0) }));
    hs.forEach((h, i) => {
      const col = cfg.series[i].color || PALETTE[i % PALETTE.length];
      g.selectAll(null).data(h).enter().append("rect").attr("x", (b) => x(b.x0) + 0.5).attr("width", (b) => Math.max(0, x(b.x1) - x(b.x0) - 1))
        .attr("y", (b) => y(b.length)).attr("height", (b) => f.ih - y(b.length)).attr("fill", col).attr("opacity", 0.55)
        .on("mousemove", (ev, b) => { const [mx, my] = d3.pointer(ev, el); f.tip.html(`<b>${cfg.series[i].name}</b><br>[${fr(b.x0)} ; ${fr(b.x1)}] : ${b.length}`).style("opacity", 1).style("left", (mx + 12) + "px").style("top", (my - 10) + "px"); })
        .on("mouseleave", () => f.tip.style("opacity", 0));
    });
    (cfg.vlines || []).forEach((v) => g.append("line").attr("class", "ch-ref").attr("x1", x(v.x)).attr("x2", x(v.x)).attr("y1", 0).attr("y2", f.ih).style("stroke", v.color || null));
    legend(el, cfg.series);
  }

  // Heatmap : cfg = {xLabels, yLabels, z (lignes=y), fmt, title, xLabel, yLabel, diverging:true}
  function heatmap(el, cfg) {
    const f = frame(el, Object.assign({ height: Math.max(220, 46 * cfg.yLabels.length + 80) }, cfg));
    const x = d3.scaleBand().domain(cfg.xLabels).range([0, f.iw]).padding(0.04);
    const y = d3.scaleBand().domain(cfg.yLabels).range([0, f.ih]).padding(0.06);
    const lim = d3.max(cfg.z.flat(), (v) => Math.abs(v)) || 1;
    const col = (v) => v >= 0 ? d3.interpolateRgb("#f4f6f8", "#00a07e")(Math.min(v / lim, 1)) : d3.interpolateRgb("#f4f6f8", "#e04848")(Math.min(-v / lim, 1));
    const g = f.svg.append("g").attr("transform", `translate(${f.m.left},${f.m.top})`);
    g.append("g").attr("class", "ch-axis").attr("transform", `translate(0,${f.ih})`).call(d3.axisBottom(x).tickSize(0)).selectAll("text").attr("dy", "1em");
    g.append("g").attr("class", "ch-axis").call(d3.axisLeft(y).tickSize(0));
    const fmt = cfg.fmt || ((v) => fr(v, 0));
    cfg.z.forEach((row, i) => row.forEach((v, j) => {
      g.append("rect").attr("x", x(cfg.xLabels[j])).attr("y", y(cfg.yLabels[i])).attr("width", x.bandwidth()).attr("height", y.bandwidth()).attr("fill", col(v)).attr("rx", 3)
        .on("mousemove", (ev) => { const [mx, my] = d3.pointer(ev, el); f.tip.html(`<b>${cfg.xName || "x"} ${cfg.xLabels[j]} · ${cfg.yName || "y"} ${cfg.yLabels[i]}</b><br>${fmt(v)}`).style("opacity", 1).style("left", (mx + 12) + "px").style("top", (my - 10) + "px"); })
        .on("mouseleave", () => f.tip.style("opacity", 0));
      if (x.bandwidth() > 34) g.append("text").attr("class", "ch-cell").attr("x", x(cfg.xLabels[j]) + x.bandwidth() / 2).attr("y", y(cfg.yLabels[i]) + y.bandwidth() / 2 + 4).attr("text-anchor", "middle").text(fmt(v)).style("pointer-events", "none");
    }));
    if (cfg.xLabel) f.svg.append("text").attr("class", "ch-label").attr("x", f.m.left + f.iw / 2).attr("y", f.H - 8).attr("text-anchor", "middle").text(cfg.xLabel);
    if (cfg.yLabel) f.svg.append("text").attr("class", "ch-label").attr("transform", `translate(14,${f.m.top + f.ih / 2}) rotate(-90)`).attr("text-anchor", "middle").text(cfg.yLabel);
  }

  global.Charts = { line, bar, histogram, heatmap, PALETTE, fr };
})(window);
