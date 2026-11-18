"""Translate a whole KiCad board by (DX,DY) and set aux/grid origin. Footprint-internal geometry is relative and left alone."""
import sys, re
SRC,OUT,DX,DY,OX,OY=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7])
s=open(SRC,encoding='utf-8',newline='').read()
SHIFT={'at','start','end','mid','center','xy'}
tok=re.compile(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()"]+')
out=[]; last=0; stack=[]; pending=None   # pending: [remaining numbers, axis]
fmt=lambda v: ('%.6f'%v).rstrip('0').rstrip('.') if abs(v-round(v))>1e-9 else str(int(round(v)))
prev_open=False; cnt=0
for m in tok.finditer(s):
    t=m.group()
    if t=='(':
        prev_open=True; continue
    if prev_open:
        prev_open=False; stack.append(t)
        head=t; parent=stack[-2] if len(stack)>1 else None
        infp='footprint' in stack[:-1]
        ok=False
        if head in SHIFT:
            if infp: ok=(head=='at' and parent=='footprint')
            else: ok=parent not in ('setup','pcbplotparams')
        pending=[0] if ok else None
        continue
    if t==')':
        stack.pop(); pending=None; continue
    if pending is not None and pending[0]<2:
        try: v=float(t)
        except ValueError: pending=None; continue
        v+= DX if pending[0]==0 else DY
        out.append(s[last:m.start()]); out.append(fmt(v)); last=m.end(); pending[0]+=1; cnt+=1
        if pending[0]==2: pending=None
out.append(s[last:]); s2=''.join(out)
nl='\r\n' if '\r\n' in s2 else '\n'
s2=re.sub(r'\n\t\t\(aux_axis_origin[^)]*\)\r?|\n\t\t\(grid_origin[^)]*\)\r?','',s2)
i=s2.index('(pcbplotparams'); j=s2.rfind('\n',0,i)+1
s2=s2[:j]+f'\t\t(aux_axis_origin {fmt(OX)} {fmt(OY)}){nl}\t\t(grid_origin {fmt(OX)} {fmt(OY)}){nl}'+s2[j:]
open(OUT,'w',encoding='utf-8',newline='').write(s2)
print('shifted coordinate pairs:',cnt//2)
