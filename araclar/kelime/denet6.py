from uret import *
from satir import baglar
import collections
def f_(p):
    im,l,s,ids,body,line,dist,KU=baglar(p);Lq,kume=satirla(p);o=[]
    allc=[i for i in ids]
    for i in ids:
        if i in body or i in kume: continue
        cy=s[i][1]+s[i][3]/2;q=int((cy/K-TOP)//PIT);t=cy-(TOP+q*PIT)*K
        if not 8<=t<=36: continue
        P=cevre(l,i,s);P=P[::max(1,len(P)//25)];x,y,w,h,a=s[i];d={}
        for j in ids:
            if j==i or s[j][0]>x+w+30 or s[j][0]+s[j][2]<x-30 or s[j][1]>y+h+45 or s[j][1]+s[j][3]<y-45: continue
            qj=body.get(j,Lq.get(j));Q=cevre(l,j,s);v=cdist(P*[WX,1],Q*[WX,1]).min()
            kk=(qj,'g' if j in body else 'i')
            d[kk]=min(d.get(kk,999),v)
        up=d.get((q-1,'g'),999);lo=min(d.get((q,'g'),999),d.get((q,'i'),999))
        o.append((p,int(x),int(y),int(w),int(h),int(a),round(float(t)),Lq[i]-q,round(float(up)),round(float(lo)),round(float(d.get((q-1,'i'),999)))))
    return o
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as P: L=[e for x in P.map(f_,range(3,606),chunksize=8) for e in x]
    pickle.dump(L,open('d6.pkl','wb'));print(len(L))
    A_=[e for e in L if e[7]==0 and min(e[8],e[10])<=14];B_=[e for e in L if e[7]==-1 and e[9]<=14]
    print('alta yazılmış ama üste yakın',len(A_),'üste yazılmış ama alta yakın',len(B_))
    def mont(L,fn):
        T=[]
        for e in L:
            p,x,y,w,h=e[:5];im=load(p);cx,cy=x+w//2,y+h//2;q=im[max(cy-65,0):cy+65,max(cx-60,0):cx+60].copy();q=cv2.copyMakeBorder(q,0,130-q.shape[0],0,120-q.shape[1],cv2.BORDER_CONSTANT);cv2.rectangle(q,(60-w//2-3,65-h//2-3),(60+w//2+3,65+h//2+3),(255,0,0) if e[7] else (0,0,255),1);cv2.putText(q,f'{p} t{e[6]} {e[8]}/{e[9]}/{e[10]}',(2,128),0,.33,(0,120,0),1);T.append(q)
        while len(T)%12: T.append(np.zeros_like(T[0]))
        cv2.imwrite(fn,np.vstack([np.hstack(T[i:i+12]) for i in range(0,len(T),12)]))
    A_.sort(key=lambda e:min(e[8],e[10])-e[9]);B_.sort(key=lambda e:e[9]-e[8])
    mont(A_[:96],'a6.png')
    if B_: mont(B_[:60],'b6.png')
