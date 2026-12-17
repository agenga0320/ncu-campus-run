# 把 taiwan-buildings-3d 做好的中大建築模型（ncu-refined/ncu-<模型>/appearance.3mf）換算到校園座標，
# 寫成遊戲直接載入的 data/models/<模型>.bin，清單在 data/models.json。
#
# 用法（在 NCU-Campus 根目錄）：
#   python tools/sync_models.py           同步：改過（sha256 不同）的模型重新換算；ncu-refined 有、清單沒有的新模型自動加入
#   python tools/sync_models.py --check   只檢查：每個模型重新換算後是否和現有 .bin 一模一樣，不寫檔
#   python tools/sync_models.py --migrate 一次性：把 walk114.json 裡內嵌的模型搬成 .bin（已做過，不用再跑）
# 模型來源預設是 ../taiwan-buildings-3d，可用環境變數 NCU_MODELS_SRC 指定別的 ncu-refined 資料夾。
#
# 換算規則（2026-12-15 對 117 棟逐點驗證，誤差 0）：
#   3MF 單位是 mm，模型中心 = 頂點外框的中心，高度從最低點算起；底座（列印用的板子）厚 base mm。
#   q = (頂點 - (中心x, 中心y, 最低z)) × scale
#   東 = x + q.x·cosθ - q.y·sinθ + shift[0]；北 = y + q.x·sinθ + q.y·cosθ + shift[1]；高 = z0 + q.z - base·scale
#   three.js 座標存成 (東, 高, -北)。placement = [x, y, z0, θ(度), scale(m/mm), base(mm)]
#   models.json 裡有 floor（公尺）的建築：離底部 floor 以下的頂點壓到 floor，一樓變成可以穿過的穿堂。
import base64, hashlib, json, math, os, re, subprocess, sys, zipfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/walk114.json'
LIST = ROOT / 'data/models.json'
OUT = ROOT / 'data/models'
SRC = Path(os.environ.get('NCU_MODELS_SRC', ROOT.parent / 'taiwan-buildings-3d/ncu-refined'))
HIDE = ['52616A', 'B5BDA6']  # 列印底座的顏色，遊戲裡不畫

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def read3mf(p):
    z = zipfile.ZipFile(p)
    a = z.read(next(k for k in z.namelist() if k.endswith('.model'))).decode('utf8')
    v = np.array(re.findall(r'<vertex x="([-\d.eE+]+)" y="([-\d.eE+]+)" z="([-\d.eE+]+)"', a), float)
    pal = [c[1:7].upper() for c in re.findall(r'<base [^>]*displaycolor="(#[0-9A-Fa-f]{6,8})"', a)]
    dflt = int((re.search(r'<object [^>]*pindex="(\d+)"', a) or [0, 0])[1])
    t = re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^/]*)/>', a)
    idx = np.array([[int(x), int(y), int(w)] for x, y, w, _ in t], np.int64)
    col = np.array([int((re.search(r'p1="(\d+)"', r) or [0, dflt])[1]) for *_, r in t], np.uint8)
    assert len(pal) and len(idx) and col.max() < len(pal), p
    return v, idx, col, pal

def base_mm(v, idx, col, pal):
    b = [i for i, c in enumerate(pal) if c in HIDE]
    m = np.isin(col, b)
    return float(v[idx[m].ravel(), 2].max() - v[:, 2].min()) if m.any() else 0.0

def place(v, pl, shift=(0, 0)):
    x, y, z0, ang, s, base = pl
    th = math.radians(ang)
    c = (v.min(0) + v.max(0)) / 2
    q = (v - [c[0], c[1], v[:, 2].min()]) * s
    e = x + q[:, 0] * math.cos(th) - q[:, 1] * math.sin(th) + shift[0]
    n = y + q[:, 0] * math.sin(th) + q[:, 1] * math.cos(th) + shift[1]
    return np.c_[e, z0 + q[:, 2] - base * s, -n].astype(np.float32)

