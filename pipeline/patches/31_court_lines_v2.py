"""把球場塗裝投影到 01 地面三角網。需 Shapely >= 2.1。"""
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from shapely import STRtree, constrained_delaunay_triangles, union_all
from shapely.affinity import affine_transform, scale
from shapely.geometry import LineString, Point, Polygon, box

DATA = Path('data/walk114.json')
NAME = '29 運動場球場線'
WHITE = 'faf9ef'
LIFT = .012  # 同一層畫底色與白線，略高於地表以留深度緩衝


def disk(x, y, r):
    # 每四分之一圈至少 24 段，弦與圓弧的最大偏差約 1 mm。
    return Point(x, y).buffer(r, quad_segs=max(24, math.ceil(18 * math.sqrt(r))))


def ring(x, r, width=.05):
    return disk(x, 0, r) - disk(x, 0, r - width)


def both(end):
    return end.union(scale(end, xfact=-1, origin=(0, 0)))


def border(area, width=.05):
    return area - area.buffer(-width, join_style='mitre')


def tennis():
    area = box(-11.885, -5.485, 11.885, 5.485)
    # 單打邊線、發球區與底線中心標記。球網位置不塗線。
    paint = union_all([border(area), border(box(-11.885, -4.115, 11.885, 4.115)),
                       both(box(6.35, -4.115, 6.4, 4.115)), box(-6.4, -.025, 6.4, .025),
                       both(box(11.735, -.025, 11.885, .025))])
    return {WHITE: paint, '447ca1': area - paint}


def volleyball():
    area = box(-9, -4.5, 9, 4.5)
    paint = union_all([border(area), box(-.025, -4.5, .025, 4.5),
                       both(box(2.95, -4.5, 3, 4.5))])
    return {WHITE: paint, 'd79060': area - paint}


def basketball():
    # FIBA 28 × 15 量到界線內緣。先畫右半場，再對稱到左側。
    area = box(-14.05, -7.55, 14.05, 7.55)
    key = box(8.2, -2.45, 14.05, 2.45)
    hoop = 14 - 1.575
    # 圓盤接上底角直線後取內框，交點由布林運算決定。
    three = (disk(hoop, 0, 6.75) | box(hoop, -6.6, 14.05, 6.6)) & box(0, -6.6, 14.05, 6.6)
    charge = (ring(hoop, 1.3) & box(0, -2, hoop, 2))
    for y in (-1.275, 1.275):
        charge |= box(hoop, y - .025, hoop + .375, y + .025)
    end = union_all([border(key), border(three), charge,
                     ring(8.225, 1.8) & box(0, -2, 8.225, 2)])
    paint = union_all([border(area), box(-.025, -7.65, .025, 7.65), ring(0, 1.8), both(end)])
    return {WHITE: paint, '436c88': both(key) - paint}


def soccer():
    area = box(-52.5, -34, 52.5, 34)
    penalty = box(36, -20.16, 52.5, 20.16)
    end = [border(penalty, .12), border(box(47, -9.16, 52.5, 9.16), .12),
           ring(41.5, 9.15, .12) - penalty, disk(41.5, 0, .11)]
    for y in (-34, 34):
        end.append((disk(52.5, y, 1) - disk(52.5, y, .88)) & area)
    return {WHITE: union_all([border(area, .12), box(-.06, -34, .06, 34),
                              ring(0, 9.15, .12), disk(0, 0, .11), both(union_all(end))])}


def skating(length, width):
    axis = LineString([(-(length - width) / 2, 0), ((length - width) / 2, 0)])
    # 沿場地長軸做等距外擴，直段與半圓相切。
    return {WHITE: union_all([border(axis.buffer(width / 2 - inset, quad_segs=56), .05)
                              for inset in (1, 4.5)])}


