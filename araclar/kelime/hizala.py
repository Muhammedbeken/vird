from bilesen import *
import re,sys,pickle,unicodedata
T={}
for s in range(1,115):
    for v in json.load(open(f'/tmp/q/package/dist/chapters/{s}.json'))['verses']: T[f"{s}:{v['id']}"]=v['text']
NC=set('ادذرزوةىء')
MAP={'ٱ':'ا','أ':'ا','إ':'ا','آ':'ا','ؤ':'و','ئ':'ي','ٮ':'ب'}
def harf(w):
    """kelime -> (harf, seçmeli) listesi; hançer elif seçmeli tam elif"""
    o=[]
    for i,ch in enumerate(w):
        if ch=='ٰ':
            if o and o[-1][0]!='ى' : o.append(('ا',1))
        elif ch=='ٔ' or ch in 'ـ': continue
        elif ch in MAP: o.append((MAP[ch],0))
        elif 'ء'<=ch<='ي': o.append((ch,1 if ch=='ء' and i==0 else 0))
    return o
def paws(L):
    """harf listesi -> bitişik parça listesi (biçimli harfler)"""
    P=[];cur=[]
    for i,ch in enumerate(L):
        cur.append(ch)
        if ch in 'ادذرزوةىء' or i==len(L)-1: P.append(''.join(cur));cur=[]
        elif i+1<len(L) and L[i+1]=='ء': P.append(''.join(cur));cur=[]
    if cur: P.append(''.join(cur))
    return P
def secenek(w):
    H=harf(w);op=[i for i,(c,o) in enumerate(H) if o];res=[]
    for m in range(1<<min(len(op),4)):
        off={op[j] for j in range(min(len(op),4)) if m>>j&1};res.append(tuple(paws([c for i,(c,o) in enumerate(H) if i not in off])))
    return list(dict.fromkeys(res))
def kelimeler(k): return [w for w in T[k].split() if any('ء'<=c<='ي' or c=='ٱ' for c in w)]
F=[]
def feat(p):
    d={}
    for i,ch in enumerate(p): 
        f=ch+('t' if len(p)==1 else 'b' if i==0 else 's' if i==len(p)-1 else 'o');d[f]=d.get(f,0)+1
    return d
def sayfa(p):
    """satır -> govde grupları [(sağ,sol,[bileşen],marker?)] sağdan sola"""
    im,ink,n,l,s,c=comps(p);hsv=None;S={}
    mean=np.stack([ndi.mean(im[...,k],l,np.arange(n)) for k in range(3)],1)
    satirlar=sorted(lines_of(p))
    for q in satirlar:
        y0=(TOP+q*PIT)*K;B=[]
        for i in range(1,n):
            x,y,w,h,a=s[i];t=y-y0;b=t+h
            if (a<92 and not (h>=26 and a>=60)) or b<62 or t>81: continue
            brown=a>500 and abs(w-h)<8 and 24<w<52 and mean[i][2]-mean[i][0]>25 and mean[i][2]<175 and 40<c[i][1]-y0<90 and a>.55*w*h
            red=mean[i][2]-mean[i][1]>70
            if red and b<70: continue
            B.append([x+w,x,[i],brown,h])
        B.sort(key=lambda b:-b[0]);G=[]
        for b in B:
            if G and not b[3] and not G[-1][3]:
                g=G[-1];ov=min(g[0],b[0])-max(g[1],b[1]);mn=min(g[0]-g[1],b[0]-b[1])
                if ov>.65*mn and min(g[4],b[4])<24: g[1]=min(g[1],b[1]);g[0]=max(g[0],b[0]);g[2]+=b[2];continue
            G.append(b)
        S[q]=G
    return S
if __name__=='__main__':
    print(T['36:1'],T['2:1'],secenek('ءَامَنُواْ'),secenek('أَعۡنَٰقِهِمۡ'))
    from multiprocessing import Pool
    with Pool(2) as P: r=P.map(sayfa,range(1,606),chunksize=8)
    pickle.dump(dict(zip(range(1,606),r)),open('govde.pkl','wb'))
    for q in (7,8): print(q,[(g[0],g[1],g[3]) for g in r[439][q]])
