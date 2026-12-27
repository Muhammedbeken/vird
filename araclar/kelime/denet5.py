from denet4 import *
from ortak import *
dev={}
for a,x in sup: dev[id(x)]=a
for i,u in enumerate(UU):
    if id(u) not in dev and id(u) in ik: dev[id(u)]=float(r[i])
PG=collections.defaultdict(list)
for u in U: PG[u['p'],u['q']].append(u)
yan=[];dik=[]
for (p,q),L in PG.items():
    L.sort(key=lambda u:-u['bx'][1])
    for a,b in zip(L,L[1:]):
        x,y=dev.get(id(a),0),dev.get(id(b),0)
        if (x>.55 and y<-.55) or (x<-.55 and y>.55): yan.append((x,y,a,b))
    for b in PG.get((p,q+1),[]):
        for a in L:
            if min(a['bx'][1],b['bx'][1])-max(a['bx'][0],b['bx'][0])>-4:
                x,y=dev.get(id(a),0),dev.get(id(b),0)
                if (x>.55 and y<-.55) or (x<-.55 and y>.55): dik.append((x,y,a,b))
print('yan yana',len(yan),'alt alta',len(dik))
nm=lambda u:' '.join(KW[k][j] for k,j in u['w'])
for t in yan: print(t[2]['p'],t[2]['q'],round(t[0],1),nm(t[2]),'|',round(t[1],1),nm(t[3]))
COL=[(200,0,0),(0,120,0)]
def mont(L,fn,dikm=False):
    T=[]
    for x,y,a,b in L:
        im=load(a['p']);X0=min(a['bx'][0],b['bx'][0])-15;X1=max(a['bx'][1],b['bx'][1])+15;y0=int((TOP+a['q']*PIT)*K)-5;y1=y0+(230 if dikm else 135);c=im[y0:y1,max(0,X0):X1].copy()
        for u,cl in((a,COL[0]),(b,COL[1])):
            for e in u['v']:
                if not e[8]: cv2.rectangle(c,(e[1]-X0-1,e[2]-y0-1),(e[1]+e[3]-X0,e[2]+e[4]-y0),cl,1)
        W=330;c=c[:,:W];c=cv2.copyMakeBorder(c,0,(230 if dikm else 135)-c.shape[0],0,W-c.shape[1],cv2.BORDER_CONSTANT);cv2.putText(c,f"{a['p']} {x:.1f}/{y:.1f}",(3,c.shape[0]-4),0,.42,(200,0,200),1);T.append(c)
    while len(T)%5: T.append(np.zeros_like(T[0]))
    cv2.imwrite(fn,np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]))
if yan: mont(yan[:60],'yan.png')
if dik: mont(dik[:40],'dik.png',True)
pickle.dump((yan,dik),open('cift.pkl','wb'))
