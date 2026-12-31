# -*- coding: utf-8 -*-
"""La petite vie des scènes : ce qui pousse, flotte, nage, vole ou brille en plus du sujet. Demande de Nathan (31/12/2026) : « encore plus de détail dans la vidéo, plus d'animation ».

Tout est en papier découpé, préparé une fois en textures puis seulement posé : quelques millisecondes par image. Chaque objet a poser(img, …, t).
Règle du récit : rien avant son heure (aucun animal avant le cinquième jour, aucun astre avant le quatrième, aucune plante avant le troisième)."""
import math

import cv2
import numpy as np

from . import faune as F
from . import nature as V
from . import noyau as N
from . import ornement as O
from .base import *  # noqa: F401,F403
from .base import _projeter


def pencher(img, tex, x, y, ech=1.0, pente=0.0, op=1.0, ax=.5, ay=1.0, teinte=(1, 1, 1), sx=1.0, haut=1.0):
    """Pose une texture ancrée par le pied et la penche (cisaillement) : herbe, algue, tige sous le vent. haut : étirement vertical (0 = pas encore poussée)."""
    h, w = tex.shape[:2]
    M = np.float32([[ech * sx, -pente * ech, x - ech * sx * ax * w + pente * ech * ay * h], [0, ech * haut, y - ech * haut * ay * h]])
    N.poser(img, tex, M, op, teinte)


def lueurs(img, points):
    """Beaucoup de petits halos d'un coup : [(x, y, rayon, couleur, force)…]. Chacun n'est calculé qu'autour de lui, au quart de la taille."""
    h, w = img.shape[0] // 4, img.shape[1] // 4
    b = None
    for x, y, r, c, f in points:
        if f <= .004 or r <= 1:
            continue
        q = r / 4
        R = 3.0 * q + 1
        x0, x1, y0, y1 = max(int(x / 4 - R), 0), min(int(x / 4 + R) + 1, w), max(int(y / 4 - R), 0), min(int(y / 4 + R) + 1, h)
        if x1 <= x0 or y1 <= y0:
            continue
        d = ((np.arange(x0, x1, dtype=np.float32) - x / 4)[None] ** 2 + (np.arange(y0, y1, dtype=np.float32) - y / 4)[:, None] ** 2) / (q * q)
        m = (np.exp(-d) * .65 + .35 / (1 + d * 3.2)) * np.clip(1 - np.sqrt(d) / 3, 0, 1) ** .7
        if b is None:
            b = np.zeros((h, w, 3), np.float32)
        z = b[y0:y1, x0:x1]
        z += m[..., None] * col(c) * f * (1 - np.minimum(z, 1))
    if b is not None:
        N.ajouter(img, b, 1.0, True)


# ---------------------------------------------------------------- air
class Lambeaux:
    """Morceaux de papier déchiré qui flottent et tournent en profondeur."""

    def __init__(self, n=40, couleurs=(("2C2A66", "14123A"), ("4A3226", "24160F")), graine=1, taille=(60, 170), bord=("9A90F0", .45, 3), y0=-100, y1=H + 100, z=(.7, 3.4)):
        r = np.random.default_rng(graine)
        self.im = []
        for k in range(8):
            d = Dessin(220, 220)
            m = 11
            a = np.linspace(0, TAU, m, endpoint=False) + r.uniform(-.18, .18, m)
            q = r.uniform(48, 96, m)
            d.ligne(np.column_stack([110 + q * np.cos(a), 110 + q * np.sin(a) * r.uniform(.45, .95)]), True).plein()
            c = couleurs[k % len(couleurs)]
            self.im.append(decoupe(d.alpha(), c[0], c[1], bord=bord, ombre=(0, 6, 9, .35), relief=.25, graine=graine + k))
        self.x, self.y, self.z = r.uniform(-300, W + 300, n), r.uniform(y0, y1, n), np.sort(r.uniform(*z, n))[::-1]
        self.s, self.p, self.w, self.k = r.uniform(*taille, n) / 160, r.uniform(0, TAU, n), r.uniform(-.7, .7, n), r.integers(0, 8, n)

    def poser(self, img, cam, t, op=1.0, vent=(12, -6), tour=0.0, centre=(CX, CY), ecart=0.0, teinte=(1, 1, 1), dx=0.0, serre=1.0):
        """t : temps écoulé depuis le début du plan (le vent les emporte). tour : angle (radians) d'une rotation d'ensemble autour du centre ; ecart : 0 rassemblés,
        1 dispersés ; serre : facteur commun (0 : tous au centre) ; dx : une rafale les pousse d'autant de pixels, chacun à sa vitesse."""
        for i in range(len(self.x)):
            x = self.x[i] + vent[0] * t + dx * (.6 + .5 * math.sin(3 * self.p[i])) + 34 * math.sin(t * .6 + self.p[i])
            y = self.y[i] + vent[1] * t + 26 * math.cos(t * .5 + 1.7 * self.p[i])
            dx, dy = x - centre[0], y - centre[1]
            a = tour / (.6 + .4 * self.z[i])
            q = serre * (1 + ecart * (.6 + .5 * math.sin(self.p[i])))
            x, y = centre[0] + q * (dx * math.cos(a) - dy * math.sin(a)), centre[1] + q * (dx * math.sin(a) + dy * math.cos(a))
            X, Y_, k = cam.point(x, y, self.z[i])
            if -200 < X < W + 200 and -200 < Y_ < H + 200:
                b = t * self.w[i] + self.p[i]
                poser_libre(img, self.im[self.k[i]], X, Y_, self.s[i] * k * 2.0 / self.z[i] ** .6, b, op * sat((self.z[i] - cam.z) * 3), teinte=teinte, sx=.35 + .65 * abs(math.cos(t * .8 + 2.3 * self.p[i])))


