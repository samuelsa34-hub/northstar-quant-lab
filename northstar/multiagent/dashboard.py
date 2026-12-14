"""Generate a static read-only local dashboard. No remote assets, scripts or secrets."""
import argparse,json,html
from pathlib import Path

def esc(x):return html.escape(str(x),quote=True)
def render(report):
    status=esc(report["status"])
    rows=[]
    for r in report["reviews"]:
        v=r["review"]
        rows.append("<tr><td>"+esc(r["role"])+"</td><td>"+esc(r["provider"]+" / "+r["model"])+"</td><td>"+esc(v["verdict"])+"</td><td>"+esc(v["rationale"])+"</td><td>"+esc(", ".join(v["evidence"]))+"</td></tr>")
    checks=[]
    for c in report.get("screening",{}).get("checks",[]):
        checks.append("<li>"+esc(c["check"])+": "+("PASS" if c["passed"] else "BLOCK")+" — "+esc(c["observed"])+"</li>")
    budget=report["budget"]
    return """<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'"><title>NORTHSTAR | Agent Desk</title><style>
    body{font:15px system-ui,sans-serif;background:#f4f7fa;color:#17283c;margin:0}header{background:#10263c;color:#fff;padding:26px 5%}main{max-width:1100px;margin:auto;padding:24px}h1{font-size:28px}h2{font-size:20px;margin-top:30px}.card{background:white;border:1px solid #d5dfe7;border-radius:12px;padding:20px;margin:12px 0}.status{font-size:24px;font-weight:700;color:#087c84}.table{overflow-x:auto}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:12px;border-bottom:1px solid #d5dfe7;vertical-align:top}th{background:#e8eff4}td{overflow-wrap:anywhere}code{overflow-wrap:anywhere}.meta{color:#51677a}li{margin:8px 0}</style></head><body><header><small>RESEARCH SYSTEM / NO LIVE ORDERS</small><h1>NORTHSTAR MULTI-AGENT DESK</h1></header><main>"""+f'<section class="card"><div class="meta">Research status</div><div class="status">{status}</div><p>Run <code>{esc(report["run_id"])}</code></p><p>Calls {esc(budget["calls"])} · reported input tokens {esc(budget["reported_input_tokens"])} · reported output tokens {esc(budget["reported_output_tokens"])}</p><p>Neither paper nor live orders are authorized by this report.</p></section><h2>Deterministic checks</h2><section class="card"><ul>{"".join(checks)}</ul></section><h2>Agent reviews</h2><section class="card table"><table><thead><tr><th>Agent</th><th>Provider</th><th>Verdict</th><th>Reason</th><th>Evidence keys</th></tr></thead><tbody>{"".join(rows)}</tbody></table></section><p class="meta">Model responses are advisory and unverified. Local static report, no external scripts.</p></main></body></html>'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--report",required=True);p.add_argument("--out",required=True);a=p.parse_args()
    report=json.loads(Path(a.report).read_text(encoding="utf-8"));out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(render(report),encoding="utf-8");print(out)
if __name__=="__main__":main()
