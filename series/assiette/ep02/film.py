# -*- coding: utf-8 -*-
"""« Pourquoi l'oignon te fait pleurer ? », LA SCIENCE DANS L'ASSIETTE, épisode 2, en documentaire animé de papier découpé (version du 01/01/2027).

Fil rouge : un marmiton mène l'enquête. Dans sa cuisine du matin, il coupe un oignon et pleure ; à la loupe, il entre dans l'oignon, voit qui fabrique l'irritant, puis revient avec la parade.
Couleurs tenues jusqu'au bout : violet = l'alliinase (dans son petit sac), jaune = les composés soufrés, orange = l'acide sulfénique, turquoise = la deuxième enzyme, vert acide = l'irritant, bleu = les larmes.
Ce que les images affirment, et rien de plus : enzyme et composés soufrés séparés dans la cellule intacte (schéma : taille, nombre et couleurs illustratifs ; les yeux dessinés sur les enzymes sont une
plaisanterie) ; la lame les mélange ; sous la lame la pression monte puis un brouillard de gouttelettes part, jusqu'à 40 mètres par seconde (40 x 3,6 = 144 km/h, au compteur) ; l'irritant monte jusqu'à l'œil
et touche les nerfs de la cornée ; lame émoussée et coupe rapide = plus de gouttelettes ; oignon réfrigéré = plus de gouttelettes (illustration, pas le montage de l'étude) ; la menthe est à la température de la pièce."""
import functools
import math

import cv2
import numpy as np

from film import cuisine as C
from film import decors as D
from film import echantillons as E
from film import faune as F
from film import marmiton as MM
from film import nature as V
from film import noyau as N
from film import objets as B
from film import quiz as Q
from film import typo as Y
from film import vie as K
from film.base import *  # noqa: F401,F403
from film.marmiton import SEC, alpha, piece, sur
from film.montage import Plan
from film.plans import bande
from film.plans_cuisine import Brouillard, Couche, Cam3D, coin_acier, lisser, ombre_sol, profondeurs  # noqa: F401
from film.troupe import *  # noqa: F401,F403
from film.voyage import recadrer

CHAPITRES = [("LE MYSTÈRE", "hook"), ("L'ENQUÊTE", "indice1"), ("LA RÉACTION", "revelation"), ("LA PARADE", "astuce")]
TEXTE_FIXE = False
GRAIN = .6
QUEUE = 1.6
NUIT_, CELL, ACIDE, LARME = "140C24", "1C1038", "DCF24A", "9FE4F8"


@functools.lru_cache(maxsize=1)
def oignons_():
    """Oignon entier sous 12 angles, et les deux moitiés, face coupée tournée vers nous (rayon ≈ 200 px ; pied en bas)."""
    o = C.Oignon()
    cam = Cam3D((0, 1.55, 5.4), (0, 1.02, 0), 1180, 540, 960)
    L = []
    for k in range(12):
        L.append(volume(lambda im: o.rendre(im, cam, profondeurs(), (0, 0, 0), 1.0, TAU * k / 12 * .5, lum=(1.10, 1.05, 1.0)), 620, 720))
    M = [volume(lambda im: o.rendre(im, cam, profondeurs(), (0, 0, 0), 1.0, math.pi / 2 + s * .34, ecart=.004, moities=(-1,), lum=(1.14, 1.12, 1.05)), 620, 720) for s in (1, -1)]
    # la moitié de devant, de dos puis de face : 12 images d'un demi-tour
    T = [volume(lambda im: o.rendre(im, cam, profondeurs(), (0, 0, 0), 1.0, math.pi / 2 + math.pi * (1 - k / 11) - .34 * k / 11, ecart=.004, moities=(-1,), lum=(1.14, 1.12, 1.05)), 620, 720) for k in range(12)]
    return L, M, T


def poser_oignon(img, x, y, ech=1.0, ang=0.0, rot=0.0, teinte=(1, 1, 1)):
    """(x, y) : point de contact avec la planche ; ang : rotation sur lui-même, en tours."""
    L = oignons_()[0]
    poser_libre(img, L[int(ang * 12) % 12], x, y, ech, rot, 1, teinte=teinte, ay=.838)


def poser_moitie(img, x, y, k, ech=1.0, rot=0.0, teinte=(1, 1, 1)):
    """k : 0 (face tournée vers la droite) ou 1 (vers la gauche) ; entre les deux, une page qui tourne : k = -f, f de 0 (de dos) à 1 (de face)."""
    L, M, T = oignons_()
    poser_libre(img, M[k] if k in (0, 1) and not isinstance(k, float) else T[int(round(min(max(-k, 0), 1) * 11))], x, y, ech, rot, 1, teinte=teinte, ay=.838)


# ================================================================ mots qui passent, billes de couleur, enzymes


MOLECULES = {"soufre": ("FFD040", C.compose_soufre), "acide": ("FF9A3A", C.acide_sulfenique), "irritant": ("DCF24A", C.facteur_lacrymal)}


@functools.lru_cache(maxsize=12)
def bille_(nom, r=74, op=.94):
    """Bulle de couleur tenue tout le film, sa molécule dedans (schéma simplifié) : « soufre » jaune, « acide » orange, « irritant » vert."""
    c, mol = MOLECULES[nom]
    b = C.bulle(r, c, op)
    w = b.shape[0]
    im, im2 = np.zeros((w, w, 3), np.float32), np.ones((w, w, 3), np.float32)
    m = mol(max(int(r * .36), 12))
    e = 1.52 * r / math.hypot(*m.shape[:2]) * 1.06
    for z in (im, im2):
        N.poser(z, m, [[e, 0, w / 2 - e * m.shape[1] / 2], [0, e, w / 2 - e * m.shape[0] / 2]], 1)
    a = np.clip(1 - (im2 - im).mean(-1), 0, 1)
    return sur(b, vers8(np.clip(im / np.maximum(a, 1e-3)[..., None], 0, 1).astype(np.float32), a.astype(np.float32)))


@functools.lru_cache(maxsize=2)
def alliinase_(R=170):
    return Enzyme(R)


@functools.lru_cache(maxsize=1)
def seconde_():
    return Enzyme(170, "4ADCD0", "0E6A74", 8)


# ================================================================ LE MYSTÈRE
class Planche(PlanCuisine):
    """Le matin, dans la cuisine : le marmiton pose un oignon entier sur sa planche. Soleil par la fenêtre, cuivres qui se balancent, casserole qui fume."""
    debut = 0.0
    ecrit = ((0.0, None, ["Pourquoi l'oignon", "te fait *pleurer* ?"], 78),)

    def monter(self):
        self.tp = self.v("hook:oignon") + .12                                                        # l'oignon touche la planche
        self.pl = planche()
        self.mo, self.mf = nature_morte()

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=-16 + 34 * u, y=6 - 20 * u, z=.02 + .16 * doux(u))
        self.cu.poser(img, cam, t)
        w = t - self.tp
        x, y, k = cam.point(742, 1016, 3.2)
        sa = 9 * math.exp(-6 * w) * abs(math.sin(14 * w)) if w > 0 else 0
        self.ma.poser(img, x, y + 3 * math.sin(2.1 * t), t, .94 * k, ouvert=1.0, regard=(-.75, .62), sourcil=.25 + .3 * (w > 0) * math.exp(-max(w, 0)), bouche="sourire" if t < self.tp + .5 else "rire", rot=-.03 + .015 * math.sin(1.3 * t), saut=sa)
        self.poser_ardoise(img, cam, t)
        self.pb.poser(img, cam, t)
        X, Y_, k2 = cam.point(392, 1206, 2.3)
        poser_libre(img, self.pl, X, Y_ + 60 * k2, k2, 0, 1)
        # l'oignon, tenu par la tige, puis posé
        ox, oy, _ = cam.point(330, 1262, 2.25)
        h = 0 if w > 0 else 178 * (min(-w / .62, 1)) ** 1.5
        ec = .06 * math.exp(-9 * w) * math.sin(30 * w) if w > 0 else 0
        halo(img, ox, oy - 190, 300, "FFD890", .18)
        om = Dessin(300, 90)
        om.rond(150, 45, 120 * (1 - .3 * h / 178), 24).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 9), "3A1E10", **{**SEC, "opaque": .55 * (1 - .5 * h / 178)}), ox, oy + 2, 1.3 * k2)
        poser_oignon(img, ox, oy - h, 1.04 * k2 * (1 + ec), .10 + .02 * t, .03 * math.sin(3 * t) * min(h / 60, 1))
        # bras : la main gauche lâche la tige, puis se retire ; l'autre est posée
        r = pas(self.tp + .12, self.tp + .75, t)
        hx, hy = mix(ox + 6, 560, r), mix(oy - h - 470 * k2, 1206, r)
        self.ma.bras(img, x - 150 * k, y + 104 * k, hx, hy, .94 * k, sens=-1 if r > .05 else 1) if r < .02 or r > .98 else self.ma.bras(img, x - 150 * k, y + 104 * k, hx - 120 * math.sin(math.pi * r), hy, .94 * k, sens=-1)
        self.ma.bras(img, x + 150 * k, y + 112 * k, 838 + 4 * math.sin(1.9 * t), 1214, .94 * k, sens=-1)
        for tx, X0, Y0, z, e in ((self.mf[0], 110, 1690, 1.35, 1.25), (self.mf[0], 290, 1800, 1.25, 1.0), (self.mf[1], 975, 1790, 1.3, 1.10)):
            a, b, q = cam.point(X0, Y0, z)
            poser_libre(img, tx, a, b, e * q, .02 * math.sin(.9 * t + X0), 1, ay=.9)
        if 0 < w < 1.2:                                                                              # quelques pelures sautent au choc
            for i in range(7):
                a = -2.6 + .36 * i
                px, py = ox + 300 * w * math.cos(a) * (1 + .1 * i), oy - 20 + 420 * w * math.sin(a) + 760 * w * w
                poser_libre(img, pelure_(), px, min(py, oy + 30), .40 + .06 * (i % 3), 6 * w + i, .9 * (1 - pas(.7, 1.2, w)), sx=.25 + .75 * abs(math.sin(7 * w + i)))
        eclat(img, .86, .30)
        return img

    def moments(self):
        return [0.0, self.tp + .12, self.t1 - .3]


@functools.lru_cache(maxsize=2)
def pelure_():
    d = Dessin(150, 120)
    d.courbe([(12, 70), (40, 22), (96, 14), (138, 44), (120, 96), (66, 108), (30, 100)], True).plein()
    return C.grain_matiere(decoupe(d.alpha() * .80, "FFC070", "C0682A", bord=("FFF0D0", .6, 3), ombre=(0, 4, 5, .25), relief=.10), .35, .012, 3)


class YeuxBien(Plan):
    """Gros plan sur le marmiton : ses yeux vont très bien. Il cligne, il sourit ; l'oignon se reflète dans ses yeux."""
    debut, transition = "hook:et-0.06", ("traversee", .42, dict(cx=742, cy=880, flash=.06))

    def preparer(self):
        self.tb = self.v("hook:bien")
        self.bg, self.m = cuisine_floue(), grand_marmiton()
        L = oignons_()[0]
        self.o = cv2.resize(L[1], None, fx=.16, fy=.16, interpolation=cv2.INTER_AREA)
        self.po = Poussieres(110, 6, (1, .9, .7), 2.8, 0, H, (5, -10))
        d = Dessin(120, 120)
        for a, l in ((0, 50), (math.pi / 2, 50), (math.pi / 4, 22), (-math.pi / 4, 22)):
            d.ligne([(60 - l * math.cos(a), 60 - l * math.sin(a)), (60 + 9 * math.sin(a), 60 - 9 * math.cos(a)), (60 + l * math.cos(a), 60 + l * math.sin(a)), (60 - 9 * math.sin(a), 60 + 9 * math.cos(a))], True).plein()
        self.et = decoupe(d.alpha(), "FFFFFF", "FFF2B8", bord=("FFFFFF", 1, 2), ombre=None, relief=.1)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = recadrer(self.bg, 1.04 + .16 * u, 540 + 90 * u, 900)
        b = math.exp(-((t - self.tb + .30) / .07) ** 2)
        x, y = 540 + 16 * math.sin(2.6 * t), 1392 + 14 * math.sin(4.4 * t)
        f = (w + .15) / (self.t1 - self.t0 + .3)                                                     # un papillon du jardin traverse ; ses yeux le suivent
        px, py = -120 + 1320 * f, 930 - 330 * math.sin(math.pi * f) + 46 * math.sin(11 * f)
        g = (max(min((px - 540) / 330, 1), -1), max(min((py - 1010) / 330, .6), -1))
        en = self.m.poser(img, x, y, t, 1.20 + .13 * u, ouvert=1.08 - 1.08 * b, regard=g, sourcil=.5 + .4 * pas(self.tb - .2, self.tb + .1, t), bouche="sourire" if t < self.tb - .1 else "rire", rot=.02 * math.sin(1.7 * t), clin=False)
        for s in (-1, 1):                                                                            # l'oignon dans les pupilles, puis une étincelle
            X, Y_ = en(s * self.m.EX + 15 * g[0] - 2, self.m.EY + 8 + 15 * g[1])
            poser_libre(img, self.o, X, Y_, .62, 0, .85 * (1 - b))
            q = cloche(t, self.tb - .05 + .08 * (s > 0), self.tb + .10 + .08 * (s > 0), self.tb + .22, self.tb + .50)
            X, Y_ = en(s * self.m.EX + 26, self.m.EY - 30)
            poser_libre(img, self.et, X, Y_, 1.3 * q + .01, .8 * w, q)
        papillon(img, px, py, t, 1.25, .25 * math.cos(11 * f))
        eclat(img, .88, .26)
        self.po.poser(img, Camera(), t, .8)
        return img

    def moments(self):
        return [self.t0 + .6, self.tb + .15]


class Coupe(Plan):
    """Le marmiton tire la langue, lève sa lame, et tranche : la moitié de devant pivote comme une page et les anneaux apparaissent ; un nuage de gouttelettes s'échappe."""
    debut, transition = "hook:coupele-0.08", ("fondu", .24)

    def preparer(self):
        self.tc = self.v("hook:deux") + .05
        self.bg, self.m = cuisine_floue("matin", 230, 210, 1.35, 7), grand_marmiton()
        self.co, self.pl, self.pb = C.couteau(900).tex, planche(1000, 250), plan_bois()
        self.br = Brouillard(300, 5, "F4FFD0", 1.0, (200, 1200), 2.6, 200, (1.6, 5.2), 16)

    def image(self, t):
        u, w = self.u(t), t - self.tc
        s = 12 * math.exp(-9 * w) * math.sin(70 * w) if w > 0 else 0
        img = recadrer(self.bg, 1.03 + .04 * u, 560, 800 + s)
        x, y = 486 + 6 * math.sin(2 * t), 700 + .4 * s
        pl = pas(self.tc + .06, self.tc + .30, t)
        self.m.poser(img, x, y, t, .80, ouvert=mix(.62, 1.1, pl), regard=(.05, .95), sourcil=mix(-.1, .9, pl), bouche="applique" if t < self.tc else "o", rot=-.05 + .03 * u, clin=False)
        cam = Camera(z=.05 * u)
        self.pb.poser(img, cam, t, 1180 + s, 2.0, torchon=None)
        poser_libre(img, self.pl, 520, 1400 + s, 1.0, 0, 1)
        X, Y_ = 500, 1400 + s
        k = doux(sat((w - .05) / .34))
        e = mix(1.27, 1.14, k)
        halo(img, X, Y_ - 320, 560, "F4FFC0" if w > 0 else "FFD890", .16)
        om = Dessin(420, 90)
        om.rond(210, 45, 170, 24).plein()
        for dx in ((0,) if w < .05 else (-236 * k, 236 * k)):
            poser_libre(img, decoupe(flou(om.alpha(), 9), "3A1E10", **{**SEC, "opaque": .5}), X + dx, Y_ + 2, 1.25)
        # le couteau pivote autour de la main : lame dressée, puis à plat dans l'oignon
        a = pas(self.t0, self.tc - .14, t)
        f = sat((w + .13) / .13) ** 2
        r = pas(.07, .50, w)
        hx, hy = mix(mix(950, 930, a), 940, f), mix(mix(1060, 1000, a), 1376 + s, f)
        ra = mix(mix(1.30, 1.50, a), .03, f)
        hx, hy, ra = mix(hx, 1010, r), mix(hy, 1010, r), mix(ra, 1.05, r)
        kx, ky = hx - 440 * math.cos(ra) - 90 * math.sin(ra) * 0, hy - 440 * math.sin(ra) + 0
        couteau_ = lambda: self.m.bras(img, x + 250, y + 200, hx, hy, .78, sens=-1, objet=lambda im: poser_libre(im, self.co, kx, ky, 1.0, ra, 1, ax=.36, ay=.873 - .30 * (1 - f) * 0))
        q = pas(0, .22, w)
        if w < 0:
            poser_oignon(img, X, Y_, e, .08, 0)
            couteau_()
        else:
            if w < .05:
                poser_moitie(img, X, Y_, 0, e, 0)                                                     # derrière la lame
                couteau_()
                poser_moitie(img, X, Y_, -1e-6, e, 0)                                                 # devant : on voit encore la pelure
            else:
                poser_moitie(img, X - 236 * k, Y_ + 4 * k, 0, e, -.05 * k)
                couteau_()
                poser_moitie(img, X + 236 * k, Y_ + 10 * k, -float(k) if k < 1 else -1.0, e, .05 * math.sin(math.pi * k))
            self.br.poser(img, X, Y_ - 330, w, .8, 1.1, .05)
            halo(img, X, Y_ - 300, 520, "FFFFE0", .42 * math.exp(-10 * w))
        hx, hy = mix(286, 120, q), mix(Y_ - 210, Y_ - 90, q)                                          # la main qui tenait l'oignon s'écarte
        self.m.bras(img, x - 250, y + 200, hx, hy, .78, sens=1)
        eclat(img, .88, .28)
        return img

    def moments(self):
        return [self.tc - .25, self.tc + .03, self.tc + .30, self.t1 - .05]


