"""SQLite experiment history and append-only application event log.
Local single-user store, not a tamper-proof external audit service.
"""
import sqlite3,json,uuid
from datetime import datetime,timezone
from .contracts import canonical,digest,safe_text

class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY,case_hash TEXT NOT NULL,case_json TEXT NOT NULL,status TEXT NOT NULL,report TEXT);
        CREATE TABLE IF NOT EXISTS events(run_id TEXT NOT NULL,seq INTEGER NOT NULL,at TEXT NOT NULL,kind TEXT NOT NULL,payload TEXT NOT NULL,prev_hash TEXT NOT NULL,hash TEXT NOT NULL,PRIMARY KEY(run_id,seq));
        """)
    def start(self,case):
        from dataclasses import asdict
        run=uuid.uuid4().hex
        with self.db:self.db.execute("INSERT INTO runs VALUES(?,?,?,'running',NULL)",(run,case.hash(),safe_text(asdict(case))))
        return run
    def event(self,run,kind,data):
        payload=safe_text(data,100000);at=datetime.now(timezone.utc).isoformat()
        with self.db:
            row=self.db.execute("SELECT seq,hash FROM events WHERE run_id=? ORDER BY seq DESC LIMIT 1",(run,)).fetchone()
            seq,prev=(row[0]+1,row[1]) if row else (1,"0"*64)
            h=digest([run,seq,at,kind,payload,prev])
            self.db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?)",(run,seq,at,kind,payload,prev,h))
        return h
    def finish(self,run,report):
        with self.db:
            n=self.db.execute("UPDATE runs SET status=?,report=? WHERE id=? AND status='running'",(report["status"],safe_text(report,200000),run)).rowcount
            if n!=1: raise ValueError("run not active")
    def report(self,run):
        row=self.db.execute("SELECT report FROM runs WHERE id=?",(run,)).fetchone()
        if not row or row[0] is None: raise ValueError("report unavailable")
        return json.loads(row[0])
    def list(self):
        return [{"run_id":a,"case_hash":b,"status":c} for a,b,c in self.db.execute("SELECT id,case_hash,status FROM runs ORDER BY rowid DESC")]
    def verify(self,run):
        prev="0"*64;seq=0
        for n,at,k,p,link,h in self.db.execute("SELECT seq,at,kind,payload,prev_hash,hash FROM events WHERE run_id=? ORDER BY seq",(run,)):
            seq+=1
            if n!=seq or link!=prev or digest([run,n,at,k,p,link])!=h:return False
            prev=h
        return seq>0
    def close(self):self.db.close()
