"""Synthetic vessels of known curvature, measured with the tracer code of notebook 1.
Running this file prints measured against true curvature for each image size and smoothing (sweep.csv)."""
from pathlib import Path
import json,ast,copy,warnings,numpy as np,pandas as pd
warnings.filterwarnings('ignore')
nb=json.load(open(Path(__file__).resolve().parent.parent/'notebooks'/'1_main_experiments.ipynb'))['cells']
def load(i,stop=None):
    src='\n'.join(l for l in ''.join(nb[i]['source']).splitlines() if not l.startswith(('!','%')))
    for nd in ast.parse(src).body:
        if isinstance(nd,(ast.Import,ast.ImportFrom)) and 'google' in ast.unparse(nd): continue
        if isinstance(nd,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.Assign,ast.Try)):
            try: exec(compile(ast.Module([nd],[]),f'c{i}','exec'),globals())
            except Exception as e: pass
load(6);load(8)
from skimage.morphology import skeletonize
from PIL import Image
_floors('B')
def draw(x,y,w,size,ss=4,jit=0,rng=None,corr=3):
    # exact vessel of width w around the curve, supersampled then thresholded at 50% coverage
    H=W=size*ss; yy,xx=np.mgrid[:H,:W]; from scipy.spatial import cKDTree
    t=cKDTree(np.c_[y,x]); d,_=t.query(np.c_[(yy.ravel()+.5)/ss-.5,(xx.ravel()+.5)/ss-.5],distance_upper_bound=w)
    m=(d<=w/2).reshape(H,W).reshape(size,ss,size,ss).mean((1,3))
    if jit:   # hand-drawn edge: smooth random field moves the boundary by ~jit px
        n=ndi.gaussian_filter(rng.standard_normal((size,size)),corr);n/=n.std()
        sd=ndi.distance_transform_edt(m>.5)-ndi.distance_transform_edt(m<=.5)
        return sd+jit*n>0
    return m>=.5
def measure(m):
    br,_,_=extract_branches(skeletonize(m)); P=[b['path'] for b in br if tortuosity_metrics(b['path'])['length_px']>=MIN_BRANCH_LEN]
    return lw_tort(P)*1000 if P else np.nan
def curve(kind,L,k0,ang,lam=None):
    s=np.linspace(0,L,int(L*8)); h=s[1]-s[0]
    if kind=='line': kap=0*s
    elif kind=='arc': kap=k0+0*s
    else: kap=k0*np.pi/2*np.sin(2*np.pi*s/lam)     # mean |kappa| = k0
    th=ang+np.cumsum(kap)*h; 
    if kind=='wave': th-=np.mean(th)-ang
    x=np.cumsum(np.cos(th))*h;y=np.cumsum(np.sin(th))*h
    return x-x.mean(),y-y.mean()

if __name__ == '__main__':
    rows=[]
    for ds,D in(('DRIVE',540),('STARE',650),('CHASE_DB1',920),('HRF',1200)):
        set_scale(D);k=D/1200;base=PATH_SMOOTH_SIGMA
        for seed in range(30):
            rng=np.random.default_rng(seed);L=rng.uniform(90,200)*max(k,.5);w=rng.uniform(5,14)*k;ang=rng.uniform(0,np.pi);off=rng.random(2);size=int(L+40)
            for t12 in(0,5,10,20,40):
                x,y=curve('line' if t12==0 else 'wave',L,t12/1000/k,ang,lam=120*k);x=x+size/2+off[0];y=y+size/2+off[1]
                for jit in(0,1.):
                    m=draw(x,y,w,size,jit=jit,rng=np.random.default_rng(seed+99))
                    P=[b['path'] for b in extract_branches(skeletonize(m))[0]]
                    for sg in('paper',2,3,4,5,6):
                        globals()['PATH_SMOOTH_SIGMA']=base if sg=='paper' else float(sg)
                        Q=[p for p in P if tortuosity_metrics(p)['length_px']>=max(MIN_BRANCH_LEN,6*PATH_SMOOTH_SIGMA)]
                        rows.append((ds,str(sg),t12,t12/k,jit,lw_tort(Q)*1000 if Q else np.nan))
                    globals()['PATH_SMOOTH_SIGMA']=base
    R=pd.DataFrame(rows,columns='ds sigma t12 true jit meas'.split());R.to_csv('sweep.csv',index=False)
    print('true');print(R.groupby(['ds','t12']).true.first().unstack().round(1).to_string())
    print('measured, clean edges');print(R[R.jit==0].pivot_table(index=['ds','sigma'],columns='t12',values='meas',sort=False).round(1).to_string())
    print('measured, rough edges');print(R[R.jit==1].pivot_table(index=['ds','sigma'],columns='t12',values='meas',sort=False).round(1).to_string())
    print('missing share');print(R.assign(n=R.meas.isna()).pivot_table(index='ds',columns='sigma',values='n').round(2).to_string())
