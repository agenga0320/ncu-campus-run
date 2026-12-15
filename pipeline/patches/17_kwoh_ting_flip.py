# 國鼎圖書資料館模型前後顛倒：旋轉角 90° 改成 270°（繞外框中心轉 180°，外框不變，碰撞範圍不用動）。
# 清掉 sha256 讓 tools/sync_models.py 重新換算 .bin。
import json, os
M = 'data/models.json'; L = json.load(open(M, encoding='utf8'))
e = next(e for e in L['models'] if e['model'] == 'kwoh-ting-library')
if e['placement'][3] == 90:
    e['placement'][3] = 270; e['sha256'] = ''
open(M + '.tmp', 'w', encoding='utf8').write(json.dumps(L, ensure_ascii=False, indent=1)); os.replace(M + '.tmp', M)
print('kwoh-ting angle', e['placement'][3])
