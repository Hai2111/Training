import re, numpy as np, cv2, sys
from scipy import ndimage
from brd import load
S=50  # px/mm
def raster(path):
    t=open(path).read()
    m=re.search(r'\(filled_polygon\n\t\t\t\(layer "B.Cu"\)\n\t\t\t\(pts\n(.*?)\n\t\t\t\)',t,re.S)
    pts=np.array([(float(x),float(y)) for x,y in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)',m[1])])
    img=np.zeros((30*S,30*S),np.uint8); cv2.fillPoly(img,[np.round(pts*S).astype(np.int32)],1); return img
a=raster('/mnt/user-data/uploads/Training/reviews/candidates/v6_500mA/stm8_rgb_usb_c_v2.kicad_pcb'); b=raster('out/stm8_rgb_usb_c_v2.kicad_pcb')
d=np.argwhere(a!=b); print('changed px',len(d),'bbox mm',d.min(0)[::-1]/S,d.max(0)[::-1]/S,'added copper px',int(((b==1)&(a==0)).sum()))
lab,n=ndimage.label(b); sizes=ndimage.sum(b,lab,range(1,n+1)); print('islands',n,[int(s) for s in sizes if s>50])
B=load('out/stm8_rgb_usb_c_v2.kicad_pcb'); main=np.argmax(sizes)+1
for v in B['vias']:
    if v['net']=='/GND': 
        if lab[int(v['y']*S),int(v['x']*S)]!=main: print('GND via not in plane',v)
# distance from hop copper to fill copper
hop=np.zeros_like(b)
for s in B['segs']:
    if s['layer']=='B.Cu' and s['net']=='/+5V': cv2.line(hop,(round(s['x1']*S),round(s['y1']*S)),(round(s['x2']*S),round(s['y2']*S)),1,round(s['w']*S))
for v in B['vias']:
    if v['net']=='/+5V': cv2.circle(hop,(round(v['x']*S),round(v['y']*S)),round(v['size']/2*S),1,-1)
dist=ndimage.distance_transform_edt(hop==0)/S
print('min gap hop->GND fill: %.3f mm'%dist[b==1].min())
o=np.argwhere((b==1)&(hop==1)); print('overlap px',len(o), (o.min(0)[::-1]/S, o.max(0)[::-1]/S) if len(o) else '')
ad=np.argwhere((b==1)&(a==0)); print('added at',ad[:,::-1]/S)
