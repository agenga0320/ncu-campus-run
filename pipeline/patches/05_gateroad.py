# 通往正門的東西向長路上有隱形牆：校地外框（boundary）在路面上有幾根拼接留下的尖刺（往路中間伸進去又退回），
# 走路判定會把外框邊當牆。把這些尖刺頂點刪掉，外框沿路邊直線走。
# 用法：python pipeline/patches/05_gateroad.py（找不到這些點就表示已套用，不做事）
import json,os
P='data/walk114.json';w=json.load(open(P,encoding='utf8'));b=w['boundary'][0]
SPIKES=[(502.6,30.7),(516.7,30.5),(609.7,32.5),(610.9,34.5),(694.8,16.4),(694.7,16.4)]
keep=[q for q in b if not any(abs(q[0]-x)<.06 and abs(q[1]-y)<.06 for x,y in SPIKES)]
print('removed',len(b)-len(keep))
if len(keep)<len(b):
 w['boundary'][0]=keep
 json.dump(w,open(P+'.tmp','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));os.replace(P+'.tmp',P)
