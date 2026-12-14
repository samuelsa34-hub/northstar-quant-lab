"""Marcenko-Pastur-inspired eigenvalue clipping for sample correlation."""
import numpy as np

def clean(returns):
    r=np.asarray(returns,float)
    if r.ndim!=2 or r.shape[0]<=r.shape[1]+1 or r.shape[1]<2 or not np.isfinite(r).all() or (r.std(axis=0)==0).any():
        raise ValueError("finite nonconstant T x N data, T>N+1 required")
    T,N=r.shape; corr=np.corrcoef(r,rowvar=False)
    vals,vecs=np.linalg.eigh(corr); edge=(1+np.sqrt(N/(T-1)))**2
    mask=vals<=edge
    clipped=vals.copy()
    if mask.any(): clipped[mask]=vals[mask].mean()
    C=(vecs*clipped)@vecs.T; d=np.sqrt(np.diag(C)); C=C/d[:,None]/d[None,:]
    return {"raw":corr,"clean":C,"eigenvalues":vals,"edge":edge,"bulk_count":int(mask.sum())}

def minvar(c):
    inv=np.linalg.solve(c,np.ones(len(c))); return inv/inv.sum()

def demo(seed=7):
    """Known one-factor covariance, multiple independent train/test splits."""
    rng=np.random.default_rng(seed); n=30; T=80
    true=np.full((n,n),.25); np.fill_diagonal(true,1.)
    L=np.linalg.cholesky(true); stats=[]
    for _ in range(40):
        train=rng.standard_normal((T,n))@L.T
        test=rng.standard_normal((500,n))@L.T
        c=clean(train); row=[]
        for key in ("raw","clean"):
            w=minvar(c[key]); row.append(float(np.var(test@w,ddof=1)))
        stats.append(row)
    a=np.array(stats)
    return {"raw_mean_oos_variance":float(a[:,0].mean()),"clean_mean_oos_variance":float(a[:,1].mean()),"clean_win_fraction":float(np.mean(a[:,1]<a[:,0]))}