class Pleure(Plan):
    """Une vapeur vert acide monte jusqu'au marmiton : ses yeux rougissent, il serre les dents, puis les larmes jaillissent en fontaine."""
    debut, transition = "hook:piquent-0.34", ("fondu", .24)

    def preparer(self):
        v = self.v
        self.tq, self.tl = v("hook:piquent"), v("hook:larmes")
        self.bg, self.m = cuisine_floue(), grand_marmiton()
        r = np.random.default_rng(5)
        self.mo = bille_("irritant")
        self.fl = [(float(r.uniform(0, W)), float(r.uniform(0, 1)), float(r.uniform(.8, 1.4)), float(r.uniform(0, TAU))) for _ in range(15)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        q = pas(self.tq - .28, self.tq + .18, t)
        e = pas(self.tl - .30, self.tl + .25, t)
        j = ressort(max(t - self.tl - .02, 0) / .7, 1.1, 5) if t > self.tl + .02 else 0
        img = recadrer(self.bg, 1.05 + .08 * u, 540, 900)
        N.voile(img, plein(), col("3A5A2A"), .18 * q)
        C.vapeur(img, 300, 1960, 620, 1500, t, .60 * pas(0, .3, w), 5, 3, "E8FF8A", 60, .5)
        tr = 8 * q * math.sin(41 * t) * math.exp(-1.2 * max(t - self.tq, 0))
        x, y = 540 + tr, 1396 + 9 * min(j, 1) * math.sin(17 * t)
        en = self.m.poser(img, x, y, t, 1.25 + .05 * u, ouvert=mix(mix(1.05, .55, q), .40, e) + .05 * math.sin(13 * t) * q, regard=(.1 * math.sin(6 * t), .25), rouge=q, eau=.15 * q + .85 * e, sourcil=mix(.4, -1, q),
                          bouche="o" if q < .5 else "grimace" if e < .6 else "pleurs", rot=.03 * math.sin(5 * t) * e, clin=False)
        for s in (-1, 1):
            x0, y0 = en(s * (self.m.EX + 40), self.m.EY + 16)
            fontaine(img, x0, y0, s, t, min(j, 1.06), 250, 215, 1250, 38, 2 + s)
        C.vapeur(img, 760, 1980, 520, 1350, t + 3, .42 * pas(0, .5, w), 4, 8, "F0FFA0", 50, .55)
        for X, p, z, ph in self.fl:
            f = (p + .42 * t * z) % 1
            poser_libre(img, self.mo, X + 50 * math.sin(3 * f + ph), H + 60 - 1500 * f, .78 * z, ph + .8 * t, .95 * math.sin(math.pi * f) * pas(0, .4, w))
        eclat(img, .88, .26)
        return img

    def moments(self):
        return [self.tq + .15, self.tl + .1, self.t1 - .15]


class Interrogatoire(Plan):
    """Ambiance film noir : sous une lampe qui se balance, l'oignon passe à l'interrogatoire ; son ombre, sur le mur, a des griffes. Le marmiton prend sa loupe."""
    debut, transition = "hook:cest-0.10", ("fondu", .34)

    def preparer(self):
        v = self.v
        self.ta, self.tl = v("hook:alors"), v("hook:sattaque") + .10
        self.carton("hook:alors", self.t1 + .1, ["Qui attaque", "*tes yeux* ?"], taille=104, y=344, voile=.30, c_voile="0A0814")
        self.fd = fond([(0, "0C0A18"), (.45, "221C36"), (.62, "1A1428"), (1, "07060E")])
        self.ma, self.lo = marmiton(), loupe()
        self.lam = MM.CuisineVivante.__dict__["_lampe"](type("L", (), {"nu": "soir"})())
        self.tb = piece(1300, 620, lambda d: (d.ligne([(150, 20), (1150, 20), (1290, 190), (10, 190)], True).plein()), "8A5A3A", "4A2A1C", bord=("FFD8A0", .8, 4), ombre=(0, 12, 18, .6))
        self.tb = sur(self.tb, piece(1300, 620, lambda d: d.ligne([(10, 186), (1290, 186), (1286, 250), (14, 250)], True).plein(), "5A341F", "2E180E", bord=("E8B880", .6, 3)))
        # ombre de l'oignon : une silhouette à griffes
        d = Dessin(900, 1000)
        d.courbe([(450, 120), (500, 300), (640, 420), (720, 600), (660, 800), (450, 870), (240, 800), (180, 600), (260, 420), (400, 300)], True, .9).plein()
        for s in (-1, 1):
            d.courbe([(450 + s * 210, 560), (450 + s * 330, 430), (450 + s * 380, 300)]).trait(44)
            for k in range(4):
                a = -1.9 + .42 * k if s > 0 else -1.24 - .42 * k
                x0, y0 = 450 + s * 380, 300
                d.ligne([(x0 - 14, y0), (x0 + 120 * math.cos(a), y0 + 120 * math.sin(a)), (x0 + 14, y0)], True).plein()
        for s in (-1, 1):
            d.c.set_operator(0) if False else None
        m = d.alpha()
        o = Dessin(900, 1000)
        for s in (-1, 1):
            o.ligne([(450 + s * 130, 520), (450 + s * 40, 575), (450 + s * 120, 600)], True).plein()
        o.courbe([(330, 690), (400, 740), (450, 712), (500, 740), (570, 690), (500, 790), (400, 790)], True, .3).plein()
        self.om = flou(np.clip(m - o.alpha(), 0, 1), 5)
        self.po = Poussieres(190, 7, (1, .9, .7), 2.6, 0, H, (4, -9))
        # pièce à conviction : chemise cartonnée, photo d'oignon, trombone
        f = piece(420, 320, lambda d: d.ligne([(30, 60), (150, 60), (170, 34), (270, 34), (290, 60), (390, 60), (390, 296), (30, 296)], True).plein(), "E8C88A", "B08A4A", bord=("FFF6DC", .8, 3), ombre=(0, 9, 12, .5))
        f = sur(f, piece(420, 320, lambda d: d.ligne([(70, 92), (250, 80), (262, 262), (82, 274)], True).plein(), "FFFDF6", "E4DCC8", ombre=(0, 5, 7, .45)))
        f = sur(f, piece(420, 320, lambda d: [d.ligne([(290, 110 + 30 * k), (366 - 18 * (k % 2), 110 + 30 * k)]).trait(6) for k in range(5)], "6A4A34", **{**SEC, "opaque": .6}))
        g = np.zeros((320, 420, 4), np.uint8)
        o = cv2.resize(oignons_()[0][2], None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        g[92:92 + o.shape[0], 90:90 + o.shape[1]] = o
        self.do = sur(sur(f, g), piece(420, 320, lambda d: d.courbe([(150, 62), (150, 112), (168, 112), (168, 72), (158, 72), (158, 104)]).trait(5), "E4EAF2", "8A94A4", ombre=(0, 2, 3, .5)))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        a = .20 * math.sin(2.1 * w + .6)                                                             # la lampe se balance
        lx, ly = 440 + 760 * math.sin(a), 0 + 760 * math.cos(a)
        # lames de lumière des persiennes sur le mur
        d = Dessin(W // 2, H // 2)
        for i in range(15):
            y0 = 120 + 72 * i
            d.ligne([(300, y0 / 2 - 30), (560, y0 / 2 - 74), (560, y0 / 2 - 56), (300, y0 / 2 - 12)], True).plein()
        N.ajouter(img, flou(d.alpha(), 3)[..., None] * col("8A9AD8"), .20, True)
        # cône et mur éclairé
        D.faisceau(img, lx, ly + 10, lx - 60 * math.sin(a) * 6, 1500, 90, 600, "FFD890", .62, t, 2)
        halo(img, lx - 260 * math.sin(a), 940, 660, "FFC870", .30)
        g = pas(self.ta - .3, self.ta + .4, t)
        k = 1.10 + .10 * math.sin(2.1 * w + .6) + .10 * g
        M = np.float32([[k / 4, 0, (470 - 520 * math.sin(a) - 450 * k) / 4], [0, k / 4, (900 - 520 * k) / 4]])
        N.voile(img, cv2.warpAffine(self.om, M, (W // 4, H // 4), flags=cv2.INTER_LINEAR), col("05040A"), .80)
        # le fil et la lampe
        d = Dessin(W // 2, H // 2)
        d.ligne([(220, -40), (lx / 2, ly / 2 - 40)]).trait(2.4)
        N.voile(img, d.alpha(), col("0A0810"), 1)
        # marmiton détective, à droite
        q = pas(self.tl - .25, self.tl + .35, t)
        x, y = 800 + 6 * math.sin(1.4 * t), 1190 - 20 * q
        te = (.80, .74, .78)
        self.ma.poser(img, x, y, t, 1.08, ouvert=.66 + .2 * q, regard=(-.85, .25), sourcil=-.25 + .8 * q, bouche="moue", rot=-.06 - .03 * q, teinte=te)
        poser_libre(img, self.tb, 560, 1366, 1.15, 0, 1, ay=.03, teinte=(.98, .88, .84))
        for i, (X, Y_, ro, e) in enumerate(((150, 1640, -.22, 1.0), (930, 1660, .16, 1.05))):          # dossiers de l'enquête
            poser_libre(img, self.do, X, Y_, e, ro, 1, teinte=(.86, .78, .74))
        halo(img, 430, 1480, 560, "FFC870", .36)
        om = Dessin(360, 90)
        om.rond(180, 45, 150, 26).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 9), "140A08", **{**SEC, "opaque": .7}), 430 - 190 * math.sin(a), 1512, 1.30)
        poser_oignon(img, 430, 1522, 1.26, .55 + .30 * u, 0, (1.06, 1.0, .94))
        poser_libre(img, self.lam, lx, ly, 1.10, -a, 1, ay=.62)
        halo(img, lx, ly + 30, 210, "FFF0B8", .9)
        # la loupe vient devant l'oignon, puis vers nous
        v = pas(self.tl + .30, self.t1 + .15, t)
        X, Y_ = mix(mix(1000, 640, q), 480, v), mix(mix(1400, 1240, q), 980, v)
        e = mix(mix(.55, .72, q), 2.3, v ** 1.6)
        tx, an = self.lo
        R = 250 * e
        if q > .02:                                                                                  # ce que montre le verre : l'oignon en grand
            self._verre(img, X, Y_, R, 1.45 + .4 * v)
        ro = mix(-.9, -.55, q)
        if q < .03:
            self.ma.bras(img, x + 146, y + 124, 836 + 4 * math.sin(7 * t), 1400, 1.08, sens=-1, teinte=te)
        elif v < .6:
            hx, hy = X - math.sin(ro) * (R + 210 * e), Y_ + math.cos(ro) * (R + 210 * e)
            self.ma.bras(img, x + 140, y + 118, min(hx, 1000), hy, 1.0, sens=-1, teinte=te, objet=lambda im: poser_libre(im, tx, X, Y_, e, ro, 1, ax=an[0], ay=an[1]))
        else:
            poser_libre(img, tx, X, Y_, e, ro, 1, ax=an[0], ay=an[1])
        eclat(img, .80, .44)
        self.po.poser(img, Camera(), t, .9)
        return img

    @staticmethod
    def _verre(img, X, Y_, R, g):
        """Grossit ce qui est sous le verre."""
        x0, x1, y0, y1 = int(max(X - R, 0)), int(min(X + R, W)), int(max(Y_ - R, 0)), int(min(Y_ + R, H))
        if x1 - x0 < 4 or y1 - y0 < 4:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r = np.hypot(xx - X, yy - Y_) / R
        k = 1 / g * (.82 + .18 * r ** 2)
        cx, cy = mix(X, 430, .55), mix(Y_, 1270, .55)
        z = cv2.remap(img, cx + (xx - X) * k, cy + (yy - Y_) * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        m = np.clip((1 - r) * R / 2, 0, 1)[..., None]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + (z * 1.10 + .03) * m

    def moments(self):
        return [self.t0 + .5, self.ta + .3, self.tl + .35, self.t1 - .1]


# ================================================================ L'ENQUÊTE
class Plongee(Plan):
    """Dans le verre de la loupe, l'oignon s'ouvre : ses couches passent l'une après l'autre, pavées de cellules et perlées de jus, de la pelure cuivrée au cœur violet."""
    debut, transition = "indice1:debut-0.10", ("traversee", .46, dict(cx=480, cy=980, flash=.12))

    def preparer(self):
        P = lisser(C._PROFIL, 60)
        P = np.column_stack([np.maximum(P[:, 0], 0), P[:, 1]])
        self.L = []
        c = [("F0A04E", "8A3A18"), ("F8CC84", "B4682E"), ("FFF4DC", "D0B880"), ("FFFDF0", "D8D098"), ("F8FCE0", "B8D080"), ("EEF8C8", "98C068"), ("E0F4D0", "7AAE80"), ("D8D4F4", "7A6AC0"), ("C8B0F4", "5A3AA4")]
        w, h = 1300, 2200
        r = np.random.default_rng(8)
        for k, (a, b) in enumerate(c):
            z = 1.0 + .62 * k
            g_ = z ** .72                                                                             # résolution : les couches du fond seront vues de très près
            R = 300
            forme = lambda e: [(w / 2 + x * R * e, h / 2 - y * R * e) for x, y in P] + [(w / 2 - x * R * e, h / 2 - y * R * e) for x, y in P[::-1]]
            d = Dessin(w, h)
            d.c.set_fill_rule(1)
            d.c.rectangle(0, 0, w, h)
            d.ligne(forme(1), True).plein()
            t = decoupe(d.alpha(), a, b, ombre=(0, 15, 22, .62), bord=("FFFFFF", .9, 7), relief=.35, grain=.045, lum=[(w / 2, h / 2, 480, "FFFFFF", .22)])
            m = (t[..., 3] / 255.).astype(np.float32)
            E_ = [1.16 * 1.17 ** j for j in range(16)]                                               # assises de cellules : contours emboîtés et cloisons en quinconce

            def cloisons(g):
                for j, e in enumerate(E_):
                    g.courbe(forme(e), True).trait(3.4 + .25 * j)
                    f = E_[j + 1] if j + 1 < len(E_) else e * 1.17
                    A, B_ = forme(e), forme(f)
                    for i in range((j * 3) % 5, len(A), 5):
                        g.ligne([A[i], B_[i]]).trait(3.0 + .2 * j)
            n = alpha(w, h, cloisons) * m
            t = sur(t, decoupe(np.roll(n, 2, 0) * m, "FFFFFF", **{**SEC, "opaque": .34}))
            t = sur(t, decoupe(n, melange(b, "1A0A20", .18), **{**SEC, "opaque": .42}))
            if k > 1:                                                                                # perles de jus au bord de la couche
                F_ = forme(1.05)
                G_ = [(F_[i][0] + r.uniform(-6, 6), F_[i][1] + r.uniform(-6, 6), r.uniform(5, 13)) for i in r.integers(0, len(F_), 24)]
                g = alpha(w, h, lambda q: [q.rond(*p).plein() for p in G_])
                t = sur(t, decoupe(g * .78, "D8F6FF", "8ED0F0", ombre=(0, 3, 4, .30), bord=("FFFFFF", 1, 2.5), relief=.2, grain=0))
                t = sur(t, decoupe(alpha(w, h, lambda q: [q.rond(x - .3 * p, y - .35 * p, .26 * p).plein() for x, y, p in G_]), "FFFFFF", **SEC))
            self.L.append((Calque(t, 540, 930, z, 1 / g_), Calque(floutex(t, 3.2), 540, 930, z, 1 / g_)))
        self.go = [Calque(C.bulle(int(x), "F0FFE0", .72), 540 + (1 if i % 2 else -1) * r.uniform(60, 300), 930 + r.uniform(-420, 420), 1.3 + .33 * i) for i, x in enumerate(r.uniform(14, 34, 15))]
        self.po = Poussieres(200, 3, (1, .95, .8), 3.0, 0, H, (0, -14), (.5, 6))
        self.lo = loupe()

    def image(self, t):
        u = sat((t - self.t0 + .25) / (self.t1 - self.t0 + .35))
        cam = Camera(z=mix(-.4, 5.25, u ** 1.1), rot=mix(-.12, .20, u), x=20 * math.sin(t * 1.3), cy=930)
        img = fond([(0, "2A1658"), (.5, "7A4AC8"), (1, "1E1040")])
        halo(img, 540, 930, 420, "E8D0FF", .9)
        for q in sorted([x for x in self.L] + [(g, None) for g in self.go], key=lambda x: -x[0].z):
            q, qf = q
            d = q.z - cam.z
            if d > .24:
                te, op = tuple(np.float32((1, .98, .96)) * (.66 + .44 * math.exp(-d * .28))), pas(.24, .46, d)
                f = pas(2.2, 4.0, q.z / d * q.ech) if qf is not None else 0
                if f < 1:
                    q.poser(img, cam, teinte=te, op=op)
                if f > 0:
                    qf.poser(img, cam, teinte=te, op=op * f)
        halo(img, 540, 930, 330, "F0DCFF", .30)
        eclat(img, .84, .32)
        self.po.poser(img, cam, t, .8)
        g = sortie((t - self.t0 + .25) / .95, 2)                                                     # le bord de la loupe s'éloigne
        if g < 1:
            tx, an = self.lo
            e = mix(1.85, 4.6, g)
            poser_libre(img, tx, 540, 930, e, -.5, 1, ax=an[0], ay=an[1])
        coins_sombres(img, .30)
        return img


class Tissu:
    """La cellule de l'oignon, vue en coupe, comme une chambre : trois épaisseurs de paroi, les cellules voisines autour, un noyau ; le sac et les billes sont vivants."""

    def __init__(self):
        r = np.random.default_rng(4)
        w, h = 1800, 2760
        L = []
        for k, (z, a, b, c0, c1) in enumerate(((1.9, 410, 640, "6A4AA0", "3A2468"), (1.42, 425, 655, "9A7AD0", "56389A"), (1.0, 440, 670, "D8C0F4", "8260C4"))):
            d = Dessin(w, h)
            d.c.set_fill_rule(1)
            d.c.rectangle(0, 0, w, h)
            d.courbe(superellipse(w / 2, h / 2, a, b, ph=k), True, .9).plein()
            t = decoupe(d.alpha(), c0, c1, ombre=(0, 16, 26, .68), bord=("FFFFFF", .8, 6), relief=.3, grain=.05)
            if k == 2:                                                                               # les voisines, leur sac fermé, leurs billes jaunes
                m = (t[..., 3] / 255.).astype(np.float32)
                V_ = [(w / 2 + dx * 965, h / 2 + dy * 1400 + (0 if dx == 0 else 700 * (1 if dx > 0 else -1) * 0)) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]
                g = alpha(w, h, lambda q: [q.courbe(superellipse(x, y, 438, 660, ph=x), True, .9).plein() for x, y in V_])
                t = sur(t, decoupe(g * m, "4A3080", "241450", ombre=None, bord=("F4E8FF", .6, 5), relief=.25))
                g = alpha(w, h, lambda q: [q.courbe(superellipse(x, y, 300, 440, .8, ph=y, k=.05), True, .9).plein() for x, y in V_])
                t = sur(t, decoupe(g * m, "8A58DC", "4A2496", ombre=(0, 8, 12, .5), bord=("F0DCFF", .8, 6), relief=.3))
            L.append(Calque(t, 540, 860, z, 1.0))
        self.L = L
        self.moi = tuple(Calque(q.copy(), 540, 860 + 760, 1.0, 1.0, ax=a_, ay=.5 + 760 / h) for q, a_ in ((t[:, :w // 2], 1.0), (t[:, w // 2:], 0.0)))   # la paroi de devant, fendue en deux par la lame
        f = fond([(0, "1C0E44"), (.45, "4A2C8C"), (1, "160A34")])
        for i in range(26):                                                                          # fond de la chambre : chambres lointaines, floues
            x, y = r.uniform(0, W), r.uniform(0, H)
            tx, _, _ = C.cellule(470, 330, 1 + i % 5)
            poser_libre(f, tx, x, y, r.uniform(.5, .9), r.uniform(-.1, .1), .28)
        self.fd = cv2.GaussianBlur(f, (0, 0), 14)
        n = piece(300, 300, lambda d: d.courbe(superellipse(150, 150, 118, 112, .95, ph=2, k=.03), True, .9).plein(), "7AB0F0", "2A4EA0", ombre=(0, 9, 13, .5), bord=("E8F4FF", .8, 4), relief=.35)
        n = sur(n, piece(300, 300, lambda d: d.rond(128, 132, 40).plein(), "B8DCFF", "4A78C8", ombre=(0, 4, 6, .4)))
        self.noyau = sur(n, piece(300, 300, lambda d: [d.courbe([(150 + r.uniform(-80, 80), 150 + r.uniform(-80, 80)) for _ in range(4)]).trait(4) for _ in range(7)], "DCECFF", **{**SEC, "opaque": .4}))
        self.pt = Poussieres(150, 9, (.9, .8, 1.), 2.6, 0, H, (4, -8))
        self.fl = [floutex(bille_("soufre"), 4)]


@functools.lru_cache(maxsize=1)
def tissu_():
    return Tissu()


class Cellules(Plan):
    """Une cellule intacte : dans son petit sac, l'alliinase violette dort ; dehors, les composés soufrés jaunes frappent à la paroi et rebondissent."""
    debut, transition = "indice1:des-0.10", ("traversee", .44, dict(cx=540, cy=930, flash=.10))

    def preparer(self):
        v = self.v
        self.T, self.e = tissu_(), alliinase_()
        self.ta, self.ts = v("indice1:lalliinase"), v("indice1:séparés") if False else self.v("indice1:lalliinase") + 1.55
        r = np.random.default_rng(12)
        self.b = [(TAU * (i + r.uniform(-.2, .2)) / 12, float(r.uniform(0, TAU)), float(r.uniform(1.5, 2.6)), float(r.uniform(.62, .92))) for i in range(12)]
        self.E = [(-.34, -.36, .86, 0.0), (.36, -.02, 1.0, 1.9), (-.26, .42, .80, 3.7)]

    def sac(self, t, cx, cy, a, b, coups):
        P = []
        for i in range(40):
            th = TAU * i / 40
            q = 1 + .030 * math.sin(3 * th + 1.3 * t) + .022 * math.sin(5 * th - 1.1 * t + 1)
            for th0, f in coups:
                d = (th - th0 + math.pi) % TAU - math.pi
                q -= .085 * f * math.exp(-(d / .22) ** 2) - .03 * f * math.exp(-((abs(d) - .42) / .2) ** 2)
            P.append((cx + a * q * math.cos(th), cy + b * q * math.sin(th)))
        return P

    def image(self, t):
        u, w = self.u(t), t - self.t0
        T = self.T
        cam = Camera(x=30 * math.sin(.5 * t), y=16 * math.cos(.6 * t), z=mix(-.34, .18, sortie(u, 1.8)), rot=mix(-.05, .03, u), cy=930)
        img = recadrer(T.fd, 1.04 + .10 * u, 540, 940)
        T.pt.poser(img, cam, t, .9)
        T.L[0].poser(img, cam)
        cx, cy, k = cam.point(540, 850, 1.55)
        halo(img, cx, cy, 620, "B890FF", .34)
        X, Y_, q = cam.point(770, 1350, 1.60)
        poser_libre(img, T.noyau, X, Y_, q, .1 * math.sin(.6 * t))
        T.L[1].poser(img, cam)
        a, b = 292 * k, 400 * k
        coups, B = [], []
        for th, ph, vv, e in self.b:
            z = abs(math.sin(vv * t + ph))
            d = 1.17 + .26 * z
            coups.append((th, math.exp(-(z / .16) ** 2)))
            B.append((cx + d * a * math.cos(th) * 1.02, cy + d * b * math.sin(th), e, th, z))
        # le sac et ses dormeuses
        for x, y, e, th, z in B:
            if math.sin(th) < 0:
                poser_libre(img, bille_("soufre"), x, y, .74 * e * k, .5 * math.sin(t + th))
        P = self.sac(t, cx, cy, a, b, coups)
        ev = pas(self.ta - .1, self.ta + .2, t) * (1 - pas(self.ta + .9, self.ta + 1.3, t))
        halo(img, cx, cy, 420, "C8A0FF", .30 + .45 * ev)
        for ex, ey, e, ph in self.E:
            X, Y_ = cx + ex * a + 7 * math.sin(.9 * t + ph), cy + ey * b + 9 * math.sin(1.2 * t + ph * 2)
            self.e.poser(img, X, Y_, t, .84 * e * k * (1 + .05 * ev), .14 * math.sin(.7 * t + ph) + (-.3 if ex > 0 else .25), .0 + .12 * ev * (ph == 1.9), (0, .3), "dort", ph, (1 + .18 * ev,) * 3)
        membrane(img, P, t, .26)
        for i in range(5):                                                                           # elles ronflent
            f = (.42 * t + i / 5) % 1
            ex, ey, e, ph = self.E[i % 3]
            poser_libre(img, lettre_z(), cx + ex * a + 40 + 90 * f + 14 * math.sin(6 * f + i), cy + ey * b - 110 - 240 * f, (.45 + .55 * f) * k, .25 * math.sin(4 * f + i), math.sin(math.pi * f) ** .7 * .95)
        for x, y, e, th, z in B:
            if math.sin(th) >= 0:
                poser_libre(img, bille_("soufre"), x, y, .92 * e * k, .5 * math.sin(t + th))
            if z < .14:                                                                              # petit choc à la paroi
                halo(img, x - 40 * math.cos(th), y - 40 * math.sin(th), 60, "FFF0B0", .5 * (1 - z / .14))
        T.L[2].poser(img, cam)
        eclat(img, .84, .34)
        coins_sombres(img, .34)
        return img

    def textes(self, img, t):
        mot(img, t, self.ta, self.ta + 1.35, "l'alliinase", 540, 372, 104, "E8D4FF")
        schema(img, t, self.t0 + .3, self.t1)

    def moments(self):
        return [self.t0 + .8, self.ta + .4, self.t1 - .3]


class Lame(Plan):
    """La lame tombe du plafond de la cellule comme une guillotine : les dormeuses ouvrent les yeux, la paroi craque, puis le sac éclate."""
    debut, transition = "indice1:mais-0.10", ("fondu", .24)

    def preparer(self):
        v = self.v
        self.T, self.e = tissu_(), alliinase_()
        self.tl, self.tc, self.tb = v("indice1:lame"), v("indice1:casse") + .10, v("indice1:cède") + .02
        self.la = coin_acier(300, 1700)
        r = np.random.default_rng(3)
        self.b = [(TAU * (i + r.uniform(-.2, .2)) / 12, float(r.uniform(0, TAU)), float(r.uniform(.62, .95))) for i in range(12)]
        self.E = [(-.38, -.10, .95, 0.0), (.40, -.02, 1.0, 1.9), (-.05, .48, .86, 3.7)]
        self.ec = []                                                                                 # éclats de paroi et de membrane
        for i in range(26):
            c = [("D8C0F4", "8260C4"), ("B890F0", "5A34A8"), ("F0DCFF", "A880E0")][i % 3]
            n = int(r.integers(5, 8))
            d = Dessin(140, 140)
            A = np.sort(r.uniform(0, TAU, n))
            d.ligne([(70 + r.uniform(26, 62) * math.cos(a), 70 + r.uniform(26, 62) * math.sin(a)) for a in A], True).plein()
            self.ec.append((decoupe(d.alpha(), *c, bord=("FFFFFF", .8, 3), ombre=(0, 6, 8, .45), relief=.35), float(r.uniform(-2.9, -.25)), float(r.uniform(420, 1150)), float(r.uniform(-7, 7)), float(r.uniform(.5, 1.15)), float(r.uniform(0, TAU))))
        self.br = Brouillard(240, 9, "E8D0FF", 1.1, (200, 1000), 2.2, 320, (1.6, 6), 18)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        T = self.T
        c1, c2 = t - self.tc, t - self.tb
        s = (16 * math.exp(-7 * c1) * math.sin(60 * c1) if c1 > 0 else 0) + (20 * math.exp(-7 * c2) * math.sin(66 * c2) if c2 > 0 else 0)
        cam = Camera(x=.6 * s, y=s - 20 * u, z=mix(.10, .36, u), rot=.02 * math.sin(2 * t), cy=930)
        img = recadrer(T.fd, 1.14 + .06 * u, 540, 940)
        T.pt.poser(img, cam, t, .9)
        T.L[0].poser(img, cam)
        cx, cy, k = cam.point(540, 900, 1.55)
        halo(img, cx, cy, 620, "B890FF", .34)
        T.L[1].poser(img, cam)
        a, b = 300 * k, 392 * k
        # la pointe : elle fait son entrée, casse le plafond, appuie sur le sac, puis passe
        ty = -160 + 250 * sortie(sat((t - self.tl + .34) / .34), 2) - 60 * doux(sat((t - self.tc + .22) / .14))
        ty = mix(ty, cy - b * .98, sat((t - self.tc + .06) / .09) ** 2)
        ty = mix(ty, cy - b * .52, doux(sat((t - self.tc - .16) / max(self.tb - self.tc - .18, .2))))
        ty = mix(ty, cy + b * 1.30, sortie(sat(c2 / .34), 2))
        ev = pas(self.tl - .30, self.tl - .05, t)
        g = ressort(max(c2, 0) / .8, 1.2, 4) if c2 > 0 else 0
        for th, ph, e in self.b:                                                                     # billes jaunes : elles se ruent dans la brèche
            x, y = cx + 1.28 * a * math.cos(th) + 12 * math.sin(1.7 * t + ph), cy + 1.24 * b * math.sin(th) + 12 * math.cos(1.5 * t + ph)
            f = pas(.04, .55, c2)
            x, y = mix(x, cx + .62 * a * math.cos(th + .5), f), mix(y, cy + .60 * b * math.sin(th + .5), f)
            poser_libre(img, bille_("soufre"), x, y, .84 * e * k, .5 * math.sin(t + ph))
        for i, (ex, ey, e, ph) in enumerate(self.E):
            d = 1 if ex > 0 else -1
            p = sat((t - self.tc) / max(self.tb - self.tc, .2)) * (c2 < 0) + (c2 >= 0)
            X, Y_ = cx + (ex + d * (.05 * p + .36 * g)) * a + 4 * math.sin(40 * t + ph) * ev * (c2 < 0), cy + (ey + .05 * p + .10 * g * (1 if ey > 0 else -1)) * b
            self.e.poser(img, X, Y_, t, .90 * e * k, .25 * d * g + .1 * math.sin(.7 * t + ph), mix(.05, 1, ev), (-.5 * ex, -1 + 1.2 * g), "dort" if ev < .4 else "o" if c2 < .25 else "rire", ph, clin=False)
        if c2 < 0:                                                                                   # le sac, creusé par la pointe
            P = []
            z = max(ty - (cy - b), 0) / b
            for i in range(48):
                th = TAU * i / 48
                q = 1 + .018 * math.sin(3 * th + 1.3 * t) + .05 * z * abs(math.cos(th))
                x, y = cx + a * q * math.cos(th), cy + b * q * math.sin(th)
                if math.sin(th) < 0:
                    dx = (x - cx) / a
                    y = max(y, cy - b + (ty + 12 - (cy - b)) * math.exp(-(dx / .30) ** 2)) if z > 0 else y
                P.append((x, y))
            membrane(img, P, t, .26)
        # la lame et son ombre
        D.faisceau(img, 540, -300, 540, 1500, 300, 520, "E8F4FF", .20 * pas(self.tl - .3, self.tl, t), t, 4)
        N.voile(img, bande_verticale(540, 190), col("0A0420"), .45 * pas(self.tl - .4, self.tl, t) * (c1 < .5))
        poser_libre(img, self.la, 540 + .4 * s, ty + 6, 1.0, 0, 1, ay=1.0)
        halo(img, 540, ty, 130, "FFFFFF", .55 * pas(self.tl - .2, self.tl, t))
        g1 = 46 * ressort(max(c1, 0) / .7, 1.4, 6) if c1 > 0 else 0
        g2 = 60 * ressort(max(c2, 0) / .8, 1.2, 5) if c2 > 0 else 0
        if g1 > .5:                                                                                  # la paroi s'ouvre par le haut, puis la cellule est coupée en deux
            for q, d in zip(T.moi, (-1, 1)):
                q.poser(img, cam, dx=d * g2, rot=d * g1 / 1400)
            poser_libre(img, self.la, 540 + .4 * s, ty + 6, 1.0, 0, pas(0, .05, c1), 1 - 1, ay=1.0)
        else:
            T.L[2].poser(img, cam)
        for (tx, a0, vv, vr, e, ph), i in zip(self.ec, range(99)):                                   # le plafond vole en éclats, puis le sac
            c = c1 if i % 2 else c2
            if 0 < c < 1.3:
                y0 = (cam.point(540, 200, 1.0)[1] if i % 2 else cy - .5 * b)
                x = 540 + math.cos(a0) * vv * c * (1 - .28 * c) + 60 * math.cos(ph)
                y = y0 + math.sin(a0) * vv * c * .8 + 1100 * c * c
                poser_libre(img, tx, x, y, e, ph + vr * c, 1 - pas(.9, 1.3, c))
        if c2 > 0:
            self.br.poser(img, 540, cy - .2 * b, c2, .8, 1.0, .10)
            halo(img, cx, cy, 560, "F0E0FF", .55 * math.exp(-7 * c2))
        eclat(img, .84, .34)
        coins_sombres(img, .32)
        return img

    def moments(self):
        return [self.tl, self.tc + .10, self.tb - .05, self.tb + .16]


class Choc(Plan):
    """Les deux se cherchent, se voient, se percutent : la bille jaune se loge dans la poche de l'enzyme violette."""
    debut, transition = "indice1:et#2-0.06", ("fondu", .24)

    def preparer(self):
        self.tr = self.v("indice1:rencontrent") + .12
        self.e = alliinase_(300)
        self.T = tissu_()
        r = np.random.default_rng(2)
        self.ot = [(float(r.uniform(40, 1040)), float(r.uniform(200, 1750)), float(r.uniform(.5, 1.0)), float(r.uniform(0, TAU)), int(r.integers(0, 2))) for _ in range(13)]
        self.fl = (floutex(bille_("soufre"), 5), floutex(alliinase_().t, 6))
        self.br = Brouillard(260, 4, "FFF0A0", 3.0, (300, 1500), 3.0, 120, (1.6, 6), 20, .06)

    def image(self, t):
        u, c = self.u(t), t - self.tr
        s = 18 * math.exp(-8 * c) * math.sin(64 * c) if c > 0 else 0
        img = recadrer(self.T.fd, 1.2 + .1 * u, 540 + s, 900 + .6 * s)
        K.lueur_mouvante(img, t, "C8A0FF", .16)
        for x, y, e, ph, g in self.ot:
            poser_libre(img, self.fl[g], x + 30 * math.sin(.8 * t + ph) - 120 * u, y + 24 * math.cos(.7 * t + ph), e * (1.1 if g else 1.4), .4 * math.sin(.6 * t + ph), .55)
        for i in range(18):                                                                          # lignes de vitesse
            a = TAU * i / 18
            if c < 0:
                break
            f = sortie(sat(c / .5))
        a = doux(sat((t - self.t0) / max(self.tr - self.t0, .2))) ** 1.9
        r = ressort(max(c, 0) / .9, 1.0, 5) if c > 0 else 0
        xe, xb = mix(150, 430, a) - 24 * math.exp(-6 * max(c, 0)) * (c > 0), mix(1120, 745, a)
        if c > 0:
            xb = mix(745, 668, min(c / .10, 1))
        ye, yb = 900 + 30 * math.sin(2.1 * t), mix(700, 900, a) + (30 * math.sin(2.1 * t)) * a
        halo(img, mix(xe, xb, .6), 890, 620, "F0D8FF", .30)
        if c > 0:
            e = .7 + .95 * sortie(min(c / .18, 1)) - .25 * pas(.25, .6, c)
            poser_libre(img, etoile_choc(), 625, 885, 1.10 * e, .3 * c, 1 - pas(.30, .50, c))
        self.e.poser(img, xe, ye, t, 1.06 * (1 + .10 * math.exp(-7 * c) * math.sin(30 * c) * (c > 0)), .05 * math.sin(3 * t) - .10 * (1 - a), 1.0, (1, -.3 * (1 - a)), "o" if c < 0 else "rire", 0, clin=False)
        for j in range(3):                                                                           # traînée de la bille
            if c < 0:
                poser_libre(img, bille_("soufre", 120), xb + 46 * (j + 1) * a, yb - 10 * j, 1.02 - .12 * j, .4 + 2 * t, .30 - .08 * j)
        poser_libre(img, bille_("soufre", 120), xb, yb, 1.06, .5 * math.sin(2 * t) * (c < 0) + 2 * t * (c < 0), 1)
        if c > 0:
            self.br.poser(img, 640, 890, c, .7, 1.0, .06)
            halo(img, 640, 890, 520, "FFF6D0", .8 * math.exp(-8 * c))
        eclat(img, .84, .36)
        coins_sombres(img, .30)
        return img

    def moments(self):
        return [self.tr - .2, self.tr + .08, self.t1 - .08]


# ================================================================ LE COUTEAU ET LA PRESSION
@functools.lru_cache(maxsize=1)
def tranches_():
    """Une tranche d'oignon en volume, de face puis couchée sur la planche : 9 images."""
    ro = C.Rondelle(260, .07)
    cam = Cam3D((0, 1.9, 5.0), (0, .55, 0), 1180, 540, 960)
    return [volume(lambda im: ro.rendre(im, cam, profondeurs(), (0, .62 * math.sin(a), 0), .70, C.rotation(a), (1.10, 1.08, 1.02)), 620, 620) for a in np.linspace(1.52, .03, 9)]


class Tranches(Plan):
    """Tchac, tchac, tchac : la lame descend, une tranche se détache et tombe vers nous, anneaux à plat. Le marmiton surveille son geste, la langue dehors."""
    debut, transition = "indice2:debut-0.10", ("fondu", .30)

    def preparer(self):
        v = self.v
        t = v("indice2:trancher") + .02
        self.T_ = [t - 1.02, t - .52, t]
        self.bg, self.m = cuisine_floue("matin", 230, 250, 1.5, 8), grand_marmiton()
        self.co, self.pl, self.pb = C.couteau(1180).tex, planche(1060, 250), plan_bois()
        self.br = Brouillard(150, 5, "F4FFD0", 1.0, (200, 800), 2.6, 300, (1.6, 4.6), 8)
        self.po = Poussieres(110, 6, (1, .9, .7), 2.8, 0, H, (5, -10))

    def image(self, t):
        u = self.u(t)
        img = recadrer(self.bg, 1.04 + .05 * u, 540, 820)
        c = max([t - q for q in self.T_ if t >= q] or [-1])
        s = 9 * math.exp(-12 * c) * math.sin(80 * c) if c >= 0 else 0
        x, y = 560 + 5 * math.sin(2 * t), 664 + .5 * s
        self.m.poser(img, x, y, t, .80, ouvert=.72, regard=(-.15 + .1 * math.sin(3 * t), 1.0), sourcil=-.15, bouche="applique", rot=.04 * math.sin(2.2 * t), clin=False)
        cam = Camera(z=.06 * u)
        self.pb.poser(img, cam, t, 1150 + s, 2.0, torchon=None)
        poser_libre(img, self.pl, 540, 1416 + s, 1.02, 0, 1)
        X, Y_ = 500, 1352 + s
        n = sum(t >= q for q in self.T_)
        halo(img, X, Y_ - 260, 520, "FFE8B0", .16)
        om = Dessin(420, 90)
        om.rond(210, 45, 170, 24).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 9), "3A1E10", **{**SEC, "opaque": .5}), X, Y_ + 2, 1.3)
        self.m.bras(img, x - 260, y + 206, X - 250, Y_ - 250, .80, sens=1)                            # la main qui tient l'oignon, en griffe
        poser_moitie(img, X, Y_, 0, 1.24 - .025 * n, .02 * math.sin(3 * t))
        # le couteau monte et descend
        h, r = 0.0, 0.0
        for q in self.T_:
            d = t - q
            b = cloche(d, -.34, -.11, -.10, 0) if d < 0 else 0
            h = max(h, b if d < 0 else 0)
            if 0 <= d < .30:
                h = max(h, pas(.05, .30, d) * (.9 if any(0 < z - t < .36 for z in self.T_) or True else 0))
        if t > self.T_[-1] + .05:
            h = pas(.05, .34, t - self.T_[-1])
        kx, ky, ra = X + 90 + 30 * h, Y_ - 30 - 440 * h, .02 + .15 * h
        hx, hy = kx + 560 * math.cos(ra) + 40, ky + 560 * math.sin(ra) - 70
        front = h < .5
        tr = tranches_()

        def tombe():
            for i, q in enumerate(self.T_):
                d = t - q - .03
                if d <= 0:
                    continue
                f = sat(d / .34) ** 1.7
                X1, Y1 = ((262, 1400), (764, 1392), (520, 1424))[i]
                j = int(round(f * 8))
                b = 8 * math.exp(-9 * max(d - .34, 0)) * abs(math.sin(18 * max(d - .34, 0))) if d > .34 else 0
                poser_libre(img, tr[j], mix(X, X1, f), mix(Y_ - 250, Y1 - 112, f ** 1.5) - b, mix(1.16, .92, f), 0, 1)
        couteau_ = lambda: self.m.bras(img, x + 260, y + 206, hx, hy, .80, sens=-1, objet=lambda im: poser_libre(im, self.co, kx, ky, 1.0, ra, 1, ax=.36, ay=.873))
        if front:
            tombe()
            couteau_()
        else:
            couteau_()
            tombe()
        for q in self.T_:
            self.br.poser(img, X + 60, Y_ - 260, t - q, .55, .9, .05)
        eclat(img, .88, .28)
        self.po.poser(img, Camera(), t, .8)
        return img

    def moments(self):
        return [self.T_[0] + .18, self.T_[1] + .06, self.T_[2] - .15, self.T_[2] + .25]


class Pression(Plan):
    """En coupe : la lame enfonce la peau de la couche, les cellules se tassent et leurs habitants aussi, l'aiguille file dans le rouge, puis la peau crève."""
    debut, transition = "indice2:en-0.14", ("traversee", .40, dict(cx=500, cy=1150, flash=.10))

    def preparer(self):
        v = self.v
        self.tp, self.ta = v("indice2:perce") + .14, v("indice2:appuyant") - .05
        self.fd = cuisine_floue("matin", 230, 300, 1.7, 15) * np.float32((.72, .58, .92)) + np.float32((.05, .0, .09))
        self.c, self.co, self.ma = Couche(graine=3), coin_acier(200, 2500, biseau=1000), Manometre()
        self.br = Brouillard(460, 3, "F4FFD0", .62, (600, 2300), 2.2, 220, (1.8, 7), 34, .9, (1.0, 2.2))
        self.po = Poussieres(130, 5, (1, .9, .95), 2.6, 0, H, (5, -10))
        self.e = alliinase_(100)
        self.tu = piece(360, 900, lambda d: d.courbe([(180, 20), (180, 240), (120, 420), (60, 620), (60, 880)]).trait(34), "F4BC78", "8A4E22", bord=("FFF0CC", .9, 4), ombre=(0, 9, 13, .5), relief=.4)
        r = np.random.default_rng(6)
        self.ha = [(x, y, float(r.uniform(.62, .86)), float(r.uniform(0, 6)), k % 3 != 1) for k, (x, y) in enumerate(((180, 1090), (430, 1100), (770, 1096), (1000, 1086), (300, 1290), (560, 1310), (880, 1290), (120, 1480), (440, 1500), (740, 1490), (1000, 1500)))]

    def champ(self, x, y, X, ys, e, g):
        """Déplacement des cellules sous la lame (même loi que Couche)."""
        d, p = abs(x - X), max(y - ys, 0)
        f = e * (.70 * math.exp(-d / 170) + .30 * math.exp(-(d / 323) ** 2)) * math.exp(-p / 430)
        return x + (1 if x >= X else -1) * g * math.exp(-max(p - e, 0) / 330) * math.exp(-max(d - g, 0) / 420), y + f, f

    def image(self, t):
        u, w = self.u(t), t - self.tp
        img = recadrer(self.fd, 1.05 + .06 * u, 540, 900)
        p = doux((t - self.ta) / max(self.tp - self.ta, .4))
        x, ys = 560, 930
        e = 215 * p if w < 0 else 215 * (.30 + .70 * math.exp(-w * 6) * math.cos(w * 22))
        g = 0 if w < 0 else 70 * sortie(w / .35, 2.5)
        tr = (3 + 5 * p) * math.sin(t * 47) * p if w < 0 else 11 * math.exp(-w * 7) * math.sin(w * 60)
        halo(img, x, 760, 620, "F0B8D8", .24)
        self.c.poser(img, x + tr, ys, e, g, dx=14 * math.sin(t * .5), lum=mix(np.ones(3), np.array([1.14, .90, .98]), p * (w < 0) + (w >= 0) * math.exp(-4 * max(w, 0))))
        q = (p if w < 0 else .25) ** 1.2
        for X0, Y0, ec, ph, viol in self.ha:                                                         # habitants des cellules
            X, Y_, f = self.champ(X0 + 14 * math.sin(t * .5) * 0, Y0, x, ys, e, g)
            f /= 215
            X += tr * .5 + 3 * q * math.sin(50 * t + ph)
            if viol:
                self.e.poser(img, X, Y_, t, ec * .80 * (1 - .20 * f), .1 * math.sin(t + ph), mix(.55, 1, q), (np.sign(x - X0) * .5 * q, -.9 * q), "mord" if q < .35 else "o", ph, clin=q < .3)
            else:
                poser_libre(img, bille_("soufre"), X, Y_, ec * .74 * (1 - .15 * f), .4 * math.sin(t + ph))
        yb = ys + e if w < 0 else ys + 215 + 640 * w ** 1.1 * (w < .5) + (w >= .5) * (640 * .5 ** 1.1 + 60 * (w - .5))
        h = self.co.shape[0]
        if w < 0 and p > .02:                                                                        # ondes de pression
            d = Dessin(W // 2, H // 2)
            for j in range(6):
                z = (t * .85 + j / 6) % 1.0
                R = (70 + 360 * (1 - z)) * (1 - .25 * p)
                d.c.set_source_rgba(1, 1, 1, min(z * 1.4, 1) * min((1 - z) * 6, 1) * p)
                d.c.new_sub_path()
                d.c.arc((x + tr) / 2, (yb + 34) / 2, R / 2, .16 * math.pi, .84 * math.pi)
                d.trait(1.6 + 2.6 * z)
            m = d.alpha()
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("FF6A9A"), 1.5, True)
            N.ajouter(img, m[..., None] * col("FFE0E8"), .8, True)
            halo(img, x, yb + 120, 340, "FF5A8A", .60 * p ** 1.5)
        poser_libre(img, self.co, x + tr, yb, 1.0, 0, 1, ay=(h - 16) / h)
        # le manomètre et son tube
        mx, my = 842 + tr * .6, 560 + tr * .5
        poser_libre(img, self.tu, 820, 660, 1.0, 0, 1, ay=.02, ax=.5)
        self.ma.poser(img, mx, my, p * 1.02 if w < 0 else mix(1.0, .12, pas(.05, .55, w) ) + .10 * math.exp(-5 * w) * math.sin(40 * w), t, .98 * (1 + .03 * p * math.sin(40 * t)), pas(0, .04, w))
        if w > 0:
            halo(img, x, ys + 40, 460, "F0FFC0", .5 * math.exp(-w * 6))
            for dx, k, pt in ((-50, 1.0, .8), (50, .94, .5)):
                self.br.poser(img, x + dx, ys + 6, w * k, .60, 1.05, .05, part=pt)
            gerbe(img, x, ys - 10, w, 30, 4, 1250, .62)
        eclat(img, .82, .36)
        self.po.poser(img, Camera(), t, .7)
        coins_sombres(img, .24)
        return img

    def textes(self, img, t):
        schema(img, t, self.t0 + .2, self.t1)

    def moments(self):
        return [self.ta + .5, self.tp - .12, self.tp + .10, self.tp + .5, self.t1 - .1]


class Jaillit(Plan):
    """Vu de la cuisine : le brouillard jaillit de l'oignon comme un geyser, décoiffe le marmiton et emporte sa toque."""
    debut, transition = "indice2:un-0.10", ("fondu", .26)

    def preparer(self):
        v = self.v
        self.tj = v("indice2:brouillard") - .02
        self.bg, self.m = cuisine_floue("matin", 230, 210, 1.35, 7), grand_marmiton()
        self.co, self.pl, self.pb = C.couteau(900).tex, planche(1000, 250), plan_bois()
        self.br = [Brouillard(460, 11, "F4FFD0", .30, (1100, 3600), 1.6, 120, (1.8, 7), 30, .9, (1.1, 2.2)), Brouillard(460, 12, "E8FFB8", .46, (800, 3000), 1.7, 120, (1.6, 6), 22, 1.0, (1.1, 2.2))]
        r = np.random.default_rng(6)
        self.tr = [(float(r.uniform(160, 920)), float(r.uniform(0, 1)), float(r.uniform(.8, 1.6)), float(r.uniform(90, 300)), float(r.uniform(.8, 2.6))) for _ in range(44)]

    def image(self, t):
        u, w = self.u(t), t - self.tj
        g = pas(0, .22, w)
        s = 8 * g * math.sin(52 * t)
        img = recadrer(self.bg, 1.03 + .06 * u, 560, 800 + .5 * s)
        x, y = 500 + .8 * s, 700 - 34 * g
        e = sortie(sat((w - .10) / 1.0), 2.2)
        tq = (250 * e, -430 * e - 30 * math.sin(6 * t) * e, 1.5 * e)
        self.m.poser(img, x, y, t, .80, ouvert=mix(1.1, .28, g), regard=(0, .6), sourcil=mix(.9, -.8, g), bouche="o" if g < .5 else "grimace", rot=-.10 * g + .02 * math.sin(31 * t) * g, clin=False, toque=tq)
        cam = Camera(z=.05 * u)
        self.pb.poser(img, cam, t, 1180 + .4 * s, 2.0, torchon=None)
        poser_libre(img, self.pl, 520, 1400 + .4 * s, 1.0, 0, 1)
        X, Y_ = 500, 1400 + .4 * s
        om = Dessin(420, 90)
        om.rond(210, 45, 170, 24).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 9), "3A1E10", **{**SEC, "opaque": .5}), X, Y_ + 2, 1.25)
        poser_moitie(img, X - 14, Y_, 0, 1.27, -.03)
        hx, hy, ra = 940, 1330, .06
        self.m.bras(img, x + 250, y + 200, hx, hy, .78, sens=-1, objet=lambda im: poser_libre(im, self.co, hx - 440, hy - 60, 1.0, ra, 1, ax=.36, ay=.873))
        poser_moitie(img, X + 14, Y_ + 6, -1e-6, 1.27, .03)
        self.m.bras(img, x - 250, y + 200, mix(286, 150, g), mix(Y_ - 210, 640, g), .78, sens=mix(1, 1, g))
        y0 = Y_ - 420
        halo(img, X, y0 - 60, 520, "F0FFB0", .30 * g)
        d = Dessin(W // 2, H // 2)                                                                   # traits de vitesse
        for q, p0, v_, L, ep in self.tr:
            f = (p0 + 1.9 * t * v_) % 1
            yy = y0 - 1250 * f
            d.c.set_source_rgba(1, 1, 1, .8 * g * math.sin(math.pi * f))
            xx = X + (q - 540) * (.18 + .9 * f)
            d.ligne([(xx / 2, yy / 2), ((xx - (q - 540) * .10) / 2, (yy + L) / 2)]).trait(ep)
        N.ajouter(img, d.alpha()[..., None] * col("F0FFD0"), .55, True)
        for k in range(4):
            self.br[k % 2].poser(img, X, y0 + 6, w - .42 * k, .50, 1.0, .05)
        for k in range(3):
            gerbe(img, X, y0 + 6, w - .30 * k, 26, 7 + k, 1700, .50)
        halo(img, X, y0, 130, "FAFFE0", .35 * g)
        eclat(img, .86, .32)
        return img

    def moments(self):
        return [self.tj + .15, self.tj + .5, self.t1 - .1]


class Vitesse(Plan):
    """Sur l'autoroute : les gouttelettes, lancées à 144 km/h, doublent une voiture qui roule à la limite, 130. (40 m/s x 3,6 = 144 km/h.)"""
    debut, transition = "indice2:jusquà-0.10", ("fondu", .28)

    def preparer(self):
        v = self.v
        self.t40 = v("indice2:40")
        self.vo = voiture()
        r = np.random.default_rng(9)
        self.fd = fond([(0, "2A5AA8"), (.30, "7AB8E8"), (.52, "FFE0B0"), (.60, "FFD09A"), (1, "3A3A48")])
        halo(self.fd, 800, 760, 520, "FFF0C0", .8)
        self.so = D.soleil(92, "FFF6D0", "FFC24A")
        self.nu = [(D.banc_nuages(420, 74, "FFFFFF", "DCE8F4", 3 + k), float(r.uniform(0, 1700)), y, v_) for k, (y, v_) in enumerate(((520, 30), (430, 46), (620, 60)))]
        self.co = []
        for k, (c, y, z) in enumerate((("8AB4D0", 900, 120), ("6AA88A", 960, 300), ("3E8A5E", 1020, 620))):
            t, yy = D.colline(2600, 420, 520, 46, 4 + k, 3.2, "colline", c, melange(c, "0E2A3A", .4), plantes=lambda d, yc, k=k: [V.arbre(d, x, yc[int(x)], h_, 3 + int(x) % 9, e) for x, h_, e in
                              [(float(q), float(r.uniform(60, 120) * (1 + .5 * k)), ("pin", "chene")[int(q) % 2]) for q in r.uniform(60, 2540, 9 + 3 * k)]], bord=("F4FFE0", .5, 3))
            self.co.append((t, y, z))
        # la route
        w = 2400
        t = piece(w, 900, lambda d: (d.c.rectangle(0, 40, w, 860), d.plein()), "5E6472", "2E323E", bord=("C8D0DC", .7, 5), ombre=None, relief=.1)
        t = C.grain_matiere(t, .20, .03, 5)
        self.ro = sur(t, piece(w, 900, lambda d: (d.c.rectangle(0, 78, w, 14), d.plein()), "F4F6FA", "D0D6E0", ombre=None))
        self.ti = piece(300, 50, lambda d: d.ligne([(30, 12), (286, 12), (270, 38), (14, 38)], True).plein(), "FFFFFF", "D8DEE8", ombre=None)
        g = piece(500, 150, lambda d: [(d.c.rectangle(x, 50, 18, 96), d.plein()) for x in (60, 310)], "9AA4B2", "5A6472", ombre=(0, 5, 6, .4))
        self.gl = sur(g, piece(500, 150, lambda d: (d.c.rectangle(0, 30, 500, 44), d.plein()), "E4EAF2", "98A4B4", bord=("FFFFFF", .9, 3), ombre=(0, 7, 8, .4), relief=.4))
        # panneau rond 130 au bord de la route, compteur de laiton au premier plan
        p = piece(360, 640, lambda d: (d.c.rectangle(170, 300, 22, 330), d.plein()), "C8D0DA", "7A8694", ombre=(0, 5, 7, .4))
        p = sur(p, piece(360, 640, lambda d: d.rond(180, 180, 156).plein(), "F0443A", "A81E22", bord=("FFFFFF", .9, 4), ombre=(0, 10, 14, .5), relief=.3))
        self.pa = sur(p, piece(360, 640, lambda d: d.rond(180, 180, 114).plein(), "FFFFFF", "E4E8EE", ombre=(0, 3, 5, .3)))
        R = 232
        q = 2 * R + 190
        c = q / 2
        self.A = lambda v_: 2.36 + (v_ / 180) * 4.70                                                 # angle de l'aiguille pour une vitesse
        p = piece(q, q, lambda d: d.rond(c, c, R + 24).plein(), "F4CC78", "96642A", bord=("FFF4CC", 1, 5), ombre=(0, 16, 24, .6), relief=.4)
        p = sur(p, piece(q, q, lambda d: d.rond(c, c, R).plein(), "2E3546", "141823", ombre=(0, 5, 8, .3), relief=.15))
        p = sur(p, piece(q, q, lambda d: (d.c.new_sub_path(), d.c.arc(c, c, R * .93, self.A(130), self.A(180)), d.trait(R * .05)), "F0503E", "A82A22", ombre=None))
        p = sur(p, piece(q, q, lambda d: [d.ligne([(c + R * (.84 if k % 2 == 0 else .88) * math.cos(a_), c + R * (.84 if k % 2 == 0 else .88) * math.sin(a_)), (c + R * .96 * math.cos(a_), c + R * .96 * math.sin(a_))]).trait(7 if k % 2 == 0 else 4) for k, a_ in enumerate(self.A(z) for z in range(0, 181, 10))], "FFF8E4", **SEC))
        self.cad = p
        self.aig = piece(q, 70, lambda d: d.ligne([(c - R * .18, 27), (c + R * .76, 33), (c + R * .76, 37), (c - R * .18, 43)], True).plein(), "FF7A4A", "C83A1E", ombre=(0, 6, 7, .5), bord=("FFE0C8", .9, 2))
        self.cap = piece(110, 110, lambda d: d.rond(55, 55, 30).plein(), "F4CC78", "96642A", bord=("FFF4CC", 1, 3), ombre=(0, 4, 5, .5), relief=.4)
        d = Dessin(1500, 420)
        for i in range(150):
            x0 = float(r.uniform(20, 1480))
            h_ = float(r.uniform(120, 300))
            d.courbe([(x0 - 7, 419), (x0 + r.uniform(-10, 10), 419 - h_ * .6), (x0 + r.uniform(-50, 50), 419 - h_), (x0 + 8, 419 - h_ * .55), (x0 + 9, 419)], True, .5).plein()
        F_ = [(float(r.uniform(60, 1440)), float(r.uniform(90, 250))) for _ in range(13)]
        for x0, y0 in F_:
            d.courbe([(x0 - 4, 419), (x0 + 9, (y0 + 419) / 2), (x0, y0), (x0 + 4, y0), (x0 + 16, (y0 + 419) / 2), (x0 + 5, 419)], True, .8).plein()
        g = decoupe(d.alpha(), "7AB85A", "24563A", bord=("E8FFC8", .6, 3), ombre=(0, 6, 8, .4), relief=.3)
        g = sur(g, piece(1500, 420, lambda q: [q.courbe([(x, y - 30), (x + 34, y - 18), (x + 30, y + 16), (x, y + 24), (x - 30, y + 16), (x - 34, y - 18)], True, .9).plein() for x, y in F_], "F4543E", "A81E22", bord=("FFD0C0", .8, 3), ombre=(0, 5, 6, .4), relief=.4))
        self.he = cv2.GaussianBlur(sur(g, piece(1500, 420, lambda q: [q.rond(x, y, 9).plein() for x, y in F_], "2A1418", **SEC)), (0, 0), sigmaX=9, sigmaY=2.5)
        self.go = [((i * .618) % 1, 1080 + 330 * ((i * .381) % 1), float(r.uniform(.42, .95)), float(r.uniform(.85, 1.3)), float(r.uniform(0, TAU))) for i in range(20)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        x = 2300 * w                                                                                 # défilement de la route
        s = 4 * math.sin(41 * t)
        img = self.fd.copy()
        poser_libre(img, self.so, 800, 740, 1.0, .1 * t)
        for tx, x0, y, v_ in self.nu:
            poser_libre(img, tx, (x0 - v_ * 4 * w) % 1700 - 300, y, .9)
        for tx, y, v_ in self.co:
            l = tx.shape[1]
            q = (v_ * 1.6 * w) % (l - W - 40)
            N.poser(img, tx, [[1, 0, -q - 10], [0, 1, y - 260]], 1)
        for i in range(4):                                                                           # glissière
            poser_libre(img, self.gl, (i * 498 - x * .80) % 1992 - 300, 1090, 1.0)
        poser_libre(img, self.ro, 540, 1130, 1.0, 0, 1, ay=.0)
        xp, _ = self.etat(t)                                                                         # le panneau 130 passe
        if -400 < xp < 1500:
            poser_libre(img, self.pa, xp, 1146, .86, 0, 1, ay=.98)
            self.chiffres(img, t, True)
        for i in range(5):
            X = (i * 560 - x) % 2800 - 300
            poser_libre(img, self.ti, X, 1500, 1.1)
        tx, ro, R_ = self.vo
        xv, yv = 470 - 60 * u + 6 * math.sin(3 * t), 1330 + .5 * s
        om = Dessin(620, 80)
        om.rond(310, 40, 280, 22).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 8), "14161E", **{**SEC, "opaque": .55}), xv, yv + 112, 1.0)
        for p, y, e, v_, ph in self.go:                                                              # celles de derrière
            if y < 1290:
                self._goutte(img, p, y, e, v_, ph, t)
        poser_libre(img, tx, xv, yv, 1.0, .006 * math.sin(23 * t))
        for dx, dy in R_:
            poser_libre(img, ro, xv + dx, yv + dy, 1.0, 26 * t)
        for p, y, e, v_, ph in self.go:
            if y >= 1290:
                self._goutte(img, p, y, e, v_, ph, t)
        d = Dessin(W // 2, H // 2)                                                                   # filets de vitesse
        for i in range(26):
            f = ((i * .377) % 1 - 2.2 * w * (.8 + .5 * ((i * .61) % 1))) % 1
            y = 1160 + 620 * ((i * .7548) % 1)
            d.c.set_source_rgba(1, 1, 1, .5)
            d.ligne([(620 * f - 40, y / 2), (620 * f - 40 + 60 + 70 * ((i * .29) % 1), y / 2)]).trait(1.4)
        N.ajouter(img, d.alpha()[..., None] * col("FFFFFF"), .45, True)
        for i in range(2):                                                                           # talus flou, tout près, qui file
            X = (i * 1700 - 1.55 * x) % 3400 - 1250
            poser_libre(img, self.he, X, 1960 + 5 * math.sin(3 * t + i), 1.15, 0, 1, ay=1)
        n = self.etat(t)[1]
        tr = .8 * math.sin(50 * t)
        poser_libre(img, self.cad, 540 + tr, 486, 1.0, 0, 1)
        halo(img, 540, 486, 250, "D8FF7A", .20)
        self.chiffres(img, t, False)
        poser_libre(img, self.aig, 540 + tr, 486, 1.0, self.A(n) + .012 * math.sin(47 * t), 1)
        poser_libre(img, self.cap, 540 + tr, 486, 1.0)
        eclat(img, .86, .30)
        return img

    def _goutte(self, img, p, y, e, v_, ph, t):
        f = (p + .95 * t * v_) % 1
        X, Y_ = -200 + 1500 * f, y + 14 * math.sin(3 * t + ph)
        d = np.linspace(0, 1, 9)[:, None]
        N.semer(img, np.column_stack([X - 50 * e - 190 * e * d[:, 0], np.full(9, Y_), (17 * e * (1 - .8 * d[:, 0])), np.full(9, .96), np.full(9, 1.0), np.full(9, .74), .26 * (1 - d[:, 0])]).astype(np.float32), 0)
        poser_libre(img, perle(), X, Y_, 1.15 * e, .05 * math.sin(9 * t + ph), 1, sx=1.9)

    def etat(self, t):
        return 1500 - 1900 * max(t - self.t0 - .12, 0), 144 * sortie(sat((t - self.t40 + .36) / .66), 2)

    def textes(self, img, t):
        if Y.A_SEC[0]:
            self.chiffres(img, t, True)
            self.chiffres(img, t, False)

    def chiffres(self, img, t, panneau):
        """Peints sur le panneau de la route et sur le cadran : ils appartiennent à l'image."""
        xp, n = self.etat(t)
        if not panneau:
            for v_ in (50, 90, 130):
                a = self.A(v_)
                Y.ecrire(img, f"{v_}", 540 + 232 * .68 * math.cos(a), 486 + 232 * .68 * math.sin(a) + 12, "corps", 34, "FFB49A" if v_ == 130 else "FFF8E4", 1, 0, .1, align=0)
            Y.ecrire(img, f"{int(round(n))} km/h", 540, 640, "noir", 62, "D8FF5A", 1, 0, .4, align=0)
        elif not Y.A_SEC[0] or 220 < xp < 860:
            Y.ecrire(img, "130", xp, 1146 - .98 * 640 * .86 + 180 * .86 + 36, "noir", 100, "14161E", 1, 0, 0, align=0)

    def moments(self):
        return [self.t0 + .5, self.t40 + .3, self.t1 - .15]


# ================================================================ LA RÉACTION


class Atelier(Plan):
    """L'atelier de l'alliinase : elle happe une bille jaune, la mâche, et dépose sur le tapis une bille orange, l'acide sulfénique. Schémas simplifiés."""
    debut, transition = "revelation:debut-0.16", ("fondu", .40)

    def preparer(self):
        v = self.v
        self.T0 = v("revelation:lalliinase") + .12
        self.e, self.T, self.ta = alliinase_(300), tissu_(), Tapis()
        self.ro = [(engrenage(190, 14, "6A4AB0", "33206A"), 190, 1060, 1.0, 14, 0.0), (engrenage(130, 10, "8A64D0", "462C86"), 468, 1215, -1.0, 10, .12), (engrenage(250, 18, "553A98", "281856"), 905, 430, 1.0, 18, 0.0), (engrenage(150, 11, "7A56C0", "3C2678"), 560, 262, -1.0, 11, .18)]
        self.ro = [(cv2.GaussianBlur(g, (0, 0), 2.2), *q) for g, *q in self.ro]
        self.ets = [floutex(bille_("soufre", 120), 6), floutex(bille_("acide", 120), 6)]
        self.po = Poussieres(130, 9, (1, .9, .7), 2.6, 0, H, (4, -10))

    def image(self, t):
        u = self.u(t)
        img = recadrer(self.T.fd, 1.1 + .05 * u, 540, 900)
        K.lueur_mouvante(img, t, "D0A8FF", .16)
        for g, x, y, s, n, ph in self.ro:
            poser_libre(img, g, x - 20 * u, y, 1.0, ph + s * 7.0 * t / n, .85)
        p = t - self.T0
        k = math.floor(p + .45)                                                                      # numéro du tour en cours
        q = p - k
        yb = 1330
        self.ta.poser(img, yb, t, -300)
        r = -.50 + 1.15 * pas(.16, .46, q) - 1.15 * pas(.62, .88, q)
        ma = pas(0, .05, q) * (1 - pas(.44, .5, q))
        xe, ye = 400 + 5 * math.sin(40 * t) * ma, 800 + 10 * math.sin(2.2 * t) + 12 * ma * math.sin(26 * q)
        px, py = xe + 232 * math.cos(r), ye + 232 * math.sin(r)
        halo(img, xe, ye, 560, "C8A0FF", .30 + .25 * ma)
        for j in range(k + 1):                                                                       # billes orange déjà sur le tapis
            a = p - j - .50
            if a <= 0 or j < 0:
                continue
            if a < .22:
                continue
            xo = 742 - 300 * (a - .22)
            if xo < -90:
                continue
            b = 34 * math.exp(-7 * (a - .22)) * abs(math.sin(15 * (a - .22)))
            poser_libre(img, bille_("acide", 92), xo, yb - 128 - b, 1.0, -3.2 * (a - .22), 1)
        entrant = q < 0
        bouche = "mord" if ma > .3 else "o" if entrant else "rire"
        self.e.poser(img, xe, ye, t, 1.0 + .05 * ma * math.sin(30 * q), r, 1.0, (math.cos(r * 1.1) * .9, math.sin(r * 1.1) * 1.0), bouche, 0, (1 + .10 * ma,) * 3, clin=False)
        if entrant and p > -.6:                                                                      # la bille jaune arrive
            f = sat((q + .45) / .45) ** 1.6
            poser_libre(img, bille_("soufre", 92), mix(1180, px, f), mix(250, py, f) - 60 * math.sin(math.pi * f), 1.0, 3 * t, 1)
        elif 0 <= q < .50 and p > 0:                                                                 # dans la poche : elle change de couleur
            f = pas(.14, .40, q)
            e = 1 - .10 * ma * abs(math.sin(28 * q))
            poser_libre(img, bille_("soufre", 92), px, py, e, 6 * q, 1 - f)
            poser_libre(img, bille_("acide", 92), px, py, e, 6 * q, f)
            halo(img, px, py, 250, "FFC070", .75 * math.exp(-((q - .30) / .10) ** 2))
            for i in range(9):                                                                       # étincelles de papier
                a, d = TAU * i / 9 + k, 60 + 620 * max(q - .22, 0)
                if q > .22:
                    N.semer(img, np.float32([[px + d * math.cos(a), py + d * math.sin(a), 9 * (1 - (q - .22) / .30), 1, .86, .5, .9]]), 0)
        elif .50 <= q < .72 and p > 0:                                                               # elle tombe sur le tapis
            f = (q - .50) / .22
            poser_libre(img, bille_("acide", 92), mix(px, 742, f), mix(py, yb - 128, f ** 2), 1.0, 2 * f, 1)
        C.vapeur(img, xe - 130, ye - 190, 190, 420, t, .55, 3, 4, "F0DCFF", 34, .55)
        poser_libre(img, self.ets[0], 950 + 40 * math.sin(.8 * t), 1660, 1.5, t * .4, .7)
        poser_libre(img, self.ets[1], 120 + 30 * math.sin(.7 * t + 1), 1720, 1.7, -t * .3, .7)
        eclat(img, .84, .34)
        self.po.poser(img, Camera(), t, .8)
        coins_sombres(img, .28)
        return img

    def textes(self, img, t):
        schema(img, t, self.t0 + .3, self.t1)

    def moments(self):
        return [self.T0 - .15, self.T0 + .3, self.T0 + .75, self.T0 + 2.3]


class Japon(Plan):
    """Japon, 2002 : deux chercheurs à leur microscope, devant le mont Fuji ; dans le grand soleil rouge, comme au bout de la lentille, la deuxième enzyme, turquoise, ouvre les yeux."""
    debut, transition = "revelation:et-0.02", ("page", .55, {})

    def preparer(self):
        v = self.v
        self.td, self.ti, self.ta = v("revelation:deuxième"), v("revelation:identifiée"), v("revelation:2002")
        self.fd = fond([(0, "3A2A6A"), (.24, "A85A7E"), (.44, "F49A7A"), (.62, "FFD8A8"), (1, "F8E0C0")])
        d = Dessin(700, 700)
        d.rond(350, 350, 300).plein()
        self.so = C.grain_matiere(decoupe(d.alpha(), "F4563E", "B8221E", bord=("FFE0C0", .9, 7), ombre=(0, 8, 24, .35), relief=.2), .10, .008, 5)
        r = np.random.default_rng(7)
        # mont Fuji et sa neige
        w, h = 1700, 620
        C_ = [(0, 612), (260, 500), (480, 360), (650, 190), (740, 92), (800, 74), (850, 84), (905, 72), (960, 96), (1050, 196), (1220, 366), (1440, 502), (1700, 612)]
        t = piece(w, h, lambda d: d.courbe(C_ + [(1700, 619), (0, 619)], True, .5).plein(), "7A7AB8", "4A3A74", bord=("FFE8D8", .7, 4), ombre=(0, 6, 14, .35), relief=.25)
        t = C.grain_matiere(t, .14, .006, 4)
        self.fu = sur(t, piece(w, h, lambda d: d.courbe([(640, 200), (740, 92), (800, 74), (850, 84), (905, 72), (960, 96), (1062, 208), (1020, 236), (980, 200), (940, 262), (890, 206), (850, 282), (800, 214), (756, 266), (712, 204), (676, 240)], True, .3).plein(), "FFFFFF", "D4DCF4", bord=("FFFFFF", .8, 3), ombre=(0, 6, 8, .35)))
        self.nu = [(D.banc_nuages(620, 90, "FFF4E4", "F4C0A4", 40 + k), x, y, s) for k, (x, y, s) in enumerate(((130, 960, 1), (950, 1010, -1), (560, 1070, 1)))]
        self.va = C.seigaiha(1900, 420, 96, "D8ECF8", "2E5A9A", "FFFFFF")
        self.se = seconde_()
        # paillasse
        b = piece(1400, 620, lambda d: (d.c.rectangle(0, 30, 1400, 84), d.plein()), "F4D6A4", "B8844E", bord=("FFF6DC", .9, 5), ombre=(0, 14, 20, .55), relief=.3)
        f = piece(1400, 620, lambda d: (d.c.rectangle(0, 100, 1400, 520), d.plein()), "A83A38", "561820", bord=None, ombre=None, relief=.15)
        f = sur(f, piece(1400, 620, lambda d: [d.ligne([(70 + 430 * i, 150), (460 + 430 * i, 150), (460 + 430 * i, 560), (70 + 430 * i, 560)], True).plein() for i in range(3)], "C04A44", "6A2028", bord=("FFD0B8", .7, 4), ombre=(0, 8, 11, .5)))
        self.pa = sur(f, b)
        self.mi = microscope(470)
        self.s1, self.s2 = Savant(1.0, True), Savant(1.0, False, ("4A9A7A", "1E5444"))
        # branche de cerisier
        w, h = 760, 420
        g = piece(w, h, lambda d: ([d.courbe(P).trait(e) for P, e in (([(0, 40), (180, 90), (360, 96), (560, 170), (700, 230)], 17), ([(250, 94), (330, 180), (380, 260)], 9), ([(430, 118), (520, 90), (610, 96)], 8), ([(540, 164), (580, 250), (640, 300)], 7))]), "6A4434", "341C16", bord=("E8C8B0", .6, 3), ombre=(0, 7, 9, .4))
        F_ = [(float(x), float(y)) for x, y in ((90, 70), (180, 100), (250, 70), (300, 140), (350, 210), (384, 268), (400, 110), (470, 92), (540, 80), (616, 96), (520, 160), (570, 226), (600, 270), (650, 306), (640, 205), (700, 236), (440, 150), (210, 130), (330, 92), (590, 150))]
        for k, (x, y) in enumerate(F_):
            q = float(r.uniform(20, 31))
            a0 = float(r.uniform(0, TAU))
            g = sur(g, piece(w, h, lambda d: [d.rond(x + q * .62 * math.cos(a0 + TAU * i / 5), y + q * .62 * math.sin(a0 + TAU * i / 5), q * .50).plein() for i in range(5)], "FFE4EE", "F4A0BC", bord=("FFFFFF", .8, 2), ombre=(0, 4, 5, .35), relief=.3))
            g = sur(g, piece(w, h, lambda d: d.rond(x, y, q * .22).plein(), "F4C04A", **SEC))
        self.br = g
        self.pe = piece(44, 36, lambda d: d.courbe([(6, 18), (18, 6), (36, 10), (40, 20), (30, 31), (14, 29)], True, .9).plein(), "FFE8F0", "F4A8C0", bord=("FFFFFF", .8, 2), ombre=(0, 3, 4, .3), relief=.3)
        self.pt = [(float(r.uniform(0, 1)), float(r.uniform(-60, 1100)), float(r.uniform(.6, 1.3)), float(r.uniform(0, TAU))) for _ in range(30)]
        self.gr = D.banc_nuages(10, 10, "FFFFFF", "FFFFFF", 1) if False else None
        self.po = Poussieres(120, 5, (1, .9, .7), 2.6, 0, H, (5, -10))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        cam = Camera(x=mix(-26, 26, u), y=mix(14, -10, u), z=mix(0, .07, u))
        sx, sy, k = cam.point(540, 604, 7)
        halo(img, sx, sy, 640, "FFD0A0", .50)
        e = sortie(w / .9, 2.4)
        poser_libre(img, self.so, sx, sy + 200 * (1 - e), .93 * k, 0, 1)
        o = pas(self.ti - .15, self.ti + .25, t)
        ap = sortie((t - self.td + .10) / .55, 2.4)
        if ap > .01:
            g = 1 + .14 * math.exp(-6 * max(t - self.ti, 0)) * math.sin(22 * max(t - self.ti, 0))
            halo(img, sx, sy, 330, "9CFFF4", .55 * ap)
            self.se.poser(img, sx, sy + 200 * (1 - e) + 2 + 8 * math.sin(1.8 * t), t, 1.06 * ap * g, .12 * math.sin(.9 * t), o, (.3 * math.sin(1.2 * t), .5), "dort" if o < .4 else "rire" if t > self.ti + .5 else "o", 0, (1, 1, 1), min(ap * 1.5, 1), clin=o > .9)
        X, Y_, q = cam.point(560, 1330, 5)
        poser_libre(img, self.fu, X, Y_, q, 0, 1, ax=.5, ay=1)
        for i, (g, x, y, s) in enumerate(self.nu):
            X, Y_, q = cam.point(x + 26 * s * w, y, 4.2 - .4 * i)
            poser_libre(img, g, X, Y_, q)
        for i, (y, z) in enumerate(((1150, 3.0), (1226, 2.3))):
            X, Y_, q = cam.point(540 + (34, -40)[i] * math.sin(.9 * t + 1.7 * i), y + 9 * math.sin(1.5 * t + 1.3 * i), z)
            poser_libre(img, self.va, X, Y_, q, 0, 1, ay=0)
        X, Y_, q = cam.point(540, 1392, 1.5)
        j = pas(self.ti, self.ti + .3, t)
        sa = 14 * abs(math.sin(7.5 * (t - self.ti))) * j * (1 - pas(self.ti + 1.3, self.ti + 1.8, t))
        for m, x0, s in ((self.s1, 232, 1), (self.s2, 850, -1)):
            d = (s < 0)
            m.poser(img, x0 + 4 * math.sin(1.3 * t + d), 1156 + 3 * math.sin(2 * t + d), t, .98, ouvert=1.0, regard=(mix(.75 * s, .30 * s, j), mix(.6, -.95, j)), sourcil=mix(.1, .9, j), bouche="sourire" if j < .5 else "rire", rot=.03 * s * math.sin(1.5 * t), saut=sa * (1 if s > 0 else .6), toque=None, lunettes=0 if s < 0 else None)
        poser_libre(img, self.pa, X, Y_, q, 0, 1, ay=.05)
        poser_libre(img, self.mi, X + 4, Y_ + 34, 1.0, 0, 1, ay=1)
        D.faisceau(img, X - 20, Y_ - 400, sx, sy + 190, 24, 320, "C8FFF8", .34 * ap * (.85 + .15 * math.sin(9 * t)), t, 3)
        self.s1.bras(img, 232 + 150, 1156 + 122, X - 120, Y_ + 4, .98, sens=-1)
        self.s2.bras(img, 850 - 150, 1156 + 122, X + 150, Y_ + 4, .98, sens=1)
        ag = 12 * math.sin(11 * t) * j
        self.s1.bras(img, 232 - 146, 1156 + 122, mix(120, 62, j) + ag, mix(Y_ + 6, 872, j), .98, sens=1)
        self.s2.bras(img, 850 + 146, 1156 + 122, mix(980, 1022, j) + ag, mix(Y_ + 6, 872, j), .98, sens=-1)
        poser_libre(img, self.br, -30, 150, 1.06, .02 * math.sin(.9 * t), 1, ax=0, ay=.1)
        for p, x, z, ph in self.pt:                                                                  # pétales
            f = (p + .16 * t * z) % 1
            poser_libre(img, self.pe, x + 90 * math.sin(4 * f + ph) + 120 * f, -40 + 2000 * f, z, ph + 3 * t * z, 1, sx=.35 + .65 * abs(math.sin(2.4 * t + ph)))
        eclat(img, .86, .30)
        self.po.poser(img, cam, t, .8)
        return img

    def textes(self, img, t):
        mot(img, t, self.ta, self.t1, "2002", 560, 356, 150, "FFF8EA", nom="titre", voile="5A2A5E", force=.34)

    def moments(self):
        return [self.t0 + .7, self.ti - .1, self.ti + .4, self.ta + .5, self.t1 - .1]


@functools.lru_cache(maxsize=2)
def vilain_(R=150):
    return Vilain(R, nue=bille_("irritant", R, .90))


class Change(Plan):
    """La deuxième enzyme happe l'acide sulfénique : il en ressort vert acide, et de très mauvaise humeur. Schémas simplifiés."""
    debut, transition = "revelation:le-0.10", ("fondu", .28)

    def preparer(self):
        v = self.v
        self.tc = v("revelation:change") + .10
        self.e, self.vi = Enzyme(300, "4ADCD0", "0E6A74", 8), vilain_()
        self.fd = np.clip(tissu_().fd[..., [2, 1, 0]] * np.float32((.35, 1.5, .95)) + np.float32((.02, .05, .07)), 0, 1)
        self.ro = [(cv2.GaussianBlur(engrenage(R, n, "2E9A98", "0E4450"), (0, 0), 2.2), x, y, s, n) for R, n, x, y, s in ((230, 17, 180, 420, 1), (160, 12, 560, 300, -1), (210, 15, 940, 1210, 1))]
        self.ta = Tapis("3EA8A4", "0E4A54", ("D8FFF8", "7ACCC4"))

    def image(self, t):
        u, q = self.u(t), t - self.tc
        img = recadrer(self.fd, 1.1 + .06 * u, 540, 900)
        for g, x, y, s, n in self.ro:
            poser_libre(img, g, x, y, 1.0, s * 8 * t / n, .85)
        self.ta.poser(img, 1330, t, -260)
        ma = pas(0, .05, q) * (1 - pas(.30, .36, q))
        r = -.50 + .62 * pas(.10, .34, q)
        xe, ye = 392 + 5 * math.sin(40 * t) * ma, 830 + 10 * math.sin(2.2 * t)
        px, py = xe + 232 * math.cos(r), ye + 232 * math.sin(r)
        halo(img, xe, ye, 560, "9CFFF0", .30 + .25 * ma)
        self.e.poser(img, xe, ye, t, 1.0 + .05 * ma * math.sin(30 * q), r, 1.0, (.9, math.sin(r)), "mord" if ma > .3 else "o", 0, clin=False)
        if q < 0:
            f = sat((q + .42) / .42) ** 1.6
            poser_libre(img, bille_("acide", 92), mix(1180, px, f), mix(300, py, f) - 60 * math.sin(math.pi * f), 1.0, 3 * t, 1)
        else:
            f = pas(.10, .30, q)
            g = ressort(max(q - .34, 0) / .8, 1.1, 5) if q > .34 else 0
            X, Y_ = mix(px, 730, g), mix(py, 800, g)
            if f < 1:
                poser_libre(img, bille_("acide", 92), px, py, 1.0, 6 * q, 1 - f)
            e = mix(92 / 150, 1.62, g)
            self.vi.poser(img, X, Y_, t, e, mix(6 * q, .06 * math.sin(3 * t), pas(.30, .5, q)), (-.2, .3), f, 1.0 if q > .48 else 0.0)
            halo(img, px, py, 340, "E8FF8A", 1.0 * math.exp(-((q - .26) / .09) ** 2))
            for i in range(14):
                a, d = TAU * i / 14, 90 + 900 * max(q - .30, 0)
                if 0 < q - .30 < .5:
                    N.semer(img, np.float32([[X + d * math.cos(a), Y_ + d * math.sin(a), 11 * (1 - (q - .30) / .5), .92, 1, .45, .9]]), 0)
        eclat(img, .84, .34)
        coins_sombres(img, .28)
        return img

    def textes(self, img, t):
        schema(img, t, self.t0 + .2, self.t1)

    def moments(self):
        return [self.tc - .1, self.tc + .2, self.tc + .7]


class Coupable(Plan):
    """Photo d'identité judiciaire : l'irritant porte sa pancarte, « facteur lacrymal ». Flash ; la photo rejoint le tableau de l'enquête, reliée à l'oignon et au couteau."""
    debut, transition = "revelation:quon-0.06", ("fondu", .22)

    def preparer(self):
        v = self.v
        self.tf, self.tg = v("revelation:facteur"), v("revelation:lacrymal") + .30
        self.vi = vilain_()
        f = fond([(0, "B8C0C8"), (.6, "8A929E"), (1, "4A505C")])
        d = Dessin(W, H)
        for i in range(12):
            y = 250 + 110 * i
            d.ligne([(0, y), (W, y)]).trait(5 if i % 2 == 0 else 2.5)
        N.voile(f, d.alpha(), col("2A2E38"), .55)
        halo(f, 540, 820, 760, "FFFFFF", .30)
        self.mur = f
        self.pan = piece(900, 460, lambda d: d.ligne([(100, 100), (800, 100), (800, 360), (100, 360)], True).plein(), "2E333E", "14171E", bord=("FFFFFF", .8, 4), ombre=(0, 16, 22, .6), relief=.2)
        self.pan = sur(self.pan, piece(900, 460, lambda d: d.ligne([(118, 118), (782, 118), (782, 342), (118, 342)], True).trait(4), "F4ECD8", **{**SEC, "opaque": .8}))
        # le tableau de liège
        li = fond([(0, "C8965A"), (1, "9A6A38")])
        r = np.random.default_rng(3)
        g = np.float32(r.uniform(-1, 1, (H // 4, W // 4)))
        g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 1.1), (W, H), interpolation=cv2.INTER_CUBIC)
        li = np.clip(li * (1 + .55 * g[..., None]), 0, 1)
        self.li = li.astype(np.float32)
        ph = []
        for k in range(3):                                                                           # photos déjà épinglées : l'oignon, le couteau, l'œil en larmes
            p = piece(330, 390, lambda d: d.ligne([(20, 20), (310, 20), (310, 370), (20, 370)], True).plein(), "FFFFFF", "E4E0D4", ombre=(0, 9, 12, .5))
            p = sur(p, piece(330, 390, lambda d: d.ligne([(38, 38), (292, 38), (292, 300), (38, 300)], True).plein(), ("5A8A82", "6A5A8A", "C88A5A")[k], ("2A4A48", "2E2448", "8A4E2A")[k], ombre=None, bord=None))
            im = np.zeros((390, 330, 4), np.uint8)
            if k == 0:
                o = cv2.resize(oignons_()[0][1], None, fx=.36, fy=.36, interpolation=cv2.INTER_AREA)
            elif k == 1:
                o = cv2.resize(C.couteau(900).tex, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
            else:
                o = cv2.resize(goutte(), None, fx=2.3, fy=2.3, interpolation=cv2.INTER_CUBIC)
            y0, x0 = 170 - o.shape[0] // 2, 165 - o.shape[1] // 2
            im[max(y0, 0):y0 + o.shape[0], max(x0, 0):x0 + o.shape[1]] = o[max(-y0, 0):, max(-x0, 0):]
            ph.append(sur(p, im))
        self.ph = ph
        self.pun = piece(60, 60, lambda d: d.rond(30, 30, 17).plein(), "F4503E", "9A1A1E", bord=("FFD0C0", .9, 3), ombre=(0, 7, 8, .55), relief=.5)
        self.cadre = piece(820, 1020, lambda d: d.ligne([(80, 80), (740, 80), (740, 940), (80, 940)], True).plein(), "FFFFFF", "E8E4D8", ombre=(0, 14, 20, .55))

    def scene(self, t):
        img = self.mur.copy()
        a = .8 * math.sin(2 * t)
        om = bande_verticale(620, 210)
        N.voile(img, om, col("1A1E28"), .18)
        y = 760 + 5 * math.sin(2.2 * t)
        self.vi.poser(img, 540 + a, y, t, 1.95, .03 * math.sin(2.6 * t), (.55 * math.sin(2.2 * t), .1))
        d = Dessin(W // 2, H // 2)
        for s in (-1, 1):
            d.ligne([((540 + s * 170) / 2, (y + 150) / 2), ((540 + s * 300) / 2, 1054 / 2)]).trait(3)
        N.voile(img, d.alpha(), col("2A2018"), 1)
        poser_libre(img, self.pan, 540, 1160, 1.0, 0, 1)
        self.pancarte(img, t)
        eclat(img, .88, .24)
        return img

    def pancarte(self, img, t):
        op = pas(self.t0 + .1, self.t0 + .3, t)
        Y.ecrire(img, "FACTEUR", 540, 1142, "noir", 80, "FFF8EA", op, 3, .2, align=0)
        Y.ecrire(img, "LACRYMAL", 540, 1224, "noir", 80, "E4FF6A", op, 3, .2, align=0)

    def image(self, t):
        w = t - self.tg
        s = self.scene(t if w < 0 else self.tg)
        if w >= 0:                                                                                   # flash, puis la photo recule et se fixe au tableau
            z = doux(sat((w - .06) / .46))
            img = recadrer(self.li, mix(1.5, 1.0, z), 540, 900)
            L = [((212, 420), -.10), ((860, 400), .08), ((880, 1390), .10)]
            e = mix(1.0, .585, z)
            cx, cy, ro = 540, mix(960, 900, z), -.045 * z
            for (x, y), r in L:
                X, Y_ = 540 + (x - 540) * mix(1.9, 1, z), 900 + (y - 900) * mix(1.9, 1, z)
                poser_libre(img, self.ph[L.index(((x, y), r))], X, Y_, mix(1.7, 1.0, z), r, 1)
            M = np.float32([[e * math.cos(ro), -e * math.sin(ro), cx - e * (540 * math.cos(ro) - 830 * math.sin(ro))], [e * math.sin(ro), e * math.cos(ro), cy - e * (540 * math.sin(ro) + 830 * math.cos(ro))]])
            poser_libre(img, self.cadre, cx, cy + 46 * e, e * 1.66, ro, 1)
            m = np.zeros((H, W), np.float32)
            m[250:1410, 30:1050] = 1
            q = cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_AREA)
            m = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
            img[:] = img * (1 - m) + q * m
            f = pas(.5, 1.0, z)
            d = Dessin(W // 2, H // 2)
            top = (cx, cy - 830 * e * .74)
            for (x, y), r in L:
                X, Y_ = 540 + (x - 540) * mix(1.9, 1, z), 900 + (y - 900) * mix(1.9, 1, z) - 150
                d.ligne([(top[0] / 2, top[1] / 2), (mix(top[0], X, f) / 2, mix(top[1], Y_, f) / 2)]).trait(2.6)
            N.poser(img, decoupe(d.alpha(), "F0443A", "B81E22", ombre=(0, 3, 4, .5), relief=.2), [[2, 0, 0], [0, 2, 0]], 1)
            poser_libre(img, self.pun, *top, 1.1, 0, pas(.3, .5, z))
            for (x, y), r in L:
                X, Y_ = 540 + (x - 540) * mix(1.9, 1, z), 900 + (y - 900) * mix(1.9, 1, z) - 150
                poser_libre(img, self.pun, X, Y_, 1.0, 0, 1)
            img += .95 * math.exp(-w / .09)
            np.clip(img, 0, 1, out=img)
            return img
        return s

    def textes(self, img, t):
        if Y.A_SEC[0] and t < self.tg:
            self.pancarte(img, t)

    def moments(self):
        return [self.t0 + .3, self.tf + .1, self.tg + .12, self.tg + .6]


# ================================================================ L'ATTAQUE
class Montee(Plan):
    """La caméra monte avec les bulles vert acide : elles quittent l'oignon coupé, longent la veste, et débarquent sous le nez du marmiton."""
    debut, transition = "oeil:debut-0.12", ("fondu", .34)

    def preparer(self):
        v = self.v
        self.tm = v("oeil:monte")
        self.bg, self.m = cuisine_floue(), grand_marmiton()
        self.pl, self.pb, self.vi = planche(1000, 250), plan_bois(), vilain_()
        r = np.random.default_rng(3)
        self.g = [(x, d, e, float(r.uniform(0, TAU)), f) for x, d, e, f in ((330, .00, .50, 1), (700, .10, .58, 1), (520, .24, .44, 1), (240, .34, .36, 0), (820, .30, .40, 0), (600, .46, .34, 0), (420, .52, .38, 0), (760, .58, .30, 0), (300, .64, .32, 0))]
        self.po = Poussieres(120, 6, (.95, 1, .7), 2.8, 0, H, (5, -30))

    def image(self, t):
        w = t - self.t0
        D_ = self.t1 - self.t0
        c = doux(sat((w - .25) / (D_ - .45)))
        oy = 1050 * c
        img = recadrer(self.bg, 1.16, 540, 760 + 130 * (1 - c))
        N.voile(img, plein(), col("3A5A2A"), .14 * c)
        x, y = 540 + 4 * math.sin(1.4 * t), 346 + oy
        pr = pas(D_ - .75, D_ - .35, w)
        en = self.m.poser(img, x, y, t, 1.25, ouvert=mix(.9, 1.12, pr), regard=(.1 * math.sin(3 * t), mix(.9, .55, pr)), sourcil=mix(.1, .9, pr), bouche="sourire" if pr < .5 else "o", rot=.015 * math.sin(1.7 * t), clin=False)
        if oy < 1000:
            self.pb.poser(img, Camera(), t, 960 + oy, 2.0, torchon=None)
            poser_libre(img, self.pl, 540, 1330 + oy, 1.0, 0, 1)
            for s in (-1, 1):
                poser_moitie(img, 540 + s * 250, 1330 + oy, 0 if s < 0 else 1, 1.06, .05 * s)
            halo(img, 540, 1100 + oy, 420, "E8FF8A", .30)
        C.vapeur(img, 540, 1240 + oy, 620, 1700, t, .62, 6, 3, "E8FF8A", 64, .62)
        for xx, d, e, ph, f in self.g:
            q = sat((w - .05 - d * .8) / (D_ - .30))
            if q <= 0:
                continue
            a = q ** .85
            yw = mix(1120, 40 - 90 * e, a)
            X = mix(xx, 540 + (xx - 540) * .8, a) + 46 * math.sin(4.2 * a + ph + 1.1 * t)
            if f:
                self.vi.poser(img, X, yw + oy, t, e * min(q * 7, 1), .18 * math.sin(2.1 * t + ph), ((540 - X) / 400, -.9))
            else:
                poser_libre(img, bille_("irritant"), X, yw + oy, e * 2.0 * min(q * 7, 1), ph + .8 * t, .95)
        d = Dessin(W // 2, H // 2)                                                                   # filets de vitesse vers le haut
        vc = math.sin(math.pi * sat((w - .2) / (D_ - .4)))
        for i in range(22):
            f = ((i * .377) % 1 + 1.7 * t * (.7 + .5 * ((i * .61) % 1))) % 1
            X = 40 + 1000 * ((i * .7548) % 1)
            d.c.set_source_rgba(1, 1, 1, .5 * vc)
            d.ligne([(X / 2, (H * f - 60) / 2), (X / 2, (H * f + 90 + 120 * ((i * .29) % 1)) / 2)]).trait(1.3)
        N.ajouter(img, d.alpha()[..., None] * col("F0FFC0"), .5, True)
        eclat(img, .86, .30)
        self.po.poser(img, Camera(), t, .7)
        return img

    def moments(self):
        return [self.t0 + .35, self.t0 + 1.1, self.t1 - .15]


class Cornee(Plan):
    """Plein cadre sur l'œil : les bulles rebondissent sur la cornée comme sur un trampoline, et à chaque choc ses nerfs s'allument."""
    debut, transition = "oeil:yeux-0.14", ("traversee", .40, dict(cx=690, cy=1030, flash=.12))

    def preparer(self):
        v = self.v
        self.ti, self.tn = v("oeil:irrite"), v("oeil:nerfs")
        self.o, self.vi = oeil_marmiton(), vilain_()
        t0 = self.ti - .05
        self.ch = [t0, t0 + .30, t0 + .56, t0 + .86, t0 + 1.10, t0 + 1.38, t0 + 1.62]                # instants des chocs
        self.P = [(430, 800), (680, 850), (540, 1040), (380, 980), (700, 1010), (520, 800), (620, 940)]

    def image(self, t):
        u = self.u(t)
        img = fond([(0, "F4C09A"), (1, "C8825A")])
        c = max([math.exp(-3.2 * (t - q)) for q in self.ch if t >= q] or [0])
        r = pas(self.ti - .1, self.tn + .5, t)
        tr = 9 * c * math.sin(60 * t)
        o = 1.06 - .34 * c - .10 * r
        self.o.poser(img, t, 540 + tr, o, (.05 * math.sin(2.3 * t) + .006 * tr, .02), r, .30 * r + .5 * pas(self.t1 - .6, self.t1, t), min(c * 1.3, 1) * pas(self.ti - .1, self.ti + .1, t), mix(1.1, .78, r), 1.12 + .06 * u)
        for s_, q_ in ((-1, 1), (1, .8)):                                                            # joue rose et taches de rousseur, comme lui
            halo(img, 540 + s_ * 330, 1560, 330, "FF8A7A", .10 * q_)
        for i in range(9):
            poser_libre(img, tache_rousseur(), 200 + 88 * i + 30 * math.sin(i * 2.1), 1540 + 90 * math.sin(i * 1.7 + .5), .8 + .25 * math.sin(i * 3.3), 0, .75)
        poser_libre(img, sourcil(), 540 + tr, 372 + 70 * r + 30 * c, 1.0, -.03 + .10 * r, 1)
        halo(img, 540, 930, 430, "FF8A5A", .22 * c)
        for i, (q, (x, y)) in enumerate(zip(self.ch, self.P)):
            w = t - q
            a = -2.4 + 1.1 * i
            if w < 0:                                                                                # elle fond sur l'œil
                f = sat((w + .55) / .55)
                if f <= 0:
                    continue
                X, Y_ = x + 760 * math.cos(a) * (1 - f) ** 1.3, y - 980 * abs(math.sin(a)) * (1 - f) ** 1.3 - 120 * (1 - f)
                e, ec = mix(.95, .62, f), 1.0
            else:                                                                                    # elle rebondit
                f = min(w / .8, 1.6)
                X, Y_ = x + 250 * math.cos(a) * f, y - 320 * math.sin(math.pi * min(f * .8, 1)) + 60 * f
                e, ec = .62 + .05 * f, 1 - .26 * math.exp(-16 * w)
                for k in range(2):                                                                   # ronds à la surface
                    R = 60 + 420 * max(w - .09 * k, 0)
                    al = math.exp(-4.5 * w) * (w > .09 * k)
                    if al > .03:
                        d = Dessin(W // 2, H // 2)
                        d.c.save()
                        d.c.translate(x / 2, y / 2)
                        d.c.scale(1, .62)
                        d.c.arc(0, 0, R / 2, 0, TAU)
                        d.c.restore()
                        d.trait(3.2)
                        N.ajouter(img, d.alpha()[..., None] * col("FFF6C8"), 1.0 * al, True)
            self.vi.poser(img, X, Y_ + 40 * (1 - ec), t, e * (2 - ec), .5 * math.sin(3 * t + i) * (w > 0), ((540 - X) / 500, (930 - Y_) / 500))
        eclat(img, .86, .30)
        coins_sombres(img, .22)
        return img

    def moments(self):
        return [self.ti + .06, self.tn + .05, self.t1 - .5]


class Deluge(Plan):
    """Pour chasser l'irritant, il pleure : la cuisine est inondée, il flotte dans sa grande marmite, et le courant emporte les bulles vertes."""
    debut, transition = "oeil:alors-0.12", ("fondu", .28)

    def preparer(self):
        v = self.v
        self.tp, self.tz = v("oeil:pleurer"), v("oeil:débarrasser")
        self.cu, self.m, self.vi, self.va = cuisine(), grand_marmiton(), vilain_(), vagues()
        w, h = 900, 560                                                                              # la marmite
        k = dict(bord=("FFFFFF", .8, 5), ombre=(0, 14, 20, .5), relief=.34)
        t = piece(w, h, lambda d: [d.courbe([(450 + s * 360, 150), (450 + s * 424, 160), (450 + s * 430, 230), (450 + s * 364, 250)]).trait(34) for s in (-1, 1)], "C87A3E", "6A3418", **k)
        t = sur(t, piece(w, h, lambda d: d.courbe([(84, 110), (816, 110), (800, 380), (740, 500), (450, 530), (160, 500), (100, 380)], True, .45).plein(), "F0A05A", "9A4A22", **k))
        t = sur(t, piece(w, h, lambda d: d.courbe([(130, 170), (150, 360), (210, 462)]).trait(26), "FFE0B8", **{**SEC, "opaque": .55}))
        self.pot = sur(t, piece(w, h, lambda d: d.courbe([(60, 78), (840, 78), (846, 104), (840, 134), (60, 134), (54, 104)], True, .5).plein(), "FFC080", "B8622E", **k))
        self.cui = piece(150, 760, lambda d: (d.ligne([(64, 20), (86, 20), (88, 560), (62, 560)], True).plein(), d.courbe([(75, 540), (126, 590), (122, 690), (75, 744), (28, 690), (24, 590)], True, .9).plein()), "E8BC80", "96602E", bord=("FFF2D0", .8, 4), ombre=(0, 9, 13, .5), relief=.3)
        d = Dessin(260, 220)                                                                         # un canard de bain
        d.courbe([(30, 130), (60, 110), (120, 120), (136, 70), (176, 44), (212, 70), (208, 108), (226, 150), (190, 190), (100, 196), (44, 176)], True, .8).plein()
        c = decoupe(d.alpha(), "FFE25A", "E89A1E", bord=("FFFFE0", .9, 4), ombre=(0, 8, 11, .45), relief=.35)
        c = sur(c, piece(260, 220, lambda d: d.courbe([(206, 78), (246, 84), (240, 102), (206, 102)], True, .6).plein(), "FF8A3A", "C84A1A", bord=("FFE0C0", .8, 2)))
        c = sur(c, piece(260, 220, lambda d: d.courbe([(70, 140), (120, 132), (150, 150), (116, 172), (76, 166)], True, .8).plein(), "FFD03A", "E08A1A", bord=("FFFFE0", .8, 3), ombre=(0, 4, 5, .35)))
        self.can = sur(c, piece(260, 220, lambda d: (d.rond(182, 74, 8).plein()), "2A1A14", **SEC))
        self.ve = [(120, .0, .62), (930, .25, .70), (300, .5, .52), (760, .1, .46), (1010, .6, .54)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = fond([(0, "2E8A7C"), (1, "256E66")])
        cam = Camera(x=40, y=30, z=.34 + .05 * u)
        self.cu.poser(img, cam, t)
        n = mix(1760, 1130, sortie(sat((w + .1) / 1.5), 1.6))                                        # niveau de l'eau
        ho = lambda ph, a=16: a * math.sin(2.3 * t + ph)
        X = lambda i, v_: -((v_ * t + 400 * i) % 2200)
        for dx in (0, 2200):
            N.poser(img, self.va[0], [[1, 0, X(0, 150) + dx], [0, 1, n - 190 + ho(0)]], 1)
        # le marmiton dans sa marmite
        r = .055 * math.sin(2.3 * t + .8)
        xm, ym = 540 + 22 * math.sin(1.1 * t), n - 210 + ho(1.1, 20)
        poser_libre(img, self.cui, xm + 330, ym + 40, 1.0, .42 + .10 * math.sin(4.6 * t), 1, ay=.5)
        en = self.m.poser(img, xm, ym - 130, t, .84, ouvert=.20, rouge=.8, eau=.9, sourcil=-1, bouche="pleurs", rot=r + .03 * math.sin(7 * t), clin=False)
        for s in (-1, 1):
            x0, y0 = en(s * (self.m.EX + 40), self.m.EY + 16)
            fontaine(img, x0, y0, s, t, 1.0, 330, 220, 1000, 32, 4 + s)
        poser_libre(img, self.pot, xm, ym + 200, .96, r, 1)
        self.m.bras(img, xm + 190, ym - 10, xm + 300, ym + 20, .74, sens=-1)
        for dx in (0, 2200):
            N.poser(img, self.va[1], [[1, 0, X(1, -230) + dx - 2200 * 0], [0, 1, n + 30 + ho(2)]], 1)
            N.poser(img, self.va[1], [[1, 0, X(1, -230) + dx - 2200], [0, 1, n + 30 + ho(2)]], 1) if dx == 0 else None
        poser_libre(img, self.can, 190 + 60 * w, n + 40 + ho(2.6, 18), .92, .12 * math.sin(2.6 * t), 1)
        g = pas(self.tz - .9, self.tz - .2, t)
        for i, (x0, d, e) in enumerate(self.ve):                                                     # les bulles, emportées, tournoient et éclatent
            x = x0 - 480 * max(w - .5 - d, 0) * (1 if i % 2 else .8)
            y = mix(620 + 130 * i, n + 70, doux(sat((w - .1 - .2 * d) / .8))) + ho(i, 20)
            pop = self.tz + .10 + .16 * i
            c = t - pop
            if c < 0:
                self.vi.poser(img, x % 1180 - 50, y, t, e, 1.4 * math.sin(2.2 * t + i) * g, (0, -1), 1.0)
            elif c < .3:
                for j in range(9):
                    a = TAU * j / 9
                    N.semer(img, np.float32([[x % 1180 - 50 + 420 * c * math.cos(a), y + 420 * c * math.sin(a), 13 * (1 - c / .3), .9, 1, .45, .95]]), 0)
        for dx in (0, 2200):
            N.poser(img, self.va[2], [[1, 0, X(2, 340) + dx], [0, 1, n + 260 + ho(3.4, 20)]], 1)
        r_ = np.random.default_rng(5)
        L = []
        for i in range(60):                                                                          # éclaboussures
            a, v_, p = r_.uniform(-2.8, -.35), r_.uniform(200, 620), r_.uniform(0, 1)
            f = (p + 1.1 * t) % 1
            L.append([540 + (430 if i % 2 else -430) + v_ * f * math.cos(a), n + 40 + v_ * f * math.sin(a) * 1.5 + 900 * f * f, r_.uniform(3, 9) * (1 - .4 * f), .86, .97, 1, .9 * (1 - f)])
        N.semer(img, np.float32(L), 0)
        eclat(img, .88, .28)
        return img

    def moments(self):
        return [self.t0 + .5, self.tp + .3, self.tz + .2]


# ================================================================ LA PARADE


class Aiguise(PlanCuisine):
    """Premier geste : il affûte sa lame sur la pierre, dans une gerbe d'étincelles. L'ardoise retient la parade au fur et à mesure."""
    debut, transition = "astuce:debut-0.12", ("fondu", .34)
    ecrit = (("astuce:debut", "astuce:couteau", ["La *parade*"], 104), ("astuce:couteau", None, ["Lame *aiguisée*"], 84))

    def monter(self):
        v = self.v
        self.co, self.mo = C.couteau(760).tex, nature_morte()
        self.pi = piece(560, 200, lambda d: d.ligne([(60, 40), (500, 40), (540, 100), (20, 100)], True).plein(), "B8C4CC", "7E8C98", bord=("FFFFFF", .8, 4), ombre=(0, 8, 11, .5), relief=.25)
        self.pi = sur(C.grain_matiere(self.pi, .3, .05, 3), piece(560, 200, lambda d: d.ligne([(20, 98), (540, 98), (536, 160), (24, 160)], True).plein(), "8A96A2", "4E5A66", bord=("E8F0F4", .7, 3), ombre=(0, 12, 15, .55)))
        r = np.random.default_rng(4)
        self.ee = [(float(r.uniform(-2.7, -.4)), float(r.uniform(400, 1500)), float(r.uniform(0, 1)), float(r.uniform(3.5, 9))) for _ in range(120)]
        self.ta = v("astuce:couteau")

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=10 - 24 * u, y=10 - 14 * u, z=.10 + .10 * doux(u))
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(700, 1000, 3.2)
        a = math.sin(TAU * 1.55 * (t - self.t0))                                                     # va-et-vient de la lame
        va = math.cos(TAU * 1.55 * (t - self.t0))
        self.ma.poser(img, x + 12 * a, y + 3 * math.sin(2.1 * t), t, 1.0 * k, ouvert=.80, regard=(-.55 + .25 * a, .85), sourcil=-.1, bouche="applique", rot=-.04 + .03 * a, clin=False)
        self.poser_ardoise(img, cam, t)
        self.pb.poser(img, cam, t, torchon=(880, .0))
        X, Y_, k2 = cam.point(430, 1262, 2.3)
        poser_libre(img, self.pi, X, Y_, 1.12 * k2, 0, 1)
        kx, ky, ra = X - 30 + 120 * a, Y_ - 64 * k2, .10
        cx, cy = X + 10 + 40 * a, Y_ - 54 * k2
        hx, hy = kx + 372 * math.cos(ra), ky + 372 * math.sin(ra) - 34
        mx, my = kx - 60, ky - 96
        self.ma.bras(img, x - 150 * k, y + 106 * k, mx, my, k, sens=1)                               # le bras passe derrière la lame…
        self.ma.bras(img, x + 150 * k, y + 110 * k, hx, hy, k, sens=-1, objet=lambda im: poser_libre(im, self.co, kx, ky, 1.0, ra, 1, ax=.36, ay=.873))
        poser_libre(img, self.ma.main, mx, my, k, 1.2, 1, ay=.42)                                    # … et la main appuie dessus
        f = abs(va) ** .7
        L = []
        for a0, v_, p, e in self.ee:                                                                 # étincelles
            q = (p + 1.9 * t) % 1
            s = q * .52
            X1 = cx - math.copysign(1, va) * (-math.cos(a0)) * v_ * s * 1.0
            Y1 = cy + math.sin(a0) * v_ * s + 1100 * s * s
            L.append([X1, Y1, e * (1 - .6 * q), 1, .80 - .36 * q, .34 - .26 * q, f * (1 - q)])
        N.semer(img, np.float32(L), 0)
        N.semer(img, np.float32([[a_, b_, 3.4 * c_, r_, g_, h_, .16 * o_] for a_, b_, c_, r_, g_, h_, o_ in L]), 0)
        halo(img, cx, cy, 240, "FFC860", .55 * f)
        for tx, X0, Y0, z, e in ((self.mo[1][0], 80, 1660, 1.35, 1.15), (self.mo[1][1], 985, 1770, 1.3, 1.10)):
            p, q, o = cam.point(X0, Y0, z)
            poser_libre(img, tx, p, q, e * o, .02 * math.sin(.9 * t + X0), 1, ay=.9)
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [self.t0 + .5, self.ta + .4, self.t1 - .2]


class Lente(PlanCuisine):
    """Deuxième geste : la lame descend tout doucement, presque sans gouttelettes ; un escargot traverse la planche, du même pas."""
    debut, transition = "astuce:et-0.10", ("fondu", .28)
    ecrit = ((-1.0, None, ["Lame *aiguisée*", "coupe *lente*"], 84),)

    def monter(self):
        self.co, self.pl, self.es = C.couteau(900).tex, planche(900, 250), escargot(250)
        self.tl = self.v("astuce:lente")

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=-8 + 10 * u, y=-6, z=.20 + .05 * u)
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(690, 1000, 3.2)
        self.ma.poser(img, x, y + 3 * math.sin(1.6 * t), t, 1.0 * k, ouvert=.55, regard=(-.6, .9), sourcil=.35, bouche="sourire", rot=-.05 + .02 * math.sin(1.2 * t), clin=False)
        self.poser_ardoise(img, cam, t)
        self.pb.poser(img, cam, t, torchon=None)
        X, Y_, k2 = cam.point(430, 1262, 2.3)
        poser_libre(img, self.pl, X + 30, Y_ + 36, k2, 0, 1)
        d = mix(-330, 0, sat((w + .1) / (self.t1 - self.t0 + .2)))                                   # une seule descente, régulière
        ox, oy = X - 40, Y_ + 14
        om = Dessin(420, 90)
        om.rond(210, 45, 170, 24).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 9), "3A1E10", **{**SEC, "opaque": .5}), ox, oy + 2, 1.05)
        poser_moitie(img, ox, oy, 0, 1.04)
        kx, ky, ra = ox + 60, oy - 40 + d, .04 + .0004 * -d
        hx, hy = kx + 430, ky - 20
        self.ma.bras(img, x - 150 * k, y + 106 * k, ox - 190, oy - 190, k, sens=1)
        self.ma.bras(img, x + 150 * k, y + 110 * k, hx, hy, k, sens=-1, objet=lambda im: poser_libre(im, self.co, kx, ky, 1.0, ra, 1, ax=.36, ay=.873))
        for i in range(5):                                                                           # trois fois rien
            f = (i / 5 + .55 * t) % 1
            poser_libre(img, perle(), ox + 40 + 60 * math.sin(i * 2.4), ky - 10 - 130 * f, .26, -1.57, .8 * math.sin(math.pi * f))
        g = 1 + .05 * math.sin(7 * t)
        ex, ey, q = cam.point(560 + 62 * w, 1420, 1.9)
        poser_libre(img, self.es, ex, ey, 1.12 * q * 1.0, 0, 1, ay=.95, sx=g)
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [self.t0 + .3, self.tl + .2]


class Duel(Plan):
    """Deux cases de bande dessinée. En haut, lame aiguisée et geste lent : trois gouttelettes. En bas, lame émoussée et geste frénétique : une averse (nombre illustratif)."""
    debut, transition = "astuce:parce-0.08", ("fondu", .26)
    YM = 836                                                                                         # séparation des cases

    def preparer(self):
        v = self.v
        self.te, self.tr, self.tp = v("astuce:émoussée"), v("astuce:rapide"), v("astuce:plus")
        self.m = MM.Marmiton(1.25)
        self.bg = [cuisine_floue("matin", 230, 120, 1.0, 8), np.clip(cuisine_floue("matin", 230, 120, 1.0, 8)[..., [0, 2, 1]] * np.float32((1.35, .62, .55)), 0, 1)]
        self.pb = plan_bois()
        self.c1, self.c2 = C.couteau(720).tex, C.couteau(720, True).tex
        self.cad = piece(W + 80, 70, lambda d: d.ligne([(0, 26), (W + 80, 12), (W + 80, 44), (0, 58)], True).plein(), "FFFDF4", "E8DEC8", bord=("FFFFFF", 1, 3), ombre=(0, 10, 14, .6), relief=.2)
        self.br = Brouillard(420, 5, "F0FFD0", .95, (300, 1500), 2.0, 420, (1.8, 6), 26, .12, (.7, 1.5))

    def case(self, t, rapide):
        img = recadrer(self.bg[rapide], 1.05 + .03 * self.u(t), 540, 900)
        f = 5.2 if rapide else .36
        ph = (t - self.t0) * f
        h = .5 + .5 * math.cos(TAU * ph) if rapide else 1 - sat((t - self.t0 + .1) / (self.t1 - self.t0))
        tr = 9 * math.sin(63 * t) if rapide else 0
        x, y = 590 + tr + (10 * math.sin(21 * t) if rapide else 0), 560 + (6 * math.sin(33 * t) if rapide else 3 * math.sin(1.7 * t))
        en = self.m.poser(img, x, y, t, 1.0, ouvert=1.12 if rapide else .45, regard=(-.3 + (.3 * math.sin(17 * t) if rapide else 0), .9), sourcil=-.9 if rapide else .4, bouche="grimace" if rapide else "sourire", rot=.05 * math.sin(19 * t) if rapide else .02 * math.sin(1.4 * t), clin=False, rouge=.25 if rapide else 0)
        self.pb.poser(img, Camera(), t, 806 + .4 * tr, 2.0, torchon=None)
        ox, oy = 400, 950 + .5 * tr
        om = Dessin(420, 90)
        om.rond(210, 45, 170, 24).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 9), "3A1E10", **{**SEC, "opaque": .5}), ox, oy + 2, .95)
        poser_moitie(img, ox, oy, 0, .92, .05 * math.sin(40 * t) * rapide)
        kx, ky, ra = ox + 60, oy - 40 - 270 * h, .03 + .16 * h
        for j in range(3 if rapide else 0):                                                          # la lame laisse des fantômes
            hh = .5 + .5 * math.cos(TAU * (ph - .05 * (j + 1)))
            poser_libre(img, self.c2, ox + 60, oy - 40 - 270 * hh, 1.0, .03 + .16 * hh, .30 - .08 * j, ax=.36, ay=.873)
        self.m.bras(img, x - 190, y + 140, ox - 170, oy - 170, 1.0, sens=1)
        self.m.bras(img, x + 190, y + 140, kx + 360, ky - 12, 1.0, sens=-1, objet=lambda im: poser_libre(im, self.c2 if rapide else self.c1, kx, ky, 1.0, ra, 1, ax=.36, ay=.873))
        if rapide:
            k = math.floor(ph - .5)
            for j in range(5):
                w = (ph - .5 - (k - j)) / f
                self.br.poser(img, ox + 30, oy - 230, w, .30, .95, .03)
                gerbe(img, ox + 30, oy - 250, w * 1.0 + .06, 13, int(abs(k - j)) % 50, 1500, 1.05, 1700, .95, 1.0)
            for j in range(4):                                                                       # il transpire
                q = (.9 * t + j / 4) % 1
                X, Y_ = en((-1 if j % 2 else 1) * (150 + 90 * q), -250 - 90 * math.sin(math.pi * q))
                poser_libre(img, goutte(), X, Y_, .55, (-.8 if j % 2 else .8), math.sin(math.pi * q))
        else:
            for i in range(3):
                q = (i / 3 + .5 * t) % 1
                poser_libre(img, perle(), ox + 30 + 70 * math.sin(i * 2.4), ky - 20 - 130 * q, .28, -1.57, .85 * math.sin(math.pi * q))
        return img

    def image(self, t):
        e = sortie(sat((t - self.te + .42) / .42), 2.4)                                              # la deuxième case monte et pousse la première
        a = self.case(t, 0)
        y0 = mix(H, self.YM, e)
        b = self.case(t, 1) if e > 0 else None
        img = np.zeros((H, W, 3), np.float32)
        d = int(mix(-250, 196, e))                                                                   # cadrage de la première case
        s = int(y0)
        A = np.roll(a, -d, 0) if False else a
        ya = np.clip(np.arange(s) + d, 0, H - 1)
        img[:s] = A[ya]
        if b is not None:
            n = H - s
            yb = np.clip(np.arange(n) + 196, 0, H - 1)
            img[s:] = b[yb]
            poser_libre(img, self.cad, 540, y0, 1.0, 0, 1)
        self._y = y0
        eclat(img, .88, .26)
        return img

    def moments(self):
        return [self.t0 + .25, self.te + .3, self.tr + .3, self.tp + .4]


class Lunettes(Plan):
    """Clac ! Les lunettes de natation descendent sur les yeux ; les bulles vertes s'écrasent sur les verres et glissent, vexées."""
    debut, transition = "astuce:et#3-0.10", ("fondu", .30)

    def preparer(self):
        v = self.v
        self.tl, self.tb = v("astuce:natation") + .02, v("astuce:barrière")
        self.bg, self.m, self.vi = cuisine_floue(), grand_marmiton(), vilain_()
        self.ch = [(self.tb - .12, -1, -18, 0), (self.tb + .05, 1, 14, -10), (self.tb + .30, -1, 20, 12), (self.tb + .48, 1, -20, 6)]
        r = np.random.default_rng(8)
        self.fl = [(float(r.uniform(0, W)), float(r.uniform(0, 1)), float(r.uniform(.7, 1.2)), float(r.uniform(0, TAU))) for _ in range(12)]
        d = Dessin(120, 120)
        for a, l in ((0, 50), (math.pi / 2, 50), (math.pi / 4, 22), (-math.pi / 4, 22)):
            d.ligne([(60 - l * math.cos(a), 60 - l * math.sin(a)), (60 + 9 * math.sin(a), 60 - 9 * math.cos(a)), (60 + l * math.cos(a), 60 + l * math.sin(a)), (60 - 9 * math.sin(a), 60 + 9 * math.cos(a))], True).plein()
        self.et = decoupe(d.alpha(), "FFFFFF", "FFF2B8", bord=("FFFFFF", 1, 2), ombre=None, relief=.1)

    def image(self, t):
        u, w = self.u(t), t - self.tl
        img = recadrer(self.bg, 1.05 + .06 * u, 540, 900)
        N.voile(img, plein(), col("3A5A2A"), .14 * pas(self.t0, self.t0 + .5, t))
        C.vapeur(img, 300, 1960, 620, 1500, t, .5, 5, 3, "E8FF8A", 60, .5)
        d = entree(sat((w + .16) / .16), 2)
        s = 12 * math.exp(-9 * w) * math.sin(60 * w) if w > 0 else 0
        x, y = 540 + .5 * s, 1396 + s + 5 * math.sin(1.9 * t)
        pr = pas(self.t0 + .1, self.t0 + .5, t) * (w < 0)
        en = self.m.poser(img, x, y, t, 1.25 + .04 * u, ouvert=mix(1.0, .7, pr) if w < 0 else 1.05, regard=(.3 * math.sin(3 * t), .2 if w < 0 else 0), sourcil=mix(.2, -.5, pr) if w < 0 else .6, rouge=.25 * pr, bouche="moue" if w < 0 else "rire", lunettes=mix(-1.0, 0, d), rot=.02 * math.sin(2 * t), clin=False)
        for i, s_ in enumerate((-1, 1)):                                                             # mains qui tirent les lunettes
            h = pas(self.t0 + .25, self.tl - .2, t) * (1 - pas(self.tl + .12, self.tl + .5, t))
            hx, hy = en(s_ * 172, self.m.EY + 118 * mix(-1.0, 0, d) + 6)
            if h > .02:
                self.m.bras(img, x + s_ * 330, y + 300 + 400 * (1 - h), mix(x + s_ * 420, hx, h), mix(2300, hy, h), 1.18, sens=s_)
        for X, p, z, ph in self.fl:
            f = (p + .30 * t * z) % 1
            poser_libre(img, bille_("irritant"), X + 50 * math.sin(3 * f + ph), H + 60 - 1700 * f, .7 * z, ph + .8 * t, .9 * math.sin(math.pi * f))
        for i, (q, s_, dx, dy) in enumerate(self.ch):                                                # elles s'écrasent sur les verres
            c = t - q
            X1, Y1 = en(s_ * 64 + dx, self.m.EY + 4 + dy)
            if c < 0:
                f = sat((c + .45) / .45)
                if f > 0:
                    self.vi.poser(img, mix(X1 + s_ * 300, X1, f), mix(Y1 + 900, Y1, f), t, mix(1.3, .62, f), .4 * (1 - f), (0, -.6))
            else:
                g = max(c - .12, 0)
                e = .62 * (1 + .25 * math.exp(-9 * c))
                self.vi.poser(img, X1 + 6 * math.sin(9 * c), Y1 + 320 * g * g + 40 * g, t, e, .25 * s_ * min(g * 2, 1), (0, 1))
                if c < .35:
                    poser_libre(img, etoile_choc(), X1, Y1, .46 * sortie(c / .12), .6 * i, .0)
                    for j in range(10):
                        a = TAU * j / 10 + i
                        N.semer(img, np.float32([[X1 + (90 + 700 * c) * math.cos(a), Y1 + (90 + 700 * c) * math.sin(a), 12 * (1 - c / .35), .92, 1, .5, .95]]), 0)
        if w > 0:                                                                                    # éclat sur le verre
            q = cloche(t, self.tl + .02, self.tl + .14, self.tl + .26, self.tl + .55)
            for s_ in (-1, 1):
                X, Y_ = en(s_ * 64 + 30, self.m.EY - 34)
                poser_libre(img, self.et, X, Y_, 1.5 * q + .01, 1.2 * w, q)
        eclat(img, .88, .26)
        return img

    def moments(self):
        return [self.t0 + .5, self.tl + .1, self.tb + .1, self.t1 - .2]


# ================================================================ LE FRIGO


@functools.lru_cache(maxsize=1)
def frigo_():
    return Frigo()


@functools.lru_cache(maxsize=1)
def tenue_():
    return tenue_hiver()


def oignon_frileux(img, x, y, t, ech=1.0, froid=1.0, yeux=1.0):
    """L'oignon emmitouflé, qui claque des dents ; (x, y) : son pied."""
    s = 3.2 * math.sin(54 * t) * froid * ech
    poser_oignon(img, x + s, y, ech, .55, 0, (mix(1, .80, froid), mix(1, .92, froid), mix(1, 1.16, froid)))
    b, e = tenue_()
    R = 200 * ech
    poser_libre(img, e, x + s, y - .62 * R, .86 * ech, .03 * math.sin(3 * t), 1)
    poser_libre(img, b, x + s, y - 2.16 * R, .98 * ech, .04 * math.sin(2.6 * t), 1)
    if yeux > 0:                                                                                     # deux yeux et une bouche qui tremble
        for q in (-1, 1):
            X, Y_ = x + s + q * .34 * R, y - 1.36 * R
            poser_libre(img, alliinase_().bl, X, Y_, 1.05 * ech, 0, 1)
            poser_libre(img, alliinase_().pu, X + 4 * math.sin(2 * t) * ech, Y_ + 3 * ech, 1.05 * ech, 0, 1)
            poser_libre(img, alliinase_().pau[0 if (t % 2.3) < .1 else 6], X, Y_, 1.05 * ech, 0, 1, teinte=(1.25, .92, .40))
        d = Dessin(140, 60)
        d.courbe([(24, 30 + 7 * math.sin(50 * t))] + [(24 + 15 * i, 30 + (9 if i % 2 else -9) * math.cos(40 * t)) for i in range(1, 7)] + [(116, 30)]).trait(6)
        poser_libre(img, decoupe(d.alpha(), "3A1A10", **SEC), x + s, y - 1.02 * R, .8 * ech)


class AuFrigo(Plan):
    """La nuit, dans la cuisine : le marmiton ouvre le frigo et y range son oignon. La lumière froide envahit la pièce, le brouillard coule au sol."""
    debut, transition = "frigo:debut-0.12", ("fondu", .40)

    def preparer(self):
        v = self.v
        self.to, self.tg = v("frigo:passer"), v("frigo:frigo")
        self.cu, self.m, self.f = cuisine("nuit"), grand_marmiton(), frigo_()
        self.sol = piece(1400, 700, lambda d: (d.c.rectangle(0, 20, 1400, 680), d.plein()), "3A4A78", "141C3A", bord=("8AA8E8", .5, 4), ombre=None, relief=.1)
        self.sol = sur(self.sol, piece(1400, 700, lambda d: ([d.ligne([(700 + (x - 700) * .5, 24), (700 + (x - 700) * 1.5, 700)]).trait(4) for x in range(-400, 1900, 160)], [d.ligne([(0, y), (1400, y)]).trait(4) for y in (80, 170, 300, 480)]), "8AA8E8", **{**SEC, "opaque": .28}))
        r = np.random.default_rng(5)
        self.fl = [(C.flocon(int(r.uniform(20, 42)), i % 4), float(r.uniform(0, 1)), float(r.uniform(-260, 320)), float(r.uniform(.6, 1.2)), float(r.uniform(0, TAU))) for i in range(18)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = fond([(0, "141C40"), (1, "0A1024")])
        cam = Camera(x=60 - 30 * u, y=40, z=.22 + .14 * u)
        self.cu.poser(img, cam, t, (.80, .86, 1.10))
        o = 2.0 * doux(sat((t - self.to + .10) / .75))
        lu = pas(.1, 1.2, o)
        fx, fy = 372, 860
        poser_libre(img, self.sol, 540, 1400, 1.0, 0, 1, ay=.03, teinte=(mix(.8, 1.1, lu),) * 3)
        halo(img, fx, fy, 900, "BFEBFF", .42 * lu)
        om = Dessin(420, 60)
        om.rond(210, 30, 190, 18).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 7), "04060E", **{**SEC, "opaque": .6}), fx, fy + 596, 1.7)
        # l'oignon : dans les mains, puis sur la clayette du milieu
        p = doux(sat((t - self.tg + .42) / .48))
        x, y = 812 + 5 * math.sin(1.7 * t) - 40 * math.sin(math.pi * p), 1040 + 4 * math.sin(2.2 * t)
        ox, oy = mix(x - 190, fx - 6, p), mix(1330, fy + 88, p) - 70 * math.sin(math.pi * p)
        fini = p >= 1

        def dedans(im):
            if fini:
                oignon_frileux(im, fx - 6, fy + 88, t, .58, pas(self.tg + .05, self.tg + .5, t), 0)
        self.f.poser(img, fx, fy, o, 1.0, dedans)
        D.faisceau(img, fx + 60, fy - 60, fx + 760, 1560, 260, 620, "CFF2FF", .34 * lu, t, 5)
        re = (mix(-.9, -.55, lu), mix(.2, .25, lu))
        te = tuple(mix(a, b, lu) for a, b in zip((.62, .68, .92), (.92, 1.0, 1.10)))
        self.m.poser(img, x, y, t, .72, ouvert=mix(.85, 1.05, lu), regard=re, sourcil=mix(-.1, .5, lu), bouche="moue" if lu < .5 else "sourire", rot=-.05 + .02 * math.sin(1.9 * t), teinte=te)
        C.vapeur(img, fx, fy + 680, 760, 360, t, .8 * lu, 6, 3, "D8F4FF", 70, .30)                   # brouillard froid
        C.vapeur(img, fx + 160, fy + 560, 620, 700, t + 2, .6 * lu, 5, 8, "C8ECFF", 60, .34)
        if not fini:
            self.m.bras(img, x + 190, y + 150, ox + 110, oy - 120, .72, sens=-1, teinte=te)
            poser_oignon(img, ox, oy, mix(.72, .58, p), .1, .05 * math.sin(3 * t), te)
            self.m.bras(img, x - 190, y + 150, ox - 96, oy - 110, .72, sens=-1, teinte=te)
        else:
            r = pas(0, .45, t - self.tg - .06)
            self.m.bras(img, x - 190, y + 150, mix(fx + 90, x - 300, r), mix(fy - 10, 1340, r), .72, sens=-1, teinte=te)
        for f, ph, dx, e, a in self.fl:
            q = (ph + .34 * t * e) % 1
            poser_libre(img, f, fx + dx + 300 * q + 30 * math.sin(4 * q + a), fy - 420 + 1100 * q, e, a + 1.4 * t, lu * math.sin(math.pi * q))
        eclat(img, .82, .40)
        coins_sombres(img, .34 * (1 - .5 * lu))
        return img

    def moments(self):
        return [self.t0 + .6, self.to + .3, self.tg + .1, self.t1 - .2]


