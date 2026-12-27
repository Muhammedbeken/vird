from bilesen import *
from scipy import ndimage as ndi
import pickle,sys,os
from scipy.spatial.distance import cdist
D,KW,_,_,_=pickle.load(open('dp.pkl','rb'));MJ=pickle.load(open('marj.pkl','rb'));G=pickle.load(open('govde.pkl','rb'))
# grup -> (ayet, kelime no); güvenli bölme yerleri
WN={};BR={}
for key,L in D.items():
    if not MJ.get(key): 
        if L and L[0][0]>2 and len(KW[key])==1:
            for g in L: WN[(g[0],g[1],g[4])]=(key,0)
        elif L and L[0][0]>2: print('marjsız',key,len(KW[key]))
        continue
    cut=[0]+[i for i,_ in MJ[key]]+[len(L)]
    for w in range(len(cut)-1):
        for t in range(cut[w],cut[w+1]): WN[(L[t][0],L[t][1],L[t][4])]=(key,w)
    for w,(i,mg) in enumerate(MJ[key]): BR[(key,w)]=mg
WX=1.6
def cevre(l,i,s):
    x,y,w,h,a=s[i];m=(l[y:y+h,x:x+w]==i).astype(np.uint8);c,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    P=np.concatenate(c)[:,0,:]+[x,y];return P
