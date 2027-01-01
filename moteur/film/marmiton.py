# -*- coding: utf-8 -*-
"""Le marmiton et sa cuisine : le monde vivant de « LA SCIENCE DANS L'ASSIETTE » (depuis le 01/01/2027).

  Marmiton      jeune cuisinier de papier, en buste derrière le plan de travail : yeux, sourcils, bouches, larmes, toque, bras articulés qui tiennent un objet
  CuisineVivante  la cuisine en volume de papier : mur de faïence, fenêtre ouverte sur un jardin, rideaux au vent, cuivres qui se balancent, étagère, casserole qui fume, tresse d'ail, lampe
  PlanBois      le plan de travail vu de face : dessus, chant, tiroirs, torchon
Chaque épisode place ses propres objets dessus et invente ses propres mondes (cellules, molécules…)."""
import functools
import math

import cv2
import numpy as np

from . import cuisine as C
from . import decors as D
from . import nature as V
from . import noyau as N
from . import vie as K
from .base import (CX, CY, H, IVOIRE, TAU, W, Calque, Camera, Dessin, Poussieres, brume, cloche, col, decoupe, degrade, doux, eclat, floutex, fond, halo, melange, mix, pas, poser_libre, ressort, sat,
                   sortie, vers8)

SEC = dict(bord=None, ombre=None, relief=0, grain=0)


def sur(a, b):
    k = 1 - b[..., 3:4].astype(np.float32) / 255
    return np.clip(a.astype(np.float32) * k + b, 0, 255).astype(np.uint8)


def piece(w, h, fn, a, b=None, **o):
    """Pièce de papier : fn dessine dans un cadre w x h."""
    d = Dessin(int(w), int(h))
    fn(d)
    return decoupe(d.alpha(), a, b, **{**dict(bord=("FFFFFF", .5, 2.5), ombre=(0, 5, 8, .42), relief=.22), **o})


def alpha(w, h, fn):
    d = Dessin(int(w), int(h))
    fn(d)
    return d.alpha()


