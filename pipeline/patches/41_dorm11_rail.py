from pathlib import Path
import json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
g=next(g for g in w['groups']if g['n']=='40 男十一舍前廣場')
g['b']=[b for b in g['b'] if b[0] not in ('ADAAA0','DFDBCB','C9C6BA')]
def rail(x,a,b,z,Z,width,h,c):
 l=x-width/2;r=x+width/2
 v=[[l,a,z],[l,b,Z],[r,b,Z],[r,a,z]]
 u=[[x,y,t-h]for x,y,t in v]
 g['f'].extend([[c,*v],[c,*u[::-1]]])
 for i in range(4):g['f'].append([c,v[i-1],u[i-1],u[i],v[i]])
def block(c,x,y,z,a,b,h):g['b'].append([c,x,y,z,a,b,h,0])
def barrier(x,a,b):
 w['collision'].append(dict(p=[[x+i,y]for i,y in [(-.15,a),(-.15,b),(.15,b),(.15,a),(-.15,a)]],holes=[]))
for x in [284.13,295.87]:
 rail(x,-248.28,-251.44,25.51,26.29,.27,.38,'A5A297')
 rail(x,-248.28,-251.44,26.04,26.82,.32,.135,'D3CFC2')
 for i in range(6):block('C3BFB3',x,-248.4-.58*i,25.73+.143*i,.26,.16,.426)
 barrier(x,-243.2,-251.44)
 # A raised curb separates the side slope from the level stair approach.
 z=25.6 if x<290 else 25.44
 rail(x,-243.2,-248.29,z+.12,26.025,.23,.22,'BCA995')
rail(274.17,-243.2,-251,26.27,26.62,.32,.72,'B4AA9E')
rail(274.17,-243.2,-251,26.32,26.67,.39,.09,'DFD5C6')
rail(274.17,-251,-258.1,26.62,26.62,.32,.72,'B4AA9E')
rail(274.17,-251,-258.1,26.67,26.67,.39,.09,'DFD5C6')
barrier(274.17,-243.2,-258.1)
tmp=p.with_suffix('.d11.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
