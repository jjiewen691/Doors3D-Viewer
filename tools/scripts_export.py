import os, re, hashlib, zipfile, xml.etree.ElementTree as ET
ROOT='/tmp/DoorsFiles'
OUT='/home/user/Doubao/chats/33448066049296898/doors_scripts'
os.makedirs(OUT, exist_ok=True)
def g(props,name):
    for ch in props:
        if ch.get('name')==name: return ch
    return None
def st(el): return (el.text or '') if el is not None else ''
seen={}; idx=[]
files=[]
for dp,dn,fn in os.walk(ROOT):
    if '.git' in dp: continue
    for f in sorted(fn):
        if not f.lower().endswith(('.rbxlx','.rbxmx')): continue
        files.append(os.path.join(dp,f))
total=0
for p in files:
    rel=os.path.relpath(p,ROOT)
    safe=re.sub(r'[\\/:*?"<>|]','_',rel.rsplit('.',1)[0])
    d=os.path.join(OUT,safe); 
    try: root=ET.parse(p).getroot()
    except Exception as e:
        continue
    n=0
    def walk(item, path):
        global total, n
        cls=item.get('class'); props=item.find('Properties')
        name=''
        if props is not None:
            e=g(props,'Name')
            if e is not None: name=st(e).strip()
        np=path+[name] if name else path
        if cls in ('Script','LocalScript','ModuleScript') and props is not None:
            src=st(g(props,'Source'))
            if src.strip():
                h=hashlib.md5(src.encode()).hexdigest()
                n+=1
                if h in seen:
                    idx.append((rel,' / '.join(np),cls,len(src),'重复:'+seen[h]))
                else:
                    os.makedirs(d, exist_ok=True)
                    fn2='%03d_%s_%s.lua'%(n, cls, re.sub(r'[\\/:*?"<>|]','_',name)[:40] or 'Script')
                    with open(os.path.join(d,fn2),'w') as fp: fp.write(src)
                    seen[h]=os.path.join(safe,fn2)
                    total+=len(src)
                    idx.append((rel,' / '.join(np),cls,len(src),seen[h]))
        for c in item.findall('Item'):
            walk(c, np)
    for it in root.findall('Item'):
        walk(it,[])
with open(os.path.join(OUT,'脚本索引.txt'),'w') as fp:
    fp.write('DoorsFiles 脚本导出索引\n源文件\t脚本路径\t类型\t字符数\t导出文件\n')
    for r in idx:
        fp.write('\t'.join(str(x) for x in r)+'\n')
print('scripts',len(idx),'unique bytes',total)
