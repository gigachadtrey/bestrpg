"""graft.py base.glb new.glb out.glb Clip,Clip : takes clips from one build of a character and puts them into another (same skeleton)"""
import json,struct,sys
def rd(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
A,a=rd(sys.argv[1]);B,b=rd(sys.argv[2]);want=sys.argv[4].split(',');na={n.get('name'):i for i,n in enumerate(A['nodes'])};mp={}
for n in A['nodes']:      # the same rest pose, or the clips would not fit
    m=next((m for m in B['nodes'] if m.get('name')==n.get('name')),None)
    if m:
        for k in('translation','rotation'):
            d=max([abs(x-y) for x,y in zip(n.get(k,[0]*4),m.get(k,[0]*4))] or [0]);k=='translation' and n.get('name') not in('hips',) and d>1e-3 and print('differs',n['name'],k,d)
def acc(i):
    if i in mp: return mp[i]
    c=dict(B['accessors'][i]);v=B['bufferViews'][c['bufferView']];o=v.get('byteOffset',0)
    while len(a)%4:a.append(0)
    A['bufferViews'].append({'buffer':0,'byteOffset':len(a),'byteLength':v['byteLength']});a.extend(b[o:o+v['byteLength']]);c['bufferView']=len(A['bufferViews'])-1;A['accessors'].append(c);mp[i]=len(A['accessors'])-1;return mp[i]
A['animations']=[x for x in A['animations'] if x['name'] not in want]
for x in B['animations']:
    if x['name'] not in want: continue
    A['animations'].append({'name':x['name'],'channels':[{'sampler':c['sampler'],'target':{'node':na[B['nodes'][c['target']['node']]['name']],'path':c['target']['path']}} for c in x['channels']],'samplers':[{**s,'input':acc(s['input']),'output':acc(s['output'])} for s in x['samplers']]})
while len(a)%4:a.append(0)
A['buffers']=[{'byteLength':len(a)}];s=json.dumps(A,separators=(',',':')).encode();s+=b' '*(-len(s)%4);open(sys.argv[3],'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(a))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(a),b'BIN\0')+bytes(a));print([x['name'] for x in A['animations']])
