from uret import *
from satir import baglar
def dr(p):
    """kırmızı üst işaretler: (küme, atandığı birim sağ/sol, sağdaki komşu gövde)"""
    im,l,s,ids,body,line,dist,KU=baglar(p);Lq,_=satirla(p);o=[]
    bq={}
    for i,q in body.items(): bq.setdefault(q,[]).append(i)
    rb={i:(im[l==i].astype(int)@[0,-1,1]).mean()>50 for i in body}
    for k in KU:
        x0=min(s[i][0] for i in k);y0=min(s[i][1] for i in k);x1=max(s[i][0]+s[i][2] for i in k);y1=max(s[i][1]+s[i][3] for i in k);q=Lq[k[0]];t=(y0+y1)/2-(TOP+q*PIT)*K
        if t>62 or (x1-x0>24 and y1-y0<15) or y1-y0<9: continue
        cx=(x0+x1)/2;w=[WN.get((p,q,gi)) for gi,g in enumerate(G[p].get(q,[]))];g=G[p].get(q,[])
        # işaretin altında/yakınında kelimeler
        W_={}
        for gi,gg in enumerate(g):
            key=('M',gi) if gg[3] else w[gi]
            a=W_.setdefault(key,[1e9,-1,False]);a[0]=min(a[0],int(gg[1]));a[1]=max(a[1],int(gg[0]));a[2]|=any(rb[i] for i in gg[2])
        o.append((p,q,int(x0),int(y0),int(x1-x0),int(y1-y0),len(k),round(t),cx,sorted([(v[1],v[0],str(kk),bool(v[2])) for kk,v in W_.items()],reverse=True)))
    return o
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as P: L=[e for x in P.map(dr,range(3,606),chunksize=8) for e in x]
    pickle.dump(L,open('durak.pkl','wb'));print(len(L))