DUR=pickle.load(open('durak_kelime.pkl','rb'));GI={}
for (a_,b_,c_),v_ in WN.items(): GI.setdefault((a_,)+v_,[]).append((b_,c_))
KIR=pickle.load(open('kirmizi.pkl','rb'));G.get(605,{}).pop(2,None)
def satirla(p):
    from satir import baglar
    im,l,s,ids,body,line,dist,KU=baglar(p);Lq={};kume={}
    for k in KU:
        x0=min(s[i][0] for i in k);y0=min(s[i][1] for i in k);y1=max(s[i][1]+s[i][3] for i in k);cy=(y0+y1)/2;q=int((cy/K-TOP)//PIT);t=cy-(TOP+q*PIT)*K
        d=KIR.get((p,int(x0),int(y0)));b=(d=='B') if d and d!='?' else t<=8
        for i in k: Lq[i]=min(14,max(0,q-1 if b else q));kume[i]=tuple(k)
    # gözle denetim: kırmızı "rabbî" altındaki uzun esreler üst satırındır
    for i in ids:
        if (p,int(s[i][0]),int(s[i][1])) in {(120,832,688),(390,834,474)}: Lq[i]=int((s[i][1]/K-TOP)//PIT)-1
    for i in ids:
        if i in body or i in Lq: continue
        cy=s[i][1]+s[i][3]/2;q=int((cy/K-TOP)//PIT);t=cy-(TOP+q*PIT)*K
        if (p,int(s[i][0]),int(s[i][1])) in {(40,884,381),(65,400,467)}: Lq[i]=q-1;continue # gözle denetim: li-nebiyyin, rîhin esreleri
        Lq[i]=min(14,max(0,q if t>=21 else q-1 if t<=9 else line[i]))
    return Lq,kume
def sayfa(p,zorla=()):
    im,ink,n,l,s,c=comps(p);rap=dict(p=p,sorun=[])
    U=[];ub={} # birim listesi: dict(q,tip,key,comps)
    rows=sorted(G[p]);kul=set()
    for q in rows:
        cur=None;prev=None
        for gi,g in enumerate(G[p][q]):
            mk=bool(g[3]);w=WN.get((p,q,gi))
            if not mk and w is None: rap['sorun'].append(('sahipsiz',q,gi));
            yeni=cur is None or (prev=='M') or (not mk and w!=prev and prev is not None and w is not None and w[0]==prev[0] and BR.get((w[0],w[1]-1),0)>=3)
            if yeni: cur=dict(q=q,t=0,key=w and w[0],c=[]);U.append(cur)
            cur['c']+=g[2];kul.update(g[2])
            if w: cur['key']=w[0]
            prev='M' if mk else w
    # başlık çerçevesi ve besmele
    bos=[q for q in range(15) if q not in rows]
    big=[i for i in range(1,n) if s[i][2]>600 and s[i][3]>120 and i not in kul]
    ban=[]
    for i in big: ban.append([s[i][0],s[i][1],s[i][0]+s[i][2],s[i][1]+s[i][3]])
    inban=lambda i:any(b[0]-3<=s[i][0] and s[i][0]+s[i][2]<=b[2]+3 and b[1]-3<=s[i][1] and s[i][1]+s[i][3]<=b[3]+3 for b in ban)
    B=[]
    for b in ban:
        if not any(o is not b and o[0]<=b[0] and o[1]<=b[1] and o[2]>=b[2] and o[3]>=b[3] for o in ban) or B==[]:
            if not any(abs(o[1]-b[1])<12 for o in B): B.append(b)
    ban=B;banc={i for i in range(1,n) if i not in kul and inban(i)}
    for q in bos:
        y0=(TOP+q*PIT)*K
        bb=[i for i in range(1,n) if i not in kul and i not in banc and s[i][4]>=92 and s[i][1]-y0<=81 and s[i][1]+s[i][3]-y0>=62]
        if bb: U.append(dict(q=q,t=1,key=None,c=bb));kul.update(bb)
    # küçük parçalar: en yakın gövde
    lab=np.zeros(n,int)
    for u,x in enumerate(U,1):
        for i in x['c']: lab[i]=u
    CT={i:cevre(l,i,s) for i in range(1,n) if i not in banc}
    BC=[i for i in CT if lab[i]];bx=np.array([[s[i][0],s[i][1],s[i][0]+s[i][2],s[i][1]+s[i][3]] for i in BC])
    amb=[];atama={};Lq,kume=satirla(p)
    for i in CT:
        if lab[i] or i in atama: continue
        kk=list(kume.get(i,(i,)));P=np.concatenate([CT[z] for z in kk]);P0=P.min(0);P=P[::max(1,len(P)//40)];x,y=P.min(0);w,h=P.max(0)-[x,y]+1;r=110;qi=Lq[i]
        near=[BC[j] for j in np.where((bx[:,0]<x+w+r)&(bx[:,2]>x-r)&(bx[:,1]<y+h+r)&(bx[:,3]>y-r))[0] if U[lab[BC[j]]-1]['q']==qi]
        ds={}
        for j in near:
            Q=CT[j];d=cdist(P*[WX,1],Q*[WX,1]).min();u=lab[j];ds[u]=min(ds.get(u,1e9),d)
        if not ds: rap['sorun'].append(('uzak',i,[int(v) for v in s[i]]));continue
        dvar=i in kume and DUR.get((p,int(P0[0]),int(P0[1]))) is not None
        if not dvar and U[min(ds,key=ds.get)-1]['t']==0:
            c_=x+w/2;hz=[(u,min(s[j][0] for j in U[u-1]['c']),max(s[j][0]+s[j][2] for j in U[u-1]['c'])) for u in ds]
            ic=[u for u,a_,b_ in hz if a_<=c_<=b_]
            if len(ic)==1:
                
                for z in kk: atama[z]=ic[0]
                # kenara çok yakınsa ve komşu daha yakın görünüyorsa ayırma
                y_=min(ds,key=ds.get);a_,b_=[(p1,p2) for u,p1,p2 in hz if u==ic[0]][0]
                if y_!=ic[0] and min(c_-a_,b_-c_)<4: amb.append((i,ic[0],y_,0,0))
                continue
            if not ic:
                m_=sorted((max(a_-c_,c_-b_),u) for u,a_,b_ in hz);
                for z in kk: atama[z]=m_[0][1]
                if len(m_)>1 and m_[1][0]-m_[0][0]<8: amb.append((i,m_[0][1],m_[1][1],0,0))
                continue
        o=sorted(ds.items(),key=lambda t:t[1]);
        dk=DUR.get((p,int(P0[0]),int(P0[1]))) if i in kume else None
        if dk is not None:
            us={int(lab[G[p][b][c][2][0]]) for b,c in GI[(p,)+dk] if b==qi}
            if len(us)==1:
                hu=us.pop();rap['durak']=rap.get('durak',0)+1;rap['durakdeg']=rap.get('durakdeg',0)+(hu!=o[0][0])
                for z in kk: atama[z]=hu
                continue
        
        for z in kk: atama[z]=o[0][0]
        if len(o)>1 and i not in kume:
            ic=[u for u,_ in o[:2] if min(s[j][0] for j in U[u-1]['c'])<=x and x+w<=max(s[j][0]+s[j][2] for j in U[u-1]['c'])]
            if ic==[o[0][0]] and o[1][1]-o[0][1]>=3: continue
        if len(o)>1 and (o[1][1]<o[0][1]*1.35 or o[1][1]-o[0][1]<5): amb.append((i,o[0][0],o[1][0],round(o[0][1],1),round(o[1][1],1)))
    # gözle denetim: "kıf" (قف) işaretinin noktaları kendi gövdesiyle gider
    ks={(235,1049,1195):(1034,1199),(235,1055,1194):(1034,1199),(400,762,679):(746,684),(400,769,678):(746,684),(400,872,1503):(849,1509),(400,865,1504):(849,1509)}
    for i in list(atama):
        g_=ks.get((p,int(s[i][0]),int(s[i][1])))
        if g_: hd=[j for j in atama if (int(s[j][0]),int(s[j][1]))==g_];assert len(hd)==1,(p,g_);atama[i]=atama[hd[0]];rap['kif']=rap.get('kif',0)+1
    # satır altı kırmızı notlar (idgam, kasr, imale...): parçaları tek kelimede toplanamıyorsa o kelimeler ayrılmaz
    alt_=sorted({k for i,k in kume.items() if s[i][1]+s[i][3]/2-(TOP+Lq[i]*PIT)*K>78 and k[0] in atama},key=lambda k:min(s[z][0] for z in k));bag=[]
    for a_ in range(len(alt_)):
        for b_ in range(a_+1,len(alt_)):
            A1,B1=alt_[a_],alt_[b_];ax=max(s[z][0]+s[z][2] for z in A1);bx_=min(s[z][0] for z in B1)
            if Lq[A1[0]]==Lq[B1[0]] and -40<bx_-ax<16 and atama[A1[0]]!=atama[B1[0]]: amb.append((A1[0],atama[A1[0]],atama[B1[0]],0,0));bag.append((p,Lq[A1[0]],int(ax),int(bx_)))
    rap['altnot']=bag
    # belirsiz işaretler: aynı satırda komşuysa birimleri birleştir, satırlar arasıysa bildir
    par=list(range(len(U)+1))
    def f(a):
        while par[a]!=a:a=par[a]
        return a
    sat=[]
    for i,a,b,d1,d2 in amb:
        if U[a-1]['q']==U[b-1]['q']:
            if U[a-1]['t']==0:
                lo,hi=sorted((f(a),f(b)))
                for t in range(min(a,b),max(a,b)): par[f(t+1)]=f(t)
        else: sat.append((i,a,b,d1,d2,[int(v) for v in s[i]]))
    for a,b in zorla: par[f(a)]=f(b)
    for i,u in atama.items(): lab[i]=u
    lab=np.array([f(u) if u else 0 for u in lab]);ids=sorted(set(lab)-{0});
    rap['birlesen']=len(U)-len(ids);rap['satirarasi']=sat;rap['bos']=bos;rap['ban']=[list(map(int,b)) for b in ban]
    tas=[]
    gb={}
    for i in range(1,n):
        if lab[i] and i not in atama:
            a=gb.setdefault(lab[i],[1e9,-1]);a[0]=min(a[0],s[i][0]);a[1]=max(a[1],s[i][0]+s[i][2])
    for i in atama:
        if lab[i] in gb and not (i in kume and DUR.get((p,int(min(s[z][0] for z in kume[i])),int(min(s[z][1] for z in kume[i])))) is not None):
            c_=s[i][0]+s[i][2]/2;a=gb[lab[i]];d_=c_-a[1] if c_>a[1] else c_-a[0] if c_<a[0] else 0
            if abs(d_)>0:
                kom=[(gb[u][0],gb[u][1]) for u in gb if u!=lab[i] and U[u-1]['q']==U[lab[i]-1]['q'] and gb[u][0]-3<=c_<=gb[u][1]+3]
                tas.append((p,[int(v) for v in s[i]],round(float(d_),1),bool(kom)))
    rap['tas']=tas
    bw={}
    for q in G[p]:
        for gi,g in enumerate(G[p][q]):
            w=WN.get((p,q,gi))
            for i in g[2]: bw[i]=('M',) if g[3] else w
    mn_=np.stack([ndi.mean(im[...,k],l,np.arange(n)) for k in range(3)],1);dn={}
    for i in range(1,n):
        if lab[i]: dn.setdefault(int(lab[i]),[]).append((i,)+tuple(int(v) for v in s[i])+(int(mn_[i][2]-mn_[i][1]),bw.get(i),int(i in bw)))
    rap['dn']={u:(U[u-1]['q'],U[u-1]['t'],v) for u,v in dn.items()}
    L=lab[l] # piksel -> birim
    tum=(l>0)&~np.isin(l,list(banc));rap['atanmamis']=int((tum&(L==0)).sum())
    dt,ix=ndi.distance_transform_edt(L==0,return_indices=True);V=L[ix[0],ix[1]]
    raw=np.abs(im.astype(int)-np.array([219,249,253])).max(2)>14
    out=[];H,Wd=l.shape;kont=np.zeros((H,Wd),np.uint8);npol=0;npt=0
    for u in ids:
        own=L==u;ys,xs=np.where(own);x0,x1,y0,y1=xs.min()-2,xs.max()+3,ys.min()-2,ys.max()+3
        o=own[y0:y1,x0:x1];fo=((L[y0:y1,x0:x1]!=u)&(L[y0:y1,x0:x1]>0))|np.isin(l[y0:y1,x0:x1],list(banc))
        q=U[u-1]['q'];base=int(round((TOP+q*PIT)*K));poly=None
        if fo.any():
            reg=((V[y0:y1,x0:x1]==u)&~fo).astype(np.uint8);od=cv2.dilate(o.astype(np.uint8),np.ones((3,3),np.uint8))&reg
            cs,_=cv2.findContours(reg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
            cs=[k for k in cs if (o&(cv2.fillPoly(np.zeros(o.shape,np.uint8),[k],1)>0)).any()]
            for eps in(4,3,2.2,1.5,1,.7,0):
                ps=[cv2.approxPolyDP(k,eps,True) if eps else k for k in cs];mm=cv2.fillPoly(np.zeros(o.shape,np.uint8),ps,1)
                if not (mm.astype(bool)&fo).any() and not (o&(mm==0)).any() and ((od>0)&(mm==0)).sum()<=(3 if eps>.7 else 1e9): break
            else:
                kom_=[v for v in set(np.unique(L[y0:y1,x0:x1]))-{0,u} if v in ids and U[v-1]['q']==U[u-1]['q']]
                rap['sorun'].append(('poligon',u,[int(v) for v in kom_]))
            poly=[[int(v) for v in k[:,0,:].ravel()] for k in ps] if ps else [[0,0,1,0,0,1]];npol+=1;npt+=sum(len(k) for k in poly)//2
            kont[y0:y1,x0:x1]+=mm*(o|fo)
        else: kont[y0:y1,x0:x1]+=(o).astype(np.uint8)
        out.append((q,int(x0),int(x1),int(y0-base),int(y1-base),U[u-1]['t'],U[u-1]['key'],poly))
    rap['tek']=int(((kont!=1)&tum).sum());rap['n']=len(ids);rap['npol']=npol;rap['npt']=npt;rap['banc']=len(banc)
    z=[(x[1],x[2][0]) for x in rap['sorun'] if x[0]=='poligon' and x[2]]
    if z and len(zorla)<40: return sayfa(p,tuple(zorla)+tuple(z))
    return p,out,rap
if __name__=='__main__':
    ps=[int(a) for a in sys.argv[1:]] or range(3,606)
    if len(sys.argv)>1:
        for p in ps:
            _,o,r=sayfa(p);print(r)
            for x in o[:6]: print(x if not x[7] else x[:7]+(len(x[7][0])//2,))
    else:
        from multiprocessing import Pool
        with Pool(2) as P: R=P.map(sayfa,ps,chunksize=6)
        pickle.dump(R,open(os.environ.get('CIK','birim.pkl'),'wb'));print('bitti',len(R))