# ================================================================ le marmiton
class Marmiton:
    """Buste de face. Repère : le bas du menton = (0, 0) ; l'échelle 1 donne une tête d'environ 300 pixels de haut (sans la toque).

    poser(img, x, y, t, …) ; humeur : ouvert 0..1.15 (paupières), regard (dx, dy) de -1 à 1, rouge 0..1, eau 0..1 (larmes au bord), sourcil -1 (peiné) à 1 (étonné),
    bouche « sourire », « rire », « o », « grimace », « pleurs », « moue » ; lunettes : None ou hauteur (0 = sur les yeux, -1 = relevées sur le front)."""
    PEAU, CHEVEUX = ("F8CBA4", "DE9468"), ("6A3E28", "341A12")
    M, HAUT, BAS = 380, 610, 300                                                                     # cadre des textures : demi-largeur, place au-dessus et au-dessous du menton

    def __init__(self, k=1.0, iris=("8AC46A", "2E6A3E")):
        self.k = k
        M = self.M
        w, h = 2 * M, self.HAUT + self.BAS
        X = lambda x: (M + x) * k
        Yy = lambda y: (self.HAUT + y) * k                                                           # y = 0 : menton ; négatif : vers le haut
        P_ = lambda L: [(X(x), Yy(y)) for x, y in L]
        u = lambda fn, a, b=None, **o: piece(w * k, h * k, fn, a, b, **o)
        R_ = lambda d, x, y, r, q=None: d.rond(X(x), Yy(y), r * k, (q or r) * k)
        self.an = (.5, self.HAUT / h)                                                                # ancre : le menton
        self.P_, self.u, self.R_ = P_, u, R_
        peau, chev = self.PEAU, self.CHEVEUX
        fonce = "B8643E"
        # cou et tête
        t = u(lambda d: [R_(d, s * 148, -138, 30, 38).plein() for s in (-1, 1)], *peau)
        t = sur(t, u(lambda d: [d.courbe(P_([(s * 140, -152), (s * 158, -140), (s * 148, -120)])).trait(5 * k) for s in (-1, 1)], fonce, **{**SEC, "opaque": .6}))
        t = sur(t, u(lambda d: d.courbe(P_([(-116, -262), (-147, -206), (-152, -138), (-130, -70), (-78, -16), (0, 3), (78, -16), (130, -70), (152, -138), (147, -206), (116, -262), (0, -292)]), True, .85).plein(), *peau, bord=("FFF0DC", .8, 4), ombre=(0, 9, 14, .5)))
        t = sur(t, u(lambda d: [R_(d, s * 92, -66, 30, 22).plein() for s in (-1, 1)], "FF8A7A", **{**SEC, "opaque": .42}))
        t = sur(t, u(lambda d: [R_(d, x, y, 3.2).plein() for x, y in ((-104, -92), (-88, -84), (-76, -96), (76, -96), (88, -84), (104, -92))], "C87A4E", **{**SEC, "opaque": .8}))
        t = sur(t, u(lambda d: d.courbe(P_([(-17, -84), (-12, -104), (0, -110), (12, -104), (17, -84), (0, -74)]), True, .8).plein(), melange(peau[0], "FF9A7A", .25), melange(peau[1], "E0704A", .3), ombre=(0, 3, 4, .3), bord=("FFF0DC", .7, 2)))
        # mèches
        t = sur(t, u(lambda d: (d.courbe(P_([(-150, -196), (-132, -280), (-60, -300), (60, -300), (132, -280), (150, -196), (134, -232), (108, -244), (84, -256), (52, -248), (20, -262), (-16, -246), (-50, -260), (-82, -248), (-112, -248), (-134, -230)]), True, .6).plein(),
                                 [d.courbe(P_([(s * 150, -214), (s * 166, -170), (s * 150, -132), (s * 138, -164)]), True, .8).plein() for s in (-1, 1)]), *chev, bord=("E0B088", .6, 3), ombre=(0, 5, 7, .4)))
        self.tete = t
        # toque
        q = u(lambda d: d.courbe(P_([(-116, -300), (-150, -390), (-206, -420), (-196, -500), (-112, -520), (-66, -560), (20, -566), (80, -540), (150, -528), (204, -470), (176, -410), (142, -384), (116, -300)]), True, .85).plein(), "FFFFFF", "D2DAE8", bord=("FFFFFF", .9, 5), ombre=(0, 9, 14, .4), relief=.34)
        q = sur(q, u(lambda d: [d.courbe(P_([(x, -312), (x * 1.25, -370), (x * 1.5, -420 - abs(x) * .1)])).trait(5 * k) for x in (-78, -34, 12, 56, 92)], "A8B4CC", **{**SEC, "opaque": .5}))
        q = sur(q, u(lambda d: d.courbe(P_([(-136, -322), (0, -346), (136, -322), (142, -254), (0, -278), (-142, -254)]), True, .35).plein(), "FFFFFF", "DCE4F0", bord=("FFFFFF", .9, 4), ombre=(0, 7, 9, .45)))
        self.toque = q
        # cheveux en bataille, visibles quand la toque s'envole
        self.epis = u(lambda d: d.courbe(P_([(-138, -250), (-150, -300), (-176, -336), (-128, -330), (-112, -378), (-82, -340), (-44, -404), (-18, -346), (26, -412), (40, -350), (88, -386), (92, -338), (144, -352), (128, -306), (152, -262), (120, -240), (0, -262), (-120, -240)]), True, .35).plein(), *chev, bord=("E0B088", .6, 3), ombre=(0, 5, 7, .4))
        # yeux
        self.EX, self.EY = 62, -154
        bl = lambda d: [d.courbe(P_([(s * self.EX - 46, self.EY + 4), (s * self.EX - 30, self.EY - 44), (s * self.EX, self.EY - 56), (s * self.EX + 30, self.EY - 44), (s * self.EX + 46, self.EY + 4), (s * self.EX + 28, self.EY + 42), (s * self.EX, self.EY + 50), (s * self.EX - 28, self.EY + 42)]), True, .9).plein() for s in (-1, 1)]
        self.blanc = u(bl, "FFFFFF", "E2EAF4", bord=("FFFFFF", .8, 2), ombre=(0, 3, 5, .35), relief=.10)
        self.mb = alpha(w * k, h * k, bl)
        r = np.random.default_rng(4)

        def veines(d):
            for s in (-1, 1):
                for i in range(15):
                    a = TAU * i / 15 + r.uniform(-.1, .1)
                    P = [(s * self.EX + 47 * math.cos(a), self.EY + 52 * math.sin(a))]
                    for q_ in range(3):
                        f = 1 - .17 * (q_ + 1)
                        P.append((s * self.EX + 47 * f * math.cos(a + r.uniform(-.14, .14)), self.EY + 52 * f * math.sin(a + r.uniform(-.14, .14))))
                    d.courbe(P_(P)).trait(2.4 * k)
        self.rouge = decoupe(alpha(w * k, h * k, veines) * self.mb, "F0443A", **SEC)
        self.rose = decoupe(self.mb, "FF9A8A", **{**SEC, "opaque": .55})
        n = int(120 * k)
        d = lambda fn, a, b=None, **o: piece(n, n, fn, a, b, **o)
        c = n / 2
        i_ = d(lambda g: g.rond(c, c, 30 * k).plein(), melange(iris[1], "0A140C", .35), **{**SEC})
        i_ = sur(i_, d(lambda g: g.rond(c, c, 27 * k).plein(), *iris, bord=("E8FFD8", .6, 2), ombre=None, relief=.3))
        i_ = sur(i_, d(lambda g: [g.ligne([(c + 15 * k * math.cos(a), c + 15 * k * math.sin(a)), (c + 25 * k * math.cos(a), c + 25 * k * math.sin(a))]).trait(2 * k) for a in np.linspace(0, TAU, 19)[:-1]], melange(iris[0], "FFFFFF", .5), **{**SEC, "opaque": .5}))
        i_ = sur(i_, d(lambda g: g.rond(c, c, 15 * k).plein(), "120E12", **SEC))
        self.iris = sur(i_, d(lambda g: (g.rond(c + 9 * k, c - 10 * k, 7.5 * k).plein(), g.rond(c - 8 * k, c + 9 * k, 3.4 * k).plein()), "FFFFFF", **SEC))
        # paupières : une par ouverture (0 fermé … 8 grand ouvert)
        self.pau = []
        for q_ in range(9):
            o = q_ / 8

            def paupiere(d):
                for s in (-1, 1):
                    x0, yh, yb = s * self.EX, self.EY - 60, self.EY + 52
                    y = yh + (yb - yh - 18) * (1 - o)
                    d.courbe(P_([(x0 - 56, self.EY - 30), (x0 - 36, yh - 8), (x0, yh - 14), (x0 + 36, yh - 8), (x0 + 56, self.EY - 30), (x0 + 48, mix(self.EY + 4, y + 10, .58)), (x0 + 26, y + 17 - 9 * o), (x0, y + 18 - 16 * o), (x0 - 26, y + 17 - 9 * o), (x0 - 48, mix(self.EY + 4, y + 10, .58))]), True, .8).plein()

            def cils(d):
                for s in (-1, 1):
                    x0, yh, yb = s * self.EX, self.EY - 60, self.EY + 52
                    y = yh + (yb - yh - 18) * (1 - o)
                    ye = mix(self.EY + 4, y + 10, .58)
                    L = [(x0 - 48, ye), (x0 - 26, y + 17 - 9 * o), (x0, y + 18 - 16 * o), (x0 + 26, y + 17 - 9 * o), (x0 + 48, ye)]
                    d.courbe(P_(L)).trait(6 * k)
                    for a in (0, 1):
                        d.ligne(P_([(x0 + s * (44 - 9 * a), ye - 3 - 6 * a), (x0 + s * (59 - 8 * a), ye - 14 - 9 * a)])).trait(4 * k)
            p = sur(u(paupiere, melange(peau[0], peau[1], .28), melange(peau[1], "B05A3A", .15), bord=None, ombre=None, relief=.12), u(cils, "341A12", **SEC))
            self.pau.append(p)
        # sourcils (un seul dessin, tourné et déplacé)
        self.sou = piece(110 * k, 50 * k, lambda d: d.courbe([(8 * k, 34 * k), (34 * k, 14 * k), (74 * k, 12 * k), (102 * k, 26 * k), (74 * k, 24 * k), (36 * k, 28 * k)], True, .8).plein(), *chev, bord=("C89068", .5, 2), ombre=(0, 2, 3, .3))
        self.bo = self._bouches()
        # larme
        self.la = piece(60 * k, 80 * k, lambda d: d.courbe([(30 * k, 8 * k), (46 * k, 40 * k), (42 * k, 62 * k), (30 * k, 70 * k), (18 * k, 62 * k), (14 * k, 40 * k)], True, .8).plein(), "E4FAFF", "5AB8E8", bord=("FFFFFF", .95, 3), ombre=(0, 3, 4, .3), relief=.4)
        self.lun = self._lunettes()
        self.buste = self._buste()
        self.man, self.av, self.main = self._bras()
        # réserve d'eau au bord des yeux
        self.bords = None

    # -- pièces
    def _bouches(self):
        u, P_, R_, k = self.u, self.P_, self.R_, self.k
        B = {}
        tr = lambda L, e=7: u(lambda d: d.courbe(P_(L)).trait(e * k), "7A2E22", **SEC)
        B["sourire"] = sur(tr([(-44, -52), (-22, -36), (0, -31), (22, -36), (44, -52)]), u(lambda d: [d.courbe(P_([(s * 44, -60), (s * 50, -52), (s * 46, -44)])).trait(4 * k) for s in (-1, 1)], "B05A3A", **{**SEC, "opaque": .7}))
        o = lambda L: u(lambda d: d.courbe(P_(L), True, .8).plein(), "8A2A2E", "4A1218", bord=("5A1A1A", .6, 2), ombre=None, relief=.2)
        r = o([(-50, -60), (0, -52), (50, -60), (36, -26), (0, -12), (-36, -26)])
        r = sur(r, u(lambda d: d.courbe(P_([(-42, -57), (0, -50), (42, -57), (36, -46), (0, -40), (-36, -46)]), True, .6).plein(), "FFFFFF", "E8EEF6", bord=None, ombre=None))
        B["rire"] = sur(r, u(lambda d: d.courbe(P_([(-24, -24), (0, -32), (24, -24), (12, -15), (0, -13), (-12, -15)]), True, .9).plein(), "F08A8A", "D85A62", bord=None, ombre=None))
        B["o"] = sur(o([(-19, -44), (0, -62), (19, -44), (17, -26), (0, -14), (-17, -26)]), u(lambda d: R_(d, 0, -22, 9, 6).plein(), "F08A8A", **SEC))
        B["grimace"] = sur(u(lambda d: d.courbe(P_([(-48, -50), (0, -60), (48, -50), (44, -26), (0, -24), (-44, -26)]), True, .6).plein(), "FFFFFF", "E0E6F0", bord=("7A2E22", .9, 4), ombre=None),
                           u(lambda d: (d.courbe(P_([(-46, -38), (0, -42), (46, -38)])).trait(4 * k), [d.ligne(P_([(x, -56), (x, -26)])).trait(3 * k) for x in (-30, -15, 0, 15, 30)]), "7A2E22", **{**SEC, "opaque": .8}))
        q = o([(-52, -24), (-34, -56), (0, -66), (34, -56), (52, -24), (26, -16), (0, -14), (-26, -16)])
        B["pleurs"] = sur(q, u(lambda d: d.courbe(P_([(-26, -20), (0, -34), (26, -20), (0, -16)]), True, .9).plein(), "F08A8A", "D85A62", bord=None, ombre=None))
        B["moue"] = tr([(-30, -34), (-12, -43), (8, -42), (28, -32)])
        B["applique"] = sur(tr([(-26, -42), (0, -38), (26, -44)]), u(lambda d: d.courbe(P_([(10, -42), (24, -44), (26, -28), (14, -26)]), True, .8).plein(), "F08A8A", "D85A62", bord=("7A2E22", .6, 2), ombre=None))
        return B

    def _lunettes(self):
        """Lunettes de natation : deux coques, un pont, l'élastique."""
        u, P_, k = self.u, self.P_, self.k
        ov = lambda s, e: [(s * self.EX + e * 62 * math.cos(a) * (1 + .10 * s * math.cos(a)), self.EY + e * 64 * math.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]]
        t = u(lambda d: d.courbe(P_([(-152, self.EY - 14), (-120, self.EY - 20), (120, self.EY - 20), (152, self.EY - 14), (152, self.EY + 12), (120, self.EY + 18), (-120, self.EY + 18), (-152, self.EY + 12)]), True, .4).plein(), "2E3A5A", "141C34", bord=("8AA0D0", .6, 3))
        t = sur(t, u(lambda d: [d.courbe(P_(ov(s, 1.14)), True, .8).plein() for s in (-1, 1)], "3E9AF0", "1A4EA8", bord=("DCF0FF", .95, 5), ombre=(0, 9, 12, .5), relief=.34))
        v = u(lambda d: [d.courbe(P_(ov(s, .88)), True, .8).plein() for s in (-1, 1)], "BFF0FF", "6AC8F0", bord=("FFFFFF", .9, 4), ombre=None, relief=.1)
        m = alpha(v.shape[1], v.shape[0], lambda d: [d.courbe(P_(ov(s, .88)), True, .8).plein() for s in (-1, 1)])
        trou = sur(t, v)
        tr = trou.astype(np.float32)                                                                 # verres transparents : on voit les yeux derrière
        tr *= (1 - .66 * cv2.GaussianBlur(m, (0, 0), .8))[..., None]
        t = tr.astype(np.uint8)
        e = u(lambda d: [d.ligne(P_([(s * self.EX - 26 + q, self.EY + 34), (s * self.EX - 4 + q, self.EY - 40)])).trait((11, 5)[i] * k) for s in (-1, 1) for i, q in enumerate((0, 20))], "FFFFFF", **{**SEC, "opaque": .55})
        return sur(t, e)

    def _buste(self):
        u, P_, R_, k = self.u, self.P_, self.R_, self.k
        t = u(lambda d: d.courbe(P_([(-48, -20), (-44, 40), (44, 40), (48, -20)]), True, .4).plein(), melange(self.PEAU[0], self.PEAU[1], .4), self.PEAU[1], bord=None)
        t = sur(t, u(lambda d: d.courbe(P_([(-70, 26), (-150, 46), (-216, 96), (-226, 262), (226, 262), (216, 96), (150, 46), (70, 26)]), True, .6).plein(), "FFFFFF", "CFDAEA", bord=("FFFFFF", .9, 4), ombre=(0, 9, 14, .45), relief=.28))
        t = sur(t, u(lambda d: (d.courbe(P_([(36, 30), (52, 100), (46, 262)])).trait(4 * k), d.courbe(P_([(-150, 120), (-140, 200), (-150, 262)])).trait(4 * k), d.courbe(P_([(150, 120), (140, 200), (150, 262)])).trait(4 * k)), "8A9AB8", **{**SEC, "opaque": .6}))
        t = sur(t, u(lambda d: [R_(d, x, y, 9).plein() for x in (-40, 24) for y in (110, 168, 226)], "E8B04A", "9A6420", bord=("FFF2C8", .9, 2), ombre=(0, 3, 4, .5), relief=.4))
        f = u(lambda d: d.courbe(P_([(-84, 14), (0, 42), (84, 14), (92, 40), (40, 72), (0, 78), (-40, 72), (-92, 40)]), True, .8).plein(), "E8503E", "9A2022", bord=("FFC8B8", .8, 3), ombre=(0, 6, 8, .5))
        return sur(t, sur(f, u(lambda d: (d.courbe(P_([(-6, 62), (22, 66), (40, 118), (16, 124), (2, 92)]), True, .7).plein(), d.courbe(P_([(6, 62), (-20, 68), (-32, 110), (-10, 114), (2, 90)]), True, .7).plein()), "E8503E", "8A1A20", bord=("FFC8B8", .8, 3), ombre=(0, 4, 6, .45))))

    def _bras(self):
        k = self.k
        m = piece(150 * k, 250 * k, lambda d: d.courbe([(36 * k, 30 * k), (75 * k, 12 * k), (114 * k, 30 * k), (118 * k, 120 * k), (106 * k, 226 * k), (44 * k, 226 * k), (32 * k, 120 * k)], True, .8).plein(), "FFFFFF", "C8D4E6", bord=("FFFFFF", .9, 4), ombre=(0, 7, 11, .45), relief=.3)
        a = piece(130 * k, 230 * k, lambda d: d.courbe([(34 * k, 22 * k), (65 * k, 10 * k), (96 * k, 22 * k), (92 * k, 120 * k), (86 * k, 204 * k), (44 * k, 204 * k), (38 * k, 120 * k)], True, .8).plein(), "FFFFFF", "CCD8E8", bord=("FFFFFF", .9, 4), ombre=(0, 7, 11, .45), relief=.3)
        a = sur(a, piece(130 * k, 230 * k, lambda d: d.courbe([(38 * k, 176 * k), (65 * k, 170 * k), (92 * k, 176 * k), (90 * k, 212 * k), (65 * k, 218 * k), (40 * k, 212 * k)], True, .6).plein(), "FFFFFF", "E0E8F2", bord=("FFFFFF", .9, 3), ombre=(0, 4, 6, .4)))
        h = piece(130 * k, 130 * k, lambda d: d.courbe([(36 * k, 52 * k), (48 * k, 26 * k), (76 * k, 22 * k), (100 * k, 42 * k), (102 * k, 78 * k), (80 * k, 104 * k), (48 * k, 102 * k), (32 * k, 78 * k)], True, .9).plein(), *self.PEAU, bord=("FFF0DC", .8, 4), ombre=(0, 6, 9, .45), relief=.3)
        h = sur(h, piece(130 * k, 130 * k, lambda d: [d.courbe([(x * k, 64 * k), ((x + 3) * k, 82 * k), ((x + 1) * k, 99 * k)]).trait(4 * k) for x in (52, 67, 82)], "B8643E", **{**SEC, "opaque": .55}))
        return m, a, h

    # -- pose
    def bras(self, img, x0, y0, xm, ym, ech=1.0, sens=1, teinte=(1, 1, 1), objet=None):
        """Bras articulé de l'épaule (x0, y0) à la main (xm, ym) ; sens : côté du coude. objet(img) dessine ce que la main tient, sous les doigts."""
        k = self.k * ech
        a, b = 196 * k, 178 * k
        dx, dy = xm - x0, ym - y0
        e = max(math.hypot(dx, dy) / (.985 * (a + b)), 1)                                            # bras de dessin animé : il s'allonge quand la main est trop loin
        a, b = a * e, b * e
        d = min(max(math.hypot(dx, dy), abs(a - b) + 1), a + b - 1)
        t0 = math.atan2(dy, dx)
        c = math.acos(max(min((a * a + d * d - b * b) / (2 * a * d), 1), -1))
        t1 = t0 + sens * c
        xc, yc = x0 + a * math.cos(t1), y0 + a * math.sin(t1)
        t2 = math.atan2(ym - yc, xm - xc)
        for tx, X, Y_, r, ay in ((self.man, x0, y0, t1 - math.pi / 2, 28 / 250), (self.av, xc, yc, t2 - math.pi / 2, 24 / 230)):
            h, w = tx.shape[:2]
            c_, n_ = math.cos(r) * ech, math.sin(r) * ech
            N.poser(img, tx, [[c_, -n_ * e, X - (c_ * w / 2 - n_ * e * ay * h)], [n_, c_ * e, Y_ - (n_ * w / 2 + c_ * e * ay * h)]], 1, teinte, 0)
        if objet is not None:
            objet(img)
        poser_libre(img, self.main, xm, ym, ech, t2 - math.pi / 2, 1, teinte=teinte, ay=.42)

    def poser(self, img, x, y, t, ech=1.0, ouvert=1.0, regard=(0, 0), rouge=0.0, eau=0.0, sourcil=0.0, bouche="sourire", lunettes=None, rot=0.0, teinte=(1, 1, 1), buste=True, saut=0.0, clin=True, larmes=0.0, toque=(0, 0, 0)):
        """toque : (dx, dy, rotation) en pixels d'écran quand elle s'envole ; None : sans toque."""
        k = self.k * ech
        y -= saut
        ax, ay = self.an
        kw = dict(ech=ech, rot=rot, op=1, teinte=teinte, ax=ax, ay=ay)
        C_, S_ = math.cos(rot) * k, math.sin(rot) * k
        en = lambda px, py: (x + C_ * px - S_ * py, y + S_ * px + C_ * py)
        if buste:
            poser_libre(img, self.buste, x, y + .25 * saut, ech, rot * .25, 1, teinte=teinte, ax=ax, ay=ay)
        if toque is None or abs(toque[0]) + abs(toque[1]) > 4:
            poser_libre(img, self.epis, x, y, ech, rot + .02 * math.sin(19 * t), 1, teinte=teinte, ax=ax, ay=ay)
        poser_libre(img, self.tete, x, y, **kw)
        poser_libre(img, self.blanc, x, y, **kw)
        if rouge > .01:
            poser_libre(img, self.rose, x, y, ech, rot, rouge, teinte=teinte, ax=ax, ay=ay)
            poser_libre(img, self.rouge, x, y, ech, rot, rouge, teinte=teinte, ax=ax, ay=ay)
        rx, ry = regard
        for s in (-1, 1):
            X, Y_ = en(s * self.EX + 15 * rx, self.EY + 2 + 15 * ry)
            poser_libre(img, self.iris, X, Y_, ech, rot, 1, teinte=teinte)
        o = ouvert
        if clin:
            p = (t * .30 + .2) % 1
            o *= 1 - math.exp(-((p - .5) / .018) ** 2)
        poser_libre(img, self.pau[int(round(sat(o) * 8))], x, y, **kw)
        for s in (-1, 1):
            X, Y_ = en(s * (self.EX + 2), self.EY - 76 - 15 * max(sourcil, 0) - 2 * min(sourcil, 0))
            poser_libre(img, self.sou, X, Y_, ech, rot + s * (.10 - .34 * sourcil * (-1 if sourcil < 0 else .25) * (1 if sourcil < 0 else 1)) * (-1 if sourcil < 0 else 1), 1, teinte=teinte, sx=s)
        poser_libre(img, self.bo[bouche], x, y, **kw)
        if eau > .02:                                                                                # le bord des yeux se remplit
            for s in (-1, 1):
                d = Dessin(int(120 * k), int(70 * k))
                w_ = d.w
                n = np.linspace(.10, .90, 14)
                haut = [(w_ * q, d.h * (.62 - .34 * eau * math.sin(math.pi * q)) + 2 * math.sin(9 * q + 5 * t)) for q in n]
                bas = [(w_ * q, d.h * (.30 + .58 * math.sin(math.pi * q) ** .6)) for q in n[::-1]]
                d.courbe(haut + bas, True, .6).plein()
                X, Y_ = en(s * self.EX, self.EY + 24)
                poser_libre(img, decoupe(d.alpha(), "E8FBFF", "7ACCF0", bord=("FFFFFF", .9, 2), ombre=None, relief=.2, grain=0, opaque=.82), X, Y_, 1, rot)
        if larmes > .01:                                                                             # grosses larmes qui roulent sur les joues
            for s in (-1, 1):
                for i in range(3):
                    q = (t * (.95 + .12 * i) + i / 3 + .2 * (s > 0)) % 1
                    X, Y_ = en(s * (self.EX + 10 + 34 * q + 6 * i), self.EY + 46 + 190 * q ** 1.3)
                    poser_libre(img, self.la, X, Y_, ech * (.55 + .35 * math.sin(math.pi * min(q * 1.4, 1))) * (1.1 - .15 * i), rot - .18 * s, larmes * min(q * 9, 1) * min((1 - q) * 5, 1))
        if lunettes is not None:
            X, Y_ = en(0, 118 * lunettes)
            poser_libre(img, self.lun, X, Y_, ech * (1 + .06 * abs(lunettes)), rot, 1, teinte=teinte, ax=ax, ay=ay)
        if toque is not None:                                                                        # elle tourne autour de son propre centre quand elle s'envole
            X, Y_ = en(0, -420)
            poser_libre(img, self.toque, X + toque[0], Y_ + toque[1], ech, rot + toque[2] + .012 * math.sin(1.7 * t), 1, teinte=teinte, ax=ax, ay=(self.HAUT - 420) / (self.HAUT + self.BAS))
        return en


