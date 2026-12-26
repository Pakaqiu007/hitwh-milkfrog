"""Capture the built HD map before any actors or Harbin are mounted."""
from pathlib import Path
import tempfile, zipfile, functools, http.server, threading, sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
out=root/'dist'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  assert self.path in ('/map','/meta')
  with (out/('meta.json' if self.path=='/meta' else 'campus.glb.tmp')).open('ab') as f:f.write(self.rfile.read(int(self.headers['Content-Length'])))
  self.send_response(204)
  self.end_headers()
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
 with zipfile.ZipFile(out/'web.zip') as z:z.extractall(d)
 with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=d)) as srv:
  threading.Thread(target=srv.serve_forever,daemon=True).start()
  b=pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader'])
  p=b.new_page()
  p.on('pageerror',lambda e:print(e,flush=True))
  p.add_init_script("window.exportCampus=async data=>{window.mapData=data;await new Promise(()=>{})}")
  p.goto(f'http://127.0.0.1:{srv.server_port}/?qa&quality=hd&noPack')
  p.wait_for_function('()=>!!window.mapData',timeout=140000)
  if '--inspect' in sys.argv:
   import json
   a=p.evaluate("""()=>{let {scene,doc,groups,DATA,allowed}=mapData,rows=[],seen=new Set(),count=0
   scene.traverse(o=>{if(o.isMesh){let g=o.geometry;rows.push([o.name,o.material.name,o.count||1,g.attributes.position.count,Object.keys(g.attributes),o.visible,o.material.map?.image?.width]);if(!seen.has(g)){count+=g.attributes.position.count;seen.add(g)}}})
   return [rows,doc.meshes.map((m,i)=>[i,m.name,groups[i].length]),count,DATA.streetSolids.filter(([,x,y])=>allowed(x,y)),DATA.streetSolids.length]}""")
   (out/'mapinfo.json').write_text(json.dumps(a,ensure_ascii=False),'utf8')
   print(len(a[0]),a[2],len(a[3]),a[4])
  else:
   tmp=out/'campus.glb.tmp'
   tmp.write_bytes(b'')
   (out/'meta.json').write_bytes(b'')
   print(p.evaluate((root/'export_map.js').read_text('utf8')))
   import shutil,struct,json
   meta=(out/'meta.json').read_bytes()
   meta+=b' '*(-len(meta)%4)
   size=tmp.stat().st_size
   assert json.loads(meta)['buffers'][0]['byteLength']==size
   with (out/'HITWH-Weihai.glb').open('wb') as f,tmp.open('rb') as src:
    f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+size,len(meta),b'JSON'))
    f.write(meta)
    f.write(struct.pack('<I4s',size,b'BIN\0'))
    shutil.copyfileobj(src,f)
   tmp.unlink()
  b.close()
  srv.shutdown()