def pack(xyz, idx, col):
    big = len(xyz) > 65535
    return xyz.astype(np.float32).tobytes() + idx.astype(np.uint32 if big else np.uint16).tobytes() + col.astype(np.uint8).tobytes(), big

def write_bin(name, xyz, idx, col):
    data, big = pack(xyz, idx, col)
    (OUT / name).write_bytes(data)
    return {'file': name, 'nv': len(xyz), 'nt': len(idx), 'big': big, 'hash': hashlib.sha256(data).hexdigest()[:12]}

def decode(b):  # walk114.json 裡舊的內嵌格式
    d = lambda s: base64.b64decode(s)
    xyz = np.frombuffer(d(b[0]), np.float32).reshape(-1, 3)
    idx = np.frombuffer(d(b[1]), np.uint32 if xyz.size >= 196608 else np.uint16).reshape(-1, 3)
    return xyz, idx, np.frombuffer(d(b[2]), np.uint8), [c.upper() for c in b[3]]

def save_json(p, o, compact=True):
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')) if compact else json.dumps(o, ensure_ascii=False, indent=1), encoding='utf8')
    os.replace(tmp, p)

def migrate():
    D = json.loads(DATA.read_text(encoding='utf8'))
    assert not LIST.exists(), 'models.json 已存在，已經搬過了'
    OUT.mkdir(parents=True, exist_ok=True)
    models = []
    for g in D['groups']:
        if not g.get('binary'): continue
        xyz, idx, col, pal = decode(g['binary'])
        name = g.get('model') or 'group-' + g['n'].split()[0]
        e = {'group': g['n'], 'model': name, 'palette': pal, 'hide': HIDE + (['8EA671'] if name == 'male-dorm13' else []) if 'placement' in g else []}
        if 'placement' in g:
            e['placement'] = g['placement']; e['sha256'] = g['sha256']
            v, i3, c3, p3 = read3mf(SRC / f'ncu-{name}/appearance.3mf')
            P = place(v, g['placement'])
            off = (xyz.astype(float) - P).mean(0)
            if np.abs(off).max() > 1e-4: e['shift'] = [round(float(off[0]), 4), round(float(-off[2]), 4)]  # 這幾棟中心不是外框中心
        else:
            e['manual'] = '沒有 3MF 來源，頂點已是校園座標'
        e['mesh'] = write_bin(name + '.bin', xyz, idx, col)
        if g.get('passageMesh'):
            px, pi, pc, pp = decode(g['passageMesh'])
            e['passage'] = {**write_bin(name + '.passage.bin', px, pi, pc), 'palette': pp, 'manual': '通道版模型，來源不明，照原樣保留'}
        for k in ('binary', 'passageMesh', 'placement', 'sha256'): g.pop(k, None)
        g['model'] = name
        models.append(e)
    save_json(LIST, {'source': 'taiwan-buildings-3d/ncu-refined', 'models': models}, compact=False)
    save_json(DATA, D)
    print('搬出', len(models), '個模型；walk114.json', round(DATA.stat().st_size / 1e6, 1), 'MB')

def convert(e):
    v, idx, col, pal = read3mf(SRC / f"ncu-{e['model']}/appearance.3mf")
    if e.get('placement') and e['placement'][5] is None: e['placement'][5] = base_mm(v, idx, col, pal)
    xyz = place(v, e['placement'], e.get('shift', (0, 0)))
    if e.get('floor'):  # 一樓是穿堂：離模型底部 floor 公尺以下的頂點壓上去，變成架空，下面可以走
        xyz[:, 1] = np.maximum(xyz[:, 1], xyz[:, 1].min() + e['floor'])
    return xyz, idx, col, pal

