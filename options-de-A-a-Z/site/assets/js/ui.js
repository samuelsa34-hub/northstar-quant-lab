/* ui.js — briques d'interface : curseurs, sélecteurs, préréglages, tuiles, tableaux, formules KaTeX. */
(function (global) {
  "use strict";
  const fr = (x, d = 2) => (x === null || x === undefined || Number.isNaN(x)) ? "—" :
    x === Infinity ? "illimité" : x === -Infinity ? "illimitée" : x.toLocaleString("fr-FR", { minimumFractionDigits: d, maximumFractionDigits: d });
  const sg = (x, d = 2) => (Number.isFinite(x) ? (x > 0 ? "+" : x < 0 ? "−" : "") + fr(Math.abs(x), d) : fr(x, d));
  // nombre pour KaTeX (virgule décimale, signe moins typographique)
  const tn = (x, d = 4) => fr(x, d).replace(",", "{,}").replace(/[\u202f\u00a0\s]/g, "\\,");
  const h = (tag, attrs = {}, html = "") => { const e = document.createElement(tag); for (const k in attrs) { if (k === "class") e.className = attrs[k]; else e.setAttribute(k, attrs[k]); } if (html) e.innerHTML = html; return e; };

  function tex(el, s, display = true) {
    try { katex.render(s, el, { throwOnError: false, displayMode: display, strict: "ignore" }); } catch (e) { el.textContent = s; }
    return el;
  }

  /* makeWidget(el, {title, intro, params:[...], presets:[{label,set}], actions:[{label,fn}], render(state, out, api)})
     param : {k,label,min,max,step,v,unit,fmt,type:'range'|'select'|'toggle'|'number', options:[[v,l]], hint}
  */
  function makeWidget(el, spec) {
    el.innerHTML = "";
    el.classList.add("widget");
    const head = h("div", { class: "w-head" });
    head.appendChild(h("div", { class: "w-badge" }, spec.badge || "Interactif"));
    head.appendChild(h("h3", { class: "w-title" }, spec.title));
    if (spec.intro) head.appendChild(h("p", { class: "w-intro" }, spec.intro));
    el.appendChild(head);
    const state = {};
    const controls = h("div", { class: "w-controls" });
    const inputs = {};
    const api = { state, rerender: () => run(), set: (obj) => { Object.assign(state, obj); syncInputs(); run(); }, el };
    (spec.params || []).forEach((p) => {
      state[p.k] = p.v;
      const box = h("label", { class: "w-ctl" + (p.wide ? " wide" : "") });
      const lab = h("span", { class: "w-lab" }, p.label);
      box.appendChild(lab);
      if (p.type === "select") {
        const sel = h("select");
        p.options.forEach(([v, l]) => { const o = h("option", { value: v }, l); if (String(v) === String(p.v)) o.selected = true; sel.appendChild(o); });
        sel.addEventListener("change", () => { state[p.k] = isNaN(+sel.value) || sel.value === "" ? sel.value : +sel.value; run(); });
        box.appendChild(sel); inputs[p.k] = { set: (v) => { sel.value = v; } };
      } else if (p.type === "toggle") {
        const t = h("div", { class: "w-toggle" });
        p.options.forEach(([v, l]) => {
          const b = h("button", { type: "button", class: String(v) === String(p.v) ? "on" : "" }, l);
          b.addEventListener("click", (e) => { e.preventDefault(); state[p.k] = v; [...t.children].forEach((c) => c.classList.remove("on")); b.classList.add("on"); run(); });
          t.appendChild(b);
        });
        box.appendChild(t);
        inputs[p.k] = { set: (v) => { [...t.children].forEach((c, i) => c.classList.toggle("on", String(p.options[i][0]) === String(v))); } };
      } else {
        const row = h("div", { class: "w-range" });
        const r = h("input", { type: "range", min: p.min, max: p.max, step: p.step, value: p.v });
        const n = h("input", { type: "number", min: p.min, max: p.max, step: p.step, value: p.v, inputmode: "decimal" });
        const u = h("span", { class: "w-unit" }, p.unit || "");
        r.addEventListener("input", () => { n.value = r.value; state[p.k] = +r.value; run(); });
        n.addEventListener("change", () => { const v = +String(n.value).replace(",", "."); if (Number.isFinite(v)) { state[p.k] = v; r.value = v; run(); } });
        row.append(r, n, u); box.appendChild(row);
        inputs[p.k] = { set: (v) => { r.value = v; n.value = v; } };
      }
      if (p.hint) box.appendChild(h("span", { class: "w-hint" }, p.hint));
      controls.appendChild(box);
    });
    function syncInputs() { for (const k in inputs) if (k in state) inputs[k].set(state[k]); }
    if (spec.presets && spec.presets.length) {
      const pr = h("div", { class: "w-presets" });
      pr.appendChild(h("span", { class: "w-lab" }, spec.presetLabel || "Scénarios rapides :"));
      spec.presets.forEach((p) => { const b = h("button", { type: "button" }, p.label); b.addEventListener("click", () => { api.set(typeof p.set === "function" ? p.set(state) : p.set); }); pr.appendChild(b); });
      el.appendChild(pr);
    }
    if ((spec.params || []).length) el.appendChild(controls);
    if (spec.actions) {
      const ac = h("div", { class: "w-presets" });
      spec.actions.forEach((a) => { const b = h("button", { type: "button", class: "primary" }, a.label); b.addEventListener("click", () => a.fn(api)); ac.appendChild(b); });
      el.appendChild(ac);
    }
    const out = h("div", { class: "w-out" });
    el.appendChild(out);
    let pending = false;
    function run() {
      if (pending) return; pending = true;
      requestAnimationFrame(() => { pending = false; out.innerHTML = ""; try { spec.render(state, out, api); } catch (e) { out.appendChild(h("pre", { class: "w-err" }, "Erreur : " + e.message)); console.error(e); } });
    }
    api.out = out;
    run();
    let lastW = el.clientWidth;
    if (window.ResizeObserver) new ResizeObserver(() => { if (Math.abs(el.clientWidth - lastW) > 40) { lastW = el.clientWidth; run(); } }).observe(el);
    return api;
  }

  function kpis(out, items) {
    const g = h("div", { class: "kpis" });
    items.forEach((it) => {
      const c = h("div", { class: "kpi " + (it.tone || "") });
      c.appendChild(h("div", { class: "kpi-v" }, it.value));
      c.appendChild(h("div", { class: "kpi-l" }, it.label));
      g.appendChild(c);
    });
    out.appendChild(g); return g;
  }
  function table(out, headers, rows, opt = {}) {
    const wrap = h("div", { class: "tbl-wrap" });
    const t = h("table", { class: "w-table" + (opt.compact ? " compact" : "") });
    const th = h("thead"); const tr = h("tr"); headers.forEach((x) => tr.appendChild(h("th", {}, x))); th.appendChild(tr); t.appendChild(th);
    const tb = h("tbody");
    rows.forEach((r, i) => { const row = h("tr", r._class ? { class: r._class } : {}); (r.cells || r).forEach((c) => row.appendChild(h("td", {}, c))); tb.appendChild(row); });
    t.appendChild(tb); wrap.appendChild(t); out.appendChild(wrap); return t;
  }
  function formula(out, s, cls = "") { const d = h("div", { class: "w-formula " + cls }); tex(d, s, true); out.appendChild(d); return d; }
  function note(out, html, tone = "") { const d = h("div", { class: "w-note " + tone }, html); out.appendChild(d); return d; }
  function chartBox(out, cls = "") { const d = h("div", { class: "w-chart " + cls }); out.appendChild(d); return d; }
  function grid(out, n = 2) { const d = h("div", { class: "w-grid g" + n }); out.appendChild(d); return d; }
  const range = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n);

  global.UI = { makeWidget, kpis, table, formula, note, chartBox, grid, tex, h, fr, sg, tn, range };
})(window);