class Froid(Plan):
    """Ce qu'on dit : au froid, l'irritant serait engourdi. L'idée reste dans la bulle de pensée du marmiton ; dans le frigo, l'oignon grelotte pour de vrai."""
    debut, transition = "frigo:parce-0.10", ("fondu", .34)

    def preparer(self):
        v = self.v
        self.tf, self.ti = v("frigo:froid"), v("frigo:freinerait")
        self.vi = vilain_()
        f = fond([(0, "B4E0F4"), (.5, "6CB4DC"), (1, "2E6A9E")])
        halo(f, 540, 60, 620, "FFFFFF", .55)
        poser_libre(f, frigo_().int, 560, 1010, 1.75, 0, .55)                                        # clayettes garnies, floues, derrière
        self.fd = cv2.GaussianBlur(f, (0, 0), 7) * np.float32((.80, .92, 1.0))
        k = dict(bord=("FFFFFF", 1, 5), ombre=(0, 12, 16, .4), relief=.25)
        self.cl = piece(1240, 90, lambda d: d.ligne([(30, 16), (1210, 16), (1236, 60), (4, 60)], True).plein(), "FFFFFF", "9CD0E8", **k)
        self.nv = [D.banc_nuages(880, 330, "FFFFFF", "DCE8F8", 5), D.banc_nuages(880, 300, "F4F8FF", "C8D8F0", 9)]
        g = piece(460, 460, lambda d: d.ligne([(60, 110), (250, 50), (420, 120), (420, 340), (240, 420), (60, 340)], True).plein(), "D8F6FF", "7AC4E8", bord=("FFFFFF", 1, 5), ombre=(0, 10, 14, .4), relief=.2, opaque=.72)
        self.gl = sur(g, piece(460, 460, lambda d: (d.ligne([(60, 110), (240, 180), (420, 120)]).trait(5), d.ligne([(240, 180), (240, 420)]).trait(5), d.ligne([(100, 160), (100, 300)]).trait(12), d.ligne([(130, 180), (130, 250)]).trait(8)), "FFFFFF", **{**SEC, "opaque": .8}))
        r = np.random.default_rng(3)
        self.fl = [(C.flocon(int(r.uniform(24, 60)), i % 5), float(r.uniform(0, 1)), float(r.uniform(0, W)), float(r.uniform(.5, 1.2)), float(r.uniform(0, TAU))) for i in range(26)]
        self.sta = [piece(160, 420, lambda d: d.ligne([(20, 8), (140, 8), (80 + 10 * s, 400)], True).plein(), "F4FDFF", "9AD4EE", bord=("FFFFFF", 1, 4), ombre=(0, 9, 12, .35), relief=.3) for s in (-1, 1)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = recadrer(self.fd, 1.02 + .05 * u, 540, 900)
        for i in range(8):                                                                           # stalactites du compartiment
            poser_libre(img, self.sta[i % 2], 70 + 140 * i, 40, (.55, .9, .7, 1.05, .8, .6, .95, .7)[i], 0, 1, ay=0)
        C.vapeur(img, 540, 1500, 900, 900, t, .7, 6, 5, "FFFFFF", 80, .30)
        poser_libre(img, self.cl, 540, 1474, 1.0, 0, 1, ay=.3)
        om = Dessin(420, 60)
        om.rond(210, 30, 180, 20).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 8), "1E5A80", **{**SEC, "opaque": .45}), 410, 1482, 1.25)
        oignon_frileux(img, 410, 1486, t, 1.16, 1.0, 1.0)
        # bulle de pensée : l'irritant pris dans la glace
        a = ressort(max(t - self.tf + .28, 0) / .8, 1.0, 5) if t > self.tf - .28 else 0
        if a > .01:
            bx, by = 690, 560 + 8 * math.sin(1.6 * t)
            for i, (x, y, r_) in enumerate(((500, 900, 22), (556, 822, 34))):
                q = pas(self.tf - .34 + .08 * i, self.tf - .14 + .08 * i, t)
                poser_libre(img, piece(120, 120, lambda d: d.rond(60, 60, r_).plein(), "FFFFFF", "DCE8F8", ombre=(0, 6, 8, .3)), x, y + 5 * math.sin(2 * t + i), q)
            poser_libre(img, self.nv[1], bx - 20, by + 60, .86 * a, .01 * math.sin(t), 1)
            poser_libre(img, self.nv[0], bx, by, .84 * a, 0, 1)
            g = pas(self.ti - .05, self.ti + .35, t)
            tr = 5 * math.sin(44 * t) * (1 - .6 * g)
            self.vi.poser(img, bx + tr * (1 - g), by + 6, t * (1 - .85 * g), .84 * a, .12 * math.sin(2 * t) * (1 - g), (0, .2), 1.0)
            if g > 0:
                poser_libre(img, self.gl, bx, by + 10, .92 * a * mix(1.25, 1, g), 0, g)
        for f, ph, x, e, b in self.fl:
            q = (ph + .22 * t * e) % 1
            poser_libre(img, f, x + 40 * math.sin(4 * q + b), -60 + 1900 * q, e, b + 1.1 * t, .9 * math.sin(math.pi * q) ** .6)
        eclat(img, .90, .20)
        return img

    def moments(self):
        return [self.t0 + .4, self.tf + .1, self.ti + .4]


