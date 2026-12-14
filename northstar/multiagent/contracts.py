from dataclasses import dataclass,asdict
import hashlib,json,re,math

def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))

def digest(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()

SECRET=re.compile(r"sk-[A-Za-z0-9_-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i:api[_ -]?key|password|secret|authorization)\s*[:=]\s*[^\s,}]{6,}")
def safe_text(x,limit=24000):
    s=canonical(x)
    if len(s)>limit or SECRET.search(s): raise ValueError("payload too large or possible secret")
    return s

@dataclass(frozen=True)
class Case:
    case_id:str
    hypothesis:str
    strategy:str
    data_hash:str
    code_commit:str
    metrics:dict
    limitations:tuple
    synthetic:bool=True
    def validate(self):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",self.case_id): raise ValueError("case_id")
        if not self.hypothesis.strip() or not self.strategy or not re.fullmatch(r"[0-9a-f]{64}",self.data_hash) or not re.fullmatch(r"[0-9a-f]{7,64}",self.code_commit): raise ValueError("provenance")
        if not isinstance(self.synthetic,bool) or not isinstance(self.metrics,dict) or not self.metrics or not all(isinstance(k,str) and type(v) in (float,int) and math.isfinite(v) for k,v in self.metrics.items()): raise ValueError("metrics")
        if not isinstance(self.limitations,tuple) or not self.limitations or not all(isinstance(x,str) and x.strip() for x in self.limitations): raise ValueError("limitations")
        safe_text(asdict(self))
        return self
    def hash(self): return digest(asdict(self.validate()))

@dataclass(frozen=True)
class Review:
    verdict:str
    rationale:str
    evidence:tuple
    checks:tuple
    def as_dict(self): return asdict(self)

def parse_review(raw,allowed):
    if not isinstance(raw,str) or len(raw)>12000: raise ValueError("review size")
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError("duplicate key")
            d[k]=v
        return d
    obj=json.loads(raw,object_pairs_hook=unique)
    if not isinstance(obj,dict) or set(obj)!={"verdict","rationale","evidence","checks"} or obj["verdict"] not in ("pass","fail","abstain"): raise ValueError("review schema")
    if not isinstance(obj["rationale"],str) or not 1<=len(obj["rationale"].strip())<=2000: raise ValueError("rationale")
    for field in ("evidence","checks"):
        a=obj[field]
        if not isinstance(a,list) or len(a)>12 or not all(isinstance(x,str) and 1<=len(x)<=300 for x in a): raise ValueError(field)
    if not set(obj["evidence"])<=set(allowed): raise ValueError("unverified evidence pointer")
    if obj["verdict"]=="pass" and (not obj["evidence"] or not obj["checks"]): raise ValueError("unsupported pass")
    safe_text(obj)
    return Review(obj["verdict"],obj["rationale"],tuple(obj["evidence"]),tuple(obj["checks"]))
