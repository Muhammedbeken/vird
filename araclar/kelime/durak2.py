import pickle,collections,numpy as np,cv2
from ortak import *
L=pickle.load(open('durak.pkl','rb'));T=collections.defaultdict(list)
for e in L: T[(e[4]//2*2,e[5]//2*2,e[6])].append(any(a[3] and a[1]-3<=e[8]<=a[0]+3 for a in e[9]))
ra={k:sum(v)/len(v) for k,v in T.items()}
V=[]
for e in L:
    k=(e[4]//2*2,e[5]//2*2,e[6]);on=any(a[3] and a[1]+6<=e[8]<=a[0]+3 for a in e[9])
    if ra[k]<=.35 and not (on and e[7]>38 and ra[k]>.1): V.append(e)
print('durak',len(V))
mu=[];S=[]
for e in V:
    p,q,x0,y0,w,h,n,t,cx,W=e
    c=sorted(W,key=lambda a:abs(cx-a[1]))
    # kelimeler sağdan sola; işaretin yakınındaki sol kenarlar
    ws=[a for a in W if not a[2].startswith("('M'")]
    m=[a for a in W if a[2].startswith("('M'")]
    pr=[a for a in ws if a[1]-60<=cx<=a[0]+4] # aday
    nx=[a for a in m if abs(a[0]-cx)<70 and a[0]<cx+35]
    if nx and ws:
        a=min((a for a in ws if a[1]>=nx[0][0]-12),key=lambda a:a[1],default=None)
        if a: mu.append(cx-a[1])
mu=np.array(mu);print(len(mu),np.percentile(mu,[1,5,25,50,75,95,99]))
O=[]
for e in V:
    p,q,x0,y0,w,h,n,t,cx,W=e;ws=[a for a in W if not a[2].startswith("('M'")]
    if not ws: continue
    r=sorted((abs(cx-a[1]-10),a[2],cx-a[1]) for a in ws);O.append((r[0][0],r[1][0] if len(r)>1 else 999,r[0][1],r[1][1] if len(r)>1 else None,r[0][2],e))
d=np.array([o[4] for o in O]);print('seçilen kelimenin sol ucuna uzaklık',np.percentile(d,[.1,1,5,25,50,75,95,99,99.9]))
bel=[o for o in O if o[1]-o[0]<14 or o[0]>30];print('belirsiz',len(bel))
pickle.dump((V,O),open('durak2.pkl','wb'))
Tt=[]
for o in sorted(bel,key=lambda o:o[1]-o[0])[:72]:
    e=o[5];im=load(e[0]);cx=int(e[8]);y=e[3];q=im[max(y-25,0):y+105,max(cx-60,0):cx+60].copy();q=cv2.copyMakeBorder(q,0,130-q.shape[0],0,120-q.shape[1],cv2.BORDER_CONSTANT)
    a=eval(o[2]) if 0 else None;Lx=int(o[4]);cv2.line(q,(60-Lx,30),(60-Lx,125),(255,0,0),1);Tt.append(q)
cv2.imwrite('durak.png',np.vstack([np.hstack(Tt[i:i+12]) for i in range(0,len(Tt)//12*12,12)]))
