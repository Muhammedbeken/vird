from denet import *
from scipy.sparse import lil_matrix,diags
from scipy.sparse.linalg import lsqr
def tx(w):
    for c in '۞۩ۖۗۚۛۙۜۘ ': w=w.replace(c,'')
    return w
def say(u):
    """işaret sayısı; bitişik/ayrı nokta grupları tek sayılır"""
    P=[e for e in u['v'] if not e[8] and e[6]<40];dt=[e for e in P if e[3]<=9 and e[4]<=9 and e[5]<=48 and not(e[4]>=9)];n=len(P)
    # birbirine çok yakın küçük noktaları birleştir
    par=list(range(len(dt)))
    def f(a):
        while par[a]!=a:a=par[a]
        return a
    for i in range(len(dt)):
        for j in range(i):
            a,b=dt[i],dt[j];gx=max(a[1],b[1])-min(a[1]+a[3],b[1]+b[3]);gy=max(a[2],b[2])-min(a[2]+a[4],b[2]+b[4])
            if gx<=4 and gy<=4 and f(i)!=f(j): par[f(i)]=f(j);n-=1
    return n
for u in U: u['n']=say(u)
UU=[u for u in U if u['w'] and not u['red']]
S=collections.defaultdict(list)
for u in UU:
    if len(u['w'])==1: S[tx(KW[u['w'][0][0]][u['w'][0][1]])].append(u)
sup=[];kalan=[];tam=0
for w,L in S.items():
    m,n=collections.Counter(x['n'] for x in L).most_common(1)[0]
    if len(L)<4 or n<.6*len(L): kalan+=L;continue
    for x in L:
        if x['n']==m: tam+=1
        else: sup.append((x['n']-m,x))
kalan+=[u for u in UU if len(u['w'])>1]
print('aynı',tam,'farklı',len(sup),'modelle bakılacak',len(kalan))
def ft(ws):
    c=collections.Counter()
    for k,j in ws:
        w=tx(KW[k][j]);w=[x for x in w];c.update(w);c['son'+''.join(w[-2:])]+=1;c['ilk'+''.join(w[:2])]+=1
        for a,b in zip(w,w[1:]): c['2'+a+b]+=1
        for a,b,d in zip(w,w[1:],w[2:]): c['3'+a+b+d]+=1
    return c
X=[ft(u['w']) for u in UU];cn=collections.Counter(f for x in X for f in x);F={f:i for i,f in enumerate(f for f,n in cn.items() if n>=5)}
M_=lil_matrix((len(X),len(F)))
for i,x in enumerate(X):
    for f,n in x.items():
        if f in F: M_[i,F[f]]=n
M_=M_.tocsr();y=np.array([u['n'] for u in UU],float);wt=np.ones(len(y))
for _ in range(5):
    q=np.sqrt(wt);s=lsqr(diags(q)@M_,q*y,damp=.7,iter_lim=400)[0];r=y-M_@s;wt=1/np.maximum(.15,np.abs(r))
ik={id(u) for u in kalan};R=[(float(r[i]),UU[i]) for i in range(len(UU)) if id(UU[i]) in ik]
print('model artık',np.percentile(np.abs(r),[50,90,99]),'kalan >0.6:',sum(abs(a)>.6 for a,_ in R),'>.8',sum(abs(a)>.8 for a,_ in R))
sup2=[(a,u) for a,u in R if abs(a)>.6]
pickle.dump((sup,sup2),open('sup.pkl','wb'))
print(collections.Counter((d,KW[u['w'][0][0]][u['w'][0][1]]) for d,u in sup).most_common(40))
