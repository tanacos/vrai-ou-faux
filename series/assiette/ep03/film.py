# -*- coding: utf-8 -*-
"""« Pourquoi la menthe semble froide ? », LA SCIENCE DANS L'ASSIETTE, épisode 3, en dessin animé de papier découpé (02/01/2027).

Fil rouge : un procès. Un soir d'hiver, le marmiton croque de la menthe poivrée : sa bouche crie « froid », le thermomètre dit « pas froid ». Qui ment ?
Il instruit l'affaire : au tribunal, dans sa bouche, le long d'un nerf, jusqu'au poste de garde du cerveau ; il démasque le menthol, une fausse clé ; puis il refait l'essai, et le piment avoue le même tour.
Couleurs tenues jusqu'au bout : bleu glacier = le froid et sa porte (TRPM8) ; vert menthe = le menthol et sa fausse clé ; or = le message du nerf ; rouge braise = la chaleur, la capsaïcine et sa porte (TRPV1).
Ce que les images affirment, et rien de plus : la menthe et la bouche restent à la température de la pièce (niveaux de thermomètre illustratifs, sans chiffre, sauf la bande « 25 à 26 °C », seuil selon les sources) ;
des portes (canaux, schéma simplifié) sur les terminaisons nerveuses de la bouche s'ouvrent au froid et envoient un message au cerveau ; le menthol ouvre la même porte sans froid (la « clé » est une image : il se fixe
sur la protéine) ; 2002 : deux laboratoires, chacun de son côté (sans personne dessinée) ; prix Nobel 2021 (médaille de papier, pas la vraie) ; après la menthe, de l'eau à peine fraîche paraît plus froide (la banquise reste
dans une bulle de pensée) ; la capsaïcine du piment ouvre la porte de la chaleur qui brûle. Les visages prêtés aux molécules, à la feuille et au piment sont une plaisanterie."""
import functools
import math

import cv2
import numpy as np

from film import cuisine as C
from film import decors as D
from film import echantillons as E
from film import marmiton as MM
from film import noyau as N
from film import typo as Y
from film import vie as K
from film.base import *  # noqa: F401,F403
from film.marmiton import SEC, alpha, piece, sur
from film.montage import Plan
from film.plans_cuisine import Cam3D, ombre_sol, profondeurs  # noqa: F401
from film.troupe import *  # noqa: F401,F403
from film.voyage import recadrer

CHAPITRES = [("LE MYSTÈRE", "hook"), ("L'ENQUÊTE", "indice1"), ("LA RÉVÉLATION", "revelation"), ("L'ASTUCE", "astuce")]
TEXTE_FIXE = False
GRAIN = .6
QUEUE = 1.6
GLACE, MENTHE, OR_, BRAISE = "8FD8FF", "5FE0A0", "FFC850", "FF5A3A"


# ================================================================ accessoires de l'épisode
@functools.lru_cache(maxsize=4)
def thermo_(h=560, temoin=False):
    """Thermomètre de verre sur socle de bois ; le niveau, dessiné à part, reste vers la température de la pièce (illustratif, aucun chiffre)."""
    w = 170
    d = Dessin(w, h)
    d.courbe([(w / 2 - 31, 50), (w / 2, 20), (w / 2 + 31, 50), (w / 2 + 31, h - 170), (w / 2 + 57, h - 110), (w / 2 + 35, h - 40), (w / 2, h - 24), (w / 2 - 35, h - 40), (w / 2 - 57, h - 110), (w / 2 - 31, h - 170)], True, .6).plein()
    t = decoupe(d.alpha(), "FFFFFF", "D4DCE8", bord=("FFFFFF", 1, 5), ombre=(0, 12, 16, .5), relief=.3)
    t = sur(t, piece(w, h, lambda d: [d.ligne([(w / 2 + 13, y), (w / 2 + (29 if i % 2 else 35), y)]).trait(4) for i, y in enumerate(range(80, h - 190, 30))], "5A6478", **SEC))
    if temoin:                                                                                       # un visage de témoin : deux yeux ronds sur le verre
        t = sur(t, piece(w, h, lambda d: [d.rond(w / 2 + s * 17, 120, 13).plein() for s in (-1, 1)], "FFFFFF", "D8E0EC", bord=("8A94A8", .8, 2), ombre=(0, 3, 4, .4)))
    return t


@functools.lru_cache(maxsize=4)
def colonne_(h=560):
    """Le liquide rouge du thermomètre, en colonne pleine hauteur (coupée à la hauteur voulue au moment de poser)."""
    w = 170
    d = Dessin(w, h)
    d.rond(w / 2, h - 110, 40).plein()
    d.ligne([(w / 2, 60), (w / 2, h - 110)]).trait(20)
    return decoupe(d.alpha(), "F4503E", "B01E24", bord=("FFC8B8", .8, 3), ombre=None, relief=.4)


def poser_thermo(img, x, y, ech=1.0, niveau=.50, rot=0.0, op=1.0, temoin=False, h=560):
    """(x, y) : pied du thermomètre. niveau : 0 (bas de l'échelle) à 1 (haut). Vers .5 = la température de la pièce (illustratif)."""
    t, c = thermo_(h, temoin), colonne_(h)
    poser_libre(img, t, x, y, ech, rot, op, ay=.96)
    yc = (h - 110) - niveau * (h - 180)                                                              # hauteur du liquide dans la texture
    m = c.copy()
    m[:max(int(yc), 0)] = 0
    poser_libre(img, m, x, y, ech, rot, op, ay=.96)
    if temoin:
        for s in (-1, 1):
            X = x + (s * 17 * math.cos(rot) - (120 - .96 * h) * math.sin(rot)) * ech
            Y_ = y + (s * 17 * math.sin(rot) + (120 - .96 * h) * math.cos(rot)) * ech
            poser_libre(img, _pupille(), X, Y_, ech, 0, op)


@functools.lru_cache(maxsize=1)
def _pupille():
    return piece(30, 30, lambda d: d.rond(15, 15, 6.5).plein(), "1C1428", **SEC)


def camera_(img, u, t, z0=1.0, z1=1.12, cx=540, cy=900, dx=40):
    """Mouvement de caméra lent (approche et léger balancement) pour qu'aucun plan ne soit figé."""
    return recadrer(img, mix(max(z0, 1.07), max(z1, 1.09), doux(u)), cx, cy, cx + dx * math.sin(.9 * t), cy + 14 * math.sin(.7 * t))


@functools.lru_cache(maxsize=4)
def poussieres_(graine=3, c=(1, .9, .7)):
    return Poussieres(160, graine, c, 2.6, 0, H, (8, -12))


def schema_(img, t, a, b, y=300, txt="schéma simplifié"):
    """Mention « schéma simplifié » (ou « couleurs symboliques »), en haut à gauche (les sujets occupent le bas)."""
    op = pas(a, a + .3, t) * (1 - pas(b - .3, b, t)) * .80
    if op > .01:
        Y.ecrire(img, txt, 130, y, "moyen", 32, "FFF8EA", op, 0, .9)


SYMB = "schéma simplifié, couleurs symboliques"


@functools.lru_cache(maxsize=2)
def feuille_():
    return C.feuille_menthe(260).tex


@functools.lru_cache(maxsize=1)
def givre_():
    """Givre en rameaux qui pousse depuis les bords de l'image (masque au demi, et la distance au bord)."""
    r = np.random.default_rng(7)
    d = Dessin(W // 2, H // 2)

    def rameau(x, y, a, L, n):
        if n == 0 or L < 7:
            return
        x1, y1 = x + L * math.cos(a), y + L * math.sin(a)
        d.ligne([(x, y), (x1, y1)]).trait(.9 + .55 * n)
        for q in (.35, .62, .88):
            for s in (-1, 1):
                rameau(x + L * q * math.cos(a), y + L * q * math.sin(a), a + s * 1.05, L * (.52 - .16 * q), n - 1)
    for i in range(34):
        c = i % 4
        p = float(r.uniform(0, 1))
        x, y = ((p * 540, 0), (p * 540, 960), (0, p * 960), (540, p * 960))[c]
        a = (math.pi / 2, -math.pi / 2, 0, math.pi)[c] + float(r.uniform(-.5, .5))
        rameau(x, y, a, float(r.uniform(60, 160)), 3)
    m = d.alpha()
    y, x = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
    q = np.minimum(np.minimum(x, 540 - x) / 150, np.minimum(y, 960 - y) / 230)
    return cv2.resize(m, (W, H)), cv2.resize(q, (W, H))


@functools.lru_cache(maxsize=1)
def _festons():
    """Bord festonné d'une bulle de pensée qui fait le tour de l'image (masque de l'extérieur, au quart)."""
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    a = np.arctan2(yy - H / 2, xx - W / 2)
    rx, ry = W / 2 - 70, H / 2 - 90
    r = np.hypot((xx - W / 2) / rx, (yy - H / 2) / ry)
    f = .90 + .05 * np.abs(np.sin(a * 9))
    return cv2.resize(np.clip((r - f) * 30, 0, 1), (W, H))


def reve(img, f, t):
    """La sensation, montrée comme une rêverie : le givre reste dans un cadre festonné de bulle de pensée, autour de l'image."""
    if f <= .01:
        return
    m = _festons()
    givrer(img, f * .9)
    N.voile(img, (m * min(f * 1.5, 1)).astype(np.float32), col("F4FBFF"), .88)
    for i, (x, y, r_) in enumerate(((880, 1560, 22), (930, 1490, 34))):                             # petites bulles de pensée qui y mènent
        poser_libre(img, piece(120, 120, lambda d: d.rond(60, 60, r_).plein(), "FFFFFF", "DCE8F8", ombre=(0, 6, 8, .3)), x, y, min(f * 2, 1))


def givrer(img, f):
    """Le givre gagne depuis les bords : f de 0 à 1."""
    if f <= .01:
        return
    m, q = givre_()
    N.voile(img, (np.clip((f * 1.25 - q) * 3, 0, 1) * m).astype(np.float32), col("F4FDFF"), .92)
    N.voile(img, np.clip(f * .8 - q, 0, 1).astype(np.float32), col("BFEAFF"), .30)


@functools.lru_cache(maxsize=1)
def flocons_():
    r = np.random.default_rng(11)
    return [(C.flocon(int(r.uniform(14, 40)), i % 5), float(r.uniform(0, 1)), float(r.uniform(0, 1)), float(r.uniform(.6, 1.4)), float(r.uniform(0, TAU))) for i in range(40)]


def neige(img, x0, y0, w, h, t, op=1.0, vit=.16, ech=1.0, n=40):
    """Neige qui tombe dans le rectangle (x0, y0, w, h)."""
    for f, px, py, z, ph in flocons_()[:n]:
        y = y0 + ((py + vit * t * z) % 1) * h
        x = x0 + (px * w + 26 * math.sin(1.3 * t + ph) * z) % w
        poser_libre(img, f, x, y, .55 * z * ech, ph + .6 * t, op * .9)


# ================================================================ LE MYSTÈRE
class Croque(PlanCuisine):
    """Un soir, dans la cuisine éclairée par la lampe : le marmiton tient une feuille de menthe poivrée à ses lèvres et la croque. L'ardoise pose la question."""
    debut = 0.0
    nuance = "nuit"
    ecrit = ((0.0, None, ["Pourquoi la menthe", "semble *froide* ?"], 78),)

    def monter(self):
        self.tc = self.v("hook:menthe") + .05                                                         # il croque
        self.tf = self.v("hook:fraîche")
        self.fe = feuille_()
        self.pot = pot_menthe()

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=14 - 30 * u, y=4 - 14 * u, z=.03 + .14 * doux(u))
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(690, 1010, 3.2)
        mc = pas(self.tc, self.tc + .10, t)
        fr = pas(self.tf - .1, self.tf + .4, t)
        bo = "o" if t < self.tc else "applique" if t < self.tc + .35 else "rire"
        en = self.ma.poser(img, x, y + 3 * math.sin(2 * t), t, .96 * k, ouvert=1.0 + .1 * fr, regard=(-.6 + .6 * pas(self.tc - .4, self.tc, t), .45 - .3 * mc), sourcil=.2 + .6 * fr, bouche=bo,
                           rot=-.03 + .02 * math.sin(1.3 * t), clin=False, teinte=(mix(1, .9, fr), mix(1, .97, fr), mix(1, 1.08, fr)))
        self.poser_ardoise(img, cam, t)
        self.pb.poser(img, cam, t, torchon=(820, .0))
        Xp, Yp, q = cam.point(236, 1262, 2.4)
        halo(img, Xp, Yp - 260, 380, "D8FFD0", .20)
        poser_libre(img, self.pot, Xp, Yp + 20, .96 * q, .012 * math.sin(1.4 * t), 1, ay=.97)
        mx, my = en(0, -30)
        p = 1.0                                                                                      # la feuille est déjà à ses lèvres (miniature)
        hx, hy = mix(Xp + 90, mx - 46, p), mix(Yp - 190, my + 34, p)
        r = pas(self.tc + .25, self.tc + .85, t)
        hx, hy = mix(hx, 470, r), mix(hy, 1440, r)
        if r < .3:
            feu = lambda im: poser_libre(im, self.fe, hx + mix(-6, 30, p), hy - mix(60, 36, p), .80 * k, mix(-.4, -1.35, p), 1, ay=.9) if mc < 1 else poser_libre(im, self.fe, hx + 30, hy - 36, .80 * k, -1.35, 1, ay=.9, sx=.55)
            self.ma.bras(img, x - 150 * k, y + 108 * k, hx, hy, .96 * k, sens=1, objet=feu)
        else:
            self.ma.bras(img, x - 150 * k, y + 108 * k, hx, hy, .96 * k, sens=1)
        self.ma.bras(img, x + 150 * k, y + 112 * k, 850 + 4 * math.sin(1.9 * t), 1218, .96 * k, sens=-1)
        coins_sombres(img, .30)
        img *= .93
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [0.0, self.tc - .1, self.tc + .2, self.t1 - .1]


@functools.lru_cache(maxsize=1)
def pot_menthe():
    """Pot de menthe poivrée en papier : tiges, feuilles par paires, pot de faïence."""
    w, h = 460, 640
    t = None
    r = np.random.default_rng(9)
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * .20 + float(r.uniform(-.05, .05))
        L = float(r.uniform(210, 330))
        x1, y1 = 230 + L * math.cos(a), 430 + L * math.sin(a)
        g = piece(w, h, lambda d: d.courbe([(230 + (k - 4) * 8, 440), ((230 + x1) / 2 + (k - 4) * 6, (430 + y1) / 2), (x1, y1)]).trait(8), "7A5A8A", "3E2A4E", ombre=(0, 4, 5, .35))   # tiges violacées : menthe poivrée
        t = g if t is None else sur(t, g)
        for j in range(5):
            f = .30 + .17 * j
            X, Yy = 230 + (x1 - 230) * f, 430 + (y1 - 430) * f
            for s in (-1, 1):
                b = a + s * 1.05
                l = 62 * (1.1 - .35 * f)
                P = [(X, Yy), (X + l * .5 * math.cos(b - .5), Yy + l * .5 * math.sin(b - .5)), (X + l * math.cos(b), Yy + l * math.sin(b)), (X + l * .5 * math.cos(b + .5), Yy + l * .5 * math.sin(b + .5))]
                t = sur(t, piece(w, h, lambda d: d.courbe(P, True, .9).plein(), *(("8ADA8A", "2E8A52") if (j + k) % 2 else ("6AC47A", "1E6E44")), bord=("F0FFE0", .8, 3), ombre=(0, 4, 6, .4), relief=.34))
    t = sur(t, piece(w, h, lambda d: d.ligne([(130, 440), (330, 440), (306, 620), (154, 620)], True).plein(), "5A8AC8", "22447A", bord=("FFFFFF", .9, 4), ombre=(0, 12, 16, .5), relief=.3))
    t = sur(t, piece(w, h, lambda d: [d.rond(180 + 50 * i, 530, 12).plein() for i in range(3)], "FFFFFF", "C8D8F0", ombre=(0, 2, 3, .3)))
    return sur(t, piece(w, h, lambda d: d.ligne([(116, 418), (344, 418), (338, 466), (122, 466)], True).plein(), "7AAAE8", "2E5A9A", bord=("FFFFFF", .9, 4), ombre=(0, 8, 10, .5)))


