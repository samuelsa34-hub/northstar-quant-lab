"""Run from installed project: python examples/derivatives_demo.py."""
import numpy as np
from quantlab.pricing import *

if __name__=='__main__':
    print('Synthetic assumptions only — theoretical prices')
    print('Black-76',black76(103,100,1,.03,.2))
    print('Bachelier',bachelier(-1,2,1,.03,4))
    print('Asian',exotic_mc(100,100,1,.03,.2))
    quotes=np.array([.03,.0325,.035,.0375,.04]); d=bootstrap_par(quotes)
    print('Discount factors',d,'zero rates',zero_rates(d))
    print('Payer swap +1 bp',swap_dv01(1e6,.04,quotes))
    print('CDS bps',cds_spread(5,.03,.02)*10000)
    for steps in (12,52,252): print('Hedge',steps,hedge_summary(delta_hedge(100,100,1,.03,.2,steps=steps,fee_bps=2)))
