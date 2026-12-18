"""舱外演示插画。局部坐标以躯干、对接口或地心为原点，右正下正，112.5 格为一个场景单位。"""

import math

import manimgx as m
import numpy as np

from components.drawing import p, polyline
from styles.art import material_fill

U = 8 / 900
G = m.VGroup


def _P(x, y):
    return p(x * U, -y * U)


def _at(x, y):
    return _P(x - 800, y - 450)


def _paint(o, c, edge=None, w=1, alpha=1, dir=(0.45, 1)):
    if c:
        material_fill(o, c, opacity=alpha, direction=(dir[0], -dir[1], 0))
    o.set_stroke(edge or "#000000", width=w * 100 * U if edge else 0, opacity=alpha)
    return o


def _egg(x, y, a, b, c, edge=None, w=1, alpha=1, dir=(0.45, 1)):
    return _paint(m.Ellipse(width=a * 2 * U, height=b * 2 * U), c, edge, w, alpha, dir).shift(_P(x, y))


def _box(x, y, a, b, r, c, edge=None, w=1, alpha=1, dir=(0.45, 1)):
    kw = {"width": a * U, "height": b * U}
    o = m.RoundedRectangle(corner_radius=r * U, **kw) if r else m.Rectangle(**kw)
    return _paint(o, c, edge, w, alpha, dir).shift(_P(x, y))


def _pen(pts, c, w=1, op=1):
    return polyline([(x * U, -y * U) for x, y in pts], c, w * 100 * U).set_stroke(opacity=op)


def _curve(c, pts, edge=None, w=1, alpha=1, dir=(0.45, 1)):
    v = m.VMobject()
    v.start_new_path(_P(*pts[0]))
    for s in pts[1:]:
        if len(s) == 2:
            v.add_line_to(_P(*s))
        else:
            v.add_cubic_bezier_curve_to(_P(*s[:2]), _P(*s[2:4]), _P(*s[4:]))
    if c:
        v.close_path()
    return _paint(v, c, edge, w, alpha, dir)


def _arc(x, y, r, t0, t1, c, w=1, op=1):
    return _pen([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(t0, t1, 80)], c, w, op)


def _rgba(h):
    return np.array(list(bytes.fromhex(h[1:])), dtype="f")


def _clamp(a):
    return np.clip(a, 0, 1)


def _blend(a, b, t):
    return a + (b - a) * t[..., None]


def _bitmap(rgb, x, y, w, opacity=None):
    pix = np.empty((*rgb.shape[:2], 4), np.uint8)
    pix[:, :, :3] = np.clip(rgb + 0.5, 0, 255)
    pix[:, :, 3] = 255 if opacity is None else _clamp(opacity) * 255
    obj = m.ImageMobject(pix)
    obj.width = w * U
    return obj.move_to(_at(x, y))


