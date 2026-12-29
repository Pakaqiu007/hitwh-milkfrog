"""Weihai HD static GLB. Run with --web dist/web.zip --out dist/map."""
from pathlib import Path
from clip_survey import clip
import argparse, functools, gzip, http.server, json, re, shutil, struct, tempfile, threading, zipfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--web',type=Path,default=root/'dist/web.zip')
parser.add_argument('--out',type=Path,default=root/'dist/map')
parser.add_argument('--inspect',action='store_true')
args=parser.parse_args()
out=args.out.resolve()
out.mkdir(exist_ok=True,parents=True)
hook=b'await window.exportCampus({T,scene,DATA,groups,doc,allowed})'
expanded=b'await window.exportCampus({T,scene,DATA,whCampus,whDetails,houseGroups,campusWalks,economy,whLiu300,east302,ne302,west302,ty302,whEight302})'
def prepare(d):
    # Extend the snapshot argument in a temporary local copy. No game files are distributed.
    with zipfile.ZipFile(args.web) as z:
        h=z.read('index.html').decode()
        count=0
        for m in re.finditer(r'\["game",\s*"[^"]+",[^]]+\]',h):
            row=json.loads(m[0])
            raw=gzip.decompress(z.read(row[1]))
            if hook not in raw:continue
            count+=1
            raw=raw.replace(hook,expanded)
            payload=gzip.compress(raw,mtime=0)
            row[2:4]=len(payload),len(raw)
            (d/row[1]).write_bytes(payload)
            h=h.replace(m[0],json.dumps(row))
        if count!=1:raise ValueError('Expected exactly one v2.10.0 export hook')
        (d/'index.html').write_bytes(h.encode())
        for name in z.namelist():
            if not (d/name).exists() and name.endswith('.bin') and not name.startswith('room-'):
                z.extract(name,d)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_POST(self):
        dest={'/meta':'meta.json','/map':'binary.tmp'}.get(self.path)
        if not dest:return self.send_error(404)
        with (work/dest).open('ab') as f:
            f.write(self.rfile.read(int(self.headers['Content-Length'])))
        self.send_response(204)
        self.end_headers()
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
    work=Path(td)
    d=work/'web'
    d.mkdir()
    prepare(d)
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=d)) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        b=pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader'])
        p=b.new_page(service_workers='block')
        origin=f'http://127.0.0.1:{srv.server_port}/'
        p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin) else r.abort())
        p.on('pageerror',lambda e:print(e,flush=True))
        p.add_init_script("window.exportCampus=async data=>{window.mapData=data;await new Promise(()=>{})}")
        p.goto(origin+'?qa&quality=hd&noPack',wait_until='domcontentloaded')
        p.wait_for_function('()=>!!window.mapData',timeout=120000)
        print('Captured HD scene',flush=True)
        info=p.evaluate((root/'weihai_snapshot.js').read_text('utf8'))
        (out/'capture.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
        print(str(info)[:650],flush=True)
        survey=p.evaluate('()=>{const {DATA:{roads,places,blocks,streetSolids:fixtures},campusWalks}=mapData;return {roads,places,blocks,fixtures,campusWalks}}')
        (out/'survey.json').write_text(json.dumps(clip(survey),ensure_ascii=False,separators=(',',':'),allow_nan=False),'utf8')
        if not args.inspect:print(p.evaluate((root/'export_map.js').read_text('utf8')),flush=True)
        b.close()
        srv.shutdown()
    if not args.inspect:
        meta=(work/'meta.json').read_bytes()
        meta+=b' '*(-len(meta)%4)
        tmp=work/'binary.tmp'
        size=tmp.stat().st_size
        if json.loads(meta)['buffers'][0]['byteLength']!=size:raise ValueError('Incomplete buffer')
        with (out/'HITWH-Weihai.glb').open('wb') as f,tmp.open('rb') as src:
            f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+size,len(meta),b'JSON'))
            f.write(meta)
            f.write(struct.pack('<I4s',size,b'BIN\0'))
            shutil.copyfileobj(src,f)


