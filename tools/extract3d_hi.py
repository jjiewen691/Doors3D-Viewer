import os, json, math, xml.etree.ElementTree as ET
ROOT='/tmp/DoorsFiles'
PART={'Part','MeshPart','WedgePart','CornerWedgePart','TrussPart','UnionOperation','NegateOperation','Seat','SpawnLocation','VehicleSeat'}
colidx={}; cols=[]
def co(v):
    if v not in colidx: colidx[v]=len(cols); cols.append(v)
    return colidx[v]
def g(props,name):
    for ch in props:
        if ch.get('name')==name: return ch
    return None
def st(el): return (el.text or '').strip() if el is not None else ''
def fl(el,tag):
    try: return float(el.findtext(tag) or 0)
    except Exception: return 0.0

files=[]
for dp,dn,fn in os.walk(ROOT):
    if '.git' in dp: continue
    for f in sorted(fn):
        p=os.path.join(dp,f); rel=os.path.relpath(p,ROOT); ext=f.lower().rsplit('.',1)[-1]
        if ext not in ('rbxlx','rbxmx'): continue
        try: root=ET.parse(p).getroot()
        except Exception: continue
        normal=[]; extra=[]
        for el in root.iter('Item'):
            if el.get('class') not in PART: continue
            props=el.find('Properties')
            if props is None: continue
            cf=g(props,'CFrame') or g(props,'InitialCoordinateFrame') or g(props,'CoordinateFrame')
            sz=g(props,'size') or g(props,'InitialSize') or g(props,'Size')
            if cf is None or sz is None: continue
            x,y,z=fl(cf,'X'),fl(cf,'Y'),fl(cf,'Z')
            w,h,d=fl(sz,'X'),fl(sz,'Y'),fl(sz,'Z')
            if w<=0 or h<=0 or d<=0: continue
            tr=st(g(props,'Transparency'))
            try:
                if tr and float(tr)>=0.995: continue   # 完全看不见的才丢
            except Exception: pass
            cfg=el.find('Properties')
            r00=fl(cf,'R00'); r20=fl(cf,'R20')
            yaw=math.degrees(math.atan2(-r20,r00))
            c=st(g(props,'Color3uint8')); k=-1
            try:
                if c: k=co(int(c)&0xFFFFFF)
            except Exception: k=-1
            rec=[round(x),round(y),round(z),max(1,round(w)),max(1,round(h)),max(1,round(d)),round(yaw),k]
            if max(w,d) < 3 and h < 3:
                extra.extend(rec)
            else:
                normal.extend(rec)
        files.append({'p':rel,'sz':os.path.getsize(p),'np':len(normal)//8,'nx':len(extra)//8,'d':normal,'x':extra})
out={'f':files,'col':cols}
s=json.dumps(out,separators=(',',':'),ensure_ascii=False)
open('data3d_hi.json','w').write(s)
print('MB',round(len(s.encode())/1048576,2),'files',sum(1 for f in files if f['np']),'parts',sum(f['np'] for f in files),'extra',sum(f['nx'] for f in files),'colors',len(cols))
