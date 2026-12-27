import pickle,cv2,numpy as np
from ortak import *
B={x[0]:x[2] for x in pickle.load(open('denet.pkl','rb'))};L=[]
for p,r in B.items():
    bod=[];mk=[]
    for u,(q,t,v) in r['dn'].items():
        for e in v:
            if e[6]>=40: (bod if e[8] else mk).append((u,q)+tuple(e[1:6]))
    for m in mk:
        u,q,x,y,w,h,a=m;f=((y+h/2)/K-TOP)/PIT;t=(f-int(f))*104
        if w>24 or not t<=32: continue
        # üstündeki kırmızı kelime
        up=[b for b in bod if b[1]==int(f)-1 and b[2]-4<=x+w/2<=b[2]+b[4]+4 and y-(b[3]+b[5])<=22]
        if up and q!=int(f)-1: L.append((p,round(t),x,y,w,h,a,round(min(y-b[3]-b[5] for b in up))))
print(len(L));import collections;print(collections.Counter((l[4],l[5]) for l in L).most_common(30));print([l for l in L if l[4]<=8 or l[5]<=9])
T=[]
for l in sorted(L,key=lambda l:l[1])[:84]:
    p,t,x,y,w,h=l[:6];im=load(p);cx,cy=x+w//2,y+h//2;q=im[max(cy-65,0):cy+65,max(cx-60,0):cx+60].copy();q=cv2.copyMakeBorder(q,0,130-q.shape[0],0,120-q.shape[1],cv2.BORDER_CONSTANT);cv2.rectangle(q,(60-w//2-3,65-h//2-3),(60+w//2+3,65+h//2+3),(255,0,0),1);cv2.putText(q,f'{p} t{t}',(2,128),0,.38,(0,120,0),1);T.append(q)
while len(T)%12: T.append(np.zeros_like(T[0]))
cv2.imwrite('kirm.png',np.vstack([np.hstack(T[i:i+12]) for i in range(0,len(T),12)]));pickle.dump(L,open('kirm.pkl','wb'))
