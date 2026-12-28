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
        normal=[]; extra=[]; trans=[]; invis=[]
        for el in root.iter('Item'):
            if el.get('class') not in PART: continue
            props=el.find('Properties')
            if props is None: continue
            cf=g(props,'CFrame')
            if cf is None: cf=g(props,'InitialCoordinateFrame')
            if cf is None: cf=g(props,'CoordinateFrame')
            sz=g(props,'size')
            if sz is None: sz=g(props,'InitialSize')
            if sz is None: sz=g(props,'Size')
            if cf is None or sz is None: continue
            x,y,z=fl(cf,'X'),fl(cf,'Y'),fl(cf,'Z')
            w,h,d=fl(sz,'X'),fl(sz,'Y'),fl(sz,'Z')
            if w<=0 or h<=0 or d<=0: continue
            tr=st(g(props,'Transparency'))
            try: trv=float(tr) if tr else 0.0
            except Exception: trv=0.0
            r00=fl(cf,'R00'); r20=fl(cf,'R20')
            yaw=math.degrees(math.atan2(-r20,r00))
            c=st(g(props,'Color3uint8')); k=-1
            try:
                if c: k=co(int(c)&0xFFFFFF)
            except Exception: k=-1
            rec=[round(x),round(y),round(z),max(1,round(w)),max(1,round(h)),max(1,round(d)),round(yaw),k]
            if trv >= 0.995:
                invis.extend(rec+[0.02])      # 原文件里 Transparency≈1 的辅助块，极高版也放进去（近乎透明）
                continue
            if trv > 0.02:
                trans.extend(rec+[round(1.0-trv,3)])   # 半透明：极高版按真实透明度混合
                continue
            if max(w,d) < 3 and h < 3:
                extra.extend(rec)
            else:
                normal.extend(rec)
        files.append({'p':rel,'sz':os.path.getsize(p),'np':len(normal)//8,
                      'nx':len(extra)//8,'nt':len(trans)//9,'nv':len(invis)//9,
                      'd':normal,'x':extra,'t':trans,'v':invis})
out={'f':files,'col':cols}
s=json.dumps(out,separators=(',',':'),ensure_ascii=False)
open('data3d_ultra.json','w').write(s)
tgt=[f for f in files if f['p'].endswith('Room 200.rbxlx')][0]
print('total MB',round(len(s.encode())/1048576,2),'colors',len(cols))
print('Room200', 'np',tgt['np'],'nx',tgt['nx'],'nt',tgt['nt'],
      'shapeMB',round(len(json.dumps(tgt,separators=(",",":")).encode())/1048576,2))
print('all parts', sum(f['np']+f['nx']+f['nt'] for f in files))
