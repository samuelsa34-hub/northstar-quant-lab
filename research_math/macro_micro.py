"""Educational event study and standalone macro/micro research scores.
No data feed, causal identification, trade execution or market recommendation.
"""
import argparse
import json
from math import exp, log, isfinite
import pandas as pd
import numpy as np

def surprise(actual, expected):
    return float(actual-expected)

def shock_label(rate_move_bp, index_move, rate_threshold=0., equity_threshold=0.):
    if not np.isfinite([rate_move_bp,index_move,rate_threshold,equity_threshold]).all() or min(rate_threshold,equity_threshold)<0:
        raise ValueError("invalid moves/thresholds")
    if abs(rate_move_bp)<=rate_threshold or abs(index_move)<=equity_threshold:
        return "indeterminate"
    if rate_move_bp>0:
        return "positive_information_proxy" if index_move>0 else "restrictive_policy_proxy"
    return "accommodative_policy_proxy" if index_move>0 else "negative_information_proxy"

def standardized_surprise(actual, expected, historical_error_std):
    if not np.isfinite([actual,expected,historical_error_std]).all() or historical_error_std<=0:
        raise ValueError("positive historical dispersion required")
    return (actual-expected)/historical_error_std

def curve_steepener_pnl(dv01, short_yield_change_bp, long_yield_change_bp):
    if not np.isfinite([dv01,short_yield_change_bp,long_yield_change_bp]).all() or dv01<0: raise ValueError("invalid DV01")
    return dv01*(long_yield_change_bp-short_yield_change_bp)

def fx_basis_proxy(spot, forward, domestic_rate, foreign_rate, maturity):
    if not np.isfinite([spot,forward,domestic_rate,foreign_rate,maturity]).all() or min(spot,forward,maturity)<=0: raise ValueError("positive spot/forward/maturity")
    return log(forward/spot)/maturity-(domestic_rate-foreign_rate)

def accrual_ratio(net_income, operating_cashflow, average_assets):
    if not np.isfinite([net_income,operating_cashflow,average_assets]).all() or average_assets<=0: raise ValueError("positive assets")
    return (net_income-operating_cashflow)/average_assets

def merger_break_even(price, offer, break_price):
    if not np.isfinite([price,offer,break_price]).all() or not 0<=break_price<offer or not break_price<=price<=offer: raise ValueError("require break <= price <= offer")
    return (price-break_price)/(offer-break_price)

def implied_average_correlation(weights, vols, index_vol):
    w=np.asarray(weights,float); v=np.asarray(vols,float)
    if w.ndim!=1 or w.shape!=v.shape or len(w)<2 or not np.isfinite(w).all() or not np.isfinite(v).all() or not isfinite(index_vol) or (w<0).any() or (v<=0).any() or index_vol<0 or not np.isclose(w.sum(),1):
        raise ValueError("long-only normalized weights and positive vols required")
    a=w*v; diag=a@a; denom=a.sum()**2-diag
    if denom<=0: raise ValueError("at least two positive exposures required")
    return float((index_vol**2-diag)/denom) # not clipped: inconsistent inputs can be outside admissible range

def variance_risk_premium(iv, realized_vol_forecast):
    if not np.isfinite([iv,realized_vol_forecast]).all() or min(iv,realized_vol_forecast)<0: raise ValueError("nonnegative volatility")
    return iv**2-realized_vol_forecast**2

def event_study(frame, cost_bps=10.):
    times=["consensus_at","release_at","observation_at","entry_at","exit_at"]
    nums=["actual","expected","rate_move_bp","index_move","asset_return","benchmark_return"]
    if not isfinite(cost_bps) or cost_bps<0: raise ValueError("invalid cost")
    if frame.empty or not set(["event_id",*times,*nums]).issubset(frame.columns): raise ValueError("missing events or columns")
    d=frame.copy()
    if d.event_id.isna().any() or not d.event_id.is_unique: raise ValueError("unique event IDs required")
    for col in times:
        parsed=[pd.Timestamp(x) for x in d[col]]
        if any(pd.isna(t) or t.tzinfo is None for t in parsed): raise ValueError("explicit timezone required")
        d[col]=pd.to_datetime(parsed,utc=True)
    valid=(d.consensus_at<d.release_at)&(d.release_at<=d.observation_at)&(d.observation_at<d.entry_at)&(d.entry_at<d.exit_at)
    if not valid.all(): raise ValueError("look-ahead or invalid event ordering")
    d[nums]=d[nums].apply(pd.to_numeric)
    if not np.isfinite(d[nums].to_numpy()).all(): raise ValueError("nonfinite numeric input")
    if (d[["asset_return","benchmark_return","index_move"]] < -1).any().any(): raise ValueError("simple return below -100%")
    d["surprise"]=d.actual-d.expected
    d["label"]=[shock_label(r,e) for r,e in zip(d.rate_move_bp,d.index_move)]
    d["relative_gross"]=d.asset_return-d.benchmark_return
    d["relative_net"]=d.relative_gross-cost_bps/10000
    summary=d.groupby("label").relative_net.agg(["count","mean","median"]).reset_index()
    return d,summary

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--csv",required=True); p.add_argument("--cost-bps",type=float,default=10.); a=p.parse_args()
    d,s=event_study(pd.read_csv(a.csv),a.cost_bps)
    print(json.dumps({"warning":"Descriptive event study; verify data lineage; sample file is synthetic","events":d[["event_id","surprise","label","relative_net"]].to_dict("records"),"summary":s.to_dict("records")},indent=2,allow_nan=False))
if __name__=="__main__":main()
