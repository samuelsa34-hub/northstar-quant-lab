"""Paper-only Alpaca API adapter; injectable transport for offline tests.
Never supply live credentials. No automatic retries of order POSTs.
"""
import json,math
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import quote
from urllib.error import HTTPError

PAPER_BASE="https://paper-api.alpaca.markets/v2"

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def http_transport(method,url,headers,body):
    if not url.startswith(PAPER_BASE+"/"): raise ValueError("paper endpoint only")
    req=Request(url,data=None if body is None else json.dumps(body).encode(),headers=headers,method=method)
    with build_opener(NoRedirect()).open(req,timeout=10) as response:
        raw=response.read(2_000_001)
        if len(raw)>2_000_000: raise ValueError("oversized response")
        return json.loads(raw) if raw else None

class PaperAdapter:
    def __init__(self,key,secret,transport=http_transport):
        if not key or not secret: raise ValueError("paper credentials required")
        self._headers={"APCA-API-KEY-ID":key,"APCA-API-SECRET-KEY":secret,"Content-Type":"application/json"}
        self._transport=transport
    def _call(self,method,path,body=None):
        return self._transport(method,PAPER_BASE+path,self._headers.copy(),body)
    def account(self): return self._call("GET","/account")
    def positions(self): return self._call("GET","/positions")
    def clock(self): return self._call("GET","/clock")
    def order_by_client_id(self,client_id):
        if not client_id or len(client_id)>48: raise ValueError("client id")
        return self._call("GET","/orders:by_client_order_id?client_order_id="+quote(client_id,safe=""))
    def submit_limit(self,client_id,symbol,qty,side,limit_price,*,approved=False):
        """Explicit manual approval; whole shares, day limit only; no extended hours.
        On network failure, reconcile by client ID BEFORE deciding whether to retry.
        """
        if approved is not True: raise PermissionError("manual paper approval required")
        if not client_id or len(client_id)>48 or not symbol or not symbol.isascii() or not symbol.replace(".","").isalnum() or type(qty) is not int or qty<=0 or side not in ("buy","sell") or not math.isfinite(limit_price) or limit_price<=0:
            raise ValueError("order")
        clock=self.clock()
        if clock.get("is_open") is not True: raise ValueError("paper market closed")
        account=self.account()
        if account.get("trading_blocked") is not False or account.get("account_blocked") is not False: raise ValueError("account blocked/unverified")
        if side=="buy":
            cash=float(account["cash"])
            if not math.isfinite(cash) or qty*limit_price>cash: raise ValueError("cash-only limit")
        else:
            matches=[p for p in self.positions() if p["symbol"]==symbol]
            available=float(matches[0].get("qty_available",matches[0]["qty"])) if len(matches)==1 else 0
            if not math.isfinite(available) or qty>available: raise ValueError("no short")
        return self._call("POST","/orders",{"client_order_id":client_id,"symbol":symbol,"qty":str(qty),"side":side,"type":"limit","limit_price":str(limit_price),"time_in_force":"day","extended_hours":False})
