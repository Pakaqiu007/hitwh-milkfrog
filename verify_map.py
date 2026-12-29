"""Reopen the static model. Requires numpy and Pillow. Run without -O."""
import sys,struct,json,io,re,hashlib,mmap
from pathlib import Path
import numpy as np
from PIL import Image
if not __debug__:raise RuntimeError("Run without -O")
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path("dist/map")
path=root/"HITWH-Weihai.glb"
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
f=path.open("rb")
raw=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
tag,v,total,j,kind=struct.unpack_from('<4sIII4s',raw)
assert (tag,v,total,kind)==(b'glTF',2,len(raw),b'JSON')
g=json.loads(raw[20:20+j])
size,kind=struct.unpack_from('<I4s',raw,20+j)
offset=28+j
assert kind==b'BIN\0' and size+offset==total and g['buffers']==[dict(byteLength=size)]
assert set(g)==set("asset scene scenes nodes meshes materials accessors buffers bufferViews images textures".split())
assert len(g['scenes'])==1 and g['scenes'][0]['name']=='哈尔滨工业大学（威海）'
views=g['bufferViews']
end=0
for x in views:
 assert x['buffer']==0 and x['byteOffset']==end and x['byteLength']>0
 end+=(x['byteLength']+3)//4*4
assert end==size
for image in g['images']:
 assert set(image)=={'bufferView','mimeType'} and image['mimeType']=='image/png'
 b=views[image['bufferView']];p=offset+b['byteOffset']
 with Image.open(io.BytesIO(raw[p:p+b['byteLength']])) as im:
  assert im.format=="PNG";im.load()
for t in g['textures']:assert 0<=t['source']<len(g['images'])
for mat in g['materials']:
 p=mat['pbrMetallicRoughness']
 assert all(0<=x<=1 for x in p['baseColorFactor']+[p['metallicFactor'],p['roughnessFactor']])
 if 'baseColorTexture' in p:assert 0<=p['baseColorTexture']['index']<len(g['textures'])
def acc(i):
 a=g['accessors'][i];b=views[a['bufferView']]
 width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 dtype=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
 assert a['count']*width*dtype.itemsize==b['byteLength'] and a['count']>0
 return np.frombuffer(raw,dtype,count=a['count']*width,offset=offset+b['byteOffset']).reshape(-1,width)
bounds={};boxes=[];tri=[];vertices=0;err=0
bad=re.compile(r'本部|深圳|科学园|哈尔滨(?!工业大学（威海）)|NPC|玩家|角色|人群|机甲|奶蛙|四秩|跨校|训练场|战斗|怪物|hrb[12]|hitsz',re.I)
for mesh in g['meshes']:
 assert not bad.search(mesh['name']),mesh['name']
 p,=mesh['primitives'];a=p['attributes'];pos=a['POSITION']
 assert 0<=p['material']<len(g['materials']) and 'NORMAL' in a
 if 'baseColorTexture' in g['materials'][p['material']]['pbrMetallicRoughness']:assert 'TEXCOORD_0' in a
 if pos not in bounds:
  pts=acc(pos);n=len(pts);vertices+=n
  for i in a.values():
   values=acc(i);assert len(values)==n and np.isfinite(values).all()
  for chunk in range(0,n,200000):
   normals=acc(a['NORMAL'])[chunk:chunk+200000]
   err=max(err,float(np.max(abs(np.linalg.norm(normals,axis=1)-1))))
  aa=g['accessors'][pos]
  assert np.array_equal(pts.min(0),aa['min']) and np.array_equal(pts.max(0),aa['max'])
  if 'indices' in p:
   idx=acc(p['indices']).ravel()
   assert idx.max()<n
   # Bounds of referenced vertices only
   use=np.zeros(n,dtype=bool);use[idx]=True
   if not use.all():pts=pts[use]
   count=len(idx)
  else:count=n
  assert count>=3 and count%3==0
  bounds[pos]=(np.stack((pts.min(0),pts.max(0))),count//3)
 box,nt=bounds[pos];boxes.append(box);tri.append(nt)
assert err<1e-4
nodes=g['nodes'];roots=g['scenes'][0]['nodes'];ids=[]
for i in roots:
 assert not bad.search(nodes[i]['name']),nodes[i]['name']
 ids.extend(nodes[i]['children'])
assert sorted(roots+ids)==list(range(len(nodes)))
matrices=np.array([nodes[i]['matrix'] for i in ids],dtype=float).reshape(-1,4,4).transpose(0,2,1)
assert np.isfinite(matrices).all() and (np.abs(np.linalg.det(matrices))>1.e-12).all()
ix=np.array([nodes[i]['mesh'] for i in ids])
assert ix.min()>=0 and ix.max()<len(boxes)
a=np.array(boxes,dtype=float)[ix]
r=matrices[:,:3,:3]
c=(r@a.mean(1)[...,None])[...,0]+matrices[:,:3,3]
d=(abs(r)@((a[:,1]-a[:,0])/2)[...,None])[...,0]
lo=(c-d).min(0);hi=(c+d).max(0)
print("bounds",lo,hi,"normal deviation",err,flush=True)
for axis in range(3):
 for idx in [(c-d)[:,axis].argmin(),(c+d)[:,axis].argmax()]:
  print(axis,g['meshes'][ix[idx]]['name'],c[idx],d[idx])
survey=json.loads((root/'survey.json').read_bytes())
assert set(survey)==set("roads places blocks fixtures campusWalks".split())
assert all(not bad.search(x) for x in survey['places'])
assert all(p[1]>=-435 for k in ['roads','blocks'] for line in survey[k] for p in line)
pt=np.array([q for x in survey['places'].values() for q in x])
assert np.isfinite(pt).all() and lo[0]<=pt[:,0].min()<=pt[:,0].max()<=hi[0] and lo[2]<=-pt[:,1].max()<=-pt[:,1].min()<=hi[2]
assert np.mean(np.array(survey['places']['主楼（H楼）']),axis=0)[1]>0
report=dict(glbBytes=len(raw),glbSHA256=sha(path),surveySHA256=sha(root/'survey.json'),meshNodes=len(ids),layers=len(roots),meshes=len(boxes),materials=len(g['materials']),images=len(g['images']),uniqueBufferVertices=vertices,triangles=int(np.array(tri)[ix].sum()),normalMaxError=err,worldAABB=[lo.tolist(),hi.tolist()],sizeXYZ=(hi-lo).tolist(),survey={k:len(v) for k,v in survey.items()})
print(json.dumps(report,indent=2))
(root/'validation.json').write_text(json.dumps(report,indent=2),'utf8')


