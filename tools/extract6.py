import os, json, xml.etree.ElementTree as ET
ROOT='/tmp/DoorsFiles'
CONTAINER={'Workspace','Lighting','Terrain','Model','Folder','Accessory','Tool','Configuration','ReplicatedStorage','ServerStorage',
 'ScreenGui','SurfaceGui','BillboardGui','ScrollingFrame','Frame','SoundGroup','StarterPlayer','StarterGui','Players','Sky','Atmosphere'}
PART={'Part','MeshPart','WedgePart','CornerWedgePart','TrussPart','UnionOperation','NegateOperation','Seat','SpawnLocation','VehicleSeat'}
SCRIPT={'Script','LocalScript','ModuleScript'}
names=[];ni={};classes=[];ci={};colors=[];coi={}
def nm(s):
    if s not in ni: ni[s]=len(names); names.append(s)
    return ni[s]
def cl(s):
    if s not in ci: ci[s]=len(classes); classes.append(s)
    return ci[s]
def co(v):
    if v not in coi: coi[v]=len(colors); colors.append(v)
    return coi[v]
def g(props,name):
    if props is None: return None
    for ch in props:
        if ch.get('name')==name: return ch
    return None
def v3(el):
    if el is None: return None
    try: return (float(el.findtext('X') or 0),float(el.findtext('Y') or 0),float(el.findtext('Z') or 0))
    except Exception: return None
def st(el):
    return (el.text or '').strip() if el is not None else ''

MIN_AREA=9
def walk(item, depth, nodes, chmap, parent):
    cls=item.get('class'); props=item.find('Properties')
    name=st(g(props,'Name'))[:50] if props is not None else ''
    idx=None
    if cls in PART:
        cf=g(props,'CFrame') or g(props,'InitialCoordinateFrame') or g(props,'CoordinateFrame')
        sz=g(props,'size') or g(props,'InitialSize') or g(props,'Size')
        pos=v3(cf); size=v3(sz)
        tr=st(g(props,'Transparency'))
        try: tsp=int(round(float(tr)*10)) if tr else -1
        except Exception: tsp=-1
        if pos and size:
            w=max(1,round(size[0])); d=max(1,round(size[2]))
            if w*d>=MIN_AREA and tsp!=10:
                c=st(g(props,'Color3uint8')); k=-1
                try:
                    if c: k=co(int(c)&0xFFFFFF)
                except Exception: k=-1
                nodes.append([cl(cls),nm(name),0,round(pos[0]),round(pos[2]),w,d,k,-1,round(pos[1]),round(size[1])])
                idx=len(nodes)-1
    elif cls in SCRIPT:
        nodes.append([cl(cls),nm(name),0,-1,-1,-1,-1,-1,len(st(g(props,'Source')))])
        idx=len(nodes)-1
    elif cls in CONTAINER:
        nodes.append([cl(cls),nm(name),0,-1,-1,-1,-1,-1,-1])
        idx=len(nodes)-1
    if idx is not None and parent>=0:
        nodes[parent][2]=1
        chmap.setdefault(str(parent),[]).append(idx)
    nxt = idx if idx is not None else parent
    if depth<13:
        for c2 in item.findall('Item'):
            walk(c2, depth+1, nodes, chmap, nxt)

files=[]
for dp,dn,fn in os.walk(ROOT):
    if '.git' in dp: continue
    for f in sorted(fn):
        p=os.path.join(dp,f); rel=os.path.relpath(p,ROOT); ext=f.lower().rsplit('.',1)[-1]
        e={'p':rel,'sz':os.path.getsize(p),'x':ext}
        if ext in ('rbxlx','rbxmx'):
            try:
                r=ET.parse(p).getroot(); nodes=[]; chmap={}
                for it in r.findall('Item'): walk(it,0,nodes,chmap,-1)
                e['t']=nodes; e['ch']=chmap
                e['np']=sum(1 for n in nodes if n[3]!=-1)
                e['ns']=sum(1 for n in nodes if classes[n[0]] in SCRIPT)
            except Exception as ex:
                e['err']=str(ex)[:80]
        files.append(e)
data={'f':files,'n':names,'c':classes,'col':colors}
s=json.dumps(data,ensure_ascii=False,separators=(',',':'))
open('data6.json','w').write(s)
print('MB',round(len(s.encode())/1048576,2),'nodes',sum(len(f.get('t',[])) for f in files),'parts',sum(f.get('np',0) for f in files),'names',len(names),'colors',len(colors))
