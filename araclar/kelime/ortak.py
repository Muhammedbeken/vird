import cv2,numpy as np,json
R='/home/claude/vird/';A=json.load(open(R+'www/data/ayah.json'))['a'];M=json.load(open(R+'www/data/mushaf.json'))
K=1302/538.76;TOP=63.3;PIT=(708.8-63.3)/15;BG=np.array([225,253,255],int)
def load(p): return cv2.imread(R+f'docs/mushaf/{p:03}.webp')
SEG={}
for key,v in A.items():
    for j,s in enumerate(v): SEG.setdefault(s[0],[]).append((key,j,len(v),s))