# ================================================================ L'EXPÉRIENCE
class Cornell(Plan):
    """Au laboratoire, deux oignons sous deux lames, un tiède et un réfrigéré, devant une caméra rapide. Les lames tombent ensemble : c'est le froid qui éclabousse le plus. (Mise en scène : pas le montage réel, ni un décompte.)"""
    debut, transition = "frigo:pourtant-0.10", ("page", .55, {})

    def preparer(self):
        v = self.v
        self.tc, self.tr, self.tp = v("frigo:cornell"), v("frigo:réfrigérés"), v("frigo:projeté") - .08
        self.m = Savant(1.5, False, ("B83A3A", "6A1A1E"))
        f = fond([(0, "24365E"), (.55, "3E6A94"), (.70, "4A7AA0"), (1, "1A2A4A")])
        r = np.random.default_rng(6)
        k = dict(bord=("E8F4FF", .8, 4), ombre=(0, 10, 14, .5), relief=.25)
        # étagères de verrerie, floues
        e = piece(W, 900, lambda d: [(d.c.rectangle(0, y, W, 16), d.plein()) for y in (330, 560)], "8AA8C8", "4A6484", **k)
        for y in (330, 560):
            x = 40
            while x < 1040:
                l, h_ = float(r.uniform(44, 84)), float(r.uniform(90, 170))
                a, b = (("7AE0D0", "2A8A8A"), ("F4B04A", "B86A1E"), ("D87AD8", "7A2A8A"), ("9CDCF8", "3E8AC0"), ("F07A6A", "A02A2E"))[int(r.integers(0, 5))]
                e = sur(e, piece(W, 900, lambda d: d.ligne([(x, y), (x + l, y), (x + l * .68, y - h_ * .55), (x + l * .66, y - h_), (x + l * .34, y - h_), (x + l * .32, y - h_ * .55)], True).plein(), a, b, bord=("FFFFFF", .8, 3), ombre=(0, 5, 7, .4), opaque=.85))
                x += l + float(r.uniform(18, 60))
        poser_libre(f, e, 540, 470, 1.0)
        self.fd = cv2.GaussianBlur(f, (0, 0), 6)
        # fanion
        p = piece(760, 300, lambda d: d.ligne([(20, 30), (740, 150), (20, 270)], True).plein(), "D8463C", "8E1A20", bord=("FFE0D0", .9, 5), ombre=(0, 12, 16, .5), relief=.3)
        self.fan = sur(p, piece(760, 300, lambda d: d.ligne([(20, 30), (70, 38), (70, 262), (20, 270)], True).plein(), "FFF4E4", "E0CCB0", ombre=(0, 3, 4, .3)))
        # paillasse, portiques, lames
        self.pa = piece(1300, 760, lambda d: (d.c.rectangle(0, 20, 1300, 76), d.plein()), "F4F8FC", "B4C4D8", bord=("FFFFFF", 1, 5), ombre=(0, 14, 20, .55), relief=.3)
        self.pa = sur(piece(1300, 760, lambda d: (d.c.rectangle(0, 80, 1300, 680), d.plein()), "4A6A92", "1E2E4E", bord=None, ombre=None, relief=.12), self.pa)
        q = piece(460, 900, lambda d: ([(d.c.rectangle(x, 60, 26, 820), d.plein()) for x in (46, 388)], (d.c.rectangle(30, 40, 400, 44), d.plein())), "C8D4E4", "6A7C98", **k)
        self.po = q
        l = piece(400, 330, lambda d: d.ligne([(44, 20), (356, 20), (356, 210), (44, 290)], True).plein(), "F4FAFF", "98AAC0", bord=("FFFFFF", 1, 4), ombre=(0, 9, 12, .5), relief=.25)
        self.la = sur(l, piece(400, 330, lambda d: d.ligne([(44, 284), (356, 204)]).trait(8), "FFFFFF", **SEC))
        self.la = sur(self.la, piece(400, 330, lambda d: (d.c.rectangle(44, 14, 312, 50), d.plein()), "5A6A86", "2A3650", bord=("C8D8F0", .7, 3), ombre=(0, 5, 7, .5)))
        # caméra rapide, de dos
        c = piece(460, 560, lambda d: [d.ligne([(230, 300), (230 + x, 550)]).trait(20) for x in (-150, 0, 150)], "3A4660", "141A2A", bord=("8AA0C8", .6, 3), ombre=(0, 9, 12, .5))
        c = sur(c, piece(460, 560, lambda d: d.courbe([(70, 90), (390, 90), (404, 110), (404, 290), (390, 310), (70, 310), (56, 290), (56, 110)], True, .4).plein(), "3E4A66", "161C2C", bord=("A8BCE0", .8, 4), ombre=(0, 12, 16, .6), relief=.3))
        c = sur(c, piece(460, 560, lambda d: d.ligne([(96, 128), (316, 128), (316, 270), (96, 270)], True).plein(), "BFF0FF", "4A9AC0", bord=("FFFFFF", 1, 3), ombre=None))
        self.ca = sur(c, piece(460, 560, lambda d: [d.rond(360, y, 11).plein() for y in (190, 222, 254)], "E8EEF8", "8A98B0", ombre=(0, 3, 4, .5)))
        self.fl = C.flocon(64, 2)
        self.so = D.soleil(44, "FFF6D0", "FFC24A")
        self.br = [Brouillard(160, 4, "F4FFD8", .7, (200, 900), 2.4, 260, (1.6, 5), 10, .25, (.9, 1.6)), Brouillard(460, 6, "F0FFF0", .85, (500, 2300), 1.7, 220, (1.8, 7), 34, .7, (1.2, 2.2))]

    def image(self, t):
        u, w = self.u(t), t - self.tp
        s = 9 * math.exp(-9 * w) * math.sin(64 * w) if w > 0 else 0
        img = recadrer(self.fd, 1.05 + .05 * u, 540, 900 + .5 * s)
        # fanion
        a = self.deploye(t)
        if a > .01:
            poser_libre(img, self.fan, 200, 330, .84, .02 * math.sin(2.2 * t), 1, ax=.03, ay=.5, sx=max(a, .02))
            self.nom_(img, t)
        # laborantin, entre les deux
        q = pas(self.tp + .05, self.tp + .30, t)
        self.m.poser(img, 540 + 4 * math.sin(1.3 * t), 772 - 10 * q, t, .66, ouvert=1.0 + .1 * q, regard=(mix(.3 * math.sin(1.6 * t), .8, q), .5), sourcil=mix(.1, 1, q), bouche="sourire" if q < .5 else "o", toque=None, lunettes=0, rot=.03 * math.sin(1.4 * t) + .05 * q, clin=q < .1)
        yb = 1392 + s
        poser_libre(img, self.pa, 540, yb - 30, 1.0, 0, 1, ay=.0)
        fr = pas(self.tr - .25, self.tr + .15, t)
        for j, x in enumerate((238, 842)):
            poser_libre(img, self.po, x, yb + 12, .92, 0, 1, ay=.98)
            h = 1 - sat((w + .10) / .10) ** 2 if w < .02 else 0
            g = doux(sat((w - .02) / .40))
            ou = lambda d, k_: poser_moitie(img, x + d * 74 * g, yb + 8, k_, .84, d * .10 * g, (mix(1, .80, fr), mix(1, .94, fr), mix(1, 1.18, fr)) if j else (1, 1, 1))
            if w < 0:
                if j:
                    oignon_frileux(img, x, yb + 8, t, .84, .35 + .65 * fr, 0) if fr > .02 else poser_oignon(img, x, yb + 8, .84, .3)
                else:
                    poser_oignon(img, x, yb + 8, .84, .3)
            else:
                ou(-1, 0)
                ou(1, 1)
            ly = mix(yb - 196, yb - 596, h)
            poser_libre(img, self.la, x, ly, .86, 0, 1, ay=.5) if w < .05 or True else None
            # repère : soleil pour le tiède, flocon pour le froid
            if j:
                poser_libre(img, self.fl, x, yb + 84, 1.0 + .16 * fr * math.sin(6 * t), .5 * t, 1)
            else:
                poser_libre(img, self.so, x, yb + 84, 1.0, .4 * t, 1)
            if w > 0:
                if j:
                    self.br[1].poser(img, x, yb - 250, w, .50, 1.0, .05)
                    gerbe(img, x, yb - 260, w, 46, 5, 1750, .66, 1200, .95, 1.7)
                    gerbe(img, x, yb - 260, w - .22, 34, 9, 1500, .80, 1200, .85, 1.6)
                    halo(img, x, yb - 260, 380, "E8FFF4", .5 * math.exp(-4 * w))
                else:
                    self.br[0].poser(img, x, yb - 230, w, .45, .8, .03)
                    gerbe(img, x, yb - 240, w, 9, 3, 900, .60, 1300, .70, 1.3)
        poser_libre(img, self.ca, 540, 1900 + .4 * s, .92, 0, 1, ay=.98)
        rec = .5 + .5 * math.sin(9 * t)
        N.semer(img, np.float32([[540 + 128 * .92, 1900 - 560 * .92 * .98 + 150 * .92, 12, 1, .2, .18, .55 + .45 * rec]]), 0)
        halo(img, 540 + 118, 1900 - 367, 70, "FF4A3A", .5 * rec)
        eclat(img, .86, .32)
        return img

    def deploye(self, t):
        return ressort(max(t - self.tc + .30, 0) / .9, 1.0, 4.4) if t > self.tc - .30 else 0

    def nom_(self, img, t):
        a = self.deploye(t)
        if a > .6:
            Y.ecrire(img, "Cornell", 232, 330 + 30, "titre", 96, "FFF4E4", pas(.75, 1.0, a), 0, .3, align=-1)

    def textes(self, img, t):
        if Y.A_SEC[0]:
            self.nom_(img, t)

    def moments(self):
        return [self.t0 + .6, self.tc + .3, self.tr + .2, self.tp + .15, self.tp + .55, self.t1 - .15]


