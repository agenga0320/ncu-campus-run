"""三座 YouBike 2.0 示意站。單位為公尺，座標為東、北、高。"""
import json
import math
from pathlib import Path

DATA = Path('data/walk114.json')
campus = json.loads(DATA.read_text(encoding='utf8'))
dem = campus['dem']
group = {'n': '27 YouBike 站', 'b': [], 's': [], 'f': []}
YELLOW, WHITE, BLACK = 'ffbd09', 'faf8ee', '242c34'
ORANGE, METAL, GREEN = 'f26918', '87949c', '83bb26'


def ground(x, y):
    """和 core.js terrainHeight 一樣，沿 DEM 的三角形內插。"""
    u = (x - dem['x0']) / dem['step']
    v = (y - dem['y0']) / dem['step']
    i = min(max(math.floor(u), 0), dem['nx'] - 2)
    j = min(max(math.floor(v), 0), dem['ny'] - 2)
    u, v = u - i, v - j

    def h(a, b):
        return dem['h'][(j + b) * dem['nx'] + i + a]

    if u + v <= 1:
        return h(0, 0) * (1-u-v) + h(1, 0) * u + h(0, 1) * v
    return h(1, 1) * (u+v-1) + h(0, 1) * (1-u) + h(1, 0) * (1-v)


def rounded(*values):
    return [round(v, 4) for v in values]


def box(color, x, y, z, width, depth, height):
    group['b'].append([color, *rounded(x, y, z, width, depth, height), 0])


def bicycle(x, y, direction):
    # 車身局部 u 指向前輪。以兩輪接地點連線為基準，讓車架順坡。
    rear = ground(x - direction*.52, y)
    front = ground(x + direction*.52, y)

    def point(u, z, offset=0):
        return rounded(x + direction*u, y + offset, rear + (front-rear)*(u+.52)/1.04 + z)

    def part(color, u, z, w, d, h):
        box(color, *point(u, z), w, d, h)

    def tube(color, a, b, width):
        # 在車身側面畫有厚度的斜桿。
        du, dz = b[0]-a[0], b[1]-a[1]
        k = width / (2 * math.hypot(du, dz))
        corners = [(u-s*dz*k, z+s*du*k) for s in (-1, 1)
                   for u, z in ((a, b) if s == -1 else (b, a))]
        sides = [[point(u, z, t) for u, z in corners] for t in (-width/2, width/2)]
        for side in sides:
            group['f'].append([color, *side])
        for i in range(4):
            group['f'].append([color, sides[0][i-1], sides[0][i], sides[1][i], sides[1][i-1]])

    for hub in (-.52, .52):
        # 中空輪胎，兩側及胎面各用一圈四邊形。
        def rim(i, radius, side):
            angle = i * math.tau / 12
            return point(hub + radius*math.cos(angle), .32 + radius*math.sin(angle), side)

        for i in range(12):
            for a, b in [((.28, -.023), (.32, -.023)), ((.32, -.023), (.32, .023)),
                         ((.32, .023), (.28, .023))]:
                group['f'].append([BLACK, rim(i, *a), rim(i+1, *a), rim(i+1, *b), rim(i, *b)])
        part(METAL, hub, .32, .56, .012, .012)
        part(METAL, hub, .32, .012, .012, .56)

    tube(ORANGE, (-.52, .32), (-.08, .30), .08)
    tube(YELLOW, (-.52, .32), (-.18, .70), .05)
    tube(WHITE, (-.08, .30), (-.21, .88), .065)
    tube(YELLOW, (-.08, .34), (.23, .43), .085)
    tube(YELLOW, (.21, .41), (.40, .78), .085)
    tube(WHITE, (.52, .32), (.34, 1.05), .055)
    group['s'].append([BLACK, *point(-.22, .91), .15, .095, .047])
    part(BLACK, .34, 1.05, .04, .56, .04)
    part(BLACK, .33, 1.09, .13, .15, .06)
    part(WHITE, .59, .82, .32, .39, .19)
    part(ORANGE, .59, .92, .34, .41, .035)
    part(YELLOW, -.52, .67, .45, .13, .05)
    part('da3125', -.76, .65, .04, .09, .065)


def kiosk(x, y, face):
    z = ground(x, y)
    box(BLACK, x, y, z+.06, .58, .78, .22)
    box(WHITE, x, y, z+1.05, .34, .64, 1.90)
    box(YELLOW, x, y, z+.47, .36, .66, .68)
    box(BLACK, x+face*.18, y, z+1.34, .05, .52, .58)
    box('57b6cb', x+face*.21, y, z+1.38, .02, .43, .36)
    box(GREEN, x+face*.21, y, z+1.13, .02, .17, .04)
    box(ORANGE, x, y, z+2.16, .42, 1.38, .46)
    # 朝步道的白色 YouBike 字樣，每個連續筆畫共用一個方塊。
    letters = ['101101010010010', '000111101101111', '000101101101111',
               '110101110101110', '010000010010010', '100101110101101', '000111111100111']
    for col, glyph in enumerate(letters):
        for row in range(5):
            bits = glyph[row*3:row*3+3]
            for start in range(3):
                if bits[start] == '0' or (start and bits[start-1] == '1'):
                    continue
                length = (bits[start:]+'0').index('0')
                dy = (col*4 + start + length/2 - 13.5)*.046
                box(WHITE, x+face*.215, y+face*dy, z+2.16+(2-row)*.063, .02, length*.046, .063)


def station(x, y, face, count):
    # 南北向單排，柱在前輪旁，車尾朝道路。空柱讓租借區有間隔。
    start = y - (count-1)*.78/2
    kiosk(x, start-1.08, face)
    for i in range(count):
        cy = start + i*.78
        px, py = x-face*.53, cy+.29
        z = ground(px, py)
        box(METAL, px, py, z+.045, .34, .21, .15)
        box(WHITE, px, py, z+.44, .19, .13, .76)
        box(YELLOW, px, py, z+.82, .25, .16, .21)
        box(BLACK, px, py, z+.94, .26, .17, .04)
        box(GREEN, px+face*.13, py, z+.85, .02, .09, .04)
        if i % 5 not in (1, 4):
            bicycle(x, cy, -face)
    # 碰撞：整排車柱＋單車＋服務機的外框，人繞著走
    y0, y1, x0, x1 = start-1.5, start+(count-1)*.78+.6, x-1.0, x+1.0
    ring = [[round(a, 2), round(b, 2)] for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    campus['collision'] = [q for q in campus['collision'] if q['p'] != ring] + [{'p': ring, 'holes': []}]
    campus['youbike'].append([round(v, 2) for v in (x0, y0, x1, y1)])  # 借還車範圍（遊戲裡離外框 2.5 m 內算進站）


campus['youbike'] = []
# 2026-12-15 站點，柱數按場景縮減，非即時車況。
station(269.5, 14.4, 1, 18)   # 500304001 總圖書館，62 柱
station(-105, -97.3, -1, 17)  # 500304032 中央大學依仁堂，61 柱
# 500305053 運動中心，35 柱。原點 (-164.5,194.6) 在建物內，改放步道東側。
station(-157, 194.6, -1, 12)

campus['groups'] = [g for g in campus['groups'] if g['n'] != group['n']] + [group]
tmp = DATA.with_suffix('.tmp')
tmp.write_text(json.dumps(campus, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
tmp.replace(DATA)
print(group['n'], {key: len(group[key]) for key in 'bsf'})
