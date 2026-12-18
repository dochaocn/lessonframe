"""Single continuous orbit pass. Absolute transforms keep each joint anchored."""

import math

import manimgx as m
import numpy as np
from art import CX, CY, ILLUSTRATED, orbit, path, sky

from components.astronomy import shaded_earth
from components.astronomy import station as local_station
from components.cabin import astronaut as local_astronaut
from components.classroom import watermark
from components.motion import Motion
from components.motion import smooth as ease
from components.orbital_art import (
    _P,
    _at,
    _curve,
    _egg,
    _pen,
    cloud_bands,
    eva_suit,
    relief_earth,
    winged_lab,
)


def pose(center, angle=0.0, size=1.0):
    x, y = center[:2]
    c, s = size * math.cos(angle), size * math.sin(angle)
    return np.array([[c, -s, x], [s, c, y], [0, 0, 1.0]])


def hinge(parent, x, y, angle):
    p = _P(x, y)
    return parent @ pose(p, angle) @ pose(-p)


class Part:
    """Keep curve control points in local coordinates. A pose never resamples artwork."""

    def __init__(self, *items):
        self.parts = []
        for group in items:
            for obj in group.family_members_with_points():
                local = obj.points.copy()
                local[:, 2] = 1.0
                self.parts.append((obj, local))

    def __call__(self, matrix):
        for obj, local in self.parts:
            p = local @ matrix.T
            p[:, 2] = 0
            obj.set_points(p)


def local_suit():
    body, arm, pivot = local_astronaut()
    torso, reach = Part(body), Part(arm)
    # 让原来朝右的航天员面向左侧空间站，肩关节随身体一起变换。
    mirror = np.diag([-1.55, 1.55, 1.0])

    def move(base, b, look, raise_arm, glint, u, turn):
        root = base @ mirror
        torso(root)
        angle = -0.86 + 1.8 * ease(raise_arm) - 0.12 * glint + 0.06 * math.sin(b)
        reach(root @ pose(pivot) @ pose(m.ORIGIN, angle) @ pose(-pivot))

    return m.VGroup(body, arm), move


def illustrated_suit():
    astronaut = eva_suit()
    pack, arm, left, right, body, free, helmet, reflection = astronaut
    mirror = Part(reflection)
    torso = Part(pack, body)
    head = Part(helmet)
    reach = [Part(item) for item in arm]
    resting = [Part(free[0], *list(free)[3:]), Part(free[1]), Part(free[2])]
    legs = [(Part(l[0], l[2]), Part(l[1]), Part(l[3])) for l in (left, right)]

    def move(base, b, look, raise_arm, glint, u, turn):
        torso(base)
        helmet_pose = hinge(
            base, -7, -96, 0.32 * (1 - look) + 0.034 * math.sin(1.6 * b)
        )
        head(helmet_pose)
        mirror(
            helmet_pose
            @ pose(_P(-44 + 20 * u, -186 - 16 * u), turn - 0.18, 0.62 + 0.27 * u)
            @ pose(_P(32, 190))
        )
        up = hinge(
            base, -60, -42, 0.94 * (1 - ease(raise_arm * 1.23)) + 0.06 * math.sin(b)
        )
        elbow = hinge(
            up,
            -150,
            -118,
            0.38 * (1 - ease((raise_arm - 0.12) * 1.22))
            + 0.17 * math.sin(math.pi * raise_arm),
        )
        wrist = hinge(
            elbow,
            -174,
            -205,
            0.25 * math.sin(1.8 * b) + 0.22 * math.sin(math.pi * glint),
        )
        for draw, mat in zip(reach, [up, elbow, wrist]):
            draw(mat)
        arm2 = hinge(base, 67, -41, 0.09 + 0.11 * math.sin(b + 0.86))
        forearm = hinge(arm2, 116, 39, 0.12 * math.sin(b - 0.64))
        for draw, mat in zip(
            resting, [arm2, forearm, hinge(forearm, 119, 141, 0.19 * math.cos(b - 0.9))]
        ):
            draw(mat)
        for k, (thigh, calf, boot) in enumerate(legs):
            hip, knee, ankle = [
                ((-42, 73), (-170, 150), (-150, 298)),
                ((22, 77), (13, 208), (56, 361)),
            ][k]
            beat = b + k * math.pi
            h = hinge(base, *hip, 0.12 * math.sin(beat + 0.8))
            leg = hinge(h, *knee, 0.22 * math.sin(beat - 0.9) - 0.11)
            thigh(h)
            calf(leg)
            boot(hinge(leg, *ankle, 0.12 * math.cos(beat - 1)))

    return astronaut, move


