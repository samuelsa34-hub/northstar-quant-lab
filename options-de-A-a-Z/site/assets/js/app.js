/* app.js — navigation (hash), rendu des formules KaTeX, montage paresseux des widgets. */
(function () {
  "use strict";
  const pages = window.CONTENT;
  const bySlug = Object.fromEntries(pages.map((p) => [p.slug, p]));
  const LABS = {
    labo: { title: "Labo de scénarios", intro: "Taux, vol, spot, dividendes, temps : applique n'importe quel choc à n'importe quelle option, ajoute tes propres scénarios, et vois l'explication grecque par grecque.", widgets: [["scenario-lab", {}], ["bs-steps", {}], ["greeks-live", {}]] },
    strategies: { title: "Constructeur de stratégies", intro: "Toutes les stratégies du cours (classiques et rares), en version long ou short, entièrement modifiables.", widgets: [["strategy-builder", { preset: "iron_condor_short" }]] },
    couverture: { title: "Simulateurs de couverture", intro: "Delta-hedging, gamma contre theta, couverture jour par jour.", widgets: [["hedge-walk", {}], ["hedge-sim", {}], ["gamma-theta", {}]] },
    marches: { title: "Marchés : listé, taux, change, commodities", intro: "Ticket d'ordre et marge sur Eurex, options de taux, conventions FX, matières premières.", widgets: [["listed-ticket", {}], ["span-lab", {}], ["rates-lab", {}], ["fx-lab", {}], ["commodity-lab", {}]] },
    backtest: { title: "Backtester", intro: "Teste les stratégies d'options systématiques sur un marché simulé ou sur ton propre fichier CSV.", widgets: [["backtest-lab", {}]] },
    entrainement: { title: "Entraînement", intro: "Questions tirées au hasard, une à la fois, avec indice puis solution.", widgets: [["trainer", {}], ["quiz", {}]] },
    desk: { title: "Book et risk management", intro: "Compose ton book d'options et stresse-le.", widgets: [["book-risk", {}], ["varswap-lab", {}]] },
  };
  const nav = document.getElementById("nav"), main = document.getElementById("main");
  const hid = (p) => "m-" + p.slug.replace(/_/g, "-");
  const byHid = Object.fromEntries(pages.map((p) => [hid(p), p]));
  const label = (p) => p.title.replace(/^Module \d+ — /, "");
  function buildNav() {
    let html = `<a href="#accueil" data-k="home">Accueil</a><div class="nav-sec">Laboratoires</div>`;
    for (const [k, v] of Object.entries(LABS)) html += `<a href="#lab-${k}" data-k="lab-${k}">${v.title}</a>`;
    html += `<div class="nav-sec">Le cours</div>`;
    pages.forEach((p) => { const n = (p.slug.match(/^(\d+)/) || [, ""])[1]; html += `<a href="#${hid(p)}" data-k="${hid(p)}"><span class="num">${n || "★"}</span>${label(p)}</a>`; });
    html += `<div class="nav-sec">Ressources</div><a href="https://github.com/samuelsa34-hub/northstar-quant-lab/tree/main/options-de-A-a-Z" target="_blank" rel="noopener">Code Python (GitHub)</a><a href="https://github.com/samuelsa34-hub/northstar-quant-lab/raw/main/options-de-A-a-Z/pdf/Options_de_A_a_Z.pdf" target="_blank" rel="noopener">PDF du cours</a><a href="https://github.com/samuelsa34-hub/northstar-quant-lab/raw/main/options-de-A-a-Z/slides/Options_de_A_a_Z.pptx" target="_blank" rel="noopener">Slides PowerPoint</a>`;
    nav.innerHTML = html;
  }
  function renderMath(root) {
    root.querySelectorAll(".math").forEach((e) => { if (e.dataset.done) return; const t = e.textContent; try { katex.render(t, e, { throwOnError: false, strict: "ignore", displayMode: e.classList.contains("display") }); } catch (x) {} e.dataset.done = 1; });
  }
  let io = null;
  function mountWidgets(root) {
    if (io) io.disconnect();
    const go = (el) => { if (el.dataset.mounted) return; el.dataset.mounted = 1; const fn = window.W[el.dataset.w]; if (!fn) { el.textContent = "Widget inconnu : " + el.dataset.w; return; } let o = {}; try { o = JSON.parse(el.dataset.o || "{}"); } catch (e) {} fn(el, o); };
    const els = root.querySelectorAll(".wmount");
    if (!("IntersectionObserver" in window)) { els.forEach(go); return; }
    io = new IntersectionObserver((ents) => ents.forEach((e) => { if (e.isIntersecting) { go(e.target); io.unobserve(e.target); } }), { rootMargin: "600px 0px" });
    els.forEach((e) => io.observe(e));
  }
  const mnt = (n, o) => `<div class="wmount" data-w="${n}" data-o='${JSON.stringify(o).replace(/'/g, "&#39;")}'></div>`;
  function home() {
    const cards = pages.map((p) => `<a class="card" href="#${hid(p)}"><span class="num">${(p.slug.match(/^(\d+)/) || [, "★"])[1]}</span><b>${label(p)}</b><span class="cnt">${(p.html.match(/class="wmount"/g) || []).length} labo(s) interactif(s)</span></a>`).join("");
    return `<section class="hero"><div class="kicker">Cours interactif · Samuel SAINT-AIMÉ</div><h1>Options de A à Z</h1>
      <p>Devenir très bon en options, comme un trader. Chaque formule se calcule avec tes chiffres, chaque graphique réagit, chaque étude de cas se rejoue : <b>change les taux, la vol, le spot ou la maturité et regarde ton option réagir</b>.</p>
      <div class="hero-links"><a class="btn" href="#lab-labo">Labo de scénarios</a><a class="btn" href="#lab-strategies">Stratégies</a><a class="btn" href="#lab-couverture">Delta-hedging</a><a class="btn" href="#m-11-etudes-de-cas">Études de cas</a><a class="btn" href="#lab-backtest">Backtester</a><a class="btn" href="#lab-entrainement">Entraînement</a></div></section>
      <h2>Essaie tout de suite : « les taux montent de 5 points, que devient mon option ? »</h2>${mnt("scenario-lab", { qty: 100 })}
      <h2>Les modules</h2><div class="cards">${cards}</div>`;
  }
  function route() {
    let fragment = location.hash.replace(/^#\/?/, "");
    try {
      fragment = decodeURIComponent(fragment);
    } catch (error) {
      // A broken shared link should still show the course and its navigation.
      if (!(error instanceof URIError)) throw error;
      fragment = "";
    }
    const hsh = fragment.replace(/^m\//, "m-").replace(/^lab\//, "lab-");
    let html = "", key = "home", idx = -1;
    const pg = byHid[hsh] || byHid["m-" + hsh.replace(/^m-/, "").replace(/_/g, "-")];
    if (pg && hsh.startsWith("m")) {
      key = hid(pg); idx = pages.indexOf(pg);
      const prev = pages[idx - 1], next = pages[idx + 1];
      html = `<article class="doc">${pg.html}</article><div class="pager">${prev ? `<a href="#${hid(prev)}">← ${label(prev)}</a>` : "<span></span>"}${next ? `<a href="#${hid(next)}">${label(next)} →</a>` : ""}</div>`;
    } else if (hsh.startsWith("lab-") && Object.prototype.hasOwnProperty.call(LABS, hsh.slice(4))) {
      key = hsh; const L = LABS[hsh.slice(4)];
      html = `<article class="doc"><h1>${L.title}</h1><p>${L.intro}</p>${L.widgets.map(([n, o]) => mnt(n, o)).join("")}</article>`;
    } else html = home();
    main.innerHTML = html;
    nav.querySelectorAll("a").forEach((a) => a.classList.toggle("on", a.dataset.k === key));
    renderMath(main); mountWidgets(main);
    document.body.classList.remove("nav-open");
    window.scrollTo(0, 0);
    const t = main.querySelector("h1"); document.title = (t ? t.textContent + " · " : "") + "Options de A à Z";
  }
  document.getElementById("burger").addEventListener("click", () => document.body.classList.toggle("nav-open"));
  buildNav();
  window.addEventListener("hashchange", route);
  route();
})();
