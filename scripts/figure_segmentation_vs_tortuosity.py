# Values: Table 2 (pixel F1 and median absolute tortuosity error, means over the four datasets, 4-px smoothing)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'pdf.fonttype':42})
B='#1D6CAB';G='#8a8a8a';ink='#222222'
f,a=plt.subplots(figsize=(5.6,3.0))
for s,e in(((78.0,14.8),(77.0,12.4)),((82.8,12.3),(80.9,10.3)),((80.5,14.7),(80.6,12.6))):
    a.annotate('',e,s,arrowprops=dict(arrowstyle='->',color=B,lw=1.4,shrinkA=5,shrinkB=5))
a.plot([67.8],[12.9],'s',ms=8,color=G,ls='')
a.plot([77.4,78.0,80.5,82.8],[18.6,14.8,14.7,12.3],'o',ms=8,mfc='white',mec=B,mew=1.6,label='network')
a.plot([77.0,80.6,80.9],[12.4,12.6,10.3],'o',ms=8,color=B,label='network + thin-vessel recovery')
for t,x,y,h,dx,dy in(('Tracer only',67.8,12.9,'center',0,9),('VascX',77.4,18.6,'left',9,-3),('Zero-shot',78.0,14.8,'right',-9,-3),('Zero-shot\n+ recovery',77.0,12.4,'right',-9,-8),
  ('Adapted',80.5,14.7,'left',9,-3),('Adapted\n+ recovery',80.6,12.6,'right',-8,-12),('FSG-Net',82.8,12.3,'left',9,-3),('FSG-Net + recovery',80.9,10.3,'left',9,-3)):
    a.annotate(t,(x,y),(dx,dy),textcoords='offset points',ha=h,color=ink)
a.set(xlim=(66,88),ylim=(8,20),xlabel='Pixel F1, mean over four datasets (%)',ylabel='Median absolute\ntortuosity error (%)')
a.spines[['top','right']].set_visible(False);a.legend(frameon=False,loc='upper left',fontsize=7.5)
f.tight_layout();f.savefig(str(__import__('pathlib').Path(__file__).resolve().parent.parent/'figures'/'segmentation_vs_tortuosity.pdf'))
