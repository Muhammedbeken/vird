from dpm import *
D,KW,_,W0,F0=pickle.load(open('dp.pkl','rb'));W.update(W0);FW.update(F0)
def trans(key):
    g=D[key];ws=KW[key];n=len(g);m=len(ws);E=[[] for _ in range(m)]
    for j in range(m):
        o=OP[ws[j]];mx=max(map(len,o))+2
        for i in range(n):
            ln=g[i][:2];gapc=0
            if i>0 and g[i-1][:2]==ln:
                gp=g[i-1][3]-g[i][2];gapc=2.2 if gp<0 else 1.6 if gp<5 else .8 if gp<9 else 0 if gp<14 else -1.0
            for e in range(i+1,min(n,i+mx)+1):
                if g[e-1][:2]!=ln: break
                wt=g[i][2]-min(x[3] for x in g[i:e]);best=1e9
                inner=sum(1.2 for a in range(i+1,e) if g[a-1][3]-g[a][2]>=16)
                for op in o:
                    ex=len(op);cc=2.6*abs((e-i)-ex)
                    if e-i==ex: cc+=sum(min(2.5,abs(math.log((g[i+a][2]-g[i+a][3]+4)/(pw(op[a])+4)))*2) for a in range(ex))/ex**.5
                    else: cc+=min(3,abs(math.log(wt/(sum(pw(x)+4 for x in op))))*2.5)
                    best=min(best,cc)
                E[j].append((i,e,best+gapc+inner))
    return n,m,E
def marj(key):
    if not D[key]: return key,None
    n,m,E=trans(key);I=1e9;F=np.full((m+1,n+1),I);B=np.full((m+1,n+1),I);F[0,0]=0;B[m,n]=0
    for j in range(m):
        for i,e,c in E[j]:
            if F[j,i]+c<F[j+1,e]: F[j+1,e]=F[j,i]+c
    for j in range(m-1,-1,-1):
        for i,e,c in E[j]:
            if B[j+1,e]+c<B[j,i]: B[j,i]=B[j+1,e]+c
    if F[m,n]>=I: return key,None
    T_=F+B;out=[]
    for j in range(1,m):
        t=T_[j];i=int(t.argmin());b=t[i];q=t.copy();q[i]=I;out.append((i,float(min(q.min()-b,99))))
    return key,out
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as P: r=dict(P.map(marj,list(D),chunksize=100))
    pickle.dump(r,open('marj.pkl','wb'))
    v=np.array([x[1] for k,o in r.items() if o for x in o if D[k][x[0]-1][:2]==D[k][x[0]][:2]]);print(len(v),[(t,int((v<t).sum())) for t in(.3,.7,1,1.5,2,3)])
    ex=[(round(x[1],2),k,KW[k][j],KW[k][j+1]) for k,o in r.items() if o for j,x in enumerate(o) if x[1]<.7 and D[k][x[0]-1][:2]==D[k][x[0]][:2]];print(len(ex),ex[:40])