continents = [
    [
        (22, 88),
        (190, 88),
        (190, 67),
        (181, 65),
        (179, 62),
        (167, 60),
        (163, 57),
        (162, 54),
        (156, 51),
        (156, 56),
        (160, 60),
        (150, 60),
        (142, 58),
        (138, 54),
        (141, 51),
        (140, 47),
        (135, 43),
        (130, 42),
        (129, 39),
        (130, 36),
        (128, 34),
        (126, 34),
        (125, 38),
        (123, 40),
        (121, 39),
        (120, 41),
        (118, 39),
        (119, 37),
        (122, 37),
        (120, 35),
        (121, 32),
        (122, 30),
        (119, 25),
        (116, 23),
        (111, 21),
        (110, 20),
        (108, 22),
        (106, 20),
        (109, 16),
        (109, 12),
        (106, 9),
        (104, 11),
        (102, 12),
        (100, 14),
        (99, 10),
        (104, 2),
        (103, 1),
        (101, 3),
        (98, 8),
        (98, 15),
        (95, 16),
        (92, 21),
        (89, 22),
        (84, 17),
        (81, 15),
        (78, 8),
        (76, 9),
        (72, 19),
        (68, 23),
        (64, 25),
        (57, 25),
        (56, 28),
        (51, 27),
        (52, 23),
        (57, 23),
        (54, 17),
        (44, 12),
        (36, 30),
        (22, 37),
    ],
    [
        (113, -22),
        (115, -20),
        (121, -18),
        (125, -14),
        (129, -15),
        (130, -12),
        (137, -12),
        (136, -16),
        (141, -17),
        (142, -11),
        (145, -16),
        (149, -20),
        (154, -27),
        (151, -34),
        (146, -39),
        (140, -37),
        (136, -34),
        (132, -32),
        (125, -33),
        (119, -35),
        (115, -34),
        (114, -27),
    ],
    [(95, 6), (99, 5), (106, -4), (105, -6), (101, -3)],
    [(105, -6), (112, -7), (115, -8), (110, -8), (106, -8)],
    [(109, 1), (117, 7), (119, 4), (117, -3), (114, -4), (110, -3)],
    [(119, -5), (120, 1), (125, 2), (121, 0), (123, -4), (121, -3)],
    [(132, -1), (138, -2), (144, -3), (151, -6), (151, -9), (145, -7), (141, -9), (137, -5), (133, -4)],
    [(120, 18), (122, 18), (123, 13), (121, 14), (120, 16)],
    [(123, 10), (125, 11), (126, 6), (123, 8)],
    [(121, 25), (122, 25), (121, 22), (120, 23)],
    [(110, 20), (111, 19), (109, 18), (108, 19)],
    [
        (130, 34),
        (135, 35),
        (139, 38),
        (140, 41),
        (142, 40),
        (141, 35),
        (136, 34),
        (133, 34),
        (131, 31),
        (129, 32),
    ],
    [(140, 42), (141, 45), (145, 44), (144, 42), (142, 43)],
    [(142, 54), (144, 50), (143, 46), (142, 48)],
    [(166, -46), (174, -40), (173, -43), (169, -46)],
    [(174, -41), (175, -35), (178, -38)],
    [(145, -40), (149, -41), (147, -44), (145, -43)],
    [(79, 10), (82, 8), (81, 6), (80, 6)],
]


def _coast(lon, lat):
    result = np.zeros_like(lon, dtype=bool)
    for pts in continents:
        a, b = zip(*pts)
        region = (lon >= min(a)) & (lon <= max(a)) & (lat >= min(b)) & (lat <= max(b))
        u, v = (lon[region], lat[region])
        mask = np.zeros_like(u, dtype=bool)
        for (x, y), (xx, yy) in zip(pts, pts[1:] + pts[:1]):
            if yy != y:
                mask ^= ((y > v) != (yy > v)) & (u < (xx - x) * (v - y) / (yy - y) + x)
        result[region] |= mask
    return result.astype("f")


def relief_earth(n=1024):
    """返回东亚与西太平洋的正射投影、浅色经纬网及海岸浮雕。经纬度边界为手绘近似。"""
    t = (np.arange(n, dtype="f") + 0.5) / n * 2.24 - 1.12
    x, y = np.meshgrid(t, t)
    r = np.hypot(x, y)
    z = np.sqrt(_clamp(1 - r * r))
    c = math.cos(math.radians(19))
    s = math.sin(math.radians(19))
    lat = np.rad2deg(np.arcsin(_clamp((s * z - c * y + 1) / 2) * 2 - 1))
    lon = 132 + np.rad2deg(np.arctan2(x, c * z + s * y))
    land = _coast(lon, lat)
    for axis in (0, 1):
        for i in range(4):
            land = (np.roll(land, 1, axis) + np.roll(land, -1, axis) + 2 * land) * 0.25
    land = _clamp((land - 0.5) * 1.45 + 0.5)
    light = _clamp(-0.53 * x - 0.61 * y + 0.62 * z)
    deep, shallow, low, high = ("#130e64", "#1988ff", "#087cab", "#64fce3")
    ocean = _blend(_rgba(deep), _rgba(shallow), light**1.45)
    soil = _blend(_rgba(low), _rgba(high), light)
    nx = np.zeros_like(x)
    ny = nx.copy()
    shadow = nx.copy()
    for k in range(1, 12):
        step = max(1, round(k * n / 1370))
        nx += (np.roll(land, step, 1) - np.roll(land, -step, 1)) / 11
        ny += (np.roll(land, step, 0) - np.roll(land, -step, 0)) / 11
        shadow += np.roll(land, (step * 2, step), (0, 1)) / 11
    ocean *= 1 - 0.69 * shadow[..., None]
    soil += (-nx * 32 - ny * 46)[..., None]
    rgb = _blend(ocean, soil, land)
    rgb += ((1 - z) ** 3 * (0.43 + 0.94 * light))[..., None] * _rgba("#73dbff")
    rgb += np.exp(-(((r - 0.994) / 0.005) ** 2))[..., None] * _rgba("#71caff")
    rgb = _blend(rgb, _rgba("#2186ff"), (r > 1).astype("f"))
    # Smooth the graticule at the limb, where projected meridians converge.
    for angle in (lon, lat):
        d = abs((angle + 10) % 20 - 10)
        grid = _clamp(1 - d * z * n / 92) * _clamp(z * 5)
        rgb += grid[..., None] * _rgba("#203436")
    alpha = _clamp((1 - r) * n / 2.24 + 0.5)
    alpha = np.maximum(alpha, 0.68 * np.exp(-np.maximum(0, r - 1) * 39) * _clamp((1.12 - r) * 50))
    return _bitmap(rgb, 800, 450, 309 * 2.24, alpha)


