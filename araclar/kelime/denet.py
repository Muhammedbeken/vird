import pickle,collections,numpy as np
from hizala import T,harf
import sys
D,KW,_,_,_=pickle.load(open('dp.pkl','rb'));B=pickle.load(open('denet.pkl','rb'))
ND=dict(zip('بجنفخذضظغزقتشثي',[1,1,1,1,1,1,1,1,1,1,2,2,3,3,2]))
def nokta(w):
    H=[c for c,o in harf(w)];n=0
    for i,c in enumerate(H):
        if c=='ة': n+=2
        elif c=='ي':
            if i<len(H)-1 : n+=2
        else: n+=ND.get(c,0)
    n-=2*w.count('ئ') if not w.endswith('ئ') else 0
    return n
def tur(e):
    i,x,y,w,h,a,r,bw,body=e
    if w<=8 and h<=8 and a<=33: return 'n1'
    if h<=8 and 9<=w<=14 and a>=39: return 'n2'
    if h<=9 and w>=9: return 'f'
    if w<=7 and h>=11: return 'u'
    if w<=10 and h<=12: return 's'
    return 'd'
U=[]
for p,o,r in B:
    for u,(q,t,v) in r['dn'].items():
        if t: continue
        ws=[]
        for e in sorted(v,key=lambda e:-e[1]):
            if e[8] and e[7] and e[7]!=('M',) and e[7] not in ws: ws.append(e[7])
        ws.sort(key=lambda w:(tuple(map(int,w[0].split(':'))),w[1]))
        c=collections.Counter(tur(e) for e in v if not e[8] and e[6]<40);red=sum(e[6]>=40 and e[8] for e in v)
        bx=(min(e[1] for e in v),max(e[1]+e[3] for e in v))
        U.append(dict(p=p,q=q,w=tuple(ws),c=c,bx=bx,red=red,v=v))
if __name__=='__main__':
    print('birim',len(U),'tek kelime',sum(len(u['w'])==1 for u in U))
    # bütün kelimeler tam bir kez
    cw=collections.Counter(w for u in U for w in u['w']);al={(k,j) for k in KW for j in range(len(KW[k])) if D[k] and D[k][0][0]>2}
    print('kelime',len(cw),'çift birimde',sum(v>1 for v in cw.values()),'eksik',len(al-set(cw)),list(al-set(cw))[:5])
    d=collections.Counter()
    ex=[]
    for u in U:
        if u['red']: continue
        g=u['c']['n1']+2*u['c']['n2'];b=sum(nokta(KW[k][j]) for k,j in u['w']);d[g-b]+=1
        if g!=b: ex.append((g-b,[KW[k][j] for k,j in u['w']],dict(u['c']),u['p']))
    print(sorted(d.items()));import random;random.seed(1)
    cc=collections.Counter((x[0],x[1][0]) for x in ex if len(x[1])==1);print(cc.most_common(60))
    # üç nokta/ikili biçimleri
    z=collections.Counter()
    for u in U:
        if len(u['w'])==1 and not u['red']:
            k,j=u['w'][0]
            if 'ث' in KW[k][j] or 'ش' in KW[k][j]: z.update((e[3],e[4],e[5]//5*5) for e in u['v'] if not e[8])
    print(z.most_common(14))
