import gzip, re, hashlib, base64, json, struct
from pathlib import Path
src=Path('HITWH-MilkFrog.html').read_bytes()
assert hashlib.sha256(src).hexdigest()=='4cdcf9fe25d37e54b5bafb976063cff2b36d2d8aae0894e265f1bdc4aca9a284'
out=Path('site')
out.mkdir(exist_ok=True)
manifest=[]
for m in re.finditer(rb'<script type="text/plain"( data-game)?>([^<]+)</script>',src):
    kind=re.match(rb"<script>keepBlock\('([a-z]+)'\)",src[m.end():m.end()+50])
    key='game' if m[1] else kind[1].decode() if kind else 'both'
    raw=base64.b64decode(m[2])
    # Group corresponding bytes of neighbouring vertices before gzip.
    # Keep the original block if it is already smaller (images and JSON).
    stride=0
    n=struct.unpack('<I',raw[-4:])[0]
    if key!='game' and n%4==0 and len(raw)<n*.72:
        data=gzip.decompress(raw)
        for width in [4,12,16]:
            packed=gzip.compress(b''.join(data[i::width] for i in range(width)),compresslevel=3,mtime=0)
            if len(packed)<len(raw)*.99:
                raw,stride=packed,width
        if stride:
            restored=bytearray(n)
            off=0
            decoded=gzip.decompress(raw)
            for i in range(stride):
                length=(n+stride-1-i)//stride
                restored[i::stride]=decoded[off:off+length]
                off+=length
            assert restored==data
    name=hashlib.sha256(raw).hexdigest()[:20]+'.bin'
    (out/name).write_bytes(raw)
    manifest.append([key,name,len(raw),n,stride])
for mode,size in [('lite',367180184),('hd',903098516)]:
    assert sum(n for k,_,_,n,_ in manifest if k in ('both',mode))==size
    print(mode,sum(z for k,_,z,_,_ in manifest if k in ('both',mode,'game')))
head=src.split(b'window.keepBlock=',1)[0].decode()
head=head.replace('padding-top:36vw','box-sizing:border-box;padding-top:30vw')
(out/'index.html').write_text(head+'const files='+json.dumps(manifest)+r""";
(async()=>{
 const label=document.querySelector('p'),bar=document.querySelector('progress');
 try{
 const mode=!window.liteCampus&&new URLSearchParams(location.search).get('quality')==='hd'?'hd':'lite', list=files.filter(([k])=>k==='both'||k===mode||k==='game');
 let total=0,size=0,done=0,next=0,html;
 for(const f of list){total+=f[2];f.push(size);if(f[0]!=='game')size+=f[3]}
 const world=new Uint8Array(size);
 const show=()=>{bar.value=done*100/total;label.innerText='奶蛙出发 · '+(mode==='lite'?'轻量':'高清')+'模式\n'+Math.floor(done/1048576)+' / '+Math.ceil(total/1048576)+' MiB'};
 show();
 if(!window.liteCampus){
 const link=document.createElement('a');
 link.href=mode==='hd'?'?quality=lite':'?quality=hd';
 link.style.cssText='display:block;margin:20px auto;color:#ffde72;font-size:16px;width:fit-content';
 link.textContent=mode==='hd'?'切换到轻量资源':'加载完整高清模型（约 '+Math.ceil(files.reduce((a,f)=>a+(f[0]==='lite'?0:f[2]),0)/1048576)+' MiB）';
 bar.after(link);
 }
 async function worker(){
 while(next<list.length){
 const [kind,url,z,n,stride,start]=list[next++];
 for(let i=0;;i++){
 try{
 const r=await fetch(url,{cache:i?'reload':'force-cache',signal:AbortSignal.timeout(120000)});
 if(!r.ok)throw Error('HTTP '+r.status);
 const stream=r.body.pipeThrough(new DecompressionStream('gzip')).getReader();
 const target=stride||kind==='game'?new Uint8Array(n):world.subarray(start,start+n);
 let offset=0;
 for(;;){const a=await stream.read();if(a.done)break;target.set(a.value,offset);offset+=a.value.length}
 if(offset!==n)throw Error('资源不完整');
 if(stride){
 const dest=world.subarray(start,start+n);
 let j=0;
 for(let lane=0;lane<stride;lane++)for(let k=lane;k<n;k+=stride)dest[k]=target[j++];
 }
 if(kind==='game')html=new TextDecoder().decode(target);
 done+=z;show();break
 }catch(e){if(i===2)throw e}
 }
 }
 }
 const jobs=await Promise.allSettled(Array.from({length:6},worker));
 for(const j of jobs)if(j.status==='rejected')throw j.reason;
 window.campusBytes=world.buffer;
 document.open();document.write(html);document.close()
 }catch(e){label.innerText='加载失败 · '+e.message;const b=document.createElement('button');b.textContent='重新加载';b.onclick=()=>location.reload();label.after(b)}
})();
</script></body></html>""",encoding='utf8')
