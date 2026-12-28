import struct, lz4.block, sys, math

PART = {'Part','MeshPart','WedgePart','CornerWedgePart','TrussPart','UnionOperation',
        'NegateOperation','Seat','SpawnLocation','VehicleSeat'}

class R:
    def __init__(self, b): self.b=b; self.p=0
    def u8(self):
        v=self.b[self.p]; self.p+=1; return v
    def i32(self):
        v=struct.unpack_from('<i',self.b,self.p)[0]; self.p+=4; return v
    def u32(self):
        v=struct.unpack_from('<I',self.b,self.p)[0]; self.p+=4; return v
    def f32(self, n=1):
        v=struct.unpack_from('<%df'%n,self.b,self.p); self.p+=4*n; return v
    def s(self):
        n=self.i32()
        v=self.b[self.p:self.p+n].decode('utf-8','replace'); self.p+=n; return v
    def take(self, n):
        v=self.b[self.p:self.p+n]; self.p+=n; return v

VALUES = {
 0x01: lambda r: r.s(),
 0x02: lambda r: r.u8()!=0,
 0x03: lambda r: r.i32(),
 0x04: lambda r: r.f32()[0],
 0x05: lambda r: struct.unpack_from('<d',r.b,r.p)[0],
 0x06: lambda r: (r.f32()[0], r.i32()),
 0x07: lambda r: (r.f32(4), r.i32(), r.i32()),
 0x08: lambda r: r.f32(6),
 0x09: lambda r: r.take(4),
 0x0A: lambda r: r.take(4),
 0x0B: lambda r: r.u32(),
 0x0C: lambda r: r.f32(3),
 0x0D: lambda r: r.f32(2),
 0x0E: lambda r: r.f32(3),
 0x0F: lambda r: struct.unpack_from('<2h',r.b,r.p),
 0x10: lambda r: r.f32(12),
 0x11: lambda r: r.f32(4),
 0x12: lambda r: r.u32(),
 0x13: lambda r: r.i32(),
 0x14: lambda r: r.take(6),
 0x15: lambda r: (r.i32(), [r.f32(2) for _ in range(0)]),
 0x17: lambda r: r.f32(2),
 0x18: lambda r: r.f32(4),
 0x1A: lambda r: r.take(3),
 0x1B: lambda r: r.i32(),
 0x1C: lambda r: r.i32(),
 0x1D: lambda r: r.i32(),
 0x1E: lambda r: r.i32(),
 0x1F: lambda r: r.f32(1),
 0x20: lambda r: r.i32(),
}

def parse(path):
    f=open(path,'rb').read()
    assert f[:8]==b'<roblox!'
    p=14
    ver,cls,inst=struct.unpack_from('<HII',f,p); p+=10+8
    names={}; refs={}; props={}
    chunks={}
    while p < len(f):
        name=f[p:p+4]; cl,ul,res=struct.unpack_from('<III',f,p+4); p+=16
        raw=f[p:p+(cl or ul)]; p+=(cl or ul)
        if name==b'END': break
        data = lz4.block.decompress(raw, uncompressed_size=ul) if cl else raw
        chunks[name]=chunks.get(name,0)+1
        r=R(data)
        if name==b'INST':
            cid=r.i32(); cname=r.s(); fmt=r.u8(); n=r.i32()
            ids=[r.i32() for _ in range(n)]
            names[cid]=cname; refs[cid]=ids
            for i in ids: props.setdefault(i,{})
        elif name==b'PROP':
            cid=r.i32(); pname=r.s(); t=r.u8()
            fn=VALUES.get(t)
            if fn is None:
                print('  ! unknown type', hex(t), pname, 'class', names.get(cid)); continue
            ids=refs.get(cid,[])
            for i in ids:
                try: v=fn(r)
                except Exception as e:
                    print('  ! prop fail', pname, e); break
                props.setdefault(i,{})[pname]=v
    parts=[]
    for cid,ids in refs.items():
        if names.get(cid) not in PART: continue
        for i in ids:
            d=props.get(i,{})
            cf=d.get('CFrame'); sz=d.get('size')
            if not cf or not sz: continue
            x,y,z=cf[0:3]; R9=cf[3:12]; w,h,dd_=sz
            if w<=0 or h<=0 or dd_<=0: continue
            yaw=math.degrees(math.atan2(-R9[6],R9[0]))
            parts.append((x,y,z,w,h,dd_,yaw))
    return names, refs, props, parts, chunks

if __name__=='__main__':
    for f in sys.argv[1:]:
        names,refs,props,parts,chunks=parse(f)
        print('==',f,'classes',len(names),'insts',sum(len(v) for v in refs.values()),
              'parts',len(parts),'chunks',chunks)
        for t in parts[:3]: print('   ', [round(v,1) for v in t])