class Rubans:
    """Le vent, dessiné : des filets clairs qui courent, s'enroulent au bout et s'effacent."""

    def __init__(self, n=7, y0=300, y1=1200, graine=1, vit=1.0, sens=1):
        r = np.random.default_rng(graine)
        self.q = [(r.uniform(y0, y1), r.uniform(0, 1), r.uniform(.26, .40) * vit, r.uniform(26, 70), r.uniform(150, 330), r.uniform(.6, 1.3), r.uniform(0, TAU)) for _ in range(n)]
        self.sens = sens

    def poser(self, img, t, c="FFFFFF", op=.6, force=1.0, plein=False):
        """plein : trait opaque de la couleur c, pour un ciel clair où un trait lumineux ne se verrait pas."""
        d = Dessin(W // 2, H // 2)
        for y, p, v, a, L, e, ph in self.q:
            u = (t * v + p) % 1.0
            al = math.sin(math.pi * u) ** .8 * force
            if al < .03:
                continue
            x1 = -200 + (W + 700) * u
            s = np.linspace(0, 1, 26)
            x = x1 - L * 2.6 * (1 - s)
            yy = y + a * np.sin(x / 170 + ph) * (.5 + .5 * s)
            b = np.linspace(0, 1, 18) * TAU * 1.15                                        # la boucle au bout du filet
            R = a * .62 * (1 - .75 * np.linspace(0, 1, 18))
            sg = 1 if math.sin(ph) > 0 else -1
            xb, yb = x[-1] + R[0] * np.sin(b) * (R / R[0]), yy[-1] - sg * (R[0] - R * np.cos(b))
            P = np.column_stack([np.concatenate([x, xb]), np.concatenate([yy, yb])]) / 2
            if self.sens < 0:
                P[:, 0] = W / 2 - P[:, 0]
            d.c.set_source_rgba(1, 1, 1, al)
            d.courbe([tuple(q) for q in P[::2]]).trait(1.5 * e)
        if plein:
            m = cv2.resize(d.alpha(), (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * op
            img *= 1 - m
            img += m * col(c)
            return
        N.ajouter(img, d.alpha()[..., None] * col(c), op, True)


class Filantes:
    """Étoiles filantes : traits brefs, espacés. Seulement là où les étoiles existent."""

    def __init__(self, graine=1, pas_s=1.6, y0=60, y1=700):
        r = np.random.default_rng(graine)
        self.p = pas_s
        self.q = [(r.uniform(80, W + 200), r.uniform(y0, y1), r.uniform(.30, .60), r.uniform(380, 640), r.uniform(0, .55)) for _ in range(40)]

    def poser(self, img, t, op=1.0, c="FFF4DC"):
        k = int(t / self.p)
        for j in (k - 1, k):
            if j < 0:
                continue
            x, y, d_, L, dec = self.q[j % 40]
            u = (t - (j + dec) * self.p) / d_
            if 0 < u < 1:
                a = 2.62
                q = sortie(u, 1.6)
                n = 90
                s = np.linspace(0, 1, n)
                X, Y_ = x + math.cos(a) * L * (q - .62 * s * q), y + math.sin(a) * L * .62 * (q - .62 * s * q)
                al = (1 - s) ** 1.25 * math.sin(math.pi * u) ** .7 * op
                N.semer(img, np.column_stack([X, Y_, 2.6 * (1 - s) + .9, np.tile(col(c), (n, 1)), al * .55]).astype(np.float32), 0)
                lueurs(img, [(X[0], Y_[0], 15, c, .75 * al[0])])


class Constellations:
    """Des étoiles s'allument une à une, puis un fil les relie (figures inventées, aucune constellation réelle)."""

    def __init__(self, graine=1, n=3, x0=90, x1=990, y0=140, y1=760):
        r = np.random.default_rng(graine)
        self.f = []
        for k in range(n):
            cx, cy = mix(x0, x1, (k + .5) / n) + r.uniform(-60, 60), r.uniform(y0, y1)
            m = int(r.integers(5, 8))
            a = np.sort(r.uniform(0, TAU, m)) + r.uniform(-.2, .2, m)
            q = r.uniform(60, 170, m)
            self.f.append(np.column_stack([cx + q * np.cos(a), cy + .8 * q * np.sin(a)]))

    def poser(self, img, t, t0, pas_s=.10, op=1.0, c="DCE6FF"):
        k = 0
        d = Dessin(W // 2, H // 2)
        fil, L = False, []
        for P in self.f:
            for i, (x, y) in enumerate(P):
                v = t - t0 - pas_s * k
                k += 1
                if v <= 0:
                    continue
                e = ressort(v / .5) if v < 1 else 1
                s = 1 + .25 * math.sin(3 * t + 5 * k)
                L.append((x, y, 17 * e * s, c, .60 * op))
                N.semer(img, np.float32([[x, y, 3.4 * e * s, *col(c), op], [x, y, 9 * e, *col(c), .22 * op]]), 0)
                if i:
                    u = pas(.05, .55, v)
                    if u > 0:
                        x0, y0 = P[i - 1]
                        d.c.set_source_rgba(1, 1, 1, .55)
                        d.ligne([(x0 / 2, y0 / 2), (mix(x0, x, u) / 2, mix(y0, y, u) / 2)]).trait(.9)
                        fil = True
        lueurs(img, L)
        if fil:
            N.ajouter(img, d.alpha()[..., None] * col(c), .60 * op, True)


def ombres_nuages(img, t, y0, y1, force=.22, ech=.0030, vit=.10, graine=61):
    """De grandes ombres de nuages glissent sur le paysage entre y0 et y1."""
    a, b = int(max(y0, 0) // 8), int(min(y1, H) // 8)
    if b - a < 4:
        return
    N.graine(graine)
    n = N.bruit(W // 8, b - a, 3 + t * vit, 1, ech * 8 / 4, ech * 14 / 4, .1 * t * vit, 3, .5)
    N.graine(7)
    m = np.clip(n * 1.8 + .1, 0, 1) * force
    q = np.linspace(0, 1, b - a, dtype=np.float32)[:, None]
    m = m * np.clip(q * 6, 0, 1)
    img[a * 8:b * 8] *= 1 - cv2.resize(m.astype(np.float32), (W, (b - a) * 8), interpolation=cv2.INTER_LINEAR)[..., None]


def roche(r0, graine=1, c0="7A5236", c1="24140C", bord=("FFC890", .55, 3)):
    """Rocher de premier plan, prêt à poser (ancre : le bas)."""
    w, h = int(r0 * 2.3), int(r0 * 1.15)
    d = Dessin(w, h)
    V.rocher(d, w / 2, h - 16, r0, graine)
    t = decoupe(d.alpha(), c0, c1, bord=bord, ombre=(0, 10, 16, .4), relief=.35, graine=graine)
    d = Dessin(w, h)                                                                     # quelques arêtes
    r = np.random.default_rng(graine)
    for _ in range(4):
        x = w / 2 + r.uniform(-.55, .55) * r0
        d.ligne([(x, h - 16 - .60 * r0 * r.uniform(.7, 1)), (x + r.uniform(-50, 50), h - 16 - .32 * r0), (x + r.uniform(-70, 70), h - 16)]).trait(3)
    a = d.alpha() * (t[..., 3] / 255.) * .5
    return _sur(t, decoupe(a.astype(np.float32), bord[0], bord[0], bord=None, ombre=None, relief=0, grain=0))


# ---------------------------------------------------------------- plantes
class Fleurs:
    """Fleurs de papier vues de trois quarts, préparées en m étapes d'ouverture. Espèces : 0 pavot, 1 marguerite, 2 iris, 3 campanule, 4 anémone."""
    PAL = [(("FF8A5C", "C83A2E"), "3A1E22"), (("FFFFFF", "D8DCEC"), "F6B53C"), (("B08AF0", "5C3CB8"), "FFE08A"), (("8AC4FF", "3A6AC8"), "FFF0B0"), (("FFC0D8", "D85A98"), "5A2440")]

    def __init__(self, m=9, especes=(0, 1, 2, 3, 4), tige=("7AB04C", "2F6A34")):
        self.m, self.esp = m, especes
        self.im = {}
        for e in especes:
            self.im[e] = [self._une(e, k / (m - 1), tige) for k in range(m)]

    def _une(self, e, u, tige):
        w, h = 260, 520
        x, y = 130, 130
        g = lambda f, a, b, **o: self._c(w, h, f, a, b, **o)

        def pied(d):
            c = d.c
            d.courbe([(x, y + 2), (x + 10, y + 150), (x - 8, y + 270), (x + 2, h - 4)]).trait(9)
            for yy, s, L in ((h - 90, 1, 92), (h - 150, -1, 80), (h - 40, -1, 70)):
                V.feuille(c, x + 2, yy, L, -math.pi / 2 + s * .95, .30)
                c.fill()
        t = g(pied, tige[0], tige[1])
        (a, b), coeur = self.PAL[e]
        n = (5, 15, 6, 6, 8)[e]
        R = (92, 96, 100, 74, 88)[e]
        larg = (.86, .22, .46, .60, .56)[e]
        o = mix(.10, 1.0, u)                                                             # bouton → ouverte
        for rang in (1, 0):                                                               # pétales du fond, puis de devant
            def corolle(d, rang=rang):
                c = d.c
                for i in range(n):
                    q = TAU * (i + .5 * rang) / n + .3
                    dx, dy = math.cos(q), math.sin(q)
                    ang = math.atan2(dy * mix(.15, .62, u) - (1 - u) * 1.1, dx * o)
                    L = R * (1 if rang else .86) * (mix(.62, 1, u)) * math.hypot(dx * o, mix(.95, .66, u) * (abs(dy) * u + (1 - u)))
                    L = max(L, R * .38)
                    V.feuille(c, x, y, L, ang, larg * mix(.75, 1, u))
                    c.fill()
            k = .80 if rang else 1.0
            t = _sur(t, g(corolle, melange(b, a, k), melange(b, "000000", 0) if rang else b, bord=("FFFFFF", .55, 2.5)))
        if u > .35:
            r = (22, 26, 15, 12, 20)[e] * pas(.3, .9, u)
            t = _sur(t, g(lambda d: d.rond(x, y - 2, r, r * .72).plein(), coeur, melange(coeur, "000000", .35), bord=("FFF6D8", .6, 2)))
        return t

    @staticmethod
    def _c(w, h, fn, a, b, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **dict(dict(bord=("FFF6D8", .45, 2.5), ombre=(0, 5, 7, .35), relief=.22), **o))

    def poser(self, img, x, y, e, u, ech=1.0, pente=0.0, op=1.0, teinte=(1, 1, 1)):
        """u : 0 rien, .45 tige sortie, 1 ouverte."""
        if u <= .01:
            return
        im = self.im[self.esp[e % len(self.esp)]]
        pousse = sortie(sat(u / .55), 2.2)
        k = int(round(sat((u - .35) / .65) * (self.m - 1)))
        pencher(img, im[k], x, y, ech * mix(.55, 1, pousse), pente, op, haut=max(pousse, .05), teinte=teinte)


def _sur(a, b):
    k = b[..., 3:4].astype(np.float32) / 255
    return np.clip(b.astype(np.float32) + a.astype(np.float32) * (1 - k) + .5, 0, 255).astype(np.uint8)


class Parterre:
    """Un tapis de fleurs qui s'ouvre comme une vague. Chaque fleur : place, profondeur, espèce, retard."""

    def __init__(self, fleurs, n=26, y=1500, z=(1.1, 3.6), graine=1, ech=(.42, .78), x0=-260, x1=W + 260, pente_y=70):
        r = np.random.default_rng(graine)
        self.f = fleurs
        z_ = np.sort(r.uniform(*z, n))[::-1]
        self.q = [(r.uniform(x0, x1), y + pente_y * (2.2 - q) + r.uniform(-16, 16), q, int(r.integers(0, 9)), r.uniform(*ech), r.uniform(0, TAU)) for q in z_]

    def poser(self, img, cam, t, t0, duree=1.2, depuis=CX, vague=.0012, vent=.05, op=1.0, teinte=(1, 1, 1), ordre=None):
        for x, y, z, e, s, p in self.q:
            if ordre is not None and not ordre[0] <= z < ordre[1]:
                continue
            u = sat((t - t0 - vague * abs(x - depuis) - .12 * math.sin(p)) / duree)
            if u <= 0:
                continue
            X, Y_, k = cam.point(x, y, z)
            if -160 < X < W + 160 and Y_ < H + 700:
                self.f.poser(img, X, Y_, e, u, s * k * 2.1 / z ** .8, vent * math.sin(1.4 * t + p + x / 260), op, teinte)


class Graines:
    """Graines à aigrette emportées par le vent."""

    def __init__(self, n=34, graine=1, c=("FFFFFF", "E8E4D0")):
        d = Dessin(90, 120)
        for a in np.linspace(-2.75, -.39, 11):
            d.ligne([(45, 62), (45 + 40 * math.cos(a), 62 + 44 * math.sin(a))]).trait(2.2)
            d.rond(45 + 40 * math.cos(a), 62 + 44 * math.sin(a), 3.4).plein()
        d.ligne([(45, 62), (45, 104)]).trait(2.2)
        d.rond(45, 108, 4.5, 9).plein()
        self.im = decoupe(d.alpha(), *c, bord=None, ombre=(0, 3, 4, .3), relief=.1, grain=0)
        r = np.random.default_rng(graine)
        self.x, self.y, self.z, self.p = r.uniform(-200, W + 200, n), r.uniform(200, H - 100, n), r.uniform(1.0, 3.2, n), r.uniform(0, TAU, n)

    def poser(self, img, cam, t, t0=0.0, op=1.0, vent=150):
        v = t - t0
        if v <= 0:
            return
        for i in range(len(self.x)):
            a = sat(v / .8 - .3 * math.sin(self.p[i]))
            x = (self.x[i] + vent * v / self.z[i] * (.8 + .3 * math.sin(self.p[i])) + 300) % (W + 600) - 300
            y = self.y[i] - 46 * v / self.z[i] + 40 * math.sin(.9 * t + self.p[i])
            X, Y_, k = cam.point(x, y, self.z[i])
            poser_libre(img, self.im, X, Y_, 1.15 * k / self.z[i] ** .6, .35 * math.sin(1.2 * t + 2 * self.p[i]) + .25, op * a)


class Algues:
    """Forêt d'algues : lanières de papier ancrées au fond, bercées par le courant."""

    def __init__(self, n=14, y=1900, graine=1, h=(420, 1050), couleurs=(("3FA88A", "0F4A4C"), ("7ABF6A", "1F5A44"), ("C87A8A", "5A2444")), z=(1.0, 3.8)):
        r = np.random.default_rng(graine)
        self.im = []
        for k in range(6):
            H_ = 900
            d = Dessin(260, H_ + 20)
            s = np.linspace(0, 1, 44)
            cx = 130 + 34 * np.sin(s * (4.2 + .4 * k) + k)
            e = (24 if k % 2 else 15) * np.sin(np.pi * np.clip(s * .93 + .05, 0, 1)) ** .55 * (1.15 - .55 * s)
            y_ = H_ - s * (H_ - 20)
            if k % 2:                                                                    # laminaire : ruban aux bords ondés
                e = e * (1 + .22 * np.sin(s * 46))
                d.courbe(np.vstack([np.column_stack([cx - e, y_]), np.column_stack([cx + e, y_])[::-1]]), True, .4).plein()
            else:                                                                        # tige à petites feuilles
                d.courbe(np.column_stack([cx, y_])).trait(7)
                for i in range(3, 42, 2):
                    for q in (-1, 1):
                        V.feuille(d.c, cx[i], y_[i], 62 * (1.1 - .6 * s[i]), -math.pi / 2 + q * .85, .30)
                        d.c.fill()
            a, b = couleurs[k % len(couleurs)]
            self.im.append(decoupe(d.alpha(), a, b, bord=("D8FFF0", .45, 2.5), ombre=(4, 6, 9, .35), relief=.2))
        z_ = np.sort(r.uniform(*z, n))[::-1]
        self.q = [(r.uniform(-260, W + 260), y + r.uniform(-20, 60) + 60 * (2 - q), q, int(r.integers(0, 6)), r.uniform(*h) / 900, r.uniform(0, TAU)) for q in z_]

    def poser(self, img, cam, t, op=1.0, teinte=(1, 1, 1), force=1.0, ordre=None):
        for x, y, z, k, s, p in self.q:
            if ordre is not None and not ordre[0] <= z < ordre[1]:
                continue
            X, Y_, e = cam.point(x, y, z)
            if -240 < X < W + 240:
                q = sat((z - 1) / 3)
                pencher(img, self.im[k], X, Y_, s * e * 1.7 / z ** .6, force * (.10 * math.sin(.9 * t + p + x / 300) + .05 * math.sin(1.9 * t + 2 * p)), op, ay=.985, teinte=tuple(np.float32(teinte) * (1 - .25 * q)))


# ---------------------------------------------------------------- eau
def cascade(img, x0, x1, y0, y1, t, op=1.0, vit=1.0, c="EAFBFF", graine=0, monte=False, n=None):
    """Nappe d'eau qui tombe (ou qui monte) : des filets parallèles, brisés, qui défilent. Bords irréguliers, embruns au pied."""
    n = n or max(int((x1 - x0) / 13), 4)
    r = np.random.default_rng(graine)
    X = x0 + (x1 - x0) * (np.arange(n) + r.uniform(.1, .9, n)) / n
    d = Dessin(W // 2, H // 2)
    L = y1 - y0
    for i in range(n):
        v = (420 + 380 * r.random()) * vit
        k = int(3 + L / 260)
        q0 = r.random(k)
        l_ = r.uniform(60, 190, k)
        for q, l in zip(q0, l_):
            u = (q + t * v / (L + 200)) % 1.0
            u = 1 - u if monte else u
            y = y0 - 100 + u * (L + 200)
            a, b = max(y - l / 2, y0), min(y + l / 2, y1)
            if b - a > 6:
                d.c.set_source_rgba(1, 1, 1, .34 + .5 * q)
                d.ligne([(X[i] / 2, a / 2), ((X[i] + 5 * math.sin(3 * t + i)) / 2, b / 2)]).trait(1.2 + 2.6 * (l / 190))
    N.ajouter(img, cv2.GaussianBlur(d.alpha(), (0, 0), .8)[..., None] * col(c), op, True)


class Jaillissement:
    """Gouttes projetées : gerbe balistique depuis un point ou une ligne, à l'instant tk."""

    def __init__(self, n=90, graine=1, c="F2FEFF", plein=False):
        """plein : éclats opaques (terre, cailloux) au lieu de gouttes lumineuses."""
        r = np.random.default_rng(graine)
        self.r, self.c, self.plein = r.uniform(0, 1, (n, 5)), col(c), plein

    def poser(self, img, t, tk, x0, x1, y, force=1.0, haut=900, op=1.0, y_eau=None):
        v = t - tk
        if v < 0 or v > 2.4:
            return
        q = self.r
        T_ = v - .25 * q[:, 4]
        vx, vy = (q[:, 1] - .5) * 520 * force, -(.45 + .75 * q[:, 2]) * haut * force
        X = x0 + (x1 - x0) * q[:, 0] + vx * T_
        Y_ = y + vy * T_ + 1150 * T_ ** 2
        ok = (T_ > 0) & (Y_ < (y_eau if y_eau is not None else y) + 40)
        if not ok.any():
            return
        s = (2.0 + 6.5 * q[:, 3] ** 3)
        a = np.clip(1.5 - T_ / 1.3, 0, 1) * op
        if self.plein:
            q_ = self.c[None] * (.55 + .65 * q[:, 1:2])
            N.semer(img, np.column_stack([X, Y_, s * 1.1, q_, np.minimum(a * 1.4, 1)])[ok].astype(np.float32), 2)
            return
        P = np.column_stack([X, Y_, s, np.tile(self.c, (len(X), 1)), a])[ok].astype(np.float32)
        N.semer(img, P, 0)
        P[:, 2] *= 3.2
        P[:, 6] *= .16
        N.semer(img, P, 0)


def ronds_eau(img, x, y, t, tk, R=260, aplati=.26, c="FFFFFF", op=.8, n=3, duree=1.9, y0=None):
    """Cercles qui s'élargissent sur l'eau depuis (x, y), à partir de l'instant tk."""
    d, vu = Dessin(W // 2, H // 2), False
    if y0 is not None:
        d.c.rectangle(0, y0 / 2, W // 2, H // 2)
        d.c.clip()
    for k in range(n):
        u = (t - tk - .24 * k) / duree
        if 0 < u < 1:
            vu = True
            q = R * sortie(u, 1.8) * (1 - .16 * k)
            d.c.set_source_rgba(1, 1, 1, (1 - u) ** 1.2 * min(8 * u, 1))
            d.rond(x / 2, y / 2, max(q / 2, 1), max(q * aplati / 2, .6)).trait(1.0 + 1.6 * u)
    if vu:
        N.ajouter(img, d.alpha()[..., None] * col(c), op, True)


class Lampions:
    """Petites lampes posées sur l'eau, qui dérivent avec leur reflet."""

    def __init__(self, n=14, graine=1, z=(1.6, 7.0), x=(-500, W + 500)):
        d = Dessin(170, 120)
        d.courbe([(14, 62), (40, 104), (130, 104), (156, 62), (85, 74)], True, .4).plein()
        self.im = decoupe(d.alpha(), "E8A05A", "8A4A26", bord=("FFE8B8", .8, 3), ombre=(0, 5, 8, .4), relief=.3)
        r = np.random.default_rng(graine)
        self.q = [(r.uniform(*x), z_, r.uniform(0, TAU), r.uniform(.75, 1.15)) for z_ in np.sort(r.uniform(*z, n))[::-1]]

    def poser(self, img, cam, t, yh, haut=880, op=1.0, vers=CX):
        """yh : horizon ; haut : hauteur de la caméra au-dessus de l'eau (px à z = 1)."""
        for x, z, p, s in self.q:
            e = z - cam.z
            if e < .35:
                continue
            k = 1 / e
            X = CX + (x + 40 * math.sin(.3 * t + p) - CX - cam.x) * k
            Y_ = yh + haut * k + 5 * k * math.sin(1.3 * t + p)
            if -120 < X < W + 120 and Y_ < H + 90:
                f = 1 + .12 * math.sin(9 * t + 5 * p) + .08 * math.sin(14.7 * t + p)
                a = op * sat((e - .35) * 3)
                q = 1.15 * s * k
                lueurs(img, [(X, Y_ - 62 * q, 260 * q * f, "FFB45A", (.30 + .34 * min(1.6 * k, 1)) * a)]
                       + [(X + 8 * q * math.sin(5 * t + j + p), Y_ + (34 + 40 * j) * q, (60 - 8 * j) * q, "FF9A4A", .30 * a * (1 - .16 * j)) for j in range(5)])
                poser_libre(img, self.im, X, Y_, q, .05 * math.sin(1.1 * t + p), a, ay=.62)
                N.semer(img, np.float32([[X, Y_ - 62 * q, 13 * q * f, *col("FFF2C8"), a], [X, Y_ - 78 * q, 8 * q * f, *col("FFE09A"), .9 * a]]), 0)


# ---------------------------------------------------------------- animaux (à partir du cinquième jour)
class Papillons:
    """Papillons de papier : deux ailes qui battent, vol en boucles."""

    def __init__(self, n=8, graine=1, couleurs=(("FFC46A", "D8662E"), ("9AD8FF", "3A78D0"), ("F4A8D8", "A83C98"), ("FFF0A8", "E0A030"))):
        self.im = []
        for a, b in couleurs:
            d = Dessin(150, 170)
            c = d.c
            d.courbe([(8, 84), (40, 14), (128, 10), (132, 62), (70, 88)], True, .5).plein()
            d.courbe([(8, 90), (66, 92), (104, 124), (76, 162), (26, 138)], True, .5).plein()
            t = decoupe(d.alpha(), a, b, bord=("FFFFFF", .8, 4), ombre=(0, 4, 6, .3), relief=.2)
            d = Dessin(150, 170)
            for x, y, r in ((98, 38, 13), (110, 58, 7), (72, 124, 10)):
                d.rond(x, y, r).plein()
            t = _sur(t, decoupe(d.alpha(), melange(b, "000000", .45), melange(b, "000000", .6), bord=None, ombre=None, relief=0))
            self.im.append(t)
        d = Dessin(40, 150)
        d.rond(20, 84, 8, 46).plein()
        d.rond(20, 32, 9).plein()
        for s in (-1, 1):
            d.courbe([(20, 26), (20 + 10 * s, 10), (20 + 16 * s, 4)]).trait(2)
        self.corps = decoupe(d.alpha(), "3A2A24", "1A100E", bord=("FFE8C8", .4, 2), ombre=None)
        r = np.random.default_rng(graine)
        self.q = [(r.uniform(60, W - 60), r.uniform(0, 1), r.uniform(0, TAU), r.uniform(.30, .62), int(r.integers(0, len(couleurs))), r.uniform(.8, 1.25)) for _ in range(n)]

    def poser(self, img, t, y0=700, y1=1500, op=1.0, t0=-9, ech=1.0):
        for x, v, p, s, c, w in self.q:
            a = sat((t - t0 - .5 * (1 + math.sin(p))) / .7)
            if a <= 0:
                continue
            X = x + 170 * math.sin(.55 * w * t + p) + 60 * math.sin(1.7 * w * t + 2 * p)
            Y_ = mix(y0, y1, v) + 90 * math.sin(.8 * w * t + 1.7 * p) + 22 * math.sin(5 * w * t + p)
            dx = 170 * .55 * math.cos(.55 * w * t + p) + 60 * 1.7 * math.cos(1.7 * w * t + 2 * p)
            rot = .25 + .25 * math.tanh(dx / 90)
            b = abs(math.sin(9.5 * w * t + p))
            q = s * ech * .62
            for sx in (1, -1):
                poser_libre(img, self.im[c], X, Y_, q, rot, op * a, ax=.05, ay=.52, sx=sx * (.18 + .82 * b))
            poser_libre(img, self.corps, X, Y_, q * .8, rot, op * a)


class Meduses:
    """Méduses : l'ombrelle se contracte et pousse, les filaments suivent."""

    def __init__(self, n=5, graine=1, m=22, couleurs=(("FFC0E0", "9A4AB0"), ("BDF4FF", "3A7AC8"))):
        self.m = m
        self.im = []
        for a, b in couleurs:
            L = []
            for i in range(m):
                q = .5 - .5 * math.cos(TAU * i / m)                                      # 0 ouverte, 1 contractée
                w, h = 300, 520
                d = Dessin(w, h)
                for j in range(9):
                    x0 = 150 + (j - 4) * mix(24, 16, q)
                    s = np.linspace(0, 1, 16)
                    lx = x0 + (14 + 20 * s) * np.sin(s * 5.5 - TAU * i / m + .7 * j) + (j - 4) * 7 * s * (1 - .7 * q)
                    d.courbe(np.column_stack([lx, 128 + s * (290 + 50 * math.sin(j * 1.9))])).trait(4.4 if j % 2 else 8)
                t = decoupe(d.alpha(), melange(a, "FFFFFF", .25), b, bord=("FFFFFF", .5, 2), ombre=None, opaque=.78)
                d = Dessin(w, h)
                R, H_ = mix(116, 88, q), mix(94, 122, q)
                u = np.linspace(math.pi, TAU, 26)
                P = np.column_stack([150 + R * np.cos(u), 140 + H_ * np.sin(u)])
                f = np.linspace(1, -1, 13)
                bas = np.column_stack([150 + R * f, 140 + 9 * np.abs(np.sin(f * math.pi * 3)) + 8 * (1 - f ** 2)])
                d.ligne(np.vstack([P, bas]), True).plein()
                t = _sur(t, decoupe(d.alpha(), a, b, bord=("FFFFFF", .9, 4), ombre=(0, 7, 10, .3), relief=.35, opaque=.90))
                d = Dessin(w, h)
                for j in (-2, -1, 0, 1, 2):
                    d.courbe([(150 + j * R * .36, 138), (150 + j * R * .30, 140 - H_ * .6), (150 + j * R * .06, 140 - H_ * .93)]).trait(3)
                t = _sur(t, decoupe(d.alpha(), "FFFFFF", a, bord=None, ombre=None, relief=0, opaque=.6))
                L.append(t)
            self.im.append(L)
        r = np.random.default_rng(graine)
        self.q = [(r.uniform(60, W - 60), r.uniform(0, 1), r.uniform(1.5, 3.8), r.uniform(0, 1), int(r.integers(0, len(couleurs))), r.uniform(0, TAU)) for _ in range(n)]
        self.q.sort(key=lambda e: -e[2])

    def poser(self, img, cam, t, y0=500, y1=1500, op=1.0, teinte=(1, 1, 1)):
        for x, v, z, p, c, a in self.q:
            f = t * .42 + p
            y = mix(y0, y1, v) - 60 * t / z * 1.6 - 22 * math.sin(TAU * f - .6)
            X, Y_, k = cam.point(x + 30 * math.sin(.4 * t + a), y, z)
            lueurs(img, [(X, Y_ - 40 * k, 260 * k / z ** .6, ("E89AE8", "9AE0FF")[c % 2], .30 * op)])
            poser_libre(img, self.im[c][int(f * self.m) % self.m], X, Y_, 1.9 * k / z ** .6, .18 * math.sin(.5 * t + a), op, teinte=teinte, ay=.28)


class Nageur:
    """Tortue de mer ou raie, vue de dessus de trois quarts ; m images de nage. Avance vers la droite de la texture."""

    def __init__(self, genre="tortue", L=420, c=None, m=24):
        self.m = m
        self.im = [getattr(self, "_" + genre)(L, TAU * i / m, c) for i in range(m)]

    @staticmethod
    def _d(w, h, fn, a, b, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **dict(dict(bord=("F4FFE8", .7, 3), ombre=(0, 8, 12, .35), relief=.28), **o))

    def _tortue(self, L, ph, c):
        c = c or ("A8C86A", "3E6A3A", "E0B060", "7A5228")
        w, h, x, y = int(L * 1.5), int(L * 1.5), L * .72, L * .75
        s = math.sin(ph)
        q = math.sin(ph - .9)

        def pattes(d):
            for v in (-1, 1):                                                            # grandes nageoires avant, petites arrière
                a = v * (1.05 + .62 * s)
                bx, by = x + .20 * L, y + v * .20 * L
                ex, ey = bx + .10 * L - .30 * L * abs(math.sin(a)) * .6, by + v * .46 * L * math.cos(.55 * s)
                d.courbe([(bx - .06 * L, by), (mix(bx, ex, .55) + .11 * L, mix(by, ey, .55)), (ex, ey), (mix(bx, ex, .5) - .09 * L, mix(by, ey, .5))], True, .5).plein()
                bx, by = x - .26 * L, y + v * .17 * L
                ex, ey = bx - .17 * L, by + v * (.12 + .06 * q) * L
                d.courbe([(bx, by - .04 * L), (ex, ey), (bx + .08 * L, by + .05 * L)], True, .5).plein()
            d.courbe([(x + .28 * L, y - .07 * L), (x + .44 * L, y - .085 * L), (x + .53 * L, y), (x + .44 * L, y + .085 * L), (x + .28 * L, y + .07 * L)], True, .5).plein()
        t = self._d(w, h, pattes, c[0], c[1])
        t = _sur(t, self._d(w, h, lambda d: d.courbe([(x + .32 * L, y), (x + .16 * L, y - .23 * L), (x - .14 * L, y - .25 * L), (x - .37 * L, y), (x - .14 * L, y + .25 * L), (x + .16 * L, y + .23 * L)], True, .55).plein(), c[2], c[3]))

        def ecailles(d):
            for i, (dx, r) in enumerate(((.17, .072), (.0, .088), (-.17, .076))):
                P = [(x + (dx + r * math.cos(a)) * L, y + r * 1.1 * math.sin(a) * L) for a in np.linspace(0, TAU, 7)[:-1]]
                d.ligne(P, True).plein()
                for v in (-1, 1):
                    P = [(x + (dx + .03 + .062 * math.cos(a)) * L, y + (v * .163 + .055 * math.sin(a)) * L) for a in np.linspace(.3, TAU + .3, 7)[:-1]]
                    d.ligne(P, True).plein()
        t = _sur(t, self._d(w, h, ecailles, "FFE09A", c[3], bord=("FFF4C8", .5, 2), ombre=(0, 2, 3, .4)))
        return _sur(t, self._d(w, h, lambda d: [d.rond(x + .45 * L, y + v * .045 * L, .014 * L).plein() for v in (-1, 1)], "1A1410", "1A1410", bord=None, ombre=None))

    def _raie(self, L, ph, c):
        c = c or ("6A86C8", "1E2C62")
        w, h, x, y = int(L * 1.6), int(L * 1.7), L * .86, L * .85
        s = math.sin(ph)
        e = .62 + .16 * math.cos(ph)                                                     # envergure apparente
        k = .10 * s
        P = [(x + .46 * L, y - .05 * L), (x + .20 * L, y - .22 * L), (x + (-.08 + k) * L, y - e * L), (x - .16 * L, y - .20 * L), (x - .30 * L, y - .03 * L),
             (x - .30 * L, y + .03 * L), (x - .16 * L, y + .20 * L), (x + (-.08 + k) * L, y + e * L), (x + .20 * L, y + .22 * L), (x + .46 * L, y + .05 * L)]

        def corps(d):
            d.courbe(P, True, .42).plein()
            for v in (-1, 1):
                d.courbe([(x + .40 * L, y + v * .04 * L), (x + .56 * L, y + v * .09 * L), (x + .54 * L, y + v * .03 * L)], True, .4).plein()
            u = np.linspace(0, 1, 14)
            d.courbe(np.column_stack([x - .28 * L - .52 * L * u, y + .05 * L * np.sin(5 * u - ph) * u])).trait(.020 * L)
        t = self._d(w, h, corps, c[0], c[1], bord=("CFE4FF", .8, 4))

        def taches(d):
            for dx, dy, r in ((.14, .10, .030), (.02, .20, .024), (-.06, .32, .020), (.05, .06, .018), (-.10, .14, .022), (.18, .17, .014)):
                for v in (-1, 1):
                    d.rond(x + dx * L, y + v * dy * L, r * L).plein()
        return _sur(t, self._d(w, h, taches, "DCEBFF", "9AB8F0", bord=None, ombre=None, relief=0))

    def poser(self, img, x, y, t, ech=1.0, rot=0.0, op=1.0, vit=.55, teinte=(1, 1, 1), sx=1.0, ph=0.0):
        poser_libre(img, self.im[int((t * vit + ph) * self.m) % self.m], x, y, ech, rot, op, teinte=teinte, sx=sx)


class Tortue:
    """Tortue de terre, de profil, qui marche ; m images."""

    def __init__(self, L=260, m=16, c=("B8A05A", "5A4A26", "8AA05A", "3E5230")):
        self.m, self.im = m, []
        for i in range(m):
            ph = TAU * i / m
            w, h = int(1.5 * L), int(1.0 * L)
            x, y = .70 * L, .86 * L

            def pattes(d, s=0):
                for k, (dx, q) in enumerate(((.26, 0), (-.24, math.pi)) if s == 0 else ((.20, math.pi), (-.30, 0))):
                    a = math.sin(ph + q)
                    lv = max(math.cos(ph + q), 0) * .05
                    d.courbe([(x + (dx - .07) * L, y - .26 * L), (x + (dx + .07) * L, y - .26 * L), (x + (dx + .07 + .09 * a) * L, y - lv * L), (x + (dx - .06 + .09 * a) * L, y - lv * L)], True, .3).plein()
            g = lambda fn, a, b, **o: Nageur._d(w, h, fn, a, b, **o)
            t = g(lambda d: pattes(d, 1), melange(c[2], "000000", .30), melange(c[3], "000000", .30))
            t = _sur(t, g(lambda d: (pattes(d, 0), d.courbe([(x + .28 * L, y - .30 * L), (x + .44 * L, y - .50 * L), (x + .60 * L, y - .50 * L + 6 * math.sin(ph)), (x + .62 * L, y - .38 * L), (x + .46 * L, y - .32 * L), (x + .34 * L, y - .18 * L)], True, .5).plein(),
                                     d.courbe([(x - .36 * L, y - .22 * L), (x - .52 * L, y - .14 * L), (x - .36 * L, y - .16 * L)], True, .4).plein()), c[2], c[3]))
            t = _sur(t, g(lambda d: d.courbe([(x + .40 * L, y - .20 * L), (x + .30 * L, y - .50 * L), (x + .02 * L, y - .66 * L), (x - .28 * L, y - .52 * L), (x - .42 * L, y - .20 * L)], True, .45).plein(), c[0], c[1]))

            def plaques(d):
                for dx, dy, r in ((.02, .46, .115), (.20, .38, .085), (-.17, .38, .095), (.31, .27, .055), (-.31, .27, .060), (.02, .28, .075)):
                    d.ligne([(x + (dx + r * math.cos(a)) * L, y - (dy - r * .86 * math.sin(a)) * L) for a in np.linspace(.5, TAU + .5, 7)[:-1]], True).plein()
            t = _sur(t, g(plaques, "F2DC92", c[0], bord=("FFF4C8", .5, 2), ombre=(0, 2, 3, .4)))
            self.im.append(_sur(t, g(lambda d: d.rond(x + .55 * L, y - .455 * L + 4 * math.sin(ph), .016 * L).plein(), "14100C", "14100C", bord=None, ombre=None)))

    def poser(self, img, x, y, t, ech=1.0, op=1.0, vit=.7, teinte=(1, 1, 1), sx=1.0):
        """(x, y) : sol sous le milieu du corps."""
        poser_libre(img, self.im[int(t * vit * self.m) % self.m], x, y, ech, 0, op, teinte=teinte, ax=.70 / 1.5, ay=.86, sx=sx)


# ---------------------------------------------------------------- lumière, étincelles, feuilles volantes
def _h(k, s):
    """Hasard stable par numéro : même étincelle, même chemin, quelle que soit l'image calculée."""
    v = np.sin(np.asarray(k, np.float64) * 12.9898 + s * 78.233) * 43758.5453
    return v - np.floor(v)


def trainee(img, f, t, debit=40, vie=1.2, c="FFD890", taille=2.4, v=(0, 24), disp=36, op=1.0, graine=1, t0=-1e9, t1=1e9, halo_=.22, tour=0.0, plein=False):
    """Une source qui bouge laisse des étincelles derrière elle. f(t) → (x, y). v : vitesse de chute (px/s) ; disp : dispersion ; c : couleur ou liste de couleurs.
    plein : paillettes opaques, pour un fond clair où la lumière ne se verrait pas."""
    k = np.arange(math.ceil((t - vie) * debit), math.floor(t * debit) + 1)
    tb = k / debit
    ok = (tb >= t0) & (tb <= t1)
    k, tb = k[ok], tb[ok]
    if not len(k) or op <= .01:
        return
    P = np.array([f(float(q)) for q in tb], np.float64)
    a = np.clip((t - tb) / vie, 0, 1)
    r1, r2, r3, r4 = (_h(k, graine + q) for q in (.1, .37, .71, .93))
    an = TAU * r1 + tour * a
    q = disp * (.25 + r2) * sortie_np(a)
    X, Y_ = P[:, 0] + q * np.cos(an) + v[0] * a * vie, P[:, 1] + q * np.sin(an) + v[1] * a * vie
    s = taille * (.5 + 1.2 * r3) * (1 - a) ** .5
    al = op * np.clip(a * 12, 0, 1) * (1 - a) ** 1.2 * (.55 + .45 * np.sin(TAU * (2.2 * a * vie * (1 + r4) + r4)))
    C = np.array([col(q) for q in (c if isinstance(c, (list, tuple)) else [c])], np.float32)
    C = C[(r4 * 997).astype(int) % len(C)]
    P = np.column_stack([X, Y_, s, C, al]).astype(np.float32)
    if plein:
        N.semer(img, P, 2)
        return
    N.semer(img, P, 0)
    if halo_ > 0:
        P[:, 2] *= 4.2
        P[:, 6] *= halo_
        N.semer(img, P, 0)


def sortie_np(a, p=2.2):
    return 1 - (1 - np.clip(a, 0, 1)) ** p


def envol(img, t, x0, x1, y0, haut=900, n=70, vie=4.0, c="FFD890", taille=2.4, spirale=60, op=1.0, graine=1, vers=None, plein=False):
    """Des grains de lumière montent en spirale depuis une bande [x0, x1] à la hauteur y0. vers : (x, y) où ils se rejoignent."""
    k = np.arange(n)
    r1, r2, r3, r4 = (_h(k, graine + q) for q in (.13, .41, .77, .97))
    a = (t / (vie * (.7 + .6 * r2)) + r1) % 1.0
    X = x0 + (x1 - x0) * r3 + spirale * np.sin(TAU * (1.4 * a + r4)) * (.3 + a)
    Y_ = y0 - haut * a ** 1.1
    if vers is not None:
        q = a ** 1.8
        X, Y_ = X * (1 - q) + vers[0] * q, Y_ * (1 - q) + vers[1] * q
    al = op * np.sin(np.pi * np.clip(a, 0, 1)) ** .7 * (.55 + .45 * np.sin(TAU * (3 * a + r4)))
    C = np.array([col(q) for q in (c if isinstance(c, (list, tuple)) else [c])], np.float32)[(r4 * 997).astype(int) % (len(c) if isinstance(c, (list, tuple)) else 1)]
    P = np.column_stack([X, Y_, taille * (.5 + 1.3 * r2), C, al]).astype(np.float32)
    if plein:
        N.semer(img, P, 2)
        return
    N.semer(img, P, 0)
    P[:, 2] *= 4.2
    P[:, 6] *= .22
    N.semer(img, P, 0)


def ombres_lanterne(img, fx, fy, ang, t, force=.20, n=7, y0=0, y1=H):
    """Les montants de la lanterne projettent des bandes d'ombre qui balaient les murs quand elle se balance."""
    h, w = H // 8, W // 8
    x = np.arange(w, dtype=np.float32) * 8 + 4 - fx
    y = (np.arange(h, dtype=np.float32) * 8 + 4 - fy)[:, None]
    r = np.sqrt(x * x + y * y)
    th = np.arctan2(y, x)
    b = .5 + .5 * np.cos(n * (th - 1.6 * ang + .05 * math.sin(.7 * t)))
    b = np.clip((b - .62) / .30, 0, 1)
    m = 1 - force * b * np.clip((r - 150) / 260, 0, 1) * np.clip(1.25 - r / 1900, .25, 1)
    if y0 > 0 or y1 < H:
        yy = (np.arange(h, dtype=np.float32) * 8 + 4)[:, None]
        m = 1 - (1 - m) * np.clip((yy - y0) / 60, 0, 1) * np.clip((y1 - yy) / 60, 0, 1)
    img *= cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]


def lueur_mouvante(img, t, c="FFF2D0", force=.16, ech=.006, vit=.35, y0=0, y1=H, graine=71):
    """Caustiques : un filet de lumière qui ondule, sous l'eau ou au plafond d'une grotte."""
    a, b = max(int(y0) // 4, 0), min(int(y1), H) // 4
    N.graine(graine)
    n = N.bruit(W // 4, b - a, 1 + t * vit * .4, a * ech, ech, ech * 1.7, t * vit, 2, .5, 0, .8)
    n2 = N.bruit(W // 4, b - a, 9 - t * vit * .3, 4 + a * ech, ech * 1.3, ech * 2.1, 5 + t * vit * .8, 2, .5, 0, .8)
    N.graine(7)
    m = np.clip(1 - np.abs(n + n2) * 5.5, 0, 1) ** 2.4
    q = np.linspace(0, 1, b - a, dtype=np.float32)[:, None]
    m *= np.clip(q * 5, 0, 1) * np.clip((1 - q) * 5, 0, 1)
    z = img[a * 4:b * 4]
    z += cv2.resize((m * force).astype(np.float32), (W, (b - a) * 4), interpolation=cv2.INTER_LINEAR)[..., None] * col(c)


class Pages:
    """Feuilles volantes : elles sortent d'un livre, tournent sur elles-mêmes et montent en spirale. Lignes neutres, sans écriture imitée."""

    def __init__(self, c0="F6E6C0", c1="C8A468", trait="8A6A40", graine=1, lisere="FFF8E0"):
        self.im = []
        for k in range(4):
            d = Dessin(190, 240)
            b = (10, -8, 16, -14)[k]
            P = [(24, 26 + b), (95, 14 - b), (166, 30 + b), (170, 120), (162, 212 - b), (92, 226 + b), (22, 210 - b), (28, 118)]
            d.courbe(P, True, .28).plein()
            t = decoupe(d.alpha(), c0, c1, bord=(lisere, .8, 3), ombre=(0, 6, 9, .35), relief=.18, graine=graine + k)
            d = Dessin(190, 240)
            for i in range(8):
                y = 58 + 18 * i
                d.courbe([(44, y + .3 * b), (95, y - .3 * b), ((146, 128, 146, 112)[i % 4], y + .3 * b)]).trait(3.4)
            t = _sur(t, decoupe(d.alpha() * .62, trait, trait, bord=None, ombre=None, relief=0, grain=0))
            self.im.append(t)
        self.g = graine

    def poser(self, img, t, x0, y0, t0=-20.0, haut=1000, larg=230, pas_s=.55, vie=4.2, ech=.42, op=1.0, sens=1, teinte=(1, 1, 1)):
        for k in range(max(math.ceil((t - vie - max(t0, -20)) / pas_s), 0), math.floor((t - max(t0, -20)) / pas_s) + 1):
            a = (t - max(t0, -20) - k * pas_s) / vie
            if not 0 < a < 1:
                continue
            r = [float(_h(k, self.g + q)) for q in (.2, .45, .8)]
            q = TAU * (r[0] + sens * 1.15 * a)
            x = x0 + larg * (.18 + .95 * a) * math.cos(q) + 60 * (r[1] - .5)
            y = y0 - haut * a ** 1.15 + .22 * larg * math.sin(q)
            e = ech * (.75 + .5 * r[2]) * (.55 + .45 * min(a * 4, 1))
            poser_libre(img, self.im[k % 4], x, y, e, .5 * math.sin(2.1 * t + 6 * r[0]) + .6 * (r[1] - .5), op * min(a * 7, 1) * min((1 - a) * 3.2, 1),
                        teinte=teinte, sx=(.28 + .72 * abs(math.cos(1.9 * t + 7 * r[1]))) * (1 if r[2] > .5 else -1))


def filets(img, sources, t, y1, c="FFD9A0", op=.8, debit=26, etale=26, g=1300, taille=2.2, graine=1):
    """Sable (ou poussière) qui coule du plafond en filets : sources = [(x, y0, force)…]."""
    for i, (x, y0, f) in enumerate(sources):
        T_ = math.sqrt(max(2 * (y1 - y0) / g, .01))
        n = int(debit * T_ * f * 3)
        k = np.arange(n)
        a = (t / T_ + _h(k, graine + i + .1)) % 1.0
        r = _h(k, graine + i + .6) - .5
        Y_ = y0 + (y1 - y0) * a ** 2
        X = x + r * etale * (.2 + a) + 5 * np.sin(2.1 * t + 9 * r)
        P = np.column_stack([X, Y_, taille * (.6 + .8 * _h(k, graine + i + .3)), np.tile(col(c), (n, 1)), op * f * np.clip(1.4 - a, 0, 1) * .8]).astype(np.float32)
        N.semer(img, P, 0)
        pied = _h(np.arange(16), graine + i + .9)                                       # petit nuage au pied
        lueurs(img, [(x + 60 * (pied[j] - .5) + 14 * math.sin(3 * t + j), y1 - 10 - 26 * ((t * .8 + pied[j]) % 1), 26 + 40 * ((t * .8 + pied[j]) % 1), c, .10 * op * f * (1 - (t * .8 + pied[j]) % 1)) for j in range(6)])


# ---------------------------------------------------------------- premier plan qui bouge
class Touffes:
    """Touffes d'herbe (ou de roseaux) une par une : chacune plie dans le vent, le vent passe en vagues."""

    def __init__(self, n=22, y=1900, z=(.95, 1.8), graine=1, c0="6E9A54", c1="1E4630", h=(90, 230), ech=(.8, 1.5), bord=("FFF6D0", .45, 2.5), roseaux=False, x=(-120, W + 120), fleurs=None, etage=260):
        r = np.random.default_rng(graine)
        self.im = []
        for k in range(6):
            d = Dessin(460, 420)
            d.c.translate(90, 0)
            V.herbe(d, np.full(280, 410.0), 34 if not roseaux else 9, (min(h[0], 340), min(h[1], 372)), 60 + graine + k, .10, 0, not roseaux)
            if roseaux:
                for q in range(2):
                    x_, h_ = 96 + 88 * q + r.uniform(-20, 20), r.uniform(290, 385)
                    d.ligne([(x_, 412), (x_ + 10, 412 - h_)]).trait(3)
                    d.ligne([(x_ + 8.4, 412 - h_ * .84), (x_ + 9.8, 412 - h_ * .97)]).trait(11)
            t = decoupe(d.alpha(), c0, c1, y0=20, y1=412, bord=bord, ombre=(0, 4, 8, .3))
            if fleurs:
                d = Dessin(460, 420)
                for _ in range(5):
                    d.rond(r.uniform(140, 320), r.uniform(150, 300), r.uniform(6, 10)).plein()
                t = _sur(t, decoupe(d.alpha(), "FFFFFF", fleurs[k % len(fleurs)], bord=("FFFFFF", .6, 2), ombre=(0, 2, 4, .3), relief=.2))
            self.im.append(t)
        z_ = np.sort(r.uniform(*z, n))[::-1]
        m = (z[1] - z[0]) or 1
        self.q = [(x[0] + (x[1] - x[0]) * ((i * .618 + .1 * r.random()) % 1), y + etage * (1 - (q - z[0]) / m) + r.uniform(-14, 14), q, int(r.integers(0, 6)), r.uniform(*ech), r.uniform(0, TAU)) for i, q in enumerate(z_)]

    def poser(self, img, cam, t, op=1.0, teinte=(1, 1, 1), force=1.0, dy=0.0, haut=1.0, ordre=None, boucle=False):
        """boucle : une touffe qui sort d'un côté rentre de l'autre (la caméra peut avancer sans fin)."""
        for x, y, z, k, e, p in self.q:
            if ordre is not None and not ordre[0] <= z < ordre[1]:
                continue
            X, Y_, s = cam.point(x, y + dy, z)
            if boucle:
                X = (X + 280) % (W + 560) - 280
            if -260 < X < W + 260 and Y_ > -200:
                onde = math.sin(1.35 * t - X / 230 + .3 * p)
                pencher(img, self.im[k], X, Y_, e * s * 1.25 / z ** .5, force * (.13 * onde + .05 * math.sin(3.6 * t + p) + .05), op, ay=.975, teinte=teinte, haut=haut)


class Palmes:
    """Grandes palmes au premier plan, qui descendent d'un coin et se balancent : le regard passe dessous."""

    def __init__(self, c0="3E2014", c1="140806", graine=1, bord=("FFCE8A", .5, 3), n=4, L=760):
        r = np.random.default_rng(graine)
        self.im = []
        for k in range(3):
            w, h = int(L * 1.1), int(L * .75)
            d = Dessin(w, h)
            u = np.linspace(0, 1, 40)
            x, y = 20 + L * .98 * u, 90 + L * .42 * u ** 2.1
            d.courbe(np.column_stack([x, y])[::3]).trait(9)
            for i in range(2, 40):
                a = math.atan2(y[i] - y[i - 1], x[i] - x[i - 1])
                q = L * .30 * math.sin(math.pi * min(.12 + .86 * u[i], 1)) ** .7
                for s in (-1, 1):
                    V.feuille(d.c, x[i], y[i], q * r.uniform(.85, 1.1), a + s * (.95 - .45 * u[i]), .085)
                    d.c.fill()
            self.im.append(decoupe(d.alpha(), c0, c1, bord=bord, ombre=(0, 10, 16, .3), relief=.2))
        self.n, self.p = n, r.uniform(0, TAU, 8)

    def poser(self, img, t, x, y, sens=1, ech=1.0, op=1.0, teinte=(1, 1, 1), base=.25, ecart=.42):
        """(x, y) : point d'attache ; sens 1 : vers la droite, −1 : vers la gauche."""
        for k in range(self.n):
            a = base + ecart * (k - (self.n - 1) / 2) + .045 * math.sin(1.1 * t + self.p[k]) + .02 * math.sin(2.7 * t + 2 * self.p[k])
            poser_libre(img, self.im[k % 3], x, y, ech * (1 - .08 * (k % 2)), a * sens, op, teinte=teinte, ax=.02, ay=90 / self.im[0].shape[0], sx=sens)


class Tenture:
    """Rideau de papier plissé accroché en haut : le bas flotte dans l'air du soir."""

    def __init__(self, w=300, h=1000, c0="8A4A3A", c1="3A1A1C", bord=("FFD9A0", .7, 4), plis=6, motif=None):
        self.w, self.h = w, h
        d = Dessin(w + 40, h + 30)
        x = np.linspace(0, 1, 60)
        bas = h - 20 + 14 * np.sin(x * plis * math.pi)
        d.ligne([(20, 10)] + [(20 + w * u, b) for u, b in zip(x, bas)] + [(20 + w, 10)], True).plein()
        t = decoupe(d.alpha(), c0, c1, bord=bord, ombre=(8, 10, 18, .5), relief=.25).astype(np.float32)
        g = .80 + .26 * np.sin((np.arange(w + 40) - 20) / w * plis * TAU)[None, :, None] * np.linspace(.55, 1.1, h + 30)[:, None, None]
        t[..., :3] = np.minimum(t[..., :3] * g, t[..., 3:4])
        t = np.clip(t, 0, 255).astype(np.uint8)
        d = Dessin(w + 40, h + 30)
        for q in (h - 70, h - 88):
            d.ligne([(20 + w * u, q + 14 * math.sin(u * plis * math.pi)) for u in x]).trait(4)
        if motif:
            for k in range(plis):
                motif(d, 20 + w * (k + .5) / plis, h - 128)
        self.tex = _sur(t, decoupe(d.alpha() * (t[..., 3] / 255.).astype(np.float32), bord[0], melange(bord[0], c0, .4), bord=None, ombre=None, relief=0, grain=0))

    def poser(self, img, x, y, t, ech=1.0, sens=1, force=1.0, op=1.0, teinte=(1, 1, 1)):
        """(x, y) : coin du haut, côté mur."""
        h, w = self.tex.shape[:2]
        n, S = 12, []                                                                     # bandes horizontales décalées : le tissu ondule vraiment
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n
            f = lambda u: force * 46 * u ** 1.6 * (math.sin(1.25 * t - 2.6 * u) + .4 * math.sin(2.9 * t - 5 * u) + .7)
            a, b = int(u0 * h), min(int(u1 * h) + 1, h)
            p = (f(u1) - f(u0)) / max((b - a), 1)
            M = np.float32([[ech * sens, p * sens * 1.0, x + sens * f(u0) * 1.0], [0, ech, y + ech * a]])
            N.poser(img, np.ascontiguousarray(self.tex[a:b]), M, op, teinte)


class Plumes:
    """Quelques plumes qui descendent en se balançant (jamais avant les oiseaux du cinquième jour)."""

    def __init__(self, n=9, graine=1, couleurs=(("FFFFFF", "C8D4EC"), ("5A7ABA", "24407A"), ("E88A5A", "8A341E"))):
        self.im = []
        for a, b in couleurs:
            d = Dessin(220, 80)
            u = np.linspace(0, 1, 24)
            e = 24 * np.sin(np.pi * np.clip(u * .92 + .04, 0, 1)) ** .6
            y = 40 - 10 * np.sin(u * 2.6)
            d.courbe(np.vstack([np.column_stack([30 + 170 * u, y - e]), np.column_stack([30 + 170 * u, y + e * .8])[::-1]]), True, .4).plein()
            t = decoupe(d.alpha(), a, b, bord=("FFFFFF", .8, 2.5), ombre=(0, 4, 6, .3), relief=.2)
            d = Dessin(220, 80)
            d.courbe(np.column_stack([8 + 196 * u, 40 - 10 * np.sin(u * 2.6)])[::4]).trait(2.6)
            for q in (6, 10, 14, 18):
                d.ligne([(30 + 170 * u[q], y[q]), (30 + 170 * u[q] + 20, y[q] - 18)]).trait(1.4)
            self.im.append(_sur(t, decoupe(d.alpha() * .7, "FFFFFF", b, bord=None, ombre=None, relief=0, grain=0)))
        r = np.random.default_rng(graine)
        self.q = [(r.uniform(40, W - 40), r.uniform(0, 1), r.uniform(0, TAU), r.uniform(.35, .8), int(r.integers(0, len(couleurs))), r.uniform(.8, 1.3)) for _ in range(n)]

    def poser(self, img, t, op=1.0, vit=.16, y0=-120, y1=H + 120):
        for x, v, p, s, c, w in self.q:
            u = (v + vit * w * t) % 1.0
            b = math.sin(1.7 * w * t + p)
            poser_libre(img, self.im[c], x + 110 * b, y0 + (y1 - y0) * u - 26 * abs(b), s, .55 * math.cos(1.7 * w * t + p) + .3, op * min(8 * u, 1), sx=.5 + .5 * abs(math.cos(.9 * t + p)))


class Nenuphars:
    """Feuilles rondes sur l'eau et fleurs qui s'ouvrent."""

    def __init__(self, n=9, graine=1, c=("7A9A4A", "2E5230"), fleur=("FFE8F0", "E88AA8"), z=(1.3, 5.0), m=8, bord=("FFF6C8", .6, 3), x=(-160, W + 160)):
        r = np.random.default_rng(graine)
        self.m = m
        self.pads = []
        for k in range(3):
            d = Dessin(320, 130)
            a = np.linspace(.22 + k, TAU - .22 + k, 46)
            d.ligne([(160, 62)] + [(160 + 146 * math.cos(q), 62 + 50 * math.sin(q)) for q in a], True).plein()
            t = decoupe(d.alpha(), c[0], c[1], bord=bord, ombre=(0, 8, 10, .4), relief=.25)
            d = Dessin(320, 130)
            for q in a[4::6]:
                d.ligne([(160, 62), (160 + 126 * math.cos(q), 62 + 43 * math.sin(q))]).trait(2.2)
            self.pads.append(_sur(t, decoupe(d.alpha() * .5, bord[0], bord[0], bord=None, ombre=None, relief=0, grain=0)))
        self.fl = []
        for i in range(m):
            u = i / (m - 1)
            d = Dessin(240, 200)
            t = None
            for rang, (k, L, o) in enumerate(((9, 92, 1.0), (7, 84, .72), (5, 70, .40))):
                d = Dessin(240, 200)
                for j in range(k):
                    q = -math.pi / 2 + (j - (k - 1) / 2) / max((k - 1) / 2, 1) * mix(.30, 1.42, u) * o
                    V.feuille(d.c, 120, 150, L * mix(.72, 1, u), q, .21)
                    d.c.fill()
                p = decoupe(d.alpha(), melange(fleur[0], fleur[1], .35 - .12 * rang), melange(fleur[1], fleur[0], .15 * rang), bord=("FFFFFF", .8, 2.5), ombre=(0, 4, 6, .3), relief=.22)
                t = p if t is None else _sur(t, p)
            self.fl.append(t)
        z_ = np.sort(r.uniform(*z, n))[::-1]
        self.q = [(r.uniform(*x), q, r.uniform(0, TAU), int(r.integers(0, 3)), r.uniform(.8, 1.2), i % 2 == 0) for i, q in enumerate(z_)]

    def poser(self, img, cam, t, yh, haut=900, ouvre=1.0, op=1.0, teinte=(1, 1, 1)):
        for x, z, p, k, s, f in self.q:
            e = z - cam.z
            if e < .4:
                continue
            q = 1 / e
            X, Y_ = CX + (x + 26 * math.sin(.25 * t + p) - CX - cam.x) * q * 1.25, yh + haut * q + 4 * q * math.sin(1.2 * t + p)
            if -260 < X < W + 260 and Y_ < H + 160:
                g = 1.35 * s * q
                poser_libre(img, self.pads[k], X, Y_, g, .03 * math.sin(1.1 * t + p), op, teinte=teinte)
                if f and ouvre > 0:
                    i = int(round(sat(ouvre * 1.3 - .3 * (.5 + .5 * math.sin(p))) * (self.m - 1)))
                    poser_libre(img, self.fl[i], X + 30 * g, Y_ + 4 * g, g * .95, .04 * math.sin(1.3 * t + p), op, ay=.78, teinte=teinte)


class Ornements(Pages):
    """Découpes d'ornement qui montent d'un livre, à la place de vraies pages (on n'arrache rien d'un livre saint). genre « feuille » : feuillages et fleurs d'or de
    l'enluminure (Bible) ; « etoile » : étoiles à huit branches et rosaces turquoise (Coran). Même nombre, même taille, même vol."""

    def __init__(self, genre="feuille", graine=3):
        self.g, self.im = graine, []
        for k in range(4):
            d = Dessin(200, 200)
            c = d.c
            if genre == "feuille":
                if k == 0:                                                                # feuille de vigne
                    for a, L in ((-1.571, 88), (-2.62, 78), (-.52, 78), (2.75, 60), (.39, 60)):
                        V.feuille(c, 100, 112, L, a, .40)
                        c.fill()
                elif k == 1:                                                              # rameau
                    d.courbe([(100, 186), (92, 120), (104, 60), (100, 22)]).trait(6)
                    for y_, s in ((160, 1), (140, -1), (116, 1), (96, -1), (74, 1), (54, -1), (30, .2)):
                        V.feuille(c, 99, y_, 58, -1.571 + .9 * s, .30)
                        c.fill()
                elif k == 2:                                                              # fleur
                    for q in range(5):
                        V.feuille(c, 100, 100, 82, TAU * q / 5 - 1.571, .52)
                        c.fill()
                else:                                                                     # crosse de feuillage
                    O.volute(d, 100, 100, 74, .4, 1, 1.3, 9)
                a, b = (("FFE39A", "C98A2E"), ("FFD88A", "B8762A"), ("FFB48A", "C8502E"), ("FFE8AE", "D09A3A"))[k]
            else:
                if k == 0:
                    O.etoile(d, 100, 100, 86, 8, .765).plein()
                elif k == 1:
                    O.etoile(d, 100, 100, 88, 8, .56, .39).plein()
                elif k == 2:                                                              # rosace ajourée
                    O.petales(d, 100, 100, 26, 86, 8, .9).plein()
                    d.rond(100, 100, 24).plein()
                else:
                    O.etoile(d, 100, 100, 88, 12, .74).plein()
                a, b = (("BFF6F2", "2E9CB4"), ("8AD8F0", "2A6AAE"), ("FFE6A8", "C98A34"), ("A9F1EC", "35A4B8"))[k]
            t = decoupe(d.alpha(), a, b, bord=("FFFBE6", .85, 3), ombre=(0, 6, 9, .35), relief=.28, graine=graine + k)
            d = Dessin(200, 200)
            if genre == "feuille":
                if k == 2:
                    d.rond(100, 100, 17).plein()
                elif k == 0:
                    for a_, L in ((-1.571, 60), (-2.62, 52), (-.52, 52)):
                        d.ligne([(100, 112), (100 + L * math.cos(a_), 112 + L * math.sin(a_))]).trait(3)
            elif k in (0, 3):
                O.etoile(d, 100, 100, 46, 8, .6, .39).plein()
            elif k == 1:
                d.rond(100, 100, 20).trait(5)
            m = d.alpha() * (t[..., 3] / 255.).astype(np.float32)
            self.im.append(_sur(t, decoupe(m, "FFF6D8", ("FFE39A", "E8B45A")[genre == "etoile"], bord=None, ombre=None, relief=.1, grain=0)) if m.max() > 0 else t)


def onde_reseau(img, alpha_q, t, cx, cy, vit=420, periode=3.4, larg=120, c="9CEBFF", op=.8):
    """Une onde de lumière parcourt un treillis (alpha au quart de l'image) depuis (cx, cy)."""
    gx, gy = np.arange(alpha_q.shape[1], dtype=np.float32) * 4 + 2, np.arange(alpha_q.shape[0], dtype=np.float32) * 4 + 2
    r = np.hypot(gx[None] - cx, gy[:, None] - cy)
    R = (t % periode) * vit
    m = np.exp(-((r - R) / larg) ** 2) * np.clip(1.3 - R / (vit * periode), 0, 1)
    N.ajouter(img, (alpha_q * m)[..., None].astype(np.float32) * col(c), op, True)


class LampeVerre:
    """Lampe de verre suspendue par une chaîne ; elle se balance."""

    def __init__(self):
        w, h, x = 200, 300, 100
        g = lambda fn, a, b, **o: self._d(w, h, fn, a, b, **o)

        def ors(d):
            d.c.rectangle(x - 50, 46, 100, 10)
            d.c.rectangle(x - 36, 88, 72, 8)
            d.plein()
            d.courbe([(x - 18, 246), (x, 262), (x + 18, 246)], True).plein()
            d.rond(x, 270, 8).plein()
            for s in (-1, 1):
                d.ligne([(x + s * 44, 48), (x, 4)]).trait(3)
            for k in range(7):
                a = (k - 3) / 3.6
                O.etoile(d, x + 58 * math.sin(a), 168 + 14 * (1 - math.cos(a)), 9, 8, .55).plein()
        v = _sur(g(lambda d: d.courbe([(x - 34, 92), (x - 62, 130), (x - 70, 176), (x - 46, 226), (x, 248), (x + 46, 226), (x + 70, 176), (x + 62, 130), (x + 34, 92)], True).plein(),
                   "7FD6E4", "2A7CA6", bord=("F0FFFF", .8, 3), ombre=(0, 6, 12, .45), relief=.25),
                 g(lambda d: d.courbe([(x - 48, 52), (x - 34, 92), (x + 34, 92), (x + 48, 52)], True, .2).plein(), "A8E8F0", "4A9CBC", bord=("F0FFFF", .8, 3), ombre=None, relief=.2))
        self.v = _sur(v, g(ors, "FFE6A8", "C98A34", ombre=(0, 2, 4, .4), relief=.25, grain=0))

    @staticmethod
    def _d(w, h, fn, a, b, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, y0=0, y1=h, **o)

    def poser(self, img, x, y, t, on=1.0, ech=1.0, k=0, op=1.0):
        """(x, y) : crochet de la lampe ; la chaîne monte jusqu'en haut de l'image."""
        if y < -320 * ech or op <= .01:
            return
        r = .06 * math.sin(t * 1.25 + 1.7 * k)
        P = [[x + 0 * j, y - 18 * ech * j, 2.0 * ech, *col("FFE0A0"), .55 * op] for j in range(int(max(y, 0) / (18 * ech)) + 2)]
        N.semer(img, np.float32(P), 0)
        fx, fy = x - 170 * ech * math.sin(r), y + 170 * ech
        f = 1 + .06 * math.sin(t * 7 + 3 * k)
        lueurs(img, [(fx, fy, 210 * ech, "FFC860", .60 * on * f * op)])
        g = mix(np.float32((.44, .56, .82)), np.float32((1.10, 1.02, .90)), on)
        poser_libre(img, self.v, x, y, ech, r, op, teinte=tuple(g), ax=.5, ay=4 / 300)
        lueurs(img, [(fx, fy, 60 * ech, "FFF4D0", .95 * on * f * op)])


def volutes_papier(couleurs=(("A8BCC6", "5A7284"), ("8CA4B2", "46607A"), ("C4D4DA", "7890A0")), n=8, graine=1):
    """Petites volutes de papier (fumée) : textures à donner à Lambeaux à la place des morceaux déchirés."""
    r, L = np.random.default_rng(graine), []
    for k in range(n):
        d = Dessin(220, 220)
        O.volute(d, 110, 110, 78, r.uniform(0, TAU), 1 if k % 2 else -1, r.uniform(1.0, 1.5), 15, feuilles=False)
        L.append(decoupe(d.alpha(), *couleurs[k % len(couleurs)], bord=("F0F8FA", .55, 3), ombre=(0, 6, 9, .3), relief=.25, graine=graine + k))
    return L
