"""Arrange two related astronomical observations on one clock, without
constructing any graphics until a scene or cover is explicitly requested.
"""

import json
import math
import os
from pathlib import Path

A = "#65E6DF"
G = "#FFC266"
V = "#B6A5FF"
R = "#FF9073"
W = "#FAF5E8"
L = "#536B95"
BLUE = "#79B8FF"

_ASSETS = {
    "sun": "solar_art.photosphere",
    "planet": "planet_art.planet_surface",
    "earth": "astronomy.shaded_earth",
    "ship": "astronomy.satellite",
    "galaxy": "galaxy_art.spiral_galaxy",
    "hole": "black_hole.hole",
    "disk": "black_hole.disk",
    "star": "space_view.star_point",
    "dot": "drawing.dot",
    "ring": "drawing.ring",
    "spectrum": "spectrum.visible_band",
    "path": "drawing.polyline",
    "vector": "drawing.arrow",
    "dash": "drawing.dash",
    "bar": "drawing.plate",
    "tag": "classroom.text",
}


class _Panel:
    """Local coordinates span ±2.6 horizontally and ±1.14 vertically."""

    def __init__(self, name):
        self.name = name
        self.items = []

    def body(self, asset, x=0, y=0, r=0.55, step=0, c=W, **kwargs):
        self.items.append((step, asset, (x, y, r, c, kwargs)))

    def dot(self, x, y, step=1, c=G, r=0.064):
        self.body("dot", x, y, r, step, c)

    def ring(self, x, y, r, step=1, c=G):
        self.body("ring", x, y, r, step, c)

    def tag(self, s, x, y, step=1, c=W):
        self.items.append((step, "tag", (s, x, y, c)))

    def path(self, points, step=1, c=A, marker=False, w=3.5):
        self.items.append((step, "path", (list(points), c, marker, w)))

    def vector(self, start, end, step=1, c=G):
        self.items.append((step, "vector", (start, end, c)))

    def dash(self, start, end, step=0, c=L):
        self.items.append((step, "dash", (start, end, c)))

    def oval(
        self, x, y, a, b, step=0, c=L, angle=0, marker=False, start=0, span=math.tau
    ):
        ca, sa = math.cos(angle), math.sin(angle)
        points = []
        for j in range(101):
            t = start + span * j / 100
            u, v = a * math.cos(t), b * math.sin(t)
            points.append((x + u * ca - v * sa, y + u * sa + v * ca))
        self.path(points, step, c, marker, 2.8)

    def axis(self, zero=-0.91):
        self.path([(-2.26, -0.94), (-2.26, 1)], 0, L, w=2)
        self.path([(-2.26, zero), (2.3, zero)], 0, L, w=2)

    def graph(self, fn, step=1, c=A, marker=True, lo=0, hi=1, w=3.5):
        self.path(
            [
                (-2.25 + 4.5 * t, fn(t))
                for t in (lo + (hi - lo) * j / 180 for j in range(181))
            ],
            step,
            c,
            marker,
            w,
        )

    def bar(self, x, h, step=1, c=A, width=0.44, baseline=-0.91):
        self.items.append((step, "bar", (x, baseline + h / 2, width, abs(h), c)))

    def points(self):
        """Anchor and trajectory coordinates for independent range checks."""
        for step, kind, args in self.items:
            if kind == "path":
                yield from args[0]
            elif kind in ("dash", "vector"):
                yield from args[:2]
            elif kind == "tag":
                yield args[1:3]
            elif kind == "bar":
                x, y, w, h, _ = args
                yield x - w / 2, y - h / 2
                yield x + w / 2, y + h / 2
            else:
                yield args[:2]