def cloud_bands(*, flat=False):
    """以地心为原点的六组云带，第四组为气旋。"""
    front = G()
    layers = [(0, "#fff9eb")] if flat else [(6, "#053697"), (0, ["#fffffb", "#f2fbff", "#92bdf9"])]
    for shape_id, (x, y, scale, ang) in enumerate(
        [
            (-119, -163, 1.05, 0.23),
            (59, -235, 0.65, 0.19),
            (-201, 51, 0.68, 0.31),
            (116, -2, 1.02, 0.29),
            (-55, 200, 0.71, 0.2),
            (146, 158, 0.74, 0.53),
        ]
    ):
        g = G()
        for k, col in layers:
            if shape_id == 3:
                shapes = [
                    [
                        (-110, 46),
                        (-55, 46, -57, -20, -6, -27),
                        (21, -34, 45, -18, 39, 2),
                        (37, -13, 13, -17, 0, -8),
                        (-26, 12, -30, 62, -110, 46),
                    ],
                    [
                        (-39, 18),
                        (-30, 36, 10, 46, 38, 10),
                        (58, -17, 54, -44, 102, -54),
                        (65, -31, 88, -11, 51, 21),
                        (26, 44, -32, 53, -39, 18),
                    ],
                    [(-65, -9), (-39, -66, 7, -28, 42, -55), (12, -21, -27, -55, -65, -9)],
                    [(-24, 54), (22, 61, 55, 30, 79, 21), (49, 52, 12, 73, -24, 54)],
                ]
            elif shape_id in (2, 5):
                shapes = [
                    [
                        (-96, 14),
                        (-49, 11, -40, -37, 12, -17),
                        (44, -6, 45, -16, 89, -25),
                        (53, 13, 26, 8, -9, 2),
                        (-47, -5, -48, 21, -96, 14),
                    ],
                    [(-72, 28), (-33, -1, 22, 25, 52, 12), (11, 48, -16, 6, -72, 28)],
                ]
            elif shape_id == 4:
                shapes = [[(-121, 31), (-52, -42, 41, 19, 114, -31), (58, 32, -16, -6, -121, 31)]]
            elif shape_id == 1:
                shapes = [[(-91, 17), (-5, -40, 37, 18, 92, -18), (50, 29, -48, -6, -91, 17)]]
            else:
                shapes = [
                    [
                        (-111, 12),
                        (-58, 7, -46, -23, 21, -16),
                        (58, -13, 80, -18, 106, -39),
                        (87, -3, 43, 1, 23, 0),
                        (35, 5, 50, 5, 68, 2),
                        (32, 26, -23, -1, -55, 16),
                        (-31, 6, -17, 22, 6, 20),
                        (-38, 37, -60, 13, -111, 12),
                    ],
                    [(-50, -15), (-29, -41, 11, -30, 33, -37), (14, -20, -18, -33, -50, -15)],
                ]
            for outline in shapes:
                g.add(_curve(col, outline, alpha=1 if flat else (0.32 if k else 0.97)).shift(_P(1, k)))
        front.add(g.scale(scale).rotate(ang).move_to(_P(x, y)))
    return front