# ================================================================ ÉPISODE SUIVANT
class Menthe(PlanCuisine):
    """Le soir, il croque une feuille de menthe : son souffle givre tout… mais le thermomètre, lui, ne bouge pas. Clin d'œil, et à lundi."""
    debut, transition = "outro:debut-0.12", ("fondu", .42)
    nuance = "soir"
    ecrit = (("outro:debut", "outro:menthe-0.35", ["Prochain", "*épisode*"], 88), ("outro:menthe-0.35", None, ["La menthe :", "*froide* ?"], 88))

    def monter(self):
        v = self.v
        self.tm, self.tf, self.tp, self.ts = v("outro:menthe"), v("outro:froide"), v("outro:pas"), v("outro:les")
        self.fe = C.feuille_menthe(250).tex
        # pot de menthe
        w, h = 460, 640
        t = None
        r = np.random.default_rng(4)
        for k in range(9):
            a = -math.pi / 2 + (k - 4) * .20 + float(r.uniform(-.05, .05))
            L = float(r.uniform(210, 330))
            x1, y1 = 230 + L * math.cos(a), 430 + L * math.sin(a)
            g = piece(w, h, lambda d: d.courbe([(230 + (k - 4) * 8, 440), ((230 + x1) / 2 + (k - 4) * 6, (430 + y1) / 2), (x1, y1)]).trait(8), "6AB05A", "2E6A3A", ombre=(0, 4, 5, .35))
            t = g if t is None else sur(t, g)
            for j in range(5):
                f = .30 + .17 * j
                X, Yy = 230 + (x1 - 230) * f, 430 + (y1 - 430) * f
                for s in (-1, 1):
                    b = a + s * 1.05
                    l = 62 * (1.1 - .35 * f)
                    P = [(X, Yy), (X + l * .5 * math.cos(b - .5), Yy + l * .5 * math.sin(b - .5)), (X + l * math.cos(b), Yy + l * math.sin(b)), (X + l * .5 * math.cos(b + .5), Yy + l * .5 * math.sin(b + .5))]
                    t = sur(t, piece(w, h, lambda d: d.courbe(P, True, .9).plein(), *(("9AE08A", "3A9A5A") if (j + k) % 2 else ("7ACC7A", "2A8048")), bord=("F0FFE0", .8, 3), ombre=(0, 4, 6, .4), relief=.34))
        t = sur(t, piece(w, h, lambda d: d.ligne([(130, 440), (330, 440), (306, 620), (154, 620)], True).plein(), "F0E4D0", "B89A78", bord=("FFFFFF", .9, 4), ombre=(0, 12, 16, .5), relief=.3))
        self.pot = sur(t, piece(w, h, lambda d: d.ligne([(116, 418), (344, 418), (338, 466), (122, 466)], True).plein(), "FFFFFF", "D8C4A8", bord=("FFFFFF", .9, 4), ombre=(0, 8, 10, .5)))
        # thermomètre : le niveau ne bougera pas
        d = Dessin(150, 560)
        d.courbe([(44, 50), (75, 20), (106, 50), (106, 390), (132, 450), (110, 520), (75, 536), (40, 520), (18, 450), (44, 390)], True, .6).plein()
        t = decoupe(d.alpha(), "FFFFFF", "D4DCE8", bord=("FFFFFF", 1, 5), ombre=(0, 12, 16, .5), relief=.3)
        t = sur(t, piece(150, 560, lambda d: (d.rond(75, 462, 40).plein(), d.ligne([(75, 250), (75, 462)]).trait(20)), "F4503E", "B01E24", bord=("FFC8B8", .8, 3), ombre=None, relief=.4))
        self.th = sur(t, piece(150, 560, lambda d: [d.ligne([(88, y), (104 if i % 2 else 110, y)]).trait(4) for i, y in enumerate(range(80, 400, 32))], "5A6478", **SEC))
        self.fl = [(C.flocon(int(r.uniform(22, 54)), i % 5), float(r.uniform(-2.9, -.9)), float(r.uniform(260, 820)), float(r.uniform(0, 1.1)), float(r.uniform(0, TAU))) for i in range(34)]
        # givre qui pousse depuis les bords de l'image
        self.gi = self._givre()
        self.gla = [piece(90, 240, lambda d: d.ligne([(12, 6), (78, 6), (45 + 6 * s, 226)], True).plein(), "F4FDFF", "8ACCEC", bord=("FFFFFF", 1, 4), ombre=(0, 6, 8, .35), relief=.35) for s in (-1, 1)]

    def _givre(self):
        r = np.random.default_rng(2)
        d = Dessin(W // 2, H // 2)

        def rameau(x, y, a, L, n):
            if n == 0 or L < 7:
                return
            x1, y1 = x + L * math.cos(a), y + L * math.sin(a)
            d.ligne([(x, y), (x1, y1)]).trait(.9 + .55 * n)
            for q in (.35, .62, .88):
                for s in (-1, 1):
                    rameau(x + L * q * math.cos(a), y + L * q * math.sin(a), a + s * 1.05, L * (.52 - .16 * q), n - 1)
        for i in range(30):
            c = i % 4
            p = float(r.uniform(0, 1))
            x, y = ((p * 540, 0), (p * 540, 960), (0, p * 960), (540, p * 960))[c]
            a = (math.pi / 2, -math.pi / 2, 0, math.pi)[c] + float(r.uniform(-.5, .5))
            rameau(x, y, a, float(r.uniform(60, 150)), 3)
        m = d.alpha()
        y, x = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
        q = np.minimum(np.minimum(x, 540 - x) / 150, np.minimum(y, 960 - y) / 230)
        return m, q

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=-10 + 22 * u, y=6 - 12 * u, z=.04 + .10 * doux(u))
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(690, 1010, 3.2)
        mc = pas(self.tm + .30, self.tm + .42, t)                                                    # il croque
        fr = pas(self.tf - .02, self.tf + .30, t) * (1 - pas(self.tp + .30, self.tp + .9, t))        # il a froid… ou il le croit
        re = pas(self.tp - .15, self.tp + .15, t)                                                    # il regarde le thermomètre
        fi = pas(self.ts, self.ts + .3, t)                                                           # il nous regarde
        cw = math.exp(-((t - self.ts - 1.05) / .13) ** 2)
        rg = (mix(mix(-.75, -1.0, re), 0, fi), mix(mix(.5, .35, re), .1, fi))
        te = (mix(1, .80, fr), mix(1, .95, fr), mix(1, 1.18, fr))
        bo = "sourire" if t < self.tm + .1 else "o" if t < self.tm + .30 else "applique" if t < self.tf - .05 else "grimace" if fr > .55 and re < .5 else "moue" if fi < .3 else "rire"
        tr = 3.4 * math.sin(50 * t) * fr
        en = self.ma.poser(img, x + tr, y + 3 * math.sin(2 * t), t, .96 * k, ouvert=mix(1.0, 1.1, fr) * (1 - cw), regard=rg, sourcil=mix(.2, .9, max(fr, re)), bouche=bo, rot=-.03 + .03 * math.sin(1.3 * t) - .04 * re, teinte=te, clin=False)
        for i, dx in enumerate((-118, -72, -24, 26, 76, 120)):                                       # glaçons au bord de la toque
            X, Yy = en(dx, -262 + abs(dx) * .06)
            poser_libre(img, self.gla[i % 2], X, Yy, (.20, .30, .24, .32, .22, .28)[i] * k * fr + .001, 0, fr, ay=.02)
        d = pas(self.tm + .46, self.tm + .9, t)
        if d > .25:
            mx, my = en(0, -30)
            self.ma.bras(img, x - 150 * k, y + 108 * k, mix(mx - 46, 500, d), mix(my + 34, 1460, d), .96 * k, sens=1, teinte=te)
        self.poser_ardoise(img, cam, t)
        self.pb.poser(img, cam, t, torchon=(820, .0))
        X, Yy, q = cam.point(236, 1262, 2.4)
        halo(img, X, Yy - 260, 380, "D8FFD0", .22)
        poser_libre(img, self.pot, X, Yy + 20, .96 * q, .012 * math.sin(1.4 * t), 1, ay=.97)
        X2, Y2, q2 = cam.point(450, 1290, 2.2)
        poser_libre(img, self.th, X2, Y2 + 10, .84 * q2 * (1 + .05 * re * math.sin(8 * t) * (1 - fi)), .0, 1, ay=.96)
        halo(img, X2, Y2 - 60, 190, "FFB09A", .42 * re * (1 - .6 * fi))
        # la main porte la feuille à la bouche, puis nous salue
        mx, my = en(0, -30)
        p = pas(self.t0 + .9, self.tm + .28, t)
        hx, hy = mix(X + 90, mx - 46, p), mix(Yy - 190, my + 34, p)
        hx, hy = mix(hx, 500, d), mix(hy, 1460, d)
        g = pas(self.ts + .1, self.ts + .45, t)
        if d <= .25:
            feu = lambda im: poser_libre(im, self.fe, hx + mix(-6, 34, p), hy - mix(60, 40, p), .62 * k, mix(-.5, -1.35, p), 1 - mc, ay=.9) if mc < 1 else None
            self.ma.bras(img, x - 150 * k, y + 108 * k, hx, hy, .96 * k, sens=1, teinte=te, objet=feu)
        wx, wy = mix(850, 938, g) + 26 * math.sin(10 * t) * g, mix(1216, 830, g)
        self.ma.bras(img, x + 150 * k, y + 112 * k, wx, wy, .96 * k, sens=-1, teinte=te)
        # souffle glacé : volute et flocons
        if fr > .01:
            sx, sy = en(0, -34)
            C.vapeur(img, sx - 240, sy + 150, 300, 420, t, .7 * fr, 4, 4, "E0F8FF", 46, .6)
            for f, a, v_, d0, ph in self.fl:
                c = (t - self.tf - .05 - d0 * .9)
                if 0 < c < 1.5:
                    z = (1 - math.exp(-1.7 * c)) / 1.7
                    poser_libre(img, f, sx - 20 + v_ * 1.5 * math.cos(a) * z * 1.1, sy + v_ * .9 * math.sin(a) * z + 120 * c * c, .4 + .8 * min(c * 2, 1), ph + 2 * t, min(c * 6, 1) * (1 - pas(1.0, 1.5, c)) * min(fr * 2, 1))
            m, qd = self.gi                                                                          # le givre gagne les bords
            f = np.clip((fr * 1.25 - qd) * 3, 0, 1) * m
            N.voile(img, f.astype(np.float32), col("F4FDFF"), .92)
            N.voile(img, np.clip(fr * .8 - qd[::4, ::4], 0, 1).astype(np.float32), col("BFEAFF"), .30)
        eclat(img, .87, .30)
        o = pas(self.t1 - 1.0, self.t1 - .30, t)                                                     # fermeture à l'iris, façon dessin animé
        if o > 0:
            cx, cy = en(0, -140)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            R = mix(1500, 340, doux(sat(o * 1.4)))
            q = np.hypot(xx - cx, yy - cy) - R
            z = np.clip(q / 3, 0, 1)[..., None]
            img = img * (1 - z) + col("2A6A64") * (1 - .35 * np.exp(-np.maximum(q, 0) / 26))[..., None] * z
        return img

    def moments(self):
        return [self.t0 + .8, self.tm + .2, self.tf + .5, self.tp + .2, self.ts + .9]


