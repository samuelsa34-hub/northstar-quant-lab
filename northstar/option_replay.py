"""Single-position replay using quote pairs and externally supplied entry/exit decisions.
Decisions are assumed known before the quotes used for execution. No signal search.
"""
from .option_chain import open_vertical

def replay_vertical(events,capital=100000.,count=1,fee_per_contract=.65,max_age=60):
    if not isinstance(capital,(int,float)) or not 0<capital<float("inf"): raise ValueError("capital")
    balance=float(capital); active=None; previous=None; trades=[]; entered_at=None
    for event in events:
        at=event["at"]; action=event["action"]
        if at.utcoffset() is None or previous is not None and at<=previous: raise ValueError("nonchronological events")
        previous=at
        if action=="enter":
            if active is not None: raise ValueError("position already open")
            v=open_vertical(event["long"],event["short"],at,count,fee_per_contract,max_age)
            if v.max_loss>balance: raise ValueError("insufficient capital")
            active=v; entered_at=at
        elif action in ("close","settle"):
            if active is None or at<=entered_at: raise ValueError("no prior entry")
            pnl=active.close(event["long"],event["short"],at,max_age) if action=="close" else active.settle(event["spot"],at)
            balance+=pnl; trades.append({"entry":entered_at.isoformat(),"exit":at.isoformat(),"action":action,"pnl":pnl,"equity":balance})
            active=None
        else: raise ValueError("unknown action")
    if active is not None: raise ValueError("unclosed position; missing exit or settlement")
    return {"capital":capital,"equity":balance,"trades":trades,"model":"European vertical, conservative quotes; realized P&L only"}