# ================================================================ la cuisine
class CuisineVivante:
    """Cuisine du matin (nuance « matin », « soir » ou « nuit »), cadrée large. poser(img, cam, t) dessine tout ce qui est derrière le plan de travail ; cam.z avance dans la pièce."""
    TEINTES = {"matin": ("F4E2C2", "C89A70", "7AAE9A", "2E6A62"), "soir": ("F0B880", "8A4E3A", "5A7A88", "1E3A4E"), "nuit": ("6A6AA0", "2A2450", "3A4A88", "141638")}

    def __init__(self, nuance="matin", graine=1):
        self.nu = nuance
        mur0, mur1, far0, far1 = self.TEINTES[nuance]
        r = np.random.default_rng(graine)
        w = 1900
        # mur : haut enduit, bas en carreaux de faïence posés en quinconce
        m = piece(w, 1500, lambda d: d.ligne([(0, 0), (w, 0), (w, 1500), (0, 1500)], True).plein(), mur0, mur1, bord=None, ombre=None, relief=.10)
        d = Dessin(w, 1500)
        for j in range(8):
            for i in range(-1, 15):
                x, y = i * 138 + (69 if j % 2 else 0), 760 + j * 92
                d.ligne([(x + 5, y + 5), (x + 133, y + 5), (x + 133, y + 87), (x + 5, y + 87)], True).plein()
        m = sur(m, decoupe(d.alpha(), far0, far1, bord=("FFFFFF", .5, 3), ombre=(0, 3, 4, .4), relief=.26, y0=740, y1=1500))
        motif = Dessin(w, 1500)
        for j in range(8):
            for i in range(-1, 15):
                if (i * 7 + j * 3) % 5 == 0:
                    x, y = i * 138 + (69 if j % 2 else 0) + 69, 760 + j * 92 + 46
                    for a in np.linspace(0, TAU, 9)[:-1]:
                        motif.c.save()
                        motif.c.translate(x + 15 * math.cos(a), y + 15 * math.sin(a))
                        motif.c.rotate(a)
                        motif.rond(0, 0, 11, 4.5)
                        motif.c.restore()
                    motif.rond(x, y, 5)
        motif.plein()
        m = sur(m, decoupe(motif.alpha(), "FFF6E0", **{**SEC, "opaque": .75}))
        frise = lambda d: d.ligne([(0, 726), (w, 726), (w, 760), (0, 760)], True).plein()
        self.mur = Calque(sur(m, piece(w, 1500, frise, "FFF2D8", "C8A070", bord=("FFFFFF", .8, 3), ombre=(0, 6, 9, .45))), 540, 750, 5.2)
        # fenêtre et jardin
        self.ciel = {"matin": ("5AB4F0", "FFEFC4"), "soir": ("4A4A9A", "FFAA6A"), "nuit": ("0A1030", "2A3E7A")}[nuance]
        self.FX, self.FY, self.FW, self.FH = 330, 420, 520, 620
        self.jar = self._jardin(r)
        self.cadre = self._cadre()
        self.rid = K.Tenture(170, 720, *{"matin": ("FFF6E8", "E8B8A0"), "soir": ("F0C8A0", "A85A4A"), "nuit": ("6A6AA8", "2A2A5A")}[nuance], ("FFFFFF", .7, 3), 4)
        self.tr = piece(760, 60, lambda d: (d.ligne([(20, 26), (740, 26)]).trait(12), d.rond(20, 26, 15).plein(), d.rond(740, 26, 15).plein()), "C88A4E", "6A3A1E", bord=("FFE8B8", .8, 3))
        # étagère et pots
        self.eta = self._etagere(r)
        # cuivres pendus
        self.cu = [self._poelon(q) for q in (92, 70, 54)]
        self.barre = piece(760, 50, lambda d: (d.ligne([(10, 22), (750, 22)]).trait(11), [d.courbe([(x, 22), (x + 7, 38), (x, 46), (x - 8, 38)]).trait(4) for x in (120, 300, 460)]), "5A4A4A", "2A2024", bord=("E8D8C8", .7, 3))
        self.ail = self._tresse(r)
        self.lam = self._lampe()
        self.cas = self._casserole()
        self.po = Poussieres(120, 3 + graine, (1, .9, .7), 2.3, 0, H, (7, -9))
        self.vap = {"matin": "FFFFFF", "soir": "FFE8D0", "nuit": "A8B8F0"}[nuance]

    def _jardin(self, r):
        a, b = self.ciel
        n = self.nu == "nuit"
        L = [Calque(D.lune(46) if n else D.soleil(50, "FFF6D0", "FFC24A"), self.FX + 110, self.FY - 150, 16)]
        L.append(Calque(D.banc_nuages(300, 52, "FFFFFF" if not n else "5A6AA8", "DCE8F4" if not n else "2A3870", 4), self.FX - 90, self.FY - 190, 14))
        c = ("8AC88A", "4E9A6A", "3A7A56") if not n else ("2E4A7A", "24386A", "1A2A54")
        for k, (y, z, h) in enumerate(((60, 12, 120), (110, 10, 170), (180, 8.4, 230))):
            t, yy = D.colline(900, 260, 360, 22, 4 + k, 2.2, "colline", c[k], melange(c[k], "0E2A2A", .35), plantes=(lambda d, yc, k=k: [V.arbre(d, x, yc[int(x)], hh, g, e) for x, hh, g, e in
                              (((220, 120, 3, "pin"), (520, 130, 7, "chene"), (700, 110, 9, "pin")) if k == 0 else ((330, 190, 5, "chene"), (610, 170, 8, "pin")) if k == 1 else ((450, 220, 12, "chene"),))]), bord=("F4FFE0" if not n else "8AA0E0", .6, 3))
            L.append(Calque(t, self.FX, self.FY + y, z, ax=.5, ay=260 / t.shape[0]))
        return L

    def _cadre(self):
        w, h = self.FW + 120, self.FH + 140

        def bois(d):
            d.c.set_fill_rule(1)
            d.c.rectangle(20, 20, w - 40, h - 60)
            x0, x1, y0, y1 = 64, w - 64, 64, h - 100
            xm, ym = (x0 + x1) / 2, mix(y0, y1, .42)
            for a, b in ((x0, xm - 11), (xm + 11, x1)):
                for c, e in ((y0, ym - 11), (ym + 11, y1)):
                    d.c.rectangle(a, c, b - a, e - c)
            d.plein()
        t = piece(w, h, bois, *(("FFFAF0", "D8C4A8") if self.nu != "nuit" else ("7A7AB0", "3A3668")), bord=("FFFFFF", .8, 4), ombre=(0, 8, 14, .5))
        return sur(t, piece(w, h, lambda d: d.ligne([(0, h - 62), (w, h - 62), (w - 8, h - 22), (8, h - 22)], True).plein(), *(("FFF6E6", "C8AE8C") if self.nu != "nuit" else ("6A6AA4", "2E2A58")), bord=("FFFFFF", .9, 4), ombre=(0, 9, 12, .5)))

    def _etagere(self, r):
        w, h = 760, 380
        t = piece(w, h, lambda d: (d.ligne([(20, 300), (740, 300), (740, 334), (20, 334)], True).plein(), [d.courbe([(x, 334), (x, 372), (x + 26, 334)], True, .3).plein() for x in (90, 640)]), "B87844", "6A3A1E", bord=("FFE8B8", .8, 4), ombre=(0, 12, 16, .5))
        pots = ((90, 96, 150, "F0A03A", "A8481A"), (200, 84, 120, "F4E0A8", "C89A4A"), (300, 100, 172, "D84A3A", "7A1E1E"), (420, 80, 112, "8AB04A", "4A6A24"), (520, 92, 150, "F8F0E0", "C8B8A0"), (632, 86, 128, "B0603A", "5A2A18"))
        for x, l, hh, a, b in pots:
            y = 300
            t = sur(t, piece(w, h, lambda d: d.courbe([(x - l / 2, y - hh), (x - l / 2 - 5, y - hh * .5), (x - l / 2, y - 3), (x + l / 2, y - 3), (x + l / 2 + 5, y - hh * .5), (x + l / 2, y - hh)], True, .35).plein(), "F4FAFF", "B8CCD8", bord=("FFFFFF", .9, 3), ombre=(0, 6, 9, .45)))
            t = sur(t, piece(w, h, lambda d: d.courbe([(x - l / 2 + 8, y - hh * .78), (x, y - hh * .82), (x + l / 2 - 8, y - hh * .78), (x + l / 2 - 8, y - 10), (x - l / 2 + 8, y - 10)], True, .35).plein(), a, b, bord=None, ombre=None, relief=.3))
            t = sur(t, piece(w, h, lambda d: d.ligne([(x - l / 2 - 3, y - hh - 24), (x + l / 2 + 3, y - hh - 24), (x + l / 2 + 3, y - hh + 3), (x - l / 2 - 3, y - hh + 3)], True).plein(), "D8A85A", "8A5A24", bord=("FFF0C0", .9, 3), ombre=(0, 4, 5, .4)))
            t = sur(t, piece(w, h, lambda d: d.ligne([(x - l * .30, y - hh * .60), (x + l * .30, y - hh * .60), (x + l * .30, y - hh * .30), (x - l * .30, y - hh * .30)], True).plein(), "FFF8E6", "E8DCC0", bord=("FFFFFF", .6, 2), ombre=(0, 2, 3, .3)))
            t = sur(t, piece(w, h, lambda d: [d.ligne([(x - l * .20, y - hh * q), (x + l * .20, y - hh * q)]).trait(3) for q in (.50, .41)], "8A6A4A", **{**SEC, "opaque": .7}))
        return t

    def _poelon(self, R):
        w, h = 2 * R + 60, 2 * R + 220
        x = w / 2
        t = piece(w, h, lambda d: d.ligne([(x - 9, 12), (x + 9, 12), (x + 12, h - 2 * R - 20), (x - 12, h - 2 * R - 20)], True).plein(), "8A5030", "4A2414", bord=("FFD8A8", .7, 3))
        t = sur(t, piece(w, h, lambda d: d.rond(x, h - R - 24, R).plein(), "F09A5A", "9A4420", bord=("FFE8C8", .95, 5), ombre=(0, 9, 13, .5), relief=.34))
        return sur(t, piece(w, h, lambda d: d.rond(x, h - R - 24, R * .80).plein(), "E8824A", "B8582E", bord=("7A3418", .6, 3), ombre=None, relief=.30, lum=[(x - R * .3, h - R * 1.3 - 24, R * .7, "FFE0B0", .55)]))

    def _tresse(self, r):
        w, h = 170, 430
        t = piece(w, h, lambda d: [d.courbe([(85 + 10 * math.sin(k * 1.3 + q), 10 + 40 * k) for k in range(7)]).trait(6) for q in (0, 2, 4)], "D8C08A", "8A7040", bord=None)
        for k in range(8):
            x, y = 85 + (34 if k % 2 else -34) * (.9 + .1 * r.uniform()), 96 + 38 * k
            t = sur(t, piece(w, h, lambda d: d.courbe([(x, y - 44), (x + 15, y - 20), (x + 33, y + 4), (x + 24, y + 30), (x, y + 36), (x - 24, y + 30), (x - 33, y + 4), (x - 15, y - 20)], True, .9).plein(), "FFFBF2", "D8C4C8", bord=("FFFFFF", .9, 3), ombre=(0, 5, 7, .45), relief=.34))
            t = sur(t, piece(w, h, lambda d: [d.courbe([(x + s * 3, y - 24), (x + s * 13, y + 4), (x + s * 6, y + 32)]).trait(2.6) for s in (-1, 0, 1)], "B89AA8", **{**SEC, "opaque": .6}))
        return t

    def _lampe(self):
        w, h = 360, 300
        t = piece(w, h, lambda d: d.ligne([(180, 0), (180, 70)]).trait(6), "3A2A2A", "3A2A2A", **SEC)
        t = sur(t, piece(w, h, lambda d: d.courbe([(140, 76), (220, 76), (300, 170), (336, 236), (24, 236), (60, 170)], True, .6).plein(), *(("F0DEB8", "B8864E") if self.nu == "matin" else ("E8A05A", "8A4424")), bord=("FFF6DC", .9, 5), ombre=(0, 10, 14, .5), relief=.3))
        return sur(t, piece(w, h, lambda d: d.rond(180, 236, 52, 20).plein(), "FFF8D0", "FFE08A", bord=None, ombre=None))

    def _casserole(self):
        w, h = 560, 360
        t = piece(w, h, lambda d: (d.ligne([(470, 150), (552, 140), (552, 166), (470, 180)], True).plein(), d.ligne([(90, 150), (10, 140), (10, 166), (90, 180)], True).plein()), "5A3420", "2E1810", bord=("E8C8A0", .7, 3))
        t = sur(t, piece(w, h, lambda d: d.courbe([(84, 110), (476, 110), (470, 300), (430, 334), (130, 334), (90, 300)], True, .3).plein(), "4E8AC8", "1E3E78", bord=("DCF0FF", .9, 5), ombre=(0, 12, 16, .5), relief=.34, lum=[(190, 190, 110, "FFFFFF", .35)]))
        t = sur(t, piece(w, h, lambda d: d.courbe([(70, 92), (490, 92), (494, 122), (66, 122)], True, .3).plein(), "7AB0E0", "2E5A98", bord=("FFFFFF", .9, 4), ombre=(0, 6, 8, .5)))
        return t

    def poser(self, img, cam, t, teinte=(1, 1, 1), lum=1.0, fenetre=True):
        te = tuple(v * lum for v in teinte)
        self.mur.poser(img, cam, teinte=te)
        X0, Y0, k = cam.point(self.FX, self.FY, 5.2)
        if fenetre:
            self._vue(img, cam, t, X0, Y0, k)
        poser_libre(img, self.cadre, X0, Y0 + 20 * k, k, 0, 1, teinte=te)
        for s in (-1, 1):
            X, Y_, q = cam.point(self.FX + s * 300, self.FY - 372, 5.0)
            self.rid.poser(img, X, Y_, t + s, q, s, 1.0, 1, te)
        X, Y_, q = cam.point(self.FX, self.FY - 376, 4.9)
        poser_libre(img, self.tr, X, Y_, q, 0, 1, teinte=te)
        X, Y_, q = cam.point(980, 640, 4.8)
        poser_libre(img, self.eta, X, Y_, q * 1.02, 0, 1, teinte=te)
        X, Y_, q = cam.point(1010, 150, 4.6)
        poser_libre(img, self.barre, X, Y_, q, 0, 1, teinte=te)
        for i, (tx, x) in enumerate(zip(self.cu, (770, 950, 1110))):
            XX, YY, q = cam.point(x - 30 * i * 0, 176, 4.5)
            poser_libre(img, tx, XX, YY, q, .05 * math.sin(1.5 * t + 1.7 * i), 1, teinte=te, ay=.03)
        X, Y_, q = cam.point(688, 140, 4.4)
        poser_libre(img, self.ail, X, Y_, q * .95, .03 * math.sin(1.2 * t + 2), 1, teinte=te, ay=.02)
        # casserole qui fume, au fond à droite
        X, Y_, q = cam.point(1000, 1090, 3.9)
        K_vapeur(img, X - 10, Y_ - 180 * q, 250 * q, 520 * q, t, .55, 4, 6, self.vap, 30)
        poser_libre(img, self.cas, X, Y_, q * .78, .006 * math.sin(7 * t), 1, teinte=te, ay=.93)
        if self.nu == "matin":                                                                       # rayons du matin
            for i in range(3):
                a = .62 + .10 * i + .02 * math.sin(.5 * t + i)
                D.faisceau(img, X0 + (60 - 150 * i) * k, Y0 - 120 * k, X0 + (60 - 150 * i) * k + 1500 * math.cos(a), Y0 - 120 * k + 1500 * math.sin(a), 70, 250, "FFE9B8", .20, t, i)
        self.po.poser(img, cam, t, .9)

    def _vue(self, img, cam, t, X0, Y0, k):
        """Le jardin, vu dans l'embrasure."""
        w, h = self.FW * k / 2, self.FH * k / 2
        a, b, c, e = int(X0 - w), int(X0 + w), int(Y0 - h), int(Y0 + h)
        a, b, c, e = max(a, 0), min(b, W), max(c, 0), min(e, H)
        if b - a < 4 or e - c < 4:
            return
        v = np.empty((H, W, 3), np.float32) if False else img[c:e, a:b].copy()
        tmp = np.zeros((H, W, 3), np.float32)
        g = degrade([(0, self.ciel[0]), (1, self.ciel[1])], max(int(2 * h), 8))
        y0 = int(Y0 - h)
        idx = np.clip(np.arange(c, e) - y0, 0, len(g) - 1)
        tmp[c:e, a:b] = g[idx][:, None, :]
        for i, q in enumerate(self.jar):
            q.poser(tmp, cam, dx=(8 * t) % 50 if i == 1 else 0)
        halo(tmp, *cam.point(self.FX + 110, self.FY - 150, 16)[:2], 320, "FFE0A0" if self.nu != "nuit" else "BFD0FF", .5)
        img[c:e, a:b] = tmp[c:e, a:b]


