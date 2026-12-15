"""Chiffres des modules 18 à 25. Lancer : python examples/numeric_examples_ext.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from optionslab.black_scholes import bs_price
from optionslab import rates as R, fx as X, dividends as D, commodities as C, margin as M, backtest as B, advanced as A

def h(t): print("\n=== " + t)
h("M18 marges")
pos = [{"kind": "put", "qty": -10, "K": 4800, "T": 0.25, "sigma": 0.20, "mult": 10}]
print("prime put 4800 OESX (S=5000, vol 20%):", round(bs_price(5000, 4800, 0.25, 0.025, 0.20, option="put"), 2))
sp = M.span_scenarios(pos, 5000, 0.025, scan_pct=0.12, vol_scan=0.04)
for r_ in sp["scenarios"]: print(f"  dS {r_['dS']:+.3f} dvol {r_['dvol']:+.2f} pnl {r_['pnl']:+.0f}")
print("scan risk", round(sp["scan_risk"]))
hed = pos + [{"kind": "put", "qty": 10, "K": 4500, "T": 0.25, "sigma": 0.23, "mult": 10}]
print("put spread scan risk", round(M.span_scenarios(hed, 5000, 0.025)["scan_risk"]))
h("M19 backtests (marché simulé 15 ans, seed 1)")
mkt = B.simulate_market(seed=1)
rv = np.diff(np.log(mkt["close"])).std() * np.sqrt(252)
print("vol réalisée moyenne", round(rv, 4), "iv moyenne", round(mkt["iv"].mean(), 4))
for s, n in B.STRATEGIES.items():
    res = B.run_backtest(mkt, s); m = B.metrics(res["nav"])
    print(f"  {s:15s} CAGR {m['CAGR']:.2%} vol {m['vol']:.2%} ratio {m['sharpe_0']:.2f} MDD {m['max_drawdown']:.2%} skew {m['skew_daily']:.2f} prime moy {np.mean(res['premiums']) if res['premiums'] else 0:.2f}%")
h("M20 taux")
print("caplet 3M sur 3M, F 2.5% K 2.5% vol N 80bp DF .99, N 10M:", round(R.caplet(0.025, 0.025, 0.25, 0.25, 0.99, 0.008, 1e7), 2))
print("même en Black vol 32%:", round(R.caplet(0.025, 0.025, 0.25, 0.25, 0.99, 0.32, 1e7, model="black"), 2))
print("normal_from_black 30% F 3% K 3%:", round(R.normal_from_black(0.03, 0.03, 1, 0.30) * 1e4, 2), "bp")
print("swaption 1y5y payeur ATM F 3% annuité 4.6 vol 90bp N 10M:", round(R.swaption(0.03, 0.03, 1, 4.6, 0.009, 1e7), 0))
print("swaption Bachelier ATM approx 0.4*:", round(0.4 * 0.009 * 1 * 4.6 * 1e7, 0))
print("call future Euribor 97.50 K 97.75 T .5 vol 90bp:", R.future_rate_option(97.50, 97.75, 0.5, 0.009, "call", tick_value=12.5, tick=0.005))
print("put taux négatif F -0.4% K -0.5% vol 30bp T1:", round(R.bachelier(-0.004, -0.005, 1, 0.003, option="put") * 1e4, 2), "bp")
print("futures-style call Bund F 130 K 131 T .25 vol 7%:", round(R.futures_style_option(130, 131, 0.25, 0.07), 4), "vs actualisé", round(np.exp(-0.025*0.25)*R.futures_style_option(130,131,0.25,0.07),4))
h("M21 FX")
S,T,rd,rf=1.08,0.5,0.045,0.025
q = X.smile_from_quotes(0.08, -0.012, 0.0035); print(q)
for lab,dl,opt,v in [("25P",-0.25,"put",q["put25"]),("25C",0.25,"call",q["call25"])]:
    print(lab, "spot", round(X.strike_from_delta(dl,S,T,rd,rf,v,opt),5), "fwd", round(X.strike_from_delta(dl,S,T,rd,rf,v,opt,"forward"),5), "PA", round(X.strike_from_delta(dl,S,T,rd,rf,v,opt,"spot",True),5))
Katm=X.atm_dns_strike(S,T,rd,rf,0.08); print("ATM DNS", round(Katm,5), "PA", round(X.atm_dns_strike(S,T,rd,rf,0.08,True),5), "fwd", round(S*np.exp((rd-rf)*T),5))
Ks=[X.strike_from_delta(-0.25,S,T,rd,rf,q["put25"],"put"),Katm,X.strike_from_delta(0.25,S,T,rd,rf,q["call25"],"call")]
for K in [1.02,1.05,1.10,1.14]: print("VV K",K, [round(x,5) for x in X.vanna_volga_price(S,K,T,rd,rf,Ks,[q["put25"],q["atm"],q["call25"]])])
h("M22 dividendes")
print("call euro sans div", round(bs_price(100,100,1,0.03,0.2),4), "avec 2x2€", round(D.bs_escrowed(100,100,1,0.03,0.2,[(0.25,2),(0.75,2)]),4))
r_=D.crr_discrete_dividends(100,90,1,0.03,0.2,[(0.5,8.0)],steps=500); e_=D.crr_discrete_dividends(100,90,1,0.03,0.2,[(0.5,8.0)],steps=500,american=False)
print("call am K90 div 8 à 6m", round(r_["price"],4), "euro", round(e_["price"],4), "dates ex", r_["exercise_times"][:5])
print("Merton rule D=8 K=90 r3% dt .5", D.early_exercise_check(8,90,0.03,0.5))
Cm=bs_price(100,100,1,0.03,0.2,q=0.0); 
print("implied div from C=8.10 P=7.90 S=100 K=100 r3% T1:", round(D.implied_dividend(8.10,7.90,100,100,1,0.03),4))
print("forward avec div 4 et borrow 1%:", round(D.forward_with_dividends(100,[(0.25,2),(0.75,2)],0.03,1,0.01),4))
h("M23 commodities")
print("Kirk crack F1 95 F2 85 K 5 T .5 vols 35/30 rho .85:", round(C.kirk_spread(95,85,5,0.5,0.03,0.35,0.30,0.85),4))
for rho in (0.5,0.85,0.95): print(" rho",rho, round(C.kirk_spread(95,85,5,0.5,0.03,0.35,0.30,rho),4))
for Tf in (0.1,0.25,0.5,1.0): print(" Samuelson T_fut",Tf, round(C.samuelson_vol(0.25,0.6,3.0,0.08,Tf),4))
print("APO Lévy F80 K80 T1 vol35 12 fix:", [round(x,4) for x in C.apo_levy(80,80,1,0.03,0.35,12)], "vanille", round(bs_price(80,80,1,0.03,0.35,0.03),4))
print("forward contango/backwardation", round(C.forward_with_convenience(80,1,0.03,0.02,0),3), round(C.forward_with_convenience(80,1,0.03,0.0,0.10),3))
h("M24 avancé")
cb=A.convertible_tf(100,5,0.03,0.30,0.03,100,1.0,0.01); print("CB", {k:round(v,4) for k,v in cb.items()})
cb2=A.convertible_tf(60,5,0.03,0.30,0.03,100,1.0,0.01); print("CB OTM", {k:round(v,4) for k,v in cb2.items()})
cv=A.cva_option(100,100,1,0.03,0.2,0.03,n_paths=20000); print("CVA", round(cv["cva"],4), "prix", round(cv["price_riskfree"],4))
for reg in ("sticky_strike","sticky_moneyness"): print(reg, {k:round(v,4) for k,v in A.skew_pnl_attribution(100,95,100,0.25,0.03,0.2,0.15,regime=reg).items()})
lev=A.slv_leverage(100,1,0.0,0.04,2,0.04,0.6,-0.7,lambda S,t:0.2-0.15*np.log(S/100) if S>0 else 0.2,n_paths=20000,steps=40)
print("SLV leverage", np.round(lev["spots"][::4],1), np.round(lev["leverage"][::4],3))
