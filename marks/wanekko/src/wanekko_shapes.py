"""local-65「輪ねこ（Wanekko）」の 2D の形（自作）。

輪（丸い環）の中に猫の横顔を置く独自の印。案は 3 つ:
  sit  … 右を向いて座る猫。尾は前に巻く。
  peek … 左を向いた猫の頭と首。首は輪の下の縁に溶ける。目は細い切り込み。
  nap  … 輪の中で丸まって眠る猫。尾は体の下を回る（細い溝で体と分ける）。

形は距離の場（signed distance field。負が内）を、円・楕円・棒（capsule）・三角を
滑らかに足し引きして作る。座標は輪の外の半径を 1 とする 2D（x 右・y 上）。
外の素材・画像・SVG は使っていない。全て下の数で決めた自作の形。
Blender の外（素の python3）でも、Blender の中でも同じ物を使う。
"""
import math

RING_OUTER = 1.0
RING_INNER = 0.84


# ---- 基の形（距離。負が内） -------------------------------------------------
def circle(p, c, r):
    return math.hypot(p[0] - c[0], p[1] - c[1]) - r


def ellipse(p, c, rx, ry, angle=0.0):
    # 近い値でよい（滑らかな足し算の材料）。軸で割って円の距離に寄せる。
    x, y = p[0] - c[0], p[1] - c[1]
    ca, sa = math.cos(-angle), math.sin(-angle)
    x, y = x * ca - y * sa, x * sa + y * ca
    k = math.hypot(x / rx, y / ry)
    return (k - 1.0) * min(rx, ry)


def capsule(p, a, b, r):
    pax, pay = p[0] - a[0], p[1] - a[1]
    bax, bay = b[0] - a[0], b[1] - a[1]
    h = max(0.0, min(1.0, (pax * bax + pay * bay) / (bax * bax + bay * bay)))
    return math.hypot(pax - bax * h, pay - bay * h) - r


def smooth(pts, per=8):
    """点を Catmull-Rom で滑らかに通す線にする（尾の角を取る）。"""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * p1[a] + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    out.append(pts[-1])
    return out


def chain(p, pts, r):
    return min(capsule(p, pts[i], pts[i + 1], r) for i in range(len(pts) - 1))