class Givre(Plan):
    """Gros plan : la sensation de fraîcheur. Il ouvre de grands yeux ; un cadre de givre imaginaire, festonné comme une bulle de pensée, gagne les bords de l'image (ce qu'il ressent, pas un vrai froid : rien ne gèle sur lui) ; sur « hiver », une écharpe de laine s'enroule d'un coup autour de son cou (gag)."""
    debut, transition = "hook:et-0.10", ("traversee", .40, dict(cx=690, cy=900, flash=.05))

    def preparer(self):
        self.tf, self.th = self.v("hook:fraîche"), self.v("hook:dhiver")
        self.bg, self.m = cuisine_floue("nuit"), grand_marmiton()
        self.bo, self.ec = tenue_hiver()
        r = np.random.default_rng(3)
        self.fl = [(C.flocon(int(r.uniform(22, 54)), i % 5), float(r.uniform(-2.7, -.5)), float(r.uniform(300, 900)), float(r.uniform(0, 1.2)), float(r.uniform(0, TAU))) for i in range(30)]
        self.gla = [piece(90, 240, lambda d: d.ligne([(12, 6), (78, 6), (45 + 6 * s, 226)], True).plein(), "F4FDFF", "8ACCEC", bord=("FFFFFF", 1, 4), ombre=(0, 6, 8, .35), relief=.35) for s in (-1, 1)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        fr = pas(self.tf - .15, self.tf + .35, t)
        hv = pas(self.th - .25, self.th + .15, t)
        img = recadrer(self.bg, 1.04 + .10 * u, 540, 900)
        x, y = 540, 1400 + 4 * math.sin(3 * t)
        te = (1, 1, 1)
        en = self.m.poser(img, x, y, t, 1.22 + .06 * u, ouvert=1.05 + .15 * fr, regard=(.5 * math.sin(2 * t), -.5 * fr), sourcil=mix(.3, 1.0, fr), bouche="o" if fr < .5 else "rire", rot=.02 * math.sin(1.5 * t), teinte=te, clin=False)
        # écharpe et bonnet, posés d'un coup (« pouf ») sur « hiver »
        if hv > .01:
            ex, ey = en(0, 236)
            s = ressort(max(t - self.th + .25, 0) / .4, 1.4, 6) if t > self.th - .25 else 0
            poser_libre(img, self.ec, ex, ey, 1.22 * 1.9 * .62 * min(s, 1.08) + .01, .03 * math.sin(2 * t), hv)
        reve(img, fr, t)
        givrer(img, fr * .9)
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [self.t0 + .3, self.tf + .4, self.th + .3]


class Thermo(Plan):
    """Sur la planche : il pose un thermomètre contre la feuille de menthe et le tapote ; le liquide rouge ne descend pas, il reste à la température de la pièce (niveau illustratif, sans chiffre)."""
    debut, transition = "hook:pourtant-0.10", ("glisse", .40, dict(sens=-1))

    def preparer(self):
        v = self.v
        self.tp, self.tt, self.tr = v("hook:pose"), v("hook:thermomètre"), v("hook:reste")
        self.bg = cuisine_floue("nuit", 330, 160, 1.6, 11)
        self.pl, self.pbo = planche(1000, 250), plan_bois()
        self.fe = feuille_()
        self.m = marmiton()

    def image(self, t):
        u = self.u(t)
        img = recadrer(self.bg, 1.06 + .05 * u, 540, 820)
        cam = Camera(z=.03 * u)
        self.pbo.poser(img, cam, t, 1120, 2.0, torchon=None)
        poser_libre(img, self.pl, 540, 1340, 1.0, 0, 1)
        # la feuille, couchée sur la planche, qui frémit
        poser_libre(img, self.fe, 300, 1300, 1.15, -1.45 + .02 * math.sin(3 * t), 1, ay=.9)
        # le marmiton, en retrait à droite, regarde, penché
        a = pas(self.tr - .2, self.tr + .4, t)
        self.m.poser(img, 880, 860 + 10 * a, t, .80, ouvert=.95 + .15 * a, regard=(-.8, .7), sourcil=.1 + .7 * a, bouche="moue" if a < .5 else "o", rot=-.10 - .05 * a)
        # le thermomètre descend, tenu par le haut, se pose contre la feuille, puis on le tapote
        f = pas(self.tp - .35, self.tt + .2, t)
        y = mix(860, 1300, doux(f))
        choc = sum(math.exp(-((t - q) / .06) ** 2) for q in (self.tr + .05, self.tr + .45))
        rot = .05 * math.sin(30 * (t - self.tr)) * pas(self.tr, self.tr + .1, t) * math.exp(-3 * max(t - self.tr, 0))
        ni = .50 + .010 * math.sin(2.3 * t)                                                          # le niveau ne bouge pas
        om = Dessin(300, 90)
        om.rond(150, 45, 110, 20).plein()
        poser_libre(img, decoupe(flou(om.alpha(), 9), "2A1A10", **{**SEC, "opaque": .5 * f}), 560, 1305, 1.0)
        poser_thermo(img, 560, y, 1.25, ni, rot, 1)
        g = pas(self.tt + .25, self.tr - .1, t)                                                      # la main lâche le haut du verre, puis tapote le tube
        hx, hy = mix(560, 640 - 20 * choc, g), mix(y - 650, 1000, g)
        self.m.bras(img, 790, 990, hx, hy, .80, sens=-1)
        halo(img, 560, 1000, 220, "FFB09A", .25 * pas(self.tr - .1, self.tr + .2, t))
        img = camera_(img, self.u(t), t, 1.0, 1.10, 560, 1100, 40)
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [self.tp, self.tt + .3, self.tr + .5, self.t1 - .1]


class QuiMent(Plan):
    """Deux suspects sous deux projecteurs : la feuille de menthe, l'air innocent, et le thermomètre, qui transpire ; entre eux, le marmiton lève sa loupe. « Qui te ment ? »"""
    debut, transition = "hook:alors-0.14", ("fondu", .30)

    def preparer(self):
        self.ta, self.tm = self.v("hook:alors"), self.v("hook:ment")
        self.carton("hook:alors", self.t1 + .1, ["Qui te", "*ment* ?"], taille=112, y=330, voile=.30, c_voile="0A0814")
        self.fd = fond([(0, "141A34"), (.5, "2A3458"), (1, "0E1020")])
        self.fe = feuille_()
        self.m, self.lo = marmiton(), loupe()
        self.yeux = piece(160, 80, lambda d: [d.rond(80 + s * 34, 40, 22).plein() for s in (-1, 1)], "FFFFFF", "D8E0EC", bord=("3A5A3A", .8, 3), ombre=(0, 3, 4, .4))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        for X, c in ((270, "C8FFE0"), (810, "FFE0C8")):                                              # deux cônes de lumière
            D.faisceau(img, X, -40, X, 1500, 60, 380, c, .50, t, 2)
            halo(img, X, 1250, 380, c, .25)
        # la feuille suspecte
        s = math.sin(2.4 * t)
        poser_libre(img, self.fe, 230, 1240, 1.9, .04 * s, 1, ay=.9)
        poser_libre(img, self.yeux, 230, 880, 1.15, .04 * s, 1)
        g = (math.sin(1.3 * t), -.2)
        for q in (-1, 1):
            poser_libre(img, _pupille(), 230 + q * 39 + 8 * g[0], 880 + 5 * g[1], 1.3, 0, 1)
        # le thermomètre suspect, qui sue
        poser_thermo(img, 850, 1250, 1.55, .50 + .01 * math.sin(3 * t), .03 * math.sin(1.9 * t), 1, temoin=True)
        for i in range(3):
            c = (w * 1.3 + i * .33) % 1
            poser_libre(img, goutte(), 905 + 22 * i, 560 + 180 * c, .40, 0, .9 * math.sin(math.pi * c))
        # le marmiton, au milieu et plus bas, loupe levée vers l'un puis vers l'autre
        a = pas(self.tm - .3, self.tm + .1, t)
        rg = (math.sin(2.2 * w) * .9, .0)
        x, y = 540, 1520 + 6 * math.sin(2 * t)
        self.m.poser(img, x, y, t, .82, ouvert=.70 + .3 * a, regard=rg, sourcil=-.3 + .9 * a, bouche="moue", rot=.03 * math.sin(1.1 * t))
        tx, an = self.lo
        lx, ly = 540 + 230 * rg[0], 1200
        self.m.bras(img, x + (110 if rg[0] > 0 else -110), y + 96, lx + 20 * (1 if rg[0] > 0 else -1), ly + 170, .82, sens=-1 if rg[0] > 0 else 1, objet=lambda im: poser_libre(im, tx, lx, ly, .50, -.5 * (1 if rg[0] > 0 else -1), 1, ax=an[0], ay=an[1]))
        coins_sombres(img, .25)
        eclat(img, .80, .40)
        return img

    def moments(self):
        return [self.ta + .2, self.tm + .2]


# ================================================================ L'ENQUÊTE
@functools.lru_cache(maxsize=1)
def tribunal_():
    """Salle d'audience en papier : boiseries, grand pupitre du juge, barre des témoins à gauche, box de l'accusée à droite (textures fond et devant)."""
    fd = fond([(0, "3A2418"), (.55, "5A3822"), (1, "24160E")])
    d = Dessin(W, H)
    for i in range(7):                                                                              # panneaux de boiserie
        x = 40 + 150 * i
        d.ligne([(x, 180), (x + 130, 180), (x + 130, 900), (x, 900)], True).plein()
    fd = sur(vers8(fd, np.ones((H, W), np.float32)), decoupe(d.alpha(), "7A4A2A", "4A2A18", bord=("C8905A", .6, 3), ombre=(0, 6, 9, .5), relief=.3))
    fd = sur(fd, piece(W, H, lambda d: d.ligne([(0, 150), (W, 150), (W, 190), (0, 190)], True).plein(), "A8703E", "5A3418", bord=("E8B880", .7, 3), ombre=(0, 8, 10, .5)))
    fd = sur(fd, piece(W, H, lambda d: d.rond(540, 110, 86).plein(), "E8C070", "8A5E26", bord=("FFF0C0", .9, 4), ombre=(0, 8, 10, .5), relief=.4))        # l'horloge
    fd = sur(fd, piece(W, H, lambda d: (d.ligne([(540, 110), (540, 52)]).trait(8), d.ligne([(540, 110), (582, 128)]).trait(8)), "3A2418", **SEC))
    pup = piece(W, 700, lambda d: d.ligne([(120, 80), (960, 80), (1000, 660), (80, 660)], True).plein(), "8A5230", "4A2614", bord=("E8B47A", .8, 4), ombre=(0, 16, 22, .6), relief=.3)
    pup = sur(pup, piece(W, 700, lambda d: d.ligne([(90, 40), (990, 40), (990, 110), (90, 110)], True).plein(), "B07A44", "6A3E1E", bord=("F4CC8A", .8, 4), ombre=(0, 8, 12, .55)))
    pup = sur(pup, piece(W, 700, lambda d: [d.ligne([(x, 200), (x + 180, 200), (x + 180, 560), (x, 560)], True).plein() for x in (200, 450, 700)], "6A3A1E", "3E200E", bord=("C8905A", .5, 3), ombre=(0, 4, 6, .4)))
    pup = sur(pup, piece(W, 700, lambda d: d.rond(540, 380, 90).plein(), "E8C070", "8A5E26", bord=("FFF0C0", .9, 4), ombre=(0, 6, 8, .5), relief=.4))   # écusson : une balance
    pup = sur(pup, piece(W, 700, lambda d: (d.ligne([(540, 320), (540, 440)]).trait(8), d.ligne([(480, 340), (600, 340)]).trait(7), d.rond(480, 390, 26, 10).plein(), d.rond(600, 390, 26, 10).plein(),
                                             d.ligne([(480, 340), (470, 385)]).trait(3), d.ligne([(480, 340), (490, 385)]).trait(3), d.ligne([(600, 340), (590, 385)]).trait(3), d.ligne([(600, 340), (610, 385)]).trait(3)), "6A4414", **SEC))
    barre = piece(460, 520, lambda d: d.ligne([(20, 120), (440, 120), (440, 500), (20, 500)], True).plein(), "9A6236", "5A3018", bord=("E8B47A", .8, 4), ombre=(0, 12, 18, .55), relief=.3)
    barre = sur(barre, piece(460, 520, lambda d: d.ligne([(0, 96), (460, 96), (460, 136), (0, 136)], True).plein(), "C08A50", "7A4A24", bord=("F4CC8A", .8, 3), ombre=(0, 6, 9, .5)))
    barre = sur(barre, piece(460, 520, lambda d: [d.ligne([(x, 150), (x, 490)]).trait(16) for x in (70, 150, 230, 310, 390)], "7A4424", "4A2610", bord=("D8A064", .5, 2), ombre=(0, 3, 4, .4)))
    return fd.astype(np.float32)[..., :3] / 255 if fd.shape[-1] == 4 else fd, pup, barre


@functools.lru_cache(maxsize=1)
def maillet_():
    t = piece(300, 300, lambda d: d.ligne([(140, 110), (160, 110), (168, 290), (132, 290)], True).plein(), "8A5230", "4A2614", bord=("E8B47A", .7, 3), ombre=(0, 5, 7, .45))
    return sur(t, piece(300, 300, lambda d: d.ligne([(60, 40), (240, 40), (240, 120), (60, 120)], True).plein(), "A86A38", "5A3418", bord=("F4CC8A", .8, 4), ombre=(0, 8, 10, .5), relief=.35))


class Tribunal(Plan):
    """Au tribunal : le thermomètre, à la barre des témoins, garde son niveau ; le marmiton, juge en toque, frappe du maillet ; dans son box, la feuille de menthe, qui n'est pas froide, sourit en coin."""
    debut, transition = "indice1:debut-0.12", ("page", .50)

    def preparer(self):
        v = self.v
        self.tv, self.tm = v("indice1:vrai"), v("indice1:froide")
        self.fd, self.pup, self.bar = tribunal_()
        self.m, self.fe, self.ma = marmiton(), feuille_(), maillet_()
        self.po = Poussieres(120, 9, (1, .9, .7), 2.4, 0, H, (4, -8))
        self.yeux = piece(160, 80, lambda d: [d.rond(80 + s * 34, 40, 22).plein() for s in (-1, 1)], "FFFFFF", "D8E0EC", bord=("3A5A3A", .8, 3), ombre=(0, 3, 4, .4))

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy() if self.fd.ndim == 3 and self.fd.shape[-1] == 3 else self.fd[..., :3].astype(np.float32) / 255
        img = recadrer(img, 1.0 + .06 * u, 540, 700)
        halo(img, 540, 620, 700, "FFD8A0", .30)
        # le juge
        f = pas(self.tv - .35, self.tv - .02, t) * (1 - pas(self.tv + .02, self.tv + .25, t))
        x, y = 540, 760 + 3 * math.sin(2 * t)
        self.m.poser(img, x, y, t, .78, ouvert=.8 + .2 * f, regard=(-.7 + 1.3 * pas(self.tm - .5, self.tm, t), .4), sourcil=.1 + .6 * f, bouche="moue" if t < self.tv else "sourire", rot=.02 * math.sin(1.1 * t))
        a = mix(-1.1, .35, f)
        hx, hy = 700 + 120 * math.cos(a), 880 - 120 * math.sin(a) * .4
        self.m.bras(img, x + 110, y + 90, hx, hy, .78, sens=-1, objet=lambda im: poser_libre(im, self.ma, hx + 20, hy - 60, .8, a, 1, ay=.9))
        poser_libre(img, self.pup, 540, 1180, 1.0, 0, 1)
        choc = math.exp(-((t - self.tv) / .06) ** 2)
        halo(img, 800, 900, 160, "FFF0C0", .6 * choc)
        # le témoin : le thermomètre, niveau constant
        poser_thermo(img, 250, 1520, 1.15, .50 + .008 * math.sin(2 * t), .02 * math.sin(1.4 * t), 1, temoin=True)
        poser_libre(img, self.bar, 250, 1640, 1.0, 0, 1)
        # l'accusée : la feuille, dans son box, sourire en coin
        b = pas(self.tm - .3, self.tm + .2, t)
        poser_libre(img, self.fe, 830, 1500, 1.35, .05 * math.sin(2.2 * t) - .12 * b, 1, ay=.9)
        poser_libre(img, self.yeux, 830 + 12 * b, 1230, .9, -.1 * b, 1)
        for q in (-1, 1):
            poser_libre(img, _pupille(), 830 + 12 * b + q * 30 - 10, 1232, 1.0, 0, 1)
        poser_libre(img, self.bar, 830, 1660, 1.0, 0, 1)
        self.po.poser(img, Camera(), t, .8)
        img = camera_(img, self.u(t), t, 1.0, 1.08, 540, 1000, 30)
        eclat(img, .86, .30)
        return img

    def moments(self):
        return [self.t0 + .3, self.tv + .02, self.tm + .2]


@functools.lru_cache(maxsize=1)
def bouche_():
    """L'intérieur de la bouche en papier, vu de face : palais sombre, rangées de dents en haut et en bas, langue rose couverte de papilles (décor schématique)."""
    fd = fond([(0, "4A0E1E"), (.5, "7A1E30"), (1, "3A0A16")]).astype(np.float32)
    d = Dessin(W, H)
    d.courbe([(-60, 1120), (200, 980), (540, 930), (880, 980), (1140, 1120), (1140, 2000), (-60, 2000)], True, .7).plein()
    lg = decoupe(d.alpha(), "F08A9A", "B8465A", bord=("FFC8D0", .8, 5), ombre=(0, -10, 18, .5), relief=.35, lum=[(540, 1100, 380, "FFD0D8", .35)])
    r = np.random.default_rng(5)
    pp = Dessin(W, H)
    for _ in range(170):
        x, y = float(r.uniform(0, W)), float(r.uniform(1000, 1900))
        pp.rond(x, y, float(r.uniform(7, 15))).plein()
    lg = sur(lg, decoupe(pp.alpha() * d.alpha(), "FFB0BE", "D86A7E", bord=("FFE0E6", .6, 2), ombre=(0, 2, 3, .3), relief=.3))
    lg = sur(lg, piece(W, H, lambda d: d.courbe([(540, 1000), (545, 1400), (540, 1920)]).trait(10), "B8465A", **{**SEC, "opaque": .5}))
    dh = piece(W, 400, lambda d: [d.courbe([(x - 62, 0), (x + 62, 0), (x + 58, 150 + 30 * math.cos((x - 540) / 300)), (x, 190 + 30 * math.cos((x - 540) / 300)), (x - 58, 150 + 30 * math.cos((x - 540) / 300))], True, .5).plein() for x in range(40, 1100, 135)], "FFFFF4", "D8D4C0", bord=("FFFFFF", 1, 4), ombre=(0, 10, 14, .5), relief=.3)
    gh = piece(W, 400, lambda d: d.courbe([(-40, 0), (1120, 0), (1120, 60), (540, 120), (-40, 60)], True, .6).plein(), "D8506A", "8A1E36", bord=("FF9AAE", .6, 3), ombre=(0, 8, 12, .5))
    return fd, lg, sur(dh, gh)


class Bouche(Plan):
    """On entre dans sa bouche grande ouverte : un petit thermomètre planté sur la langue, comme un drapeau, reste haut, à la température du corps (plus haut que celui de la feuille) : la bouche ne se refroidit pas (niveau illustratif, sans chiffre)."""
    debut, transition = "indice1:et-0.12", ("traversee", .45, dict(cx=540, cy=1000, flash=.04))

    def preparer(self):
        self.tb = self.v("indice1:refroidit")
        self.fd, self.lg, self.dh = bouche_()
        self.po = Poussieres(80, 4, (1, .8, .85), 2.0, 0, H, (3, -6))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        z = 1.0 + .10 * u
        halo(img, 540, 760, 600, "FF8A9A", .25)
        k = np.zeros_like(img)
        N.poser(img, self.lg, [[z, 0, 540 - z * 540], [0, z, 1100 - z * 1100 + 20 * math.sin(1.6 * t)]], 1)
        # le thermomètre sur la langue, qui oscille un peu, niveau constant
        poser_thermo(img, 540, 1240 + 20 * math.sin(1.6 * t), 1.15 * z, .80 + .008 * math.sin(2 * t), .05 * math.sin(2.1 * t), 1)
        a = pas(self.tb - .2, self.tb + .3, t)
        halo(img, 540, 1100, 260, "FFB0A0", .30 * a)
        # dents du haut (qui descendent un peu, la bouche se referme à moitié) et du bas, au bord
        poser_libre(img, self.dh, 540, -40 + 60 * u, z, 0, 1, ay=0)
        poser_libre(img, self.dh, 540, H + 40 - 30 * u, z, math.pi, 1, ay=0)
        self.po.poser(img, Camera(), t, .6)
        eclat(img, .86, .26)
        return img

    def moments(self):
        return [self.t0 + .3, self.tb + .2, self.t1 - .1]


@functools.lru_cache(maxsize=1)
def tissu_():
    """La langue en coupe : en haut la surface rose et ses papilles, dessous des couches de tissu ; des fils nerveux dorés montent et se ramifient jusque sous la surface (schéma simplifié)."""
    fd = fond([(0, "2A0A18"), (.25, "8A2A44"), (.27, "C8506A"), (1, "5A1428")]).astype(np.float32)
    d = Dessin(W, H)
    d.courbe([(-40, 560), (120, 520), (260, 560), (400, 510), (540, 555), (680, 505), (820, 560), (960, 515), (1120, 555), (1120, 700), (-40, 700)], True, .8).plein()
    surf = decoupe(d.alpha(), "F49AAA", "C85A70", bord=("FFD8E0", .9, 5), ombre=(0, 8, 12, .5), relief=.35)
    r = np.random.default_rng(8)
    c = Dessin(W, H)
    for _ in range(60):                                                                             # cellules du tissu, en pavés ronds
        x, y = float(r.uniform(0, W)), float(r.uniform(720, 1900))
        c.rond(x, y, float(r.uniform(40, 80)), float(r.uniform(28, 50))).plein()
    cel = decoupe(c.alpha() * .55, "B8405A", "7A1E36", bord=("E888A0", .4, 3), ombre=(0, 4, 6, .35), relief=.25)
    return fd, surf, cel


@functools.lru_cache(maxsize=1)
def sentinelle_():
    """Bout d'une terminaison nerveuse : un bouton doré à deux grands yeux (le film lui prête un regard)."""
    t = piece(120, 120, lambda d: d.rond(60, 60, 44).plein(), "FFE08A", "C8901E", bord=("FFF6C8", .9, 4), ombre=(0, 6, 9, .5), relief=.4)
    bl = piece(120, 120, lambda d: [d.rond(60 + s * 19, 54, 16).plein() for s in (-1, 1)], "FFFFFF", "DDE4F0", bord=("8A6A1E", .8, 2), ombre=(0, 2, 3, .4))
    pa = piece(120, 120, lambda d: [d.rond(60 + s * 19, 54, 17).plein() for s in (-1, 1)], "E8B84A", "A8781E", bord=("FFF0C0", .6, 2), ombre=None)
    return t, bl, pa


def poser_sentinelle(img, x, y, t, oeil, rg, ph):
    t_, bl, pa = sentinelle_()
    poser_libre(img, t_, x, y, 1.0, .05 * math.sin(2 * t + ph), 1)
    poser_libre(img, bl, x, y, 1.0, 0, 1)
    for s in (-1, 1):
        poser_libre(img, _pupille(), x + s * 19 + 6 * rg[0], y - 6 + 6 * rg[1], 1.2, 0, 1)
    clin = math.exp(-((((t + ph * .37) % 2.9) - 1.4) / .06) ** 2)
    f = 1 - min(max(oeil, 0), 1) * (1 - clin)
    if f > .02:                                                                                     # paupière qui descend
        h = pa.copy()
        h[int(54 - 17 + 34 * f):] = 0
        poser_libre(img, h, x, y, 1.0, 0, 1)


def nerf_(seed, x0, y0, x1, y1, n=3):
    """Une fibre nerveuse qui monte de (x0, y0) vers (x1, y1) et se ramifie en n terminaisons ; renvoie (points de la fibre, bouts)."""
    r = np.random.default_rng(seed)
    P = [(x0 + (x1 - x0) * f + 40 * math.sin(6 * f + seed), y0 + (y1 - y0) * f) for f in np.linspace(0, 1, 9)]
    bouts = []
    for k in range(n):
        a = -math.pi / 2 + (k - (n - 1) / 2) * .9 + float(r.uniform(-.1, .1))
        L = float(r.uniform(90, 120))
        bouts.append((x1 + L * math.cos(a), y1 + L * math.sin(a)))
    return P, bouts


class Nerfs(Plan):
    """Sous la surface de la langue (en coupe) : des terminaisons nerveuses dorées montent jusque sous la surface et guettent, comme des sentinelles aux yeux qui s'ouvrent (schéma simplifié)."""
    debut, transition = "indice1:mais-0.10", ("traversee", .45, dict(cx=540, cy=700, flash=.05))

    def preparer(self):
        v = self.v
        self.tg, self.ti = v("indice1:guettent"), v("indice1:interroger")
        self.gros = 0
        self.fd, self.su, self.ce = tissu_()
        self.N = [nerf_(i, 130 + 205 * i, 2000, 130 + 205 * i + 30 * (-1) ** i, 860, 2) for i in range(5)]
        self.oe = sentinelle_()
        self.lam = MM.CuisineVivante.__dict__["_lampe"](type("L", (), {"nu": "soir"})())

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = recadrer(self.fd, 1.0 + .05 * u, 540, 900)
        N.poser(img, self.ce, [[1, 0, 0], [0, 1, -30 * u]], 1)
        d = Dessin(W // 2, H // 2)
        for P, bouts in self.N:
            d.courbe([(x / 2, y / 2) for x, y in P]).trait(9)
            for bx, by in bouts:
                d.courbe([(P[-1][0] / 2, P[-1][1] / 2), ((P[-1][0] + bx) / 4 + 6, (P[-1][1] + by) / 4), (bx / 2, by / 2)]).trait(5)
        m = cv2.resize(d.alpha(), (W, H))
        N.poser(img, decoupe(m, "FFE08A", "C8901E", bord=("FFF6C8", .8, 3), ombre=(0, 6, 9, .5), relief=.35), [[1, 0, 0], [0, 1, 0]], 1)
        # une impulsion de lumière qui court le long des fibres, doucement (elles guettent)
        for i, (P, bouts) in enumerate(self.N):
            f = (w * .6 + .23 * i) % 1
            j = int(f * (len(P) - 1))
            x, y = mix(P[j][0], P[min(j + 1, len(P) - 1)][0], f * (len(P) - 1) - j), mix(P[j][1], P[min(j + 1, len(P) - 1)][1], f * (len(P) - 1) - j)
            halo(img, x, y, 60, OR_, .35)
        poser_libre(img, self.su, 540, 605, 1.0, 0, 1) if False else N.poser(img, self.su, [[1, 0, 0], [0, 1, 0]], 1)
        # les sentinelles : un œil au bout de chaque terminaison
        g = pas(self.tg - .3, self.tg + .2, t)
        li = pas(self.ti - .35, self.ti + .1, t)
        for i, (P, bouts) in enumerate(self.N):
            for k, (bx, by) in enumerate(bouts):
                rg = (math.sin(1.7 * t + i + k), -1) if li < .5 else (0, -1)
                poser_sentinelle(img, bx, by + 6, t, .3 + .7 * g - .5 * li, rg, i + 2 * k)
        # la lampe d'interrogatoire descend dans la surface
        if li > .01:
            lx, ly = (540 + 60 * math.sin(2.4 * w), mix(-300, 320, doux(li))) if not self.gros else (335 + 30 * math.sin(2.4 * w), mix(300, 650, doux(li)))
            D.faisceau(img, lx, ly + 40, lx, 1100, 80, 700, "FFE8B0", .55 * li, t, 3)
            poser_libre(img, self.lam, lx, ly, 1.2, .1 * math.sin(2.4 * w), 1, ay=.62)
            halo(img, lx, ly + 30, 200, "FFF0B8", .9 * li)
        schema_(img, t, self.t0 + .2, self.t1)
        if self.gros:
            img = recadrer(img, 1.9 + .2 * u, 335, 840, 540, 900)
        eclat(img, .86, .30)
        return img

    def moments(self):
        return [self.t0 + .3, self.tg + .3, self.ti + .3]


class Interroge(Nerfs):
    """Plus près : une lampe d'interrogatoire descend sur deux sentinelles dorées ; elles plissent les yeux sous la lumière (schéma simplifié)."""
    debut, transition = "indice1:et#2-0.10", ("fondu", .26)

    def preparer(self):
        super().preparer()
        self.gros = 1


# ================================================================ les portes du froid (schéma)
@functools.lru_cache(maxsize=4)
def porte_(genre="froid", h=420):
    """Une porte en arc, son encadrement et son battant : « froid » bleu glacier à flocon, « chaud » rouge braise à flamme. Schéma d'un canal (TRPM8, TRPV1), pas sa forme réelle."""
    w = int(h * .66)
    c0, c1, e0, e1 = {"froid": ("8FD8FF", "2A78C0", "FFFFFF", "9FD8F4"), "chaud": ("FF8A5A", "B8281E", "FFE08A", "FF7A2A")}[genre]
    W_, H_ = w + 120, h + 120
    arc = lambda d, m: (d.c.new_path(), d.c.move_to(60 + m, H_ - 60), d.c.line_to(60 + m, 60 + w / 2), d.c.arc(60 + w / 2, 60 + w / 2, w / 2 - m, math.pi, TAU), d.c.line_to(60 + w - m, H_ - 60), d.c.close_path(), d.plein())
    cadre = piece(W_, H_, lambda d: arc(d, -26), "E8D8B8", "8A7050", bord=("FFFFFF", .8, 4), ombre=(0, 10, 14, .5), relief=.35)
    trou = piece(W_, H_, lambda d: arc(d, 0), "0A0C1C", "1A1E34", bord=None, ombre=None, relief=.1)
    bat = piece(W_, H_, lambda d: arc(d, 6), c0, c1, bord=("FFFFFF", .8, 4), ombre=(0, 6, 9, .45), relief=.35)
    bat = sur(bat, piece(W_, H_, lambda d: [d.ligne([(60 + w * .25, 60 + h * q), (60 + w * .75, 60 + h * q)]).trait(5) for q in (.55, .75)], c1, **{**SEC, "opaque": .5}))
    if genre == "froid":
        emb = C.flocon(int(w * .22), 2, e0, e1)
    else:
        emb = piece(120, 140, lambda d: d.courbe([(60, 8), (96, 60), (100, 100), (60, 132), (20, 100), (26, 60)], True, .8).plein(), e0, e1, bord=("FFFFFF", .8, 3), ombre=(0, 3, 4, .4), relief=.35)
    hb, wb = emb.shape[:2]
    y0, x0 = int(60 + w * .45 - hb / 2), int(60 + w / 2 - wb / 2)
    g = np.zeros_like(bat)
    g[y0:y0 + hb, x0:x0 + wb] = emb[:min(hb, H_ - y0), :min(wb, W_ - x0)]
    bat = sur(bat, g)
    bat = sur(bat, piece(W_, H_, lambda d: d.rond(60 + w * .80, 60 + h * .62, 11).plein(), "F4D28A", "8A5E26", ombre=(0, 2, 3, .5), relief=.4))   # la serrure
    return cadre, trou, bat


def perles_ions(img, X, Y0, t, f):
    """Par la porte ouverte, de petites perles dorées entrent dans le nerf (des ions : schéma) : c'est ce qui fait partir le message."""
    for k in range(14):
        c = (t * .9 + k / 14) % 1
        x = X + 90 * math.sin(k * 2.3) * (1 - c) + 20 * math.sin(6 * c + k)
        y = Y0 - 380 + 60 * math.cos(k) + 460 * c
        halo(img, x, y, 22, OR_, .5 * f * math.sin(math.pi * c))
        poser_libre(img, _ion(), x, y, .8, 0, f * math.sin(math.pi * c))


@functools.lru_cache(maxsize=1)
def _ion():
    return piece(40, 40, lambda d: d.rond(20, 20, 10).plein(), "FFE890", "D8A020", bord=("FFFFFF", .8, 2), ombre=(0, 2, 3, .4), relief=.4)


def poser_porte(img, x, y, ouv=0.0, ech=1.0, genre="froid", op=1.0, lueur=None):
    """(x, y) : bas du seuil, au milieu. ouv : 0 fermée, 1 grande ouverte (le battant pivote sur son bord gauche)."""
    cadre, trou, bat = porte_(genre)
    H_, W_ = bat.shape[:2]
    poser_libre(img, cadre, x, y, ech, 0, op, ay=(H_ - 60) / H_)
    poser_libre(img, trou, x, y, ech, 0, op, ay=(H_ - 60) / H_)
    if ouv > .01 and lueur:
        halo(img, x, y - .45 * H_ * ech, .35 * H_ * ech, lueur, .7 * ouv * op)
    c = math.cos(ouv * math.pi * .46)
    if c > .04:
        N.poser(img, bat, [[ech * c, 0, x - ech * c * 60 - (W_ - 120) / 2 * ech], [0, ech, y - (H_ - 60) * ech]], op, (mix(1, .8, ouv),) * 3)


@functools.lru_cache(maxsize=1)
def membrane_():
    """La paroi d'une terminaison nerveuse, en coupe : deux rangs de perles dorées (schéma), sur un fond chaud."""
    fd = fond([(0, "1E0A14"), (.5, "3A1424"), (1, "14060E")]).astype(np.float32)
    d = Dessin(2400, 300)
    for j, y in enumerate((60, 240)):
        for i in range(60):
            d.rond(20 + 40 * i + 20 * j, y, 17).plein()
            d.ligne([(20 + 40 * i + 20 * j, y + (14 if j == 0 else -14)), (20 + 40 * i + 20 * j, 150 + (-20 if j == 0 else 20))]).trait(5)
    mb = decoupe(d.alpha(), "FFD88A", "B8862E", bord=("FFF4C8", .7, 3), ombre=(0, 6, 9, .5), relief=.35)
    return fd, mb


class Portes(Plan):
    """Le long de la paroi d'une terminaison nerveuse (en coupe, schéma) : une rangée de minuscules portes bleu glacier, un flocon sur chaque battant, toutes fermées ; la caméra longe la paroi."""
    debut, transition = "indice2:debut-0.12", ("traversee", .45, dict(cx=540, cy=800, flash=.05))

    def preparer(self):
        self.tc = self.v("indice2:capteurs")
        self.fd, self.mb = membrane_()
        self.po = Poussieres(120, 5, (1, .85, .6), 2.4, 0, H, (6, -4))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        dx = -520 * u
        for k, (y, e) in enumerate(((620, .55), (1160, 1.0))):                                        # deux parois : au loin et devant
            xo = (dx * e) % 40
            N.poser(img, self.mb, [[e, 0, -200 * e + dx * e], [0, e, y - 150 * e]], .55 if k == 0 else 1)
            for i in range(6):
                X = 160 + 360 * i + dx * e
                if -200 < X < W + 200:
                    a = pas(self.tc - .2 + .08 * i, self.tc + .2 + .08 * i, t)
                    halo(img, X, y - 190 * e, 180 * e, GLACE, .30 * a * e)
                    poser_porte(img, X, y + 140 * e, 0, .62 * e, op=.6 if k == 0 else 1)
        self.po.poser(img, Camera(), t, .7)
        schema_(img, t, self.t0 + .2, self.t1)
        eclat(img, .86, .30)
        return img

    def moments(self):
        return [self.t0 + .3, self.tc + .2, self.t1 - .1]


@functools.lru_cache(maxsize=1)
def grand_thermo_():
    """Grand thermomètre d'échelle, sans chiffre sauf la bande du seuil : « 25 à 26 °C », dessinée à part."""
    return C.Thermometre(760, 0, 40, 5, 70, plaque=("E8F4FF", "9AB8D8"), liquide=("F4503E", "B01E24"))


class Seuil(Plan):
    """Une porte et un grand thermomètre : le liquide descend ; quand il passe la bande « 25 à 26 °C » (seuil, selon les sources), le battant s'ouvre et de petites perles dorées (des ions) entrent dans le nerf ; autour, des volutes bleu glacier figurent l'air plus frais ; sous la bande, « (mesuré en laboratoire) » (schéma)."""
    pres = 0
    debut, transition = "indice2:sous-0.35", ("fondu", .30)

    def preparer(self):
        v = self.v
        self.td, self.ts, self.tsel = v("indice2:refroidit"), v("indice2:sous"), v("indice2:sources")
        self.fd, self.mb = membrane_()
        self.th = grand_thermo_()
        self.fl = flocons_()
        T = np.linspace(self.t0, self.t1, 800)
        self.to_ = float(T[np.argmax([mix(34, 22, doux(pas(self.td - .6, self.ts + 1.6, x))) < 26.4 for x in T])])   # la porte commence à s'ouvrir

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        N.poser(img, self.mb, [[1.3, 0, -300], [0, 1.3, 1380 - 195]], 1)
        f = pas(self.td - .6, self.ts + 1.6, t)
        v = mix(34, 22, doux(f))                                                                     # de « tiède » à un peu moins de 25 : illustratif, sauf la bande
        ouv = pas(26.6, 22.6, v)
        X, Y0 = 280, 1440
        poser_porte(img, X, Y0, ouv, 1.30, lueur=GLACE)
        if ouv > .01:                                                                                 # des perles dorées (les ions) passent la porte
            perles_ions(img, X, Y0, t, ouv)
        yv = self.th.poser(img, 880, 1430, v, t, .92, 1, .35)
        y25, y26 = yv(25), yv(26)
        b = Dessin(W, H)
        b.ligne([(830, y26 - 4), (930, y26 - 4), (930, y25 + 4), (830, y25 + 4)], True).plein()
        N.voile(img, flou(b.alpha(), 2), col(GLACE), .85 * pas(self.t0, self.t0 + .4, t))
        self._yb = (y25 + y26) / 2
        halo(img, X, Y0 - 300, 340, GLACE, .25 * ouv)
        schema_(img, t, self.t0 + .2, self.t1)
        if not self.pres:
            Y.ecrire(img, "25 à 26 °C", 745, self._yb + 14, "titre", 46, "FFFFFF", pas(self.t0 + .1, self.t0 + .5, t), 0, .6, align=1)
            Y.ecrire(img, "(mesuré en laboratoire)", 750, self._yb + 56, "moyen", 24, "FFFFFF", .9 * pas(self.t0 + .1, self.t0 + .5, t), 0, .6, align=1)
            for k in range(3):                                                                        # l'air frais, en volutes bleu glacier
                C.vapeur(img, 200 + 340 * k, 900, 420, 900, t + 2 * k, .35 * ouv, 3, 31 + k, "BFE8FF", 50, .7)
            img = camera_(img, self.u(t), t, 1.0, 1.10, 540, 1100, 40)
        if self.pres:
            img = recadrer(img, 1.5 - .15 * u + .03 * math.sin(2 * t), 880, 1000 - 80 * u, 640 + 30 * math.sin(1.3 * t), 960)
            poussieres_(13, (1, .85, .7)).poser(img, Camera(), t, 1.0)
        eclat(img, .86, .30)
        return img

    def textes(self, img, t):
        """La graduation du seuil appartient au thermomètre : écrite à sa gauche, elle suit l'image."""
        if self.pres or not Y.A_SEC[0]:
            return
        op = pas(self.t0 + .1, self.t0 + .5, t)
        if op > .01:
            Y.ecrire(img, "25 à 26 °C", 745, getattr(self, "_yb", 900) + 14, "titre", 46, "FFFFFF", op, 0, .6, align=1)
            Y.ecrire(img, "(mesuré en laboratoire)", 750, getattr(self, "_yb", 900) + 56, "moyen", 24, "FFFFFF", op, 0, .6, align=1)

    def moments(self):
        return [self.t0 + .3, self.ts + .1, self.ts + .6, self.tsel]


class Descend(Seuil):
    """Plus près du thermomètre : le liquide rouge commence à descendre vers la bande bleue du seuil ; la porte est encore fermée (schéma)."""
    debut, transition = "indice2:elles-0.10", ("encre", .45, dict(sens="centre", c="8FD8FF"))
    pres = 1

    def moments(self):
        return [self.t0 + .3, self.t1 - .2]


@functools.lru_cache(maxsize=1)
def cerveau_():
    """Le cerveau en papier, comme un grand château rose aux replis dessinés, avec une cloche au sommet (décor schématique)."""
    w, h = 900, 700
    P = [(450 + 400 * math.cos(a) * (1 + .06 * math.sin(7 * a)), 380 + 300 * math.sin(a) * (1 + .05 * math.cos(5 * a)) * (.85 if math.sin(a) > 0 else 1)) for a in np.linspace(0, TAU, 40)[:-1]]
    t = piece(w, h, lambda d: d.courbe(P, True, .8).plein(), "F8B4C4", "C86A86", bord=("FFE4EC", .9, 5), ombre=(0, 14, 20, .55), relief=.35)
    repl = lambda d: [d.courbe([(450 + s * (40 + 300 * q) , 160 + 380 * f + 30 * math.sin(9 * q + 3 * f)) for q in np.linspace(0, 1, 7)]).trait(9) for s in (-1, 1) for f in (.1, .3, .5, .7, .9)]
    t = sur(t, piece(w, h, repl, "D87A96", **{**SEC, "opaque": .8}) * alpha(w, h, lambda d: d.courbe(P, True, .8).plein())[..., None].astype(np.uint8))
    t = sur(t, piece(w, h, lambda d: d.courbe([(450, 100), (452, 380), (450, 650)]).trait(8), "B85A78", **{**SEC, "opaque": .7}))
    return t


@functools.lru_cache(maxsize=1)
def cloche_():
    t = piece(220, 240, lambda d: d.courbe([(110, 20), (170, 60), (180, 160), (204, 190), (16, 190), (40, 160), (50, 60)], True, .7).plein(), "F4D28A", "9A6A2A", bord=("FFF6D0", .9, 4), ombre=(0, 8, 10, .5), relief=.4)
    return sur(t, piece(220, 240, lambda d: d.rond(110, 208, 20).plein(), "C8963E", "7A4A1A", ombre=(0, 3, 4, .5), relief=.4))


class Message(Plan):
    """Le message part : une étincelle dorée file le long d'un câble doré, à travers la nuit, jusqu'au cerveau, château de papier rose ; la cloche sonne et un grand flocon s'allume sur sa façade (schéma)."""
    debut, transition = "indice2:et-0.10", ("glisse", .42, dict(sens=1))

    def preparer(self):
        v = self.v
        self.te, self.tc, self.tf = v("indice2:envoie"), v("indice2:cerveau"), v("indice2:froid#2")
        self.ce, self.cl = cerveau_(), cloche_()
        self.fl = C.flocon(150, 3, "FFFFFF", GLACE)
        self.et = Etoiles(160, 7) if hasattr(D, "x") else None
        self.P = [(-100, 1700), (200, 1560), (420, 1620), (640, 1420), (560, 1180), (720, 980), (620, 800)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = fond([(0, "0A0E24"), (.6, "1A2044"), (1, "2A1834")]).astype(np.float32)
        cam_y = 60 * u
        halo(img, 620, 520, 520, "FF9AB8", .25)
        poser_libre(img, self.ce, 600, 560 - cam_y * .3, .95 + .03 * math.sin(2 * t), 0, 1)
        # la cloche, au sommet, qui sonne sur « froid »
        sw = math.sin(18 * (t - self.tf)) * math.exp(-2.5 * max(t - self.tf, 0)) * (t > self.tf)
        poser_libre(img, self.cl, 600, 250 - cam_y * .3, .85, .35 * sw, 1, ay=.1)
        g = pas(self.tf - .1, self.tf + .3, t)
        halo(img, 600, 580, 260, GLACE, .6 * g)
        poser_libre(img, self.fl, 600, 580 - cam_y * .3, .9 * g + .01, .3 * t, g)
        # le câble doré (la fibre nerveuse) et l'étincelle
        d = Dessin(W // 2, H // 2)
        d.courbe([(x / 2, (y - cam_y) / 2) for x, y in self.P]).trait(8)
        N.poser(img, decoupe(cv2.resize(d.alpha(), (W, H)), "FFE08A", "C8901E", bord=("FFF6C8", .8, 3), ombre=(0, 6, 9, .5), relief=.35), [[1, 0, 0], [0, 1, 0]], 1)
        f = pas(self.te - .1, self.tc + .1, t)
        if 0 < f < 1:
            n = len(self.P) - 1
            j = min(int(f * n), n - 1)
            q = f * n - j
            x, y = mix(self.P[j][0], self.P[j + 1][0], q), mix(self.P[j][1], self.P[j + 1][1], q) - cam_y
            halo(img, x, y, 110, OR_, .95)
            halo(img, x, y, 40, "FFFFFF", .8)
            for k in range(1, 6):                                                                     # sa traînée
                f2 = max(f - .025 * k, 0)
                j2 = min(int(f2 * n), n - 1)
                q2 = f2 * n - j2
                halo(img, mix(self.P[j2][0], self.P[j2 + 1][0], q2), mix(self.P[j2][1], self.P[j2 + 1][1], q2) - cam_y, 60 - 8 * k, OR_, .5 - .08 * k)
        img = camera_(img, self.u(t), t, 1.0, 1.12, 600, 800, 40)
        eclat(img, .84, .34)
        return img

    def moments(self):
        return [self.te + .2, self.tc, self.tf + .3]


# ================================================================ LA RÉVÉLATION
@functools.lru_cache(maxsize=1)
def menthol_():
    """Le menthol, à qui le film prête un visage de filou : une bulle vert menthe (pas un schéma de la molécule)."""
    return Vilain(150, MENTHE, ("7AD8A0", "2E9A62", "E8FFF0"), ("1E6A44", "0E3A24", "C8F8DC"), "9AFFC8")


@functools.lru_cache(maxsize=1)
def cle_():
    """La fausse clé, vert menthe, un flocon découpé dans l'anneau."""
    t = piece(360, 140, lambda d: (d.rond(70, 70, 56).plein(), d.ligne([(110, 60), (330, 60), (330, 82), (110, 82)], True).plein(), d.ligne([(270, 80), (270, 118), (296, 118), (296, 80)], True).plein(),
                                   d.ligne([(230, 80), (230, 106), (250, 106), (250, 80)], True).plein()), MENTHE, "1E8A52", bord=("E8FFF0", .9, 4), ombre=(0, 7, 10, .5), relief=.4)
    return sur(t, piece(360, 140, lambda d: d.rond(70, 70, 24).plein(), "0E3A24", **SEC))


class Coupable(Plan):
    """Retour au tribunal : le juge pointe la feuille ; elle s'ouvre comme un manteau et le menthol en sort, bulle vert menthe au sourire de filou, qui cache une clé dans son dos ; le mot « le menthol » s'écrit le temps que la voix le dise. Le juge en reste bouche bée."""
    debut, transition = "revelation:debut-0.12", ("lumiere", .45, dict(cx=830, cy=1300, c=MENTHE))

    def preparer(self):
        v = self.v
        self.tc, self.tm = v("revelation:coupable"), v("revelation:menthol")
        self.fd, self.pup, self.bar = tribunal_()
        self.m, self.fe, self.me, self.cl = marmiton(), feuille_(), menthol_(), cle_()

    def image(self, t):
        u = self.u(t)
        img = self.fd[..., :3].astype(np.float32) / 255 if self.fd.dtype == np.uint8 else self.fd.copy()
        img = recadrer(img, 1.12 + .08 * u, 700, 1100)
        a = pas(self.tc - .3, self.tc + .1, t)
        D.faisceau(img, 830, -60, 830, 1500, 60, 420, "D8FFE8", .55 * a, t, 4)
        self.m.poser(img, 470, 800, t, .78, ouvert=.8 + .4 * pas(self.tm - .3, self.tm, t), regard=(.9, .6), sourcil=.2 + .8 * a, bouche="o" if t > self.tm - .1 else "moue", rot=.05)
        self.m.bras(img, 560, 900, 700, 860 - 60 * a, .78, sens=-1)
        poser_libre(img, self.pup, 470, 1220, 1.0, 0, 1)
        o = pas(self.tm - .45, self.tm + .05, t)
        X, Y0 = 830, 1500
        for s in (-1, 1):                                                                            # la feuille s'ouvre en deux pans
            poser_libre(img, self.fe, X + s * 150 * o, Y0, 1.35, s * .45 * o, 1 - .3 * o, ay=.9, sx=1 - .45 * o)
        if o > .02:
            y = mix(1330, 1130, ressort(o, 1.2, 5) if o < 1 else 1)
            poser_libre(img, self.cl, X + 120, y + 40, .45, -.5, o)                                   # la clé, cachée dans son dos
            self.me.poser(img, X, y, t, .95 * min(o * 1.3, 1) + .01, .05 * math.sin(2 * t), regard=(-.8, -.2), op=min(o * 2, 1))
        poser_libre(img, self.bar, 830, 1660, 1.0, 0, 1)
        img = camera_(img, self.u(t), t, 1.0, 1.08, 700, 1100, 40)
        eclat(img, .84, .34)
        return img

    def textes(self, img, t):
        mot(img, t, self.tm - .05, self.t1 - .05, "le menthol", 700, 560, 88, "E8FFF0", voile="0A2A1A")
        schema_(img, t, self.tm - .2, self.t1, txt="couleurs symboliques")

    def moments(self):
        return [self.tc + .1, self.tm + .2, self.t1 - .1]


class Cle(Plan):
    """Sur la paroi du nerf : le menthol arrive en flottant devant la porte bleue, sort sa fausse clé et la glisse dans la serrure (image : en vrai, il se fixe sur la protéine de la porte ; schéma)."""
    debut, transition = "revelation:il-0.10", ("traversee", .42, dict(cx=540, cy=900, flash=.04))

    def preparer(self):
        v = self.v
        self.tf, self.tk = v("revelation:fixe"), v("revelation:clé")
        self.fd, self.mb = membrane_()
        self.me, self.cl = menthol_(), cle_()

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        N.poser(img, self.mb, [[1.3, 0, -300 - 60 * u], [0, 1.3, 1380 - 195]], 1)
        X, Y0 = 420 - 30 * u, 1440
        poser_porte(img, X, Y0, 0, 1.45)
        f = pas(self.t0, self.tf + .1, t)
        k = pas(self.tf, self.tk + .1, t)
        mx, my = mix(1150, 860, doux(f)), mix(700, 960, doux(f)) + 14 * math.sin(3 * t)
        sx, sy = X + 120, Y0 - 232                                                                  # la serrure, à l'écran
        kx, ky = mix(mx - 60, sx, doux(k)), mix(my + 80, sy, doux(k))
        tour = pas(self.tk + .05, self.tk + .35, t)
        self.me.poser(img, mx, my, t, .85, .05 * math.sin(2 * t), regard=(-1, .3), face=1)
        poser_libre(img, self.cl, kx, ky, .75, math.pi, 1, ax=.90, sx=1 - .6 * math.sin(math.pi * tour / 2) ** 2 * 0 + 0 * tour)
        halo(img, sx, sy, 90, MENTHE, .6 * tour)
        schema_(img, t, self.t0 + .2, self.t1, txt=SYMB)
        eclat(img, .84, .34)
        return img

    def moments(self):
        return [self.t0 + .3, self.tf + .2, self.tk + .3]


class Ouvre(Plan):
    """La porte bleue s'ouvre grand et les perles dorées (des ions) entrent, comme avec le froid ; mais à côté, le thermomètre reste au chaud, au-dessus de la bande du seuil : aucun froid (niveau illustratif ; schéma)."""
    pres = 0
    debut, transition = "revelation:louvre-0.10", ("fondu", .30)

    def preparer(self):
        v = self.v
        self.to, self.tm = v("revelation:louvre"), v("revelation:moindre")
        self.fd, self.mb = membrane_()
        self.th, self.me = grand_thermo_(), menthol_()

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        N.poser(img, self.mb, [[1.3, 0, -300], [0, 1.3, 1380 - 195]], 1)
        o = pas(self.to - .2, self.to + .3, t)
        X, Y0 = 280, 1440
        poser_porte(img, X, Y0, o, 1.30, lueur=GLACE)
        if o > .01:
            perles_ions(img, X, Y0, t, o)
        c = math.cos(o * math.pi * .46)
        poser_libre(img, cle_(), X + (120 / 1.45 * 1.30) * c - 1.30 * 138 * (1 - c), Y0 - 232 / 1.45 * 1.30, .65, math.pi, 1, ax=.90, sx=max(c, .3))
        self.me.poser(img, 560, 760 + 10 * math.sin(3 * t), t, .6, .1, regard=(-1, .6))
        yv = self.th.poser(img, 880, 1430, 33 + .2 * math.sin(2 * t), t, .92, 1, .35)
        y25, y26 = yv(25), yv(26)
        b = Dessin(W, H)
        b.ligne([(830, y26 - 4), (930, y26 - 4), (930, y25 + 4), (830, y25 + 4)], True).plein()
        N.voile(img, flou(b.alpha(), 2), col(GLACE), .85)
        self._yb = (y25 + y26) / 2
        g = pas(self.tm - .2, self.tm + .3, t)
        halo(img, 880, yv(33), 120, "FF8A5A", .5 * g)
        schema_(img, t, self.t0 + .1, self.t1, txt=SYMB)
        Y.ecrire(img, "25 à 26 °C", 745, self._yb + 14, "titre", 46, "FFFFFF", 1, 0, .6, align=1)
        Y.ecrire(img, "(mesuré en laboratoire)", 750, self._yb + 56, "moyen", 24, "FFFFFF", .9, 0, .6, align=1)
        img = camera_(img, self.u(t), t, 1.0, 1.10, 360, 1150, 40)
        eclat(img, .84, .34)
        return img

    textes = Seuil.textes

    def moments(self):
        return [self.to + .2, self.tm + .3]


class Alarme(Plan):
    """Le cerveau reçoit le même message : l'étincelle dorée arrive, la cloche sonne, le flocon s'allume ; en bas, le marmiton ouvre de grands yeux, et un flocon apparaît dans sa bulle de pensée : il croit avoir froid (schéma)."""
    debut, transition = "revelation:et#2-0.10", ("glisse", .42, dict(sens=-1))

    def preparer(self):
        v = self.v
        self.tc, self.tf = v("revelation:cerveau"), v("revelation:froid#2")
        self.ce, self.cl = cerveau_(), cloche_()
        self.fl = C.flocon(150, 3, "FFFFFF", GLACE)
        self.m = grand_marmiton()

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = fond([(0, "0A0E24"), (.5, "1E2A50"), (1, "2A3A60")]).astype(np.float32)
        poussieres_(11, (.8, .85, 1)).poser(img, Camera(), t, 1.0)
        tc = self.tc + .2
        poser_libre(img, self.ce, 540, 420, .62, 0, 1)
        sw = math.sin(18 * (t - tc)) * math.exp(-2.5 * max(t - tc, 0)) * (t > tc)
        poser_libre(img, self.cl, 540, 225, .55, .35 * sw, 1, ay=.1)
        g = pas(tc - .1, tc + .3, t)
        halo(img, 540, 430, 200, GLACE, .6 * g)
        poser_libre(img, self.fl, 540, 430, .6 * g + .01, .3 * t, g)
        f = pas(self.t0, tc, t)
        halo(img, 540, mix(1100, 560, f), 80, OR_, .9 * (1 - g))
        fr = pas(tc, tc + .5, t)
        en = self.m.poser(img, 540, 1650, t, .95, ouvert=1.05 + .15 * fr, regard=(0, -.8), sourcil=.3 + .7 * fr, bouche="o", clin=False)
        if fr > .01:                                                                                  # il croit avoir froid : un flocon dans une bulle de pensée
            for i, (x, y, r_) in enumerate(((760, 1180, 20), (820, 1110, 30))):
                poser_libre(img, piece(120, 120, lambda d: d.rond(60, 60, r_).plein(), "FFFFFF", "DCE8F8", ombre=(0, 6, 8, .3)), x, y, pas(i * .2, i * .2 + .3, fr))
            poser_libre(img, piece(300, 240, lambda d: d.courbe([(150 + 130 * math.cos(a) * (1 + .08 * math.sin(7 * a)), 120 + 100 * math.sin(a) * (1 + .08 * math.sin(7 * a))) for a in np.linspace(0, TAU, 30)[:-1]], True, .8).plein(), "FFFFFF", "DCE8F8", ombre=(0, 8, 10, .35)), 870, 960, fr, 0, 1)
            poser_libre(img, self.fl, 870, 960, .45 * fr + .01, .5 * t, fr)
        img = camera_(img, u, t, 1.0, 1.14, 540, 1000, 40)
        eclat(img, .84, .34)
        return img

    def moments(self):
        return [self.t0 + .2, self.tc + .4, self.t1 - .1]


# ================================================================ 2002, 2021
@functools.lru_cache(maxsize=2)
def labo_(teinte):
    """Un laboratoire vide, la nuit : paillasse, microscope sous sa lampe, flacon de menthol vert, calendrier « 2002 » au mur (aucune personne dessinée)."""
    fd = fond([(0, teinte[0]), (.6, teinte[1]), (1, "0E0E18")]).astype(np.float32)
    t = np.zeros((H, W // 2, 4), np.uint8)
    pai = piece(W // 2, 300, lambda d: d.ligne([(0, 40), (W // 2, 40), (W // 2, 300), (0, 300)], True).plein(), "E8ECF4", "9AA4B8", bord=("FFFFFF", .8, 4), ombre=(0, 12, 16, .5))
    t[1240:1540] = sur(t[1240:1540], pai)
    cal = piece(240, 300, lambda d: d.ligne([(20, 20), (220, 20), (220, 280), (20, 280)], True).plein(), "FFFBF0", "D8D0C0", bord=("FFFFFF", .8, 3), ombre=(0, 8, 10, .5))
    cal = sur(cal, piece(240, 300, lambda d: d.ligne([(20, 20), (220, 20), (220, 80), (20, 80)], True).plein(), "E8503E", "A02020", **SEC))
    cal = sur(cal, piece(240, 300, lambda d: [d.rond(50 + 35 * (i % 5), 120 + 34 * (i // 5), 6).plein() for i in range(20)], "8A94A8", **SEC))
    t[330:630, 150:390] = sur(t[330:630, 150:390], cal)
    return fd, t


@functools.lru_cache(maxsize=2)
def neurone_(allume=False):
    """Une cellule nerveuse en culture, vue au microscope : corps rond et prolongements ; allumée, elle brille d'or (schéma de l'essai au menthol)."""
    w = 700
    c = w / 2
    r = np.random.default_rng(12)
    def f(d):
        d.rond(c, c, 70).plein()
        for k in range(7):
            a = TAU * k / 7 + float(r.uniform(-.2, .2))
            P = [(c + 60 * math.cos(a), c + 60 * math.sin(a))]
            for j in range(4):
                a += float(r.uniform(-.4, .4))
                P.append((P[-1][0] + 62 * math.cos(a), P[-1][1] + 62 * math.sin(a)))
            d.courbe(P).trait(16 - 3 * 1)
    c0, c1 = ("FFE890", "E0A020") if allume else ("8AA0B8", "4A5A70")
    return piece(w, w, f, c0, c1, bord=("FFFFFF", .6, 3), ombre=(0, 6, 9, .4), relief=.35)


def poser_neurone(img, x, y, ech, allume, op=1.0):
    """allume : 0 éteinte, 1 allumée (elle réagit au menthol)."""
    poser_libre(img, neurone_(False), x, y, ech, 0, op * (1 - allume))
    if allume > .01:
        halo(img, x, y, 220 * ech, OR_, .6 * allume * op)
        poser_libre(img, neurone_(True), x, y, ech, 0, op * allume)


class Annee(Plan):
    """Vue dans l'oculaire d'un microscope : une cellule, grise ; une goutte de menthol (verte, couleur symbolique) tombe, et la cellule s'allume d'or : elle réagit au menthol (schéma simplifié de l'essai ; le canal lui-même ne se voit pas au microscope). Au-dessus, les feuilles d'un calendrier tournent (2000, 2001) jusqu'à « 2002 »."""
    debut, transition = "nobel:debut-0.12", ("page", .50)

    def preparer(self):
        v = self.v
        self.ti, self.ta = v("nobel:identifiée"), v("nobel:2002")
        self.cal = piece(420, 520, lambda d: d.ligne([(30, 30), (390, 30), (390, 490), (30, 490)], True).plein(), "FFFBF0", "D8D0C0", bord=("FFFFFF", .8, 4), ombre=(0, 10, 14, .5))
        self.cal = sur(self.cal, piece(420, 520, lambda d: d.ligne([(30, 30), (390, 30), (390, 130), (30, 130)], True).plein(), "E8503E", "A02020", **SEC))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = fond([(0, "3A4A66"), (.6, "26324A"), (1, "141A2A")]).astype(np.float32)
        halo(img, 540, 1180, 700, "8AB0E0", .30)
        # le calendrier, en haut, dont les feuilles tournent
        g = pas(self.t0 + .1, self.ta, t)
        n = int(g * 2.999)
        for k in range(2):
            poser_libre(img, self.cal, 540, 420, .8, 0, 1)
        ph = (g * 3) % 1 if g < 1 else 0
        if g < 1:
            poser_libre(img, self.cal, 540, 420 - 100 * ph, .8, 0, 1, sx=1) if False else poser_libre(img, self.cal, 540, 420 - 208 * .8 * (1 - math.cos(math.pi * ph)) / 2, .8, 0, 1 - ph)
        self._an = 2000 + n if g < 1 else 2002
        # l'oculaire
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
        r = np.hypot(xx - 540, yy - 1180)
        m = np.clip((400 - r) / 30, 0, 1)
        cercle = cv2.resize(m, (W, H))[..., None]
        fd = fond([(0, "2A4A6A"), (1, "0E1A2A")]).astype(np.float32)
        lum = fd.copy()
        halo(lum, 540, 1180, 420, "BFE8FF", .35)
        a = pas(self.ti - .1, self.ti + .4, t)
        gt = pas(self.ti - .7, self.ti - .1, t)
        if gt < 1:
            poser_libre(lum, goutte(), 540, mix(800, 1150, gt), .9, 0, 1, teinte=(.6, 1.0, .7))
        poser_neurone(lum, 540, 1180, .95 * (1 + .03 * math.sin(3 * t)), a * (.85 + .15 * math.sin(7 * t)))
        for k in range(10):                                                                           # des particules flottent dans le champ
            q = (w * .25 + k * .1) % 1
            halo(lum, 540 + 330 * math.cos(k * 2.1 + .6 * w), 1180 + 330 * math.sin(k * 1.7 + .5 * w), 18, "E8F4FF", .5)
        img = img * (1 - cercle) + lum * cercle
        d = Dessin(W, H)
        d.rond(540, 1180, 400).trait(26)
        N.poser(img, decoupe(d.alpha(), "3A3E4A", "1A1C24", bord=("8A8E9A", .6, 4), ombre=(0, 8, 12, .5), relief=.35), [[1, 0, 0], [0, 1, 0]], 1)
        poussieres_(5, (.8, .9, 1)).poser(img, Camera(), t, .8)
        schema_(img, t, self.t0 + .2, self.t1, y=1660)
        Y.ecrire(img, str(self._an), 540, 470, "titre", 96, "3A2A24", 1, 0, .2, align=0)
        img = camera_(img, u, t, 1.0, 1.10, 540, 900, 30)
        eclat(img, .84, .34)
        return img

    def textes(self, img, t):
        """L'année écrite sur la feuille du calendrier (elle appartient à l'image)."""
        if Y.A_SEC[0]:
            Y.ecrire(img, str(getattr(self, "_an", 2002)), 540, 470, "titre", 96, "3A2A24", 1, 0, .2, align=0)

    def moments(self):
        return [self.t0 + .3, self.ti + .3, self.ta + .2]


class Labos(Plan):
    """Deux laboratoires séparés par un mur, chacun de son côté, « 2002 » aux deux calendriers : sur chaque paillasse, un microscope et un flacon de menthol ; les deux lampes s'allument, et dans les deux bulles au-dessus des lentilles, la même cellule s'allume au menthol (aucune personne dessinée ; schéma simplifié de l'essai)."""
    debut, transition = "nobel:par-0.10", ("fondu", .30)

    def preparer(self):
        v = self.v
        self.ti, self.te, self.tc = self.t0 - .3, v("nobel:équipes"), v("nobel:côté")
        self.G, self.D_ = labo_(("2A3A5A", "1A2440")), labo_(("3A2A4A", "24183A"))
        self.mi = microscope(420)
        self.fla = piece(140, 220, lambda d: (d.ligne([(50, 10), (90, 10), (90, 70), (130, 200), (10, 200), (50, 70)], True).plein()), "B8FFD8", "4AB880", bord=("FFFFFF", .9, 4), ombre=(0, 6, 9, .5), relief=.3, opaque=.85)
        self.mur = piece(80, H, lambda d: d.ligne([(10, 0), (70, 0), (70, H), (10, H)], True).plein(), "6A5A4A", "3A2E24", bord=("C8B8A0", .6, 3), ombre=(0, 0, 16, .6), relief=.3)
        self.fl = C.flocon(60, 2, "FFFFFF", GLACE)

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        for k, (fd, dec) in enumerate((self.G, self.D_)):
            x0 = 540 * k
            img[:, x0:x0 + 540] = fd[:, x0:x0 + 540]
            N.poser(img, dec, [[1, 0, x0], [0, 1, 0]], 1)
            q = pas(self.te - .3 + .25 * k, self.te + .1 + .25 * k, t)                              # les lampes s'allument l'une puis l'autre
            D.faisceau(img, x0 + 330, 900, x0 + 330, 1260, 30, 220, "FFF0C0", .5 * q, t, 5 + k)
            halo(img, x0 + 330, 1100, 160, "FFE8A0", .4 * q)
            poser_libre(img, self.mi, x0 + 330, 1270, 1.0, 0, 1, ay=.98)
            poser_libre(img, self.fla, x0 + 130, 1270, .85, 0, 1, ay=.92)
            # l'année, écrite sur le calendrier
            g = pas(self.ti - .2, self.ti + .2, t)
            # la petite porte bleue, dans une bulle au-dessus de la lentille
            p = pas(self.tc - .5 + .15 * k, self.tc + .05 + .15 * k, t)
            if p > .01:
                bx, by = x0 + 330, 760 - 20 * p
                halo(img, bx, by, 140, OR_, .3 * p)
                d = Dessin(300, 300)
                d.rond(150, 150, 120).plein()
                poser_libre(img, decoupe(d.alpha(), "1A2A48", "0E1830", bord=("FFFFFF", .9, 5), ombre=(0, 6, 9, .5), relief=.2), bx, by, p, 0, 1)
                poser_neurone(img, bx, by, .30 * p + .01, pas(.5, 1, p), p)
        poser_libre(img, self.mur, 540, 960, 1.0, 0, 1)
        for k in range(2):
            Y.ecrire(img, "2002", 540 * k + 270, 575, "titre", 64, "3A2A24", 1, 0, .2, align=0)
        img = camera_(img, self.u(t), t, 1.0, 1.10, 540, 1000, 30)
        eclat(img, .84, .30)
        return img

    def textes(self, img, t):
        """« 2002 », écrit sur les deux calendriers (dessiné avec eux)."""
        if not Y.A_SEC[0]:
            return
        g = 1
        for k in range(2):
            Y.ecrire(img, "2002", 540 * k + 270, 575, "titre", 64, "3A2A24", g, 0, .2, align=0)

    def moments(self):
        return [self.ti + .1, self.te + .3, self.tc + .3]


@functools.lru_cache(maxsize=1)
def medaille_():
    """Une médaille d'or de papier, une couronne de laurier gravée et « 2021 » (ce n'est pas le dessin de la vraie médaille)."""
    R = 220
    w = 2 * R + 140
    c = w / 2
    t = piece(w, w, lambda d: d.rond(c, c, R).plein(), "FFD870", "B8862E", bord=("FFF6D0", 1, 6), ombre=(0, 16, 22, .55), relief=.45, lum=[(c - 60, c - 70, 120, "FFF6C0", .5)])
    t = sur(t, piece(w, w, lambda d: d.rond(c, c, R * .82).trait(6), "C8962E", **{**SEC, "opaque": .8}))
    for s in (-1, 1):
        t = sur(t, piece(w, w, lambda d: [d.rond(c + s * R * .62 * math.cos(a), c + R * .62 * math.sin(a), 16, 9).plein() for a in np.linspace(-.9, 1.3, 8)], "E8B84A", "9A6A1E", bord=("FFF0C0", .6, 2), ombre=(0, 2, 3, .4), relief=.4))
    rub = piece(w, w + 300, lambda d: (d.ligne([(c - 90, 0), (c - 30, 0), (c + 20, c + 300 - R), (c - 40, c + 300 - R)], True).plein(), d.ligne([(c + 90, 0), (c + 30, 0), (c - 20, c + 300 - R), (c + 40, c + 300 - R)], True).plein()), "3A6AD8", "1E3A8A", bord=("C8D8FF", .6, 3), ombre=(0, 6, 9, .5))
    return t, rub


class Medaille(Plan):
    """2021 : sur un mur lambrissé, deux plaques encadrées, « David Julius » et « Ardem Patapoutian », s'éclairent l'une après l'autre ; entre elles, une médaille d'or de papier descend dans un rai de lumière (illustration : ni la vraie médaille ni une cérémonie ; aucune personne dessinée)."""
    debut, transition = "nobel:en#2-0.10", ("lumiere", .45, dict(cx=540, cy=700, c="FFE08A"))

    def preparer(self):
        v = self.v
        self.tj, self.tp, self.tn = v("nobel:julius"), v("nobel:patapoutian"), v("nobel:nobel")
        self.zoom = 0
        self.fd = tribunal_()[0][..., :3].astype(np.float32) / 255 if tribunal_()[0].dtype == np.uint8 else tribunal_()[0].copy()
        self.fd = self.fd * np.float32((.55, .5, .55))
        self.me, self.ru = medaille_()
        self.pu = piece(440, 280, lambda d: d.ligne([(20, 20), (460, 20), (460, 280), (20, 280)], True).plein(), "8A5230", "4A2614", bord=("E8B47A", .8, 5), ombre=(0, 14, 20, .55), relief=.35)
        self.pl = piece(380, 120, lambda d: d.ligne([(10, 10), (370, 10), (370, 110), (10, 110)], True).plein(), "F4D28A", "9A6A2A", bord=("FFF6D0", .9, 4), ombre=(0, 6, 9, .5), relief=.35)
        r = np.random.default_rng(6)
        self.cf = [(piece(40, 24, lambda d: d.ligne([(2, 2), (38, 2), (38, 22), (2, 22)], True).plein(), c, melange(c, "000000", .3), ombre=(0, 2, 3, .3)), float(r.uniform(0, W)), float(r.uniform(0, 1)), float(r.uniform(.6, 1.3)), float(r.uniform(0, TAU)))
                   for c in ("FFD870", "FF8A9A", "8FD8FF", "9AF0B8") for _ in range(12)]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        D.faisceau(img, 540, -40, 540, 1500, 60, 360, "FFE8C0", .40, t, 7)
        bx = 540 + 380 * math.sin(1.4 * t)                                                           # un projecteur qui balaie le mur
        D.faisceau(img, bx, -40, bx + 120 * math.sin(1.4 * t), 1600, 40, 260, "FFF0D0", .28, t, 8)
        halo(img, 540, 760, 520, "FFD890", .25)
        for X, tq in (((270, self.tj), (810, self.tp)) if not self.zoom else ()):                  # deux plaques encadrées au mur (hors du cadre quand on s'approche)
            q = pas(tq - .5, tq - .1, t) if not self.zoom else 1
            halo(img, X, 700, 240, "FFE0A0", .35 * q)
            poser_libre(img, self.pu, X, 700, .8, 0, 1)
            poser_libre(img, self.pl, X, 700, .85, 0, .55 + .45 * q)
        poser_libre(img, self.pl, 540, 1200, .62, 0, 1)
        f = pas(self.t0, self.tp + .3, t) * .5 if not self.zoom else .5 + .5 * pas(self.t0 - .2, self.tn + .1, t)
        y = mix(-200, 940, doux(f))
        self._ym = y
        poser_libre(img, self.ru, 540, y - 480, .8, .02 * math.sin(2 * t), 1, ay=0)
        poser_libre(img, self.me, 540, y, .8, .08 * math.sin(2.2 * t), 1, sx=.75 + .25 * abs(math.cos(1.6 * t)))
        poussieres_(7).poser(img, Camera(), t, 1.0)
        halo(img, 540, y, 260, "FFE8A0", .35 * pas(self.tn - .1, self.tn + .3, t))
        if self.zoom:
            img = recadrer(img, 1.0 + .25 * doux(u), 540, 1100)
        else:
            img = recadrer(img, 1.0 + .05 * u, 540, 900)
        eclat(img, .84, .34)
        return img

    def image_2021(self, img, y):
        Y.ecrire(img, "2021", 540, y + 24, "titre", 70, "8A5A1A", 1, 0, .2, align=0)

    def textes(self, img, t):
        """Les noms, gravés sur les plaques des pupitres, et « 2021 » sur la médaille (ils appartiennent à l'image)."""
        u = self.u(t)
        z = 1.0 + (.25 * doux(u) if self.zoom else .05 * u)
        c = 1100 if self.zoom else 900
        Y.ecrire(img, "Prix Nobel 2021", 540, c + z * (1212 - c), "titre", int(27 * z), "3A2410", 1, 0, .2, align=0)
        if self.zoom:
            return
        for X, (a, b), tq in (((270, ("David", "Julius"), self.tj), (810, ("Ardem", "Patapoutian"), self.tp)) if not self.zoom else ()):
            op = pas(tq - .4, tq - .1, t)
            z = 1.0 + .05 * u
            Y.ecrire(img, a, 540 + z * (X - 540), 900 + z * (690 - 900), "titre", 34, "3A2410", .55 + .45 * op, 0, .2, align=0)
            Y.ecrire(img, b, 540 + z * (X - 540), 900 + z * (730 - 900), "titre", 34 if len(b) < 9 else 30, "3A2410", .55 + .45 * op, 0, .2, align=0)

    def moments(self):
        return [self.tj, self.tp + .2, self.tn + .3]


class Remise(Medaille):
    """Plus près : la médaille d'or de papier finit de descendre et s'immobilise dans la lumière, au-dessus d'une petite plaque « Prix Nobel 2021 » (illustration : ni la vraie médaille ni une cérémonie)."""
    debut, transition = "nobel:ont-0.35", ("fondu", .26)

    def preparer(self):
        super().preparer()
        self.zoom = 1
        self.tj = self.tp = self.t0 - 1

    def moments(self):
        return [self.t0 + .2, self.tn + .3, self.t1 - .1]


class Capteurs(Plan):
    """La médaille, au centre ; autour d'elle tournent trois emblèmes de papier : un flocon et une flamme (la température), une plume (le toucher) ; dessous, écrit : « Prix Nobel 2021, physiologie ou médecine » (médaille de papier illustrative)."""
    debut, transition = "nobel:pour-0.10", ("fondu", .30)

    def preparer(self):
        v = self.v
        self.tt, self.to = v("nobel:température"), v("nobel:toucher")
        self.me, _ = medaille_()
        self.fl = C.flocon(110, 1, "FFFFFF", GLACE)
        fl = [(70, 6), (84, 52), (104, 30), (112, 86), (122, 70), (120, 124), (96, 162), (44, 162), (20, 124), (18, 70), (30, 86), (40, 40), (56, 60)]
        self.fe = piece(140, 170, lambda d: d.courbe(fl, True, .5).plein(), "FFC04A", "E8401E", bord=("FFF0A0", .9, 3), ombre=(0, 4, 6, .4), relief=.4)
        self.fe = sur(self.fe, piece(140, 170, lambda d: d.courbe([(70, 70), (90, 118), (84, 150), (56, 150), (50, 118)], True, .6).plein(), "FFF6B0", "FFC04A", **SEC))
        self.pl = piece(120, 320, lambda d: d.courbe([(60, 10), (104, 90), (96, 220), (60, 300), (24, 220), (16, 90)], True, .8).plein(), "FFFFFF", "C8D4EC", bord=("FFFFFF", .9, 3), ombre=(0, 6, 8, .4), relief=.35)
        self.pl = sur(self.pl, piece(120, 320, lambda d: (d.ligne([(60, 20), (60, 316)]).trait(5), [d.ligne([(60, 60 + 24 * i), (60 + s * 36, 40 + 24 * i)]).trait(2) for i in range(9) for s in (-1, 1)]), "9AA8C8", **{**SEC, "opaque": .7}))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = fond([(0, "1A0A14"), (.5, "3A1424"), (1, "0E0508")]).astype(np.float32)
        halo(img, 540, 800, 520, "FFD890", .35)
        d = Dessin(W // 2, H // 2)
        for k in range(16):
            a = .25 * w + TAU * k / 16
            d.ligne([(270, 400), (270 + 900 * math.cos(a - .06), 400 + 900 * math.sin(a - .06)), (270 + 900 * math.cos(a + .06), 400 + 900 * math.sin(a + .06))], True).plein()
        N.ajouter(img, cv2.resize(flou(d.alpha(), 6), (W, H))[..., None] * col("FFD890"), .16, True)
        poser_libre(img, self.me, 540, 800, .95 + .03 * math.sin(2 * t), .03 * math.sin(1.3 * t), 1, sx=.8 + .2 * abs(math.cos(1.2 * t)))
        for i, (tx, tq, e) in enumerate(((self.fl, self.tt, 1.1), (self.fe, self.tt + .2, 1.5), (self.pl, self.to, .9))):
            a = .9 * w + TAU * i / 3 - math.pi / 2
            q = pas(tq - .3, tq + .1, t)
            x, y = 540 + 400 * math.cos(a), 800 + 400 * math.sin(a) * .9
            halo(img, x, y, 120, (GLACE, BRAISE, "FFFFFF")[i], .35 * q)
            poser_libre(img, tx, x, y, e * ressort(q, 1.2, 5) + .01 if q < 1 else e, .3 * math.sin(2 * t + i), q)
        poussieres_(9).poser(img, Camera(), t, 1.0)
        Y.ecrire(img, "Prix Nobel 2021", 540, 1120, "titre", 40, "FFE8B0", 1, 0, .5, align=0)
        Y.ecrire(img, "physiologie ou médecine", 540, 1170, "moyen", 32, "FFE8B0", .95, 0, .5, align=0)
        img = camera_(img, u, t, 1.0, 1.08, 540, 900, 30)
        eclat(img, .84, .34)
        return img

    def textes(self, img, t):
        if Y.A_SEC[0]:
            Y.ecrire(img, "Prix Nobel 2021", 540, 1120, "titre", 40, "FFE8B0", 1, 0, .5, align=0)
            Y.ecrire(img, "physiologie ou médecine", 540, 1170, "moyen", 32, "FFE8B0", .95, 0, .5, align=0)

    def moments(self):
        return [self.t0 + .3, self.tt + .3, self.to + .3]


# ================================================================ L'ASTUCE
class Pretes(Plan):
    """Sur la paroi du nerf, un moment plus tard : les portes restent entrouvertes, les fausses clés encore dans les serrures ; au-dessus de chacune, une cloche frémit, prête à sonner (schéma ; aucune durée montrée)."""
    debut, transition = "astuce:debut-0.12", ("traversee", .45, dict(cx=540, cy=900, flash=.04))

    def preparer(self):
        self.ta = self.v("astuce:lalarme")
        self.fd, self.mb = membrane_()
        self.cl, self.cle = cloche_(), cle_()
        self.sa = C.Sablier(460) if hasattr(C, "Sablier") else None

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        N.poser(img, self.mb, [[1.0, 0, -200 - 120 * u], [0, 1.0, 1300 - 150]], 1)
        a = pas(self.ta - .3, self.ta + .1, t)
        for i in range(3):
            X = 200 + 340 * i - 120 * u
            poser_porte(img, X, 1440, .25 + .04 * math.sin(2 * t + i), 1.0, lueur=GLACE)
            c = math.cos((.25 + .04 * math.sin(2 * t + i)) * math.pi * .46)
            poser_libre(img, self.cle, X + 83 * c - 95 * (1 - c), 1440 - 160, .5, math.pi, 1, ax=.90, sx=c)
            sw = (.10 + .30 * a) * math.sin((7 + 9 * a) * t + i)
            poser_libre(img, self.cl, X, 880, .5, sw, 1, ay=.1)
            halo(img, X, 960, 90, OR_, .4 * a)
        schema_(img, t, self.t0 + .2, self.t1, txt=SYMB)
        halo(img, 540, 1100, 700, "8FD8FF", .18)
        poussieres_(15, (1, .9, .7)).poser(img, Camera(), t, 1.0)
        img = camera_(img, self.u(t), t, 1.0, 1.12, 540, 1200, 40)
        eclat(img, .84, .34)
        return img

    def moments(self):
        return [self.t0 + .3, self.ta + .2]


@functools.lru_cache(maxsize=1)
def bonbon_():
    """Bonbon à la menthe : boule blanche rayée de vert, papillotes torsadées."""
    t = piece(340, 160, lambda d: (d.ligne([(10, 30), (110, 70), (110, 90), (10, 130)], True).plein(), d.ligne([(330, 30), (230, 70), (230, 90), (330, 130)], True).plein()), "E8FFF4", "9AD8B8", bord=("FFFFFF", .9, 3), ombre=(0, 5, 7, .4), relief=.3, opaque=.85)
    t = sur(t, piece(340, 160, lambda d: d.rond(170, 80, 66).plein(), "FFFFFF", "D8E8E0", bord=("FFFFFF", 1, 4), ombre=(0, 8, 10, .45), relief=.4))
    return sur(t, piece(340, 160, lambda d: [d.courbe([(170 + 66 * math.cos(a), 80 + 66 * math.sin(a)), (170 + 20 * math.cos(a + .8), 80 + 20 * math.sin(a + .8)), (170 + 66 * math.cos(a + math.pi), 80 + 66 * math.sin(a + math.pi))]).trait(12) for a in (0, 1.05, 2.1)], "3ACB7A", **{**SEC, "opaque": .9}) * alpha(340, 160, lambda d: d.rond(170, 80, 64).plein())[..., None].astype(np.uint8))


class Bonbon(PlanCuisine):
    """Dans la cuisine du soir : le marmiton déballe un bonbon à la menthe rayé de vert, le lance en l'air et le gobe."""
    debut, transition = "astuce:fais-0.10", ("glisse", .42, dict(sens=1))
    nuance = "nuit"

    def monter(self):
        self.tb = self.v("astuce:bonbon")
        self.bo = bonbon_()

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=-20 + 20 * u, y=40 - 10 * u, z=.22 + .06 * u)
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(560, 1010, 3.2)
        f = pas(self.tb - .2, self.tb + .5, t)                                                      # le vol du bonbon
        g = pas(self.tb + .5, self.tb + .65, t)
        en = self.ma.poser(img, x, y, t, .96 * k, ouvert=1.0, regard=(.2, -.9 * math.sin(math.pi * f)), sourcil=.5, bouche="o" if .2 < f < 1 and g < 1 else "sourire" if g < 1 else "applique", rot=.02 * math.sin(2 * t), clin=False)
        self.pb.poser(img, cam, t, torchon=(820, .0))
        mx, my = en(0, 20)
        bx, by = mix(x + 200 * k, mx, f), mix(y + 120 * k, my, f) - 520 * k * math.sin(math.pi * f)
        if g < 1:
            poser_libre(img, self.bo, bx, by, .7 * k * (1 - .5 * g), 8 * f, 1)
        self.ma.bras(img, x + 150 * k, y + 110 * k, x + 210 * k - 60 * f * k, y + 130 * k - 300 * k * pas(self.tb - .3, self.tb - .1, t) * (1 - f), .96 * k, sens=-1)
        self.ma.bras(img, x - 150 * k, y + 110 * k, x - 220 * k, y + 170 * k, .96 * k, sens=1)
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [self.t0 + .2, self.tb + .2, self.t1 - .1]


@functools.lru_cache(maxsize=4)
def verre_(h=300, niveau=.55, carafe=False):
    """Verre d'eau (ou carafe) en papier calque : paroi claire, eau bleutée au niveau donné, reflets. Pied en bas, au milieu."""
    w = int(h * (.62 if not carafe else .70)) + 60
    H_ = h + 40
    if carafe:
        P = [(30, 20 + h * .02), (w * .5 - 30, 20), (w * .5 - 24, 20 + h * .28), (w - 30, 20 + h * .60), (w - 36, 20 + h), (36, 20 + h), (30, 20 + h * .60), (w * .5 - (w * .5 - 24) + 24, 20 + h * .28)]
        P = [(w * .5 - 34, 20), (w * .5 + 34, 20), (w * .5 + 30, 20 + h * .30), (w - 30, 20 + h * .62), (w - 38, 20 + h), (38, 20 + h), (30, 20 + h * .62), (w * .5 - 30, 20 + h * .30)]
    else:
        P = [(30, 20), (w - 30, 20), (w - 46, 20 + h), (46, 20 + h)]
    forme = lambda d: d.ligne(P, True).plein()
    m = alpha(w, H_, forme)
    t = decoupe(m * .45, "F0FBFF", "BFE4F4", bord=("FFFFFF", 1, 5), ombre=(0, 10, 14, .35), relief=.1)
    y0 = 20 + h * (1 - niveau)
    eau = m * (np.arange(H_)[:, None] > y0).astype(np.float32)
    t = sur(t, decoupe(eau * .75, "BFEAFF", "5AA8D8", bord=None, ombre=None, relief=.15))
    t = sur(t, piece(w, H_, lambda d: d.ligne([(w * .28, 40), (w * .24, 20 + h * .9)]).trait(8), "FFFFFF", **{**SEC, "opaque": .6}))
    return t


class Eau(PlanCuisine):
    """Aussitôt après : il verse de l'eau de la carafe dans un verre et boit. Dans la carafe, un petit thermomètre : l'eau est à peine fraîche, plus bas que la pièce (niveau illustratif, sans chiffre)."""
    debut, transition = "astuce:puis-0.10", ("fondu", .28)
    nuance = "nuit"

    def monter(self):
        self.tv, self.tb = self.v("astuce:bois"), self.v("astuce:fraîche")
        self.ca = verre_(430, .55, True)
        self.vv, self.vp = verre_(230, .02), verre_(230, .70)

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=30 - 30 * u, y=60, z=.30 + .05 * u)
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(600, 1010, 3.2)
        v = pas(self.tv - .35, self.tv + .1, t)                                                     # on verse
        b = pas(self.tb - .2, self.tb + .3, t)                                                      # on boit
        en = self.ma.poser(img, x, y, t, .96 * k, ouvert=1.0 - .4 * b, regard=(-.6, .6 - 1.0 * b), sourcil=.3, bouche="sourire" if b < .3 else "applique", rot=.02 * math.sin(2 * t), clin=False)
        self.pb.poser(img, cam, t, torchon=(820, .0))
        # la carafe, qui penche pour verser, puis se repose
        cx, cy = x - 330 * k, y + 250 * k
        r = .9 * v * (1 - b)
        poser_libre(img, self.ca, cx, cy, .9 * k, r, 1, ay=.96)
        poser_thermo(img, cx - 20 * k, cy - 40 * k, .35 * k, .40, r, .95)
        if .2 < v < 1 and b < .2:                                                                    # le filet d'eau
            d = Dessin(W, H)
            d.courbe([(cx + 160 * k, cy - 330 * k), (cx + 200 * k, cy - 150 * k), (x - 120 * k, y + 120 * k)]).trait(14 * k)
            N.voile(img, flou(d.alpha(), 2), col("BFEAFF"), .8)
        # le verre : posé, puis porté à la bouche
        mx, my = en(0, 30)
        gx, gy = mix(x - 120 * k, mx + 40 * k, b), mix(y + 250 * k, my + 190 * k, b)
        tv = self.vv if v < .5 else self.vp
        self.ma.bras(img, x + 150 * k, y + 110 * k, gx + 60 * k, gy - 80 * k, .96 * k, sens=-1, objet=lambda im: poser_libre(im, tv, gx, gy, mix(.8, .6, b) * k, -.35 * b, 1, ay=.96))
        img = camera_(img, self.u(t), t, 1.0, 1.08, 540, 1000, 30)
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [self.t0 + .2, self.tv, self.tb + .3]


class Banquise(Plan):
    """Gros plan : il a bu et ouvre de grands yeux ; dans sa bulle de pensée, il se voit sur la banquise avec un manchot ; dans le vrai verre, un petit thermomètre garde le niveau « à peine fraîche » de la carafe : l'eau n'est pas plus froide (niveau illustratif)."""
    debut, transition = "astuce:et#2-0.10", ("encre", .45, dict(sens="centre", c="BFEAFF"))

    def preparer(self):
        v = self.v
        self.ts, self.tf = v("astuce:semblera"), v("astuce:froide")
        self.bg, self.m = cuisine_floue("nuit"), grand_marmiton()
        from film import menagerie as MG
        self.mc = MG.Manchot(.9)
        self.fo = MG.floe(560, 44, 2)
        self.nv = [D.banc_nuages(880, 330, "FFFFFF", "DCE8F8", 5), D.banc_nuages(880, 300, "F4F8FF", "C8D8F0", 9)]
        self.ve = verre_(300, .55)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = recadrer(self.bg, 1.06 + .06 * u, 540, 900)
        fr = pas(self.ts - .2, self.ts + .3, t)
        self.m.poser(img, 380, 1500, t, .95, ouvert=1.05 + .15 * fr, regard=(.6, -.7), sourcil=.3 + .7 * fr, bouche="o" if fr > .3 else "sourire", clin=False)
        # le vrai verre, posé à droite, et le thermomètre, inchangés
        tv = self.ve
        poser_libre(img, tv, 820, 1480, .95, 0, 1, ay=.96)
        poser_thermo(img, 820, 1440, .45, .40, .06, 1)
        # la bulle de pensée : la banquise
        a = ressort(max(t - self.ts + .2, 0) / .8, 1.0, 5) if t > self.ts - .2 else 0
        if a > .01:
            bx, by = 600, 560 + 8 * math.sin(1.6 * t)
            for i, (x, y, r_) in enumerate(((420, 950, 22), (480, 870, 34))):
                q = pas(self.ts - .26 + .08 * i, self.ts - .06 + .08 * i, t)
                poser_libre(img, piece(120, 120, lambda d: d.rond(60, 60, r_).plein(), "FFFFFF", "DCE8F8", ombre=(0, 6, 8, .3)), x, y + 5 * math.sin(2 * t + i), q)
            poser_libre(img, self.nv[1], bx - 20, by + 60, .95 * a, .01 * math.sin(t), 1)
            poser_libre(img, self.nv[0], bx, by, .92 * a, 0, 1)
            poser_libre(img, self.fo, bx, by + 130 * a, .78 * a, .03 * math.sin(1.4 * t), 1)
            self.mc.poser(img, bx + 60 * a, by + 110 * a, t, .85 * a + .01, froid=1.0, ailes=(.3 + .2 * math.sin(3 * t), .3))
            neige(img, bx - 330 * a, by - 200 * a, 660 * a + 1, 420 * a + 1, t, a, .25, .6 * a, 14)
        img = camera_(img, u, t, 1.0, 1.12, 540, 1000, 40)
        eclat(img, .87, .30)
        return img

    def moments(self):
        return [self.t0 + .2, self.ts + .4, self.tf + .3]


# ================================================================ le piment
@functools.lru_cache(maxsize=1)
def piment_():
    """Un piment rouge de papier, queue verte ; le film lui prête deux yeux et un sourire en coin."""
    w, h = 520, 260
    t = piece(w, h, lambda d: d.courbe([(70, 120), (160, 70), (300, 70), (430, 110), (500, 190), (470, 200), (380, 170), (250, 180), (140, 190), (70, 160)], True, .8).plein(), "F4503E", "A01E22", bord=("FFB0A0", .9, 5), ombre=(0, 10, 14, .5), relief=.4, lum=[(220, 100, 120, "FFC0B0", .35)])
    t = sur(t, piece(w, h, lambda d: (d.courbe([(74, 140), (40, 110), (20, 60), (40, 40)]).trait(18), d.courbe([(60, 90), (110, 100), (130, 140), (90, 170)], True, .7).plein()), "5AB04A", "2E6A2A", bord=("C8F0B0", .7, 3), ombre=(0, 5, 7, .45), relief=.35))
    t = sur(t, piece(w, h, lambda d: [d.rond(210 + 56 * q, 112, 21).plein() for q in (0, 1)], "FFFFFF", "E0E0E8", bord=("6A1E1E", .8, 2), ombre=(0, 3, 4, .4)))
    t = sur(t, piece(w, h, lambda d: [d.rond(216 + 56 * q, 116, 9).plein() for q in (0, 1)], "1C1028", **SEC))
    t = sur(t, piece(w, h, lambda d: [d.ligne([(188 + 56 * q, 84 - 8 * q), (236 + 56 * q, 92 + 4 * q)]).trait(7) for q in (0, 1)], "5A0E10", **SEC))
    return sur(t, piece(w, h, lambda d: d.courbe([(220, 152), (260, 160), (300, 146)]).trait(6), "5A0E10", **SEC))


@functools.lru_cache(maxsize=1)
def capsaicine_():
    """La capsaïcine, bulle rouge braise au visage de filou (pas un schéma de la molécule)."""
    return Vilain(130, BRAISE, ("FF9A7A", "C8381E", "FFE0D0"), ("7A1A0E", "3A0A04", "FFC8B0"), "FF8A5A")


@functools.lru_cache(maxsize=1)
def cle_rouge_():
    t = piece(360, 140, lambda d: (d.rond(70, 70, 56).plein(), d.ligne([(110, 60), (330, 60), (330, 82), (110, 82)], True).plein(), d.ligne([(270, 80), (270, 118), (296, 118), (296, 80)], True).plein(),
                                   d.ligne([(230, 80), (230, 106), (250, 106), (250, 80)], True).plein()), BRAISE, "A01E16", bord=("FFE0D0", .9, 4), ombre=(0, 7, 10, .5), relief=.4)
    return sur(t, piece(360, 140, lambda d: d.rond(70, 70, 24).plein(), "3A0A04", **SEC))


class Piment(PlanCuisine):
    """Sur la planche, le soir : un piment rouge glisse vers nous, l'œil en coin ; de lui sort la capsaïcine, une bulle rouge braise qui fait la même grimace de filou que le menthol ; le mot « la capsaïcine » s'écrit le temps que la voix le dise."""
    debut, transition = "piment:debut-0.12", ("glisse", .42, dict(sens=-1))
    nuance = "nuit"

    def monter(self):
        self.tc = self.v("piment:capsaïcine")
        self.pi, self.ca = piment_(), capsaicine_()
        self.pl = planche(1000, 250)

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=60 - 40 * u, y=120, z=.55 + .08 * u)
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(780, 1010, 3.2)
        self.ma.poser(img, x, y, t, .96 * k, ouvert=.9 + .2 * pas(self.tc - .3, self.tc, t), regard=(-.9, .8), sourcil=.2 + .5 * pas(self.tc - .3, self.tc, t), bouche="moue", rot=-.05, clin=True)
        self.pb.poser(img, cam, t, torchon=(820, .0))
        X, Y_, q = cam.point(420, 1290, 2.4)
        poser_libre(img, self.pl, X, Y_ + 40 * q, q, 0, 1)
        f = pas(self.t0, self.t0 + .7, t)
        px = mix(-300, X, doux(f))
        halo(img, px, Y_ - 40, 240, "FF6A4A", .30)
        poser_libre(img, self.pi, px, Y_ - 20 * q + 4 * math.sin(4 * t), 1.15 * q, -.05 + .04 * math.sin(2 * t), 1)
        o = pas(self.tc - .3, self.tc + .3, t)
        if o > .01:
            cy = mix(Y_ - 40, Y_ - 380, ressort(o, 1.2, 5) if o < 1 else 1)
            self.ca.poser(img, px + 60, cy, t, .9 * min(o * 1.4, 1) + .01, .05 * math.sin(2 * t), regard=(.6, .3), op=min(o * 2, 1))
        eclat(img, .87, .30)
        return img

    def textes(self, img, t):
        mot(img, t, self.tc - .05, self.t1 - .05, "la capsaïcine", 420, 560, 86, "FFE8E0", voile="2A0A06")
        schema_(img, t, self.tc - .2, self.t1, y=700, txt="couleurs symboliques")

    def moments(self):
        return [self.t0 + .4, self.tc + .3, self.t1 - .1]


class PorteRouge(Plan):
    """Sur un nerf voisin (au loin, un autre nerf et ses portes bleues) : une autre porte, rouge braise, une flamme sur son battant ; la capsaïcine y glisse sa clé rouge, et la porte de la chaleur qui brûle s'ouvre sur une lueur de braise (TRPV1 ; schéma)."""
    debut, transition = "piment:ouvre-0.10", ("traversee", .42, dict(cx=700, cy=1100, flash=.05))

    def preparer(self):
        v = self.v
        self.to, self.tb = v("piment:ouvre"), v("piment:brûle")
        self.fd, self.mb = membrane_()
        self.ca, self.cl = capsaicine_(), cle_rouge_()

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        N.poser(img, self.mb, [[.6, 0, -200 - 40 * u], [0, .6, 760 - 90]], .7)                           # au loin, un autre nerf et ses portes bleues
        for i in range(3):
            poser_porte(img, 160 + 330 * i - 40 * u, 845, 0, .5, op=.7)
        N.poser(img, self.mb, [[1.15, 0, -300 - 80 * u], [0, 1.15, 1380 - 172]], 1)
        X, Y0 = 640 - 40 * u, 1440
        o = pas(self.tb - .3, self.tb + .3, t)
        if o > .01:
            for i in range(3):
                C.vapeur(img, X, Y0 - 100, 240, 460, t + i, .4 * o, 3, 11 + i, "FFB07A", 40, .8)
        poser_porte(img, X, Y0, o, 1.35, "chaud", lueur="FF7A3A")
        k = pas(self.t0 + .1, self.to + .5, t)
        mx, my = mix(1150, 930, doux(k)), mix(800, 1000, doux(k)) + 12 * math.sin(3 * t)
        self.ca.poser(img, mx, my, t, .8, .05 * math.sin(2 * t), regard=(-1, .3))
        c = math.cos(o * math.pi * .46)
        sx, sy = X + 112 * c - 1.35 * 138 * (1 - c), Y0 - 216
        kx, ky = mix(mx - 60, sx, doux(k)), mix(my + 80, sy, doux(k))
        poser_libre(img, self.cl, kx, ky, .70, math.pi, 1, ax=.90, sx=max(c, .3))
        halo(img, X, Y0 - 300, 360, "FF5A2A", .45 * o)
        schema_(img, t, self.t0 + .2, self.t1, txt=SYMB)
        eclat(img, .84, .34)
        return img

    def moments(self):
        return [self.t0 + .3, self.to + .4, self.tb + .3]


class Feu(Plan):
    """Gros plan : le marmiton vire au rouge, de la fumée lui sort des oreilles et il crache des flammes de papier ; à côté, le thermomètre de la cuisine n'a pas bougé (niveau illustratif) : c'est une sensation, sa bouche croit prendre feu."""
    debut, transition = "piment:et-0.10", ("lumiere", .35, dict(cx=540, cy=1300, c="FF7A3A"))

    def preparer(self):
        self.tf = self.v("piment:feu")
        self.bg, self.m = cuisine_floue("nuit"), grand_marmiton()
        self.fl = C.Flammes(420, 520, 7)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = recadrer(self.bg, 1.06 + .06 * u, 540, 900)
        f = pas(self.t0, self.tf, t)
        N.voile(img, plein(), col("FF6A3A"), .18 * f)
        tr = 3 * math.sin(40 * t) * f
        en = self.m.poser(img, 470 + tr, 1520, t, 1.0, ouvert=1.0 + .15 * f, regard=(0, -.3), sourcil=.2 + .8 * f, bouche="o" if f > .4 else "moue", teinte=(mix(1, 1.18, f), mix(1, .70, f), mix(1, .62, f)), clin=False)
        for s_ in (-1, 1):                                                                           # fumée des oreilles
            ox, oy = en(s_ * 250, -40)
            C.vapeur(img, ox, oy, 240, 520, t + s_, .9 * f, 4, 5 + s_, "F4F4F4", 50, 1.1)
        if f > .3:                                                                                   # un souffle de braise sort de sa bouche
            mx, my = en(0, 80)
            g = (f - .3) / .7
            halo(img, mx, my + 40, 200, "FF8A3A", .7 * g)
            C.vapeur(img, mx + 120, my - 40, 440, 420, t, .75 * g, 4, 17, "FFB07A", 60, 1.2)
        poser_thermo(img, 900, 1500, .70, .50, .04 * math.sin(2 * t), 1)
        eclat(img, .84, .34)
        return img

    def moments(self):
        return [self.t0 + .2, self.tf + .2, self.t1 - .1]


# ================================================================ la fin
@functools.lru_cache(maxsize=4)
def demi_pomme_(brun=0.0):
    """Une demi-pomme, face coupée vers nous : peau rouge, chair crème (qui tourne au brun selon brun, de 0 à 1), cœur et pépins."""
    w, h = 420, 400
    chair0 = melange("FFF4D0", "B8782E", brun)
    chair1 = melange("E8D49A", "7A4A1A", brun)
    P = [(210 + 190 * math.cos(a) * (1 + .06 * math.cos(2 * a)), 215 + 170 * math.sin(a) * (1 - .12 * (math.sin(a) < 0) * abs(math.cos(a)) ** 4)) for a in np.linspace(0, TAU, 40)[:-1]]
    t = piece(w, h, lambda d: d.courbe(P, True, .9).plein(), "E8303A", "8A1020", bord=("FFB0B0", .8, 5), ombre=(0, 12, 16, .5), relief=.35)
    Q = [(210 + (x - 210) * .9, 215 + (y - 215) * .88) for x, y in P]
    t = sur(t, piece(w, h, lambda d: d.courbe(Q, True, .9).plein(), chair0, chair1, bord=("FFFFFF", .5, 3), ombre=None, relief=.25))
    t = sur(t, piece(w, h, lambda d: d.courbe([(210, 150), (250, 200), (240, 260), (210, 280), (180, 260), (170, 200)], True, .8).plein(), melange("F0E0A8", "8A5A22", brun), melange("D8C080", "5A3410", brun), **{**SEC, "opaque": .7}))
    t = sur(t, piece(w, h, lambda d: [d.rond(210 + 26 * math.cos(a), 215 + 34 * math.sin(a), 9, 14).plein() for a in np.linspace(0, TAU, 6)[:-1]], "5A2E14", "2A1408", ombre=(0, 2, 3, .4), relief=.4))
    return sur(t, piece(w, h, lambda d: d.courbe([(210, 52), (214, 20), (226, 4)]).trait(9), "6A3E1E", **SEC))


@functools.lru_cache(maxsize=1)
def citron_():
    """Un quartier de citron, pulpe à rayons."""
    w, h = 300, 220
    t = piece(w, h, lambda d: d.courbe([(20, 150), (150, 20), (280, 150), (150, 200)], True, .7).plein(), "FFE04A", "C8A01E", bord=("FFF6C0", .9, 4), ombre=(0, 8, 11, .45), relief=.35)
    t = sur(t, piece(w, h, lambda d: d.courbe([(40, 148), (150, 40), (260, 148), (150, 180)], True, .7).plein(), "FFF4A0", "F0D050", bord=None, ombre=None, relief=.2))
    return sur(t, piece(w, h, lambda d: [d.ligne([(150, 170), (150 + 110 * math.cos(a), 170 - 110 * math.sin(a))]).trait(4) for a in np.linspace(.35, math.pi - .35, 6)], "FFFBE0", **SEC))


class Pomme(Plan):
    """Gros plan sur la planche, au matin : une moitié de pomme fraîchement coupée brunit à vue d'œil (accéléré, illustratif) ; au-dessus, l'ardoise : « Prochain épisode »."""
    debut, transition = "outro:debut-0.12", ("fondu", .42)

    def preparer(self):
        self.tp = self.v("outro:pomme")
        self.bg = cuisine_floue("matin", 330, 160, 1.6, 11)
        self.P = [demi_pomme_(b) for b in np.linspace(0, .85, 8)]
        self.pl = planche(1000, 250)
        self.pb = plan_bois()
        self.ar = ardoise()

    def image(self, t):
        u = self.u(t)
        img = recadrer(self.bg, 1.06 + .05 * u, 540, 820)
        self.pb.poser(img, Camera(z=.03 * u), t, 1120, 2.0, torchon=None)
        poser_libre(img, self.pl, 540, 1340, 1.0, 0, 1)
        b = pas(self.tp - .3, self.t1 + .4, t)
        e = 1.15 + .12 * u
        poser_libre(img, self.P[min(int(b * 8), 7)], 540, 1180, e, .03 * math.sin(1.2 * t), 1)
        halo(img, 540, 1100, 380, "FFE8C0", .22)
        poser_libre(img, self.ar, 540, 520, .9, .012 * math.sin(1.1 * t), 1)
        a = pas(self.t0 + .1, self.t0 + .4, t)
        Y.ecrire(img, "Prochain", 540, 540, "titre", 80, "FFF8EA", a, 0, .35, align=0)
        Y.ecrire(img, "épisode", 540, 630, "titre_it", 80, "FFE08A", a, 0, .35, align=0)
        C.vapeur(img, 540, 1000, 300, 500, t, .25, 3, 21, "FFFFFF", 40, .5)
        img = camera_(img, self.u(t), t, 1.0, 1.12, 540, 1100, 40)
        eclat(img, .87, .30)
        return img

    def textes(self, img, t):
        """Écrit à la craie sur l'ardoise (elle appartient à l'image) : répété ici pour l'audit seulement."""
        if not Y.A_SEC[0]:
            return
        a = pas(self.t0 + .1, self.t0 + .4, t)
        Y.ecrire(img, "Prochain", 540, 540, "titre", 80, "FFF8EA", a, 0, .35, align=0)
        Y.ecrire(img, "épisode", 540, 630, "titre_it", 80, "FFE08A", a, 0, .35, align=0)

    def moments(self):
        return [self.t0 + .3, self.tp + .6, self.t1 - .1]


class Citron(PlanCuisine):
    """Au matin, dans la cuisine : sur la planche, deux moitiés de pomme ; l'une a bruni (accéléré), l'autre reçoit quelques gouttes de citron et brunit beaucoup moins (illustratif : le citron freine, il n'empêche pas). L'ardoise : « La pomme et le citron ». Clin d'œil du marmiton, et la cuisine se referme en iris."""
    debut, transition = "outro:et-0.10", ("glisse", .40, dict(sens=1))
    nuance = "matin"
    ecrit = ((0.0, None, ["La pomme", "et le *citron*"], 88),)

    def monter(self):
        v = self.v
        self.tp, self.tc, self.ts = self.t0 - 1.6, v("outro:citron"), v("outro:les")
        self.P = [demi_pomme_(b) for b in np.linspace(0, .85, 8)]
        self.ci = citron_()
        self.pl = planche()

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        cam = Camera(x=-10 + 22 * u, y=6 - 12 * u, z=.04 + .10 * doux(u))
        self.cu.poser(img, cam, t)
        x, y, k = cam.point(720, 1010, 3.2)
        fi = pas(self.ts, self.ts + .3, t)
        cw = math.exp(-((t - self.ts - 1.05) / .13) ** 2)
        self.ma.poser(img, x, y + 3 * math.sin(2 * t), t, .96 * k, ouvert=1.0 * (1 - cw), regard=(mix(-.7, 0, fi), mix(.6, .1, fi)), sourcil=.4, bouche="o" if self.tp < t < self.tc else "sourire" if fi < .5 else "rire", rot=-.03 + .03 * math.sin(1.3 * t), clin=False)
        self.poser_ardoise(img, cam, t)
        self.pb.poser(img, cam, t, torchon=(820, .0))
        X, Y_, q = cam.point(270, 1206, 2.3)
        poser_libre(img, self.pl, X, Y_ + 60 * q, q, 0, 1)
        b = pas(self.tp, self.tp + 2.2, t)                                                           # la moitié de gauche brunit (accéléré)
        for dx, br in ((-105, b), (105, .35 * b)):
            poser_libre(img, self.P[int(round(br / .85 * 7)) if br <= .85 else 7], X + dx * q, Y_ + 20 * q, .58 * q, .05 * (dx > 0), 1)
        c = pas(self.tc - .4, self.tc + .1, t) * (1 - pas(self.tc + 1.2, self.tc + 1.6, t))         # le citron vient presser quelques gouttes sur l'autre
        if c > .01:
            poser_libre(img, self.ci, X + 115 * q, Y_ - mix(500, 190, c) * q, .55 * q, -.4 + .2 * math.sin(6 * t) * c, c)
            for i in range(3):
                g = (t - self.tc - .1 - .18 * i)
                if 0 < g < .5:
                    poser_libre(img, goutte(), X + (105 + 14 * i) * q, Y_ + (-150 + 300 * g) * q, .45 * q, 0, 1 - g * 2)
        self.ma.bras(img, x + 150 * k, y + 112 * k, mix(850, 938, fi) + 26 * math.sin(10 * t) * fi, mix(1216, 830, fi), .96 * k, sens=-1)
        self.ma.bras(img, x - 150 * k, y + 108 * k, x - 60 * k, y + 330 * k, .96 * k, sens=1)
        img = camera_(img, self.u(t), t, 1.0, 1.06, 540, 1000, 20)
        eclat(img, .87, .30)
        o = pas(self.t1 - 1.0, self.t1 - .30, t)                                                     # fermeture à l'iris
        if o > 0:
            cx, cy = x, y - 140 * k
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            R = mix(1500, 340, doux(sat(o * 1.4)))
            qq = np.hypot(xx - cx, yy - cy) - R
            z = np.clip(qq / 3, 0, 1)[..., None]
            img = img * (1 - z) + col("2A6A64") * (1 - .35 * np.exp(-np.maximum(qq, 0) / 26))[..., None] * z
        return img

    def moments(self):
        return [self.t0 + .5, self.tp + 1.0, self.tc + .3, self.ts + .9]


PLANS = [Croque, Givre, Thermo, QuiMent, Tribunal, Bouche, Nerfs, Interroge, Portes, Descend, Seuil, Message, Coupable, Cle, Ouvre, Alarme, Annee, Labos, Medaille, Remise, Capteurs, Pretes, Bonbon, Eau, Banquise, Piment, PorteRouge, Feu, Pomme, Citron]

# ======================================================================= BANDE-SON : de vrais enregistrements, calés sur les gestes
_b, _lieu = E.bruit, E.lieu


def _chute_thermo(p):
    """Seuil : un tic à chaque graduation que le liquide descend (mêmes formules que l'image)."""
    L = []
    for i, v in enumerate(range(33, 24, -1)):
        T = np.linspace(p.t0, p.t1, 600)
        k = np.argmax([mix(34, 22, doux(pas(p.td - .6, p.ts + 1.6, x))) < v for x in T])
        if k:
            L.append(_b(float(T[k]), "tic", -19 + .6 * i, v=1.0 + .04 * i, pan=.5))
    return L


BANDE_SON = {
    "Croque": lambda p: [_lieu(p, "vent_creux", -24), _lieu(p, "mijote", -24), _b(p.t0 + .25, "buisson", -15, d=.5, pan=-.5), _b(p.tc, "croque", -3)],
    "Givre": lambda p: [_b(p.t0 - .2, "passage", -12, v=1.1), _lieu(p, "vent_fort", -12, a=p.tf - .1, att=.2), _b(p.tf + .02, "glace_craque", -6), _lieu(p, "gel", -14, a=p.tf),
                        _b(p.th - .22, "tissu", -6, v=1.2), _b(p.th - .05, "pop", -12, v=.8)],
    "Thermo": lambda p: [_lieu(p, "vent_creux", -26), _b(p.tt + .18, "pose", -5, pan=.1), _b(p.tr + .05, "verre", -11, v=1.6, d=.3), _b(p.tr + .45, "verre", -11, v=1.7, d=.3), _b(p.tr + .7, "tic", -18, v=.9)],
    "QuiMent": lambda p: [_lieu(p, "horloge", -15), _b(p.t0 + .05, "flash", -12, v=.7), _b(p.t0 + .30, "flash", -14, v=.8), _b(p.tm - .25, "corde_air", -12, v=.8)],
    "Tribunal": lambda p: [_lieu(p, "horloge", -17), _b(p.t0 - .25, "page", -10, v=1.1), _b(p.tv, "planche", -2, v=.8), _b(p.tv + .01, "bois", -8), _b(p.tm + .1, "gloussement", -15, v=1.3, pan=.5)],
    "Bouche": lambda p: [_b(p.t0 - .2, "passage", -8, v=.8), _lieu(p, "bulles", -17), _lieu(p, "souffle_bougie", -22, v=.6), _b(p.tb + .1, "tic", -17, v=.8)],
    "Nerfs": lambda p: [_b(p.t0 - .15, "passage", -9, v=.7), _lieu(p, "paille", -21), _b(p.tg + .05, "pop", -18, v=1.5), _b(p.tg + .15, "pop", -19, v=1.7, pan=.4)],
    "Interroge": lambda p: [_lieu(p, "paille", -23), _b(p.ti - .3, "grince", -11, v=.8), _b(p.ti + .05, "flash", -12, v=.6)],
    "Portes": lambda p: [_b(p.t0 - .15, "passage", -9, v=.75), _lieu(p, "paille", -22)] + [_b(p.tc + .08 * i, "ding", -21 + i, v=1.3 + .05 * i, pan=-.5 + .2 * i) for i in range(5)],
    "Descend": lambda p: [_lieu(p, "paille", -23)] + [x for x in _chute_thermo(p) if x],
    "Seuil": lambda p: [_lieu(p, "paille", -23, b=p.to_), _b(p.to_ - .05, "porte", -6), _lieu(p, "vent_fort", -12, a=p.to_, att=.2), _lieu(p, "gel", -14, a=p.to_ + .1)] + _chute_thermo(p),
    "Message": lambda p: [_lieu(p, "arc", -14, a=p.te - .1, b=p.tc + .15, att=.05, rel=.1), _b(p.te - .05, "corde_air", -12, v=1.2), _b(p.tf, "ding", -7, v=.75, d=1.2), _b(p.tf + .02, "clochettes", -12, v=1.0), _b(p.tf + .1, "glace_clac", -12)],
    "Coupable": lambda p: [_lieu(p, "horloge", -20), _b(p.tc - .3, "flash", -10, v=.7), _b(p.tm - .45, "tissu", -6, v=1.1), _b(p.tm - .2, "pop", -8, v=.8), _b(p.tm + .25, "rire_mechant", -9, v=1.35, d=1.0)],
    "Cle": lambda p: [_b(p.t0 - .15, "passage", -9, v=.8), _lieu(p, "paille", -22), _b(p.tf, "corde_air", -14, v=1.1), _b(p.tk + .08, "claves", -6, v=1.0), _b(p.tk + .30, "tic", -8, v=.7)],
    "Ouvre": lambda p: [_b(p.to - .2, "porte", -6, v=.95), _b(p.tm + .1, "gloussement", -14, v=1.4, pan=.4)],
    "Alarme": lambda p: [_lieu(p, "arc", -16, b=p.tc + .2, att=.05, rel=.1), _b(p.tc + .2, "ding", -7, v=.75, d=1.2), _b(p.tc + .22, "clochettes", -12), _b(p.tc + .45, "pop", -12, v=.9)],
    "Annee": lambda p: [_b(p.t0 - .25, "page2", -10)] + [_b(p.t0 + .1 + (p.ta - p.t0 - .1) * (k + .5) / 3, "page", -14, v=1.3 + .05 * k, d=.3) for k in range(3)] + [_b(p.ti - .12, "goutte", -10), _b(p.ti + .1, "ding", -14, v=1.1)],
    "Labos": lambda p: [_lieu(p, "horloge", -19), _b(p.te - .3, "tic", -10, v=.8, pan=-.5), _b(p.te - .05, "tic", -10, v=.85, pan=.5), _b(p.tc - .3, "ding", -14, v=1.2, pan=-.5), _b(p.tc - .15, "ding", -14, v=1.2, pan=.5)],
    "Medaille": lambda p: [_b(p.tj - .4, "tic", -12, v=.9, pan=-.5), _b(p.tp - .4, "tic", -12, v=.9, pan=.5), _lieu(p, "clochettes", -28), _lieu(p, "horloge", -22)],
    "Remise": lambda p: [_b(p.t0 + .1, "lame_air", -14, v=.8), _b(p.tn + .15, "ding", -10, v=.9, d=1.2), _lieu(p, "clochettes", -26)],
    "Capteurs": lambda p: [_b(p.tt, "glace_clac", -12), _b(p.tt + .2, "feu", -12, d=.8), _b(p.to, "plume", -8), _lieu(p, "clochettes", -26)],
    "Pretes": lambda p: [_b(p.t0 - .15, "passage", -9, v=.8), _lieu(p, "horloge", -14), _lieu(p, "grelots", -20, a=p.ta - .4, v=1.2)],
    "Bonbon": lambda p: [_lieu(p, "vent_creux", -26), _b(p.t0 + .1, "parchemin", -8, v=1.3), _b(p.tb - .2, "lame_air", -14, v=1.4), _b(p.tb + .55, "gloup", -5, v=1.1)],
    "Eau": lambda p: [_lieu(p, "fontaine", -11, a=p.tv - .3, b=p.tv + .3, att=.05, rel=.1), _b(p.tv + .3, "glacons_verre", -18, v=1.1), _b(p.tb + .1, "gloup", -6), _b(p.tb + .35, "gloup", -8, v=1.1)],
    "Banquise": lambda p: [_lieu(p, "vent_fort", -19, a=p.ts - .1), _b(p.ts - .1, "pop", -12, v=.9), _b(p.tf + .1, "couic", -14, pan=.3, d=.5)],
    "Piment": lambda p: [_lieu(p, "vent_creux", -26), _b(p.t0 + .1, "passage", -10, v=1.1), _b(p.t0 + .65, "pose", -8), _b(p.tc, "pop", -6, v=.8), _b(p.tc + .35, "rire_mechant", -10, v=1.15, d=1.0)],
    "PorteRouge": lambda p: [_b(p.t0 - .15, "passage", -9, v=.8), _b(p.to + .45, "claves", -7, v=.9), _b(p.tb - .3, "porte", -6, v=.9), _lieu(p, "feu", -9, a=p.tb - .1, att=.2)],
    "Feu": lambda p: [_lieu(p, "feu", -7, a=p.t0 + .3, att=.3), _lieu(p, "cocotte", -14, a=p.tf - .3, att=.3), _b(p.tf + .1, "pschitt", -8)],
    "Pomme": lambda p: [_lieu(p, "oiseaux", -19), _b(p.t0 + .3, "pose", -9), _lieu(p, "mijote", -26)],
    "Citron": lambda p: [_lieu(p, "oiseaux", -20), _b(p.tc - .2, "lame_air", -16, v=1.3)] + [_b(p.tc + .1 + .18 * i, "goutte", -12 - i, v=1.1 + .1 * i) for i in range(3)]
    + [_b(p.ts + 1.03, "ding", -9, v=1.2), _b(p.t1 - 1.05, "passage", -12, v=.8)],
}
MIXAGE = dict(musique=-11.0, sons=-11.0, effacement=-8.5, effacement_sons=.75)

# ======================================================================= MUSIQUE : orchestre de chambre, une couleur par scène
ORCHESTRE = True
MUSIQUE = [("0", "hook:pourtant-0.10", ["G", "D", "Em", "A7"], "malice", 1.0), ("hook:pourtant-0.05", "hook:alors-0.15", ["Em", "Am"], "berceuse", .95), ("hook:alors-0.10", "indice1:debut-0.10", ["Dm", "A7"], "enquete", 1.0),
           ("indice1:debut-0.05", "indice1:mais-0.15", ["D", "G", "A7"], "malice_douce", 1.0), ("indice1:mais-0.10", "indice2:debut-0.15", ["Dm", "Gm", "A7"], "enquete", .95),
           ("indice2:debut-0.05", "indice2:elles-0.15", ["Bm", "G"], "berceuse", 1.0), ("indice2:elles-0.10", "indice2:et-0.15", ["Em", "B7"], "montee", .9), ("indice2:et-0.05", "revelation:debut-0.15", ["D", "A7", "D"], "galop", 1.0),
           ("revelation:debut-0.05", "revelation:il-0.15", ["Dm"], "revelation", .6), ("revelation:il-0.10", "revelation:et#2-0.15", ["Dm", "Gm", "A7"], "malice", 1.0), ("revelation:et#2-0.05", "nobel:debut-0.15", ["Dm", "A7"], "galop", .9),
           ("nobel:debut-0.05", "nobel:en#2-0.15", ["Em", "Am", "B7"], "usine", .9), ("nobel:en#2-0.10", "astuce:debut-0.15", ["G", "D", "C", "D"], "ample", .62),
           ("astuce:debut-0.05", "astuce:fais-0.15", ["Em", "Bm"], "berceuse", .95), ("astuce:fais-0.10", "astuce:et#2-0.15", ["G", "D", "A7"], "malice", 1.0), ("astuce:et#2-0.05", "piment:debut-0.15", ["Bm", "Em"], "montee", .85),
           ("piment:debut-0.05", "piment:et-0.15", ["Dm", "A7"], "galop", 1.0), ("piment:et-0.10", "outro:debut-0.15", ["Dm", "Bb", "A7"], "faux", .9),
           ("outro:debut-0.05", "outro:les-0.10", ["D", "G", "A7"], "malice_douce", 1.0), ("outro:les-0.05", "outro:les+0.95", ["G", "A7"], "malice_douce", 1.0), ("outro:les+1.03", "fin", ["D"], "vrai", 1.1)]
