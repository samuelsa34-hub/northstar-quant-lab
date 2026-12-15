"""Construit la version HTML interactive du cours : site/assets/js/content.js
Usage : python site/build_site.py   (nécessite pandoc)
Chaque module Markdown est converti en HTML (formules KaTeX), les figures statiques sont remplacées
par des widgets interactifs, et des laboratoires sont insérés à la fin des sections concernées."""
import glob
import html
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "assets", "js", "content.js")

# figure statique -> widget interactif
FIGS = {
    "01_payoffs_base": ("payoff-basics", {}),
    "02_valeur_temps": ("time-value", {}),
    "03_grecques": ("greeks-live", {}),
    "04_binomial_convergence": ("crr-convergence", {}),
    "05_mc_convergence": ("mc-lab", {}),
    "06_smile_skew": ("smile-svi", {}),
    "07_strategies_classiques": ("strategy-builder", {"preset": "iron_condor_short"}),
    "08_strategies_rares": ("strategy-builder", {"preset": "jade_lizard"}),
    "09_delta_hedge_pnl": ("hedge-sim", {}),
    "10_erreur_couverture": ("hedge-freq", {}),
    "11_pin_risk": ("case-pin", {}),
    "12_barrieres": ("barrier-lab", {}),
    "13_digitale": ("digital-skew", {}),
    "14_gbm_paths": ("gbm", {}),
    "15_matrice_scenarios": ("book-risk", {}),
    "16_cas_hedge_trajectoire": ("hedge-walk", {}),
}
KRACH = {"title": "Krach sur le put spread 1x2 vendu : rejoue le scénario", "badge": "Étude de cas"}
EXPLAIN = {"title": "P&L explain du matin : ton book, ton choc", "badge": "Étude de cas",
           "positions": [{"kind": "call", "qty": 50, "K": 100, "T": 0.25, "sigma": 0.2}, {"kind": "stock", "qty": -2800, "K": 0, "T": 0, "sigma": 0}],
           "dS": 3, "dV": 2}
# (module, texte contenu dans le titre de section h2, widget, options) -> inséré à la FIN de la section
SECTIONS = [
    ("02_", "2. La parité", "parity", {}),
    ("02_", "5. L'exercice anticipé", "crr-tree", {"type": "put"}),
    ("03_", "2. Une seule période", "binomial-one", {}),
    ("03_", "3. Plusieurs périodes", "crr-tree", {}),
    ("04_", "Le lemme d", "gamma-theta", {}),
    ("05_", "5. Exemple numérique", "bs-steps", {}),
    ("05_", "7. Les cousins", "black76-gk", {}),
    ("05_", "8. Interprétation trading", "scenario-lab", {}),
    ("06_", "9. Mettre tout ensemble", "scenario-lab", {"xvar": "vol", "title": "P&L explain interactif : choisis tes chocs"}),
    ("07_", "3. La vol implicite", "iv-solver", {}),
    ("07_", "5. La structure par terme", "vol-tools", {}),
    ("08_", "5. Les stratégies de volatilité pure", "strategy-builder", {"preset": "long_straddle"}),
    ("08_", "8. Calendaires", "strategy-builder", {"preset": "calendar_call_spread"}),
    ("09_", "2. Papillons déformés", "strategy-builder", {"preset": "broken_wing_butterfly"}),
    ("09_", "4. Structures à double maturité", "strategy-builder", {"preset": "double_diagonal"}),
    ("10_", "3. La formule du P&L", "gamma-theta", {}),
    ("10_", "10. Coûts de transaction", "leland", {}),
    ("11_", "Cas 2", "hedge-walk", {}),
    ("11_", "Cas 3", "case-volcrush", {}),
    ("11_", "Cas 5", "case-strangle", {}),
    ("11_", "Cas 6", "case-rolls", {"c": "cc"}),
    ("11_", "Cas 7", "case-rolls", {"c": "lc", "S": 112, "el": 30, "vol": 20, "K2": 115}),
    ("11_", "Cas 8", "case-rolls", {"c": "pp", "S": 85, "el": 30, "vol": 28, "K2": 85}),
    ("11_", "Cas 9", "straddle-shock", {"title": "Choc de vol sans mouvement du spot", "side": "1", "dS": 0, "dV": 10}),
    ("11_", "Cas 10", "straddle-shock", {"title": "Le gap de nuit sur un vendeur de straddle", "side": "-1", "days": 30, "dS": -10, "dV": 15}),
    ("11_", "Cas 11", "case-autocall", {}),
    ("11_", "Cas 12", "book-risk", EXPLAIN),
    ("12_", "2. Monte-Carlo", "asian-cv", {}),
    ("13_", "5. Options sur plusieurs actifs", "correlation-lab", {}),
    ("13_", "5. Options sur plusieurs actifs", "quanto-margrabe", {}),
    ("13_", "7. Les produits structurés", "autocall-lab", {}),
    ("14_", "2. Le variance swap", "varswap-lab", {}),
    ("14_", "5. Corrélation et dispersion", "implied-corr", {}),
    ("15_", "3. Volatilité stochastique", "models-smile", {"m": "heston"}),
    ("15_", "4. Sauts", "models-smile", {"m": "merton"}),
    ("15_", "5. SABR", "models-smile", {"m": "sabr"}),
    ("18_", "2. Lire une fiche", "listed-ticket", {}),
    ("18_", "6. Les marges", "span-lab", {}),
    ("19_", "4. Résultats sur marché simulé", "backtest-lab", {}),
    ("20_", "4. Swaptions", "rates-lab", {}),
    ("20_", "5. Options sur futures de taux courts", "rates-lab", {"prod": "fut"}),
    ("21_", "5. Vanna-volga", "fx-lab", {}),
    ("22_", "4. L'exercice anticipé", "dividend-lab", {}),
    ("23_", "4. Options sur spread", "commodity-lab", {}),
    ("24_", "1. Obligations convertibles", "convertible-lab", {}),
    ("24_", "2. Attribution du P&L", "skew-attrib", {}),
    ("24_", "5. CVA", "cva-lab", {}),
]
TOP = {  # widget inséré juste après le titre du module
    "17_": [("quiz", {}), ("trainer", {})],
    "25_": [("trainer", {})],
    "formulaire": [("scenario-lab", {"title": "Calculateur universel : applique n'importe quel choc à n'importe quelle option"})],
}