def winged_lab():
    """空间站，原点为对接口中心，初始桁架水平。"""
    g = G()
    white = ["#b2cffa", "#ffffff", "#e1efff", "#8095cb", "#47558e"]
    ink = "#273575"
    g.add(_box(0, 0, 376, 17, 3, white), _box(0, 0, 358, 11, 1, ink))
    for i in range(-11, 11):
        g.add(_pen([(16 * i, -6), (16 * i + 8, 6), (16 * i + 16, -6)], "#dbe5ff", 2))
    for s in (-1, 1):
        g.add(_box(145 * s, 0, 8, 213, 2, "#ffc167"))
        for t in (-1, 1):
            for u in (124, 166):
                col = ["#778bff", "#4a4fe5", "#26259b"]
                g.add(_box(u * s, 62 * t, 37, 97, 3, col, "#a5ceff", 2))
                for i in range(-2, 3):
                    g.add(_pen([(u * s - 18, 62 * t + i * 16), (u * s + 18, 62 * t + i * 16)], ink, 2))
                g.add(_pen([(u * s, 62 * t - 49), (u * s, 62 * t + 49)], ink, 1.8))
        g.add(
            _box(0, s * 42, 17, 87, 4, white),
            _box(0, s * 49, 33, 49, 8, white, ink, 1.6),
            _box(0, s * 54, 33, 5, 1, "#ffaa47"),
            _box(s * 53, 0, 92, 32, 11, white, ink, 1.6),
        )
        for i in (33, 72, 86):
            g.add(_box(s * i, 0, 5, 31, 1, "#7382c3"))
        g.add(_box(s * 109, 0, 23, 15, 3, white))
    g.add(
        _egg(0, 0, 28, 28, white, ink, 1.5),
        _egg(0, 0, 19, 19, ink),
        _egg(0, 0, 13, 13, "#558af0"),
        _egg(-4, -5, 6, 5, "#97f9ff"),
    )
    for sign in (-1, 1):
        g.add(_pen([(0, sign * 74), (0, sign * 99)], "#e6fbff", 2), _egg(0, sign * 100, 3, 3, "#ffc057"))
    return g