def _object(kind, args):
    from components import drawing as d
    from components.astronomy import satellite, shaded_earth
    from components.black_hole import disk, hole
    from components.classroom import text
    from components.galaxy_art import spiral_galaxy
    from components.planet_art import planet_surface
    from components.solar_art import photosphere
    from components.space_view import star_point
    from components.spectrum import visible_band

    if kind == "path":
        points, c, _, w = args
        return d.polyline(points, c, w)
    if kind == "tag":
        s, x, y, c = args
        return text(s, size=22, color=c).move_to(d.p(x, y))
    if kind == "vector":
        return d.arrow(*args, w=4)
    if kind == "dash":
        return d.dash(*args, w=2)
    if kind == "bar":
        return d.plate(*args)
    x, y, r, c, kw = args
    if kind == "sun":
        return photosphere(x, y, r, **kw)
    if kind == "star":
        return star_point(x, y, r, c)
    if kind == "planet":
        return planet_surface(x, y, r, **kw)
    if kind == "earth":
        return shaded_earth(x, y, r)
    if kind == "ship":
        return satellite(x, y, r, c)
    if kind == "galaxy":
        return spiral_galaxy(x, y, r, **kw)
    if kind == "hole":
        return hole(x, y, r)
    if kind == "disk":
        return disk(**kw).scale(r).move_to(d.p(x, y))
    if kind == "dot":
        return d.dot(x, y, c, r)
    if kind == "ring":
        return d.ring(x, y, r, c, 3)
    if kind == "spectrum":
        return visible_band(x, y, 2 * r, **kw)
    raise ValueError(kind)


class SkyPair:
    """Layout and timing for existing objects. Stages 1–3 reveal new evidence."""

    def __init__(self, left, right):
        self.left = _Panel(left)
        self.right = _Panel(right)

    def assets(self, step):
        ids = {
            "sky_pair.SkyPair",
            "guided.guided_steps",
            "classroom.watermark",
            "astronomy.rim_stars",
        }
        for panel in (self.left, self.right):
            ids.update(_ASSETS[k] for t, k, _ in panel.items if t <= step)
        return sorted("components." + i for i in ids)

    def play(self, scene, source):
        import manimgx as m

        from components.astronomy import rim_stars
        from components.classroom import text
        from components.drawing import dot, line, p
        from components.guided import guided_steps

        folder = Path(source).resolve().parents[1]
        board = json.loads((folder / "storyboard.json").read_text(encoding="utf-8"))
        sc = next(s for s in board["scenes"] if s["id"] == os.environ["VIDEO_SCENE"])

        def label(s, x, y, size, c, width):
            obj = text(s, color=c, size=size)
            obj.width = min(obj.width, width)
            return obj.move_to(p(x, y))

        heading = label(sc["title"], 0, 2.97, 40, W, 11.82)
        base = m.Group(
            rim_stars(),
            line((-6, 2.36), (6, 2.36), L, 1.4),
            line((-6, 2.36), (-5, 2.36), A, 5),
            line((0, -1.07), (0, 2.04), L, 1.5),
            label("原理示意 · 非等比", 4.85, 3.50, 19, V, 2.5),
        )
        pending = [[], [], []]
        for side, x in [(self.left, -3.08), (self.right, 3.08)]:
            base.add(label(side.name, x, 1.91, 25, V, 5.45))
            for stage, kind, args in side.items:
                obj = _object(kind, args).shift(p(x, 0.33))
                if stage == 0:
                    base.add(obj)
                else:
                    pending[stage - 1].append((kind, args, obj))

        def animation(items):
            def reveal():
                anim = []
                for kind, args, obj in items:
                    if kind == "path":
                        anim.append(m.Create(obj, rate_func=m.linear))
                        if args[2]:
                            pt = dot(*obj.get_start()[:2], W, 0.059)
                            anim.append(m.MoveAlongPath(pt, obj, rate_func=m.linear))
                    else:
                        anim.append(m.FadeIn(obj))
                return anim

            return reveal

        cues = [
            label(s, 0, -1.58, 30, G if j == 2 else A, 11.6)
            for j, s in enumerate(sc["parameters"]["cues"])
        ]
        guided_steps(
            scene,
            heading,
            base,
            cues,
            [animation(items) for items in pending],
            [s["narration"][0]["text"] for s in sc["shots"]],
        )

    def illustration(self, side):
        """Assemble a title-free subject from one side, independent of the shot layout."""
        import manimgx as m

        panel = getattr(self, side)
        return m.Group(
            *(_object(kind, args) for _, kind, args in panel.items if kind != "tag")
        )
