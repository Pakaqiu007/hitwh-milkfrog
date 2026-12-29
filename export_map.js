async () => {
 const {roots,T}=window.mapData
 const g={asset:{version:'2.0',generator:'HITWH MilkFrog / Weihai',copyright:'Campus base: zimingz2004/hitwh-campus-film; OpenStreetMap contributors; modified Copernicus DEM (2021)'},scene:0,scenes:[{name:'哈尔滨工业大学（威海）',nodes:[]}],nodes:[],meshes:[],materials:[],accessors:[],buffers:[],bufferViews:[],images:[],textures:[]}
 const push=(a,x)=>a.push(x)-1
 let offset=0,batch=[],pending=0
 function view(a,target){
   const v=push(g.bufferViews,{buffer:0,byteOffset:offset,byteLength:a.byteLength,target})
   batch.push(a)
   const pad=(-a.byteLength)&3
   if(pad)batch.push(new Uint8Array(pad))
   offset+=a.byteLength+pad;pending+=a.byteLength+pad
   return v
 }
 async function flush(){
   if(!pending)return
   const r=await fetch('/map',{method:'POST',body:new Blob(batch)})
   if(!r.ok)throw Error(r.status)
   batch=[];pending=0
 }
 const maps=new Map(),materials=new Map(),geos=new Map()
 const clamp=v=>Math.min(1,Math.max(0,v))
 function texture(t){
   if(maps.has(t))return maps.get(t)
   const im=t.image,c=document.createElement('canvas')
   c.width=im.width;c.height=im.height
   const ctx=c.getContext('2d')
   if(t.flipY){ctx.translate(0,c.height);ctx.scale(1,-1)}
   ctx.drawImage(im,0,0)
   const bytes=Uint8Array.from(atob(c.toDataURL().split(',')[1]),s=>s.charCodeAt(0))
   const source=push(g.images,{bufferView:view(bytes),mimeType:'image/png'})
   const index=push(g.textures,{source})
   c.width=c.height=1
   maps.set(t,index);return index
 }
 function material(m,tint,uv){
   const col=(m.color||new T.Color()).clone().multiply(tint)
   const key=[m.id,...col.toArray(),uv].join(':')
   if(materials.has(key))return materials.get(key)
   const p={baseColorFactor:[...col.toArray().map(clamp),clamp(m.opacity??1)],roughnessFactor:clamp(m.roughness??.85),metallicFactor:clamp(m.metalness??0)}
   if(uv&&m.map?.image?.width)p.baseColorTexture={index:texture(m.map)}
   const id=push(g.materials,{name:m.name||'Weihai',pbrMetallicRoughness:p,doubleSided:m.side!==T.FrontSide,alphaMode:m.transparent?'BLEND':m.alphaTest?'MASK':'OPAQUE',alphaCutoff:!m.transparent&&m.alphaTest?m.alphaTest:undefined})
   materials.set(key,id);return id
 }
 function geometry(b){
   if(geos.has(b))return geos.get(b)
   if(!b.attributes.normal)b.computeVertexNormals()
   const attributes={},prim={attributes}
   for(const [key,semantic] of Object.entries({position:'POSITION',normal:'NORMAL',uv:'TEXCOORD_0',color:'COLOR_0'})){
     const a=b.attributes[key]
     if(!a)continue
     const color=key==='color',size=color?4:a.itemSize
     const data=new (color?Uint8Array:Float32Array)(a.count*size)
     for(let j=0,k=0;j<a.count;j++){
       let x=a.getX(j),y=a.getY(j),z=size>2?a.getZ(j):0
       if(key==='normal'){
         const len=Math.hypot(x,y,z)
         if(len>0){x/=len;y/=len;z/=len}else{x=0;y=1;z=0}
       }
       if(color){
         data[k++]=Math.round(255*clamp(x));data[k++]=Math.round(255*clamp(y));data[k++]=Math.round(255*clamp(z))
         data[k++]=a.itemSize===4?Math.round(255*clamp(a.getW(j))):255
       }else{data[k++]=x;data[k++]=y;if(size===3)data[k++]=z}
     }
     const acc={bufferView:view(data,34962),componentType:color?5121:5126,count:a.count,type:'VEC'+size,normalized:color||undefined}
     if(key==='position'){
       const box=new T.Box3().setFromArray(data)
       acc.min=box.min.toArray();acc.max=box.max.toArray()
     }
     attributes[semantic]=push(g.accessors,acc)
   }
   if(b.index){
     const a=b.index.array
     prim.indices=push(g.accessors,{bufferView:view(a,34963),componentType:a.BYTES_PER_ELEMENT===1?5121:a.BYTES_PER_ELEMENT===2?5123:5125,count:a.length,type:'SCALAR'})
   }
   geos.set(b,prim);return prim
 }
 for(const root of roots)root.updateWorldMatrix(true,true)
 // Keep the v2.2 node layout for shared trees and ordinary meshes. Combine
 // dense small, opaque furniture batches so desktop importers create fewer objects.
 function combine(o) {
   const b=o.geometry,a=b.attributes,m=o.material
   if(!o.isInstancedMesh||o.count<64||!o.instanceColor||m.map||m.transparent||
      !b.index||!a.normal||a.color||a.position.count>32)return null
   const size=a.position.count,nt=b.index.count
   const pos=new Float32Array(o.count*size*3),norm=new Float32Array(pos.length)
   const colors=new Uint8Array(pos.length),indices=new Uint32Array(o.count*nt)
   const local=new T.Matrix4(),n=new T.Matrix3(),v=new T.Vector3(),tint=new T.Color()
   let count=0
   for(let i=0;i<o.count;i++){
     o.getMatrixAt(i,local)
     if(local.elements[13]<-500||Math.abs(local.determinant())<1e-12)continue
     if(local.determinant()<0)return null
     n.getNormalMatrix(local);o.getColorAt(i,tint)
     const start=count*size
     for(let j=0;j<size;j++){
       const p=(start+j)*3
       v.fromBufferAttribute(a.position,j).applyMatrix4(local).toArray(pos,p)
       v.fromBufferAttribute(a.normal,j).applyNormalMatrix(n).toArray(norm,p)
       colors[p]=Math.round(clamp(tint.r)*255)
       colors[p+1]=Math.round(clamp(tint.g)*255)
       colors[p+2]=Math.round(clamp(tint.b)*255)
     }
     for(let j=0;j<nt;j++)indices[count*nt+j]=start+b.index.getX(j)
     count++
   }
   if(!count)return null
   const g2=new T.BufferGeometry()
   g2.setAttribute('position',new T.BufferAttribute(pos.subarray(0,count*size*3),3))
   g2.setAttribute('normal',new T.BufferAttribute(norm.subarray(0,count*size*3),3))
   g2.setAttribute('color',new T.BufferAttribute(colors.subarray(0,count*size*3),3,true))
   g2.setIndex(new T.BufferAttribute(indices.subarray(0,count*nt),1))
   return g2
 }
 const list=[]
 for(const root of roots)root.traverseVisible(o=>{if(o.isMesh&&o.geometry.attributes.position.count&&o.geometry.index?.count!==0)list.push(o)})
 const layers=new Map()
 for(const o of list){
   const merged=combine(o),b=merged||o.geometry,m=o.material,base=geometry(b),name=o.name||m.name||'校园设施'
   const mat=new T.Matrix4(),color=new T.Color(),meshes=new Map()
   let layer=name.split(' / ')[0]
   for(let p=o.parent;p;p=p.parent)if(p.parent===roots[0]&&p.name&&p.isGroup)layer=p.name
   if(!layers.has(layer))layers.set(layer,[])
   for(let i=0;i<(!merged&&o.isInstancedMesh?o.count:1);i++){
     if(!merged&&o.isInstancedMesh){
       o.getMatrixAt(i,mat);mat.premultiply(o.matrixWorld)
       if(o.instanceColor)o.getColorAt(i,color)
     }else mat.copy(o.matrixWorld)
     if(mat.elements[13]<-500||Math.abs(mat.determinant())<1e-12)continue
     const id=material(m,color,!!b.attributes.uv)
     if(!meshes.has(id))meshes.set(id,push(g.meshes,{name,primitives:[{...base,material:id}]}))
     layers.get(layer).push(push(g.nodes,{mesh:meshes.get(id),matrix:mat.toArray()}))
   }
   if(merged)geos.delete(merged)
   if(pending>=12*1024*1024)await flush()
 }
 await flush()
 g.buffers.push({byteLength:offset})
 for(const [name,children] of layers)if(children.length)g.scenes[0].nodes.push(push(g.nodes,{name,children}))
 for(const n of g.nodes)if(!n.children?.length)delete n.children
 const res=await fetch('/meta',{method:'POST',body:JSON.stringify(g)})
 if(!res.ok)throw Error(res.status)
 return [offset,g.nodes.length,g.meshes.length,g.images.length]
}
