import json,gzip,struct,numpy as np
TY={'int8':'i8','uint8':'u8','int16':'i16','uint16':'u16','int32':'i32','uint32':'u32','float32':'f32'}
def write(path,meta,arr):
    """baslik uzunlugu(u32) + JSON + hizali bolumler, gzip"""
    sec=[];blob=bytearray()
    for n,a in arr.items():
        a=np.ascontiguousarray(a); 
        while len(blob)%4: blob.append(0)
        sec.append([n,TY[a.dtype.name],len(blob),a.size]); blob+=a.tobytes()
    h=json.dumps(dict(m=meta,s=sec),ensure_ascii=False,separators=(',',':')).encode()
    h+=b' '*(-len(h)%4); d=struct.pack('<I',len(h))+h+bytes(blob); z=gzip.compress(d,9,mtime=0); open(path,'wb').write(z); return len(d),len(z)
