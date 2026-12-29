"""Match the south cut used by the original Weihai scene, north >= -435 m."""
import json,sys
from pathlib import Path
def clip(data):
    def runs(line,closed):
        if not line:return
        part=[]
        prev=line[-1] if closed else line[0]
        for p in line:
            if (p[1]<-435)!=(prev[1]<-435):
                x=prev[0]+(p[0]-prev[0])*(-435-prev[1])/(p[1]-prev[1])
                part.append([x,-435])
            if p[1]>=-435:part.append(p)
            elif not closed and part:
                if len(part)>=2:yield part
                part=[]
            prev=p
        if len(part)>=(3 if closed else 2):yield part
    for key in ['roads','blocks']:
        data[key]=[p for line in data[key] for p in runs(line,key=='blocks')]
    return data
if __name__=='__main__':
    path=Path(sys.argv[1])
    path.write_text(json.dumps(clip(json.loads(path.read_bytes())),ensure_ascii=False,separators=(',',':')),'utf8')

