from hizala import *
import math
G=pickle.load(open('govde.pkl','rb'))
def dizi():
    """ayet -> [(sayfa,satır,sağ,sol,idx)]; ayrıca işaret kontrolü"""
    D={};sorun=[]
    for key,v in A.items():
        if key=='bes': continue
        L=[];mk=0
        for pg,fs,fx,ls,lx,top,yA,yB,bot in v:
            for q in range(fs,ls+1):
                a=fx*K if q==fs else 1e9;b=lx*K if q==ls else -1
                for gi,g in enumerate(G[pg].get(q,[])):
                    m=(g[0]+g[1])/2
                    if b-1<m<a+1:
                        if g[3]: mk+=1
                        else: L.append((pg,q,int(g[0]),int(g[1]),gi))
        D[key]=L
        if mk!=1: sorun.append((key,mk))
    return D,sorun
D,so=dizi();print('işaret sorunu',len(so),so[:20])
KW={k:kelimeler(k) for k in D}
OP={}
for ws in KW.values():
    for w in ws:
        if w not in OP: OP[w]=secenek(w)
W={}
def pw(p):
    r=W.get(p)
    if r is None:
        r=sum(FW.get(f,18)*c for f,c in feat(p).items());W[p]=r
    return max(r,5)
FW={}
base={'ا':6,'د':20,'ذ':20,'ر':22,'ز':22,'و':24,'ة':24,'ى':38,'ء':14,'س':45,'ش':45,'ص':46,'ض':46,'ب':20,'ت':20,'ث':20,'ن':22,'ي':22,'م':18,'ك':34,'ل':14,'ه':22,'ع':20,'غ':20,'ح':28,'ج':28,'خ':28,'ف':24,'ق':24,'ط':30,'ظ':30}
for ch,w in base.items():
    for f in 'tbos': FW[ch+f]=w*(1.3 if f in 't' and ch not in 'ادذرزوةء' else 1.2 if f=='s' and ch not in 'ادذرزوةء' else .8 if f in 'bo' else 1)
def coz(key):
    g=D[key];ws=KW[key];n=len(g);m=len(ws);INF=1e9
    if n==0: return None
    C=[[INF]*(m+1) for _ in range(n+1)];P=[[None]*(m+1) for _ in range(n+1)];C[0][0]=0
    lo=max(1,n/m*0)
    for j in range(m):
        o=OP[ws[j]];mx=max(map(len,o))+2
        for i in range(n):
            c=C[i][j]
            if c>=INF: continue
            ln=g[i][:2]
            gapc=0
            if i>0 and g[i-1][:2]==ln:
                gp=g[i-1][3]-g[i][2];gapc=2.2 if gp<0 else 1.6 if gp<5 else .8 if gp<9 else 0 if gp<14 else -1.0
            for e in range(i+1,min(n,i+mx)+1):
                if g[e-1][:2]!=ln: break
                wt=g[i][2]-min(x[3] for x in g[i:e]);best=INF;bo=None
                inner=sum(1.2 for a in range(i+1,e) if g[a-1][3]-g[a][2]>=16)
                for op in o:
                    ex=len(op);cc=2.6*abs((e-i)-ex)
                    if e-i==ex:
                        cc+=sum(min(2.5,abs(math.log((g[i+a][2]-g[i+a][3]+4)/(pw(op[a])+4)))*2) for a in range(ex))/ex**.5
                    else: cc+=min(3,abs(math.log(wt/(sum(pw(x)+4 for x in op))))*2.5)
                    if cc<best: best=cc;bo=op
                t=c+best+gapc+inner
                if t<C[e][j+1]: C[e][j+1]=t;P[e][j+1]=(i,bo)
    if C[n][m]>=INF: return None
    out=[];i=n
    for j in range(m,0,-1):
        a,o=P[i][j];out.append((a,i,o));i=a
    return C[n][m]/m,out[::-1]
def fit(R):
    import numpy as np
    fs={};rows=[];y=[]
    for key,r in R.items():
        if not r: continue
        g=D[key]
        for a,b,o in r[1]:
            if b-a==len(o):
                for t,p in enumerate(o): rows.append(feat(p));y.append(g[a+t][2]-g[a+t][3])
    for r in rows:
        for f in r: fs.setdefault(f,len(fs))
    from scipy.sparse import lil_matrix;from scipy.sparse.linalg import lsqr
    X=lil_matrix((len(rows),len(fs)))
    for i,r in enumerate(rows):
        for f,c in r.items(): X[i,fs[f]]=c
    s=lsqr(X.tocsr(),np.array(y,float),damp=1)[0]
    for f,i in fs.items(): FW[f]=float(s[i])
    W.clear()
    # sık parçaların doğrudan ortancası
    import collections
    Q=collections.defaultdict(list);
    for key,r in R.items():
        if not r: continue
        g=D[key]
        for a,b,o in r[1]:
            if b-a==len(o):
                for t,p in enumerate(o): Q[p].append(g[a+t][2]-g[a+t][3])
    for p,v in Q.items():
        if len(v)>=5: W[p]=float(np.median(v))
def tur(keys): return {k:coz(k) for k in keys}
if __name__=='__main__':
    ks=list(D);import random;random.seed(1);smp=random.sample(ks,900)
    for t in range(3):
        R=tur(smp if t<2 else ks);ok=[r for r in R.values() if r];eq=sum(b-a==len(o) for r in ok for a,b,o in r[1]);tt=sum(len(r[1]) for r in ok)
        print('tur',t,'çözülen',len(ok),'/',len(R),'parça sayısı tam tutan kelime %.4f'%(eq/tt),tt,'maliyet',np.mean([r[0] for r in ok]),flush=True)
        if t<3: fit(R)
    R=tur(ks);pickle.dump((D,KW,R,dict(W),dict(FW)),open('dp.pkl','wb'))
    ok=[r for r in R.values() if r];eq=sum(b-a==len(o) for r in ok for a,b,o in r[1]);tt=sum(len(r[1]) for r in ok);print('son %.4f'%(eq/tt),tt)
    print([k for k in ks if not R[k]][:20])
    print(sorted(((round(R[k][0],2),k) for k in ks if R[k]),reverse=True)[:25])
    r=R['36:9'];g=D['36:9'];print([(KW['36:9'][i],g[a][1],g[a][2],g[b-1][3],o) for i,(a,b,o) in enumerate(r[1])])
