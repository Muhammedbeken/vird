from ortak import *
from scipy import ndimage as ndi
XL,XR=int(79.3*K),int(459.3*K)
def comps(p):
    im=load(p);H,W=im.shape[:2]
    d=np.abs(im.astype(int)-BG[None,None]-0).max(2)
    bg=np.array([219,249,253]);d=np.abs(im.astype(int)-bg).max(2)
    ink=(d>60).astype(np.uint8);ink[:int(65.6*K)]=0;ink[1726:]=0;ink[:,:XL]=0;ink[:,XR:]=0
    n,l,s,c=cv2.connectedComponentsWithStats(ink,connectivity=8)
    return im,ink,n,l,s,c
def lines_of(p):
    """ayet kayıtlarından satır üst/alt sınırları: satır no -> (üst,alt) pt"""
    B={}
    for key,j,m,s in SEG[p]:
        pg,fs,fx,ls,lx,top,yA,yB,bot=s
        B.setdefault(fs,[]).append((fx,lx if fs==ls else 0,key))
        for q in range(fs,ls+1): B.setdefault(q,[])
    return B
if __name__=='__main__':
    im,ink,n,l,s,c=comps(440)
    print(sorted(lines_of(440)))
    txt=[i for i in range(1,n)]
    # satır taban çizgisi
    for q in range(15):
        y0=int((TOP+q*PIT)*K);y1=int((TOP+(q+1)*PIT)*K);r=ink[y0-10:y1+20].sum(1);print(q,y0,y1,'taban',y0-10+int(np.argmax(r)),r.max())
    import collections
    # taban bandına değen bileşen alanları
    q=8;y0=int((TOP+q*PIT)*K)
    for i in sorted(range(1,n),key=lambda i:-(s[i][0]+s[i][2])):
        if y0-8<c[i][1]<y0+PIT*K+8 and s[i][4]>=70: print(i,'x',s[i][0]+s[i][2],s[i][0],'y',s[i][1]-y0,s[i][1]+s[i][3]-y0,'alan',s[i][4],im[l==i].mean(0).astype(int))