class Passage(m.Scene):
    def construct(self):
        motion = Motion("passage")
        length, phase = motion.seconds, motion.phase
        stars = sky(self)
        if ILLUSTRATED:
            world = relief_earth(round(m.config.pixel_width * 0.58))
            wisps = cloud_bands()
            lab = winged_lab()
            astronaut, move = illustrated_suit()
        else:
            world = shaded_earth(0, 0, 309 / 112.5)
            wisps = m.VGroup()
            lab = local_station(0, 0, k=0.8)
            astronaut, move = local_suit()
        world.shift(_at(CX, CY))
        clouds = [Part(i) for i in wisps]
        centers = [w.get_center() for w in wisps]
        front = orbit(0, math.pi)
        station = Part(lab)
        flash = m.VGroup(
            *[
                _egg(0, 0, r, r, "#ffd67d", alpha=a)
                for r, a in [(41, 0.04), (28, 0.08), (17, 0.23), (8, 0.72)]
            ],
            _curve(
                "#fff8d8",
                [
                    (0, -29),
                    (2, -2, 2, -2, 36, 0),
                    (2, 2, 2, 2, 0, 29),
                    (-2, 2, -2, 2, -36, 0),
                    (-2, -2, -2, -2, 0, -29),
                ],
            ),
        )
        shine = Part(flash)
        field = Part(stars)
        # A short illuminated arc marks the portion just traversed.
        wake = m.VGroup(
            *[
                _pen([(0, 0), (1, 1)], "#ffcb65", 5.7, 0.92 * (1 - j / 28))
                for j in range(28)
            ]
        )
        self.add(
            orbit(-math.pi, 0),
            world,
            wisps,
            front,
            wake,
            lab,
            flash,
            astronaut,
            watermark(),
        )

        def frame(mob, alpha):
            t = alpha * length
            u = phase("fly", t)
            f = phase("float", t)
            look = ease(phase("follow", t))
            raise_arm = phase("reach", t)
            glint = phase("glint", t)
            field(pose(_P(-13 * u, 5 * u)))
            for j, draw in enumerate(clouds):
                drift = pose(
                    _at(CX + (f - 0.5) * (20 + 2 * j), CY + 4 * math.sin(4 * f + j))
                )
                draw(
                    hinge(
                        drift,
                        centers[j][0] * 112.5,
                        -centers[j][1] * 112.5,
                        (0.62 if j == 3 else 0.08) * (f - 0.5),
                    )
                )
            # Hub, wing lighting and trajectory use the same frame of reference.
            angle = 2.31 - 2.29 * u
            x, y = path(angle)
            turn = -0.24 + 0.53 * u + 0.11 * math.sin(math.pi * u)
            ship = pose(
                _at(CX + x, CY + y),
                turn,
                0.59 + 0.31 * ease(u) + 0.13 * math.sin(math.pi * u),
            )
            station(ship)
            angles = angle + np.linspace(0, 0.63, len(wake) * 3 + 1)
            xx, yy = 413 * np.cos(angles), 147 * np.sin(angles)
            points = np.zeros((len(angles), 3))
            points[:, 0] = (CX - 800 + 0.938 * xx + 0.347 * yy) / 112.5
            points[:, 1] = (450 - CY + 0.347 * xx - 0.938 * yy) / 112.5
            for j, segment in enumerate(wake):
                segment.set_points(points[3 * j : 3 * j + 4])
            shine(
                ship
                @ pose(
                    _P(124 + 60 * glint, -109),
                    0.6 * glint,
                    0.001 + 0.95 * math.sin(math.pi * glint) ** 8,
                )
            )
            # The suit drifts independently of the orbital plane.
            b = 2 * math.pi * f
            base = pose(
                _at(1256 + 67 * f + 16 * math.sin(b), 419 + 31 * math.sin(b - 0.8)),
                0.18 + 0.13 * look + 0.058 * math.sin(b + 0.4),
                0.86 + 0.048 * ease(f),
            )
            move(base, b, look, raise_arm, glint, u, turn)

        frame(astronaut, 0)
        self.play(
            m.UpdateFromAlphaFunc(astronaut, frame, rate_func=m.linear), run_time=length
        )
