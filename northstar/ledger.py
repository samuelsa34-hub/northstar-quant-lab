"""Durable local paper-only order ledger, atomic SQLite transactions."""
import sqlite3,json,math
from datetime import datetime

class PaperLedger:
    def __init__(self,path,initial_cash=100000.,cost_bps=3.):
        if not math.isfinite(initial_cash) or initial_cash<=0 or not math.isfinite(cost_bps) or not 0<=cost_bps<10000: raise ValueError("config")
        self.db=sqlite3.connect(path,timeout=10,isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS account(id INTEGER PRIMARY KEY CHECK(id=1),cash REAL NOT NULL,rate REAL NOT NULL,halt INTEGER NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS positions(symbol TEXT PRIMARY KEY,qty REAL NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS fills(id TEXT PRIMARY KEY,payload TEXT NOT NULL,result TEXT NOT NULL)")
        self.db.execute("INSERT OR IGNORE INTO account VALUES(1,?,?,0)",(initial_cash,cost_bps/10000))
        if self.db.execute("SELECT rate FROM account WHERE id=1").fetchone()[0]!=cost_bps/10000: self.db.close(); raise ValueError("cost configuration differs")
    def close(self): self.db.close()
    def halt(self): self.db.execute("UPDATE account SET halt=1 WHERE id=1")
    def snapshot(self):
        cash,rate,halt=self.db.execute("SELECT cash,rate,halt FROM account WHERE id=1").fetchone()
        return {"cash":cash,"halted":bool(halt),"positions":dict(self.db.execute("SELECT symbol,qty FROM positions"))}
    def submit(self,id,symbol,quantity,bid,ask,quote_time,now,max_age=5.):
        if not id or not symbol or not math.isfinite(quantity) or quantity==0: raise ValueError("order")
        payload=json.dumps([symbol,quantity],separators=(",",":"))
        self.db.execute("BEGIN IMMEDIATE")
        try:
            prior=self.db.execute("SELECT payload,result FROM fills WHERE id=?",(id,)).fetchone()
            if prior:
                if prior[0]!=payload: raise ValueError("id conflict")
                self.db.execute("COMMIT"); return json.loads(prior[1])
            if any(t.utcoffset() is None for t in (quote_time,now)) or not math.isfinite(max_age) or not 0<=(now-quote_time).total_seconds()<=max_age: raise ValueError("stale/future quote")
            if not all(math.isfinite(x) for x in (bid,ask)) or not 0<bid<=ask: raise ValueError("quote")
            cash,rate,halt=self.db.execute("SELECT cash,rate,halt FROM account WHERE id=1").fetchone()
            if halt: raise ValueError("halted")
            row=self.db.execute("SELECT qty FROM positions WHERE symbol=?",(symbol,)).fetchone()
            pos=(row[0] if row else 0)+quantity
            price=ask if quantity>0 else bid; fee=abs(quantity)*price*rate; cash-=quantity*price+fee
            if cash<0 or pos<0 or not all(math.isfinite(x) for x in (cash,pos,fee)): raise ValueError("cash or position")
            result={"id":id,"symbol":symbol,"qty":quantity,"price":price,"fee":fee,"mode":"local_paper"}
            self.db.execute("UPDATE account SET cash=? WHERE id=1",(cash,))
            self.db.execute("INSERT INTO positions VALUES(?,?) ON CONFLICT(symbol) DO UPDATE SET qty=excluded.qty",(symbol,pos))
            self.db.execute("INSERT INTO fills VALUES(?,?,?)",(id,payload,json.dumps(result)))
            self.db.execute("COMMIT"); return result
        except BaseException:
            self.db.execute("ROLLBACK"); raise
    def reconcile(self,external_cash,external_positions,tolerance=.01):
        if not math.isfinite(tolerance) or tolerance<0: raise ValueError("tolerance")
        s=self.snapshot()
        valid=math.isfinite(external_cash) and all(math.isfinite(v) for v in external_positions.values())
        match=valid and abs(s["cash"]-external_cash)<=tolerance and all(abs(s["positions"].get(k,0)-external_positions.get(k,0))<=1e-8 for k in set(s["positions"])|set(external_positions))
        if not match: self.halt()
        return match