def K_vapeur(img, x, y, larg, haut, t, force, n, graine, c, ep):
    C.vapeur(img, x, y, larg, haut, t, force, n, graine, c, ep)


class PlanBois:
    """Plan de travail vu de face : dessus en bois clair (y0 : bord arrière), chant, façade à tiroirs, torchon qui pend. poser(img, cam, t)."""

    def __init__(self, c0="E8B47A", c1="A8683A", facade=("5A9A8E", "1E4A4A")):
        w = 1700
        d = Dessin(w, 1100)
        d.ligne([(60, 20), (w - 60, 20), (w, 250), (0, 250)], True).plein()
        t = C.grain_matiere(decoupe(d.alpha(), c0, melange(c0, c1, .55), bord=("FFF2D0", .8, 4), ombre=(0, 6, 10, .3), relief=.12, y0=20, y1=250), .16, .006, 4)
        L = piece(w, 1100, lambda d: [d.ligne([(x0, 24), (x0 + (x0 - w / 2) * .07, 248)]).trait(3) for x0 in np.linspace(120, w - 120, 8)], "8A5228", **{**SEC, "opaque": .45})
        t = sur(t, L)
        t = sur(t, piece(w, 1100, lambda d: d.ligne([(0, 250), (w, 250), (w, 318), (0, 318)], True).plein(), melange(c0, c1, .35), c1, bord=("FFF2D0", .9, 4), ombre=(0, 14, 20, .6)))
        f = piece(w, 1100, lambda d: d.ligne([(0, 312), (w, 312), (w, 1100), (0, 1100)], True).plein(), *facade, bord=None, ombre=None, relief=.12)
        for i in range(3):
            x0 = 70 + 530 * i
            f = sur(f, piece(w, 1100, lambda d: d.ligne([(x0, 372), (x0 + 490, 372), (x0 + 490, 560), (x0, 560)], True).plein(), melange(facade[0], "FFFFFF", .12), melange(facade[0], facade[1], .6), bord=("DFFFF4", .7, 4), ombre=(0, 8, 11, .5)))
            f = sur(f, piece(w, 1100, lambda d: d.ligne([(x0, 590), (x0 + 490, 590), (x0 + 490, 1090), (x0, 1090)], True).plein(), melange(facade[0], "FFFFFF", .05), facade[1], bord=("DFFFF4", .7, 4), ombre=(0, 8, 11, .5)))
            f = sur(f, piece(w, 1100, lambda d: (d.courbe([(x0 + 185, 452), (x0 + 200, 486), (x0 + 290, 486), (x0 + 305, 452)]).trait(15), d.rond(x0 + 440, 700, 15).plein()), "F2C668", "9A6422", bord=("FFF4CC", .9, 3), ombre=(0, 6, 8, .6), relief=.4))
        self.t = sur(f, t)
        q = piece(260, 420, lambda d: d.courbe([(24, 12), (236, 12), (244, 200), (236, 396), (150, 404), (24, 396), (16, 200)], True, .25).plein(), "FFFAF0", "D8CCBC", bord=("FFFFFF", .8, 3), ombre=(0, 10, 14, .5), relief=.3)
        self.torchon = sur(q, piece(260, 420, lambda d: ([d.ligne([(20, y), (240, y)]).trait(9) for y in (300, 326, 352)], [d.ligne([(x, 14), (x + 2, 396)]).trait(4) for x in (60, 200)]), "E8503E", **{**SEC, "opaque": .8}))

    def poser(self, img, cam, t, y0=1120, z=2.6, teinte=(1, 1, 1), torchon=(300, .0)):
        X, Y_, k = cam.point(540, y0, z)
        poser_libre(img, self.t, X, Y_, k, 0, 1, teinte=teinte, ay=20 / 1100)
        if torchon is not None:
            x, y, q = cam.point(torchon[0], y0 + 262, z)
            K.pencher(img, self.torchon, x, y, q, 0, 1, ax=.5, ay=.02, teinte=teinte) if False else poser_libre(img, self.torchon, x, y, q, .012 * math.sin(1.4 * t), 1, teinte=teinte, ay=.03)
        return X, Y_, k
