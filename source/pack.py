"""Shrinks what the game downloads: raw/world/*.bin -> battle/world/*.binz (gzip), raw/models/*.glb -> battle/models/*.glbz (WebP texture inside, then gzip)"""
import glob,gzip,io,json,os,struct,sys
from PIL import Image
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));z=lambda b:gzip.compress(b,9,mtime=0);tot=[0,0]
def put(p,b,n): 
    if not os.path.exists(p) or open(p,'rb').read()!=b: open(p,'wb').write(b)
    tot[0]+=n;tot[1]+=len(b);print(os.path.basename(p),n,len(b))
def webp(b):
    n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];V=j['bufferViews'];parts=[B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in V]
    for t in j['textures']: t.setdefault('extensions',{})['EXT_texture_webp']={'source':t.pop('source')}
    for i in j['images']:
        im=Image.open(io.BytesIO(parts[i['bufferView']]));o=io.BytesIO();im.save(o,'WEBP',quality=93,method=6,alpha_quality=100,exact=True);q=Image.open(io.BytesIO(o.getvalue())).convert('RGB');e=np.asarray(im.convert('RGB'),float)-np.asarray(q,float);print('  ',im.size,im.mode,'average error %.2f of 255'%np.abs(e).mean());parts[i['bufferView']]=o.getvalue();i['mimeType']='image/webp'
    for k in('extensionsUsed','extensionsRequired'): j[k]=sorted({*j.get(k,[]),'EXT_texture_webp'})
    out=b''
    for v,p in zip(V,parts): out+=b'\0'*(-len(out)%4);v['byteOffset']=len(out);v['byteLength']=len(p);out+=p
    out+=b'\0'*(-len(out)%4);j['buffers']=[{'byteLength':len(out)}];s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);return struct.pack('<4sII',b'glTF',2,28+len(s)+len(out))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(out),b'BIN\0')+out
for f in sorted(glob.glob(R+'/raw/world/*.json')+glob.glob(R+'/raw/world/*.jpg')):      # the index and the light map belong to the .bin: always together
    b=open(f,'rb').read();q=R+'/battle/world/'+os.path.basename(f);old=open(q,'rb').read() if os.path.exists(q) else b'';old==b or print('CHANGED',os.path.basename(f));old==b or open(q,'wb').write(b)
for f in sorted(glob.glob(R+'/raw/world/*.bin')): b=open(f,'rb').read();put(R+'/battle/world/'+os.path.basename(f)+'z',z(b),len(b))
import necks      # everyone's neck gets its proper length here; raw/models keeps the bodies as they were sculpted
for f in sorted(glob.glob(R+'/raw/models/*.glb')): b=open(f,'rb').read();k=os.path.basename(f)[:-4];b=necks.shorten(b,necks.DOWN[k]) if k in necks.DOWN else b;b=necks.even_hem(b) if k=='hero' else b;b=necks.shrug(b,necks.LIFT[k]) if k in necks.LIFT else b;put(R+'/battle/models/'+os.path.basename(f)+'z',z(webp(b)),len(b))
print('total %.1f MB -> %.1f MB'%(tot[0]/1e6,tot[1]/1e6))