def check(L):
    bad = 0
    for e in L['models']:
        if 'placement' not in e: continue
        xyz, idx, col, pal = convert(e)
        m = e['mesh']; raw = (OUT / m['file']).read_bytes()
        old = np.frombuffer(raw[:m['nv'] * 12], np.float32).reshape(-1, 3)
        oi = np.frombuffer(raw[m['nv'] * 12:m['nv'] * 12 + m['nt'] * 3 * (4 if m['big'] else 2)], np.uint32 if m['big'] else np.uint16).reshape(-1, 3)
        oc = np.frombuffer(raw[-m['nt']:], np.uint8)
        err = np.abs(old - xyz).max() if old.shape == xyz.shape else 1e9
        same = old.shape == xyz.shape and err < 1e-3 and (oi == idx).all() and (oc == col).all() and pal == e['palette']
        if not same: bad += 1; print('不一致', e['group'], 'err', err)
    print('檢查完成，不一致', bad)
    return bad

def sync(L):
    known = {e['model']: e for e in L['models']}
    changed = 0
    updated = set()
    for d in sorted(SRC.glob('ncu-*/appearance.3mf')):
        name = d.parent.name[4:]
        if name in L.get('removed', []): continue  # 從遊戲刪掉的建築，不要再自動加回來
        e = known.get(name)
        if e is None:
            info = json.loads((d.parent / 'info.json').read_text(encoding='utf8')) if (d.parent / 'info.json').exists() else {}
            if not all(info.get(k) is not None for k in ('center_m', 'angle_deg', 'ground_m', 'scale_mm_per_m')):
                print('略過（info.json 沒有位置資料，請在 data/models.json 手動加 placement）:', name); continue
            e = {'group': info.get('name', name), 'model': name, 'palette': [], 'hide': list(HIDE),
                 'placement': [*info['center_m'], info['ground_m'], info['angle_deg'], 1 / info['scale_mm_per_m'], None], 'sha256': ''}
            L['models'].append(e); known[name] = e
            print('新模型（遊戲裡沒有碰撞範圍，走得穿過去）:', name)
        if 'placement' not in e: continue
        h = sha(d)
        if h == e.get('sha256') and e['mesh'].get('floor') == e.get('floor'): continue
        xyz, idx, col, pal = convert(e)
        e['mesh'] = write_bin(name + '.bin', xyz, idx, col); e['palette'] = pal; e['sha256'] = h
        if e.get('floor'): e['mesh']['floor'] = e['floor']
        updated.add(name)
        changed += 1; print('更新', name)
    # 通道版：ncu-<模型>/passage.3mf（挖開一樓的版本），用同一組 placement 換算
    for e in L['models']:
        p = SRC / f"ncu-{e['model']}/passage.3mf"
        if 'placement' in e and p.exists() and sha(p) != e.get('passage', {}).get('sha256'):
            v, idx, col, pal = read3mf(p)
            e['passage'] = {**write_bin(e['model'] + '.passage.bin', place(v, e['placement'], e.get('shift', (0, 0))), idx, col), 'palette': pal, 'sha256': sha(p)}
            updated.add(e['model'])
            changed += 1; print('更新通道版', e['model'])
    save_json(LIST, L, compact=False)
    print('同步完成，更新', changed, '個')
    # The binary update is already saved. Keep --check a pure model comparison.
    if updated:
        check_surroundings(sorted(updated))


def check_surroundings(keys):
    print('開始檢查建築周邊，仍須到漫遊版核對實景與行走動線。', flush=True)
    try:
        result = subprocess.run(['node', 'tools/check_surroundings.cjs', *keys], cwd=ROOT)
    except OSError as error:
        print('周邊檢查未執行，請確認 Node.js 安裝狀態。', error, file=sys.stderr)
        return
    if result.returncode:
        print('周邊尚未確認，請處理上述項目後重新執行 node tools/check_surroundings.cjs',
              *keys, file=sys.stderr)


if __name__ == '__main__':
    os.chdir(ROOT)
    if '--migrate' in sys.argv: migrate()
    else:
        assert SRC.exists(), f'找不到模型來源 {SRC}'
        L = json.loads(LIST.read_text(encoding='utf8'))
        sys.exit(1 if check(L) else 0) if '--check' in sys.argv else sync(L)