PLANS = [Planche, YeuxBien, Coupe, Pleure, Interrogatoire, Plongee, Cellules, Lame, Choc, Tranches, Pression, Jaillit, Vitesse, Atelier, Japon, Change, Coupable, Montee, Cornee, Deluge, Aiguise, Lente, Duel, Lunettes, AuFrigo, Froid, Cornell, Menthe]


# ======================================================================= BANDE-SON : de vrais enregistrements, calés sur les gestes
_b, _lieu = E.bruit, E.lieu


def _chocs_sac(p):
    """Un « pop » à chaque fois qu'une bille jaune touche la paroi du sac (mêmes instants que l'image)."""
    L = []
    for th, ph, vv, e in p.b:
        k = math.ceil((vv * p.t0 + ph) / math.pi)
        while (k * math.pi - ph) / vv < p.t1 - .1:
            t = (k * math.pi - ph) / vv
            if t > p.t0 + .25:
                L.append(_b(t, "pop", -20 + 3 * math.sin(7 * k + th), v=1.1 + .5 * ((k * .37 + th) % 1), pan=.6 * math.cos(th)))
            k += 1
    return L


def _tours(p):
    """Atelier : chaque bille est gobée, mâchée, puis tombe sur le tapis."""
    L = []
    for k in range(5):
        t = p.T0 + k
        if t > p.t1 - .05:
            break
        L += [_b(t - .30, "corde_air", -20, v=1.3, va=(.7, 0)), _b(t, "gloup", -6), _b(t + .10, "croque", -12, d=.34, v=1.1), _b(t + .30, "ding", -18, v=1.3, d=.5)]
        if t + .5 < p.t1:
            L += [_b(t + .50, "pop", -12, v=.9), _b(t + .71, "pose", -9, v=1.7)]
    return L


