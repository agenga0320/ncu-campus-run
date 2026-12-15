from pathlib import Path
import json,os
p=Path(__file__).resolve().parents[2]/'data/walk114.json'
w=json.loads(p.read_bytes())
w['posts']=[t for t in w['posts'] if not (3<t[0]<22 and 227<t[1]<252 or 21<t[0]<28 and 324<t[1]<324.1 and t[2]==.19)]
g=next(g for g in w['groups'] if g['n'].startswith('22 理學院'))
def terrain_z(x,y):
 d=w['dem'];i=(x-d['x0'])/d['step'];j=(y-d['y0'])/d['step'];a,b=int(i),int(j);u,v=i-a,j-b
 def t(s,r):return d['h'][(b+r)*d['nx']+a+s]
 return (t(0,0)*(1-u-v)+u*t(1,0)+v*t(0,1) if u+v<=1 else t(1,1)*(u+v-1)+(1-u)*t(0,1)+(1-v)*t(1,0))
out=[]
for f in g['f']:
 if f[0] not in ['C6BBAB','BEB5A7']:out.append(f);continue
 c,a,b,_,d=f
 for j in range(6):
  def q(i,y):return [a[0]+(b[0]-a[0])*i/6,y]
  def pt(i,y):return q(i,y)+[round(terrain_z(*q(i,y))+.066,5)]
  y=a[1];out.append([c,pt(j,y),pt(j+1,y),pt(j+1,y+1),pt(j,y+1)])
g['f']=out
if len(g['b'])==5:
 for j in range(7):g['b'].append(['A59887',17.82+j*.35,288.65,16.57-.72-.17*j,.36,5.85,1.42,0])
s=next(o for o in w['signs']if o[0]=='科三館');s[7:9]=[44,297]
tmp=p.with_suffix('.sc.tmp');tmp.write_text(json.dumps(w,ensure_ascii=False,separators=(',',':')),'utf8');os.replace(tmp,p)
