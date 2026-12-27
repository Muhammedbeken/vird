from ortak import *
import pickle
J=json.load(open(R+'www/data/kelime.json'));B=pickle.load(open('birim.pkl','rb'))
# sıra: satır içinde sağdan sola, ayetler artan
kot=[]
for p,out,r in B:
    pq=None;pk=(0,0);px=0
    for q,x0,x1,a,b,t,key,poly in out:
        if t: continue
        if key is None: continue
        k=tuple(map(int,key.split(':')))
        if pq is not None and (q<pq or (q==pq and (x1+x0)>=px) or k<pk): kot.append((p,q,x0,key))
        pq,pk,px=q,k,x0+x1
print('sıra hatası',len(kot),kot[:5])
# her sayfadaki ayetler tam mı
eks=[]
for p,out,r in B:
    have={o[6] for o in out if o[6]};need={k for k,_,_,_ in SEG[p] if k!='bes'}
    if have!=need: eks.append((p,need^have))
print('ayet eksik/fazla',eks[:5])
# birim sınırında (dikdörtgen/çokgen kenarı) koyu piksel: 440-441. sayfa
def kes(p):
    im=load(p);n=0;bad=[]
    d=np.abs(im.astype(int)-[219,249,253]).max(2)
    for x in J[p-1]:
        if x[0] in(1,2):
            for u in x[2]:
                X,Y,w,h=u[0],x[1]+u[2],u[1],u[3];s=d[Y:Y+h,X:X+w];
                m=np.ones(s.shape,np.uint8) if len(u)<5 or not u[4] else cv2.fillPoly(np.zeros(s.shape,np.uint8),[np.array(k).reshape(-1,2) for k in u[4]],1)
                pd=np.pad(m,1);ed=(m>0)&(cv2.erode(pd,np.ones((3,3)))[1:-1,1:-1]==0);v=int((ed&(s>60)).sum())
                if v>0: bad.append((p,X,Y-0,w,h,v,len(u)>4))
    return bad
from multiprocessing import Pool
with Pool(2) as P: L=[b for x in P.map(kes,range(3,606),chunksize=10) for b in x]
print('kenarda koyu',len(L),sorted(L,key=lambda b:-b[5])[:10]);print([b for b in L if b[0]==441])
pickle.dump(L,open('kenar.pkl','wb'))
