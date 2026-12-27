from ortak import *
import pickle,collections
L,_=pickle.load(open('kume.pkl','rb'))
print('t<=8 ve satır 0:',sum(e[7]<=8 and e[8]!=[-1] for e in L),'t 17-60 ve -1:',sum(17<=e[7]<=60 and -1 in e[8] for e in L))
bel=lambda t:t<=7 or t>=70
def benzer(e): return [f for f in L if abs(f[3]-e[3])<=1 and abs(f[4]-e[4])<=1 and f[6]==e[6] and abs(f[5]-e[5])<=max(6,.08*e[5])]
Z=[e for e in L if 8<=e[7]<=16];print('ara bölge',len(Z))
O=[];
for e in Z:
    b=benzer(e);nb=sum(bel(f[7]) for f in b);na=sum(20<=f[7]<=65 for f in b);O.append((e,na,nb))
tur=collections.Counter('üst' if na>10*nb and na>=5 else 'alt' if nb>10*na and nb>=5 else '?' for _,na,nb in O);print(tur)
pickle.dump(O,open('ara.pkl','wb'))
def mont(L,fn,per=12):
    T=[]
    for (p,x,y,w,h,a,m,t,ln),na,nb in L:
        im=load(p);cx,cy=x+w//2,y+h//2;q=im[max(cy-65,0):cy+65,max(cx-60,0):cx+60].copy();q=cv2.copyMakeBorder(q,0,130-q.shape[0],0,120-q.shape[1],cv2.BORDER_CONSTANT);cv2.rectangle(q,(60-w//2-3,65-h//2-3),(60+w//2+3,65+h//2+3),(255,0,0),1);cv2.putText(q,f'{t} {na}/{nb}',(2,128),0,.38,(0,120,0),1);T.append(q)
    while len(T)%per: T.append(np.zeros_like(T[0]))
    cv2.imwrite(fn,np.vstack([np.hstack(T[i:i+per]) for i in range(0,len(T),per)]))
if __name__!="__main__": raise SystemExit
import random;random.seed(1)
f=lambda k:[o for o in O if ('üst' if o[1]>10*o[2] and o[1]>=5 else 'alt' if o[2]>10*o[1] and o[2]>=5 else '?')==k]
q=f('?');print(len(q));mont(q[:120],'soru.png')
a=f('alt');u=f('üst');mont(random.sample(a,min(36,len(a)))+random.sample(u,min(48,len(u))),'au.png')
