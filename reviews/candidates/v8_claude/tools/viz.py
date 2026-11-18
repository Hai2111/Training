import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from kit import F,B
def render(b,out,title=''):
    nets=sorted({p['net'] for p in b.pads() if p['net'] and not p['net'].startswith('unconn')})
    cm=plt.get_cmap('tab20'); col={n:cm(i%20) for i,n in enumerate(nets)}; col['/GND']=(0.45,0.45,0.45,1)
    fig,ax=plt.subplots(figsize=(17,17)); ax.set_xlim(-0.5,30.5); ax.set_ylim(30.5,-0.5); ax.set_aspect('equal')
    ax.add_patch(Rectangle((0,0),30,30,fill=False,ec='k',lw=2))
    for ref in b.fp:
        x0,y0,x1,y1=b.crt(ref); ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,ec=(0.8,0.2,0.8),lw=0.6,ls='--'))
        ax.text((x0+x1)/2,(y0+y1)/2,ref,fontsize=9,weight='bold',ha='center',va='center',zorder=6)
    for p in b.pads():
        if p['type']=='np_thru_hole': ax.add_patch(Circle((p['ax'],p['ay']),0.325,fc='w',ec='k')); continue
        c=col.get(p['net'],(0.87,0.87,0.87,1))
        ax.add_patch(Rectangle((p['ax']-p['aw']/2,p['ay']-p['ah']/2),p['aw'],p['ah'],fc=c,ec='k',lw=0.3,alpha=0.6))
        ax.text(p['ax'],p['ay'],p['num'],fontsize=4,ha='center',va='center')
    k=17*72/31
    for g in b.segs:
        ax.plot([g['a'][0],g['b'][0]],[g['a'][1],g['b'][1]],color=col[g['net']],lw=g['w']*k,solid_capstyle='round',ls='-' if g['layer']==F else (0,(1,1.2)),alpha=0.9 if g['layer']==F else 0.6)
    for v in b.vias: ax.add_patch(Circle(v['c'],0.3,fc='w',ec=col[v['net']],lw=1.5,zorder=5))
    for i,n in enumerate(nets): ax.text(30.7,1+i*0.9,n,color=col[n],fontsize=10)
    ax.set_xticks(range(0,31)); ax.set_yticks(range(0,31)); ax.grid(alpha=0.2); ax.set_title(title)
    plt.savefig(out,dpi=100,bbox_inches='tight'); plt.close()