def mount(name, opts):
    return f'<div class="wmount" data-w="{name}" data-o="{html.escape(json.dumps(opts, ensure_ascii=False))}"></div>'


def convert(path):
    md = open(path, encoding="utf-8").read()
    md = md.replace("](../figures/", "](figures/")
    res = subprocess.run(["pandoc", "-f", "markdown-implicit_figures+tex_math_dollars", "-t", "html", "--katex", "--wrap=none"],
                         input=md, capture_output=True, text=True, check=True)
    return res.stdout


def build():
    files = sorted(glob.glob(os.path.join(ROOT, "cours", "[0-9]*.md"))) + [os.path.join(ROOT, "cours", "formulaire.md"), os.path.join(ROOT, "cours", "glossaire.md")]
    pages = []
    for f in files:
        slug = os.path.basename(f)[:-3]
        body = convert(f)
        # figures -> widgets
        def fig(m):
            key = m.group(1)
            if key in FIGS:
                name, opts = FIGS[key]
                if key == "15_matrice_scenarios" and slug.startswith("11_"):
                    opts = KRACH
                return mount(name, opts)
            return m.group(0)
        body = re.sub(r'<p><img src="figures/([0-9a-z_]+)\.png"[^>]*/?></p>', fig, body)
        # liens entre modules
        body = re.sub(r'href="(?:\.\./cours/|cours/)?([0-9]{2}_[a-z_]+|formulaire|glossaire)\.md"', lambda m: f'href="#m-{m.group(1).replace("_", "-")}"', body)
        body = re.sub(r'href="\.\./(optionslab|examples|figures|tests)/', r'href="https://github.com/samuelsa34-hub/northstar-quant-lab/tree/main/options-de-A-a-Z/\1/', body)
        # insertion en fin de section h2
        parts = re.split(r'(?=<h2 )', body)
        for i, part in enumerate(parts):
            m = re.match(r'<h2[^>]*>(.*?)</h2>', part, re.S)
            if not m:
                continue
            title = re.sub("<[^>]+>", "", m.group(1))
            title = html.unescape(title).replace("\u2019", "'")
            for mod, needle, name, opts in SECTIONS:
                if slug.startswith(mod) and needle in title:
                    parts[i] = parts[i] + mount(name, opts)
        body = "".join(parts)
        for key, items in TOP.items():
            if slug.startswith(key):
                body = re.sub(r'(</h1>)', lambda m: m.group(1) + "".join(mount(n, o) for n, o in items), body, count=1)
        t = re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S)
        title = html.unescape(re.sub("<[^>]+>", "", t.group(1))) if t else slug
        pages.append({"slug": slug, "title": title, "html": body})
    js = "/* Généré par site/build_site.py — ne pas éditer à la main */\nwindow.CONTENT = " + json.dumps(pages, ensure_ascii=False) + ";\n"
    open(OUT, "w", encoding="utf-8").write(js)
    n_w = sum(p["html"].count('class="wmount"') for p in pages)
    print(f"{len(pages)} pages, {n_w} widgets, {len(js)//1024} Ko -> {OUT}")


if __name__ == "__main__":
    build()