def _declencheur(a, b, db):
    """Caméra rapide : l'obturateur crépite."""
    return [_b(t, "volet", db + 1.5 * math.sin(9 * i), v=1.25 + .06 * (i % 3)) for i, t in enumerate(np.arange(a, b, .055))]


BANDE_SON = {
    "Planche": lambda p: [_lieu(p, "oiseaux", -17), _lieu(p, "mijote", -22), _b(.10, "grince", -24, v=1.2, pan=-.4), _b(p.tp, "pose", -1, pan=-.25), _b(p.tp + .02, "claves", -20, v=.6, pan=-.25)],
    "YeuxBien": lambda p: [_b(p.t0 - .25, "passage", -11, v=1.1), _lieu(p, "oiseaux", -19), _b(p.tb - .30, "pop", -20, v=1.5), _b(p.tb - .02, "ding", -11, v=1.15), _b(p.tb + .08, "ding", -13, v=1.5, d=.7)],
    "Coupe": lambda p: [_b(p.t0 + .08, "lame_air", -14, v=1.25, pan=.4), _b(p.tc - .15, "corde_air", -7, v=1.1, va=(.6, 0)), _b(p.tc - .01, "tchac", -2), _b(p.tc, "oignon_coupe", -1), _b(p.tc + .05, "pschitt", -13, v=1.2),
                        _b(p.tc + .38, "pose", -10, v=1.3, pan=-.4), _b(p.tc + .42, "pose", -10, v=1.45, pan=.4)],
    "Pleure": lambda p: [_lieu(p, "cocotte", -22, a=p.t0 + .05), _b(p.tq - .08, "arc", -12, d=.5, att=.02, rel=.3), _b(p.tl + .02, "pop", -9, v=.8), _lieu(p, "fontaine", -7, a=p.tl, b=p.t1 + .15, att=.06, rel=.25), _lieu(p, "evier", -9, a=p.tl + .05, b=p.t1 + .2, att=.1, rel=.3)],
    "Interrogatoire": lambda p: [_lieu(p, "frigo_ronron", -15, a=p.t0 + .05, aigu=1100), _lieu(p, "horloge", -15, a=p.t0 + .15), _b(p.t0 + .35, "grince", -15, v=.8, pan=-.2), _b(p.t0 + 1.80, "grince", -17, v=.72, pan=.2), _b(p.tl - .22, "corde_air", -13, v=.8), _b(p.tl + .32, "passage", -8, v=.85)],
    "Plongee": lambda p: [_b(p.t0 - .10, "passage", -6, v=.70), _lieu(p, "eau_profonde", -10), _lieu(p, "paille", -20)] + [_b(p.t0 + .12 + .19 * i, "page", -13, v=1.25 + .06 * i, d=.4, pan=(-.4, .4)[i % 2]) for i in range(6)],
    "Cellules": lambda p: [_lieu(p, "eau_profonde", -9), _lieu(p, "ronfle", -9, a=p.t0 + .30, b=p.t1 - .05, debut=.1), _b(p.ta, "ding", -19, v=1.2)] + _chocs_sac(p),
    "Lame": lambda p: [_lieu(p, "eau_profonde", -11, b=p.tb), _b(p.tl - .36, "lame_air", -5, v=.85), _b(p.tl - .12, "pop", -15, v=1.3, pan=-.4), _b(p.tl - .05, "pop", -15, v=1.5, pan=.4), _b(p.tc, "glace_clac", -4, v=.8), _b(p.tc, "planche", -9, v=1.3, d=.7),
                       _lieu(p, "caoutchouc2", -10, a=p.tc + .14, b=p.tb + .02, att=.1, rel=.03, v=.8), _b(p.tb, "ballon", -1), _b(p.tb + .02, "splat2", -5), _b(p.tb + .03, "plouf", -14, v=1.6, d=1.0)],
    "Choc": lambda p: [_lieu(p, "paille", -19), _b(p.tr - .34, "corde_air", -8, v=.9, va=(.8, .1)), _b(p.tr, "elastique", -3, v=1.1), _b(p.tr + .01, "pop", -5, v=.8), _b(p.tr + .06, "ding", -9, v=1.0)],
    "Tranches": lambda p: [_lieu(p, "oiseaux", -23)] + [x for i, q in enumerate(p.T_) for x in (_b(q - .12, "corde_air", -17, v=1.35), _b(q - .01, "tchac", -2, v=1 + .03 * i), _b(q, "oignon_coupe", -2, v=1 - .04 * i), _b(q + .36, "splat", -14, v=1.2, pan=(-.4, .4, 0)[i]))],
    "Pression": lambda p: [_lieu(p, "caoutchouc2", -10, a=p.ta - .1, b=p.tp, att=.4, rel=.03, v=.72), _lieu(p, "cocotte", -12, a=p.ta + .6, b=p.tp, att=1.9, rel=.03)]
    + [_b(p.ta + (p.tp - p.ta) * (i / 17) ** .62, "tic", -17 + .5 * i, v=1.1 + .02 * i, pan=.5) for i in range(17)]
    + [_b(p.tp, "ballon", 0), _b(p.tp + .01, "glace_clac", -4, pan=.5), _b(p.tp + .05, "verre", -15, v=1.2, pan=.5), _lieu(p, "extincteur", -8, a=p.tp, b=p.t1 + .15, att=.02, rel=.2), _b(p.tp + .03, "pschitt", -5)],
    "Jaillit": lambda p: [_lieu(p, "extincteur", -5, a=p.tj - .02, b=p.t1 + .1, att=.05, rel=.2), _b(p.tj + .08, "passage", -7, v=1.1), _b(p.tj + .10, "elastique2", -11, v=1.2)] + [_b(p.tj + .22 + .13 * i, "tissu", -11 - 2 * i, v=1.1 + .1 * i, pan=.3 + .1 * i) for i in range(4)],
    "Vitesse": lambda p: [_b(p.t0 - .55, "voiture", -8, debut=1.6, d=2.6, att=.3, rel=.5), _lieu(p, "vent_fort", -12, aigu=3600)] + [_b(p.t0 + .10 + .21 * i, "corde_air", -13 + 2 * (i % 2), v=1.0 + .08 * (i % 4), va=(-.8, .8)) for i in range(8)] + [_b(p.t40 + .28, "ding", -13, v=.9)],
    "Atelier": lambda p: [_lieu(p, "machine", -12, a=p.t0 - .1), _lieu(p, "engrenages", -21)] + _tours(p),
    "Japon": lambda p: [_b(p.t0 - .22, "parchemin", -8, v=1.2), _lieu(p, "mer", -16, a=p.t0 + .05), _lieu(p, "oiseaux", -20), _b(p.td - .08, "elastique2", -13, v=1.4), _b(p.ti + .02, "ding", -9, v=1.0), _b(p.ti + .18, "hourra", -12, v=1.05), _b(p.ta - .02, "bol", -17, v=1.3, d=1.6, rel=.9)],
    "Change": lambda p: [_lieu(p, "machine", -14, v=.9), _b(p.tc - .30, "corde_air", -18, v=1.3, va=(.7, 0)), _b(p.tc, "gloup", -5, v=.9), _b(p.tc + .09, "croque", -12, d=.28), _b(p.tc + .32, "elastique", -7, v=.8), _b(p.tc + .30, "pschitt", -11), _b(p.tc + .46, "rire_mechant", -9, v=1.4, d=1.0)],
    "Coupable": lambda p: [_lieu(p, "frigo_ronron", -18, aigu=1200), _b(p.t0 + .06, "pose", -8, v=1.2), _b(p.tg - .02, "flash", -1), _b(p.tg + .10, "polaroid", -13, d=.7, v=1.3), _b(p.tg + .34, "claves", -8, v=.7), _b(p.tg + .42, "claves", -12, v=.9, pan=-.4), _b(p.tg + .47, "claves", -12, v=1.0, pan=.4)],
    "Montee": lambda p: [_lieu(p, "paille", -12, a=p.t0), _lieu(p, "cocotte", -23), _b(p.t0 + .25, "passage", -9, v=.62), _b(p.t0 + .95, "gloussement", -13, v=1.45, pan=-.3), _b(p.t0 + 1.62, "gloussement", -12, v=1.7, pan=.3), _b(p.t1 - .30, "passage", -11, v=1.1)],
    "Cornee": lambda p: [_lieu(p, "arc", -19, a=p.ti, b=p.t1, att=.3, rel=.2)] + [x for i, (q, (X, Y_)) in enumerate(zip(p.ch, p.P)) for x in (_b(q, "elastique", -5, v=(1.0, 1.25, .9, 1.4, 1.1, 1.3, .95)[i], pan=(X - 540) / 400, d=.5), _b(q + .01, "arc", -11, d=.16, att=.005, rel=.1, debut=.5 * i))],
    "Deluge": lambda p: [_lieu(p, "fontaine", -6), _lieu(p, "evier", -8), _lieu(p, "clapotis", -9), _b(p.t0 + .22, "plouf", -9, v=1.1, d=1.6), _b(p.t0 + .80, "couic", -8, pan=-.5, d=.5), _b(p.t0 + 1.55, "couic", -11, v=1.15, pan=-.3, d=.5)] + [_b(p.tz + .10 + .16 * i, "pop", -9, v=.85 + .12 * i, pan=(-.6, .5, -.2, .3, .6)[i]) for i in range(5)],
    "Aiguise": lambda p: [_lieu(p, "affute", -6, a=p.t0 - .05, b=p.t1 - .05, v=.806, debut=.05, att=.15, rel=.2, largeur=0), _lieu(p, "oiseaux", -23)],
    "Lente": lambda p: [_lieu(p, "horloge", -13), _lieu(p, "oiseaux", -21), _b(p.t0 + .16, "oignon_coupe", -9, v=.50), _b(p.t0 + .58, "oignon_coupe", -11, v=.42)],
    "Duel": lambda p: [_lieu(p, "horloge", -16, b=p.te - .1), _b(p.te - .42, "passage", -11, v=1.1), _lieu(p, "hachage", -2, a=p.te - .30, b=p.t1 + .1, v=.84, att=.12, rel=.2, largeur=.2), _lieu(p, "extincteur", -15, a=p.te - .1, b=p.t1 + .15, att=.3), _lieu(p, "evier", -16, a=p.te, b=p.t1 + .1)],
    "Lunettes": lambda p: [_lieu(p, "paille", -20, a=p.t0 + .1), _b(p.tl - .24, "caoutchouc", -9, v=1.0, d=.25), _b(p.tl, "elastique2", -3, v=1.1, d=.7), _b(p.tl, "claves", -6, v=.8), _b(p.tl + .10, "ding", -13, v=1.3)]
    + [x for i, (q, s, *_) in enumerate(p.ch) for x in (_b(q, "splat", -3, v=(1.0, 1.15, .9, 1.25)[i], pan=.35 * s), _b(q + .16, "vitre", -15, v=1.8 + .15 * i, d=.42, pan=.35 * s))],
    "AuFrigo": lambda p: [_lieu(p, "grillons", -17), _b(p.to - .12, "frigo_ouvre", -3, pan=-.2), _lieu(p, "frigo_ronron", -13, a=p.to), _b(p.tg + .05, "pose", -7, v=1.2, pan=-.2), _lieu(p, "gel", -17, a=p.tg)],
    "Froid": lambda p: [_lieu(p, "frigo_ronron", -11), _lieu(p, "hochet", -13, a=p.t0 + .15, b=p.t1 - .1, v=1.15), _b(p.tf - .32, "pop", -11, v=.9), _b(p.tf - .22, "pop", -11, v=1.1), _b(p.tf - .10, "passage", -14, v=1.2), _b(p.ti + .05, "glace_craque", -7), _b(p.ti + .22, "glace_clac", -9, v=1.2), _lieu(p, "gel", -12, a=p.ti)],
    "Cornell": lambda p: [_b(p.t0 - .22, "parchemin", -9, v=1.2), _lieu(p, "frigo_ronron", -20), _b(p.tc - .28, "tissu", -6), _b(p.tc - .16, "tissu", -9, v=1.2), _b(p.tr, "glace_clac", -11, pan=.5), _lieu(p, "hochet", -16, a=p.tr, b=p.tp, v=1.2)] + _declencheur(p.tp - .55, p.t1 - .05, -19)
    + [x for s in (-.45, .45) for x in (_b(p.tp - .14, "lame_air", -11, v=1.5, pan=s, d=.5), _b(p.tp, "tchac", -3, pan=s), _b(p.tp + .01, "oignon_coupe", -3, pan=s))] + [_b(p.tp + .02, "pschitt", -13, pan=-.5), _lieu(p, "extincteur", -6, a=p.tp + .03, b=p.t1 + .1, att=.05, rel=.3, pan=.35), _b(p.tp + .03, "ballon", -8, pan=.45)],
    "Menthe": lambda p: [_lieu(p, "oiseaux", -20, b=p.tm + .3), _lieu(p, "mijote", -22), _b(p.t0 + .92, "buisson", -14, d=.6, pan=-.5), _b(p.tm + .32, "croque", -4), _lieu(p, "vent_fort", -10, a=p.tf - .1, b=p.tp + .5, att=.15, rel=.5), _b(p.tf + .02, "glace_craque", -7), _lieu(p, "gel", -8, a=p.tf, b=p.tp + .5, att=.1, rel=.3),
                         _lieu(p, "hochet", -15, a=p.tf + .15, b=p.tp - .1, v=1.15, att=.05, rel=.1), _b(p.tp + .45, "goutte", -12), _b(p.tp + .72, "goutte2", -14), _lieu(p, "grillons", -21, a=p.tp + .6), _b(p.ts + 1.03, "ding", -9, v=1.2), _b(p.t1 - 1.05, "passage", -12, v=.8)],
}
MIXAGE = dict(musique=-11.0, sons=-11.0, effacement=-8.5, effacement_sons=.75)

