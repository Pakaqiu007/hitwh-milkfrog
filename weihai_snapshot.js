() => {
 const {T,scene,whCampus,whDetails,houseGroups,campusWalks,economy,whLiu300,east302,ne302,west302,ty302,whEight302}=mapData
 if(economy||!campusWalks.length)throw Error('Requires HD mode and survey')
 const floors={east:0,hotel:0,eight:0,liu:0,west:0,ne:0}
 const camera={position:new T.Vector3(0,5000,0)}
 for(const group of houseGroups.values())group.visible=true
 for(const b of east302.buildings.values()){
   if(!b.root)continue
   for(let i=0;i<b.parts.length;i++){
     east302.show(camera,b.s,i,false)
     if(!east302.residents.delete(b.s.id+'-'+i))throw Error(b.s.id)
     floors.east++
   }
   for(const o of b.parts)o.visible=true
 }
 for(let i=0;i<ty302.bodies.length;i++){
   ty302.show(camera,ty302.s,i,false)
   if(!ty302.detail.delete(i))throw Error('Missing hotel detail')
   floors.hotel++
 }
 for(const o of ty302.bodies)o.visible=true
 for(const b of whEight302.houses){
   for(let i=0;i<6;i++){
     whEight302.show(camera,b.site,i,false)
     if(!b.live.delete(i))throw Error('Missing apartment floor')
     floors.eight++
   }
   for(const o of b.live.values())o.removeFromParent()
   b.live.clear()
 }
 for(const b of west302.houses){west302.show(camera,b.site,false);floors.west++}
 for(const b of ne302.sites){ne302.show(camera,b.site,false);floors.ne++}
 for(const b of ne302.sites){
   for(const o of b.objects)o.visible=true
   if(b.label)b.label.visible=true
 }
 // The game slides three middle-floor templates around the camera.
 for(const b of whLiu300.houses){
   for(const {node} of b.slots)node.removeFromParent()
   for(let i=0;i<b.count;i++){
     const src=b.slots.find(x=>x.type===(i===0?0:i===b.count-1?2:1)).node
     const group=new T.Group()
     group.position.y=b.z[i]
     for(const part of src.children){
       const o=new T.InstancedMesh(part.geometry,part.material,0)
       o.count=part.count;o.instanceMatrix=part.instanceMatrix;o.instanceColor=part.instanceColor
       o.name=part.name+' '+(i+1)+'F'
       o.applyMatrix4(part.matrix)
       group.add(o)
     }
     b.root.add(group);floors.liu++
   }
 }
 for(const group of houseGroups.values())group.visible=true
 const extra=scene.children.filter(o=>o!==whCampus&&o!==whDetails)
 mapData.roots=[whCampus,whDetails,...extra.filter(o=>/^(日月湖步道 · 讲解石|南校门 · )/.test(o.name))]
 const hidden=[],multi=[],other=[],rooms=[],seen=new Set(),big=[]
 let instances=0,vertices=0,meshes=0,noNormals=0
 for(const o of extra){let n=0;o.traverse(q=>n+=q.isMesh?1:0);if(n)other.push([o.name,n])}
 for(const [s,g] of houseGroups)rooms.push([s.id,g.name,g.children.length])
 for(const root of mapData.roots){
   root.updateWorldMatrix(true,true)
   root.traverse(o=>{if(!o.visible)hidden.push(o.name)})
   root.traverseVisible(o=>{
     if(!o.isMesh)return
     const a=o.geometry.attributes
     if(Array.isArray(o.material))multi.push(o.name)
     if(!a.normal)noNormals++
     const n=o.isInstancedMesh?o.count:1
     if(n>2000)big.push([o.name,n,a.position.count])
     meshes++;instances+=n
     if(!seen.has(o.geometry)){seen.add(o.geometry);vertices+=a.position.count}
   })
 }
 return {floors,meshes,instances,vertices,noNormals,multi,roomCount:rooms.length,other,hidden,rooms,big}
}
