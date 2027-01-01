# -*- coding: utf-8 -*-
"""« Vrai ou faux ? », épisode 24 : 4 idées reçues sur le froid, en film de papier découpé.

Fil rouge : une fenêtre, la nuit, il neige ; quatre boules à neige sur deux étagères, chacune contient le monde d'une idée reçue. On entre dedans, on joue, on
comprend, on ressort. Couleurs : orange = la chaleur (d'une main, du soleil), bleu = le froid ; vert = vrai, rouge = faux.
Ce que les images affirment : même niveau sur les deux thermomètres du banc ; l'eau qui gèle gagne 9 % de hauteur dans un tube droit (600 pixels puis 654) ;
9/10 de la surface de l'iceberg dessiné sous la ligne d'eau ; le thermomètre s'arrête à -273,15 °C ; les particules ralentissent mais gardent un frémissement ;
la température du lézard suit celle de la roche ; 30 à 37 °C pour le lézard à langue bleue. Le reste est un décor ; les atomes et les fibres sont des schémas."""
import functools
import math

import cv2
import numpy as np

from film import decors as D
from film import echantillons as E
from film import faune as F
from film import nature as V
from film import noyau as N
from film import objets as B
from film import plans as P
from film import quiz as Q
from film import typo as Y
from film import vie as K
from film import voyage as G
from film.base import *  # noqa: F401,F403
from film.montage import Plan
from film.plans import bande

CHAPITRES = [("LE FROID", "intro")]
FIN_CHAPITRES = "prochain:fin"
TEXTE_FIXE = False
QUEUE = 2.3
GRAIN = .6


def melt(a, b, u):
    return mix(np.float32(col(a)), np.float32(col(b)), u)


def neige_sur(alpha, ep=22, graine=1, seuil=.5):
    """Neige posée sur les arêtes hautes d'un masque : une couche bosselée qui suit le bord du dessus."""
    h, w = alpha.shape
    m = np.zeros((h, w), np.float32)
    r = V.bruit1(w, graine, 9.0, 4)
    e = ep * (.62 + .55 * (r - r.min()) / max(np.ptp(r), 1e-6))
    b = alpha > seuil
    haut = np.where(b.any(0), b.argmax(0), -1)
    yy = np.arange(h)[:, None]
    c = (haut >= 0)[None, :]
    m = (np.clip(yy - (haut[None, :] - e[None, :] * .72), 0, 1) * np.clip((haut[None, :] + e[None, :] * .34) - yy, 0, 1) * c).astype(np.float32)
    return flou(m, 1.0)


def thermometre(h=300, l=64, c="E8402E"):
    """Petit thermomètre de jardin : (plaque, colonne pleine, y du haut et du bas de l'échelle). La colonne se coupe au niveau voulu."""
    w = l + 50
    d = Dessin(w, h)
    r = l * .30
    d.ligne([(25 + r, 16), (w - 25 - r, 16), (w - 25, 16 + r), (w - 25, h - 20 - r), (w - 25 - r, h - 20), (25 + r, h - 20), (25, h - 20 - r), (25, 16 + r)], True).plein(True)
    d.trait(8)
    p = decoupe(d.alpha(), "FFFDF4", "DCE6F0", bord=("FFFFFF", .9, 3), ombre=(0, 7, 11, .6), relief=.2)
    d = Dessin(w, h)
    x, y0, y1 = w / 2, 44, h - 62
    for k in range(11):
        y = y0 + (y1 - y0) * k / 10
        d.ligne([(x + 13, y), (x + (28 if k % 5 == 0 else 21), y)]).trait(3 if k % 5 == 0 else 2)
    p = Q.sur(p, decoupe(d.alpha(), "32405C", ombre=None, relief=0, grain=0))
    d = Dessin(w, h)
    d.ligne([(x, y0 - 8), (x, y1 + 10)]).trait(17)
    d.rond(x, y1 + 22, 17).plein()
    p = Q.sur(p, decoupe(d.alpha(), "C9D8E6", "B4C6D8", bord=("FFFFFF", .8, 2), ombre=None, relief=.15, grain=0))
    d = Dessin(w, h)
    d.ligne([(x, y0 - 6), (x, y1 + 14)]).trait(9)
    d.rond(x, y1 + 22, 13).plein()
    return p, decoupe(d.alpha(), c, melange(c, "5A0A10", .35), bord=("FFD0C0", .8, 2), ombre=None, relief=.2, grain=0), y0, y1


def poser_thermo(img, T, x, y, ech, niv, rot=0.0, op=1.0, lueur=0.0, c="FFB08A"):
    """Thermomètre centré en (x, y), colonne au niveau niv (0 à 1) ; renvoie la position du niveau à l'écran."""
    p, q, y0, y1 = T
    h, w = p.shape[:2]
    yn = y1 + (y0 - y1) * niv
    if lueur > .01:
        halo(img, x, y, 230 * ech, c, lueur)
    poser_libre(img, p, x, y, ech, rot, op)
    k = int(round(yn))
    t = q[k:].copy()
    cs, sn = math.cos(rot), math.sin(rot)
    dy = (k - h / 2) * ech
    poser_libre(img, t, x - sn * dy, y + cs * dy, ech, rot, op, ay=0)
    dy = (yn - h / 2) * ech
    return x - sn * dy, y + cs * dy


# ======================================================================= 1. MÉTAL OU BOIS ?
def banc_de_parc():
    """Banc public vu de face : flancs et bras de fonte, lattes de bois (textures séparées, même cadre 1000 x 640) et neige."""
    w, h = 1000, 640

    def fonte(d):
        for s in (-1, 1):
            x = 500 + s * 372
            d.courbe([(x + s * 8, 92), (x + s * 20, 210), (x + s * 2, 330), (x + s * 26, 430), (x + s * 8, 590)]).trait(30)                       # montant arrière et pied
            d.courbe([(x - s * 40, 590), (x - s * 66, 470), (x - s * 52, 402)]).trait(26)                                                         # pied avant
            d.courbe([(x + s * 6, 262), (x - s * 46, 250), (x - s * 92, 268), (x - s * 104, 312), (x - s * 74, 330)]).trait(24)                     # accoudoir en crosse
            d.courbe([(x - s * 62, 330), (x - s * 70, 372), (x - s * 50, 404)]).trait(18)
            for (cx, cy, r, a) in ((x - s * 24, 490, 40, .4), (x - s * 22, 352, 26, 2.2)):
                O_volute(d, cx, cy, r, a, s)
            d.rond(x + s * 8, 84, 22).plein()
            d.ligne([(x - s * 74, 594), (x + s * 34, 594)]).trait(20)
        d.ligne([(160, 470), (840, 470)]).trait(13)

    def lattes(d):
        for y, b in ((126, 46), (190, 46), (254, 46)):
            d.ligne([(118, y - b / 2), (882, y - b / 2 - 3), (884, y + b / 2), (116, y + b / 2 + 2)], True).plein()
        for y, b, e in ((380, 40, 0), (424, 44, 16)):
            d.ligne([(112 - e, y - b / 2), (888 + e, y - b / 2), (894 + e, y + b / 2), (106 - e, y + b / 2)], True).plein()

    def une(fn, a, b, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **o), d.alpha()
    bois, ab = une(lattes, "C98450", "8A4E28", bord=("FFE3B4", .8, 4), ombre=(0, 10, 14, .55), relief=.25, grain=.09)
    d = Dessin(w, h)
    r = np.random.default_rng(4)
    for y in (126, 190, 254, 380, 424):
        for k in range(4):
            y_ = y - 14 + 9 * k
            d.courbe([(x, y_ + 2.5 * math.sin(x * .016 + r.uniform(0, 6))) for x in range(110, 900, 60)]).trait(1.6)
        d.rond(r.uniform(250, 750), y + r.uniform(-6, 6), 7, 4).trait(1.8)
    bois = Q.sur(bois, decoupe(d.alpha() * ab, "5E3216", ombre=None, relief=0, grain=0, opaque=.55))
    fer, af = une(fonte, "62718C", "252D40", bord=("DCEBFF", .9, 4), ombre=(0, 8, 12, .55), relief=.35, grain=.06)
    d = Dessin(w, h)
    for s in (-1, 1):
        for y in (126, 190, 254, 402):
            d.rond(500 + s * 366, y, 7).plein()
    fer = Q.sur(fer, decoupe(d.alpha(), "C8D6EC", "7E8CA8", ombre=(0, 2, 3, .5), relief=.2, grain=0))
    am = np.maximum(ab, af)
    return bois, fer, ab, af, decoupe(np.maximum(neige_sur(ab, 26, 3), neige_sur(af, 24, 5)), "FFFFFF", "C9DCF4", bord=("FFFFFF", .6, 3), ombre=(0, 4, 7, .30), relief=.14, grain=.03), am


def O_volute(d, x, y, r, a0, s):
    P_ = [(x + s * (r * (1 - q / 26)) * math.cos(a0 + q * .33), y + (r * (1 - q / 26)) * math.sin(a0 + q * .33)) for q in range(22)]
    d.courbe(P_).trait(11)


def rouge_gorge(R=64):
    """Rouge-gorge : corps et tête séparés, pour qu'il regarde autour de lui."""
    w, h = 4 * R, 4 * R
    cx, cy = 2 * R, 2.3 * R
    d = Dessin(w, h)
    d.ligne([(cx - 12, cy + .8 * R), (cx - 18, cy + 1.45 * R)]).trait(5)
    d.ligne([(cx + 12, cy + .8 * R), (cx + 8, cy + 1.45 * R)]).trait(5)
    pat = decoupe(d.alpha(), "6A4630", ombre=None, relief=0, grain=0)
    d = Dessin(w, h)
    d.courbe([(cx - .5 * R, cy - .9 * R), (cx + .55 * R, cy - .75 * R), (cx + 1.0 * R, cy + .15 * R), (cx + .45 * R, cy + .95 * R), (cx - .55 * R, cy + .9 * R), (cx - .95 * R, cy + .1 * R)], True, .9).plein()
    d.courbe([(cx + .7 * R, cy + .2 * R), (cx + 1.85 * R, cy + .55 * R), (cx + 1.8 * R, cy + .85 * R), (cx + .5 * R, cy + .7 * R)], True, .4).plein()
    c = decoupe(d.alpha(), "9A7650", "5E4430", bord=("F2D9B0", .6, 3), ombre=(0, 6, 9, .45), relief=.2)
    d = Dessin(w, h)
    d.courbe([(cx - .9 * R, cy - .1 * R), (cx - .1 * R, cy - .55 * R), (cx + .05 * R, cy + .25 * R), (cx - .35 * R, cy + .55 * R), (cx - .8 * R, cy + .4 * R)], True, .9).plein()
    c = Q.sur(c, decoupe(d.alpha(), "FF8A44", "D8541E", bord=("FFD9A8", .5, 2), ombre=None, relief=.15))
    d = Dessin(w, h)
    d.courbe([(cx - .7 * R, cy + .5 * R), (cx + .05 * R, cy + .35 * R), (cx + .1 * R, cy + .85 * R), (cx - .45 * R, cy + .9 * R)], True, .9).plein()
    c = Q.sur(c, decoupe(d.alpha(), "FFF6E6", "D9CDBE", ombre=None, relief=.1))
    d = Dessin(w, h)
    d.courbe([(cx + .0 * R, cy - .35 * R), (cx + .95 * R, cy + .05 * R), (cx + 1.2 * R, cy + .5 * R), (cx + .25 * R, cy + .45 * R)], True, .8).plein()
    c = Q.sur(c, decoupe(d.alpha(), "86623E", "4C3424", bord=("E8CFA4", .6, 2), ombre=(0, 3, 5, .4), relief=.2))
    t = Dessin(w, h)
    t.rond(2 * R, 2 * R, .66 * R, .60 * R).plein()
    te = decoupe(t.alpha(), "9A7650", "6E5038", bord=("F2D9B0", .6, 3), ombre=(0, 4, 6, .35), relief=.2)
    t = Dessin(w, h)
    t.courbe([(1.38 * R, 1.95 * R), (1.75 * R, 1.62 * R), (2.05 * R, 1.95 * R), (1.95 * R, 2.5 * R), (1.5 * R, 2.45 * R)], True, .9).plein()
    te = Q.sur(te, decoupe(t.alpha(), "FF8A44", "E0602A", ombre=None, relief=.1))
    t = Dessin(w, h)
    t.ligne([(1.42 * R, 1.88 * R), (1.02 * R, 2.02 * R), (1.42 * R, 2.10 * R)], True).plein()
    te = Q.sur(te, decoupe(t.alpha(), "4A3A34", ombre=None, relief=0, grain=0))
    t = Dessin(w, h)
    t.rond(1.78 * R, 1.84 * R, .115 * R).plein()
    te = Q.sur(te, decoupe(t.alpha(), "140C0C", ombre=None, relief=0, grain=0))
    t = Dessin(w, h)
    t.rond(1.745 * R, 1.80 * R, .04 * R).plein()
    te = Q.sur(te, decoupe(t.alpha(), "FFFFFF", ombre=None, relief=0, grain=0))
    return Q.sur(pat, c), te


def reverbere(h=760):
    w = 220
    d = Dessin(w, h)
    x = w / 2
    d.ligne([(x, 170), (x, h - 16)]).trait(15)
    d.ligne([(x, h - 120), (x, h - 16)]).trait(28)
    d.rond(x, h - 130, 20, 12).plein()
    d.rond(x, 196, 17, 11).plein()
    d.ligne([(x - 52, 60), (x + 52, 60), (x + 34, 30), (x - 34, 30)], True).plein()
    d.ligne([(x - 40, 168), (x + 40, 168), (x + 30, 182), (x - 30, 182)], True).plein()
    d.ligne([(x, 30), (x, 12)]).trait(8)
    for s in (-1, 1):
        d.ligne([(x + s * 46, 60), (x + s * 34, 168)]).trait(6)
    fer = decoupe(d.alpha(), "3E4A66", "161D30", bord=("CFE0FF", .8, 3), ombre=(0, 8, 12, .5), relief=.3)
    d = Dessin(w, h)
    d.ligne([(x - 44, 62), (x + 44, 62), (x + 33, 166), (x - 33, 166)], True).plein()
    v = decoupe(d.alpha(), "FFF1C4", "FFC061", ombre=None, relief=.05)
    return Q.sur(v, fer), neige_sur(d.alpha() * 0 + _masque_toit(w, h, x), 16, 2)


def _masque_toit(w, h, x):
    d = Dessin(w, h)
    d.ligne([(x - 54, 62), (x + 54, 62), (x + 34, 30), (x - 34, 30)], True).plein()
    return d.alpha()