def eva_suit(*, flat=False):
    """按背包、伸出臂、远腿、近腿、躯干、放松臂、头盔、面罩倒影返回各组。"""
    ink = "#16295e"
    trim = "#4e639c"
    shade = "#bcc7ed"
    ice = "#fff9eb" if flat else "#f5fdff"
    bright = "#ff6a27"
    if flat:
        shell, gold, gasket, bevel, edge = ice, bright, ink, shade, 0
    else:
        shell = [ice, "#ffffff", "#d9e2ff", "#92a9da", "#435a9f"]
        gold = ["#ffda71", "#ff802d", "#e94a16", "#9d351b"]
        gasket = ["#587193", "#243956", "#102048"]
        bevel = ["#fcfeff", "#9badcf", "#54699c"]
        edge = 1.4
    g = G()

    def section(x1, y1, x2, y2, d, band=False):
        a = math.atan2(y2 - y1, x2 - x1)
        L = math.hypot(x2 - x1, y2 - y1)
        f = G(_box(L * 0.5, 0, L + d * 0.75, d, d * 0.41, shell, ink, edge, dir=(0.03, 1)))
        if flat:
            f.add(
                _curve(
                    shade,
                    [
                        (-d * 0.34, d * 0.12),
                        (-d * 0.18, d * 0.37, L, d * 0.39, L + d * 0.32, d * 0.12),
                        (L + d * 0.25, d * 0.59, L, d * 0.5, L * 0.5, d * 0.5),
                        (0, d * 0.5, -d * 0.28, d * 0.52, -d * 0.34, d * 0.12),
                    ],
                )
            )
        else:
            for i in [0.21, 0.64]:
                q = L * i
                f.add(
                    _curve(
                        None,
                        [(q, -d * 0.48), (q + 9, -d * 0.25, q + 8, d * 0.28, q, d * 0.48)],
                        trim,
                        2.2,
                        0.64,
                    )
                )
                f.add(
                    _curve(
                        None,
                        [(q + 3, -d * 0.43), (q + 12, -d * 0.23, q + 11, d * 0.2, q + 3, d * 0.44)],
                        ice,
                        2.1,
                        0.64,
                    )
                )
        if band:
            q = 0.42 * L
            f.add(_box(q, 0, 20, d + 1, 3, gold, dir=(0, 1)))
            if not flat:
                f.add(_box(q + 14, 0, 4, d, 1, ink))
        return f.rotate(-a, about_point=m.ORIGIN).shift(_P(x1, y1))

    def boot(x, y, tilt):
        f = G(
            _curve(
                shell,
                [
                    (32, -30),
                    (-29, -30),
                    (-31, -1),
                    (-45, 7, -86, -1, -88, 31),
                    (-91, 53, -63, 52, 29, 52),
                    (46, 44, 43, 6, 32, -30),
                ],
                ink,
                edge,
            ),
            _box(-22, 45, 133, 26, 12, gasket),
            _box(-24, 38, 128, 6, 3, trim),
            _box(1, -23, 77, 19, 7, bevel),
            _box(0, -28, 75, 7, 3, gold),
        )
        for j in range(8):
            f.add(_pen([(-75 + j * 15, 46), (-69 + j * 15, 55)], shade, 3))
        if not flat:
            for j in range(3):
                f.add(_box(-23, 3 + j * 7, 36, 4, 2, trim))
        return f.rotate(tilt, about_point=m.ORIGIN).shift(_P(x, y))

    def glove(x, y, tilt):
        f = G()
        for i in range(4):
            d = (i - 1.5) * 10
            f.add(
                _box(d, -43 + [5, 0, 2, 8][i], 12, 42, 6, shell, trim, 1.1).rotate(
                    (1.6 - i) * 0.105, about_point=_P(d, -25)
                )
            )
        f.add(
            _box(0, -18, 45, 45, 18, shell, trim, 1.3),
            _curve(
                shell,
                [
                    (-18, -8),
                    (-27, -13, -41, -30, -33, -36),
                    (-29, -41, -21, -30, -11, -29),
                    (-6, -21, -8, -12, -18, -8),
                ],
                trim,
                1.5,
            ),
            _box(0, 3, 56, 21, 6, gasket),
            _box(0, 3, 57, 9, 3, gold),
        )
        if not flat:
            f.add(_box(0, -21, 27, 14, 4, trim), _box(0, -21, 18, 4, 2, "#72eaff"))
        return f.rotate(tilt, about_point=m.ORIGIN).shift(_P(x, y))

    g.add(
        _box(87, -23, 128, 249, 27, bevel, ink, edge),
        _box(104, -26, 84, 234, 19, shell, trim, edge),
        _box(132, -25, 18, 179, 7, trim),
        _box(133, -74, 12, 58, 4, gold),
    )
    pack, g = (g, G())
    g.add(
        section(-60, -42, -150, -118, 73, True),
        section(-150, -118, -173, -200, 60),
        glove(-174, -205, 0.59),
    )
    reach, g = (g, G())
    g.add(
        section(-42, 73, -170, 150, 101, True),
        section(-169, 151, -158, 277, 81),
        _egg(-171, 155, 46, 44, shell, trim, edge),
        boot(-150, 298, 0.16),
    )
    far_leg, g = (g, G())
    g.add(
        section(22, 77, 13, 208, 102, True),
        section(14, 207, 49, 340, 85),
        _egg(10, 210, 50, 44, shell, trim, edge),
        boot(56, 361, -0.03),
    )
    near_leg, g = (g, G())
    if not flat:
        for leg, x, y in [(far_leg, -173, 154), (near_leg, 7, 210)]:
            leg[2].add(_box(x, y, 54, 41, 14, gasket), _box(x, y - 3, 47, 34, 10, bevel))
            for j in range(3):
                leg[2].add(_box(x, y - 10 + 7 * j, 25, 2, 1, trim))
    g.add(
        _box(-3, 0, 193, 239, 59, shell, ink, edge),
        _box(-5, 74, 191, 33, 10, gasket),
        _box(-30, 75, 58, 36, 8, bevel),
        _box(-30, 75, 40, 20, 3, ink),
        _box(-30, 75, 25, 7, 2, bright),
    )
    if not flat:
        g.add(
            _curve(None, [(-58, 54), (-73, 37, -65, 6, -49, -9)], trim, 10),
            _curve(None, [(-58, 54), (-73, 37, -65, 6, -49, -9)], "#d8edff", 5),
        )
    g.add(
        _box(-48, -15, 112, 89, 16, bevel, ink, edge),
        _box(-52, -19, 105, 81, 14, shell),
        _box(-53, -29, 82, 35, 6, ink),
        _box(-64, -30, 47, 7, 3, "#4eeee4"),
    )
    for i, c in enumerate([bright, trim, trim]):
        g.add(_egg(-81 + 19 * i, 4, 6, 6, c))
    if not flat:
        for i in range(4):
            g.add(_box(-35 + i * 5, -30, 2, 18 - 3 * i, 1, "#86ffff"))
        g.add(
            _curve(
                None, [(8, 15), (23, 63, 80, 98, 124, 75), (147, 63, 153, 36, 149, -12)], "#86bdcb", 8
            )
        )
        for x, y in [(13, 26), (56, 53), (-81, 74)]:
            g.add(_egg(x, y, 12, 12, ink, "#8daebc", 2), _egg(x, y, 6, 6, gold))
    torso, g = (g, G())
    g.add(section(67, -41, 116, 39, 83, True), section(116, 44, 119, 132, 67), glove(119, 141, 2.59))
    g.add(_egg(64, -47, 43, 42, shell, trim, edge))
    if not flat:
        g.add(
            _egg(67, -48, 26, 26, ink, shade, 3),
            _arc(67, -48, 20, 0.6, 5.65, "#60efff", 2),
            _curve(gold, [(54, -39), (67, -63), (80, -39), (67, -45)]),
        )
    free, g = (g, G())
    g.add(
        _box(-5, -89, 164, 50, 23, gasket),
        _box(-6, -83, 164, 13, 5, gold),
        _egg(-2, -182, 105, 103, shell, ink, edge),
    )
    if flat:
        g.add(
            _curve(shade, [(-91, -128), (-5, -65, 88, -160, 85, -235), (141, -135, 4, -18, -91, -128)])
        )
    g.add(_egg(-31, -179, 81, 84, gasket), _egg(-32, -180, 76, 79, gold))
    visor = "#ffaf23" if flat else ["#fff7b4", "#fca433", "#ad4b22", "#45254a", "#0a1238", "#352065"]
    g.add(_egg(-35, -182, 70, 72, visor, dir=(0.03, 1)))
    if not flat:
        ref = ["#85ffff", "#1e7ee9", "#172b82"]
        g.add(
            _curve(
                ref, [(-102, -163), (-64, -180, -21, -164, 8, -129), (-31, -93, -86, -117, -102, -163)]
            ),
            _curve(None, [(-102, -163), (-64, -180, -21, -164, 8, -129)], "#c9ffff", 2.5),
            _curve(
                "#b7efff",
                [(-88, -155), (-63, -161, -59, -144, -35, -142), (-56, -135, -70, -153, -88, -155)],
                alpha=0.83,
            ),
        )
    reflection = G()
    if not flat:
        for j in [-1, 1]:
            reflection.add(_box(-32 + j * 21, -190, 11, 26, 1, "#64bada", alpha=0.68))
        reflection.add(
            _box(-32, -190, 61, 3, 1, ice, alpha=0.76), _box(-32, -190, 8, 16, 1, ice, alpha=0.74)
        )
    g.add(
        _curve(
            "#fffced",
            [
                (-95, -196),
                (-94, -222, -66, -244, -43, -243),
                (-29, -241, -35, -234, -49, -230),
                (-72, -223, -78, -201, -85, -194),
                (-89, -189, -94, -191, -95, -196),
            ],
            alpha=0.92,
        ),
        _egg(-88, -182, 4, 6, "#fffcda"),
        _egg(53, -167, 35, 39, trim),
        _egg(57, -171, 33, 36, shell),
        _egg(58, -170, 21, 24, gasket),
        _egg(59, -171, 15, 17, gold),
        _egg(59, -171, 10, 11, bevel),
    )
    if not flat:
        g.add(_arc(-1, -182, 94, 3.73, 5.8, "#90eeff", 2.8))
        for j in range(8):
            t = j * math.pi / 4
            g.add(_egg(57 + 27 * math.cos(t), -171 + 30 * math.sin(t), 2.6, 2.6, ink))
        g.add(_box(74, -248, 18, 42, 6, trim), _box(74, -264, 20, 14, 4, "#83ffff"))
    return G(pack, reach, far_leg, near_leg, torso, free, g, reflection)
