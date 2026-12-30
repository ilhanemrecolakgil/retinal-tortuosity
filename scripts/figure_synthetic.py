"""Synthetic vessels figure."""
import synthetic_vessels
from pathlib import Path
G=vars(synthetic_vessels)
globals().update({k:v for k,v in G.items() if not k.startswith('__')})
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'pdf.fonttype':42}); F=str(Path(__file__).resolve().parent.parent/'figures')+'/'
D=540;set_scale(D);k=D/1200;base=G['PATH_SMOOTH_SIGMA']
S=[('light\n(0.9 px)',base),('3 px',3.),('4 px',4.)]
V=[('Straight',0,0),('Straight, rough edges',0,1.),('Gentle bend',10,0),('Strong bend',40,0)]
f,ax=plt.subplots(3,4,figsize=(6.8,4.7))
for j,(nm,t12,jit) in enumerate(V):
    x,y=curve('line' if t12==0 else 'wave',82,t12/1000/k,.38,lam=120*k);x=x+48.3;y=y+48.2
    m=draw(x,y,5.,96,jit=jit,rng=np.random.default_rng(5));P=max((b['path'] for b in extract_branches(skeletonize(m))[0]),key=len)
    for i,(lab,sg) in enumerate(S):
        G['PATH_SMOOTH_SIGMA']=sg;sm,kap,ds,val=curvature_profile(P);v=lw_tort([P])*1000;a=ax[i,j]
        a.imshow(np.where(m,.8,1.),cmap='gray',vmin=0,vmax=1,interpolation='nearest')
        lc=LineCollection(np.stack([sm[:-1,::-1],sm[1:,::-1]],1),cmap='viridis_r',linewidths=1.8,capstyle='round');lc.set_array(1000*np.abs(kap[:-1]));lc.set_clim(0,150);a.add_collection(lc)
        yy,xx=np.nonzero(m);cy=(yy.min()+yy.max())/2;a.set_xlim(xx.min()-2,xx.max()+2);h=(xx.max()-xx.min()+4)/2*.66;a.set_ylim(cy+h,cy-h);a.set_xticks([]);a.set_yticks([]);[s.set_color('#ccc') for s in a.spines.values()]
        a.set_xlabel(f'measured {v:.0f}',labelpad=2)
        if i==0:a.set_title(f'{nm}\n(true {t12/k:.0f})',fontsize=8)
        if j==0:a.set_ylabel(lab)
f.tight_layout(rect=(0,.11,1,1),h_pad=1.4,w_pad=.5);c=f.add_axes([.32,.095,.36,.014]);cb=f.colorbar(lc,cax=c,orientation='horizontal');cb.set_label('local curvature (mrad per pixel)',fontsize=7.5);cb.ax.tick_params(labelsize=7);cb.outline.set_visible(False)
f.savefig(F+'synthetic.pdf')
