from uret import *
import heapq
def baglar(p):
    """her küçük parça için satır (zincirleme en yakınlık) + kırmızı kümeler"""
    im,ink,n,l,s,c=comps(p);body={}
    for q in G[p]:
        for g in G[p][q]:
            for i in g[2]: body[i]=q
    big=[i for i in range(1,n) if s[i][2]>600 and s[i][3]>120]
    inb=lambda i:any(s[b][0]-3<=s[i][0] and s[i][0]+s[i][2]<=s[b][0]+s[b][2]+3 and s[b][1]-3<=s[i][1] and s[i][1]+s[i][3]<=s[b][1]+s[b][3]+3 for b in big)
    rows=set(G[p])
    for i in range(1,n):
        if i in body or inb(i): continue
        q=int((s[i][1]/K-TOP)//PIT)
        for qq in(q,q-1,q+1):
            y0=(TOP+qq*PIT)*K
            if qq not in rows and 0<=qq<15 and s[i][4]>=92 and s[i][1]-y0<=81 and s[i][1]+s[i][3]-y0>=62: body[i]=qq;break
    ids=[i for i in range(1,n) if not inb(i)];pos={i:k for k,i in enumerate(ids)}
    bx=np.array([[s[i][0],s[i][1],s[i][0]+s[i][2],s[i][1]+s[i][3]] for i in ids]);C={}
    def ct(i):
        if i not in C: q=cevre(l,i,s);C[i]=q[::max(1,len(q)//(28 if i not in body else 90))]
        return C[i]
    def kom(i,r=55):
        b=bx[pos[i]];m=(bx[:,0]<b[2]+r)&(bx[:,2]>b[0]-r)&(bx[:,1]<b[3]+r)&(bx[:,3]>b[1]-r)
        return [ids[k] for k in np.where(m)[0] if ids[k]!=i]
    # satır: gövdelerden büyüyen zincir
    line=dict(body);best={};H=[]
    small=[i for i in ids if i not in body];NB={}
    for i in small:
        NB[i]=[(cdist(ct(i)*[WX,1],ct(j)*[WX,1]).min(),j) for j in kom(i)]
        for d,j in NB[i]:
            if j in body: heapq.heappush(H,(d,i,body[j]))
    dist={}
    rev={}
    for i in small:
        for d,j in NB[i]:
            if j not in body: rev.setdefault(j,[]).append((d,i))
    alt={i:{} for i in small}
    while H:
        d,i,q=heapq.heappop(H)
        if i in line: 
            if i in alt and q!=line[i] and q not in alt[i]: alt[i][q]=d
            continue
        line[i]=q;dist[i]=d
        for d2,j in rev.get(i,[]):
            if j not in line: heapq.heappush(H,(d2,j,q))
    mean=np.stack([ndi.mean(im[...,k],l,np.arange(n)) for k in range(3)],1)
    red=[i for i in small if mean[i][2]-mean[i][1]>45 and i in line]
    # kırmızı kümeler
    par={i:i for i in red}
    def f(a):
        while par[a]!=a:a=par[a]
        return a
    for i in red:
        for d,j in NB[i]:
            if j in par and d<9 and not (s[i][2]>24 and s[i][3]<15) and not (s[j][2]>24 and s[j][3]<15): par[f(i)]=f(j)
    K_={}
    for i in red: K_.setdefault(f(i),[]).append(i)
    return im,l,s,ids,body,line,dist,list(K_.values())
def kume(p):
    im,l,s,ids,body,line,dist,KU=baglar(p);o=[]
    for k in KU:
        x0=min(s[i][0] for i in k);y0=min(s[i][1] for i in k);x1=max(s[i][0]+s[i][2] for i in k);y1=max(s[i][1]+s[i][3] for i in k)
        cy=(y0+y1)/2;q=int((cy/K-TOP)//PIT);t=cy-(TOP+q*PIT)*K
        o.append((p,int(x0),int(y0),int(x1-x0),int(y1-y0),int(sum(s[i][4] for i in k)),len(k),round(float(t)),sorted({line[i]-q for i in k})))
    miss=[i for i in ids if i not in line]
    return o,[(p,[int(v) for v in s[i]]) for i in miss]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as P: R=P.map(kume,range(3,606),chunksize=8)
    L=[e for a,_ in R for e in a];print('küme',len(L),'satırsız',[e for _,b in R for e in b][:20])
    import collections
    C=collections.defaultdict(list)
    for e in L: C[(round(e[3]/3),round(e[4]/3),e[6])].append(e)
    pickle.dump((L,dict(C)),open('kume.pkl','wb'));print(len(C))
    for k,v in sorted(C.items(),key=lambda z:-len(z[1]))[:70]: print(k,len(v),'t',min(e[7] for e in v),max(e[7] for e in v),collections.Counter(tuple(e[8]) for e in v).most_common(4))