def triangle(p, a, b, c, round_=0.0):
    # 三角の正確な距離（Inigo Quilez の式の考えで自分で書いた物）
    def seg(p, a, b):
        pax, pay = p[0] - a[0], p[1] - a[1]
        bax, bay = b[0] - a[0], b[1] - a[1]
        h = max(0.0, min(1.0, (pax * bax + pay * bay) / (bax * bax + bay * bay)))
        return math.hypot(pax - bax * h, pay - bay * h)

    d = min(seg(p, a, b), seg(p, b, c), seg(p, c, a))

    def side(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

    s1, s2, s3 = side(p, a, b), side(p, b, c), side(p, c, a)
    inside = (s1 >= 0 and s2 >= 0 and s3 >= 0) or (s1 <= 0 and s2 <= 0 and s3 <= 0)
    return (-d if inside else d) - round_


def smin(a, b, k):
    if k <= 0:
        return min(a, b)
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * 0.25


def union(ds, k):
    d = ds[0]
    for x in ds[1:]:
        d = smin(d, x, k)
    return d


def cut(d, by):
    return max(d, -by)


def keep(d, by):
    return max(d, by)


# ---- 案ごとの猫 --------------------------------------------------------------
def cat_sit(p):
    body = union([
        ellipse(p, (-0.10, -0.26), 0.30, 0.38, math.radians(-12)),
        circle(p, (-0.20, -0.42), 0.26),            # 腰
        circle(p, (0.10, -0.12), 0.19),             # 胸
        capsule(p, (0.08, -0.02), (0.18, 0.20), 0.12),  # 首
    ], 0.12)
    head = union([
        circle(p, (0.22, 0.30), 0.19),
        circle(p, (0.38, 0.25), 0.085),             # 鼻先
        triangle(p, (0.08, 0.38), (0.10, 0.62), (0.24, 0.45), 0.02),   # 奥の耳
        triangle(p, (0.22, 0.46), (0.34, 0.64), (0.37, 0.38), 0.02),   # 手前の耳
    ], 0.05)
    leg = capsule(p, (0.15, -0.18), (0.19, -0.60), 0.065)
    d = union([body, head], 0.06)
    d = smin(d, leg, 0.04)
    d = keep(d, -(p[1] + 0.66))                     # 下を平らに
    tail_pts = smooth([(-0.40, -0.56), (-0.20, -0.66), (0.12, -0.66), (0.36, -0.58), (0.46, -0.44), (0.44, -0.34)])
    tail = chain(p, tail_pts, 0.055)
    groove = chain(p, tail_pts, 0.085)              # 尾の回りに細い隙間を空けて体と分ける
    d = cut(d, groove)
    d = min(d, tail)
    return d


def cat_peek(p):
    head = union([
        circle(p, (0.08, 0.08), 0.38),
        ellipse(p, (-0.22, -0.02), 0.16, 0.15),                      # 頬と口
        circle(p, (-0.31, 0.03), 0.07),                              # 鼻先（短い）
        triangle(p, (-0.10, 0.34), (-0.06, 0.66), (0.14, 0.42), 0.03),   # 手前の耳
        triangle(p, (0.16, 0.42), (0.36, 0.62), (0.38, 0.28), 0.03),     # 奥の耳
    ], 0.10)
    neck = union([
        capsule(p, (0.14, -0.10), (0.22, -0.90), 0.28),
        circle(p, (-0.08, -0.72), 0.20),            # 胸の前
    ], 0.15)
    d = union([head, neck], 0.10)
    eye = ellipse(p, (-0.08, 0.12), 0.065, 0.024, math.radians(6))   # 細い目
    d = cut(d, eye)
    d = keep(d, circle(p, (0, 0), RING_INNER + 0.04))   # 首を輪の縁に溶かす
    return d


def cat_nap(p):
    body = union([
        ellipse(p, (-0.06, -0.18), 0.56, 0.36),
        circle(p, (-0.38, -0.12), 0.28),            # 背と腰
    ], 0.15)
    head = union([
        circle(p, (0.42, -0.10), 0.23),
        circle(p, (0.60, -0.18), 0.09),             # 鼻先
        triangle(p, (0.30, 0.06), (0.36, 0.34), (0.48, 0.10), 0.02),
        triangle(p, (0.50, 0.08), (0.68, 0.26), (0.66, -0.02), 0.02),
    ], 0.05)
    head_rim = union([circle(p, (0.42, -0.10), 0.265), circle(p, (0.60, -0.18), 0.13)], 0.05)
    d = cut(body, head_rim)                         # 頭の回りに細い隙間
    d = min(d, head)
    # 閉じた目（細い弧の溝）
    eye = chain(p, smooth([(0.44, -0.07), (0.50, -0.11), (0.56, -0.08)], 4), 0.016)
    d = cut(d, eye)
    tail_pts = smooth([(-0.62, -0.26), (-0.46, -0.50), (-0.10, -0.58), (0.22, -0.52), (0.34, -0.38)])
    tail = chain(p, tail_pts, 0.07)
    groove = chain(p, tail_pts, 0.10)
    d = cut(d, groove)
    d = min(d, tail)
    return d


CATS = {"sit": cat_sit, "peek": cat_peek, "nap": cat_nap}

# 色（sRGB の 0..1）。名は輪ねこの案ごと。
PALETTES = {
    "sit": {"cat": (0.85, 0.42, 0.18), "ring": (0.93, 0.88, 0.76)},   # 柿色の猫・生成りの輪
    "peek": {"cat": (0.30, 0.40, 0.56), "ring": (0.92, 0.73, 0.26)},  # 灰青の猫・からしの輪
    "nap": {"cat": (0.20, 0.20, 0.23), "ring": (0.56, 0.71, 0.50)},   # 墨の猫・若草の輪
}


def ring(p):
    r = math.hypot(p[0], p[1])
    return max(r - RING_OUTER, RING_INNER - r)


# ---- 輪郭を取る（marching squares） ----------------------------------------
def contours(f, n=320, lo=-1.05, hi=1.05):
    """f の 0 の線を、閉じた多角形の list で返す（各々 [(x, y), …]）。"""
    step = (hi - lo) / n
    xs = [lo + i * step for i in range(n + 1)]
    g = [[f((x, lo + j * step)) for x in xs] for j in range(n + 1)]
    segs = {}

    def interp(i0, j0, i1, j1):
        a, b = g[j0][i0], g[j1][i1]
        t = a / (a - b)
        return (round(lo + (i0 + (i1 - i0) * t) * step, 6), round(lo + (j0 + (j1 - j0) * t) * step, 6))

    edges = []
    for j in range(n):
        for i in range(n):
            v = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]]
            corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            pts = []
            for e in range(4):
                a, b = e, (e + 1) % 4
                if (v[a] < 0) != (v[b] < 0):
                    pts.append(interp(*corners[a], *corners[b]))
            if len(pts) == 2:
                edges.append((pts[0], pts[1]))
            elif len(pts) == 4:   # 鞍の形: 中の値で分ける
                c = sum(v) / 4
                if (c < 0) == (v[0] < 0):
                    edges += [(pts[0], pts[3]), (pts[1], pts[2])]
                else:
                    edges += [(pts[0], pts[1]), (pts[2], pts[3])]
    for a, b in edges:
        segs.setdefault(a, []).append(b)
        segs.setdefault(b, []).append(a)
    loops, seen = [], set()
    for start in list(segs):
        if start in seen:
            continue
        loop, prev, cur = [start], None, start
        seen.add(start)
        while True:
            nxt = [q for q in segs[cur] if q != prev and q not in seen]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            seen.add(cur)
            loop.append(cur)
        if len(loop) >= 8:
            loops.append(simplify(loop, 0.0015))
    return loops


def simplify(loop, eps):
    """近すぎる点を落とす（形は変えない程度）。"""
    out = [loop[0]]
    for q in loop[1:]:
        if math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > eps * 4:
            out.append(q)
    return out
