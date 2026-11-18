import sys; from brd import load
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
B=load(sys.argv[1]); out=sys.argv[2]
nets=sorted({s['net'] for s in B['segs']}|{p['net'] for p in B['pads'] if p['net'] and not p['net'].startswith('unconn')})
cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(nets)}; col['/GND']=(0.45,0.45,0.45,1)
fig,ax=plt.subplots(figsize=(18,18)); ax.set_xlim(-0.5,30.5); ax.set_ylim(30.5,-0.5); ax.set_aspect('equal')
ax.add_patch(Rectangle((0,0),30,30,fill=False,ec='k',lw=2))
for p in B['pads']:
    c=col.get(p['net'],(0.85,0.85,0.85,1))
    ax.add_patch(Rectangle((p['x']-p['w']/2,p['y']-p['h']/2),p['w'],p['h'],fc=c,ec='k',lw=0.3,alpha=0.6))
    ax.text(p['x'],p['y'],p['num'],fontsize=4,ha='center',va='center')
for s in B['segs']:
    ax.plot([s['x1'],s['x2']],[s['y1'],s['y2']],color=col[s['net']],lw=s['w']*36*18/31/1.0*0.95,solid_capstyle='round',ls='-' if s['layer']=='F.Cu' else ':',alpha=0.9)
for v in B['vias']:
    ax.add_patch(Circle((v['x'],v['y']),v['size']/2,fc='w',ec=col[v['net']],lw=1.5,zorder=5))
for r,(x,y,a) in B['fps'].items(): ax.text(x,y,r,fontsize=9,color='k',ha='center',va='center',weight='bold',zorder=6)
for i,n in enumerate(nets): ax.text(30.7,1+i*0.9,n,color=col[n],fontsize=10)
ax.set_xticks(range(0,31,2)); ax.set_yticks(range(0,31,2)); ax.grid(alpha=0.2)
plt.savefig(out,dpi=110,bbox_inches='tight')