# ======================================================================= MUSIQUE : dessin animé, orchestre de chambre (basson, clarinette, trompette bouchée, cordes pincées)
ORCHESTRE = True
MUSIQUE = [("0", "hook:coupele-0.10", ["D", "G", "A7"], "malice", 1.0), ("hook:piquent-0.30", "hook:larmes-0.05", ["Dm"], "montee", .75), ("hook:larmes", "hook:cest-0.15", ["Dm", "A7"], "larmes", .50),
           ("hook:cest-0.05", "indice1:debut-0.05", ["Dm", "Gm"], "enquete", 1.0), ("indice1:debut", "indice1:des", ["Bb"], "ample", .85), ("indice1:des+0.05", "indice1:mais-0.12", ["G", "Em", "D"], "berceuse", 1.0),
           ("indice1:mais-0.05", "indice1:cède", ["Em"], "montee", .95), ("indice1:rencontrent+0.12", "indice1:fin+0.1", ["D"], "vrai", .9),
           ("indice2:debut-0.05", "indice2:en-0.08", ["Dm", "A7"], "enquete", .95), ("indice2:en", "indice2:perce+0.14", ["Bm"], "montee", 1.0), ("indice2:brouillard", "revelation:debut-0.14", ["D", "A7", "D"], "galop", 1.0),
           ("revelation:debut-0.05", "revelation:deuxième-0.48", ["Em", "Am", "B7"], "usine", 1.0), ("revelation:deuxième-0.42", "revelation:le-0.12", ["D"], "japon", 1.05), ("revelation:le-0.05", "revelation:irritant", ["Em"], "usine", .85),
           ("revelation:quon+0.04", "revelation:lacrymal+0.30", ["Dm"], "revelation", .62), ("oeil:debut-0.05", "oeil:yeux-0.14", ["Dm", "Gm"], "enquete", .95), ("oeil:yeux", "oeil:alors-0.12", ["Gm", "A7"], "galop", .85),
           ("oeil:alors-0.05", "oeil:fin+0.35", ["Dm", "Gm", "A7"], "larmes", .60), ("astuce:debut-0.05", "astuce:parce-0.10", ["G", "D", "Em", "A7"], "malice", 1.0), ("astuce:émoussée-0.35", "astuce:et#3-0.14", ["Dm", "A7"], "galop", 1.0),
           ("astuce:et#3-0.05", "astuce:natation-0.02", ["A7"], "malice_douce", 1.0), ("astuce:natation+0.02", "astuce:barrière", ["D"], "vrai", 1.0), ("astuce:barrière", "frigo:debut-0.16", ["G", "D"], "malice", .9),
           ("frigo:debut-0.05", "frigo:parce-0.12", ["Em", "Am"], "enquete", .9), ("frigo:parce-0.05", "frigo:pourtant-0.12", ["Em", "Bm"], "berceuse", .95), ("frigo:pourtant-0.05", "frigo:réfrigérés-0.05", ["Dm"], "enquete", .9),
           ("frigo:réfrigérés", "frigo:projeté-0.08", ["Bb"], "montee", .85), ("frigo:projeté+0.05", "frigo:fin+0.25", ["D", "A7"], "galop", .95),
           ("outro:debut-0.05", "outro:froide-0.05", ["D", "G", "A7"], "malice_douce", 1.0), ("outro:froide", "outro:pas-0.1", ["Em"], "berceuse", .95), ("outro:pas", "outro:les+0.95", ["G", "A7"], "malice_douce", 1.0), ("outro:les+1.03", "fin", ["D"], "vrai", 1.1)]