class Banc(Q.Question):
    """Un parc sous la neige à l'heure bleue. Un banc aux bras de fonte et aux lattes de bois ; un thermomètre sur la fonte, un sur le bois, au même niveau. Un rouge-gorge regarde."""
    debut, transition = "i1_affirmation:debut+0.42", ("traversee", .62, dict(cx=540, cy=900, flash=.10))
    n, bloc, verdict = 1, "i1", "FAUX"
    lignes = ("À la *même* température,", "le *métal* est plus froid", "que le *bois*.")

    def monter(self):
        v = self.v
        self.tm, self.tt, self.tb = v("i1_affirmation:métal"), v("i1_affirmation:température"), v("i1_affirmation:bois")
        self.ciel = fond([(0, "14265A"), (.22, "36579E"), (.40, "86A4D6"), (.50, "F2D2C4"), (.56, "FFE3C4"), (.64, "A9BEDF"), (1, "6F8CC0")])
        self.et = Etoiles(240, 3, 0, 520)

        def rang(w, tete, corps, y, z, g, c0, c1, n, genres, hh, neige=.95):
            r = np.random.default_rng(g)
            L = [(float(w * (k + .5) / n + r.uniform(-50, 50)), float(r.uniform(.55, 1) * hh), genres[int(r.integers(len(genres)))], int(r.integers(90))) for k in range(n)]
            return bande(w, tete, corps, y, z, 22, g, 2.0, "colline", c0, c1, plantes=lambda d, yc: [V.arbre(d, x, yc[int(min(max(x, 0), len(yc) - 1))] + 6, h, gg, ge) for x, h, ge, gg in L], bord=("FFFFFF", neige, 6))
        self.fo = [rang(1700, 330, 300, 830, 9.0, 3, "93ABD6", "7C96C8", 20, ("pin", "mort"), 250), rang(1700, 480, 320, 880, 6.0, 8, "6A86BE", "5A76B0", 13, ("pin", "mort", "pin"), 400),
                   rang(1900, 640, 360, 930, 4.0, 15, "3E5A96", "33508C", 8, ("mort", "pin", "mort"), 590)]
        # sol de neige : trois nappes claires
        self.so = [bande(1900, 60, 520, 960, 3.2, 16, 5, 1.6, "colline", "DCE9FA", "9DB8E2", bord=("FFFFFF", .8, 4)), bande(1900, 60, 620, 1190, 2.1, 18, 12, 1.4, "colline", "EDF4FF", "A9C2EA", bord=("FFFFFF", .8, 4)),
                   bande(2000, 80, 620, 1600, 1.35, 34, 21, 1.3, "colline", "F6FAFF", "86A4D8", bord=("FFFFFF", .9, 6))]
        self.br = branche_baies(5)
        self.pa = pas_oiseau()
        self.bois, self.fer, self.ab, self.af, self.ne, _ = banc_de_parc()
        self.ga, self.gf = cv2.resize(flou(self.ab, 3), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(flou(self.af, 2), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        self.re, n = reverbere()
        self.ren = decoupe(n, "FFFFFF", "D0E0F6", ombre=None, relief=.1)
        self.th = thermometre()
        self.oc, self.ot = rouge_gorge()
        self.nei = B.Meteo("neige", 300, 4)
        self.nei2 = B.Meteo("neige", 90, 9)
        self.to = K.Touffes(30, 1990, (.95, 1.35), 23, "B9C8E6", "5E78AE", (120, 380), (.55, 1.0), bord=("FFFFFF", .9, 3), etage=160)
        d = Dessin(900, 180)
        d.rond(450, 90, 420, 60).plein()
        self.om = flou(d.alpha(), 18)

    def _banc(self, img, cam, t):
        x, y, k = cam.point(500, 896, 2.3)
        k *= 1.16
        N.voile(img, _poser_masque(self.om, x, y + 262 * k, k), col("2A3E78"), .55)
        for tex in (self.fer, self.bois):
            poser_libre(img, tex, x, y, k * .86)
        # éclat du métal, puis chaleur du bois, quand la voix les nomme
        for m, tk, c, f in ((self.gf, self.tm, "A8D0FF", .62), (self.ga, self.tb, "FFB060", .55)):
            w = t - tk
            if -.1 < w < 1.5:
                h, l = m.shape
                u = np.arange(l)[None, :] / l
                b = np.exp(-((u - (-.15 + 1.3 * sat(w / .9))) / .16) ** 2) * .9 + .38 * cloche(w, 0, .25, .8, 1.5)
                g = (m * b * 255)
                tx = np.dstack([g * col(c)[0], g * col(c)[1], g * col(c)[2], np.zeros_like(g)]).clip(0, 255).astype(np.uint8)
                poser_libre(img, tx, x, y, k * .86 * 2, 0, f, 1)
        poser_libre(img, self.ne, x, y, k * .86)
        return x, y, k * .86

    def decor(self, t):
        u = self.u(t)
        cam = Camera(x=-34 + 62 * u, y=26 - 34 * u, z=.26 * doux(u))
        img = self.ciel.copy()
        self.et.poser(img, cam, t, .55)
        halo(img, 560, 900, 620, "FFD9B8", .32)
        for i, c in enumerate(self.fo):
            c.poser(img, cam)
            if i < 2:
                brume(img, 760 + 60 * i, 960 + 30 * i, "DCE6FA", .26, t, graine=3.0 * i)
        self.so[0].poser(img, cam)
        for x0, y0, z, e in ((928, 720, 3.3, .78), (34, 800, 2.5, 1.0)):
            x, y, k = cam.point(x0, y0, z)
            f = 1 + .04 * math.sin(6 * t + x0)
            halo(img, x, y - 262 * k * e, 300 * e, "FFC061", .52 * f)
            poser_libre(img, self.re, x, y, k * e)
            poser_libre(img, self.ren, x, y, k * e)
            halo(img, x, y - 262 * k * e, 82 * e, "FFF0CC", .75 * f)
        self.so[1].poser(img, cam)
        self.nei.poser(img, t, 1)
        x, y, k = self._banc(img, cam, t)
        on = .55 * cloche(t, self.tt - .1, self.tt + .25, self.tt + 1.0, self.tt + 1.7)
        niv = .40
        for dx, dy, r in ((-372, -6, -.05), (238, -60, .04)):
            poser_thermo(img, self.th, x + dx * k, y + dy * k, .80 * k, niv, r + .012 * math.sin(1.3 * t + dx), 1, on)
        # le rouge-gorge, sur le dossier : il sautille, regarde à gauche, à droite
        s = max(0.0, math.sin(2.2 * t + .6)) ** 10 * 16
        bx, by = x + 128 * k, y - 262 * k - s
        poser_libre(img, self.oc, bx, by, .92 * k, .03 * math.sin(3 * t))
        g = math.sin(.9 * t) > -.2
        poser_libre(img, self.ot, bx - 12 * k, by - 46 * k + 2 * math.sin(5 * t), .92 * k, .10 * math.sin(1.7 * t), 1, sx=1 if g else -1)
        for q in range(9):                                                            # une trace de petits pas dans la neige fraîche
            x_, y_, k_ = cam.point(170 + 74 * q, 1385 + 46 * math.sin(.55 * q) - 9 * q, 1.7)
            poser_libre(img, self.pa, x_, y_ + (10 if q % 2 else -10), (.9 - .035 * q) * k_, 1.45 + .10 * math.sin(q), .75)
        self.so[2].poser(img, cam)
        for X, Y_, z, e, r, sx in ((-10, 1790, 1.15, .92, .05, 1), (1100, 1880, 1.02, 1.02, -.06, -1)):
            x_, y_, k_ = cam.point(X, Y_, z)
            K.pencher(img, self.br, x_, y_, e * k_, r + .03 * math.sin(1.1 * t + X), 1, sx=sx)
        self.to.poser(img, Camera(x=cam.x, z=.05 * u), t, 1)
        self.nei2.poser(img, 1.9 * t, .9)
        eclat(img, .76, .36)
        return img


def branche_baies(graine=1, w=1000, h=900):
    """Arbuste à baies rouges, chargé de neige."""
    r = np.random.default_rng(graine)
    d, b = Dessin(w, h), Dessin(w, h)

    def br(x, y, a, L, e):
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        d.courbe([(x, y), ((x + x2) / 2 + r.uniform(-8, 8), (y + y2) / 2 + r.uniform(-8, 8)), (x2, y2)]).trait(e)
        if L > 46:
            for s in (-1, 1):
                br(x2, y2, a + s * r.uniform(.25, .62), L * r.uniform(.60, .80), e * .68)
        for q in range(2):
            u = r.uniform(.3, 1)
            b.rond(x + (x2 - x) * u + r.uniform(-16, 16), y + (y2 - y) * u + r.uniform(-16, 16), r.uniform(7.5, 11)).plein()
    for a in (-2.0, -1.55, -1.15, -.85):
        br(w * .45, h - 14, a, 165, 12)
    t = decoupe(d.alpha(), "6A4A4A", "3A2430", bord=("E8D0D0", .5, 2), ombre=(0, 5, 8, .4))
    n = decoupe(np.clip(neige_sur(d.alpha(), 12, 3) * 1.0, 0, 1), "FFFFFF", "D4E4FA", ombre=None, relief=.1)
    return Q.sur(Q.sur(t, decoupe(b.alpha(), "F2523F", "A81C22", bord=("FFD9D0", .9, 3), ombre=(0, 3, 4, .5), relief=.3)), n)


def pas_oiseau():
    d = Dessin(60, 60)
    for a in (-.55, 0, .55):
        d.ligne([(30, 40), (30 + 26 * math.sin(a), 40 - 26 * math.cos(a))]).trait(4)
    d.ligne([(30, 40), (30, 54)]).trait(4)
    return decoupe(d.alpha(), "6E8CC6", ombre=None, relief=0, grain=0, opaque=.8)


def _poser_masque(m, x, y, k):
    """Masque flou placé à l'écran, au quart."""
    h, w = m.shape
    return cv2.warpAffine(m, np.float32([[k / 4, 0, (x - w / 2 * k) / 4], [0, k / 4, (y - h / 2 * k) / 4]]), (W // 4, H // 4), flags=cv2.INTER_LINEAR)


def empreinte_main(h=520):
    """Empreinte d'une main ouverte, vue de face (masque doux)."""
    w = int(h * .92)
    d = Dessin(w, h)
    s = h / 520
    d.courbe([(150 * s, 300 * s), (238 * s, 276 * s), (322 * s, 300 * s), (338 * s, 400 * s), (290 * s, 486 * s), (190 * s, 490 * s), (136 * s, 410 * s)], True, .8).plein()
    for x, y, a, L, e in ((168, 300, -.20, 170, 52), (222, 282, -.05, 205, 54), (278, 284, .09, 190, 52), (326, 306, .26, 142, 46)):
        d.ligne([(x * s, y * s), ((x + L * math.sin(a)) * s, (y - L * math.cos(a)) * s)]).trait(e * s)
    d.ligne([(160 * s, 430 * s), (62 * s, 330 * s)]).trait(54 * s)
    return d.alpha()


def chaleur(m, u):
    """Empreinte en couleurs de chaleur : du jaune (chaud) au bleu (froid) selon u de 1 à 0 ; texture additive."""
    g = flou(m, 9)
    c = cles([(0, [(0, "1E4FA8"), (.5, "3C7AD8"), (1, "7AB0F0")]), (.45, [(0, "7A2A8A"), (.5, "C8446A"), (1, "F08A5A")]), (1, [(0, "C8321E"), (.5, "FF8A2A"), (1, "FFE9A0")])], u)
    P_, C_ = np.float32([p for p, _ in c]), np.float32([col(q) for _, q in c])
    rgb = np.dstack([np.interp(g, P_, C_[:, k]) for k in range(3)]).astype(np.float32)
    return rgb, g


class Niveau(Q.Reponse):
    """Le banc de tout près : à gauche la fonte givrée, à droite le bois ; deux thermomètres, un trait d'or relie les deux niveaux, exactement à la même hauteur.
    Puis deux empreintes de main : la fonte a déjà pris la chaleur de la sienne, celle du bois reste chaude."""
    debut, transition, verdict = "i1_p1:debut-0.20", ("traversee", .50, dict(cx=462, cy=880)), "FAUX"
    titres = (("i1_p1:ils", "i1_p1:le-0.1", ["La *même* température"], {}), ("i1_p1:le", None, ["Juste plus froid", "au *toucher*"], {}))

    def monter(self):
        v = self.v
        self.tm, self.tl = v("i1_p1:même"), v("i1_p1:le")
        self.te = v("i1_p1:paraît") - .15
        # fonte : plaque martelée, rivets, givre
        h, w = 2000, 620
        n = N.bruit(w // 2, h // 2, 3.1, 1.7, .030, .030, 2, 5, .55, 0, .6)
        n = cv2.resize((n - n.min()) / np.ptp(n), (w, h), interpolation=cv2.INTER_LINEAR)
        rel = np.roll(flou(n, 2), 3, 0) - np.roll(flou(n, 2), -3, 0)
        y = np.linspace(0, 1, h)[:, None]
        rgb = (melt("5E6E8C", "2A3450", .5)[None, None] * (1.05 - .35 * y[..., None]) * (1 + .9 * rel[..., None] + .22 * (n[..., None] - .5))).astype(np.float32)
        fer = image8(np.clip(rgb, 0, 1))
        d = Dessin(w, h)
        for q in range(9):
            for x in (70, w - 74):
                d.rond(x, 130 + 220 * q, 26).plein()
        fer = Q.sur(fer, decoupe(d.alpha(), "8C9CBC", "46536F", bord=("F0F8FF", .9, 4), ombre=(0, 7, 10, .7), relief=.5))
        g = Dessin(w, h)
        r = np.random.default_rng(6)
        for _ in range(46):
            c = int(r.integers(4))
            x, y_ = ((0, r.uniform(0, h)), (w, r.uniform(0, h)), (r.uniform(0, w), 0), (r.uniform(0, w), h))[c]
            Q.fougere_givre(g, x, y_, r.uniform(90, 300), math.atan2(h / 2 - y_, w / 2 - x) + r.uniform(-.7, .7), r)
        self.fer = Q.sur(fer, decoupe(g.alpha(), "EAF6FF", ombre=None, relief=0, grain=0, opaque=.50))
        # bois : lattes verticales, veines, neige dans les joints
        d = Dessin(w, h)
        L = w / 3
        for q in range(3):
            d.ligne([(q * L + 7, 0), ((q + 1) * L - 7, 0), ((q + 1) * L - 7, h), (q * L + 7, h)], True).plein()
        t = decoupe(d.alpha(), "D08E58", "935630", bord=("FFE6BC", .8, 4), ombre=(4, 6, 10, .7), relief=.3, grain=.10)
        v_ = Dessin(w, h)
        for q in range(3):
            for k in range(8):
                x0 = q * L + 22 + (L - 44) * k / 7
                f, p = r.uniform(.002, .004), r.uniform(0, 6)
                v_.courbe([(x0 + 9 * math.sin(yy * f + p) + (14 * math.exp(-((yy - 700 - 300 * q) / 120) ** 2) * (1 if k > 3 else -1)), yy) for yy in range(0, h + 1, 80)]).trait(2.0)
            v_.rond(q * L + L / 2, 700 + 300 * q, 13, 30).trait(3)
            v_.rond(q * L + L / 2, 700 + 300 * q, 6, 16).plein()
        self.bois = Q.sur(Q.sur(image8(np.broadcast_to(col("4A2A18"), (h, w, 3)).copy()), t), decoupe(v_.alpha() * d.alpha(), "5A3018", ombre=None, relief=0, grain=0, opaque=.60))
        self.th = thermometre(620, 104)
        self.ma = cv2.resize(empreinte_main(560), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        self.nei = B.Meteo("neige", 120, 14)
        self.po = Poussieres(120, 9, (.9, .95, 1), 2.0, 100, 1800, (6, 14), (.5, 2.2))

    def _main(self, img, x, y, t, t0, tau):
        """Empreinte posée en t0, qui perd sa chaleur en tau secondes."""
        w = t - t0
        if w <= 0:
            return
        a, u = pas(0, .22, w), math.exp(-max(w - .25, 0) / tau)
        rgb, g = chaleur(self.ma, u)
        al = np.clip(g * 1.5, 0, 1) * a * (.62 + .30 * u)
        tx = vers8(rgb, al)
        e = 2 * (1 + .10 * math.exp(-9 * w))
        halo(img, x, y, 330, mix(col("3C7AD8"), col("FF8A2A"), u), .50 * a * u)
        poser_libre(img, tx, x, y, e, 0, 1)

    def decor(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        z = 1.05 + .05 * u
        for tex, x, s in ((self.fer, 232, 1), (self.bois, 874, -1)):
            poser_libre(img, tex, x - 7 * s * math.sin(.5 * t), 960 - 30 * u, z)
        # lumière rasante qui glisse, plus froide à gauche, plus chaude à droite
        K.lueur_mouvante(img, t, "CFE4FF", .12, graine=3)
        halo(img, 200 + 90 * math.sin(.7 * t), 620, 520, "BFE0FF", .26)
        halo(img, 900 + 60 * math.sin(.6 * t), 700, 560, "FFB870", .24)
        c = pas(self.tl - .25, self.tl + .25, t)
        # les empreintes, sous les thermomètres
        self._main(img, 262, 1170, t, self.te, .55)
        self._main(img, 750, 1170, t, self.te, 9.0)
        d = Dessin(W // 2, H // 2)
        d.ligne([(272, -10), (272, 970)]).trait(7)
        N.voile(img, d.alpha(), col("FFFFFF"), .90)                                                  # cordon de neige entre les deux matières
        k = ressort((t - self.t0 - .05) / .7, 1.6, 5)
        niv, L = .42, []
        for x, r in ((262, -.03), (750, .03)):
            yy = mix(mix(1500, 905, k), 742, c)
            e = mix(.96, .50, c)
            L.append(poser_thermo(img, self.th, x, yy, e, niv, r * math.sin(.9 * t) * .6, 1, .35 * cloche(t, self.tm - .1, self.tm + .3, self.tl - .3, self.tl + .1)))
        q = sortie((t - self.tm) / .55) * (1 - pas(self.tl - .25, self.tl + .1, t))
        if q > 0:                                                                                    # le trait d'or : même niveau
            (x0, y0), (x1, y1) = L
            d = Dessin(W // 2, H // 2)
            d.c.set_dash([11, 8])
            d.ligne([(40, y0 / 2), ((60 + (W - 150) * q) / 2, mix(y0, y1, q) / 2)]).trait(3.4)
            a = d.alpha()
            N.ajouter(img, cv2.GaussianBlur(a, (0, 0), 5)[..., None] * col("FFD070"), 1.2, True)
            N.voile(img, a, col("FFE9A8"), 1.0)
            for x, y in L:
                halo(img, x, y, 60, "FFE9A8", .7 * q)
        self.nei.poser(img, t, .8)
        self.po.poser(img, Camera(), t, .5) if False else None
        D_ombre(img)
        return img


def D_ombre(img, f=.42):
    """Coins assombris : le regard reste au centre."""
    N.voile(img, _coins(), (.02, .03, .08), f)




@functools.lru_cache(maxsize=1)
def _coins():
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    r = np.hypot((x - W / 16) / (W / 16) * .82, (y - H / 16) / (H / 16) * .86)
    return np.clip((r - .58) / .62, 0, 1) ** 1.6


def main_index(w=560, h=1280):
    """Main gantée d'un pull de laine, l'index tendu vers le bas, ongle visible. Renvoie (manche, peau) : la peau peut bleuir sans la laine. Le bout du doigt est en (190, h - 40)."""
    y0 = h - 40

    def une(fn, a, b=None, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **{**dict(bord=("FFF0DC", .75, 4), ombre=(0, 8, 13, .45), relief=.28), **o})
    sec = dict(bord=None, ombre=None, relief=0, grain=0)
    c0, c1 = "F8C8A2", "E49A72"
    pouce = une(lambda d: d.courbe([(132, y0 - 640), (80, y0 - 590), (48, y0 - 500), (52, y0 - 424), (88, y0 - 404), (122, y0 - 440), (150, y0 - 540)], True, .9).plein(), c0, c1)
    plies = None
    for x, l, bas in ((452, 82, 424), (374, 90, 392), (290, 92, 380)):
        f = une(lambda d: d.courbe([(x - l / 2, y0 - 640), (x - l / 2 - 2, y0 - bas - 40), (x - l * .36, y0 - bas), (x, y0 - bas + 12), (x + l * .36, y0 - bas), (x + l / 2 + 2, y0 - bas - 40), (x + l / 2, y0 - 640)], True, .7).plein(), c0, c1)
        plies = f if plies is None else Q.sur(plies, f)
    plies = Q.sur(plies, une(lambda d: [d.courbe([(x - 24, y0 - b_), (x, y0 - b_ + 9), (x + 24, y0 - b_)]).trait(4.5) for x, b_ in ((452, 486), (374, 462), (290, 450))], "C46E4C", **{**sec, "opaque": .6}))
    paume = une(lambda d: d.courbe([(128, y0 - 560), (112, y0 - 690), (134, y0 - 830), (466, y0 - 830), (498, y0 - 690), (492, y0 - 560), (400, y0 - 500), (250, y0 - 490), (150, y0 - 500)], True, .8).plein(), c0, c1)
    index = une(lambda d: d.courbe([(138, y0 - 620), (138, y0 - 430), (136, y0 - 300), (130, y0 - 180), (138, y0 - 66), (190, y0), (242, y0 - 66), (250, y0 - 180), (244, y0 - 300), (242, y0 - 430), (242, y0 - 620)], True, .75).plein(), c0, c1)
    lignes = une(lambda d: [d.courbe([(150, y0 - y_), (190, y0 - y_ + c_), (230, y0 - y_)]).trait(4.5) for y_, c_ in ((196, 9), (212, 7), (392, 10), (408, 7))], "C46E4C", **{**sec, "opaque": .6})
    ongle = une(lambda d: d.courbe([(156, y0 - 104), (164, y0 - 130), (190, y0 - 138), (216, y0 - 130), (224, y0 - 104), (218, y0 - 48), (190, y0 - 30), (162, y0 - 48)], True, .85).plein(), "FFE6DC", "F4B8A8", bord=("FFFFFF", .9, 3), ombre=(0, 2, 3, .3))
    peau = Q.sur(Q.sur(Q.sur(Q.sur(Q.sur(pouce, plies), paume), index), lignes), ongle)
    manche = une(lambda d: d.ligne([(104, -20), (500, -20), (520, y0 - 850), (86, y0 - 850)], True).plein(), "5A8AC0", "2E4E86", bord=("DCEBFF", .6, 4))
    manche = Q.sur(manche, une(lambda d: [d.ligne([(x, yy), (x + 11, yy + 15), (x + 22, yy)]).trait(4) for yy in range(0, int(y0 - 880), 30) for x in range(100, 500, 26)], "BCD4F4", **{**sec, "opaque": .40}))
    poignet = une(lambda d: d.courbe([(78, y0 - 880), (300, y0 - 868), (528, y0 - 880), (522, y0 - 790), (300, y0 - 776), (84, y0 - 790)], True, .4).plein(), "FFF8EC", "D8CDBE", ombre=(0, 9, 12, .5))
    poignet = Q.sur(poignet, une(lambda d: [d.ligne([(x, y0 - 868), (x, y0 - 792)]).trait(5) for x in range(106, 520, 24)], "B8A894", **{**sec, "opaque": .55}))
    return Q.sur(manche, poignet), peau


class Conduction(Q.Reponse):
    """Schéma : deux mains, l'index posé. À gauche il touche le métal, à gauche, et le bois, à droite. Dans le métal, rangs serrés, la chaleur (grains orange) file vers le bas et
    le doigt refroidit ; dans le bois, fibres creuses, elle reste près du doigt, qui reste chaud."""
    debut, transition, verdict = "i1_p2:debut-0.16", ("traversee", .50, dict(cx=262, cy=1120)), "FAUX"
    titres = (("i1_p2:le", None, ["Le métal *emporte*", "ta chaleur"], {}),)

    def monter(self):
        v = self.v
        self.ta, self.tb = self.t0 + .10, v("i1_p2:métal")
        self.tv = v("i1_p2:il")
        # métal : réseau d'atomes en volume
        d = Dessin(120, 120)
        d.rond(60, 60, 46).plein()
        a = d.alpha()
        y, x = np.mgrid[0:120, 0:120].astype(np.float32)
        s = np.clip(1 - np.hypot(x - 44, y - 40) / 74, 0, 1)
        self.at = vers8((melt("4E5F82", "C6D6F0", 0)[None, None] + (melt("C6D6F0", "4E5F82", 0) - melt("4E5F82", "C6D6F0", 0))[None, None] * s[..., None] ** 1.4), a)
        self.pts = [(54 + 78 * i + (39 if j % 2 else 0), 905 + 76 * j) for j in range(14) for i in range(-1, 7)]
        # bois : fibres creuses, en coupe
        r = np.random.default_rng(5)
        w, h = 620, 1200
        d = Dessin(w, h)
        d.c.set_fill_rule(1)
        d.c.rectangle(0, 0, w, h)
        cel = []
        for i in range(6):
            yy = -40.0 - 60 * (i % 2)
            while yy < h:
                L = r.uniform(150, 250)
                x0, x1 = i * 104 + 12, (i + 1) * 104 - 8
                q = 30
                d.ligne([(x0 + q * .6, yy + 9), (x1 - q * .6, yy + 9), (x1, yy + q), (x1, yy + L - q), (x1 - q * .6, yy + L - 9), (x0 + q * .6, yy + L - 9), (x0, yy + L - q), (x0, yy + q)], True)
                cel.append(((x0 + x1) / 2, yy + L / 2, L))
                yy += L
        d.plein()
        self.cel = cel
        fb = np.broadcast_to(np.linspace(1, .55, h)[:, None, None] * col("6A3C22"), (h, w, 3)).copy()
        self.fib = Q.sur(image8(fb.astype(np.float32)), decoupe(d.alpha(), "D69A62", "9C6238", bord=("FFE8C0", .7, 3), ombre=(3, 7, 9, .6), relief=.3, grain=.08))
        self.fond_ = fond([(0, "1A2748"), (.45, "24355E"), (1, "0E1730")])
        self.ml, self.mp = main_index()
        self.bk = [(90, 260, 120, "FFC061"), (560, 190, 90, "FFD79A"), (1000, 330, 140, "FFB45A"), (540, 560, 110, "8FB4FF"), (520, 760, 80, "FFC98A"), (1040, 700, 90, "9CC0FF"), (30, 640, 100, "9CC0FF")]
        self.nei = B.Meteo("neige", 90, 17)
        g = np.random.default_rng(11)
        self.gm = [(float(g.uniform(20, 520)), float(g.uniform(0, 1)), float(g.uniform(.75, 1.25)), float(g.uniform(0, TAU))) for _ in range(150)]
        self.gb = [(float(g.normal(0, 92)), float(abs(g.normal(0, 1))), float(g.uniform(.6, 1.3)), float(g.uniform(0, TAU))) for _ in range(120)]

    def decor(self, t):
        u = self.u(t)
        img = self.fond_.copy()
        K.lueurs(img, [(x, y + 8 * math.sin(.8 * t + x), r, c, .34 + .10 * math.sin(1.3 * t + y)) for x, y, r, c in self.bk])
        self.nei.poser(img, t, .9)
        w = t - self.ta
        ap = ressort(w / .55, 1.5, 5.5)
        yd = mix(300, 885, ap)                                                                       # bas des doigts : ils se posent sur la matière
        on = pas(self.ta + .35, self.ta + .9, t)
        ch = pas(self.ta + .35, self.t1 - .6, t)
        # matière de gauche : atomes qui vibrent, plus fort là où passe la chaleur
        S = []
        for i, (x, y) in enumerate(self.pts):
            p = ((t - self.ta - .35) * 1.15 - (y - 900) / 620) % .62
            f = on * math.exp(-((p - .10) / .13) ** 2) * math.exp(-max((y - 900) / 900 - ch, 0) * 3)
            a = 2.2 + 7 * f
            X, Y_ = x + a * math.sin(21 * t + i * 1.7), y + a * math.cos(19 * t + i * 2.3)
            poser_libre(img, self.at, X, Y_, .86 * (1 + .06 * f), 0, 1, teinte=(1 + 1.1 * f, 1 + .18 * f, 1 - .55 * f))
        poser_libre(img, self.fib, 850, 900, 1.0, ay=0)
        # creux des fibres réchauffés près du doigt
        N.voile(img, _bande_milieu(), col("FFFFFF"), .9)
        L = []
        for x, p, vv, ph in self.gm:                                                                 # métal : des grains qui filent en lignes droites, loin du doigt
            q = (p + (t - self.ta) * .78 * vv) % 1
            if on > 0:
                y = 880 + 1060 * q
                X = 262 + (x - 262) * (.20 + .84 * min(q * 2.2, 1)) + 5 * math.sin(9 * t + ph)
                for z, s_, o_ in ((0, 9.5, .98), (18, 7.0, .62), (34, 4.5, .34)):                # une traînée : on voit qu'elle file
                    L.append([X, y - z, s_, 1.0, .62 - .08 * (z > 0), .18, o_ * on * (1 - q) ** .4])
        for x, p, vv, ph in self.gb:                                                                 # bois : la chaleur avance à petits pas et s'accumule
            y = 888 + p * (28 + 130 * ch) + 7 * math.sin(3 * t * vv + ph)
            X = 808 + x * (.55 + .50 * ch) + 8 * math.sin(2.1 * t * vv + 2 * ph)
            L.append([X, y, 8.0, 1.0, .60, .20, .95 * on * math.exp(-p * .35)])
        if L:
            N.semer(img, np.float32(L), 0)
        halo(img, 808, 905, 300, "FF8A2A", .62 * on * (.7 + .3 * ch))
        halo(img, 262, 900 + 420 * ch, 420, "FF8A3A", .24 * on)
        # les deux doigts : celui du métal bleuit
        fr = on * pas(self.ta + .4, self.tv + 1.0, t)
        for x, te in ((262, mix(np.float32((1, 1, 1)), np.float32((.50, .66, 1.08)), fr)), (808, np.float32((1.03, 1.0, .97)))):
            kw = dict(ech=.74, rot=.012 * math.sin(1.3 * t + x), op=1, ax=190 / 560, ay=1240 / 1280, sx=1 if x < 540 else -1)
            y = yd + 4 * math.sin(1.9 * t + x)
            poser_libre(img, self.ml, x, y, **kw)
            poser_libre(img, self.mp, x, y, teinte=tuple(te), **kw)
        if fr > 0:
            halo(img, 262, 800, 260, "4A8AFF", .42 * fr)
        K.envol(img, t, 120, 420, 1500, 700, 20, 2.6, "FFB060", 2.4, 30, .5 * on, 4)
        D_ombre(img)
        return img

    def textes(self, img, t):
        for txt, x, a in (("Métal", 176, self.ta + .5), ("Bois", 640, self.ta + .75)):
            s = pas(a, a + .25, t) * (1 - pas(self.t1 - .3, self.t1 - .05, t))
            if s > 0:
                Y.assombrir(img, x - 90, 1130, x + 230, 1210, .34 * s, doux=120)
                Y.ecrire(img, txt, x, 1204, "titre", 58, "FFF3D8", s, 0, .9)


@functools.lru_cache(maxsize=1)
def _bande_milieu():
    d = Dessin(W // 2, H // 2)
    d.ligne([(272, 430), (272, 970)]).trait(7)
    return d.alpha()


# ======================================================================= 2. LA GLACE FLOTTE
def _tri(P_, n_int, graine, marge=.0):
    """Triangles d'un polygone : sommets du bord, points intérieurs au hasard, triangulation de Delaunay filtrée."""
    from matplotlib.path import Path
    from scipy.spatial import Delaunay
    r = np.random.default_rng(graine)
    P_ = np.asarray(P_, float)
    Q_ = []
    for a, b in zip(P_, np.roll(P_, -1, 0)):
        n = max(int(np.hypot(*(b - a)) // 90), 1)
        Q_ += [a + (b - a) * k / n for k in range(n)]
    Q_ = np.array(Q_)
    pa = Path(P_)
    x0, y0, x1, y1 = *P_.min(0), *P_.max(0)
    I = []
    while len(I) < n_int:
        q = np.array([r.uniform(x0, x1), r.uniform(y0, y1)])
        if pa.contains_point(q) and (not I or min(np.hypot(*(q - w)) for w in I) > 52) and np.hypot(*(Q_ - q).T).min() > 34:
            I.append(q)
        elif r.uniform() < .002:
            break
    S = np.vstack([Q_, np.array(I).reshape(-1, 2)])
    T = [t for t in Delaunay(S).simplices if pa.contains_point(S[t].mean(0))]
    return S, T


def glace_facettes(w, h, P_, c_haut, c_bas, graine=1, n=60, lum=(-.6, -.8), contraste=.30, bord=("FFFFFF", .9, 4), ombre=(0, 10, 18, .45), y0=None, y1=None):
    """Bloc de glace en facettes de papier : chaque triangle a sa teinte selon son orientation simulée."""
    S, T = _tri(P_, n, graine)
    r = np.random.default_rng(graine + 50)
    im = np.zeros((h, w, 3), np.float32)
    y0 = min(p[1] for p in P_) if y0 is None else y0
    y1 = max(p[1] for p in P_) if y1 is None else y1
    cx = np.mean([p[0] for p in P_])
    rgb = cairo_rgb(w, h)
    for t in T:
        c = S[t].mean(0)
        u = float(np.clip((c[1] - y0) / max(y1 - y0, 1), 0, 1))
        ex = (c[0] - cx) / max(w / 2, 1)
        k = 1 + contraste * (r.uniform(-.7, .7) + .7 * (lum[0] * ex) + .18 * lum[1] * (u - .5))
        q = np.clip(melt(c_haut, c_bas, u) * k, 0, 1)
        rgb.c.set_source_rgb(*map(float, q))
        rgb.ligne(S[t], True).plein(True)
        rgb.trait(1.4)
    im = rgb.rgba()[..., :3].astype(np.float32) / 255
    d = Dessin(w, h)
    d.ligne(P_, True).plein()
    m = d.alpha()
    a = Dessin(w, h)
    for t in T:
        a.ligne(S[t], True)
    a.trait(1.3)
    im = im + (a.alpha() * m)[..., None] * .10
    g = papier(h, w, 3)
    im *= (1 + .04 * g)[..., None]
    if bord:
        e = np.roll(flou(m, 2), int(bord[2]), 0)
        im += (np.clip(m - e, 0, 1) * bord[1])[..., None] * col(bord[0])
    A = m
    if ombre:
        s = flou(np.roll(m, ombre[1], 0), ombre[2]) * ombre[3]
        A = m + s * (1 - m)
        im = im * (m / np.maximum(A, 1e-4))[..., None]
    return vers8(im, A), m


def cairo_rgb(w, h):
    d = Dessin(w, h)
    d.c.set_source_rgba(0, 0, 0, 1)
    d.c.paint()
    d.c.set_antialias(1)
    return d


def phoque(L=420):
    """Phoque couché sur la glace, tête et corps séparés (il regarde vers la droite)."""
    w, h = int(L * 1.25), int(L * .72)
    X, Yy = lambda u: L * .12 + u * L, lambda v: h * .90 - v * L

    def une(fn, a, b=None, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **{**dict(bord=("FFFFFF", .6, 3), ombre=(0, 7, 11, .45), relief=.25), **o})
    q = une(lambda d: d.courbe([(X(.02), Yy(.10)), (X(-.09), Yy(.24)), (X(-.02), Yy(.22)), (X(.02), Yy(.28)), (X(.10), Yy(.13))], True, .7).plein(), "7C8EA8", "4A5A78")
    c = une(lambda d: d.courbe([(X(.02), Yy(.09)), (X(.14), Yy(.17)), (X(.36), Yy(.29)), (X(.60), Yy(.34)), (X(.76), Yy(.30)), (X(.84), Yy(.16)), (X(.78), Yy(.02)), (X(.50), Yy(-.01)), (X(.20), Yy(.01))], True, .9).plein(), "A9B8CE", "63749A")
    v = une(lambda d: d.courbe([(X(.20), Yy(.02)), (X(.48), Yy(.10)), (X(.72), Yy(.15)), (X(.81), Yy(.10)), (X(.76), Yy(.02)), (X(.50), Yy(.0))], True, .9).plein(), "E9F0F8", "BCCADD", ombre=None)
    n = une(lambda d: d.courbe([(X(.62), Yy(.14)), (X(.70), Yy(.02)), (X(.84), Yy(-.02)), (X(.80), Yy(.05)), (X(.70), Yy(.16))], True, .8).plein(), "7C8EA8", "4A5A78")

    def taches(d):
        r = np.random.default_rng(3)
        for _ in range(26):
            d.rond(X(r.uniform(.18, .72)), Yy(r.uniform(.13, .28)), r.uniform(3, 8), r.uniform(2, 5)).plein()
    t = une(taches, "5A6A8C", "5A6A8C", bord=None, ombre=None, relief=0)
    corps = Q.sur(Q.sur(Q.sur(Q.sur(q, c), t), v), n)
    W_ = int(L * .5)
    d = Dessin(W_, W_)
    d.courbe([(W_ * .22, W_ * .58), (W_ * .28, W_ * .30), (W_ * .50, W_ * .20), (W_ * .74, W_ * .30), (W_ * .86, W_ * .50), (W_ * .74, W_ * .66), (W_ * .46, W_ * .72)], True, .9).plein()
    te = decoupe(d.alpha(), "B4C2D6", "7888A8", bord=("FFFFFF", .7, 3), ombre=(0, 5, 8, .4), relief=.25)
    for (x, y, r, c0) in ((.60, .40, .050, "141824"), (.585, .385, .016, "FFFFFF"), (.865, .485, .036, "1C2030")):
        d = Dessin(W_, W_)
        d.rond(W_ * x, W_ * y, W_ * r, W_ * r * (.8 if c0 == "1C2030" else 1)).plein()
        te = Q.sur(te, decoupe(d.alpha(), c0, ombre=None, relief=0, grain=0))
    d = Dessin(W_, W_)
    for k in (-1, 0, 1):
        d.courbe([(W_ * .80, W_ * (.54 + .03 * k)), (W_ * .92, W_ * (.57 + .06 * k)), (W_ * .99, W_ * (.60 + .09 * k))]).trait(2.2)
    d.courbe([(W_ * .84, W_ * .54), (W_ * .78, W_ * .59), (W_ * .70, W_ * .585)]).trait(2.6)
    return corps, Q.sur(te, decoupe(d.alpha(), "2A3248", ombre=None, relief=0, grain=0)), (X(.76) , Yy(.26))


def disque(R, c0, c1, bord=("FFFFFF", .7, 4)):
    """Disque de papier tout simple (soleil bas, astre lointain)."""
    w = 2 * R + 40
    d = Dessin(w, w)
    d.rond(w / 2, w / 2, R).plein()
    return decoupe(d.alpha(), c0, c1, bord=bord, ombre=None, relief=.12)


class Goelands:
    """Quelques oiseaux de mer qui planent, de loin."""

    def __init__(self, n=6, graine=3, c="FFFFFF"):
        r = np.random.default_rng(graine)
        self.im = []
        for k in range(12):
            d = Dessin(240, 200)
            F.oiseau(d, 120, 100, 92, k / 12, "colombe")
            self.im.append(decoupe(d.alpha(), c, "B8C8E0", bord=("FFFFFF", .5, 2), ombre=None, relief=.2))
        self.q = [(float(r.uniform(0, 1400)), float(r.uniform(-60, 90)), float(r.uniform(.22, .48)), float(r.uniform(40, 80)), float(r.uniform(0, 1))) for _ in range(n)]

    def poser(self, img, t, y, op=1.0):
        for x, dy, e, v, p in self.q:
            X = (x + v * t) % (W + 320) - 160
            f = (t * 1.1 + p) % 3
            i = int(f * 12) % 12 if f < 1.6 else 3                                                   # bat des ailes, puis plane
            poser_libre(img, self.im[i], X, y + dy + 22 * math.sin(.7 * t + 9 * p), e, .05 * math.sin(.9 * t + 7 * p), op)


def floe(L=520, ep=44, graine=1):
    """Plaque de banquise : dessus blanc, tranche bleutée."""
    w, h = int(L * 1.1), int(L * .42)
    r = np.random.default_rng(graine)
    a = np.linspace(0, TAU, 15)[:-1]
    R = 1 + r.uniform(-.13, .10, len(a))
    P_ = [(w / 2 + L * .5 * k * math.cos(t), h * .40 + L * .135 * k * math.sin(t)) for t, k in zip(a, R)]
    d = Dessin(w, h)
    for q in range(ep):
        d.ligne([(x, y + q) for x, y in P_], True).plein()
    t = decoupe(d.alpha(), "9AD4EE", "2E78A8", bord=None, ombre=(0, 8, 12, .4), relief=.15)
    d = Dessin(w, h)
    d.ligne(P_, True).plein()
    return Q.sur(t, decoupe(d.alpha(), "FFFFFF", "DCEBFA", bord=("FFFFFF", .8, 4), ombre=None, relief=.18, grain=.05))


TIP = [(330, 300), (372, 214), (420, 190), (452, 96), (498, 40), (540, 88), (584, 64), (628, 150), (690, 196), (716, 262), (768, 300)]
SOUS = [(200, 300), (880, 300), (948, 430), (930, 620), (868, 760), (850, 930), (742, 1090), (690, 1260), (560, 1400), (492, 1330), (400, 1180), (318, 1060), (262, 880), (168, 720), (132, 520)]


def _aire(P_):
    P_ = np.asarray(P_, float)
    x, y = P_.T
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def iceberg():
    """Iceberg entier (1080 x 1500, ligne d'eau à y = 300) : la pointe, réduite pour faire exactement un dixième de la surface dessinée, et la masse immergée."""
    k = math.sqrt(_aire(SOUS) / 9 / _aire(TIP))
    c = np.array([545, 300])
    T_ = [tuple(c + (np.array(p) - c) * (k, k)) for p in TIP]
    S_ = [(mix(545, x, 1.0), y) for x, y in SOUS]
    return T_, S_, _aire(T_) / (_aire(T_) + _aire(S_))


class Banquise(Q.Question):
    """Une mer polaire, soleil bas. Un iceberg, des plaques de glace qui se balancent sur la houle, un voilier minuscule, un phoque, des oiseaux : tout flotte."""
    debut, transition = "i2_affirmation:debut+0.42", ("traversee", .62, dict(cx=540, cy=1060, flash=.10))
    cadre = 1060
    n, bloc, verdict, taille = 2, "i2", "VRAI", 80
    lignes = ("La glace *flotte* parce", "qu'elle est *moins dense*", "que l'eau.")
    voile = ("08285C", .40)

    def monter(self):
        self.tf = self.v("i2_affirmation:flotte")
        C_ = [(0, "0E3478"), (.16, "1F5CAC"), (.30, "4E9AD8"), (.42, "A6D4EE"), (.495, "FFE9CC"), (.51, "FFD3AC"), (1, "FFD3AC")]
        self.ciel = fond(C_)
        self.cb = degrade([(0, "FFDDBC"), (.18, "BFE0F0"), (1, "2E7CBC")], 60)
        self.yh = 968
        self.nu = [Calque(D.banc_nuages(760, 104, "FFFFFF", "F0D8D4", 3), 170, 690, 9), Calque(D.banc_nuages(560, 80, "FFF6EC", "E8D0D4", 7), 930, 590, 8), Calque(D.banc_nuages(460, 60, "FFF2E4", "F0D4CC", 12), 560, 838, 11)]
        self.mo = [bande(1800, 260, 200, 940, 9, 120, 4, 3.2, "montagne", "BFD8F0", "9CC0E4", bord=("FFFFFF", .8, 4)), bande(1800, 220, 200, 960, 7, 90, 11, 4.0, "montagne", "DCEBFA", "A8CAE8", bord=("FFFFFF", .9, 4))]
        T_, _, _ = iceberg()
        P_ = [(60 + (x - 150) * 1.02, 40 + y * 1.0) for x, y in T_]
        x = np.array(P_)
        x = (x - x.min(0)) / np.ptp(x, 0)
        P2 = [(40 + 620 * a, 40 + 500 * b) for a, b in x]
        self.ic, _ = glace_facettes(700, 600, P2, "FFFFFF", "7CC0E8", 5, 34, contraste=.26)
        self.fl = [(floe(520, 40, 2), 120, 1150, 2.6, .9), (floe(420, 34, 5), 960, 1130, 3.1, .8), (floe(360, 30, 9), 520, 1270, 2.2, .9), (floe(300, 26, 12), 990, 1330, 1.9, 1.0)]
        self.avant = floe(1100, 84, 21)
        self.ph, self.pt, self.pc = phoque(600)
        self.ba = B.barque(300, "D0452E", "6A1A1E", "FFF4E0")
        self.go = Goelands(6, 5)
        self.so = disque(64, "FFFBEA", "FFD79A")
        self.nei = B.Meteo("neige", 70, 21)

    def decor(self, t):
        u = self.u(t)
        cam = Camera(x=30 - 60 * u, y=18 - 26 * u, z=.20 * doux(u))
        img = self.ciel.copy()
        X, Y_, _ = cam.point(214, 866, 12)
        halo(img, X, Y_, 560, "FFE2B8", .62)
        poser_libre(img, self.so, X, Y_, 1)
        for c in self.nu:
            c.poser(img, cam, dx=14 * (t - self.t0))
        for c in self.mo:
            c.poser(img, cam)
        brume(img, 880, 1000, "FFEEDC", .42, t, graine=2)
        yh = cam.point(0, self.yh, 12)[1]
        N.eau(img, yh, self.cb, 1.1 * t, X, reflet=1.1, agitation=.85, lumiere=(1, .90, .72), fond=(.05, .24, .40), echelle=1.05, largeur=190)
        self.go.poser(img, t, 760, .95)
        b = 1 + .9 * cloche(t, self.tf - .1, self.tf + .3, self.tf + .9, self.tf + 1.8)
        # voilier, puis iceberg et son reflet
        x, y, k = cam.point(1010 - 15 * (t - self.t0), 1018, 5)
        poser_libre(img, self.ba.tex if hasattr(self.ba, "tex") else self.ba, x, y + 3 * math.sin(1.4 * t), .56 * k, .05 * math.sin(1.2 * t), ay=.95)
        x, y, k = cam.point(640, 1086, 3.6)
        h_ = 9 * b * math.sin(1.15 * t)
        r = .018 * b * math.sin(.9 * t + .6)
        tex = self.ic
        M = np.float32([[.94 * k, 0, x - 350 * .94 * k], [0, -.50 * k, y + 548 * .50 * k + h_ * .4]])
        N.poser(img, tex, M, .34, (.72, .90, 1.05), ymin=int(y) + 2)
        poser_libre(img, tex, x, y + h_, .94 * k, r, 1, ay=548 / 600)
        _ecume(img, x, y + 2, 296 * k, t, 1)
        for i, (tx, x0, y0, z, e) in enumerate(self.fl):
            x, y, k = cam.point(x0 + 10 * math.sin(.3 * t + i), y0, z)
            hh = 7 * b * math.sin(1.35 * t + 1.3 * i)
            _ecume(img, x, y + 20 * k, .46 * tx.shape[1] * e * k, t + i, .8)
            poser_libre(img, tx, x, y + hh, e * k, .022 * b * math.sin(1.0 * t + 2 * i), 1)
        x, y, k = cam.point(400, 1640, 1.25)
        hh, r = 10 * b * math.sin(1.1 * t + 2), .014 * b * math.sin(.8 * t)
        _ecume(img, x, y + 60 * k, 590 * k, t + 3, .9)
        poser_libre(img, self.avant, x, y + hh, 1.06 * k, r, 1)
        self._phoque(img, x - 40 * k, y + hh - 24 * k, 1.0 * k, t)
        self.nei.poser(img, t, .8)
        eclat(img, .80, .34)
        return img

    def _phoque(self, img, x, y, k, t):
        h, w = self.ph.shape[:2]
        poser_libre(img, self.ph, x, y, k * .92, 0, 1, ay=.90)
        g = self.jeu
        lev = .16 * math.sin(1.3 * t) + .30 * cloche(t, g.tq, g.tq + .4, g.tv + 1.2, g.tv + 1.8)                 # il lève la tête quand la corde tombe
        px, py = self.pc
        poser_libre(img, self.pt, x + (px - w / 2) * k * .92, y + (py - .90 * h) * k * .92, k * .92, -lev * .6, 1, ax=.30, ay=.58)


def _ecume(img, x, y, L, t, op):
    """Liseré d'écume sous un objet qui flotte."""
    d = Dessin(W // 2, H // 2)
    for q, (e, a) in enumerate(((1.0, .8), (1.16, .45), (1.34, .22))):
        P_ = [((x + L * e * math.cos(b)) / 2, (y + L * .15 * e * math.sin(b) + 3 * math.sin(6 * b + 2.2 * t + q)) / 2) for b in np.linspace(.05, math.pi - .05, 30)]
        d.c.set_source_rgba(1, 1, 1, a)
        d.courbe(P_).trait(3.0 - .7 * q)
    N.voile(img, d.alpha(), (1, 1, 1), .8 * op)


class Gel(Q.Reponse):
    """Une éprouvette d'eau plantée dans la neige. Le gel monte du fond ; à la fin, la colonne de glace dépasse de 9 % le niveau de départ (900 pixels d'eau, 981 de glace)."""
    debut, transition, verdict = "i2_p1:debut-0.10", ("lumiere", .45, dict(cx=462, cy=880, c="DFF4FF")), "VRAI"
    titres = (("i2_p1:l'eau-0.1", "i2_p1:environ", ["L'eau *gèle*…"], {}), ("i2_p1:environ+0.05", None, ["*+ 9 %* de volume"], dict(taille=92)))
    FOND_, EAU, X = 1712, 900, 400

    def monter(self):
        v = self.v
        self.t9, self.tg = v("i2_p1:9%"), v("i2_p1:gelant")
        self.ciel = fond([(0, "183468"), (.35, "3E6CB0"), (.6, "9CC4EC"), (.75, "DCEBFA"), (1, "8FB2E0")])
        r = np.random.default_rng(6)
        self.bk = [(float(r.uniform(0, W)), float(r.uniform(120, 1250)), float(r.uniform(46, 130)), ("FFD9A0", "BFE0FF", "FFFFFF", "9CC8FF")[int(r.integers(4))], float(r.uniform(.14, .34))) for _ in range(22)]
        self.fo = [Calque(floutex(c.tex, 7), c.x, c.y, c.z, ax=c.ax, ay=c.ay) for c in
                   (bande(1700, 560, 320, 1330, 6, 24, 6, 2.0, "colline", "4E70B2", "2E4C8C", plantes=lambda d, yc: [V.arbre(d, x, yc[int(x)], h, g, "pin") for x, h, g in ((180, 430, 3), (420, 520, 8), (700, 380, 5), (960, 540, 11), (1240, 460, 2), (1500, 400, 9))], bord=("E4F0FF", .45, 4)),)]
        self.so = [bande(1700, 60, 600, 1620, 2.2, 22, 4, 1.6, "colline", "EEF5FF", "9CBCE8", bord=("FFFFFF", .8, 5)), bande(1800, 60, 400, 1790, 1.3, 26, 9, 1.5, "colline", "FFFFFF", "A4C2EC", bord=("FFFFFF", .8, 6))]
        L, h = 250, 1260
        self.L = L
        # verre de l'éprouvette
        d = Dessin(L + 80, h)
        x0, x1 = 40, 40 + L
        d.ligne([(x0 - 12, 26), (x0, 46), (x0, h - 150)]).trait(7)
        d.ligne([(x1 + 12, 26), (x1, 46), (x1, h - 150)]).trait(7)
        d.courbe([(x0, h - 150), (x0 + 24, h - 62), (40 + L / 2, h - 30), (x1 - 24, h - 62), (x1, h - 150)]).trait(7)
        d.rond(40 + L / 2, 26, L / 2 + 14, 15).trait(5)
        self.ve = decoupe(d.alpha(), "FFFFFF", "CFE8FF", ombre=(0, 6, 10, .30), relief=.1, grain=0, opaque=.92)
        d = Dessin(L + 80, h)
        d.ligne([(x0 + 26, 80), (x0 + 26, h - 210)]).trait(13)
        d.ligne([(x1 - 20, 130), (x1 - 20, h - 420)]).trait(5)
        self.re = decoupe(flou(d.alpha(), 2), "FFFFFF", ombre=None, relief=0, grain=0, opaque=.42)
        d = Dessin(L + 80, h)
        for k in range(21):
            y = h - 90 - k * 52
            d.ligne([(x1 - 8, y), (x1 - (46 if k % 5 == 0 else 28), y)]).trait(3.4 if k % 5 == 0 else 2.2)
        self.gr = decoupe(d.alpha(), "FFFFFF", ombre=None, relief=0, grain=0, opaque=.75)
        # colonne de glace : facettes bleues, bulles, aiguilles
        H_ = 1010
        P_ = [(6, 0), (L - 6, 0), (L - 6, H_ - 120), (L - 30, H_ - 40), (L / 2, H_ - 8), (30, H_ - 40), (6, H_ - 120)]
        g, m = glace_facettes(L, H_, P_, "DDF4FF", "6CB8E6", 3, 46, contraste=.26, ombre=None, bord=("FFFFFF", .6, 3))
        b = Dessin(L, H_)
        for _ in range(70):
            b.rond(r.uniform(24, L - 24), r.uniform(20, H_ - 60), r.uniform(2, 7)).trait(1.6)
        for _ in range(9):
            x, y = r.uniform(40, L - 40), r.uniform(60, H_ - 140)
            P2 = [(x, y)]
            for q in range(5):
                P2.append((P2[-1][0] + r.uniform(-26, 26), P2[-1][1] + r.uniform(18, 46)))
            b.ligne(P2).trait(1.5)
        self.gl, self.H_ = Q.sur(g, decoupe(b.alpha() * m, "FFFFFF", ombre=None, relief=0, grain=0, opaque=.85)), H_
        d = Dessin(L, 120)                                                                           # front de gel : aiguilles de cristal
        for k in range(17):
            x = 8 + (L - 16) * k / 16
            hh = r.uniform(34, 108)
            d.ligne([(x - 13, 120), (x + r.uniform(-9, 9), 120 - hh), (x + 13, 120)], True).plein()
        self.ai = decoupe(d.alpha(), "FFFFFF", "BFE6FA", bord=("FFFFFF", .8, 2), ombre=None, relief=.3)
        fg = Dessin(700, 1300)
        for _ in range(40):
            s = -1 if r.uniform() < .5 else 1
            x, y = 350 + s * 128, r.uniform(250, 1180)
            Q.fougere_givre(fg, x, y, r.uniform(50, 130), (0 if s > 0 else math.pi) + r.uniform(-.9, .9), r)
        self.gi = decoupe(fg.alpha(), "FFFFFF", ombre=None, relief=0, grain=0, opaque=.8)
        self.nei = B.Meteo("neige", 210, 31)
        self.bu = [(float(r.uniform(.14, .86)), float(r.uniform(0, 1)), float(r.uniform(.6, 1.4)), float(r.uniform(3, 8))) for _ in range(26)]

    def decor(self, t):
        u = self.u(t)
        cam = Camera(x=-10 + 30 * u, y=0, z=.10 * u)
        img = self.ciel.copy()
        K.lueurs(img, [(x + 12 * math.sin(.5 * t + y), y, r, c, f) for x, y, r, c, f in self.bk])
        for c in self.fo:
            c.poser(img, cam)
        self.nei.poser(img, t, .55)
        self.so[0].poser(img, cam)
        X, yb, L = self.X, self.FOND_, self.L
        f = pas(self.tg - .15, self.t9 + .25, t) ** 1.15                                             # part gelée
        niv = yb - self.EAU - .09 * self.EAU * f
        hg = 1.09 * self.EAU * f                                                                     # hauteur de la glace
        # eau restante
        N.voile(img, _rect(X - L / 2 + 5, niv, X + L / 2 - 5, yb - 40, arrondi=True), col("3E9CD8"), .80)
        halo(img, X, niv + 300, 300, "7CD0F4", .20 * (1 - f))
        d = Dessin(W // 2, H // 2)
        d.rond(X / 2, niv / 2, (L / 2 - 6) / 2, 6.5).plein()
        N.voile(img, d.alpha(), col("D8F4FF"), .9 * (1 - .4 * f))
        B_ = []
        for x, p, vv, rr in self.bu:
            q = (p + .22 * vv * t) % 1
            y = yb - hg - 40 - q * max(self.EAU * (1 - f) - 60, 0)
            if f < .9 and y > niv + 12:
                B_.append([X - L / 2 + x * L, y, rr * (1 - .3 * q), 1, 1, 1, .55])
        if B_:
            N.semer(img, np.float32(B_), 0)
        if f > .004:                                                                                  # glace : la texture se découvre du bas vers le haut
            n = int(min(hg, self.H_))
            tx = self.gl[self.H_ - n:] if n < self.H_ else self.gl
            e = hg / n
            N.poser(img, np.ascontiguousarray(tx), np.float32([[1, 0, X - L / 2], [0, e, yb - 32 - hg]]), 1)
            if f < .985:
                poser_libre(img, self.ai, X, yb - 32 - hg + 6, 1, 0, 1, ay=1)
                halo(img, X, yb - 32 - hg, 210, "E8FAFF", .5)
        poser_libre(img, self.re, X, yb - 1260 + 30, 1, 0, 1, ay=0)
        poser_libre(img, self.gr, X, yb - 1260 + 30, 1, 0, .9, ay=0)
        poser_libre(img, self.ve, X, yb - 1260 + 30, 1, 0, 1, ay=0)
        poser_libre(img, self.gi, X, yb - 1290, 1, 0, .75 * f, ay=0)
        # niveau de départ et gain
        y0 = yb - 32 - self.EAU
        s = pas(self.tg - .2, self.tg + .3, t)
        d = Dessin(W // 2, H // 2)
        d.c.set_dash([10, 7])
        d.ligne([((X - 190) / 2, y0 / 2), ((X - 190 + 470 * sortie(s)) / 2, y0 / 2)]).trait(3)
        N.voile(img, d.alpha(), col("FFD070"), s)
        g = pas(self.t9 - .35, self.t9 + .15, t)
        if g > 0:
            yt = yb - 32 - hg
            d = Dessin(W // 2, H // 2)
            xx = X + 190
            d.ligne([(xx / 2, y0 / 2), (xx / 2, mix(y0, yt, g) / 2)]).trait(4.5)
            for yy, s_ in ((y0, 1), (mix(y0, yt, g), -1)):
                d.ligne([((xx - 15) / 2, yy / 2), ((xx + 15) / 2, yy / 2)]).trait(4.5)
            a = d.alpha()
            N.ajouter(img, cv2.GaussianBlur(a, (0, 0), 5)[..., None] * col("FFD070"), 1.0, True)
            N.voile(img, a, col("FFE9B0"), 1)
            halo(img, X, yt, 260, "FFE9B0", .35 * cloche(t, self.t9 - .3, self.t9 + .2, self.t9 + .6, self.t9 + 1.3))
        self.so[1].poser(img, cam)
        self.nei.poser(img, 1.6 * t + 9, .5)
        eclat(img, .80, .30)
        z = 1 + .42 * pas(self.t9 - .6, self.t9 + .5, t)
        img = G.recadrer(img, z, X, y0, X + 30 * (z - 1) / .42, mix(y0, 950, (z - 1) / .42))
        D_ombre(img, .30)
        return img


@functools.lru_cache(maxsize=64)
def _rect_(x0, y0, x1, y1, arrondi):
    d = Dessin(W // 2, H // 2)
    if arrondi:
        a = np.linspace(0, math.pi, 24)
        d.ligne([(x0 / 2, y0 / 2), (x1 / 2, y0 / 2)] + [(((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(q)) / 2, (y1 - 112 + 112 * math.sin(q)) / 2) for q in a], True).plein()
    else:
        d.c.rectangle(x0 / 2, y0 / 2, (x1 - x0) / 2, (y1 - y0) / 2)
        d.plein()
    return d.alpha()


def _rect(x0, y0, x1, y1, arrondi=False):
    return _rect_(round(x0), round(y0), round(x1), round(y1), arrondi)


def rondelle(R=150, c0="FFE45A", c1="F2B01E"):
    """Rondelle de citron."""
    w = 2 * R + 30
    c = w / 2

    def une(fn, a, b, **o):
        d = Dessin(w, w)
        fn(d)
        return decoupe(d.alpha(), a, b, **o)
    t = une(lambda d: d.rond(c, c, R).plein(), c0, c1, bord=("FFFFFF", .7, 4), ombre=(0, 7, 12, .35), relief=.25)
    t = Q.sur(t, une(lambda d: d.rond(c, c, R * .87).plein(), "FFFBE6", "FFF2C0", ombre=None, relief=0))

    def quartiers(d):
        for k in range(9):
            a = TAU * k / 9
            q = [(c + R * .12 * math.cos(a), c + R * .12 * math.sin(a))]
            q += [(c + R * .80 * math.cos(a + e), c + R * .80 * math.sin(a + e)) for e in np.linspace(-.27, .27, 7)]
            d.ligne(q, True).plein()
    t = Q.sur(t, une(quartiers, "FFE873", "FFCB3A", bord=("FFFFFF", .6, 2), ombre=None, relief=.2))
    r = np.random.default_rng(2)

    def pulpe(d):
        for _ in range(90):
            a, q = r.uniform(0, TAU), r.uniform(.25, .74) * R
            d.ligne([(c + q * math.cos(a), c + q * math.sin(a)), (c + (q + 9) * math.cos(a), c + (q + 9) * math.sin(a))]).trait(2)
    return Q.sur(t, une(pulpe, "FFF8C8", None, ombre=None, relief=0, grain=0, opaque=.7))


def menthe(L=190, c0="8ED67A", c1="2E7E48"):
    """Brin de menthe : trois feuilles."""
    w = int(1.5 * L)

    def feuille(d, x, y, a, l):
        P_ = [(x, y)]
        for s in (-1, 1):
            for q in (.2, .45, .7, .9) if s < 0 else (.9, .7, .45, .2):
                e = l * .34 * math.sin(math.pi * q ** .8) * (1 + .06 * ((int(q * 20) % 2) * 2 - 1))
                P_.append((x + l * q * math.cos(a) - s * e * math.sin(a), y + l * q * math.sin(a) + s * e * math.cos(a)))
            if s < 0:
                P_.append((x + l * math.cos(a), y + l * math.sin(a)))
        d.courbe(P_, True, .8).plein()
    t = None
    for a, l in ((-2.5, .72), (-.6, .74), (-1.55, .86)):
        d = Dessin(w, w)
        feuille(d, w * .5, w * .72, a, L * l)
        f = decoupe(d.alpha(), c0, c1, bord=("E6FFD8", .7, 3), ombre=(0, 5, 8, .35), relief=.3)
        d = Dessin(w, w)
        x1, y1 = w * .5 + L * l * .9 * math.cos(a), w * .72 + L * l * .9 * math.sin(a)
        d.ligne([(w * .5, w * .72), (x1, y1)]).trait(2.6)
        for q in (.3, .5, .7):
            for s in (-1, 1):
                x, y = w * .5 + L * l * q * math.cos(a), w * .72 + L * l * q * math.sin(a)
                d.ligne([(x, y), (x + L * .15 * math.cos(a + s * .8), y + L * .15 * math.sin(a + s * .8))]).trait(1.6)
        f = Q.sur(f, decoupe(d.alpha(), "2A6A3C", ombre=None, relief=0, grain=0, opaque=.55))
        t = f if t is None else Q.sur(t, f)
    return t


class Glacon(Q.Reponse):
    """Dans un verre d'eau : un glaçon tombe, s'enfonce, remonte et flotte ; un dixième seulement dépasse. Citron, menthe et petits glaçons se bousculent."""
    debut, transition, verdict = "i2_p1:la-0.14", ("glisse", .34, dict(sens=1)), "VRAI"
    titres = (("i2_p1:la", None, ["Moins dense,", "elle *flotte*"], {}),)
    voile = ("2A1236", .36)
    YE, COTE = 860, 400

    def monter(self):
        self.ti = self.t0 + .30
        self.haut = fond([(0, "3A1E56"), (.16, "7A3E6E"), (.32, "D8825E"), (.46, "FFC98A"), (1, "FFC98A")])
        self.fond_ = fond([(0, "9AE0EE"), (.45, "6CCCE6"), (.62, "3E9ED0"), (.85, "2670B0"), (1, "1A4C8C")])
        r = np.random.default_rng(4)
        self.bk = [(float(r.uniform(0, W)), float(r.uniform(120, 860)), float(r.uniform(50, 140)), ("FFE2A8", "FFB87A", "FF9A7A", "FFF2D0")[int(r.integers(4))], float(r.uniform(.16, .40))) for _ in range(26)]
        self.cu, self.ax, self.ay = self._cube(self.COTE, 9)
        self.pt = [self._cube(210, 21), self._cube(170, 33)]
        self.ci, self.me = rondelle(), menthe()
        r = np.random.default_rng(3)
        self.bu = [(float(r.normal(0, 130)), float(r.uniform(0, 1)), float(r.uniform(.6, 1.5)), float(r.uniform(4, 13)), float(r.uniform(0, TAU))) for _ in range(70)]
        self.fi = [(float(r.uniform(110, 970)), float(r.uniform(0, 1)), float(r.uniform(.10, .26)), float(r.uniform(2.5, 7)), float(r.uniform(0, TAU))) for _ in range(90)]
        self.go = [(float(r.uniform(-1, 1)), float(r.uniform(.4, 1)), float(r.uniform(2.5, 9))) for _ in range(74)]
        # le verre : deux parois, leurs reflets, un fond épais
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        bord = 74 + 22 * (y / H)                                                                     # le verre se resserre un peu vers le bas
        a = np.minimum(x - bord, W - bord - x)
        self.ve = np.exp(-(a / 7) ** 2) * .95 + np.exp(-((a - 34) / 13) ** 2) * .34 * (x < W / 2) + np.exp(-((a - 26) / 5) ** 2) * .55 * (x > W / 2)
        self.ve += np.exp(-((a - 92) / 26) ** 2) * .20 * (x < W / 2) * np.clip((y - 300) / 500, 0, 1)
        self.de = np.clip(-a / 3, 0, 1)                                                              # hors du verre

    @staticmethod
    def _cube(C_, graine):
        w = int(C_ * 1.42)
        m, a, b = int(.09 * C_), .14 * C_, .12 * C_                                                  # marge, tranches du dessus et du côté
        P_ = [(m, m + b), (m + C_, m + b), (m + C_, m + b + C_), (m, m + b + C_)]
        f, _ = glace_facettes(w, w, P_, "F2FCFF", "9CD6F4", graine, max(int(C_ / 17), 7), contraste=.17, ombre=(0, 12, 22, .35))
        h_, _ = glace_facettes(w, w, [(m, m + b), (m + a, m), (m + a + C_, m), (m + C_, m + b)], "FFFFFF", "E4F8FF", graine + 1, 5, contraste=.08, ombre=None)
        g_, _ = glace_facettes(w, w, [(m + C_, m + b), (m + a + C_, m), (m + a + C_, m + C_), (m + C_, m + b + C_)], "BFE6F8", "62B2DE", graine + 2, 6, contraste=.12, ombre=None)
        t = Q.sur(Q.sur(f, h_), g_)
        d = Dessin(w, w)
        r = np.random.default_rng(graine)
        for _ in range(54):
            d.rond(r.normal(.5, .19) * C_ + m, r.normal(.5, .19) * C_ + m + b, C_ * r.uniform(.005, .021)).trait(1.8)
        return Q.sur(t, decoupe(d.alpha(), "FFFFFF", ombre=None, relief=0, grain=0, opaque=.9)), (m + C_ / 2 + a / 2) / w, (m + b + C_ / 2) / w

    def _y(self, t):
        """Centre du glaçon : chute, plongée, remontée, balancement autour de l'équilibre (un dixième hors de l'eau)."""
        eq = self.YE + .40 * self.COTE
        w = t - self.ti
        if w < 0:
            return eq - 2100 * (-w) - 900 * w * w
        return eq + 215 * math.exp(-3.4 * w) * math.sin(6.4 * w) + 7 * math.sin(1.9 * t)

    def decor(self, t):
        w = t - self.ti
        ag = math.exp(-1.3 * max(w, 0)) * (w > 0)
        img = self.haut.copy()
        K.lueurs(img, [(x + 9 * math.sin(.5 * t + y), y, r, c, f) for x, y, r, c, f in self.bk])
        ye = self.YE
        eau = self.fond_.copy()
        K.lueur_mouvante(eau, t, "FFFFFF", .24, .010, .5, ye, H, 5)
        K.lueurs(eau, [(x, 2 * ye - y, 1.3 * r, c, .5 * f) for x, y, r, c, f in self.bk])
        for i in range(4):
            x = 200 + 230 * i + 20 * math.sin(.6 * t + i)
            D.faisceau(eau, x, ye - 20, x + 130 * (i - 1.5), ye + 1000, 30, 130, "FFF6E0", .22, t, i)
        img[ye:] = eau[ye:]
        # petits glaçons, citron, menthe : chacun suit la houle du choc
        hb = lambda x, p: 26 * ag * math.sin(9 * w - abs(x - 450) * .012) + 6 * math.sin(1.7 * t + p)
        poser_libre(img, self.ci, 800, ye + 74 + hb(800, 1), 1.0, .5 + .10 * math.sin(.9 * t) + .25 * ag * math.sin(5 * w), 1)
        for (tx, ax, ay), x, c, p in ((self.pt[0], 846, 210, 2.0), (self.pt[1], 176, 170, .5)):
            poser_libre(img, tx, x, ye + .40 * c + hb(x, p), 1, .12 * math.sin(1.1 * t + p) + .20 * ag * math.sin(6 * w + p), 1, ax=ax, ay=ay)
        poser_libre(img, self.me, 690, ye + 26 + hb(690, 3), .92, .30 + .08 * math.sin(1.2 * t), 1, ay=.72)
        y, r = self._y(t), .10 * math.sin(2.3 * t + .4) * (1 + 1.6 * math.exp(-2 * max(w, 0))) - .05
        x = 440 + 10 * math.sin(.8 * t)
        L = [[xx + 7 * math.sin(3 * t + p), H - ((q + vv * t) % 1) * (H - ye), rr, .94, 1, 1, .55] for xx, q, vv, rr, p in self.fi]
        N.semer(img, np.float32(L), 0)
        L = []
        if w > 0:
            for dx, p, vv, rr, ph in self.bu:                                                        # bulles de la plongée
                q = w * vv * .9 - .25 * p
                if 0 < q < 1:
                    L.append([x + dx * (1 + .3 * q) + 12 * math.sin(7 * t + ph), ye + 430 - 400 * q + 60 * p, rr * (1 - .4 * q), .92, .99, 1, .75 * math.sin(math.pi * q) ** .5])
        if L:
            N.semer(img, np.float32(L), 1)
        poser_libre(img, self.cu, x, y, 1, r, 1, ax=self.ax, ay=self.ay)
        N.voile(img, _sous(ye), col("3E9ED0"), .20)
        # surface : vague qui part du choc
        d = Dessin(W // 2, H // 2)
        am = 34 * math.exp(-1.7 * max(w, 0)) * (w > 0) + 5
        P_ = [(xx / 2, (ye + am * math.sin((abs(xx - x) - 420 * max(w, 0)) * .022) * math.exp(-abs(xx - x) / 620) + 4 * math.sin(.013 * xx + 2 * t)) / 2) for xx in range(-10, W + 20, 18)]
        d.courbe(P_).trait(5)
        a = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(a, (0, 0), 6)[..., None] * col("FFFFFF"), .8, True)
        N.voile(img, a, (1, 1, 1), .95)
        if 0 < w < 1.1:                                                                              # gerbe
            G_ = []
            for a_, v_, rr in self.go:
                X, Y_ = x + a_ * 420 * w + 200 * np.sign(a_), ye - 900 * v_ * w + 1250 * w * w
                if Y_ < ye:
                    G_.append([X, Y_, rr * (1 - .5 * w), .94, .99, 1, .9])
            if G_:
                N.semer(img, np.float32(G_), 1)
        N.voile(img, self.de, col("2A1830"), .46)
        N.ajouter(img, self.ve[..., None] * col("FFF6E8"), .62, True)
        eclat(img, .82, .26)
        return img


@functools.lru_cache(maxsize=4)
def _sous(y):
    m = np.zeros((H // 4, W // 4), np.float32)
    m[y // 4:] = 1
    return flou(m, 1)


class Baleine:
    """Baleine de papier, vue de côté ; la queue monte et descend. Nage vers la droite."""

    def __init__(self, L=900, n=18, c0="5E86B8", c1="1C2F5E"):
        self.im, self.n = [], n
        w, h = int(L * 1.2), int(L * .56)
        u = np.linspace(0, 1, 46)
        ht = .125 * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1) ** .55) ** .9 * (1 - .55 * u) + .008
        bs = .150 * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1) ** .50) ** .9 * (1 - .62 * u) + .008
        for k in range(n):
            ph = TAU * k / n
            yc = .055 * u ** 2.2 * math.sin(ph) * -1 + .012 * u * math.sin(ph + 1)
            X, Y_ = lambda q: w * .93 - q * L * .88, lambda q: h * .46 + q * L

            def une(fn, a, b=None, **o):
                d = Dessin(w, h)
                fn(d)
                return decoupe(d.alpha(), a, b, **{**dict(bord=("CFE6FF", .7, 3), ombre=(0, 9, 16, .40), relief=.25), **o})
            ax = lambda q: float(np.interp(q, u, yc))
            s = math.cos(ph) * .5

            def queue(d):
                x, y = X(1), Y_(ax(1))
                d.courbe([(x + 14, y), (x - .05 * L, y - (.030 + .05 * s) * L), (x - .15 * L, y - (.035 + .10 * s) * L), (x - .11 * L, y - .005 * L), (x - .145 * L, y + (.030 - .08 * s) * L), (x - .05 * L, y + .018 * L)], True, .8).plein()
            t = une(queue, "4E76AA", "22386C")
            t = Q.sur(t, une(lambda d: d.courbe([(X(a), Y_(b - c)) for a, b, c in zip(u, yc, ht)] + [(X(a), Y_(b + c)) for a, b, c in zip(u[::-1], yc[::-1], bs[::-1])], True).plein(), c0, c1))
            i = u < .52
            t = Q.sur(t, une(lambda d: d.courbe([(X(a), Y_(b + c * .30)) for a, b, c in zip(u[i], yc[i], bs[i])] + [(X(a), Y_(b + c * .98)) for a, b, c in zip(u[i][::-1], yc[i][::-1], bs[i][::-1])], True).plein(), "DCEAF6", "9CB8D8", ombre=None))
            t = Q.sur(t, une(lambda d: [d.courbe([(X(a), Y_(b + c * f)) for a, b, c in zip(u[i][3:], yc[i][3:], bs[i][3:])]).trait(2.4) for f in (.44, .57, .70, .83)], "6E8CB4", "5A78A4", bord=None, ombre=None, relief=0))
            p = .05 * math.sin(ph + 1.2)
            t = Q.sur(t, une(lambda d: d.courbe([(X(.27), Y_(ax(.27) + .07)), (X(.36), Y_(ax(.3) + .17 + p)), (X(.45), Y_(ax(.4) + .235 + p)), (X(.43), Y_(ax(.4) + .17 + p)), (X(.36), Y_(ax(.3) + .07))], True, .8).plein(), "5A82B4", "263E74"))
            t = Q.sur(t, une(lambda d: d.courbe([(X(.66), Y_(ax(.66) - .072)), (X(.73), Y_(ax(.73) - .115)), (X(.77), Y_(ax(.77) - .050))], True, .6).plein(), "4E76AA", "2A4680", ombre=None))
            t = Q.sur(t, une(lambda d: d.rond(X(.135), Y_(ax(.13) + .018), L * .0085).plein(), "0C1428", ombre=None, relief=0, bord=None))
            self.im.append(Q.sur(t, une(lambda d: d.rond(X(.132), Y_(ax(.13) + .015), L * .003).plein(), "FFFFFF", ombre=None, relief=0, bord=None)))

    def texture(self, t, vit=.34):
        return self.im[int(t * vit * self.n) % self.n]


class Iceberg(Q.Reponse):
    """La caméra descend le long de l'iceberg : la pointe au soleil, puis l'immense masse sous l'eau (neuf dixièmes de la surface dessinée), jusqu'aux baleines."""
    debut, transition, verdict = "i2_p2:debut-0.20", ("fondu", .42), "VRAI"
    titres = (("i2_p2:90%-0.1", None, ["≈ *90 %*", "sous l'eau"], dict(taille=96)),)
    voile = ("08285C", .42)

    def monter(self):
        v = self.v
        self.t9 = v("i2_p2:90%")
        T_, S_, part = iceberg()
        self.part = part
        self.haut, _ = glace_facettes(1080, 340, [(x, y + 20) for x, y in T_], "FFFFFF", "A8D8F0", 5, 26, contraste=.24)
        self.bas, self.mb = glace_facettes(1080, 1500, S_, "9CE4F4", "1E5C9C", 8, 130, contraste=.26, y0=300, y1=1420, bord=("E8FFFF", .5, 3), ombre=(0, 14, 30, .5))
        c = Dessin(1080, 1500)
        r = np.random.default_rng(5)
        for _ in range(16):
            x, y = r.uniform(240, 820), r.uniform(340, 1100)
            P_ = [(x, y)]
            for q in range(6):
                P_.append((P_[-1][0] + r.uniform(-34, 34), P_[-1][1] + r.uniform(24, 70)))
            c.ligne(P_).trait(r.uniform(1.2, 3))
        self.bas = Q.sur(self.bas, decoupe(c.alpha() * self.mb, "E8FFFF", ombre=None, relief=0, grain=0, opaque=.45))
        self.ciel = fond([(0, "0E3478"), (.12, "1F5CAC"), (.27, "5AA4DC"), (.38, "B8DEF0"), (.46, "FFE6CA"), (1, "FFE0C0")])
        self.ba = B.barque(200, "D0452E", "6A1A1E", "FFF4E0")
        self.b1, self.b2 = G.Banc(54, (13, 26), 1, (("FFE6A0", "E0923A"), ("DFF8FF", "6AB0D0"))), G.Banc(40, (10, 20), 6, (("BFE8F8", "4A90BC"),))
        self.w1, self.w2 = Baleine(760), Baleine(430, 14, "6C98C4", "24407A")
        self.pl = [(float(r.uniform(0, W)), float(r.uniform(0, 2600)), float(r.uniform(.5, 1.6)), float(r.uniform(1.2, 3.6)), float(r.uniform(0, TAU))) for _ in range(170)]
        self.go = Goelands(4, 8)

    def decor(self, t):
        w = t - self.t0
        # on part tout près de la pointe, puis on recule : la masse cachée se dévoile
        u = pas(self.t0 + .30, self.t1 - .55, t)
        ye, z, cx = mix(930, 642, u), mix(1.36, .71, u), mix(650, 690, u)
        prof = degrade([(0, "59C8E4"), (.18, "2E9CCC"), (.45, "1A64A0"), (.75, "0F3A70"), (1, "0A2350")], 2400)
        img = np.empty((H, W, 3), np.float32)
        y0 = int(ye)
        h0 = int(.55 * (960 - y0))
        img[:y0] = self.ciel[h0:h0 + y0]
        k = 240 * u
        img[y0:] = prof[int(k):int(k) + H - y0][:, None, :]
        self.go.poser(img, t, ye - 420, pas(300, 620, ye))
        K.lueur_mouvante(img, t, "DFFCFF", .18 * (1 - .5 * u), .008, .45, y0, H, 6)
        for i in range(5):
            x = 60 + 240 * i + 30 * math.sin(.4 * t + i)
            D.faisceau(img, x, ye - 10, x + 240 + 40 * i, ye + 1500, 36, 190, "DFFCFF", .26, t, i)
        self.b2.poser(img, Camera(), t, 960 - 30 * w, ye + 900 * z, 200, 110, -1, .8)
        x = -420 + 190 * w
        poser_libre(img, self.w2.texture(t), 1400 - 120 * w, ye + 640 * z, .8, -.05, .75, teinte=(.72, .88, 1.05), sx=-1)
        # l'iceberg se balance à peine
        hb, r = 5 * math.sin(1.1 * t), .010 * math.sin(.8 * t)
        poser_libre(img, self.bas, cx, ye + hb, z, r, 1, ax=545 / 1080, ay=300 / 1500)
        N.voile(img, _sous(y0 - y0 % 4), col("1E78B4"), .10)
        poser_libre(img, self.haut, cx, ye + hb, z, r, 1, ax=545 / 1080, ay=320 / 340)
        # ligne d'eau
        d = Dessin(W // 2, H // 2)
        P_ = [(xx / 2, (ye + 5 * math.sin(.012 * xx + 1.9 * t) + 3 * math.sin(.031 * xx - 2.3 * t)) / 2) for xx in range(-10, W + 20, 20)]
        d.courbe(P_).trait(4.5)
        a = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(a, (0, 0), 7)[..., None] * col("FFFFFF"), .8, True)
        N.voile(img, a, (1, 1, 1), .95)
        poser_libre(img, self.ba.tex if hasattr(self.ba, "tex") else self.ba, cx + 318 * z - 6 * w, ye + 8 + 4 * math.sin(1.5 * t), .95 * z, .05 * math.sin(1.3 * t), ay=.95)
        self.b1.poser(img, Camera(), t, 180 + 90 * w, ye + 420 * z, 220, 110, 1, 1)
        poser_libre(img, self.w1.texture(t + 1), x, ye + 1090 * z + 26 * math.sin(.6 * t), 1.0, -.06, 1)
        L = [[(xx + 14 * math.sin(.5 * t + p)) % W, ye + 30 + (yy * .9 - 260 * u * zz - 12 * t) % (H - ye + 40), ss * zz, .85, .97, 1, .55] for xx, yy, zz, ss, p in self.pl]
        N.semer(img, np.float32(L), 0)
        # accolade : la part sous l'eau
        g = pas(self.t9 - .1, self.t9 + .7, t)
        if g > 0:
            xa = cx - 452 * z
            y1, y2 = ye + 14, ye + 14 + (1110 * z - 20) * g
            d = Dessin(W // 2, H // 2)
            d.ligne([((xa + 24) / 2, y1 / 2), (xa / 2, y1 / 2), (xa / 2, y2 / 2), ((xa + 24) / 2, y2 / 2)]).trait(4)
            a = d.alpha()
            N.ajouter(img, cv2.GaussianBlur(a, (0, 0), 5)[..., None] * col("FFD070"), .9, True)
            N.voile(img, a, col("FFE9B0"), .95)
        D_ombre(img, .34)
        return img


# ======================================================================= 3. LE ZÉRO ABSOLU
SEC = dict(bord=None, ombre=None, relief=0, grain=0)


def _pi(w, h, fn, a, b=None, **o):
    """Pièce de papier : fn dessine dans un cadre w x h."""
    d = Dessin(int(w), int(h))
    fn(d)
    return decoupe(d.alpha(), a, b, **{**dict(bord=("FFFFFF", .5, 2.5), ombre=(0, 5, 8, .42), relief=.22), **o})


class Manchot:
    """Manchot de papier, de face, bonnet et écharpe rouges. Repère : les pieds. Il grelotte, regarde, cligne, bat des ailes, peut tenir une pioche."""

    def __init__(self, k=1.0, habille=True, graine=1):
        self.k, w, h = k, int(300 * k), int(390 * k)
        self.w, self.h = w, h
        P_ = lambda L: [(150 * k + x * k, 30 * k + y * k) for x, y in L]
        R_ = lambda d, x, y, a, b=None: d.rond(150 * k + x * k, 30 * k + y * k, a * k, (b or a) * k)
        u = lambda fn, a, b=None, **o: _pi(w, h, fn, a, b, **o)
        t = u(lambda d: [R_(d, s * 36, 330, 33, 14).plein() for s in (-1, 1)], "FFB04A", "D8741E")
        t = Q.sur(t, u(lambda d: d.courbe(P_([(0, 34), (54, 52), (74, 110), (92, 190), (94, 264), (64, 322), (0, 334), (-64, 322), (-94, 264), (-92, 190), (-74, 110), (-54, 52)]), True, .9).plein(), "3A4C74", "16213E"))
        t = Q.sur(t, u(lambda d: d.courbe(P_([(0, 150), (46, 166), (66, 232), (50, 306), (0, 322), (-50, 306), (-66, 232), (-46, 166)]), True, .9).plein(), "FFFFFF", "D4E2F4", ombre=None))
        t = Q.sur(t, u(lambda d: [R_(d, s * 25, 100, 29, 35).plein() for s in (-1, 1)] + [d.courbe(P_([(-40, 112), (0, 92), (40, 112), (30, 142), (0, 150), (-30, 142)]), True, .9).plein()], "FFFFFF", "E4EEFA", ombre=None, bord=None))
        t = Q.sur(t, u(lambda d: [R_(d, s * 42, 124, 11, 8).plein() for s in (-1, 1)], "FF9AA0", **{**SEC, "opaque": .75}))
        self.corps = t
        self.bec = u(lambda d: d.courbe(P_([(-15, 108), (0, 102), (15, 108), (0, 130)]), True, .5).plein(), "FFB84A", "E07A1E", bord=("FFF0C0", .7, 2))
        self.ouverts = Q.sur(u(lambda d: [R_(d, s * 24, 92, 8.5, 9.5).plein() for s in (-1, 1)], "141A2C", **SEC), u(lambda d: [R_(d, s * 24 + 3, 88.5, 2.8).plein() for s in (-1, 1)], "FFFFFF", **SEC))
        self.fermes = u(lambda d: [d.courbe(P_([(s * 24 - 9, 92), (s * 24, 96), (s * 24 + 9, 92)])).trait(3.2 * k) for s in (-1, 1)], "141A2C", **SEC)
        if habille:
            b = u(lambda d: d.courbe(P_([(-62, 66), (-52, 22), (0, -2), (52, 22), (62, 66), (0, 54)]), True, .8).plein(), "F0523E", "A81E24")
            b = Q.sur(b, u(lambda d: d.courbe(P_([(-66, 70), (0, 54), (66, 70)])).trait(21 * k), "FFF4E6", "E4D2C4"))
            b = Q.sur(b, u(lambda d: [d.ligne(P_([(x, 64 - .0013 * 0 - 10 * (1 - (x / 66) ** 2)), (x + 3, 78 - 10 * (1 - (x / 66) ** 2))])).trait(2 * k) for x in range(-60, 64, 10)], "C8B4A8", **SEC))
            b = Q.sur(b, u(lambda d: [R_(d, 15 * math.cos(a), -8 + 13 * math.sin(a), 9).plein() for a in np.linspace(0, TAU, 9)] + [R_(d, 0, -8, 15).plein()], "FFF9EE", "E8D8CC"))
            self.bonnet = b
            e = u(lambda d: d.courbe(P_([(-66, 146), (-30, 162), (0, 166), (30, 162), (66, 146)])).trait(30 * k), "F0523E", "B4242A")
            self.echarpe = Q.sur(e, u(lambda d: [d.ligne(P_([(x, 146 + 20 * (1 - (x / 70) ** 2) - 13), (x + 2, 146 + 20 * (1 - (x / 70) ** 2) + 13)])).trait(6 * k) for x in (-48, -18, 14, 44)], "FFE9D8", **{**SEC, "opaque": .85}))
            q = _pi(60 * k, 130 * k, lambda d: d.ligne([(12 * k, 8 * k), (46 * k, 8 * k), (50 * k, 104 * k), (10 * k, 104 * k)], True).plein(), "F0523E", "A81E24")
            q = Q.sur(q, _pi(60 * k, 130 * k, lambda d: [d.ligne([(11 * k, y * k), (49 * k, y * k)]).trait(7 * k) for y in (40, 74)] + [d.ligne([((14 + 8 * i) * k, 104 * k), ((13 + 8 * i) * k, 120 * k)]).trait(3 * k) for i in range(5)], "FFE9D8", **{**SEC, "opaque": .9}))
            self.pan = q
        else:
            self.bonnet = self.echarpe = self.pan = None
        aw, ah = int(90 * k), int(190 * k)
        self.aile = _pi(aw, ah, lambda d: d.courbe([(45 * k, 10 * k), (70 * k, 60 * k), (66 * k, 124 * k), (44 * k, 168 * k), (24 * k, 124 * k), (20 * k, 60 * k)], True, .9).plein(), "46598A", "18233F")
        self.p = .7 * graine

    def poser(self, img, x, y, t, ech=1.0, froid=0.0, ailes=(.25, .25), rot=0.0, op=1.0, teinte=(1, 1, 1), penche=0.0, sx=1):
        k = self.k * ech
        x += froid * 3.0 * math.sin(50 * t + self.p)
        kw = dict(ech=ech, rot=rot, op=op, teinte=teinte)
        C, S = math.cos(rot), math.sin(rot)

        def en(dx, dy):                                                                              # point du corps (repère 0 au pied) -> écran
            dx, dy = dx * k, dy * k
            return x + C * dx - S * dy, y + S * dx + C * dy
        for s, a in ((-1, ailes[0]), (1, ailes[1])):
            X, Y_ = en(s * 82, -184)
            poser_libre(img, self.aile, X, Y_, ech, rot - s * a, op, teinte=teinte, ay=.10)
        ax, ay = .5, 360 / 390
        poser_libre(img, self.corps, x, y, ax=ax, ay=ay, **kw)
        cl = ((t * .37 + self.p) % 1) > .955 or ((t * .23 + .4 + self.p) % 1) > .97
        poser_libre(img, self.fermes if cl else self.ouverts, x, y, ax=ax, ay=ay, **kw)
        poser_libre(img, self.bec, x, y, ax=ax, ay=ay, **kw)
        if self.echarpe is not None:
            X, Y_ = en(38, -184)
            poser_libre(img, self.pan, X, Y_, ech, rot + .10 * math.sin(2.1 * t + self.p) - .08, op, teinte=teinte, ay=.06)
            poser_libre(img, self.echarpe, x, y, ax=ax, ay=ay, **kw)
            poser_libre(img, self.bonnet, x, y, ax=ax, ay=ay, **kw)
        return en

    def souffle(self, img, x, y, t, k=1.0):
        """Buée de sa respiration."""
        L = []
        for i in range(3):
            q = (t * .55 + i / 3) % 1
            L.append((x + 26 * q * k + 5 * math.sin(6 * q + i), y - 46 * q * k, (14 + 34 * q) * k, "EAF4FF", .30 * math.sin(math.pi * q)))
        K.lueurs(img, L)


def pioche(L=230):
    w, h = int(L * .95), int(L * 1.12)
    x = w / 2
    t = _pi(w, h, lambda d: d.ligne([(x - 8, L * .16), (x + 8, L * .16), (x + 7, L * 1.06), (x - 7, L * 1.06)], True).plein(), "C98A4E", "7A4A24")
    return Q.sur(t, _pi(w, h, lambda d: d.courbe([(w * .03, L * .30), (w * .24, L * .13), (x, L * .08), (w * .76, L * .13), (w * .97, L * .30), (w * .74, L * .215), (x, L * .185), (w * .26, L * .215)], True, .8).plein(), "C4D2E6", "62708E", bord=("FFFFFF", .9, 3)))


def cabine():
    """Ascenseur à l'ancienne : fond lambrissé, cage de laiton, toit à poulie (textures 400 x 620 ; plancher à y = 560)."""
    w, h = 400, 620
    f = _pi(w, h, lambda d: d.ligne([(46, 130), (354, 130), (354, 556), (46, 556)], True).plein(), "B8623E", "5E2A20", lum=[(200, 210, 210, "FFD08A", .55)])
    f = Q.sur(f, _pi(w, h, lambda d: [d.ligne([(x, 150), (x, 540)]).trait(3) for x in range(76, 350, 31)] + [d.ligne([(50, 372), (350, 372)]).trait(7)], "3E1A16", **{**SEC, "opaque": .55}))

    def cadre(d):
        d.ligne([(38, 118), (38, 566)]).trait(17)
        d.ligne([(362, 118), (362, 566)]).trait(17)
        d.ligne([(24, 564), (376, 564)]).trait(24)
        d.ligne([(24, 122), (376, 122)]).trait(20)
        d.courbe([(38, 200), (70, 150), (120, 128)]).trait(7)
        d.courbe([(362, 200), (330, 150), (280, 128)]).trait(7)
    c = _pi(w, h, cadre, "F2C668", "9A6422", bord=("FFF4CC", .9, 3), ombre=(0, 9, 14, .55))

    def toit(d):
        d.courbe([(16, 116), (60, 76), (200, 48), (340, 76), (384, 116)], True, .5).plein()
        d.rond(200, 36, 25).plein()
    c = Q.sur(c, _pi(w, h, toit, "D89A44", "7E4A1C", bord=("FFF0C0", .9, 4)))
    c = Q.sur(c, _pi(w, h, lambda d: (d.rond(200, 36, 12).plein(), [d.rond(x, 90 + .0011 * (x - 200) ** 2, 5).plein() for x in range(60, 350, 35)]), "5A3212", **SEC))
    d = Dessin(w, h)                                                                                # grille en accordéon, repliée sur la droite
    for i in range(6):
        for j in range(9):
            x, y = 262 + 17 * i, 144 + 46 * j
            d.ligne([(x, y), (x + 17, y + 46)]).trait(3)
            d.ligne([(x + 17, y), (x, y + 46)]).trait(3)
    g = decoupe(d.alpha(), "FFE09A", "B47A2E", ombre=(0, 3, 5, .5), relief=.2)
    return f, Q.sur(g, c)


def cadran_froid(R=104):
    """Demi-cadran au-dessus de la cabine : du rouge (chaud) au bleu profond (froid)."""
    w, h = 2 * R + 40, R + 46
    c = w / 2
    t = _pi(w, h, lambda d: (d.c.arc(c, R + 20, R, math.pi, TAU), d.c.close_path(), d.plein()), "FFF8E6", "E8D2A8", bord=("FFFFFF", .8, 3), ombre=(0, 6, 10, .6))
    for k in range(18):
        a0 = math.pi + math.pi * (k + .12) / 18
        a1 = math.pi + math.pi * (k + .92) / 18
        q = (k + .5) / 18
        co = cles([(0, "F0503A"), (.3, "FFB04A"), (.5, "9AD0E0"), (.75, "3E86D0"), (1, "1E2E7A")], q) if False else melange("F0503A", "FFB84A", q / .35) if q < .35 else melange("FFB84A", "6EC0E8", (q - .35) / .25) if q < .6 else melange("6EC0E8", "1E2E86", (q - .6) / .4)
        t = Q.sur(t, _pi(w, h, lambda d: (d.c.arc(c, R + 20, R * .88, a0, a1), d.c.arc_negative(c, R + 20, R * .62, a1, a0), d.c.close_path(), d.plein()), co, **SEC))
    return t


def _stalactites(w=1400, h=150, graine=3, n=46):
    """Frange de glaçons sous une dalle."""
    r = np.random.default_rng(graine)
    d = Dessin(w, h)
    for k in range(n):
        x = w * (k + r.uniform(.1, .9)) / n
        l, e = h * r.uniform(.18, .92), r.uniform(7, 17)
        d.ligne([(x - e, 0), (x + e, 0), (x + .8, l), (x - .8, l)], True).plein()
    return decoupe(d.alpha(), "F4FBFF", "8CC4EC", bord=("FFFFFF", .9, 3), ombre=(0, 5, 8, .35), relief=.3)


def cristaux(w=1500, h=620, graine=4, c0="BFEAFF", c1="1E4E9C", n=34, debout=True):
    """Cristaux de glace dressés sur le sol (ou pendus)."""
    r = np.random.default_rng(graine)
    t = None
    for rang in range(3):
        d, e = Dessin(w, h), Dessin(w, h)
        for k in range(n // 3):
            x = w * (k + r.uniform(0, 1)) / (n // 3)
            l, b, a = h * r.uniform(.30, .92) * (1 - .18 * rang), r.uniform(22, 54), r.uniform(-.34, .34)
            P_ = [(-b, 0), (-b * .92, -l * .74), (-b * .1, -l), (b * .86, -l * .78), (b, 0)]
            P_ = [(x + p * math.cos(a) - q * math.sin(a), h + 6 + p * math.sin(a) + q * math.cos(a)) for p, q in P_]
            d.ligne(P_, True).plein()
            m = (x + b * .16 * math.cos(a) + l * .76 * math.sin(a), h - l * .76 * math.cos(a))
            e.ligne([P_[2], m, (x + b * .16, h)]).trait(3)
            e.ligne([P_[1], m, P_[3]]).trait(2)
        q = decoupe(d.alpha(), melange(c0, c1, .55 - .25 * rang), melange(c0, c1, 1.0 - .18 * rang), bord=("FFFFFF", .55 + .15 * rang, 3), ombre=(0, -4, 12, .45), relief=.3)
        q = Q.sur(q, decoupe(e.alpha() * d.alpha(), "FFFFFF", **{**SEC, "opaque": .45}))
        t = q if t is None else Q.sur(t, q)
    return t if debout else np.ascontiguousarray(t[::-1])


class Etages:
    """Les étages du froid, du plus chaud au plus froid : plage, forêt enneigée, Antarctique, monde glacé au bout du système solaire, espace lointain, fond."""
    HE = 1150

    def __init__(self):
        w = 1400
        HE = self.HE
        g = lambda *a: degrade(list(a), HE)
        self.g = [g((0, "1E9AD0"), (.45, "8ADCE8"), (.70, "FFF0C8"), (1, "FFE0A0")), g((0, "1C2E6A"), (.45, "5A6CB8"), (.75, "F0B4B0"), (1, "FFD8C0")),
                  g((0, "071A42"), (.5, "12508A"), (.8, "4EA8C8"), (1, "BFE8F0")), g((0, "0A0A26"), (.55, "2A1E56"), (.85, "5A4284"), (1, "7A5A96")),
                  g((0, "04040E"), (.5, "120C2E"), (1, "1A1240")), g((0, "060E2A"), (.6, "0F2E66"), (1, "1E5490"))]
        bd = lambda *a, **k: D.colline(w, *a, **k)[0]
        L = [[] for _ in range(6)]
        # 0 : plage
        P_ = Dessin(900, 940)
        V.palmier(P_, 420, 920, 830, 5, .15)
        pal = decoupe(P_.alpha(), "5AA04E", "3E5A2A", bord=("F4FFC8", .6, 3), ombre=(0, 8, 12, .4))
        L[0] += [(disque(92, "FFF9DC", "FFD45A"), 560, 330, 1, .10), (D.banc_nuages(420, 70, "FFFFFF", "D8F0F8", 3), 250, 250, 1, .16),
                 (self._mer(w), 540, 800, 1, .30), (bd(200, 420, 18, 3, 1.6, "dune", "FFE7B0", "E0A860", bord=("FFFFFF", .8, 4)), 540, 1010, 1, 1.0),
                 (pal, 130, 670, 1, 1.0), (self._parasol(), 400, 905, 1, 1.0)]
        # 1 : forêt enneigée, chalet
        pin = lambda n, tete, gr: dict(plantes=lambda d, yc: [V.arbre(d, x, yc[int(min(x, w - 1))], h, int(7 * x) % 97, "pin") for x, h in zip(np.linspace(30, w - 30, n), np.random.default_rng(gr).uniform(.5, .95, n) * tete)])
        L[1] += [(bd(300, 400, 120, 5, 2.4, "montagne", "D8DCF4", "8C98D0", bord=("FFFFFF", .8, 4)), 540, 760, 1, .22), (bd(330, 400, 50, 8, 2.2, "colline", "8CA0D4", "4E62A4", bord=("FFFFFF", .9, 6), **pin(15, 300, 2)), 540, 850, 1, .45),
                 (self._chalet(), 300, 900, 1, .8), (bd(300, 460, 30, 12, 1.8, "colline", "F4F8FF", "A8BCE8", bord=("FFFFFF", .9, 5), **pin(9, 260, 7)), 540, 1020, 1, 1.0)]
        # 2 : Antarctique
        r = np.random.default_rng(3)
        P2 = [(20, 330), (80, 120), (190, 60), (300, 150), (360, 40), (470, 130), (560, 90), (660, 230), (700, 330)]
        mur, _ = glace_facettes(720, 340, P2, "F4FCFF", "6CB4E4", 12, 44, contraste=.26)
        L[2] += [(mur, 300, 800, 1, .35), (bd(120, 460, 26, 6, 1.9, "colline", "FFFFFF", "A4CCF0", bord=("FFFFFF", .9, 5)), 540, 1000, 1, 1.0)]
        # 3 : monde glacé, loin du Soleil
        L[3] += [(self._planete(), 250, 420, 1, .12), (disque(13, "FFFFFF", "FFF2C8"), 640, 250, 1, .08), (bd(300, 400, 130, 9, 2.8, "montagne", "B4A0D8", "5A4494", bord=("F0E0FF", .8, 4)), 540, 860, 1, .4),
                 (self._crateres(w), 540, 1015, 1, 1.0)]
        # 4 : espace lointain
        L[4] += [(self._galaxie(), 330, 640, 1, .25)]
        self.L = L
        self.da = self._dalle(False), self._dalle(True)
        self.st = _stalactites()
        self.et = Etoiles(520, 9, 0, HE, x0=0, x1=W)
        self.petits = [Manchot(.42, False, 2), Manchot(.36, False, 5), Manchot(.30, False, 8)]
        self.au = np.random.default_rng(2).uniform(0, TAU, 5)
        r = np.random.default_rng(9)
        self.fl = [(float(r.uniform(0, W)), float(r.uniform(0, 1)), float(r.uniform(60, 150)), float(r.uniform(2, 5.5))) for _ in range(90)]
        self.go = Goelands(3, 12)
        bal = _pi(130, 130, lambda d: d.rond(65, 65, 46).plein(), "FFFFFF", "D8E4F0", ombre=(0, 7, 9, .45), relief=.35)
        for k, c in enumerate(("F0553E", "2E9AD0", "FFC84A")):
            a = TAU * k / 3
            bal = Q.sur(bal, _pi(130, 130, lambda d: d.courbe([(65, 65), (65 + 30 * math.cos(a - .5), 65 + 30 * math.sin(a - .5)), (65 + 45 * math.cos(a - .42), 65 + 45 * math.sin(a - .42)), (65 + 46 * math.cos(a), 65 + 46 * math.sin(a)), (65 + 45 * math.cos(a + .42), 65 + 45 * math.sin(a + .42)), (65 + 30 * math.cos(a + .5), 65 + 30 * math.sin(a + .5))], True, .5).plein(), c, **{**SEC, "relief": .15}))
        self.bal = bal
        self.etm = _pi(110, 110, lambda d: d.courbe([(55 + (44 if i % 2 == 0 else 17) * math.sin(TAU * i / 10), 55 - (44 if i % 2 == 0 else 17) * math.cos(TAU * i / 10)) for i in range(10)], True, .7).plein(), "FF8A5A", "D8502E", relief=.4)

    @staticmethod
    def _mer(w):
        d = Dessin(w, 260)
        x = np.arange(0, w + 20, 20)
        d.ligne([(a, 14 + 3 * math.sin(a * .05)) for a in x] + [(w, 260), (0, 260)], True).plein()
        t = decoupe(d.alpha(), "2EB8D8", "8AE4E0", bord=("FFFFFF", .7, 4), ombre=None, relief=.1)
        d = Dessin(w, 260)
        r = np.random.default_rng(1)
        for _ in range(60):
            a, y = r.uniform(0, w), r.uniform(26, 200)
            d.ligne([(a, y), (a + r.uniform(20, 90), y)]).trait(2.4)
        return Q.sur(t, decoupe(d.alpha(), "FFFFFF", **{**SEC, "opaque": .7}))

    @staticmethod
    def _parasol():
        w, h = 420, 400
        t = _pi(w, h, lambda d: d.ligne([(206, 60), (230, 386)]).trait(9), "FFF4E0", "C8A878")
        for k, c in enumerate(("F0553E", "FFF6E8", "F0553E", "FFF6E8", "F0553E")):
            x0, x1 = 30 + 72 * k, 30 + 72 * (k + 1)
            t = Q.sur(t, _pi(w, h, lambda d: d.courbe([(206, 24), (mix(206, x0, .7), 70), (x0, 168), ((x0 + x1) / 2, 150), (x1, 168), (mix(206, x1, .7), 70)], True, .55).plein(), c, melange(c, "8A2A2A", .25), ombre=(0, 5, 8, .25)))
        return t

    @staticmethod
    def _chalet():
        w, h = 420, 330
        t = _pi(w, h, lambda d: d.ligne([(70, 150), (350, 150), (350, 316), (70, 316)], True).plein(), "B4683E", "6A3420")
        t = Q.sur(t, _pi(w, h, lambda d: [d.ligne([(72, y), (348, y)]).trait(2.5) for y in range(168, 316, 20)], "4A2014", **{**SEC, "opaque": .5}))
        t = Q.sur(t, _pi(w, h, lambda d: d.ligne([(210, 30), (392, 164), (366, 176), (210, 66), (54, 176), (28, 164)], True).plein(), "FFFFFF", "CFDDF4", ombre=(0, 8, 12, .4)))
        t = Q.sur(t, _pi(w, h, lambda d: d.ligne([(210, 66), (366, 176), (54, 176)], True).plein(), "8E4A2C", "6A3420", ombre=None, bord=None))
        t = Q.sur(t, _pi(w, h, lambda d: [d.ligne([(x, y), (x + 52, y), (x + 52, y + 56), (x, y + 56)], True).plein() for x, y in ((98, 206), (270, 206), (184, 106))], "FFF0A8", "FFB84A", bord=("FFFFFF", .9, 3), ombre=None))
        return Q.sur(t, _pi(w, h, lambda d: ([d.ligne([(x + 26, y), (x + 26, y + 56)]).trait(4) for x, y in ((98, 206), (270, 206), (184, 106))], d.ligne([(188, 316), (188, 224), (232, 224), (232, 316)], True).plein()), "4A2014", **SEC))

    @staticmethod
    def _planete(R=190):
        w = int(R * 3.3)
        c = w / 2

        def anneau(d, a0, a1):
            for q, e in ((1.52, 16), (1.34, 20), (1.20, 8)):
                d.courbe([(c + R * q * math.cos(a) * math.cos(-.30) - R * q * .26 * math.sin(a) * math.sin(-.30), c + R * q * math.cos(a) * math.sin(-.30) + R * q * .26 * math.sin(a) * math.cos(-.30)) for a in np.linspace(a0, a1, 40)]).trait(e)
        t = _pi(w, w, lambda d: anneau(d, math.pi, TAU), "C8B4F0", "8A74C0", ombre=None)
        t = Q.sur(t, _pi(w, w, lambda d: d.rond(c, c, R).plein(), "8EC8F0", "3E4CA0", bord=("E8F8FF", .9, 5), ombre=(0, 8, 20, .5), relief=.2))
        b = Dessin(w, w)
        b.rond(c, c, R).plein()
        m = b.alpha()
        b = Dessin(w, w)
        for y, e in ((-.55, 16), (-.28, 26), (.06, 20), (.36, 30), (.66, 14)):
            b.courbe([(c - R * 1.1, c + y * R + 20), (c, c + y * R - 8), (c + R * 1.1, c + y * R - 34)]).trait(e)
        t = Q.sur(t, decoupe(b.alpha() * m, "DDF0FF", **{**SEC, "opaque": .30}))
        return Q.sur(t, _pi(w, w, lambda d: anneau(d, 0, math.pi), "F0E4FF", "B09AE0", ombre=(0, 6, 9, .4)))

    @staticmethod
    def _crateres(w):
        t, y = D.colline(w, 160, 460, 24, 15, 2.0, "colline", "D4C4F0", "6A54A8", bord=("FFFFFF", .9, 5))
        d = Dessin(w, 620)
        r = np.random.default_rng(5)
        for _ in range(20):
            x = r.uniform(0, w)
            q = r.uniform(14, 52)
            d.rond(x, y[int(x)] + r.uniform(50, 180), q, q * .30).plein()
        return Q.sur(t, decoupe(d.alpha(), "4E3C86", "8A74C4", bord=None, ombre=None, relief=.3))

    @staticmethod
    def _galaxie(w=900):
        r = np.random.default_rng(4)
        im = np.zeros((w, w, 3), np.float32)
        L = []
        for b in range(2):
            for _ in range(1500):
                q = r.uniform(0, 1) ** .8
                a = b * math.pi + 4.6 * q + r.normal(0, .26 + .10 * q)
                x, y = q * w * .44 * math.cos(a), q * w * .44 * math.sin(a) * .46
                x, y = x * math.cos(-.4) - y * math.sin(-.4), x * math.sin(-.4) + y * math.cos(-.4)
                c = melt("FFE8C8", "8AA0FF", q) * r.uniform(.5, 1)
                L.append([w / 2 + x, w / 2 + y, r.uniform(.8, 2.6), *c, .8 * (1 - .6 * q)])
        t = np.zeros((w, w, 3), np.float32)
        yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
        for x, y, e, c0, c1, c2, o in L:
            x0, x1, y0, y1 = int(max(x - 9, 0)), int(min(x + 9, w)), int(max(y - 9, 0)), int(min(y + 9, w))
            g = np.exp(-((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / (2 * e * e)) * o
            t[y0:y1, x0:x1] += g[..., None] * np.float32([c0, c1, c2])
        t += .9 * cv2.GaussianBlur(t, (0, 0), 16) + 1.4 * cv2.GaussianBlur(t, (0, 0), 44) * col("B890FF")
        u, v = (xx - w / 2), (yy - w / 2)
        u, v = u * math.cos(.4) - v * math.sin(.4), u * math.sin(.4) + v * math.cos(.4)
        t += np.exp(-(u / 74) ** 2 - (v / 42) ** 2)[..., None] * col("FFF0D0") * 1.1
        t = np.clip(t, 0, 1)
        return vers8(t / np.maximum(t.max(-1, keepdims=True), 1e-3), t.max(-1))

    @staticmethod
    def _dalle(froide):
        w, h = 1400, 120
        t = _pi(w, h, lambda d: d.ligne([(0, 24), (w, 24), (w, 92), (0, 92)], True).plein(), "C8D8F0" if froide else "E8C48C", "5A74A8" if froide else "9A6A3A", bord=("FFFFFF", .9, 5), ombre=(0, 16, 24, .6))
        r = np.random.default_rng(7)
        return Q.sur(t, _pi(w, h, lambda d: [d.ligne([(x, 30), (x + r.uniform(-4, 4), 88)]).trait(2.5) for x in np.arange(30, w, 92)], "2A3A62" if froide else "5A3A1C", **{**SEC, "opaque": .4}))

    def poser(self, img, t, S):
        """S : pixels descendus. L'étage k occupe les ordonnées k * HE - S … (k + 1) * HE - S, décalées pour que le plancher 0 soit sous la cabine."""
        HE = self.HE
        for k in range(6):
            y0 = 1010 - HE + k * HE - S                                                              # haut de l'étage à l'écran
            y1 = y0 + HE
            if y1 < -160 or y0 > H + 10:
                continue
            a, b = max(int(y0), 0), min(int(y1) + 1, H)
            if k == 5:
                b = H
            if b > a:
                g = self.g[k]
                i = np.clip(np.arange(a, b) - int(y0), 0, HE - 1)
                img[a:b] = g[i][:, None, :]
            if k in (2, 3, 4, 5):
                self._ciel(img, k, t, y0, a, b)
            dy = y0 + HE / 2 - 960                                                                   # parallaxe : le lointain glisse moins vite
            for tx, x, y, e, p in self.L[k]:
                poser_libre(img, tx, x, y0 + y - dy * .16 * (1 - p), e)
            if k in (1, 2):                                                                          # il neige
                L = [[(x + 30 * math.sin(.9 * t + 7 * q)) % W, y0 + (q * HE + v * t) % HE, e, 1, 1, 1, .85] for x, q, v, e in self.fl]
                L = [f for f in L if -10 < f[1] < H + 10]
                if L:
                    N.semer(img, np.float32(L), 0)
            if k == 0:
                self._plage(img, t, y0)
            if k == 2:
                for m, x, y, q in ((self.petits[0], 250, 985, 0), (self.petits[1], 380, 1004, 2), (self.petits[2], 140, 1000, 4)):
                    b_ = .5 + .5 * math.sin(7 * t + q)
                    m.poser(img, x, y0 + y - 6 * abs(math.sin(5 * t + q)), t, 1, 0, (.2 + .9 * b_, .2 + .9 * b_))
        for k in range(5):                                                                           # planchers, par-dessus l'étage du dessous
            y1 = 1010 + k * HE - S
            if -260 < y1 < H + 60:
                if k > 0:
                    poser_libre(img, self.st, 540 + 90 * (k % 2), y1 + 62, 1, ay=0)
                poser_libre(img, self.da[int(k > 0)], 540, y1, 1, ay=24 / 120)

    def _plage(self, img, t, y0):
        """Ballon, étoile de mer, mouettes : l'été."""
        poser_libre(img, self.bal, 560, y0 + 985 - 26 * abs(math.sin(2.6 * t)), 1, 1.6 * math.sin(1.3 * t))
        poser_libre(img, self.etm, 262, y0 + 1052, 1, .3)
        self.go.poser(img, t, y0 + 420, 1)

    def _ciel(self, img, k, t, y0, a, b):
        if b - a < 4:
            return
        v = img[a:b]
        if k == 2:                                                                                   # aurore : rideaux verts et violets
            L = []
            for i, p in enumerate(self.au):
                x = 110 + 190 * i + 60 * math.sin(.7 * t + p)
                for j in range(5):
                    L.append((x + 30 * math.sin(1.1 * t + p + j), y0 + 130 + 85 * j, 150, ("6AFFC0", "8AFFD8", "B08AFF")[(i + j) % 3], .17))
            K.lueurs(img, L)
        elif k in (3, 4, 5):
            if k == 4:
                K.lueurs(img, [(200, y0 + 300, 420, "7A4AC8", .34), (760, y0 + 520, 460, "2A6AC8", .30), (420, y0 + 900, 420, "C84A9A", .24)])
            self.et.poser(img, Camera(y=-(y0) * .9), t, .9 if k < 5 else .3) if k != 5 else None


class Ascenseur(Q.Question):
    """Un vieil ascenseur descend les étages du froid : plage, forêt enneigée, Antarctique, monde glacé, espace lointain. Un manchot grelotte dedans. Y a-t-il un
    dernier étage ? VRAI : la cabine touche le fond au moment du verdict."""
    debut, transition = "i3_affirmation:debut+0.42", ("traversee", .62, dict(cx=540, cy=770, flash=.10))
    cadre = 770
    n, bloc, verdict, taille = 3, "i3", "VRAI", 82
    lignes = ("Il existe une température", "*la plus froide possible*.")
    voile = ("061436", .50)
    XA, YP = 782, 1004

    def monter(self):
        self.e = Etages()
        self.ma = Manchot(.92)
        self.cf_, self.cg = cabine()
        self.cd = cadran_froid()
        ai = _pi(200, 30, lambda d: d.ligne([(100, 8), (188, 13), (188, 17), (100, 22)], True).plein(), "2A1A3A", "2A1A3A", bord=None, ombre=(0, 3, 4, .5))
        self.ai = Q.sur(ai, _pi(200, 30, lambda d: d.rond(100, 15, 11).plein(), "F2C668", "9A6422"))
        self.cr = cristaux(1500, 560, 4)
        self.sol, _ = glace_facettes(1300, 960, [(0, 20), (1300, 20), (1300, 960), (0, 960)], "D8F2FF", "0B2C6C", 17, 190, contraste=.30, ombre=None)
        self.ne = neige_sur(np.pad(np.ones((60, 1300), np.float32), ((40, 0), (0, 0))), 30, 6)
        self.ne = decoupe(self.ne, "FFFFFF", "C4DDF8", bord=("FFFFFF", .6, 3), ombre=(0, 4, 8, .35), relief=.15)
        self.gi = self._givre()
        r = np.random.default_rng(5)
        self.pous = [(float(r.uniform(-1, 1)), float(r.uniform(.3, 1)), float(r.uniform(4, 13)), float(r.uniform(.5, 1.3))) for _ in range(70)]
        self.total = 5 * Etages.HE

    @staticmethod
    def _givre():
        g = Dessin(400, 620)
        r = np.random.default_rng(2)
        for _ in range(38):
            x, y = (r.choice([40, 360]), r.uniform(130, 560)) if r.uniform() < .6 else (r.uniform(40, 360), r.choice([128, 556]))
            Q.fougere_givre(g, x, y, r.uniform(40, 110), math.atan2(340 - y, 200 - x) + r.uniform(-.8, .8), r)
        return decoupe(g.alpha(), "FFFFFF", "D4ECFF", **{**SEC, "opaque": .9})

    def S(self, t):
        a, b = self.t0 + .30, self.jeu.ti
        u = sat((t - a) / (b - a))
        return self.total * (.16 * u + .84 * u ** 1.5)

    def decor(self, t):
        ti = self.jeu.ti
        S, w = self.S(t), t - ti
        img = np.zeros((H, W, 3), np.float32)
        self.e.poser(img, t, S)
        k = S / self.total                                                                           # 0 : chaud, 1 : le plus froid possible
        yb = 1010 + 5 * Etages.HE - S                                                                # sol du fond
        if yb < H + 620:
            poser_libre(img, self.cr, 540, yb + 16, 1, ay=1)
            poser_libre(img, self.sol, 540, yb - 20, 1, 0, 1, ay=0)
            poser_libre(img, self.ne, 540, yb - 40, 1, 0, 1, ay=0)
        y = self.YP
        r = 0.0
        if w < 0:
            y += 5 * math.sin(9 * t) * k
            r = .012 * math.sin(3.1 * t)
        else:
            y += -46 * abs(math.sin(9 * w)) * math.exp(-4.5 * w)
            r = .05 * math.sin(15 * w) * math.exp(-4 * w)
        x = self.XA
        v = abs(self.S(t + .02) - self.S(t - .02)) / .04
        self._vitesse(img, t, v, k)
        # câbles
        d = Dessin(W // 2, H // 2)
        for dx in (-15, 15):
            d.ligne([((x + dx) / 2, -5), ((x + dx * .7) / 2, (y - 512) / 2)]).trait(3)
        N.voile(img, np.roll(d.alpha(), 4, 1), (.02, .03, .08), .4)
        N.voile(img, d.alpha(), melt("E8C070", "A8BCD8", k), .95)
        halo(img, x, y - 300, 420, melange("FFC870", "9CD0FF", k), .42)
        poser_libre(img, self.cf_, x, y, .77, r, 1, ay=560 / 620)
        halo(img, x - 10, y - 310, 180, "FFD890", .55 * (1 - .6 * k))
        yy = -34 * abs(math.sin(9 * w)) * math.exp(-4 * w) if w > 0 else 0
        fr = pas(.16, .62, k)
        b_ = .22 + .10 * math.sin(3 * t) if w < 0 else .25 + 1.5 * math.exp(-2.2 * w)
        self.ma.poser(img, x - 24, y - 8 + yy, t, .81, fr, (b_ * (1 - .8 * fr) + .02, b_ * (1 - .8 * fr) + .02), r)
        if k > .2:
            self.ma.souffle(img, x + 20, y - 205, t, .9)
        poser_libre(img, self.cg, x, y, .77, r, 1, ay=560 / 620)
        poser_libre(img, self.gi, x, y, .77, r, pas(.25, .95, k), ay=560 / 620)
        # cadran et aiguille
        X, Y_ = x + 444 * math.sin(r), y - 444
        poser_libre(img, self.cd, X, Y_ + 13, .68, r, 1, ay=1 - 26 / 150)
        a = math.pi + math.pi * (.06 + .90 * k) + (.03 * math.sin(40 * t) * k if w < 0 else .10 * math.exp(-3 * w) * math.sin(34 * w))
        poser_libre(img, self.ai, X, Y_ - 1, .68, a, 1)
        if 0 < w < 1.4:                                                                              # neige soulevée par le choc
            L = []
            for a_, v_, rr, vi in self.pous:
                q = w / vi
                if q < 1:
                    L.append([x + 150 * np.sign(a_) + a_ * 620 * (1 - math.exp(-2.4 * w)), 1010 - 330 * v_ * w * (1 - q) * 2 + 20, rr * (1 + q), .92, .97, 1, .8 * (1 - q)])
            if L:
                N.semer(img, np.float32(L), 0)
        eclat(img, .78, .36)
        D_ombre(img, .26)
        if 0 <= w < .5:
            f = 12 * math.exp(-8 * w)
            img = np.roll(img, int(f * math.sin(60 * w)), 0)
        return img

    def _vitesse(self, img, t, v, k):
        """Traits de vitesse le long de la cage, poussières puis flocons qui filent vers le haut."""
        r = np.random.default_rng(3)
        d = Dessin(W // 2, H // 2)
        for i in range(34):
            x, p, l = r.uniform(0, W), r.uniform(0, 1), r.uniform(.03, .10) * v * .9
            y = H - ((p * H + .9 * self.S(t) * (1 + .3 * r.uniform())) % (H + 300))
            d.ligne([(x / 2, y / 2), (x / 2, (y + l) / 2)]).trait(1.6)
        N.ajouter(img, d.alpha()[..., None] * melt("FFF6D8", "DCEEFF", k), .30 * sat(v / 900), True)


class Volets:
    """Afficheur à volets (comme dans les vieilles gares) : chaque case tourne, puis s'arrête sur son signe."""
    SIGNES = "0123456789"

    def __init__(self, texte, arrets, l=104, h=168, larges={}):
        self.tx, self.ar, self.l, self.h = texte, arrets, l, h
        self.larg = [l if c not in ",°" else int(l * .52) for c in texte]
        self.c = {}

    def case(self, s, l):
        """Carte entière d'un signe."""
        if (s, l) not in self.c:
            h = self.h
            w = l + 16
            t = _pi(w, h + 20, lambda d: (d.ligne([(18, 10), (w - 18, 10), (w - 10, 18), (w - 10, h + 2), (w - 18, h + 10), (18, h + 10), (10, h + 2), (10, 18)], True).plein()), "26365E", "121C38", bord=("A8C4F0", .6, 3), ombre=(0, 7, 10, .55), relief=.12)
            if s.strip():
                x, L, m, b = Q.papier_mot(s, "noir", 128, "FFF6DC", 0, .6)
                t = Q.coller(t.copy(), x, w / 2 - L / 2 - m, h * .5 + 10 + 45 - b)
            self.c[(s, l)] = t
        return self.c[(s, l)]

    def poser(self, img, x, y, t, t0, ech=1.0, tremble=0.0):
        """x, y : centre. Les volets tournent de t0 à leur arrêt."""
        L = sum(self.larg) + 6 * (len(self.tx) - 1)
        X = x - L / 2 * ech
        for i, (c, l) in enumerate(zip(self.tx, self.larg)):
            cx = X + l / 2 * ech
            X += (l + 6) * ech
            a = self.ar[i]
            cy = y + tremble * math.sin(37 * t + 2 * i)
            per = .085 if t < a - .35 else .11
            n = (a - t) / per                                                                        # volets restants
            roule = c.isdigit()
            if t < t0 or (n > 0 and not roule and n > 2):
                s0, s1, f = " ", " ", 0.0
            elif n > 0:
                k = int(math.ceil(n))
                sg = (lambda q: self.SIGNES[(int(c) - q) % 10] if roule else (c if q <= 0 else " "))
                s0, s1, f = sg(k), sg(k - 1), k - n
            else:
                s0, s1, f = c, c, 0.0
            self._volet(img, s0, s1, f, cx, cy, l, ech)

    def _volet(self, img, s0, s1, f, x, y, l, ech):
        A, B_ = self.case(s0, l), self.case(s1, l)
        h2 = A.shape[0] // 2
        if f <= 0 or s0 == s1:
            poser_libre(img, A, x, y, ech)
        else:
            N.poser(img, np.ascontiguousarray(B_[:h2]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, ech, y - h2 * ech]]), 1)
            N.poser(img, np.ascontiguousarray(A[h2:]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, ech, y]]), 1)
            e = math.cos(math.pi * f)
            if e > .03:                                                                              # moitié haute qui bascule
                N.poser(img, np.ascontiguousarray(A[:h2]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, ech * e, y - h2 * ech * e]]), 1, (.55 + .45 * e,) * 3)
            elif e < -.03:
                N.poser(img, np.ascontiguousarray(B_[h2:]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, -ech * e, y]]), 1, (.55 - .45 * e,) * 3)
        d = Dessin(int(l * ech) + 8, 10)
        d.ligne([(2, 5), (d.w - 2, 5)]).trait(3)
        poser_libre(img, decoupe(d.alpha(), "04081A", **{**SEC, "opaque": .85}), x, y)


class ZeroAbsolu(Q.Reponse):
    """Tout en bas : l'afficheur à volets s'arrête sur -273,15 °C. Le manchot tape de la pioche pour descendre encore : rien à faire, et la neige se fige en l'air."""
    debut, transition, verdict = "i3_p1:debut-0.12", ("lumiere", .5, dict(cx=462, cy=880, c="CFEAFF")), "VRAI"
    titres = (("i3_p1:zéro-0.1", "i3_p1:rien-0.05", ["Le *zéro absolu*"], dict(taille=92)), ("i3_p1:rien", None, ["Rien de *plus froid*"], dict(taille=88)))
    voile = ("04102E", .36)

    def monter(self):
        v = self.v
        self.tr = v("i3_p1:rien")
        a = v("i3_p1:moins")
        b, c = v("i3_p1:273,15"), v("i3_p1:degrés")
        q = [a + .06] + [b + .18 + (c - .25 - b - .18) * k / 5 for k in range(6)] + [c + .05, c + .22]
        self.vo = Volets("−273,15°C", q)
        self.coups = [self.tr - .14, v("i3_p1:froid>") + .04]                                         # la pioche frappe dans les deux silences qui entourent la phrase
        self.ciel = fond([(0, "050B24"), (.35, "0E2C64"), (.62, "1E5A9C"), (.72, "3E86C4"), (1, "1A4684")])
        self.c1, self.c2 = cristaux(1500, 760, 9, "A8D8FF", "0E2E74"), cristaux(1600, 420, 14, "E0F6FF", "2E6AB8")
        self.ht = cristaux(1500, 420, 21, "9CCCF8", "0C2A6A", debout=False)
        sol, _ = glace_facettes(1300, 560, [(0, 20), (1300, 20), (1300, 560), (0, 560)], "D8F2FF", "0F3E86", 17, 120, contraste=.30, ombre=None)
        self.sol = sol
        self.ne = neige_sur(np.pad(np.ones((60, 1300), np.float32), ((40, 0), (0, 0))), 30, 6)
        self.ne = decoupe(self.ne, "FFFFFF", "C4DDF8", bord=("FFFFFF", .6, 3), ombre=(0, 4, 8, .35), relief=.15)
        self.ma, self.pi = Manchot(1.06), pioche(250)
        self.cf_, self.cg = cabine()
        self.gi = Ascenseur._givre()
        ch = Dessin(40, 620)
        for k in range(20):
            (ch.rond(20, 16 + 31 * k, 9, 15) if k % 2 else ch.rond(20, 16 + 31 * k, 4, 15)).trait(5)
        self.ch = decoupe(ch.alpha(), "B8C8E4", "5A6C94", bord=("FFFFFF", .7, 2), ombre=(0, 5, 8, .5), relief=.3)
        r = np.random.default_rng(6)
        self.fl = [(float(r.uniform(0, W)), float(r.uniform(0, H)), float(r.uniform(.5, 1.6)), float(r.uniform(0, TAU)), float(r.uniform(5, 17))) for _ in range(120)]
        self.et_ = self._flocons()
        self.ec = [(float(r.uniform(-math.pi, 0)), float(r.uniform(200, 760)), float(r.uniform(.25, .6)), float(r.uniform(2, 5))) for _ in range(34)]
        g = Dessin(W, H)
        r = np.random.default_rng(8)
        for _ in range(64):
            c_ = int(r.integers(4))
            x, y = [(0, r.uniform(0, H)), (W, r.uniform(0, H)), (r.uniform(0, W), 0), (r.uniform(0, W), H)][c_]
            Q.fougere_givre(g, x, y, r.uniform(110, 320), math.atan2(H / 2 - y, W / 2 - x) + r.uniform(-.7, .7), r)
        self.gv = np.float32(g.alpha())

    @staticmethod
    def _flocons():
        """Trois dessins de flocons découpés."""
        T_ = []
        for g in range(3):
            d = Dessin(80, 80)
            for k in range(6):
                a = TAU * k / 6
                d.ligne([(40, 40), (40 + 34 * math.cos(a), 40 + 34 * math.sin(a))]).trait(4)
                for q in ((.45, .75), (.6,), (.35, .6, .85))[g]:
                    for s in (-1, 1):
                        x, y = 40 + 34 * q * math.cos(a), 40 + 34 * q * math.sin(a)
                        d.ligne([(x, y), (x + 12 * math.cos(a + s * .9), y + 12 * math.sin(a + s * .9))]).trait(3)
            T_.append(decoupe(d.alpha(), "FFFFFF", "D8ECFF", bord=None, ombre=(0, 2, 3, .3), relief=.1, grain=0))
        return T_

    def tau(self, t):
        """Temps de la neige : il ralentit, puis s'arrête quand la voix dit « Rien »."""
        a = self.tr
        u = max(min(t, a) - self.t0, 0)
        d = a - self.t0
        return u - u * u / (2 * d)                                                                   # vitesse 1 -> 0

    def decor(self, t):
        u = self.u(t)
        cam = Camera(x=-16 + 30 * u, z=.14 * doux(u))
        z = 1 + .05 * doux(u)
        img = self.ciel.copy()
        halo(img, 500, 760, 700, "4EA8F0", .42)
        for tx, x, y, p, ay in ((self.c1, 540, 1330, .5, 1), (self.ht, 540, -60, .7, 0)):
            poser_libre(img, tx, x - cam.x * p, y, z, 0, 1, ay=ay)
        brume(img, 900, 1330, "9CD0FF", .30, t, graine=4)
        self._neige(img, t, 0)
        poser_libre(img, self.c2, 540 - cam.x * .8, 1372, z, 0, 1, ay=1)
        # la cabine ouverte, à droite
        x = 872 - cam.x
        halo(img, x, 1100, 330, "FFC870", .40)
        poser_libre(img, self.cf_, x, 1376, .76, 0, 1, ay=560 / 620)
        halo(img, x - 10, 1080, 170, "FFD890", .45)
        poser_libre(img, self.cg, x, 1376, .76, 0, 1, ay=560 / 620)
        poser_libre(img, self.gi, x, 1376, .76, 0, 1, ay=560 / 620)
        poser_libre(img, self.sol, 540 - cam.x, 1352, 1.02, 0, 1, ay=0)
        poser_libre(img, self.ne, 540 - cam.x, 1336, 1.02, 0, 1, ay=0)
        self._piocheur(img, t, 400 - cam.x, 1386)
        # l'afficheur pendu à ses chaînes
        ch = max(0.0, 1 - (t - self.t0) / .55)
        y = 742 - 900 * ch ** 2.2
        bal = .010 * math.sin(1.5 * t)
        vib = 2.2 * sum(math.exp(-7 * (t - c)) for c in self.coups if t > c)
        for dx in (-330, 330):
            poser_libre(img, self.ch, 500 + dx + 300 * bal, y - 96, 1, bal, 1, ay=1)
        halo(img, 500, y, 460, "7CC4FF", .30 + .30 * pas(self.vo.ar[-1], self.vo.ar[-1] + .3, t) * (1 - .6 * pas(self.vo.ar[-1] + .3, self.vo.ar[-1] + 1.2, t)))
        self._panneau(img, 500 + 160 * bal, y)
        self.vo.poser(img, 500 + 160 * bal, y, t, self.t0 + .35, .92, vib)
        self._neige(img, t, 1)
        g = pas(self.t0 + .6, self.tr + .8, t)
        N.ajouter(img, (self.gv * np.clip((g * 1.5 - _bords_()) * 3, 0, 1))[..., None] * col("E4F4FF"), .55, True)
        eclat(img, .80, .34)
        D_ombre(img, .30)
        return img

    def _panneau(self, img, x, y):
        if not hasattr(self, "pn"):
            L = int((sum(self.vo.larg) + 6 * 8) * .92) + 74
            self.pn = _pi(L + 40, 260, lambda d: d.ligne([(36, 20), (L + 4, 20), (L + 20, 36), (L + 20, 224), (L + 4, 240), (36, 240), (20, 224), (20, 36)], True).plein(), "46588A", "1C2746", bord=("CFE2FF", .8, 5), ombre=(0, 14, 22, .6), relief=.25)
            self.pn = Q.sur(self.pn, _pi(L + 40, 260, lambda d: [d.rond(a, b, 7).plein() for a in (44, L - 4) for b in (44, 216)], "C8D8F4", "7A8CB4", ombre=(0, 2, 3, .5)))
        poser_libre(img, self.pn, x, y, 1)

    def _neige(self, img, t, rang):
        s = self.tau(t)
        fige = pas(self.tr - .3, self.tr + .25, t)
        for i, (x, y, z, p, e) in enumerate(self.fl):
            if (z > 1.05) != bool(rang):
                continue
            Y_ = (y + 210 * z * s) % (H + 80) - 40
            X = x + 34 * math.sin(1.3 * s + p)
            poser_libre(img, self.et_[i % 3], X, Y_, e / 40 * z, p + .9 * s, .55 + .35 * (z > 1.05))
        if fige > 0 and rang:
            K.lueurs(img, [(x + 34 * math.sin(1.3 * s + p), (y + 210 * z * s) % (H + 80) - 40, 20 * z, "DFF2FF", .22 * fige) for x, y, z, p, e in self.fl[::3]])

    def _piocheur(self, img, t, x, y):
        """Il lève la pioche, frappe : étincelles, rebond ; la glace ne bouge pas."""
        a = -.35                                                                                     # angle de la pioche (0 : debout)
        pen = 0.0
        for c in self.coups:
            w = t - c
            if -.42 < w <= 0:
                u = (w + .42) / .42
                a = mix(-.35, -1.15, doux(min(u / .55, 1))) if u < .55 else mix(-1.15, 1.70, ((u - .55) / .45) ** 2)
                pen = -.06 * doux(min(u / .55, 1)) if u < .55 else mix(-.06, .15, ((u - .55) / .45) ** 2)
            elif 0 < w < .34:
                a = 1.70 - 1.48 * math.sin(math.pi * .5 * sat(w / .34)) + .10 * math.sin(60 * w) * math.exp(-10 * w)
                pen = .15 * (1 - w / .34)
        last = t - self.coups[-1]
        if last >= .34:
            a = .22 - .57 * doux(sat((last - .34) / .4))
        av = pas(self.t0, self.t0 + .9, t)                                                           # il sort de la cabine et vient se planter au milieu
        x = mix(x + 330, x, av)
        pasx = (1 - av) * (av > 0)
        fr = .55 + .45 * (last > .5)
        bob = -10 * abs(math.sin(11 * (t - self.t0))) * pasx * 2
        en = self.ma.poser(img, x, y + bob, t, 1, fr * .8, (.15 + .2 * max(a, 0), -1.0 - .45 * a), pen)
        X, Y_ = en(112, -150)
        poser_libre(img, self.pi, X, Y_, .96, pen + a, 1, ay=.80)
        self.ma.souffle(img, x + 24, y - 262, t, 1.1)
        for c in self.coups:
            w = t - c
            if 0 <= w < .7:
                fx, fy = x + 262, y - 34
                halo(img, fx, fy, 210, "DFF4FF", .9 * math.exp(-9 * w))
                L = []
                for an, vv, vi, rr in self.ec:
                    if w < vi:
                        L.append([fx + vv * w * math.cos(an), fy + vv * w * math.sin(an) + 900 * w * w, rr * (1 - w / vi), .95, .98, 1, 1])
                if L:
                    N.semer(img, np.float32(L), 1)

    def sons_(self):
        return self.coups


@functools.lru_cache(maxsize=1)
def _bords_():
    """Distance au bord de l'image (0 au bord, 1 vers le centre) : le givre gagne depuis les bords."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.clip(np.minimum(np.minimum(x, W - x) / 420, np.minimum(y, H - y) / 560), 0, 1)


class Particules(Q.Reponse):
    """Des particules en boule de papier : orange et rapides quand il fait chaud ; le froid gagne, elles ralentissent, bleuissent ; à la fin, il ne reste qu'un frémissement."""
    debut, transition, verdict = "i3_p2:debut-0.20", ("fondu", .40), "VRAI"
    titres = (("i3_p2:particules-0.2", None, ["Impossible de", "*ralentir plus*"], dict(taille=88)),)
    voile = ("080C26", .40)
    N_ = 42

    def monter(self):
        v = self.v
        self.ta, self.tb = v("i3_p2:debut") + .55, v("i3_p2:ralentir") + .10
        r = np.random.default_rng(12)
        n = self.N_
        R = r.uniform(38, 68, n)
        P_ = []
        for i in range(n):
            for _ in range(4000):
                q = np.array([r.uniform(R[i] + 6, W - R[i] - 6), r.uniform(R[i] + 6, H - R[i] - 6)])
                if all(np.hypot(*(q - P_[j])) > R[i] + R[j] + 3 for j in range(len(P_))):
                    break
            P_.append(q)
        P_ = np.array(P_)
        a = r.uniform(0, TAU, n)
        V_ = np.column_stack([np.cos(a), np.sin(a)]) * r.uniform(520, 1050, n)[:, None]
        m = R ** 2
        dt, T_ = 1 / 240, 3.6                                                                        # chocs élastiques, en « temps des particules »
        H_, self.chocs = [], []                                                                      # chocs : (instant en temps des particules, position, vitesse)
        for k in range(int(T_ / dt)):
            if k % 2 == 0:
                H_.append(P_.copy())
            P_ = P_ + V_ * dt
            for ax, L in ((0, W), (1, H)):
                b = (P_[:, ax] < R) & (V_[:, ax] < 0) | (P_[:, ax] > L - R) & (V_[:, ax] > 0)
                V_[b, ax] *= -1
            D_ = P_[:, None] - P_[None]
            d2 = np.hypot(D_[..., 0], D_[..., 1])
            I, J = np.where(np.triu(d2 < R[:, None] + R[None], 1))
            for i, j in zip(I, J):
                nn = (P_[i] - P_[j]) / max(d2[i, j], 1e-3)
                q = np.dot(V_[i] - V_[j], nn)
                if q < 0:
                    f = 2 * q / (m[i] + m[j])
                    self.chocs.append((k * dt, float(P_[i][0] / W), float(-q)))
                    V_[i] -= f * m[j] * nn
                    V_[j] += f * m[i] * nn
        self.H_, self.R = np.array(H_), R
        d = Dessin(160, 160)
        d.rond(80, 80, 62).plein()
        self.bo = [decoupe(d.alpha(), self.teinte(k / 17, 0), self.teinte(k / 17, 1), bord=("FFFFFF", .75, 4), ombre=(0, 9, 14, .5), relief=.45, lum=[(58, 52, 44, "FFFFFF", .35)], y0=10, y1=150) for k in range(18)]
        g = Dessin(W, H)
        r = np.random.default_rng(18)
        for _ in range(70):
            c_ = int(r.integers(4))
            x, y = [(0, r.uniform(0, H)), (W, r.uniform(0, H)), (r.uniform(0, W), 0), (r.uniform(0, W), H)][c_]
            Q.fougere_givre(g, x, y, r.uniform(120, 340), math.atan2(H / 2 - y, W / 2 - x) + r.uniform(-.7, .7), r)
        self.gv = np.float32(g.alpha())
        self.th = thermometre(420, 70, "E8402E")
        # vitesse en fonction du temps, puis temps des particules (intégrale)
        tt = np.arange(self.t0 - 1, self.t1 + 1.5, 1 / 120)
        v_ = 1 - .985 * np.array([pas(self.ta, self.tb, x) for x in tt])
        self.tt, self.cu = tt, np.cumsum(v_) / 120

    @staticmethod
    def teinte(f, i):
        """Couleur d'une particule : orange quand elle file, rose puis violette quand elle ralentit, bleue presque arrêtée (i : clair, foncé, halo, fond)."""
        C_ = (("FFC25A", "FF9AB0", "C8A0FF", "9CE0FF"), ("E8501E", "C83A78", "6A46C8", "1E5AB8"), ("FF9A3A", "FF6A9A", "9A6AF0", "4A9AF0"), ("B4482A", "8A2E5A", "46308A", "123A7A"))[i]
        q = min(max(f, 0), 1) * 3
        k = min(int(q), 2)
        return melange(C_[k], C_[k + 1], q - k)

    def bruits(self):
        """Un petit choc par rencontre de deux particules : serrés au début, de plus en plus rares, puis le silence."""
        L, der = [], -9.0
        for tau, x, v in self.chocs:
            t = float(np.interp(tau, self.cu, self.tt))
            if self.t0 - .1 < t < self.tb + .15 and t - der > .062 and v > 260:
                f = pas(self.ta, self.tb, t)
                L.append((t, x, v, f))
                der = t
        return L

    def place(self, t):
        s = float(np.interp(t, self.tt, self.cu)) * 120
        k = min(max(s, 0), len(self.H_) - 1.001)
        i = int(k)
        return self.H_[i] + (self.H_[i + 1] - self.H_[i]) * (k - i)

    def decor(self, t):
        f = pas(self.ta, self.tb, t)                                                                 # 0 : chaud, 1 : au plus froid
        a, b = col(melange(self.teinte(f, 3), "06040E", .55)), col(self.teinte(f, 3))
        q = np.sin(np.pi * np.linspace(0, 1, H, dtype=np.float32))[:, None]
        img = np.repeat((np.float32(a)[None] * (1 - q) + np.float32(b)[None] * q)[:, None, :], W, 1)
        K.lueurs(img, [(540 + 300 * math.sin(.5 * t), 800, 620, self.teinte(f, 2), .34), (300, 1500 + 60 * math.sin(.4 * t), 520, self.teinte(f, 2), .26)])
        K.lueur_mouvante(img, t * (1 - .9 * f) + 3, self.teinte(f, 0), .14, .007, .4)
        P0 = self.place(t)
        # traînées : où elles étaient juste avant
        d = Dessin(W // 2, H // 2)
        Pa = [self.place(t - .022 * k) for k in range(7)]
        for i in range(self.N_):
            L = np.array([p[i] for p in Pa])
            if np.hypot(*(L[0] - L[-1])) > 9:
                for k in range(6):
                    d.c.set_source_rgba(1, 1, 1, .8 * (1 - k / 6) ** 1.2)
                    d.ligne([tuple(L[k] / 2), tuple(L[k + 1] / 2)]).trait(self.R[i] * (.92 - .09 * k))
        N.ajouter(img, d.alpha()[..., None] * col(self.teinte(f, 0)), .55, True)
        k = min(int(round(f * 17)), 17)
        K.lueurs(img, [(x, y, 2.3 * r_, self.teinte(f, 2), .30 - .12 * f) for (x, y), r_ in zip(P0, self.R)])
        q = 1.6 * f
        for i, ((x, y), r_) in enumerate(zip(P0, self.R)):
            poser_libre(img, self.bo[k], x + q * math.sin(41 * t + 3 * i), y + q * math.sin(47 * t + 5 * i), r_ / 62, .2 * math.sin(i))
        g = pas(.30, 1, f)
        if g > 0:
            N.ajouter(img, (self.gv * np.clip((g * 1.5 - _bords_()) * 3, 0, 1))[..., None] * col("E4F4FF"), .62, True)
        poser_thermo(img, self.th, 846, 800, 1.0, mix(.90, .03, f), .03 * math.sin(1.1 * t), 1, .25 * (1 - f))
        eclat(img, .80, .34)
        D_ombre(img, .34)
        return img


# ======================================================================= 4. SANG FROID ?
def teinte_sang(f):
    """Du bleu glacé (0) à l'orange chaud (1)."""
    C_ = ("5AC8FF", "B48AFF", "FF5A86", "FF4A22")
    q = min(max(f, 0), 1) * 3
    k = min(int(q), 2)
    return melange(C_[k], C_[k + 1], q - k)


class Scinque:
    """Lézard à langue bleue, de profil, tourné vers la droite : corps trapu à bandes brunes, tête en coin, pattes courtes. Repère : le sol, sous le milieu du corps.
    Le cœur et les vaisseaux se voient en transparence ; leur couleur suit la température (0 : froid, 1 : chaud)."""
    HAUT = [(0, .022), (.08, .052), (.18, .080), (.28, .108), (.38, .142), (.50, .166), (.62, .166), (.72, .152), (.82, .134)]
    BAS = [(.82, .050), (.72, .032), (.60, .022), (.46, .020), (.34, .030), (.24, .032), (.14, .022), (.06, .010), (0, .012)]

    def __init__(self, L=860, c0="E8B46A", c1="8A5428", bande="5E3620"):
        self.L, w, h = L, int(L * 1.14), int(L * .40)
        self.w, self.h = w, h
        X, Yy = lambda u: L * .05 + u * L, lambda v: h * .88 - v * L
        P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
        u = lambda fn, a, b=None, **o: _pi(w, h, fn, a, b, **o)

        def masque(fn):
            d = Dessin(w, h)
            fn(d)
            return d.alpha()

        def patte(d, x, s, e=1.0):
            d.courbe(P_([(x - .035, .085), (x + .035, .090), (x + .020 + .030 * s, .050), (x + .030 + .012 * s, .016), (x + .066 * e, .004), (x + .060 * e, -.008), (x - .012, -.008), (x - .020 + .024 * s, .040)]), True, .7).plein()
            for k in range(4):
                d.ligne(P_([(x + .030 + .010 * k, .002), (x + .052 + .012 * k, -.010)])).trait(L * .007)
        self.loin = u(lambda d: (patte(d, .735, 1), patte(d, .395, -1)), "9A6A3A", "5A3620", bord=("FFE0A8", .35, 2))
        corps = lambda d: d.courbe(P_(self.HAUT + self.BAS), True, .9).plein()
        m = masque(corps)
        t = u(corps, c0, c1, bord=("FFF0C8", .75, 3), ombre=(0, 9, 14, .5), relief=.34)
        r = np.random.default_rng(3)

        def bandes(d):
            for k in range(10):
                a = .040 + .078 * k
                e = .009 + .0065 * math.sin(math.pi * k / 9)
                d.courbe(P_([(a - e, .20), (a + e, .20), (a + e * .9 + .006, .10), (a + e * .5 + .010, .045), (a - e * .3 + .006, .045), (a - e * 1.1 + .004, .10)]), True, .6).plein()
        t = Q.sur(t, decoupe(masque(bandes) * m, bande, melange(bande, "1A0C08", .5), bord=None, ombre=None, relief=.2, opaque=.88))

        def ecailles(d):
            for j in range(13):
                for i in range(54):
                    a, b = .02 + .0155 * i + (.0078 if j % 2 else 0), .030 + .0115 * j
                    d.c.new_sub_path()
                    d.c.arc(X(a), Yy(b), L * .0078, math.pi * .55, math.pi * 1.45)
            d.trait(1.7)
        t = Q.sur(t, decoupe(masque(ecailles) * m, "FFF0C0", **{**SEC, "opaque": .30}))
        t = Q.sur(t, decoupe(masque(lambda d: d.courbe(P_([(.20, .030), (.34, .036), (.46, .034), (.60, .036), (.72, .046), (.80, .060), (.82, .050), (.72, .030), (.60, .020), (.46, .018), (.34, .028), (.20, .026)]), True, .9).plein()) * m, "FFF0CC", "E8C890", bord=None, ombre=None, relief=.1, opaque=.85))
        self.corps = Q.sur(t, u(lambda d: (patte(d, .700, 1), patte(d, .355, -1)), c0, melange(c1, "3A1E10", .3), bord=("FFF0C8", .75, 3), ombre=(0, 5, 8, .5), relief=.34))
        # tête
        tete = lambda d: d.courbe(P_([(.745, .070), (.755, .140), (.80, .152), (.86, .149), (.915, .128), (.968, .092), (.988, .068), (.972, .050), (.92, .042), (.85, .036), (.785, .040)]), True, .85).plein()
        mt = masque(tete)
        g = u(tete, melange(c0, "FFFFFF", .10), c1, bord=("FFF0C8", .8, 3), ombre=(0, 7, 11, .45), relief=.34)
        g = Q.sur(g, decoupe(masque(lambda d: d.courbe(P_([(.765, .112), (.83, .118), (.895, .112), (.895, .100), (.83, .098), (.765, .088)]), True, .8).plein()) * mt, bande, bord=None, ombre=None, relief=0, opaque=.80))
        g = Q.sur(g, decoupe(masque(lambda d: [d.ligne(P_([(.86 + .026 * k, .150 - .012 * k), (.868 + .026 * k, .124 - .010 * k)])).trait(2) for k in range(4)] + [d.courbe(P_([(.80, .150), (.84, .132), (.90, .124), (.95, .100)])).trait(2)]) * mt, "6A4020", **{**SEC, "opaque": .6}))
        g = Q.sur(g, decoupe(masque(lambda d: d.courbe(P_([(.984, .062), (.93, .064), (.885, .070), (.862, .078)])).trait(L * .0052)), "3A1E12", **SEC))
        g = Q.sur(g, decoupe(masque(lambda d: (d.rond(X(.795), Yy(.092), L * .0095, L * .013).plein(), d.rond(X(.966), Yy(.084), L * .0034).plein())), "3A1E12", **SEC))
        oe = Q.sur(u(lambda d: d.rond(X(.900), Yy(.108), L * .0130).plein(), "FFB84A", "D87A1E", bord=("FFF6D8", .9, 2), ombre=None), u(lambda d: d.rond(X(.902), Yy(.108), L * .0066).plein(), "140C08", **SEC))
        oe = Q.sur(oe, u(lambda d: d.rond(X(.905), Yy(.112), L * .0024).plein(), "FFFFFF", **SEC))
        self.tete, self.oeil = g, oe
        self.pau = u(lambda d: (d.rond(X(.900), Yy(.108), L * .0140).plein()), melange(c0, c1, .35), bord=None, ombre=None)
        self.langue = [u(lambda d: d.courbe(P_([(.968, .060), (.968 + .07 * q, .056 - .004 * q), (.968 + .10 * q, .040), (.968 + .09 * q, .030), (.968 + .055 * q, .044), (.968, .052)]), True, .8).plein(), "4A9AFF", "1E4EC8", bord=("CFE6FF", .7, 2), ombre=None) for q in (.35, .7, 1.0)]
        self.pivot = (X(.79) / w, Yy(.085) / h)
        # vaisseaux
        C0 = np.array([.700, .090])
        ch = [[C0, (.690, .122), (.640, .130), (.52, .128), (.40, .108), (.28, .078), (.16, .052), (.06, .032)], [C0, (.735, .112), (.78, .112), (.84, .112), (.90, .090), (.945, .078)],
              [C0, (.660, .066), (.58, .054), (.46, .050), (.36, .056), (.28, .054)], [C0, (.715, .060), (.712, .030), (.745, .006)], [(.40, .108), (.372, .070), (.366, .030), (.400, .006)]]
        r = np.random.default_rng(6)
        for k in range(16):
            a = .30 + .024 * k
            ch.append([(a, np.interp(a, (.28, .40, .52, .64), (.078, .108, .128, .130))), (a + .008, .092 + r.uniform(-.01, .01)), (a + r.uniform(-.008, .012), np.interp(a, (.28, .36, .46, .66), (.054, .056, .050, .066)))])
        self.ch = [np.array(Dessin_courbe([tuple(p) for p in c])) for c in ch[:5]]
        v = Dessin(w, h)
        for k, c in enumerate(ch):
            v.courbe(P_(c)).trait(L * (.0095 if k < 3 else .0065 if k < 5 else .0036))
        self.va = np.clip(v.alpha() * np.maximum(m, mt) + 0, 0, 1)
        q = Dessin(w, h)
        q.courbe(P_([(.700, .066), (.722, .086), (.720, .106), (.706, .108), (.700, .100), (.692, .108), (.678, .104), (.678, .084)]), True, .9).plein()
        self.co = q.alpha()
        bl = np.ones((h, w, 3), np.float32)
        gl = np.clip(flou(self.va, L * .010) * 1.0 + self.va * .85, 0, 1)
        self.tv = vers8(bl, gl)
        self.ts = vers8(bl * np.float32(col("1C0612")), np.clip(flou(self.va, L * .005) * 1.5, 0, .62))
        self.tc = vers8(bl, np.clip(flou(self.co, L * .012) * .9 + self.co, 0, 1))
        self.cc = (X(.700) / w, Yy(.088) / h)
        self.X, self.Y = X, Yy

    def poser(self, img, x, y, t, sang=0.0, montre=1.0, ech=1.0, rot=0.0, teinte=(1, 1, 1), leve=0.0, langue=0.0, sx=1):
        """(x, y) : sol sous le milieu du corps. montre : vaisseaux visibles ; leve : tête relevée (radians) ; langue : 0 à 1."""
        ax, ay = self.X(.5) / self.w, .88
        C, S = math.cos(rot) * ech, math.sin(rot) * ech

        def en(px, py):
            dx, dy = (px - ax) * self.w * sx, (py - ay) * self.h
            return x + C * dx - S * dy, y + S * dx + C * dy
        kw = dict(ech=ech, rot=rot, op=1, teinte=teinte, ax=ax, ay=ay, sx=sx)
        poser_libre(img, self.loin, x, y, **kw)
        poser_libre(img, self.corps, x, y, **kw)
        px, py = self.pivot
        X, Y_ = en(px, py)
        rt = rot - sx * (leve + .025 * math.sin(1.1 * t))
        kt = dict(ech=ech, rot=rt, op=1, teinte=teinte, ax=px, ay=py, sx=sx)
        if langue > .05:
            poser_libre(img, self.langue[min(int(langue * 3), 2)], X, Y_, **kt)
        poser_libre(img, self.tete, X, Y_, **kt)
        cl = ((t * .31) % 1) > .95
        poser_libre(img, self.pau if cl else self.oeil, X, Y_, **kt)
        if montre > .01:
            c = np.clip(np.array(col(teinte_sang(sang))), 0, 1)
            b = (t * (1.1 + 1.1 * sang)) % 1                                                         # le cœur bat plus vite quand il fait chaud
            p = math.exp(-((b - .10) / .07) ** 2) + .6 * math.exp(-((b - .32) / .08) ** 2)
            poser_libre(img, self.ts, x, y, ech=ech, rot=rot, op=montre, ax=ax, ay=ay, sx=sx)
            halo(img, *en(*self.cc), 210 * ech, teinte_sang(sang), .34 * montre * (1 + .6 * p))
            poser_libre(img, self.tv, x, y, ech=ech, rot=rot, op=(.62 + .20 * p) * montre, mode=2, teinte=tuple(c), ax=ax, ay=ay, sx=sx)
            X, Y_ = en(*self.cc)
            poser_libre(img, self.tc, X, Y_, ech * (1 + .14 * p), rot, montre, 2, tuple(np.clip(c * 1.15, 0, 1)), self.cc[0], self.cc[1], sx)
            L = []
            for i, ch in enumerate(self.ch):                                                         # le sang circule : petites perles de lumière
                n = (15, 7, 10, 4, 4)[i]
                for k in range(n):
                    u = (k / n + t * (.16 + .16 * sang)) % 1
                    q = ch[min(int(u * (len(ch) - 1)), len(ch) - 1)]
                    X, Y_ = en(self.X(q[0]) / self.w, self.Y(q[1]) / self.h)
                    L.append([X, Y_, 3.4 * ech * self.L / 860, *(.5 + .5 * c), .9 * montre * math.sin(math.pi * u) ** .5])
            N.semer(img, np.float32(L), 1)
        return en


def Dessin_courbe(pts, n=120):
    """Points régulièrement espacés le long d'une ligne brisée lissée (Catmull-Rom)."""
    P_ = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1:i + 3]
        for u in np.linspace(0, 1, 24, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    out = np.array(out + [P_[-1]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(out, axis=0).T))])
    return np.column_stack([np.interp(np.linspace(0, s[-1], n), s, out[:, k]) for k in (0, 1)])


class Outback:
    """Désert rouge : ciel qui va de l'aube froide au plein soleil, buttes, acacias, touffes ; la lumière suit « chaud » (0 à 1)."""

    def __init__(self, graine=1, horizon=1010):
        self.yh = horizon
        k = horizon / H
        self.c0 = fond([(0, "0A1438"), (k * .45, "2A3E86"), (k * .78, "7E74B4"), (k * .95, "F0A48A"), (k, "FFC890"), (1, "FFC890")])
        self.c1 = fond([(0, "0F5AB0"), (k * .40, "3E9ADC"), (k * .70, "A8D4E0"), (k * .88, "FFDFA0"), (k, "FFC470"), (1, "FFC470")])
        self.et = Etoiles(420, 7, 0, 760)
        bd = lambda *a, **o: bande(*a, **o)
        self.bu = self._butte(820, 250, 3)
        self.lo = [bd(1900, 60, 500, horizon + 6, 6.5, 10, 3, 2.0, "colline", "B4644A", "7A3A34", bord=("FFD8A8", .6, 3)),
                   bd(1900, 330, 560, horizon + 60, 4.4, 20, 7, 1.8, "colline", "C8683A", "7E3426", bord=("FFDCA0", .7, 4),
                      plantes=lambda d, yc: [V.arbre(d, x, yc[int(x)], h, g, "acacia") for x, h, g in ((240, 210, 3), (610, 150, 8), (1290, 240, 5), (1680, 180, 11))])]
        self.to = K.Touffes(13, 1180, (2.2, 4.0), 5, "E8C06A", "8A5A26", (40, 130), (.7, 1.2), bord=("FFF2C0", .6, 2.5), etage=120)
        self.tv = K.Touffes(7, 1900, (1.0, 1.35), 9, "D8A850", "6A3E1C", (70, 210), (.9, 1.5), bord=("FFEBB0", .6, 3), etage=90)
        self.nu = [Calque(D.banc_nuages(560, 84, "FFFFFF", "F4C8B8", 4), 250, 660, 8), Calque(D.banc_nuages(420, 64, "FFF6EC", "F0C0B0", 9), 880, 780, 9)]

    @staticmethod
    def _butte(w, h, graine):
        """Grande butte rocheuse aux flancs raides, strates."""
        r = np.random.default_rng(graine)
        P_ = [(0, h), (40, h * .62), (74, h * .26), (150, h * .12), (300, h * .05), (470, h * .03), (620, h * .10), (720, h * .22), (764, h * .56), (w, h)]
        t = _pi(w, h + 20, lambda d: d.courbe(P_, True, .45).plein(), "D86A42", "8A3A34", bord=("FFD0A0", .8, 4), ombre=None, relief=.25)
        d = Dessin(w, h + 20)
        d.courbe(P_, True, .45).plein()
        m = d.alpha()
        d = Dessin(w, h + 20)
        for k in range(26):
            x = 60 + 28 * k + r.uniform(-9, 9)
            d.courbe([(x, h * .05), (x + r.uniform(-9, 9), h * .4), (x + r.uniform(-16, 16), h)]).trait(r.uniform(2, 6))
        return Q.sur(t, decoupe(d.alpha() * m, "7A2E2A", **{**SEC, "opaque": .38}))

    def teinte(self, c):
        return tuple(mix(a, b, c) for a, b in zip((.50, .62, .98), (1.06, 1.0, .92)))

    def fond(self, t, c, cam, sx, sy, soleil):
        """c : chaleur de la lumière ; (sx, sy) : soleil."""
        img = mix(self.c0, self.c1, c).astype(np.float32).copy()
        self.et.poser(img, cam, t, .9 * (1 - c) ** 2)
        te = self.teinte(c)
        halo(img, sx, sy, 760, "FFC070", .30 + .45 * c)
        halo(img, sx, sy, 300, "FFE8B8", .35 + .35 * c)
        poser_libre(img, soleil, sx, sy, 1, .10 * t)
        for q in self.nu:
            q.poser(img, cam, dx=10 * t % 60, teinte=te)
        X, Y_, k = cam.point(640, self.yh + 12, 8)
        poser_libre(img, self.bu, X, Y_, k, 0, 1, teinte=te, ay=250 / 270)
        for q in self.lo:
            q.poser(img, cam, teinte=te)
        brume(img, self.yh - 90, self.yh + 130, melange("9AA8E0", "FFE0B0", c), .34, t, graine=5)
        self.to.poser(img, cam, t, 1, te)
        return img, te


def rocher_plat(w=1180, h=620, graine=4):
    """Grande dalle de grès en facettes."""
    P_ = [(20, 130), (120, 52), (300, 30), (520, 20), (760, 26), (960, 44), (1090, 92), (1160, 190), (1172, h), (8, h)]
    P_ = [(x * w / 1180 + 80, y + 40) for x, y in P_]                                               # marge : sinon l'ombre est coupée net
    w, h = w + 160, h + 40
    t, m = glace_facettes(w, h, P_, "F0A868", "5E2A24", graine, 96, contraste=.34, bord=("FFE8C0", .9, 5), ombre=(0, -6, 20, .5))
    return t


class Rocher(Q.Question):
    """L'aube dans le désert. Un lézard immobile sur sa dalle ; on voit son cœur et son sang, bleus comme la glace : c'est l'idée reçue, mise en image."""
    debut, transition = "i4_affirmation:debut+0.42", ("traversee", .62, dict(cx=540, cy=1120, flash=.10))
    cadre = 1120
    n, bloc, verdict, taille = 4, "i4", "FAUX", 82
    lignes = ("Les animaux à *sang froid*", "ont le *sang froid*.")
    voile = ("060D2C", .38)

    def monter(self):
        self.o, self.li, self.ro = Outback(), Scinque(880), rocher_plat()
        self.so = D.soleil(84, "FFF3C4", "FFB23E")
        r = np.random.default_rng(4)
        self.fl = [(float(r.uniform(0, W)), float(r.uniform(900, 1900)), float(r.uniform(4, 9)), float(r.uniform(0, TAU))) for _ in range(40)]
        self.fe = ZeroAbsolu._flocons()

    def decor(self, t):
        u = self.u(t)
        cam = Camera(x=-20 + 40 * u, z=.16 * u)
        img, te = self.o.fond(t, .06 + .10 * u, cam, 742, 1010 - 26 * u, self.so)
        x, y, k = cam.point(505, 1352, 1.6)
        poser_libre(img, self.ro, x + 26, y - 80 * k, k, 0, 1, teinte=te, ay=0)
        g = self.jeu
        ch = pas(g.ti, g.ti + .5, t)
        lv = .10 * cloche(t, g.tq, g.tq + .4, g.tv + .4, g.tv + 1.2) + .05 * math.sin(.8 * t)
        lg = cloche(t, g.tq + 1.0, g.tq + 1.12, g.tq + 1.3, g.tq + 1.45) + cloche(t, g.tq + 1.5, g.tq + 1.6, g.tq + 1.75, g.tq + 1.9)
        en = self.li.poser(img, x, y, t, .0 + .10 * ch, 1, k, 0, tuple(mix(v, 1, .45) for v in te), lv, lg)
        for i, (fx, fy, e, p) in enumerate(self.fl[:16]):                                            # petits flocons qui tournent autour de son sang « glacé »
            q = (i / 16 + .03 * t) % 1
            X, Y_ = en(.20 + .62 * q, .52 + .30 * math.sin(2.2 * t + p))
            poser_libre(img, self.fe[i % 3], X, Y_ - 20, .30 + .10 * math.sin(p), 1.2 * t + p, .85 * math.sin(math.pi * q) * (1 - ch))
        self.o.tv.poser(img, Camera(x=cam.x), t, 1, tuple(.8 * v for v in te))
        K.trainee(img, lambda q: (W * .5, 1500), t, 0) if False else None
        eclat(img, .78, .36)
        D_ombre(img, .30)
        return img


class Milieu(Q.Reponse):
    """Le soleil monte, un nuage passe, le soleil revient : le thermomètre du sol et celui du lézard font le même chemin, son sang passe du bleu à l'orange."""
    debut, transition, verdict = "i4_p1:debut-0.14", ("lumiere", .5, dict(cx=462, cy=880, c="FFD8A0")), "FAUX"
    titres = (("i4_p1:leur#1-0.1", "i4_p1:leur#2-0.12", ["Pas forcément *froid*"], {}), ("i4_p1:leur#2-0.05", None, ["Sa température *suit*", "celle du *milieu*"], dict(taille=78)))
    voile = ("1A1236", .36)

    def monter(self):
        v = self.v
        self.o, self.li, self.ro = Outback(), Scinque(1040), rocher_plat(1300, 660, 9)
        self.so = D.soleil(96, "FFF3C4", "FFB23E")
        self.th = thermometre(430, 70, "E8402E")
        self.nu = D.banc_nuages(760, 150, "F4F0FA", "9A94BC", 6)
        a, b, c = self.t0, v("i4_p1:leur#2"), v("i4_p1:milieu")
        self.k = [(a, .10), (b - .35, .92), (b + .25, .92), (b + 1.05, .34), (b + 1.25, .34), (self.t1 - .10, .95), (self.t1 + 2, .95)]
        self.nt = (b + .05, b + 1.45)                                                                # le nuage passe devant le soleil

    def niveau(self, t):
        x = [q[0] for q in self.k]
        i = int(np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2))
        (a, p), (b, q) = self.k[i], self.k[i + 1]
        return mix(p, q, doux(sat((t - a) / (b - a))))

    def decor(self, t):
        u = self.u(t)
        m, l = self.niveau(t), self.niveau(t - .16)                                                  # le lézard suit, avec un tout petit retard
        cam = Camera(x=14 * math.sin(.5 * t), z=.10 * u)
        sy = mix(930, 700, pas(self.t0 - .2, self.t0 + 2.2, t))
        img, te = self.o.fond(t, .10 + .86 * m, cam, 790, sy, self.so)
        q = (t - self.nt[0]) / (self.nt[1] - self.nt[0])
        if -.6 < q < 1.6:
            poser_libre(img, self.nu, 790 - 620 * (q - .5), sy + 10, 1.0, 0, 1)
        K.lueurs(img, [(790, sy, 900, "FFD890", .30 * m)])
        x, y, k = cam.point(520, 1380, 1.6)
        poser_libre(img, self.ro, x, y - 82 * k, k, 0, 1, teinte=te, ay=0)
        self.li.poser(img, x, y, t, l, 1, .92 * k, 0, tuple(mix(v, 1, .4) for v in te), .10 * l + .03 * math.sin(.9 * t), 0)
        for T_, X, n, c in ((self.th, 250, m, "FFB45A"), (self.th, 560, l, "FF8A5A")):
            poser_thermo(img, T_, X, 870, .92, .06 + .90 * n, .02 * math.sin(1.3 * t + X), 1, .30 * n, c)
        self.o.tv.poser(img, Camera(x=cam.x), t, 1, tuple(.9 * v for v in te))
        D_ombre(img, .24)
        eclat(img, .80, .34)
        return img

    def textes(self, img, t):
        s = pas(self.t0 + .25, self.t0 + .6, t) * (1 - pas(self.t1 - .3, self.t1 - .05, t))
        for X, m in ((250, "Dehors"), (560, "Lézard")):
            Y.assombrir(img, X - 70, 1080, X + 70, 1092, .34 * s, ("1A1236"), 110)
            Y.ecrire(img, m, X, 1106, "titre", 46, "FFF6DC", s, 0, .9, align=0)


def crocodile(L=900, c0="8AA860", c1="38502E"):
    """Crocodile allongé, de profil, tourné vers la gauche, l'œil mi-clos ; mâchoire du bas à part."""
    w, h = int(L * 1.08), int(L * .36)
    X, Yy = lambda u: L * .04 + u * L, lambda v: h * .90 - v * L
    P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
    u = lambda fn, a, b=None, **o: _pi(w, h, fn, a, b, **o)
    dos = [(.0, .068), (.05, .088), (.10, .080), (.17, .092), (.225, .136), (.265, .142), (.30, .118), (.38, .150), (.50, .168), (.62, .150), (.74, .105), (.86, .070), (.96, .050), (1.0, .020)]
    bas = [(.96, .010), (.84, .004), (.70, .004), (.58, .0), (.44, -.002), (.32, .012), (.25, .030), (.14, .050), (.05, .056)]

    def cretes(d):
        q = np.array(dos[7:])
        for k in range(30):
            a = .33 + .62 * k / 29
            v = np.interp(a, q[:, 0], q[:, 1])
            e = .030 * (1 - .45 * k / 29)
            d.ligne(P_([(a - .012, v - .012), (a + .004, v + e), (a + .016, v - .012)]), True).plein()
    m = lambda d: [d.courbe(P_([(.02, .050), (.10, .036), (.20, .020), (.27, .016), (.30, .034), (.22, .046), (.12, .054), (.04, .060)]), True, .7).plein()]
    t = u(m, melange(c0, "FFFFFF", .15), c1, ombre=(0, 6, 9, .45), relief=.3)
    t = Q.sur(t, u(lambda d: [d.ligne(P_([(a, .056 - .02 * a), (a + .007, .074 - .02 * a), (a + .014, .056 - .02 * a)]), True).plein() for a in np.linspace(.03, .20, 10)], "FFFDF0", "E8DCC0", bord=None, ombre=None))
    t = Q.sur(t, u(cretes, melange(c0, c1, .55), c1, bord=("F0FFC8", .5, 2), ombre=None))
    d = Dessin(w, h)
    d.courbe(P_(dos + bas), True, .7).plein()
    ma = d.alpha()
    t = Q.sur(t, decoupe(ma, c0, c1, bord=("F4FFD0", .75, 3), ombre=(0, 10, 16, .5), relief=.34))
    d = Dessin(w, h)
    for j in range(9):
        for i in range(40):
            d.ligne([(X(.30 + .0165 * i + (.008 if j % 2 else 0)), Yy(.022 + .016 * j)), (X(.311 + .0165 * i + (.008 if j % 2 else 0)), Yy(.022 + .016 * j))]).trait(L * .0058)
    t = Q.sur(t, decoupe(d.alpha() * ma, "22341C", **{**SEC, "opaque": .34}))
    t = Q.sur(t, decoupe(_al(w, h, lambda d: d.courbe(P_([(.30, .020), (.44, .016), (.60, .016), (.80, .018), (.92, .020), (.84, .0), (.60, -.01), (.40, -.01)]), True, .8).plein()) * ma, "F4F0C0", "C8C888", bord=None, ombre=None, relief=.1, opaque=.8))

    def patte(d, x, s):
        d.courbe(P_([(x - .030 * s, .080), (x + .026 * s, .094), (x + .062 * s, .066), (x + .050 * s, .030), (x + .020 * s, .020), (x - .030, .012), (x - .078, .010), (x - .090, -.004), (x - .060, -.014), (x + .010, -.014), (x + .030, .002),
                     (x + .006, .030), (x - .024 * s, .050)]), True, .8).plein()
        for k in range(4):
            d.ligne(P_([(x - .058 - .010 * k, .004 - .003 * k), (x - .080 - .010 * k, -.014 + .002 * k)])).trait(L * .0075)
    t = Q.sur(t, u(lambda d: (patte(d, .400, 1), patte(d, .700, 1.15)), melange(c0, "FFFFFF", .10), melange(c0, c1, .75), bord=("F4FFD0", .6, 3), ombre=(0, 5, 9, .55), relief=.34))
    t = Q.sur(t, u(lambda d: (d.courbe(P_([(.212, .112), (.228, .140), (.252, .148), (.276, .134), (.282, .112)]), True, .8).plein(), d.courbe(P_([(.006, .070), (.014, .094), (.036, .098), (.050, .082)]), True, .8).plein()), c0, melange(c0, c1, .5), bord=("F4FFD0", .7, 3), ombre=None))
    t = Q.sur(t, u(lambda d: (d.courbe(P_([(.226, .116), (.248, .124), (.270, .116)])).trait(L * .0066), d.rond(X(.022), Yy(.084), L * .0055).plein(), d.courbe(P_([(.02, .060), (.10, .060), (.18, .056), (.25, .060)])).trait(L * .004)), "1E2A14", **SEC))
    return t


def _al(w, h, fn):
    d = Dessin(int(w), int(h))
    fn(d)
    return d.alpha()


class Bain(Q.Reponse):
    """Au bord de l'eau, les reptiles prennent le soleil : crocodile, tortues, serpent, lézard. La lumière ondule, l'eau scintille."""
    debut, transition, verdict = "i4_p1:les-0.16", ("fondu", .36), "FAUX"
    titres = (("i4_p1:reptiles-0.1", None, ["Ils se chauffent", "au *soleil*"], dict(taille=84)),)
    voile = ("3A2410", .34)

    def monter(self):
        k = 980 / H
        self.ciel = fond([(0, "0F5AB0"), (k * .40, "3E9ADC"), (k * .72, "A8DCE8"), (k * .92, "FFE6AC"), (k, "FFCE7A"), (1, "FFCE7A")])
        self.cb = degrade([(0, "FFD88A"), (.25, "7CD4DC"), (1, "1E86B0")], 60)
        self.so = D.soleil(128, "FFF6D0", "FFB23E")
        self.lo = [bande(1800, 300, 300, 990, 6, 26, 4, 2.0, "colline", "8ABF8A", "3E7A5A", bord=("F4FFD0", .7, 4), plantes=lambda d, yc: [V.arbre(d, x, yc[int(x)], h, g, "acacia") for x, h, g in ((260, 250, 3), (520, 190, 8), (1230, 270, 5), (1560, 210, 11))])]
        self.cr = crocodile(880)
        self.to, self.to2 = K.Tortue(250), K.Tortue(170, 16, ("C8A05A", "6A4A26", "9AAA5A", "4E5E30"))
        self.se = B.Serpent(420, "C8783A", "5E2A1E")
        self.li = Scinque(430)
        self.ri = bande(1700, 60, 520, 1448, 1.5, 24, 5, 2.0, "colline", "E8C078", "8A5A30", bord=("FFF6D0", .8, 5), herbe=(260, (14, 44), 5))
        self.ro = [glace_facettes(600, 300, [(80, 130), (140, 70), (280, 54), (440, 74), (510, 136), (522, 300), (76, 300)], "E8C49A", "6A4434", 5, 30, contraste=.30, bord=("FFF2D0", .9, 4))[0]]
        self.tr = _pi(560, 130, lambda d: d.courbe([(20, 60), (60, 34), (300, 26), (500, 40), (540, 66), (500, 96), (280, 104), (60, 96)], True, .6).plein(), "B4804A", "5A3820", bord=("FFE8B8", .8, 4))
        self.tr = Q.sur(self.tr, _pi(560, 130, lambda d: [d.courbe([(50, y), (280, y - 6), (510, y + 3)]).trait(2.5) for y in (50, 64, 80)], "4A2C16", **{**SEC, "opaque": .5}))
        self.ro_ = K.Touffes(10, 1560, (1.5, 3.0), 4, "8AC06A", "2E6A3E", (90, 230), (.8, 1.3), roseaux=True, etage=60)
        self.av = K.Touffes(8, 1920, (1.0, 1.3), 12, "9ACB6A", "2A5A34", (90, 250), (1, 1.5), etage=60)
        self.pa = K.Papillons(7, 3)

    def decor(self, t):
        u = self.u(t)
        cam = Camera(x=-24 + 48 * u, z=.10 * u)
        img = self.ciel.copy()
        X, Y_ = 800, 790
        halo(img, X, Y_, 900, "FFD070", .60)
        poser_libre(img, self.so, X, Y_, 1 + .02 * math.sin(3 * t), .16 * t)
        for c in self.lo:
            c.poser(img, cam)
        N.eau(img, 1000, self.cb, 1.2 * t, X, reflet=1.3, agitation=.8, lumiere=(1, .88, .60), fond=(.03, .34, .46), echelle=1.05, largeur=230)
        # tortues sur un tronc
        x, y, k = cam.point(286, 1150, 3.2)
        _ecume(img, x, y + 26, 280 * k, t, .7)
        poser_libre(img, self.tr, x, y + 12 + 3 * math.sin(1.3 * t), k, .01 * math.sin(t))
        self.to.poser(img, x - 92 * k, y - 8 + 3 * math.sin(1.3 * t), t, .84 * k, 1, 0.0001)
        self.to2.poser(img, x + 112 * k, y - 4 + 3 * math.sin(1.3 * t), t, .90 * k, 1, 0.0001)
        # serpent et lézard sur un rocher, à droite
        x, y, k = cam.point(806, 1262, 2.4)
        poser_libre(img, self.ro[0], x, y, k, ay=118 / 300)
        self.se.poser(img, x - 20 * k, y - 22 * k, t, 1.02 * k, 0, 1, .18)
        self.ro_.poser(img, cam, t)
        self.ri.poser(img, cam)
        x, y, k = cam.point(506, 1490, 1.5)
        q = 1 + .010 * math.sin(2.0 * t)
        poser_libre(img, self.cr, x, y, k * q, 0, 1, ay=.90)
        self.av.poser(img, Camera(x=cam.x), t)
        self.pa.poser(img, t, 760, 1250)
        for i in range(5):
            a = 2.0 + .22 * i + .03 * math.sin(.5 * t + i)
            D.faisceau(img, X + 120 * math.cos(a), Y_ + 120 * math.sin(a), X + 1700 * math.cos(a), Y_ + 1700 * math.sin(a), 30, 210, "FFE8B0", .20, t, i)
        eclat(img, .80, .40)
        D_ombre(img, .20)
        return img


class TeteScinque:
    """Gros plan de la tête (1240 x 800) : crâne et mâchoire séparés, œil, langue bleue."""

    def __init__(self):
        w, h = 1240, 800
        self.w, self.h = w, h
        u = lambda fn, a, b=None, **o: _pi(w, h, fn, a, b, **o)
        haut = [(-40, 190), (180, 158), (360, 152), (520, 168), (700, 206), (860, 262), (985, 328), (1046, 388), (1060, 428)]
        bouche = [(1052, 448), (980, 462), (860, 470), (740, 480), (630, 500), (566, 520)]
        crane = haut + bouche + [(520, 590), (400, 660), (220, 690), (-40, 700)]
        mach = [(540, 500), (640, 488), (760, 470), (900, 458), (1020, 450), (1038, 478), (966, 540), (830, 588), (660, 622), (500, 634), (400, 620), (430, 540)]
        c0, c1, br = "EDBE78", "9A6232", "5E3620"
        m = _al(w, h, lambda d: d.courbe(crane, True, .7).plein())
        t = decoupe(m, c0, c1, bord=("FFF4D0", .85, 5), ombre=(0, 12, 20, .5), relief=.34)
        r = np.random.default_rng(2)
        t = Q.sur(t, decoupe(_al(w, h, lambda d: [d.courbe([(x, 120), (x + 74, 130), (x + 92, 330), (x + 60, 560), (x + 86, 720), (x - 6, 720), (x - 26, 540), (x + 6, 330)], True, .7).plein() for x in (-30, 128, 286)]) * m, br, "341C10", bord=None, ombre=None, relief=.2, opaque=.86))
        t = Q.sur(t, decoupe(_al(w, h, lambda d: d.courbe([(440, 330), (560, 318), (700, 330), (800, 346), (800, 392), (690, 402), (560, 404), (440, 420)], True, .8).plein()) * m, br, "341C10", bord=None, ombre=None, relief=.1, opaque=.72))

        def ecailles(d):
            for j in range(20):
                for i in range(34):
                    x, y = -20 + 36 * i + (18 if j % 2 else 0), 150 + 29 * j
                    if x < 640 or y > 400:
                        d.c.new_sub_path()
                        d.c.arc(x, y, 17, math.pi * .5, math.pi * 1.5)
            d.trait(2.6)
        t = Q.sur(t, decoupe(_al(w, h, ecailles) * m, "FFF2C8", **{**SEC, "opaque": .36}))
        plaques = lambda d: [d.ligne(P_, True).trait(3.4) for P_ in ([(640, 196), (760, 232), (742, 300), (640, 290)], [(760, 232), (868, 268), (862, 320), (742, 300)], [(868, 268), (962, 318), (946, 362), (862, 320)], [(962, 318), (1044, 392), (1000, 408), (946, 362)],
                                                                    [(862, 320), (946, 362), (936, 420), (850, 410)], [(946, 362), (1000, 408), (1000, 440), (936, 440)], [(850, 410), (936, 420), (936, 456), (850, 462)])]
        t = Q.sur(t, decoupe(_al(w, h, plaques) * m, "7A4A24", **{**SEC, "opaque": .55}))
        t = Q.sur(t, decoupe(_al(w, h, lambda d: d.courbe(bouche).trait(7)) * m, "2A140C", **SEC))
        t = Q.sur(t, u(lambda d: (d.rond(470, 470, 24, 36).plein(), d.rond(1000, 388, 9, 7).plein()), "2A140C", "4A2616", bord=("FFE0A8", .5, 3), ombre=None))
        self.crane = t
        g = u(lambda d: d.courbe(mach, True, .75).plein(), "FFEFC8", "C89A62", bord=("FFFFFF", .8, 4), ombre=(0, 12, 18, .5), relief=.3)
        mm = _al(w, h, lambda d: d.courbe(mach, True, .75).plein())
        self.mach = Q.sur(g, decoupe(_al(w, h, lambda d: [d.ligne([(x, 440), (x - 18, 640)]).trait(3) for x in range(520, 1030, 52)]) * mm, "A87A48", **{**SEC, "opaque": .5}))
        self.gorge = u(lambda d: d.courbe([(560, 500), (760, 466), (960, 452), (1040, 446), (1000, 520), (820, 560), (640, 560)], True, .7).plein(), "E8788A", "8A2E46", bord=None, ombre=None)
        R = 47
        o = u(lambda d: d.rond(762, 342, R + 9).plein(), "3A1E12", bord=None, ombre=None)
        o = Q.sur(o, u(lambda d: d.rond(762, 342, R).plein(), "FFC65A", "C8661A", bord=("FFF2C8", .9, 3), ombre=None, relief=.4))
        o = Q.sur(o, u(lambda d: [d.ligne([(762 + 24 * math.cos(a), 342 + 24 * math.sin(a)), (762 + 43 * math.cos(a), 342 + 43 * math.sin(a))]).trait(2.5) for a in np.linspace(0, TAU, 26)[:-1]], "8A3E12", **{**SEC, "opaque": .6}))
        o = Q.sur(o, u(lambda d: d.rond(764, 342, 23).plein(), "120A08", **SEC))
        self.oeil = Q.sur(o, u(lambda d: (d.rond(776, 328, 10).plein(), d.rond(752, 356, 4).plein()), "FFFFFF", **SEC))
        self.pau = Q.sur(u(lambda d: d.rond(762, 342, R + 10).plein(), c0, c1, bord=("FFF4D0", .6, 3), ombre=None), u(lambda d: d.courbe([(712, 346), (762, 362), (812, 346)]).trait(6), "3A1E12", **SEC))
        # langue : large, plate, légèrement fendue
        lw, lh = 620, 190
        L = lambda d: d.courbe([(0, 66), (160, 62), (340, 46), (500, 40), (580, 62), (560, 88), (586, 112), (504, 138), (340, 134), (160, 118), (0, 112)], True, .8).plein()
        lg = _pi(lw, lh, L, "5AB0FF", "1A3EC0", bord=("DDF0FF", .9, 5), ombre=(0, 12, 16, .5), relief=.4)
        lm = _al(lw, lh, L)
        self.langue = Q.sur(lg, decoupe(_al(lw, lh, lambda d: [d.courbe([(0, 89), (260, 88), (556, 88)]).trait(5)] + [d.rond(r.uniform(20, 540), r.uniform(56, 124), r.uniform(2, 4.5)).plein() for _ in range(130)]) * lm, "0E2A8A", **{**SEC, "opaque": .45}))

    def poser(self, img, x, y, t, ouvre, sort, ech=1.0, rot=0.0, teinte=(1, 1, 1)):
        """(x, y) : articulation de la mâchoire. ouvre : 0 à 1 ; sort : langue, 0 à 1."""
        ax, ay = 566 / self.w, 520 / self.h
        kw = dict(teinte=teinte, ax=ax, ay=ay)
        a = .22 * ouvre
        r1, r2 = rot - a * .55, rot + a * .75
        poser_libre(img, self.gorge, x, y, ech, rot + .2 * a, 1, **kw)
        if ouvre > .05:                                                                              # la langue repose sur la mâchoire, le crâne cache sa racine
            C, S = math.cos(rot + .02), math.sin(rot + .02)
            px, py = (150 - 250 * (1 - sort)) * ech, -22 * ech
            X, Y_ = x + C * px - S * py, y + S * px + C * py
            poser_libre(img, self.langue, X, Y_, ech, rot + .03 + .07 * math.sin(6.5 * t) * sort, 1, teinte=teinte, ax=0, ay=.47)
        poser_libre(img, self.mach, x, y, ech, r2, 1, **kw)
        poser_libre(img, self.crane, x, y, ech, r1, 1, **kw)
        cl = ((t * .43 + .3) % 1) > .94
        poser_libre(img, self.pau if cl else self.oeil, x, y, ech, r1, 1, **kw)


class LangueBleue(Q.Reponse):
    """Gros plan : le lézard tire sa langue bleue. Sous lui, une échelle de température ; le curseur va et vient entre 30 et 37 °C."""
    debut, transition, verdict = "i4_p2:debut-0.20", ("traversee", .42, dict(cx=700, cy=1120)), "FAUX"
    titres = (("i4_p2:lézard-0.1", None, ["Le lézard à", "*langue bleue*"], dict(taille=84)),)
    voile = ("2A1420", .36)
    X0, X1, T0, T1, YE = 150, 870, 25, 42, 1134

    def monter(self):
        v = self.v
        self.tl, self.to = v("i4_p2:langue"), v("i4_p2:osciller")
        self.t30, self.t37 = v("i4_p2:30"), v("i4_p2:37")
        self.te = TeteScinque()
        o = Outback()
        im, _ = o.fond(3.0, .95, Camera(), 884, 250, D.soleil(112))
        self.bg = cv2.GaussianBlur(im, (0, 0), 15)
        r = np.random.default_rng(3)
        self.bk = [(float(r.uniform(0, W)), float(r.uniform(200, 1500)), float(r.uniform(50, 150)), ("FFE0A0", "FFC47A", "FFF2D0", "FFAA7A")[int(r.integers(4))], float(r.uniform(.10, .30))) for _ in range(24)]
        # réglette
        L = self.X1 - self.X0
        w, h = L + 120, 230
        X = lambda q: 60 + L * (q - self.T0) / (self.T1 - self.T0)
        t = _pi(w, h, lambda d: d.courbe([(24, 34), (w - 24, 34), (w - 14, 112), (w - 24, 192), (24, 192), (14, 112)], True, .25).plein(), "FFF8E8", "E8D0A4", bord=("FFFFFF", .9, 4), ombre=(0, 12, 18, .6), relief=.2)
        for k in range(48):
            a, b = self.T0 + (self.T1 - self.T0) * k / 48, self.T0 + (self.T1 - self.T0) * (k + 1.06) / 48
            c = melange("6EC0E8", "FFD06A", (k / 48) / .30) if k / 48 < .30 else melange("FFD06A", "F0503A", (k / 48 - .30) / .70)
            t = Q.sur(t, _pi(w, h, lambda d: (d.c.rectangle(X(a), 62, X(b) - X(a), 30), d.plein()), c, **SEC))
        t = Q.sur(t, _pi(w, h, lambda d: [d.ligne([(X(q), 98), (X(q), 124 if q in (30, 37) else 112)]).trait(5 if q in (30, 37) else 2.5) for q in range(self.T0, self.T1 + 1)], "4A2A18", **SEC))
        self.re, self.rX = t, X
        c = _pi(90, 110, lambda d: d.ligne([(45, 96), (16, 44), (16, 16), (74, 16), (74, 44)], True).plein(), "FF7A3E", "C83A1E", bord=("FFF2D0", .9, 4), ombre=(0, 6, 9, .6), relief=.3)
        self.cu = Q.sur(c, _pi(90, 110, lambda d: d.rond(45, 34, 10).plein(), "FFF6DC", **SEC))
        self.av = K.Touffes(7, 1930, (1.0, 1.25), 12, "E8C06A", "8A5226", (90, 260), (1, 1.5), bord=("FFF2C0", .6, 3), etage=40)

    def degres(self, t):
        a, b = self.to, self.t30
        if t < a:
            return 33.5
        if t < b + .05:
            return mix(33.5, 30, doux(sat((t - a) / (b + .05 - a))))
        if t < self.t37 + .05:
            return mix(30, 37, doux(sat((t - b - .05) / (self.t37 - b))))
        w = t - self.t37 - .05
        return 33.5 + 3.5 * math.cos(4.4 * w)

    def decor(self, t):
        u = self.u(t)
        img = self.bg.copy()
        K.lueurs(img, [(x + 16 * math.sin(.4 * t + y), y, r, c, f) for x, y, r, c, f in self.bk])
        s = self.tl
        l = max(cloche(t, s - .08, s + .16, s + .95, s + 1.15), cloche(t, s + 1.75, s + 1.88, s + 2.05, s + 2.2) * .8, cloche(t, s + 2.9, s + 3.05, s + 3.3, s + 3.5) * .9)
        o = max(cloche(t, s - .30, s - .06, s + 1.05, s + 1.35), cloche(t, s + 1.62, s + 1.78, s + 2.15, s + 2.35) * .8, cloche(t, s + 2.76, s + 2.92, s + 3.4, s + 3.6) * .9)
        z = mix(.78, .83, u)
        self.te.poser(img, 384 + 10 * math.sin(.7 * t), 916 + 8 * math.sin(1.1 * t), t, o, l, z, .02 * math.sin(.9 * t) - .03)
        self.av.poser(img, Camera(), t, 1)
        g = pas(self.t0 + .25, self.t0 + .75, t)
        x, y = (self.X0 + self.X1) / 2, self.YE + 300 * (1 - sortie(g))
        q = pas(self.to - .1, self.to + .4, t)
        poser_libre(img, self.re, x, y, 1, 0, g)
        L = self.X1 - self.X0
        Xe = lambda d: self.X0 + L * (d - self.T0) / (self.T1 - self.T0)
        K.lueurs(img, [(Xe(33.5), y - 38, 190, "FFC060", .36 * q)])
        poser_libre(img, self.cu, Xe(self.degres(t)), y - 50, .98, .06 * math.sin(7 * t), g, ay=.88)
        eclat(img, .80, .36)
        D_ombre(img, .26)
        return img

    def textes(self, img, t):
        L = self.X1 - self.X0
        for d, a in ((30, self.t30), (37, self.t37)):
            x = self.X0 + L * (d - self.T0) / (self.T1 - self.T0)
            w = t - a + .08
            s = sat(w / .18) * (1 - pas(self.t1 - .3, self.t1 - .05, t))
            if s > 0:
                Y.ecrire(img, f"{d} °C", x, self.YE + 64, "titre", 62, "8A2A10", s, 0, 0, align=0, ech=.7 + .3 * ressort(w / .45, 2.2, 6))


# ======================================================================= FENÊTRE, SCORE, PROCHAIN ÉPISODE
Q.Vitrine.scenes = (Banc, Banquise, Ascenseur, Rocher)


class Ouverture(Q.Vitrine):
    """Une fenêtre, la nuit, il neige : quatre boules à neige, quatre idées reçues. Après le titre, on plonge dans la première."""
    debut, vers = None, 1

    def regler(self):
        self.tp = self.v("intro:fin") - .55                                                          # la plongée part à la fin du titre

    def avance(self, t):
        return sat((t - self.tp) / (self.t1 - self.tp + self.sortie_))

    def cam(self, t):
        cx, cy, s = super().cam(t)
        u = sat((t - self.t0) / max(self.tp - self.t0, .1))
        return cx, cy, s * (1 + .035 * u) if t < self.tp else s * 1.035

    def textes(self, img, t):
        super().textes(img, t)
        s = 1 - pas(self.tp - .05, self.tp + .30, t)
        if s <= 0:
            return
        Y.assombrir(img, -300, 250, 1400, 500, .58 * s, "060D22")
        v = self.v
        for txt, nom, T_, y, c, a in (("4 idées reçues", "titre", 116, 404, IVOIRE, 0.0), ("sur le froid", "titre_it", 116, 520, OR_CLAIR, 0.0)):
            Y.ecrire(img, txt, Y.GAUCHE - 2, y, nom, T_, c, s, 0, .9)
        Y.ecrire(img, "VRAI OU FAUX ?", Y.GAUCHE + 2, 290, "fin", 34, OR, s, 6.0)


class Vers2(Q.Vitrine):
    """On ressort de la première boule, on glisse vers la deuxième."""
    debut, transition = "i1_p2:fin+0.12", ("fondu", .42)
    depuis, vers, verdicts = 1, 2, ("FAUX", None, None, None)


class Vers3(Q.Vitrine):
    """De la deuxième boule à la troisième."""
    debut, transition = "i2_p2:fin+0.12", ("fondu", .42)
    depuis, vers, verdicts = 2, 3, ("FAUX", "VRAI", None, None)


class Vers4(Q.Vitrine):
    """De la troisième boule à la quatrième."""
    debut, transition = "i3_p2:fin+0.12", ("fondu", .42)
    depuis, vers, verdicts = 3, 4, ("FAUX", "VRAI", "VRAI", None)


class Score(Q.Vitrine):
    """Les quatre boules, leurs verdicts tombent l'un après l'autre : chacun compte ses points."""
    debut, transition = "i4_p2:fin+0.20", ("fondu", .50)
    verdicts = ("FAUX", "VRAI", "VRAI", "FAUX")
    numeros = False

    def textes(self, img, t):
        Q.sources(img, t, self.ta[0] + .1, self.t1 - .05, ("Univ. de l'Illinois · HyperPhysics · USGS · BBC Science Focus", "Live Science · Smithsonian · NBC News · IFAW · Texas Parks and Wildlife"), 508, 25)

    def regler(self):
        a = self.v("score:debut") - .25
        self.ta = [a + .24 * k for k in range(4)]
        self.carton("score:ton-0.15", self.t1 - .05, ["Ton *score* ?"], taille=112, y=400, voile=.56, c_voile="060D22")

    def cam(self, t):
        u = sat((t - self.t0) / (self.t1 - self.t0))
        return 540, 960 - 8 * u, 1.10 - .06 * sortie(u)


def dinosaure(h=900, c0="2A3A4A", c1="0E1620"):
    """Silhouette de grand dinosaure à long cou, de profil, tourné vers la gauche (cou à part, pour qu'il bouge)."""
    w = int(h * 1.35)
    X, Yy = lambda u: u * h, lambda v: h * .97 - v * h
    P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
    b = ("BFD8C8", .35, 3)

    def corps(d):
        d.courbe(P_([(.36, .42), (.50, .50), (.68, .52), (.84, .44), (.98, .30), (1.14, .22), (1.33, .20), (1.16, .17), (1.00, .20), (.88, .24), (.84, .02), (.74, .02), (.74, .22), (.60, .22), (.56, .02), (.46, .02), (.45, .22), (.38, .28)]), True, .75).plein()
        d.courbe(P_([(.70, .30), (.70, .03), (.62, .03), (.60, .30)]), True, .5).plein()
    c = _pi(w, h, corps, c0, c1, bord=b, ombre=None, relief=.2)

    def cou(d):
        d.courbe(P_([(.46, .44), (.36, .58), (.28, .76), (.22, .88), (.14, .93), (.04, .91), (.02, .88), (.06, .865), (.14, .86), (.18, .80), (.20, .66), (.28, .46), (.38, .32), (.50, .34)]), True, .8).plein()
    k = _pi(w, h, cou, c0, c1, bord=b, ombre=None, relief=.2)
    d = Dessin(w, h)
    d.rond(X(.090), Yy(.905), h * .007).plein()
    return c, Q.sur(k, decoupe(d.alpha(), "FFE9A8", **SEC)), (X(.43) / w, Yy(.38) / h)


def humain(h=300, lance=True, graine=1, c0="5A3626", c1="1E100C", peau=("A86A48", "4A2418"), bord="FFB468"):
    """Ancêtre vêtu de fourrure, vu de dos, à contre-jour : cheveux longs, tunique à bord déchiré, lance ou bras levé."""
    w, k = int(h * .95), .92                                                                         # une marge au-dessus de la tête et de la lance
    X, Yy = lambda u: w / 2 + u * h * k, lambda v: h * .97 - v * h * k
    P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
    u = lambda fn, a, b=None, **o: _pi(w, h, fn, a, b, **{**dict(bord=(bord, .95, 3), ombre=(0, 5, 8, .5), relief=.3), **o})
    r = np.random.default_rng(graine)
    t = None
    if lance:
        t = u(lambda d: (d.ligne([(X(.262), Yy(-.01)), (X(.232), Yy(.95))]).trait(h * .016), d.ligne(P_([(.205, .93), (.230, 1.02), (.258, .93)]), True).plein()), "8A6238", "3A2412")
    jambes = lambda d: [d.courbe(P_([(s * .020, .40), (s * .105, .40), (s * .098, .24), (s * .070, .16), (s * .078, .05), (s * .088, .020), (s * .125, .002), (s * .050, -.004), (s * .036, .05), (s * .030, .16), (s * .024, .26)]), True, .7).plein() for s in (-1, 1)]
    q = u(jambes, *peau)
    t = q if t is None else Q.sur(t, q)
    if lance:
        bras = lambda d: (d.courbe(P_([(.118, .735), (.185, .665), (.215, .575), (.240, .600)])).trait(h * .046), d.courbe(P_([(-.118, .735), (-.165, .62), (-.150, .50), (-.140, .44)])).trait(h * .046))
    else:
        bras = lambda d: (d.courbe(P_([(.116, .735), (.215, .770), (.300, .850), (.330, .875)])).trait(h * .046), d.courbe(P_([(-.118, .735), (-.165, .62), (-.150, .50), (-.140, .44)])).trait(h * .046))
    t = Q.sur(t, u(bras, *peau))

    def tunique(d):
        P2 = [(-.128, .758), (-.05, .790), (.05, .790), (.128, .758), (.132, .62), (.112, .52), (.150, .36)]
        x = np.linspace(.150, -.150, 11)
        P2 += [(a, .30 + (.045 if i % 2 else -.02) + r.uniform(-.01, .01)) for i, a in enumerate(x)]
        P2 += [(-.150, .36), (-.112, .52), (-.132, .62)]
        d.ligne(P_(P2), True).plein()
    t = Q.sur(t, u(tunique, c0, c1))
    m = _al(w, h, tunique)
    t = Q.sur(t, decoupe(_al(w, h, lambda d: [d.courbe(P_([(a, b), (a + r.uniform(-.008, .008), b - .03), (a + r.uniform(-.014, .014), b - .055)])).trait(2.2) for a, b in zip(r.uniform(-.13, .13, 90), r.uniform(.36, .78, 90))]) * m, "E0A070", **{**SEC, "opaque": .35}))
    t = Q.sur(t, u(lambda d: d.courbe(P_([(-.118, .525), (0, .510), (.118, .525)])).trait(h * .018), "7A4A28", "2E180C", bord=None, ombre=None))

    def cheveux(d):
        d.courbe(P_([(-.072, .90), (-.060, .965), (0, .992), (.060, .965), (.072, .90), (.080, .82), (.066, .742), (.030, .712), (-.010, .722), (-.050, .706), (-.078, .752), (-.082, .82)]), True, .8).plein()
    t = Q.sur(t, u(cheveux, "3A2018", "120806"))
    return Q.sur(t, decoupe(_al(w, h, lambda d: [d.courbe(P_([(a, .97), (a * 1.25, .85), (a * 1.1 + .006, .735)])).trait(2) for a in np.linspace(-.055, .055, 9)]) * _al(w, h, cheveux), "B0683E", **{**SEC, "opaque": .5}))


class Prochain(Plan):
    """Annonce du prochain épisode. L'entrée d'une grotte, un feu, deux ancêtres… et dehors, dans la brume, l'ombre d'un dinosaure. Vrai ou faux ? Réponse la prochaine fois."""
    debut, transition = "prochain:debut-0.42", ("lumiere", .55, dict(cx=540, cy=900, c="FFC88A"))

    def preparer(self):
        self.ciel = fond([(0, "1E2A5A"), (.25, "5A4A8A"), (.42, "E8826A"), (.55, "FFC47A"), (1, "FFC47A")])
        bd = lambda *a, **o: bande(*a, **o)
        self.lo = [bd(1900, 300, 400, 1010, 8, 90, 4, 2.4, "montagne", "B8708A", "7A4A78", bord=("FFD8C0", .5, 3)),
                   bd(1900, 360, 560, 1090, 5, 30, 8, 2.0, "colline", "6A5A6E", "3A3450", bord=("FFD0A8", .5, 3), plantes=lambda d, yc: [V.palmier(d, x, yc[int(x)], h, g, .1) for x, h, g in ((330, 300, 3), (1290, 340, 5), (1600, 260, 9))]),
                   bd(1900, 200, 760, 1230, 2.8, 26, 11, 2.0, "colline", "3E3A4E", "1C1A2A", bord=("FFC898", .5, 3), herbe=(460, (16, 60), 5))]
        self.co, self.ne, self.pv = dinosaure(900, "5A5470", "2E2A44")
        self.h1, self.h2 = humain(400), humain(300, False, 4, "7A4A2E", "2A140E")
        # grotte : grand cadre de roche découpée
        w, h = 1400, 2100
        r = np.random.default_rng(5)
        d = Dessin(w, h)
        d.c.set_fill_rule(1)
        d.c.rectangle(0, 0, w, h)
        a = np.linspace(0, TAU, 46)[:-1]
        R = 1 + .09 * V.bruit1(45, 3, 5.0, 4)
        P_ = [(700 + 470 * q * math.cos(b), 960 + (720 if math.sin(b) < 0 else 560) * q * math.sin(b)) for b, q in zip(a, R)]
        d.ligne(P_, True).plein()
        g = d.alpha()
        t, _ = glace_facettes(w, h, [(0, 0), (w, 0), (w, h), (0, h)], "6A4436", "241418", 7, 250, contraste=.40, bord=None, ombre=None)
        t = (t.astype(np.float32) * g[..., None]).astype(np.uint8)
        e = np.clip(g - np.roll(np.roll(flou(g, 2), -7, 0), 0, 1), 0, 1) + np.clip(g - flou(g, 6), 0, 1) * 1.2
        t = Q.sur(t, decoupe(np.clip(e, 0, 1) * g, "FFB87A", **{**SEC, "opaque": .75}))
        d = Dessin(w, h)                                                                             # peintures : mains, bisons, traits
        for x, y, s in ((170, 700, 1), (232, 840, .8), (1220, 760, .9)):
            for k in range(5):
                b = -math.pi / 2 + (k - 2) * .34
                d.ligne([(x, y), (x + 52 * s * math.cos(b), y + 52 * s * math.sin(b))]).trait(13 * s)
            d.rond(x, y + 6, 25 * s).plein()
        for k in range(7):
            d.ligne([(1160 + 16 * k, 980), (1164 + 16 * k, 1030)]).trait(6)
        t = Q.sur(t, decoupe(d.alpha() * g, "D8603A", "A83A22", **{**SEC, "opaque": .55}))
        self.gr = t
        self.pa = [Q.pancarte("VRAI"), Q.pancarte("FAUX")]
        self.pi = _pi(60, 300, lambda d: d.ligne([(20, 10), (40, 8), (37, 290), (24, 290)], True).plein(), "8A5A34", "3A2012", bord=("FFC890", .7, 3))
        self.carton("prochain:debut-0.05", "prochain:nos-0.10", ["Prochain épisode"], taille=92, y=400, voile=.50, c_voile="120A1E")
        self.carton("prochain:nos", self.t1 + .5, ["Nos ancêtres", "ont croisé des", "*dinosaures* ?"], taille=92, y=372, voile=.52, c_voile="120A1E")
        self.tn = self.v("prochain:nos")

    def image(self, t):
        u = self.u(t)
        cam = Camera(x=-20 + 40 * u, z=.22 * doux(u))
        img = self.ciel.copy()
        halo(img, 700, 980, 700, "FFB060", .55)
        for c in self.lo[:1]:
            c.poser(img, cam)
        brume(img, 760, 1160, "FFC8A0", .42, t, graine=3)
        # le dinosaure sort de la brume quand la voix dit « ancêtres »
        x, y, k = cam.point(846 - 24 * (t - self.t0), 1150, 4.6)
        op = pas(self.tn - .2, self.tn + .8, t)                                                     # il sort de la brume : d'abord couleur du ciel, puis sombre
        te = tuple(mix(a, 1, op) for a in (2.3, 2.1, 1.75))
        b = 4 * math.sin(1.4 * t)
        h, w = self.co.shape[:2]
        px, py = self.pv
        e = .56 * k
        poser_libre(img, self.ne, x + (px - .5) * w * e, y + b + (py - .97) * h * e, e, .05 * math.sin(.9 * t) + .03, .55 + .45 * op, teinte=te, ax=px, ay=py)
        poser_libre(img, self.co, x, y + b, e, 0, .55 + .45 * op, teinte=te, ay=.97)
        brume(img, 940, 1260, "FFC8A0", .50, 1.3 * t, graine=8)
        for c in self.lo[1:]:
            c.poser(img, cam)
        x, y, k = cam.point(300, 1350, 1.7)
        fx, fy = x + 224 * k, y + 22 * k
        poser_libre(img, self.h1, x, y, k * (1 + .006 * math.sin(2 * t)), .012 * math.sin(1.3 * t), 1, ay=.97)
        poser_libre(img, self.h2, x + 420 * k, y + 10 * k, k * (1 + .006 * math.sin(2.3 * t + 1)), .014 * math.sin(1.1 * t + 2), 1, ay=.97, sx=-1)
        B.feu(img, fx, fy, 130 * k, 230 * k, t, 1.0, 3)
        K.envol(img, t, fx - 40, fx + 40, fy - 90, 760, 46, 3.2, "FFB060", 2.3, 46, .9, 4) if True else None
        c = .84 + .16 * math.sin(9 * t) * math.sin(5.3 * t + 1)
        x, y, k = cam.point(540, 960, .98)
        poser_libre(img, self.gr, x, y, k * .98, 0, 1, teinte=(1.02 * c + .1, .94 * c + .06, .90 * c + .06))
        halo(img, fx, fy - 60, 620, "FF9A4A", .34 * c)
        for i, (p, X) in enumerate(zip(self.pa, (232, 690))):                                        # les deux pancartes, plantées devant le feu
            w = t - self.tn - .50 - .16 * i
            if w > 0:
                y = 1478 + 560 * (1 - ressort(w / .7, 1.6, 5.5))
                r = .05 * math.sin(2.1 * t + 2 * i) * math.exp(-.5 * w) + (.05 if i else -.05)
                poser_libre(img, self.pi, X, y + 20, 1, r, 1, ay=.1)
                poser_libre(img, p, X, y, .44, r, 1)
        eclat(img, .80, .40)
        D_ombre(img, .26)
        return img


PLANS = [Ouverture, Banc, Niveau, Conduction, Vers2, Banquise, Gel, Glacon, Iceberg, Vers3, Ascenseur, ZeroAbsolu, Particules, Vers4, Rocher, Milieu, Bain, LangueBleue, Score, Prochain]


# ======================================================================= BANDE-SON : de vrais enregistrements, calés sur les gestes
_b, _lieu = E.bruit, E.lieu


def _retour(p):
    """On revient devant la fenêtre : grelots, l'étiquette du verdict claque, puis on file vers la boule suivante."""
    return [_b(p.t0 + .05, "grelots", -10), _b(p.ta[p.depuis - 1] + .05, "claves", -11, v=.9, pan=-.4 if p.depuis in (1, 3) else .4), _b(p.t1 - .42, "passage", -6, v=.95)]


def _volets(p):
    """Afficheur : des clacs serrés tant que ça tourne, un clac net à chaque signe qui s'arrête."""
    r = np.random.default_rng(4)
    a, L, t = p.vo.ar, [], p.t0 + .42
    while t < a[6] - .15:
        reste = sum(x > t for x in a[1:7]) / 6
        L.append(_b(t, "volet", -19 + 3.5 * reste + float(r.uniform(-1.5, 1.5)), v=float(r.uniform(.95, 1.35)), pan=float(r.uniform(-.5, .5))))
        t += .062 + .05 * (1 - reste) + float(r.uniform(0, .022))
    return L + [_b(x, "volet", -7, v=.80 + .02 * k, pan=-.5 + .12 * k) for k, x in enumerate(a)]


def _coeur(p, t0, t1, sang, db=-15):
    """Le cœur du lézard : deux coups sourds, plus rapides quand il se réchauffe (mêmes instants que l'image)."""
    L, avant = [], None
    for t in np.arange(t0, t1, 1 / 60):
        b = (t * (1.1 + 1.1 * sang(t))) % 1
        if avant is not None and ((avant < .10 <= b) or (avant < .32 <= b)):
            L.append(_b(t, "impact", db - (4 if b >= .3 else 0), v=1.5 if b < .3 else 1.75, d=.22, rel=.12, aigu=420, rev=0))
        avant = b
    return L


BANDE_SON = {
    "Ouverture": lambda p: [_b(.04, "grelots", -8), _lieu(p, "grelots_trot", -21, a=.35, b=2.6), _lieu(p, "vent_fort", -20, aigu=1200), _b(p.tp + .06, "passage", -9, v=.85)],
    "Banc": lambda p: [_lieu(p, "vent_fort", -15, aigu=2200)] + p.jeu.sons(),
    "Niveau": lambda p: [_lieu(p, "vent_fort", -18, aigu=1600), _b(p.t0 + .02, "corde_air", -12), _b(p.t0 + .34, "claves", -14, v=.8, pan=-.4), _b(p.t0 + .42, "claves", -14, v=.9, pan=.4),
                         _b(p.tm - .02, "ding", -13, d=1.0), _b(p.te, "neige_pas", -9, debut=1.0, d=.34, att=.02, rel=.15, pan=-.35), _b(p.te + .02, "bois", -17, d=.35, v=1.2, pan=.35)],
    "Conduction": lambda p: [_lieu(p, "feu", -12, a=p.t0 + .1, aigu=5200), _b(p.tv - .05, "passage", -10, v=.75, rev=.2), _lieu(p, "gel", -11, a=p.tv)],
    "Vers2": _retour,
    "Banquise": lambda p: [_lieu(p, "mer", -13, aigu=3800), _lieu(p, "mouettes", -19), _b(p.tf + .35, "glace_craque", -18, v=.62, rev=.25)] + p.jeu.sons(),
    "Gel": lambda p: [_lieu(p, "gel", -6), _lieu(p, "vent_fort", -23, aigu=1500), _b(p.tg, "glace_clac", -12), _b(p.t9 - .42, "glace_craque", -5, rev=.15), _b(p.t9 + .08, "ding", -14, d=.9)],
    "Glacon": lambda p: [_b(p.ti - .03, "glacon", -3, rev=.1), _b(p.ti - .01, "plouf", -11, v=1.45, d=1.0), _b(p.ti + .18, "bulles", -13, d=1.1, att=.1, rel=.5)],
    "Iceberg": lambda p: [_lieu(p, "mer", -13, b=p.t0 + 1.6, aigu=3000), _lieu(p, "eau_profonde", -7, a=p.t0 + .7), _lieu(p, "bulles", -20, a=p.t0 + 1.1), _b(p.t0 + .30, "grondement", -12, d=3.4, rel=1.6), _b(p.t0 + .55, "passage", -12, v=.6)],
    "Vers3": _retour,
    "Ascenseur": lambda p: [_b(p.t0 + .22, "grince", -12, v=.9), _lieu(p, "ascenseur", -6, a=p.t0 + .2, b=p.jeu.ti + .05, rel=.12), _lieu(p, "treuil", -14, a=p.t0 + .3, b=p.jeu.ti, rel=.1), _lieu(p, "mer", -17, a=p.t0 - .3, b=p.t0 + 1.7),
                            _lieu(p, "vent_fort", -12, a=p.t0 + 1.2, b=p.t0 + 4.4, aigu=3000), _b(p.jeu.ti + .26, "ding", -13)] + p.jeu.sons(),
    "ZeroAbsolu": lambda p: [_lieu(p, "gel", -17), _lieu(p, "neige_pas", -15, a=p.t0 + .05, b=p.t0 + 1.0, att=.1, rel=.2), _b(p.t0 + .06, "corde_air", -14), _b(p.t0 + .50, "claves", -12, v=.6)] + _volets(p)
    + [x for k, c in enumerate(p.coups) for x in (_b(c - .17, "corde_air", -10, v=1.3), _b(c - .01, "enclume", -5, v=1.0 + .05 * k, d=1.2, rev=.25, pan=-.15), _b(c, "glace_clac", -7, v=.9, pan=-.15))],
    "Particules": lambda p: [_b(t, "pop" if i % 3 else "claves", -18 - 5 * f + min((v - 800) / 300, 3), v=.85 + .5 * ((7 * i) % 10) / 10 - .25 * f, pan=1.4 * (x - .5)) for i, (t, x, v, f) in enumerate(p.bruits())] + [_lieu(p, "gel", -13, a=p.ta + .8)],
    "Vers4": _retour,
    "Rocher": lambda p: [_lieu(p, "grillons", -19), _lieu(p, "vent_fort", -21, aigu=1500)] + _coeur(p, p.t0 + .2, p.jeu.tv, lambda t: 0.0) + p.jeu.sons(),
    "Milieu": lambda p: [_lieu(p, "cigales", -17, a=p.t0 + .2), _b(p.nt[0] + .05, "vent_fort", -12, d=1.5, att=.4, rel=.7, va=(.6, -.6), aigu=2600)] + _coeur(p, p.t0 + .1, p.t1 - .1, lambda t: p.niveau(t - .16), -14),
    "Bain": lambda p: [_lieu(p, "clapotis", -8), _lieu(p, "grenouilles", -10), _lieu(p, "oiseaux", -16)],
    "LangueBleue": lambda p: [_lieu(p, "cigales", -13), _b(p.tl - .10, "corde_air", -7, v=1.45, pan=.3), _b(p.tl + .02, "goutte", -13, d=.4, v=1.1, pan=.3), _b(p.tl + 1.72, "corde_air", -12, v=1.6, pan=.3),
                              _b(p.t30, "claves", -12, v=.95, pan=-.2), _b(p.t37, "claves", -11, v=1.15, pan=.2)],
    "Score": lambda p: [_b(p.t0 + .05, "grelots", -9)] + [_b(x + .04, "claves", -9, v=.80 + .09 * k, pan=(-.4, .4)[k % 2]) for k, x in enumerate(p.ta)],
    "Prochain": lambda p: [_lieu(p, "feu", -10), _lieu(p, "grillons", -22), _b(p.tn + .20, "lion", -8, v=.58, rev=.45, aigu=1400, pan=.3), _b(p.tn + .52, "claves", -13, v=.66, pan=-.3), _b(p.tn + .68, "claves", -13, v=.72, pan=.3)],
}
MIXAGE = dict(musique=-11.0, sons=-11.0, effacement=-8.5, effacement_sons=.75)

# ======================================================================= MUSIQUE : orchestre de chambre (cordes pincées, marimba, carillon)
ORCHESTRE = True
_J = {1: "faux", 2: "vrai", 3: "vrai", 4: "faux"}
MUSIQUE = [("0", "i1_affirmation:debut+0.30", ["D", "G", "A7"], "malice", 1.0), ("0", "intro:fin", ["D"], "fenetre", .9)]
for _i, _a in ((1, ["G", "D"]), (2, ["D", "G"]), (3, ["Em", "A7"]), (4, ["G", "D"])):
    MUSIQUE += [(f"i{_i}_affirmation:debut+0.55", f"i{_i}_affirmation:fin+0.35", _a, "malice_douce", .90), (f"i{_i}_affirmation:fin+0.44", f"i{_i}_verdict:debut", [_a[-1]], "compte", 1.0),
                (f"i{_i}_verdict:{_J[_i]}>+0.03", f"i{_i}_verdict:fin+0.8", ["D"], _J[_i], 1.0)]
MUSIQUE += [("i1_p1:debut-0.05", "i1_p2:fin", ["D", "Bm", "G", "A7"], "malice", .85),
            ("i2_p1:debut-0.05", "i2_p2:debut-0.20", ["G", "D", "A7"], "malice", .85), ("i2_p2:debut-0.15", "i2_p2:fin+0.1", ["G", "D"], "ample", .72),
            ("i3_p1:debut-0.05", "i3_p1:rien-0.1", ["Em", "Bm"], "tension", .85), ("i3_p1:rien", "i3_p2:debut-0.2", ["Dsus"], "calme", .9), ("i3_p2:debut-0.15", "i3_p2:fin+0.1", ["Bm", "G"], "malice_douce", .85),
            ("i4_p1:debut-0.05", "i4_p2:fin", ["D", "G", "A7", "D", "G", "Em", "A7"], "malice", .90)]
MUSIQUE += [(f"i{_i}_p2:fin+0.15", f"i{_i}_p2:fin+1.4", [_a], "fenetre", 1.0) for _i, _a in ((1, "G"), (2, "Bm"), (3, "D"), (4, "D"))]
MUSIQUE += [("score:debut-0.25", "score:fin+0.95", ["D", "A7"], "malice", 1.0), ("prochain:debut-0.25", "prochain:nos-0.1", ["Dm"], "malice_douce", .9), ("prochain:nos", "fin", ["Dm", "Bb", "Dm"], "tension", 1.0, dict(fin=1.2))]