def layout(site, draw, rows=1, cols=1, across=False):
    rect = site.minimum_rotated_rectangle
    a, b, c = list(rect.exterior.coords)[:3]
    if (math.dist(a, b) < math.dist(b, c)) != across:
        a, b, c = c, b, a
    length, width = math.dist(a, b), math.dist(b, c)
    u, v = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    layers = skating(length, width) if draw is skating else draw()
    for i in range(rows):
        for j in range(cols):
            s = length * ((i + .5) / rows - .5)
            t = width * ((j + .5) / cols - .5)
            x = rect.centroid.x + s * u - t * v
            y = rect.centroid.y + s * v + t * u
            for color, shape in layers.items():
                geom = affine_transform(shape, [u, -v, v, u, x, y])
                if not site.covers(geom):
                    raise ValueError(f'{draw.__name__} 超出場地 {geom.difference(site).area} m²')
                yield color, geom


def project(layers, ground):
    # 與 game/core.js 一樣由第一點展開三角扇，再分片裁切、內插高度。
    triangles = [(f[1], p, q) for f in ground for p, q in zip(f[2:], f[3:])]
    surfaces = [Polygon([p[:2] for p in tri]) for tri in triangles]
    tree = STRtree(surfaces)
    for color, geom in layers:
        covered = 0
        for i in sorted(tree.query(geom, predicate='intersects')):
            part = geom & surfaces[i]
            if part.area == 0:
                continue
            (x, y, z), (a, b, c), (d, e, f) = triangles[i]
            det = (a-x)*(e-y) - (b-y)*(d-x)
            dx = ((c-z)*(e-y) - (f-z)*(b-y)) / det
            dy = ((a-x)*(f-z) - (d-x)*(c-z)) / det
            for tri in constrained_delaunay_triangles(part).geoms:
                covered += tri.area
                points = [[round(u, 5), round(v, 5), round(z + dx*(u-x) + dy*(v-y) + LIFT, 5)]
                          for u, v in list(tri.exterior.coords)[:3]]
                p, q, r = points
                cross = (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
                if cross:
                    yield [color, *(points if cross > 0 else reversed(points))]
        if abs(covered - geom.area) > .0001:
            raise ValueError(f'{color} 地面覆蓋面積誤差 {covered - geom.area} m²')


def main():
    data = json.loads(DATA.read_text(encoding='utf8'))
    groups = data['groups']
    idx = next(i for i, g in enumerate(groups) if g['n'] == NAME)
    groups.pop(idx)
    ground = [f for g in groups if g['n'].startswith('01 ') for f in g['f'] if len(f) >= 4]
    osm = ET.parse('pipeline/osm_map.xml')
    nodes = {n.get('id'): ((float(n.get('lon')) - 121.192) * 100940,
                           (float(n.get('lat')) - 24.968) * 110574) for n in osm.iter('node')}
    ways = {w.get('id'): w for w in osm.iter('way')}
    # 依各區可容納的完整場數排成等距格。窄排球區需橫排三座。
    plans = {'202690901': (tennis, 2, 2), '202691084': (tennis, 1, 3),
             '202805077': (volleyball, 2, 1), '202811159': (volleyball, 1, 3, True),
             '202811158': (basketball, 2, 1), '202811160': (basketball, 1, 2),
             '202811161': (basketball, 2, 1), '268851918': (skating,)}
    layers = []
    for wid, plan in plans.items():
        site = Polygon([nodes[n.get('ref')] for n in ways[wid].findall('nd')])
        layers.extend(layout(site, *plan))
    out = list(project(layers, [f for f in ground if f[0] == '639c92']))

    track = union_all([Polygon([p[:2] for p in f[1:]]).buffer(.05)
                       for g in groups for f in g['f'] if f[0] == '5483a4' and len(f) >= 4])
    track = max(getattr(track, 'geoms', [track]), key=lambda p: p.area)
    grass = max(map(Polygon, track.interiors), key=lambda p: p.area)
    out.extend(project(layout(grass, soccer), [f for f in ground if f[0] == '97b87a']))
    groups.insert(idx, {'n': NAME, 'b': [], 's': [], 'f': out})
    tmp = DATA.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    tmp.replace(DATA)
    print('court faces', len(out))


if __name__ == '__main__':
    main()
