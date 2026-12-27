from ortak import *
import pickle,gzip
R=pickle.load(open('birim.pkl','rb'))
SEC={'7:206','13:15','16:50','17:109','19:58','22:18','25:60','27:26','32:15','38:24','41:38','53:62','84:21','96:19'}
son={};
for p,out,r in R:
    for j,o in enumerate(out):
        if o[6]: son[o[6]]=(p,j)
sec={v for k,v in son.items() if k in SEC};print(len(sec))
P={}
for p,out,r in R:
    rows={};ban=[[b[1]-1,b[3]+1] for b in r['ban']]
    for j,(q,x0,x1,dy0,dy1,t,key,poly) in enumerate(out):
        if p==452 and t==1:
            b=int(round((TOP+q*PIT)*K));ban.append([b+dy0+1,b+dy1-1]);continue
        if x0<192: # çerçevenin iç çizgisi (188-190) dışarıda kalsın
            dx=192-x0;poly=[[v-dx if i%2==0 else v for i,v in enumerate(k)] for k in poly] if poly else None;x0=192
        tb=int(round((TOP+q*PIT)*K));dy1=min(dy1,1726-tb) # alt çerçeve çizgisi (1727) dışarıda
        u=[x0,x1-x0,dy0,dy1-dy0]
        f=1 if (p,j) in sec else 2 if key is None and not t else 0
        if poly or f: u.append(poly or 0)
        if f: u.append(f)
        rows.setdefault((q,t),[]).append(u)
    L=[]
    items=[(b[0],[0,b[0],b[1]-b[0]]) for b in ban]+[(int(round((TOP+q*PIT)*K)),[2 if t else 1,int(round((TOP+q*PIT)*K)),us]) for (q,t),us in rows.items()]
    P[p]=[x for _,x in sorted(items,key=lambda z:z[0])]
for p in (1,2):
    P[p]=[[3]]
s=json.dumps([P[p] for p in range(1,606)],separators=(',',':'));open(R_:='/home/claude/vird/www/data/kelime.json','w').write(s);print(len(s),len(gzip.compress(s.encode())))
print(sum(len(x[2]) for p in P.values() for x in p if x[0]==1),sum(1 for p in P.values() for x in p if x[0]==0),sum(1 for p in P.values() for x in p if x[0]==2))
