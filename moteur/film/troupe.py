# -*- coding: utf-8 -*-
"""La troupe de « LA SCIENCE DANS L'ASSIETTE » : personnages, accessoires et petits mondes animés, prêts à rejouer (depuis le 01/01/2027, épisode de l'oignon).

À importer dans un film.py :  from film.troupe import *      (les textures lourdes sont gardées en mémoire : les appeler librement)
  Décor       cuisine(nuance), cuisine_floue(nuance, x, y, z, flou), plan_bois(), planche(w, h), nature_morte() -> (nettes, floues), PlanCuisine (base d'un plan : décor + ardoise où s'écrit « ecrit »)
  Gens        marmiton(), grand_marmiton() (gros plans), Savant(k, longs, cravate), oeil_marmiton() + sourcil() + tache_rousseur() ; humeurs et gestes : voir marmiton.py
  Émotions    fontaine(img, x, y, sens, t, force) larmes en jet, goutte(), etoile_choc(), lettre_z()
  Chimie      Enzyme (pelote à poche, yeux, bouches ; .poser), Vilain (bulle au visage fourbe), membrane(img, contour, t), superellipse(...) ; billes : C.bulle + C.molecule
  Objets      loupe() -> (texture, ancre), Manometre, engrenage, Tapis (tapis roulant), voiture() -> (caisse, roue, places), microscope, Frigo (porte qui pivote), tenue_hiver(), escargot, papillon(img, x, y, t), vagues()
  Jets        perle() gouttelette translucide, gerbe(img, x, y, secondes, n, …) ; et Brouillard (plans_cuisine.py)
  Écrits      mot(img, t, a, b, texte, x, y) : un mot le temps que la voix le dise ; schema(img, t, a, b) : « schéma simplifié » ; coins_sombres(img, force) ; bande_verticale ; plein()
  volume(rendu) : photographie un objet 3D de cuisine.py (fond transparent) pour l'animer ensuite comme un papier découpé
Modèle d'emploi : series/assiette/ep02/film.py. Un nouvel objet qui resservira s'ajoute ici."""
import functools
import math

import cv2
import numpy as np

from . import cuisine as C
from . import marmiton as MM
from . import noyau as N
from . import typo as Y
from .base import *  # noqa: F401,F403
from .marmiton import SEC, alpha, piece, sur
from .montage import Plan
from .plans_cuisine import Cam3D, profondeurs  # noqa: F401


def ardoise(w=640, h=290, m=80):
    """Ardoise de bistrot : cadre de bois, fond noir craie ; les titres de la cuisine s'écrivent dessus."""
    L, H_ = w + 2 * m, h + 2 * m
    t = piece(L, H_, lambda d: d.ligne([(m, m), (w + m, m), (w + m, h + m), (m, h + m)], True).plein(), "C88A4E", "7A4A24", bord=("FFE8B8", .9, 4), ombre=(0, 14, 20, .55), relief=.34)
    t = sur(t, piece(L, H_, lambda d: d.ligne([(m + 24, m + 24), (w + m - 24, m + 24), (w + m - 24, h + m - 24), (m + 24, h + m - 24)], True).plein(), "34423E", "1C2826", bord=None, ombre=None, relief=.12))
    r = np.random.default_rng(3)
    c = alpha(L, H_, lambda d: [d.courbe([(r.uniform(m + 40, w + m - 40), r.uniform(m + 40, h + m - 40)) for _ in range(3)]).trait(r.uniform(14, 40)) for _ in range(7)])
    t = sur(t, decoupe(flou(c, 9), "FFFFFF", **{**SEC, "opaque": .07}))
    return sur(t, piece(L, H_, lambda d: [d.rond(x, m + 12, 5).plein() for x in (m + 50, w + m - 50)], "FFF2C8", "B8863A", ombre=(0, 2, 3, .5)))


@functools.lru_cache(maxsize=1)
def _ardoise():
    return ardoise()


@functools.lru_cache(maxsize=3)
def cuisine(nuance="matin"):
    return MM.CuisineVivante(nuance)


@functools.lru_cache(maxsize=1)
def plan_bois():
    return MM.PlanBois()


@functools.lru_cache(maxsize=1)
def marmiton():
    return MM.Marmiton()


@functools.lru_cache(maxsize=1)
def grand_marmiton():
    return MM.Marmiton(1.9)


@functools.lru_cache(maxsize=3)
def cuisine_floue(nuance="matin", x=230, y=60, z=1.5, s=9):
    img = fond([(0, "2E8A7C"), (.7, "256E66"), (1, "123A3A")])
    cuisine(nuance).poser(img, Camera(x=x, y=y, z=z), 2.0)
    bas = fond([(0, "2E8A7C"), (.72, "2A7A70"), (1, "0E3434")])
    m = np.clip((np.arange(H, dtype=np.float32) - 1480) / 260, 0, 1)[:, None, None]
    return cv2.GaussianBlur(img * (1 - m) + bas * m, (0, 0), s)


class PlanCuisine(Plan):
    """Base des plans dans la cuisine : décor vivant, plan de travail, marmiton, ardoise où s'écrit le titre."""
    etalon = "neutre"
    nuance, ecrit = "matin", ()                                                                     # ecrit : (début, fin, [lignes], taille)
    ARD = (404, 372)

    def preparer(self):
        self.cu, self.pb, self.ma = cuisine(self.nuance), plan_bois(), marmiton()
        self.ar = _ardoise()
        self.E = []
        for a, b, L, T_ in self.ecrit:
            lignes = [Y._morceaux(x) for x in L]
            while T_ > 44 and max(Y.Carton._larg(x, T_) for x in lignes) > 560:
                T_ -= 2
            self.E.append((self.v(a) if isinstance(a, str) else float(a), self.t1 + 9 if b is None else self.v(b), lignes, T_))
        self.monter()

    def monter(self):
        pass

    def poser_ardoise(self, img, cam, t):
        x, y, k = cam.point(self.ARD[0], self.ARD[1] - 190, 3.4)
        r = .012 * math.sin(1.1 * t)
        d = Dessin(W // 2, H // 2)
        for s in (-1, 1):
            d.ligne([(x / 2, (y - 60 * k) / 2), ((x + s * 250 * k) / 2, (y + 42 * k) / 2)]).trait(2.2)
        N.voile(img, d.alpha(), col("6A4A34"), .95)
        poser_libre(img, self.ar, x, y, k, r, 1, ay=92 / 450)
        self._ar = (x, y, k, r)
        self.craie(img, t)

    def textes(self, img, t):
        """Écrits sur l'ardoise, donc dans l'image (ils suivent la caméra et les transitions) ; ici, seulement pour l'audit des zones."""
        if Y.A_SEC[0]:
            self.craie(img, t)

    def craie(self, img, t):
        x, y, k, r = getattr(self, "_ar", (self.ARD[0], self.ARD[1] - 190, 1.0, 0.0))
        for a, b, L, T_ in self.E:
            if not a - .05 <= t <= b:
                continue
            s = 1 - pas(b - .22, b, t)
            n = len(L)
            yy = y + (148 - (n - 1) * T_ * .54 + T_ * .34) * k                                       # centré dans le cadre
            i = 0
            for l in L:
                lg = Y.Carton._larg(l, T_)
                xx = x - lg / 2 * k
                for j, (mot, acc, colle) in enumerate(l):
                    w = sortie((t - a - .07 * i + .02) / .30) if a > .05 else 1
                    xx += T_ * (.03 if colle else .24) * k if j else 0
                    nom = "titre_it" if acc else "titre"
                    lm = Y.largeur(mot, nom, T_)
                    Y.ecrire(img, mot, xx + (k - 1) * lm / 2, yy, nom, T_, "FFE08A" if acc else "FFF8EA", min(w * 1.3, 1) * s, 0, .35, ech=k)
                    xx += lm * k
                    i += 1
                yy += T_ * 1.08 * k


def planche(w=780, h=250):
    """Planche à découper, vue de trois quarts : dessus et chant."""
    t = piece(w + 60, h + 90, lambda d: d.courbe([(74, 34), (w - 14, 34), (w + 26, 180), (w + 18, 214), (42, 214), (34, 180)], True, .18).plein(), "F4CE94", "C88E54", bord=("FFF6DC", .9, 4), ombre=(0, 12, 16, .5), relief=.16)
    t = C.grain_matiere(t, .14, .008, 7)
    return sur(t, piece(w + 60, h + 90, lambda d: d.courbe([(34, 184), (w + 26, 184), (w + 20, 236), (40, 236)], True, .15).plein(), "D89A5E", "8A5430", bord=("FFE8B8", .8, 3), ombre=(0, 9, 12, .55)))


def _nature_morte():
    """Premier plan de la cuisine : tomates, basilic, tête d'ail (textures)."""
    T_ = []
    w = 260
    t = piece(w, w, lambda d: d.courbe([(36, 130), (54, 74), (110, 56), (130, 66), (152, 56), (206, 74), (224, 130), (200, 192), (130, 214), (60, 192)], True, .9).plein(), "F4603E", "A01E1E", bord=("FFD8C0", .8, 4), ombre=(0, 10, 14, .5), relief=.34, lum=[(96, 100, 34, "FFFFFF", .5)])
    T_.append(sur(t, piece(w, w, lambda d: [d.courbe([(130, 66), (130 + 50 * math.cos(a), 62 + 20 * math.sin(a) - 6), (130 + 30 * math.cos(a + .4), 66 + 14 * math.sin(a + .4))], True, .5).plein() for a in np.linspace(-.3, TAU - .3, 6)[:-1]], "7AC05A", "2E6A34", bord=("E8FFD0", .7, 3))))
    w, h = 420, 520
    t = piece(w, h, lambda d: d.ligne([(110, 300), (310, 300), (286, 500), (134, 500)], True).plein(), "E07A4A", "8A3A1E", bord=("FFD8B8", .8, 4), ombre=(0, 12, 16, .5), relief=.3)
    t = sur(t, piece(w, h, lambda d: d.ligne([(96, 276), (324, 276), (318, 326), (102, 326)], True).plein(), "F09A64", "A84E2A", bord=("FFE8D0", .9, 4), ombre=(0, 8, 10, .5)))
    r = np.random.default_rng(6)
    f = None
    for k in range(26):
        a, q = r.uniform(-2.9, -.25), r.uniform(.25, 1)
        x, y = 210 + 160 * q * math.cos(a), 276 + 220 * q * math.sin(a)
        b = a + r.uniform(-.8, .8)
        g = piece(w, h, lambda d: d.courbe([(x, y), (x + 30 * math.cos(b - .7), y + 30 * math.sin(b - .7)), (x + 62 * math.cos(b), y + 62 * math.sin(b)), (x + 30 * math.cos(b + .7), y + 30 * math.sin(b + .7))], True, .9).plein(),
                  *(("8AD06A", "3A8A44") if k % 2 else ("6ABA5A", "2A7038")), bord=("F0FFD8", .7, 3), ombre=(0, 5, 7, .4), relief=.34)
        f = g if f is None else sur(f, g)
    T_.append(sur(f, t))
    return T_


@functools.lru_cache(maxsize=1)
def nature_morte():
    a = _nature_morte()
    return a, [floutex(x, 5) for x in a]


def volume(rendu, w=900, h=1000):
    """Objet en volume rendu sur noir puis sur blanc -> texture avec sa transparence."""
    a, b = np.zeros((H, W, 3), np.float32), np.ones((H, W, 3), np.float32)
    rendu(a)
    rendu(b)
    al = np.clip(1 - (b - a).mean(-1), 0, 1)
    x0, y0 = (W - w) // 2, 960 - h // 2
    A = al[y0:y0 + h, x0:x0 + w]
    rgb = a[y0:y0 + h, x0:x0 + w] / np.maximum(A, 1e-3)[..., None]
    return vers8(np.clip(rgb, 0, 1).astype(np.float32), A.astype(np.float32))


@functools.lru_cache(maxsize=1)
def goutte():
    d = Dessin(64, 84)
    d.courbe([(32, 8), (48, 42), (45, 64), (32, 74), (19, 64), (16, 42)], True, .8).plein()
    t = decoupe(d.alpha(), "E8FBFF", "4EB2EA", bord=("FFFFFF", 1, 4), ombre=(0, 4, 5, .3), relief=.4)
    return sur(t, piece(64, 84, lambda q: q.courbe([(25, 44), (24, 56), (29, 64)]).trait(4), "FFFFFF", **SEC))


def fontaine(img, x0, y0, s, t, f, larg=640, haut=230, chute=980, ep=34, graine=0):
    """Larmes de dessin animé : un jet de papier bleu part de l'œil (x0, y0) du côté s, monte en arc et retombe ; f : force 0..1."""
    if f <= .01:
        return
    n = 26
    L = min(f * 1.25, 1)
    P = []
    for i in range(n):
        q = L * i / (n - 1)
        P.append((x0 + s * larg * q * (1 - .18 * q) * (.55 + .45 * f), y0 - haut * 4 * q * (1 - q) * f + chute * max(q - .30, 0) ** 1.6 * f + 7 * math.sin(9 * q - 15 * t + graine)))
    G, D_ = [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) + 1e-6
        q = i / (n - 1)
        e = ep * f * (.35 + 1.15 * q ** .8) * (1 + .22 * math.sin(13 * q - 21 * t + graine)) * (1 - .75 * max(q - .86, 0) / .14)
        G.append((x - dy / l * e, y + dx / l * e))
        D_.append((x + dy / l * e * .8, y - dx / l * e * .8))
    d = Dessin(W // 2 + 16, H // 2 + 16)
    d.c.translate(8, 8)
    d.courbe([(x / 2, y / 2) for x, y in G + D_[::-1]], True, .9).plein()
    N.poser(img, decoupe(d.alpha() * .94, "DDF7FF", "3FA6E6", bord=("FFFFFF", 1, 3), ombre=(0, 6, 8, .32), relief=.34, grain=.03, y0=int(y0 / 2) - 60, y1=int(y0 / 2) + 340), [[2, 0, -16], [0, 2, -16]], 1)
    for k in (.30, -.25):                                                                            # reflets qui filent
        d = Dessin(W // 2, H // 2)
        for j in range(4):
            a = (j / 4 + 1.3 * t + .1 * (k > 0)) % 1
            I = [int(min(a + .05 * m, .97) * (n - 1)) for m in range(4)]
            Q = [((G[i][0] * (.5 + k) + D_[i][0] * (.5 - k)) / 2, (G[i][1] * (.5 + k) + D_[i][1] * (.5 - k)) / 2) for i in I]
            if len(set(I)) > 2:
                d.courbe(Q).trait(2.6)
        N.voile(img, d.alpha(), (1, 1, 1), .85 * f)
    r = np.random.default_rng(graine + 3)
    for j in range(22):                                                                              # gouttes qui s'échappent
        p, v, h = r.uniform(0, 1), r.uniform(.7, 1.3), r.uniform(-1, 1)
        q = (p + .95 * t * v) % 1
        if q > L * 1.1:
            continue
        X = x0 + s * larg * q * (1.02 + .18 * h) * (.55 + .45 * f)
        Y_ = y0 - haut * 4 * q * (1 - q) * f * (1.25 + .35 * h) + chute * max(q - .30, 0) ** 1.6 * f
        vy = -haut * 4 * (1 - 2 * q) + chute * 1.6 * max(q - .30, 0) ** .6
        poser_libre(img, goutte(), X, Y_, (.45 + .5 * ((j * .37) % 1)) * (.5 + .5 * min(q * 6, 1)), math.atan2(vy, s * larg) + math.pi / 2, f * (1 - pas(.9, 1.1, q)))


def mot(img, t, a, b, txt, x, y, taille=92, c="FFF8EA", align=0, nom="titre_it", voile="140A24", force=.42):
    """Un mot posé au moment où la voix le dit, puis effacé. a, b : secondes."""
    op = pas(a - .04, a + .16, t) * (1 - pas(b - .22, b, t))
    if op <= .01:
        return
    L = Y.largeur(txt, nom, taille)
    cx = x if align == 0 else x + L / 2 if align < 0 else x - L / 2
    if not Y.A_SEC[0]:
        N.voile(img, _tache_mot(int(L / 40) * 40 + 40, int(taille), int(cx / 20) * 20, int(y / 20) * 20), col(voile), force * op)
    Y.ecrire(img, txt, cx, y + 16 * (1 - sortie((t - a + .04) / .35)), nom, taille, c, op, 0, .8, align=0)


@functools.lru_cache(maxsize=24)
def _tache_mot(L, T_, cx, cy):
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8 + 4
    q = (np.maximum(np.abs(x - cx) - L * .40, 0) / (L * .16 + 60)) ** 2 + ((y - cy + T_ * .34) / (T_ * 1.05)) ** 2
    return np.exp(-q * 1.1).astype(np.float32)


def schema(img, t, a, b):
    """Mention discrète : cellules et molécules sont des schémas."""
    op = pas(a, a + .3, t) * (1 - pas(b - .3, b, t)) * .80
    if op > .01:
        Y.ecrire(img, "schéma simplifié", 130, 1244, "moyen", 32, "FFF8EA", op, 0, .9)


class Enzyme:
    """Une enzyme (schéma) à qui le film a dessiné des yeux. Sa poche est à droite ; oeil : 0 endormie, 1 grand ouverte ; bouche « dort », « o », « rire », « mord »."""

    def __init__(self, R=170, c0="B07AF0", c1="4E2A9A", graine=3):
        self.R = R
        self.t = C.enzyme(R, c0, c1, graine, 0.0)
        e = int(R * .60)
        c, r = e / 2, R * .200
        self.bl = piece(e, e, lambda d: d.rond(c, c, r).plein(), "FFFFFF", "D8DEF2", bord=("FFFFFF", 1, 2), ombre=(0, 4, 5, .42), relief=.2)
        self.pu = sur(piece(e, e, lambda d: d.rond(c, c, r * .56).plein(), "1C1028", **SEC), piece(e, e, lambda d: (d.rond(c + r * .18, c - r * .20, r * .17).plein(), d.rond(c - r * .2, c + r * .22, r * .08).plein()), "FFFFFF", **SEC))
        y, x = np.mgrid[0:e, 0:e].astype(np.float32)
        ro = alpha(e, e, lambda d: d.rond(c, c, r * 1.07).plein())
        self.pau = []
        for k in range(9):
            f = 1 - k / 8
            y0 = c - r * 1.1 + 2.25 * r * f + .22 * r * (1 - ((x - c) / r) ** 2) * (f - .35)
            m = ro * np.clip(y0 - y + .5, 0, 1)
            p = decoupe(m, melange(c0, "FFFFFF", .10), melange(c0, c1, .45), ombre=(0, 3, 4, .4), bord=("FFFFFF", .5, 2), relief=.15)
            b = alpha(e, e, lambda d: d.courbe([(c + q * r, c - r * 1.1 + 2.25 * r * f + .22 * r * (1 - q * q) * (f - .35)) for q in np.linspace(-.96 * math.sqrt(max(1 - (2.05 * f - 1) ** 2, .02)), .96 * math.sqrt(max(1 - (2.05 * f - 1) ** 2, .02)), 7)]).trait(R * .026)) * ro
            self.pau.append(sur(p, decoupe(b, melange(c1, "000000", .45), **SEC)) if k < 8 else p)
        w = int(R * .7)
        q = w / 2
        fon = melange(c1, "100418", .55)
        self.bo = {"dort": piece(w, w, lambda d: d.courbe([(q - R * .09, q), (q, q + R * .05), (q + R * .09, q)]).trait(R * .030), fon, **SEC),
                   "o": piece(w, w, lambda d: d.rond(q, q, R * .075, R * .10).plein(), fon, **SEC),
                   "rire": sur(piece(w, w, lambda d: d.courbe([(q - R * .17, q - R * .04), (q, q - R * .02), (q + R * .17, q - R * .04), (q + R * .09, q + R * .12), (q, q + R * .15), (q - R * .09, q + R * .12)], True, .7).plein(), fon, **SEC),
                               piece(w, w, lambda d: d.rond(q, q + R * .10, R * .07, R * .035).plein(), "F07A8A", **SEC)),
                   "mord": piece(w, w, lambda d: d.ligne([(q - R * .10, q), (q + R * .10, q)]).trait(R * .034), fon, **SEC)}

    def poser(self, img, x, y, t, ech=1.0, rot=0.0, oeil=1.0, regard=(0, 0), bouche="o", ph=0.0, teinte=(1, 1, 1), op=1.0, clin=True):
        s = ech * (1 + .022 * math.sin(2.1 * t + ph))
        poser_libre(img, self.t, x, y, s, rot + .05 * math.sin(.9 * t + ph), op, teinte=teinte)
        if clin and oeil > .5:
            oeil *= 1 - math.exp(-(((t + ph * .7) % 2.7 - 1.3) / .05) ** 2)
        R, c, n = self.R * s, math.cos(rot * .35), math.sin(rot * .35)
        P = lambda a, b: (x + (a * c - b * n) * R, y + (a * n + b * c) * R)
        for q in (-1, 1):
            X, Y_ = P(-.13 + .25 * q, -.20)
            poser_libre(img, self.bl, X, Y_, s, 0, op, teinte=teinte)
            poser_libre(img, self.pu, X + regard[0] * .075 * R, Y_ + regard[1] * .075 * R, s, 0, op, teinte=teinte)
            poser_libre(img, self.pau[int(round(min(max(oeil, 0), 1) * 8))], X, Y_, s, 0, op, teinte=teinte)
        if bouche:
            X, Y_ = P(-.13, .16)
            poser_libre(img, self.bo[bouche], X, Y_, s, rot * .35, op, teinte=teinte)


def membrane(img, P, t, op=.55, c0="A070F0", c1="4A2496", trait="F0DCFF", ep=5):
    """Petit sac translucide : contour fermé P (écran), rempli de papier calque violet."""
    d = Dessin(W // 2 + 16, H // 2 + 16)
    d.c.translate(8, 8)
    Q = [(x / 2, y / 2) for x, y in P]
    d.courbe(Q, True, .9).plein()
    m = d.alpha()
    N.poser(img, decoupe(m * op, c0, c1, ombre=(0, 6, 9, .5), bord=("FFFFFF", .5, 3), relief=.3, lum=[(Q[len(Q) * 5 // 8][0], Q[len(Q) * 5 // 8][1], 90, "E0C0FF", .45)]), [[2, 0, -16], [0, 2, -16]], 1)
    d = Dessin(W // 2 + 16, H // 2 + 16)
    d.c.translate(8, 8)
    d.courbe(Q, True, .9).trait(ep)
    N.poser(img, decoupe(d.alpha(), trait, "B890E8", ombre=(0, 2, 3, .4), relief=.35), [[2, 0, -16], [0, 2, -16]], 1)


@functools.lru_cache(maxsize=1)
def lettre_z():
    return piece(90, 90, lambda d: d.ligne([(22, 22), (66, 22), (26, 66), (70, 66)]).trait(12), "F4E8FF", "B890E8", ombre=(0, 4, 5, .4))


@functools.lru_cache(maxsize=1)
def _aile_():
    t = piece(150, 170, lambda d: d.courbe([(18, 92), (34, 40), (84, 10), (130, 30), (132, 78), (96, 98), (116, 128), (96, 156), (52, 148), (22, 116)], True, .85).plein(), "FFC24A", "E8702A", bord=("FFF6D8", .9, 4), ombre=(0, 8, 10, .35), relief=.35)
    t = sur(t, piece(150, 170, lambda d: [d.rond(x, y, r).plein() for x, y, r in ((106, 42, 11), (112, 70, 8), (92, 134, 9), (70, 52, 7))], "FFF2C8", **SEC))
    return sur(t, piece(150, 170, lambda d: [d.courbe([(20, 96), (60, 60), (118, 30)]).trait(4), d.courbe([(20, 98), (60, 112), (98, 146)]).trait(4)], "8A3A1A", **{**SEC, "opaque": .6}))


@functools.lru_cache(maxsize=1)
def _corps_():
    t = piece(60, 150, lambda d: d.courbe([(30, 30), (38, 52), (36, 110), (30, 134), (24, 110), (22, 52)], True, .9).plein(), "6A3E28", "2E1810", bord=("FFD8B0", .6, 3), ombre=(0, 5, 6, .35))
    return sur(t, piece(60, 150, lambda d: [d.courbe([(30, 34), (30 + s * 8, 18), (30 + s * 18, 8)]).trait(3) for s in (-1, 1)], "3A2014", **SEC))


def papillon(img, x, y, t, ech=1.0, rot=0.0):
    """Papillon de papier : les ailes battent en se repliant."""
    b = .22 + .78 * abs(math.cos(17 * t))
    c, s = math.cos(rot), math.sin(rot)
    for q in (-1, 1):
        poser_libre(img, _aile_(), x + q * 3 * ech * c, y + q * 3 * ech * s, ech, rot, 1, sx=q * b, ax=.12, ay=.56)
    poser_libre(img, _corps_(), x, y, ech, rot, 1)


@functools.lru_cache(maxsize=1)
def plein():
    return np.ones((H // 8, W // 8), np.float32)


def _loupe(R=250):
    """Loupe de laiton : cercle, manche. Le centre du verre est l'ancre."""
    w, h = 2 * R + 120, 2 * R + 560
    c = w / 2

    def cercle(d):
        d.c.set_fill_rule(1)
        d.c.arc(c, c, R + 34, 0, TAU)
        d.c.new_sub_path()
        d.c.arc(c, c, R, 0, TAU)
        d.plein()
    t = piece(w, h, lambda d: (d.ligne([(c - 20, c + R + 26), (c + 20, c + R + 26), (c + 20, c + R + 110), (c - 20, c + R + 110)], True).plein()), "E8C070", "9A6A2A", bord=("FFF2C8", .9, 3))
    t = sur(t, piece(w, h, lambda d: d.courbe([(c - 32, c + R + 100), (c + 32, c + R + 100), (c + 44, c + R + 280), (c + 34, h - 30), (c - 34, h - 30), (c - 44, c + R + 280)], True, .4).plein(), "8A4E2C", "3E1E10", bord=("FFC890", .7, 4), ombre=(0, 10, 14, .5), relief=.34))
    t = sur(t, piece(w, h, cercle, "F8D888", "A8742C", bord=("FFF8DC", 1, 5), ombre=(0, 10, 16, .55), relief=.4))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot(x - c, y - c) / R
    e = np.exp(-(((x - c + .40 * R) * .80 + (y - c + .46 * R) * .60) / (.13 * R)) ** 2 - ((-(x - c + .40 * R) * .60 + (y - c + .46 * R) * .80) / (.30 * R)) ** 2) * .45 + np.clip(r - .72, 0, 1) * .5 * (r < 1)
    g = vers8(np.ones((h, w, 3), np.float32) * col("F0FBFF"), np.clip(e * (r < 1), 0, 1).astype(np.float32))
    return sur(t, g), (.5, c / h)


@functools.lru_cache(maxsize=1)
def loupe():
    return _loupe()


def coins_sombres(img, f=.30):
    """Coins assombris."""
    img *= 1 - f * _coins_()[..., None]


@functools.lru_cache(maxsize=1)
def _coins_():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.clip(np.hypot((x - W / 2) / (W * .78), (y - H * .46) / (H * .62)) - .55, 0, 1) ** 1.5


def superellipse(cx, cy, a, b, e=.40, n=44, ph=0.0, k=.02):
    A = np.linspace(0, TAU, n, endpoint=False)
    c, s = np.cos(A), np.sin(A)
    q = 1 + k * np.sin(3 * A + ph) + k * .8 * np.sin(5 * A + 2 * ph)
    return list(zip(cx + np.sign(c) * np.abs(c) ** e * a * q, cy + np.sign(s) * np.abs(s) ** e * b * q))


@functools.lru_cache(maxsize=4)
def bande_verticale(x, l):
    X = np.arange(W // 8, dtype=np.float32) * 8 + 4
    return np.repeat(np.exp(-((X - x) / l) ** 4)[None], H // 8, 0).astype(np.float32)


def _etoile_choc(n=14, r0=.52, graine=1, c0="FFF6C8", c1="FFC23A"):
    """Étoile de choc en papier, comme dans une bande dessinée."""
    r = np.random.default_rng(graine)

    def f(e):
        return lambda d: d.ligne([(300 + 280 * e * (1 if k % 2 == 0 else r0) * q * math.cos(TAU * k / (2 * n)), 300 + 280 * e * (1 if k % 2 == 0 else r0) * q * math.sin(TAU * k / (2 * n))) for k, q in enumerate(Q_)], True).plein()
    Q_ = r.uniform(.80, 1.0, 2 * n)
    t = piece(600, 600, f(1), c1, melange(c1, "C8401A", .45), bord=("FFFFFF", .9, 5), ombre=(0, 12, 18, .5))
    return sur(t, piece(600, 600, f(.74), c0, melange(c0, c1, .4), ombre=(0, 6, 9, .35)))


@functools.lru_cache(maxsize=1)
def etoile_choc():
    return _etoile_choc()


class Manometre:
    """Manomètre de laiton : cadran crème, zone rouge, aiguille ; aucune valeur (image, pas une mesure)."""

    def __init__(self, R=170):
        self.R = R
        w = 2 * R + 170
        c = w / 2
        t = piece(w, w, lambda d: d.rond(c, c, R + 22).plein(), "F4CC78", "96642A", bord=("FFF4CC", 1, 5), ombre=(0, 14, 20, .55), relief=.4)
        t = sur(t, piece(w, w, lambda d: d.rond(c, c, R).plein(), "FFFBEC", "E4D8B8", ombre=(0, 5, 8, .3), relief=.15))
        for a0, a1, q in ((2.45, 3.9, "7ACB6A"), (3.9, 5.2, "F4C04A"), (5.2, 6.98, "E8503E")):
            t = sur(t, piece(w, w, lambda d: (d.c.new_sub_path(), d.c.arc(c, c, R * .78, a0, a1), d.trait(R * .17)), q, melange(q, "000000", .25), ombre=(0, 2, 3, .3), relief=.3))
        t = sur(t, piece(w, w, lambda d: [d.ligne([(c + R * .60 * math.cos(a), c + R * .60 * math.sin(a)), (c + R * (.70 if k % 2 else .67) * math.cos(a), c + R * .70 * math.sin(a))]).trait(5) for k, a in enumerate(np.linspace(2.45, 6.98, 15))], "4A3A2A", **SEC))
        self.cad = t
        self.aig = piece(w, 60, lambda d: d.ligne([(c - R * .22, 24), (c + R * .70, 30), (c - R * .22, 36)], True).plein(), "3A2A24", "120C0A", ombre=(0, 5, 6, .5), bord=("FFD8B0", .5, 2))
        self.cap = piece(80, 80, lambda d: d.rond(40, 40, 20).plein(), "F4CC78", "96642A", bord=("FFF4CC", 1, 3), ombre=(0, 3, 4, .5), relief=.4)
        fe = Dessin(w, w)
        r = np.random.default_rng(5)
        for k in range(9):
            a = TAU * k / 9 + r.uniform(-.2, .2)
            P = [(c + 20, c - 30)]
            for j in range(4):
                P.append((P[-1][0] + R * .25 * math.cos(a + r.uniform(-.35, .35)), P[-1][1] + R * .25 * math.sin(a + r.uniform(-.35, .35))))
            fe.ligne(P).trait(4)
        self.fe = decoupe(fe.alpha() * alpha(w, w, lambda d: d.rond(c, c, R).plein()), "FFFFFF", "B8D0E0", ombre=(0, 2, 2, .6), relief=.2)

    def poser(self, img, x, y, p, t, ech=1.0, casse=0.0, op=1.0):
        """p : 0 (vert) à 1 (à fond dans le rouge)."""
        a = mix(2.55, 6.85, sat(p)) + .035 * p * math.sin(47 * t) + .02 * math.sin(31 * t)
        poser_libre(img, self.cad, x, y, ech, 0, op)
        halo(img, x, y, 1.1 * self.R * ech, "FF5A4A", .34 * pas(.62, 1, p) * (.7 + .3 * math.sin(16 * t)) * op)
        poser_libre(img, self.aig, x, y, ech, a, op)
        poser_libre(img, self.cap, x, y, ech, 0, op)
        if casse > .01:
            poser_libre(img, self.fe, x, y, ech, 0, casse * op)


@functools.lru_cache(maxsize=1)
def perle():
    """Gouttelette de jus d'oignon : perle translucide, bord clair, gros reflet."""
    b = C.bulle(36, "E6FFF0", .46)
    w = b.shape[0]
    c = w / 2
    b = sur(b, piece(w, w, lambda d: d.courbe([(c - 22, c + 8), (c - 8, c + 23), (c + 12, c + 22), (c + 25, c + 6)]).trait(5), "8ED8D0", **{**SEC, "opaque": .8}))
    return sur(b, piece(w, w, lambda d: (d.rond(c - 11, c - 13, 9, 7).plein(), d.rond(c + 14, c + 12, 4).plein()), "FFFFFF", **SEC))


def gerbe(img, x, y, w, n=26, graine=1, vit=1400, etal=.55, g=1500, ech=1.0, vie=1.5):
    """Gouttelettes de papier lancées d'un point, en gerbe : elles montent, ralentissent, retombent."""
    if w <= 0:
        return
    r = np.random.default_rng(graine)
    for i in range(n):
        a, v, t0, e = -math.pi / 2 + float(np.clip(r.normal(0, etal), -1.3, 1.3)), vit * r.uniform(.45, 1.0), r.uniform(0, .5), r.uniform(.28, .80) * ech
        s = w - t0
        if not 0 < s < vie:
            continue
        k = (1 - math.exp(-1.1 * s)) / 1.1
        vx, vy = v * math.cos(a) * math.exp(-1.1 * s), v * math.sin(a) * math.exp(-1.1 * s) + g * s
        poser_libre(img, perle(), x + v * math.cos(a) * k, y + v * math.sin(a) * k + .5 * g * s * s, e * min(s * 9, 1), math.atan2(vy, vx), 1 - pas(vie - .35, vie, s), sx=1.0 + min(math.hypot(vx, vy) / 2000, .8))


def voiture(L=560, c0="F4583E", c1="A01E22"):
    """Petite berline de papier, vue de profil, roues à part (pas une marque)."""
    w, h = L + 60, int(L * .48)
    X, Y_ = lambda u: 30 + u * L, lambda v: h - 30 - v * L
    t = piece(w, h, lambda d: d.courbe([(X(.0), Y_(.08)), (X(.01), Y_(.19)), (X(.16), Y_(.23)), (X(.30), Y_(.36)), (X(.62), Y_(.36)), (X(.76), Y_(.24)), (X(.97), Y_(.20)), (X(1.0), Y_(.08))], True, .55).plein(), c0, c1, bord=("FFD8C8", .9, 4), ombre=(0, 9, 12, .5), relief=.32)
    t = sur(t, piece(w, h, lambda d: (d.ligne([(X(.20), Y_(.235)), (X(.315), Y_(.335)), (X(.45), Y_(.335)), (X(.45), Y_(.235))], True).plein(), d.ligne([(X(.475), Y_(.235)), (X(.475), Y_(.335)), (X(.60), Y_(.335)), (X(.71), Y_(.235))], True).plein()), "CDEBFA", "6AA4C4", bord=("FFFFFF", .8, 3), ombre=(0, 3, 4, .3)))
    t = sur(t, piece(w, h, lambda d: d.ligne([(X(.02), Y_(.13)), (X(.99), Y_(.13))]).trait(5), "FFC8B0", **{**SEC, "opaque": .6}))
    t = sur(t, piece(w, h, lambda d: (d.rond(X(.975), Y_(.155), 12, 16).plein()), "FFF6C0", "F0C04A", ombre=(0, 2, 3, .4)))
    t = sur(t, piece(w, h, lambda d: (d.rond(X(.02), Y_(.155), 9, 14).plein()), "FF8A7A", "A01E22", ombre=(0, 2, 3, .4)))
    t = sur(t, piece(w, h, lambda d: [d.rond(X(u), Y_(.06), L * .088).plein() for u in (.20, .80)], "2A1418", "140A0C", bord=None, ombre=None))
    R = int(L * .078)
    r = piece(2 * R + 20, 2 * R + 20, lambda d: d.rond(R + 10, R + 10, R).plein(), "3A3A44", "18181E", bord=("9A9AA8", .7, 3), ombre=(0, 4, 5, .5))
    r = sur(r, piece(2 * R + 20, 2 * R + 20, lambda d: d.rond(R + 10, R + 10, R * .58).plein(), "E8EEF4", "98A4B0", ombre=(0, 2, 3, .4)))
    r = sur(r, piece(2 * R + 20, 2 * R + 20, lambda d: [d.ligne([(R + 10, R + 10), (R + 10 + R * .5 * math.cos(a), R + 10 + R * .5 * math.sin(a))]).trait(6) for a in np.linspace(0, TAU, 6)[:-1]], "5A6470", **SEC))
    return t, r, [((X(u) - w / 2), (Y_(.06) - h / 2)) for u in (.20, .80)]


def engrenage(R, n, c0, c1, trous=5):
    """Roue dentée de papier, ajourée."""
    w = int(2 * R + 60)
    c = w / 2

    def f(d):
        d.c.set_fill_rule(1)
        P = []
        for k in range(n):
            for q, r in ((-.30, .88), (-.17, 1.0), (.17, 1.0), (.30, .88)):
                a = TAU * (k + q) / n
                P.append((c + R * r * math.cos(a), c + R * r * math.sin(a)))
        d.ligne(P, True)
        for k in range(trous):
            a = TAU * k / trous
            d.c.new_sub_path()
            d.c.arc(c + R * .52 * math.cos(a), c + R * .52 * math.sin(a), R * .17, 0, TAU)
        d.plein()
    t = piece(w, w, f, c0, c1, bord=("FFFFFF", .6, 4), ombre=(0, 12, 18, .5), relief=.34)
    return sur(t, piece(w, w, lambda d: d.rond(c, c, R * .20).plein(), melange(c0, "FFFFFF", .25), c0, bord=("FFFFFF", .7, 3), ombre=(0, 5, 7, .5), relief=.4))


class Tapis:
    """Tapis roulant de l'atelier : bande crantée, rouleaux, pieds."""

    def __init__(self, c0="7A5AB8", c1="3A2468", bande_c=("F0DCFF", "A888D8")):
        w = 1400
        self.b = piece(w, 90, lambda d: d.courbe([(40, 14), (w - 40, 14), (w - 14, 45), (w - 40, 76), (40, 76), (14, 45)], True, .6).plein(), *bande_c, bord=("FFFFFF", .8, 4), ombre=(0, 12, 16, .55), relief=.3)
        self.r = piece(100, 100, lambda d: (d.rond(50, 50, 38).plein()), c0, c1, bord=("FFFFFF", .7, 3), ombre=(0, 5, 7, .5), relief=.4)
        self.r = sur(self.r, piece(100, 100, lambda d: [d.ligne([(50, 50), (50 + 30 * math.cos(a), 50 + 30 * math.sin(a))]).trait(6) for a in np.linspace(0, TAU, 5)[:-1]], melange(c0, "FFFFFF", .5), **SEC))
        self.c = piece(60, 34, lambda d: d.ligne([(12, 8), (48, 8), (42, 26), (18, 26)], True).plein(), melange(bande_c[1], "000000", .25), **SEC)
        self.p = piece(150, 640, lambda d: d.ligne([(40, 10), (110, 10), (130, 630), (20, 630)], True).plein(), c0, c1, bord=("FFFFFF", .5, 3), ombre=(0, 10, 14, .5), relief=.25)

    def poser(self, img, y, t, v, teinte=(1, 1, 1)):
        for x in (170, 540, 910):
            poser_libre(img, self.p, x, y + 30, 1.0, 0, 1, teinte=teinte, ay=.02)
        poser_libre(img, self.b, 540, y, 1.0, 0, 1, teinte=teinte)
        for i in range(14):
            poser_libre(img, self.c, (i * 92 + v * t) % 1288 - 104, y - 20, 1.0, 0, .8, teinte=teinte)
        for i in range(9):
            poser_libre(img, self.r, 60 + 120 * i, y + 14, .62, v * t / 30, 1, teinte=teinte)


class Savant(MM.Marmiton):
    """Chercheur ou chercheuse, en blouse : même famille de papier que le marmiton."""
    CHEVEUX = ("3A3442", "16131C")

    def __init__(self, k=1.0, longs=False, cravate=("3A6AB8", "1E3A78")):
        self.longs, self.crav = longs, cravate
        super().__init__(k, ("A8764A", "5A3418"))
        P_, u, chev = self.P_, self.u, self.CHEVEUX
        if longs:                                                                                    # raie au milieu, longues mèches derrière les épaules
            f = [(-148, -230), (-158, -290), (-112, -342), (0, -362), (112, -342), (158, -290), (168, -200), (180, -60), (170, 24), (128, 34), (120, -60), (0, -120), (-120, -60), (-128, 34), (-170, 24), (-180, -60), (-168, -200)]
            g = [(-151, -170), (-156, -284), (-110, -337), (0, -357), (110, -337), (156, -284), (151, -170), (140, -206), (118, -238), (66, -262), (4, -306), (-4, -306), (-66, -262), (-118, -238), (-140, -206)]
            m = [[(0, -350), (s * (40 + 26 * i), -326 + 10 * i), (s * (84 + 20 * i), -280 + 14 * i)] for s in (-1, 1) for i in range(3)]
        else:                                                                                        # cheveux courts, raie sur le côté
            f = [(-148, -214), (-154, -276), (-126, -326), (-54, -356), (34, -362), (114, -336), (154, -276), (148, -214), (0, -200)]
            g = [(-150, -188), (-153, -266), (-126, -321), (-54, -351), (34, -357), (112, -331), (152, -268), (150, -188), (140, -212), (128, -246), (92, -268), (48, -306), (20, -282), (-36, -254), (-96, -240), (-128, -232), (-140, -210)]
            m = [[(44, -348), (x, -318), (1.5 * x - 30, -262 + .1 * abs(x))] for x in (-76, -42, -10)] + [[(50, -348), (x, -316), (x + 20, -272)] for x in (78, 102)]
        self.epis = u(lambda d: d.courbe(P_(f), True, .85).plein(), *chev, bord=("A89AB8", .6, 3), ombre=(0, 5, 7, .4), relief=.2)
        h = u(lambda d: d.courbe(P_(g), True, .75).plein(), *chev, bord=("A89AB8", .45, 2), ombre=(0, 5, 7, .35), relief=.25)
        self.tete = sur(sur(self.tete, h), u(lambda d: [d.courbe(P_(q)).trait(4 * k) for q in m], "8A7E9C", **{**SEC, "opaque": .45}))

    def _lunettes(self):
        u, k, P_ = self.u, self.k, self.P_
        X = lambda d: ([d.courbe(P_([(s * 62 + 50 * math.cos(a), -150 + 50 * math.sin(a)) for a in np.linspace(0, TAU, 20)[:-1]]), True, .9).trait(7 * k) for s in (-1, 1)], d.courbe(P_([(-13, -154), (0, -162), (13, -154)])).trait(7 * k), [d.ligne(P_([(s * 112, -152), (s * 146, -160)])).trait(6 * k) for s in (-1, 1)])
        return u(X, "4A3A4A", "221820", bord=("D8C8D8", .6, 2), ombre=(0, 3, 4, .4), relief=.3)

    def _buste(self):
        u, P_, R_, k = self.u, self.P_, self.R_, self.k
        t = u(lambda d: d.courbe(P_([(-48, -20), (-44, 40), (44, 40), (48, -20)]), True, .4).plein(), melange(self.PEAU[0], self.PEAU[1], .4), self.PEAU[1], bord=None)
        t = sur(t, u(lambda d: d.ligne(P_([(-64, 24), (64, 24), (60, 262), (-60, 262)]), True).plein(), "D8E8F8", "A8C4E0", bord=("FFFFFF", .8, 3)))
        t = sur(t, u(lambda d: d.ligne(P_([(-14, 34), (14, 34), (10, 60), (22, 200), (0, 232), (-22, 200), (-10, 60)]), True).plein(), *self.crav, bord=("FFFFFF", .5, 2), ombre=(0, 4, 5, .4)))
        for s in (-1, 1):
            t = sur(t, u(lambda d: d.courbe(P_([(s * 66, 24), (s * 150, 46), (s * 216, 96), (s * 226, 262), (s * 26, 262), (s * 40, 160)]), True, .5).plein(), "FFFFFF", "CFDAEA", bord=("FFFFFF", .9, 4), ombre=(0, 7, 10, .45), relief=.28))
            t = sur(t, u(lambda d: d.ligne(P_([(s * 60, 20), (s * 104, 34), (s * 96, 84), (s * 42, 158)]), True).plein(), "FFFFFF", "DDE6F2", bord=("FFFFFF", .9, 3), ombre=(0, 5, 7, .45)))
        t = sur(t, u(lambda d: d.ligne(P_([(96, 150), (160, 150), (156, 214), (100, 214)]), True).plein(), "FFFFFF", "DDE6F2", bord=("FFFFFF", .9, 3), ombre=(0, 3, 5, .4)))
        return sur(t, u(lambda d: [d.ligne(P_([(x, 122), (x, 158)])).trait(7 * k) for x in (114, 128)], "E8503E", "9A2022", bord=None, ombre=(0, 2, 3, .4)))


def microscope(h=430):
    """Microscope de laiton et d'émail, vu de trois quarts."""
    w = int(h * .80)
    X, Y_ = lambda u: u * h, lambda v: h - 16 - v * h * .94
    k = dict(bord=("FFFFFF", .8, 4), ombre=(0, 8, 11, .5), relief=.34)
    t = piece(w, h, lambda d: d.courbe([(X(.10), Y_(.0)), (X(.12), Y_(.09)), (X(.40), Y_(.12)), (X(.66), Y_(.09)), (X(.70), Y_(.0))], True, .5).plein(), "3E4A66", "1A2136", **k)
    t = sur(t, piece(w, h, lambda d: d.courbe([(X(.50), Y_(.08)), (X(.66), Y_(.26)), (X(.66), Y_(.48)), (X(.50), Y_(.66)), (X(.42), Y_(.62)), (X(.54), Y_(.46)), (X(.54), Y_(.28)), (X(.40), Y_(.14))], True, .8).plein(), "566489", "28324E", **k))
    t = sur(t, piece(w, h, lambda d: d.ligne([(X(.12), Y_(.30)), (X(.56), Y_(.30)), (X(.56), Y_(.26)), (X(.12), Y_(.26))], True).plein(), "E8C070", "8A5E26", **k))
    t = sur(t, piece(w, h, lambda d: d.ligne([(X(.20), Y_(.32)), (X(.42), Y_(.32)), (X(.42), Y_(.30)), (X(.20), Y_(.30))], True).plein(), "BFF6F0", "4ABCB4", ombre=None, bord=("FFFFFF", 1, 2)))
    t = sur(t, piece(w, h, lambda d: d.ligne([(X(.27), Y_(.44)), (X(.35), Y_(.44)), (X(.335), Y_(.34)), (X(.285), Y_(.34))], True).plein(), "F4D28A", "9A6A2A", **k))
    t = sur(t, piece(w, h, lambda d: d.ligne([(X(.22), Y_(.80)), (X(.40), Y_(.80)), (X(.40), Y_(.43)), (X(.22), Y_(.43))], True).plein(), "F4F8FC", "AEBCCE", **k))
    t = sur(t, piece(w, h, lambda d: d.ligne([(X(.25), Y_(.97)), (X(.37), Y_(.97)), (X(.36), Y_(.79)), (X(.26), Y_(.79))], True).plein(), "3E4A66", "1A2136", **k))
    return sur(t, piece(w, h, lambda d: d.rond(X(.60), Y_(.37), h * .055).plein(), "F4D28A", "8A5E26", **k))


class Vilain:
    """L'irritant démasqué : la bulle vert acide, sourcils froncés et sourire en coin (le film lui prête un visage)."""

    def __init__(self, R=150, c="DCF24A", paupieres=("B8D838", "7A9E1E", "F8FFC8"), sourcils=("4A5A14", "222C08", "E8F8A0"), lueur="E0FF5A", nue=None):
        """c : couleur de la bulle ; nue : texture de la bulle sans visage (avec sa molécule, par exemple)."""
        self.R, self.lueur = R, lueur
        b = C.bulle(R, c, .92)
        self.nue = b if nue is None else nue
        w = b.shape[0]
        c = w / 2
        t = sur(b, piece(w, w, lambda d: [d.rond(c + s * R * .30, c - R * .12, R * .225, R * .245).plein() for s in (-1, 1)], "FFFFFF", "E4F0C8", bord=("FFFFFF", 1, 2), ombre=(0, 4, 5, .4), relief=.2))
        self.t = t
        self.pu = piece(int(R * .5), int(R * .5), lambda d: (d.rond(R * .25, R * .25, R * .115).plein()), "3A1408", **SEC)
        self.pu = sur(self.pu, piece(int(R * .5), int(R * .5), lambda d: d.rond(R * .29, R * .21, R * .035).plein(), "FFFFFF", **SEC))

        def pau(d):
            for s in (-1, 1):
                x0, y0 = c + s * R * .30, c - R * .12
                d.ligne([(x0 - s * R * .30, y0 - R * .02), (x0 + s * R * .30, y0 - R * .24), (x0 + s * R * .30, y0 - R * .42), (x0 - s * R * .30, y0 - R * .36)], True).plein()
        self.pa = piece(w, w, pau, *paupieres[:2], bord=(paupieres[2], .7, 3), ombre=(0, 4, 5, .45), relief=.25)
        self.so = piece(w, w, lambda d: [d.ligne([(c + s * R * .06, c - R * .20), (c + s * R * .56, c - R * .44), (c + s * R * .58, c - R * .36), (c + s * R * .08, c - R * .10)], True).plein() for s in (-1, 1)], *sourcils[:2], bord=(sourcils[2], .5, 2), ombre=(0, 3, 4, .45))
        self.bo = sur(piece(w, w, lambda d: d.courbe([(c - R * .34, c + R * .34), (c, c + R * .40), (c + R * .42, c + R * .22), (c + R * .30, c + R * .50), (c, c + R * .56), (c - R * .22, c + R * .48)], True, .6).plein(), "3A2410", **SEC),
                      piece(w, w, lambda d: d.ligne([(c - R * .22, c + R * .385), (c + R * .30, c + R * .31), (c + R * .25, c + R * .40), (c - R * .16, c + R * .455)], True).plein(), "FFFFFF", **SEC))

    def poser(self, img, x, y, t, ech=1.0, rot=0.0, regard=(0, 0), op=1.0, face=1.0):
        R = self.R * ech
        halo(img, x, y, 1.7 * R, self.lueur, .30 * op)
        poser_libre(img, self.t if face > .5 else self.nue, x, y, ech * (1 + .02 * math.sin(3 * t)), rot, op)
        if face > .5:
            c, s = math.cos(rot), math.sin(rot)
            for q in (-1, 1):
                a, b = (q * .30 + .09 * regard[0]) * R, (-.10 + .09 * regard[1]) * R
                poser_libre(img, self.pu, x + a * c - b * s, y + a * s + b * c, ech, 0, op)
            poser_libre(img, self.pa, x, y, ech, rot, op)
            poser_libre(img, self.so, x, y - 4 * ech * math.sin(7 * t), ech, rot, op)
            poser_libre(img, self.bo, x, y, ech, rot, op)


@functools.lru_cache(maxsize=1)
def oeil_marmiton():
    return C.Oeil(930, 430, ("E29A78", "EBAA84", "F1B78F", "F5C29A", "F8CBA4"), ("A4DC84", "2E7A46", "E0C050"), 2)


@functools.lru_cache(maxsize=1)
def tache_rousseur():
    return piece(60, 50, lambda d: d.courbe([(12, 24), (24, 12), (42, 14), (50, 27), (38, 39), (20, 37)], True, .9).plein(), "D08A58", "B87040", bord=None, ombre=None, relief=.2)


@functools.lru_cache(maxsize=1)
def sourcil():
    t = piece(1000, 300, lambda d: d.courbe([(40, 220), (200, 110), (430, 66), (700, 84), (950, 190), (720, 168), (440, 160), (210, 202)], True, .85).plein(), "7A4A30", "3E2016", bord=("F0C8A0", .6, 4), ombre=(0, 9, 12, .4), relief=.3)
    r = np.random.default_rng(3)
    return sur(t, piece(1000, 300, lambda d: [d.courbe([(x, 190 - 90 * math.sin(math.pi * x / 1000)), (x + 26, 150 - 90 * math.sin(math.pi * x / 1000)), (x + 60, 120 - 80 * math.sin(math.pi * x / 1000))]).trait(4) for x in r.uniform(120, 860, 40)], "A87050", **{**SEC, "opaque": .5}))


def _vague(w=2200, h=900, amp=34, n=7, c0="8AD8F4", c1="1E6AB0", graine=1):
    """Bande d'eau en papier, crête ondulée, écume blanche ; elle boucle sur w."""
    r = np.random.default_rng(graine)
    X = np.linspace(0, w, 12 * n + 1)
    Y_ = 90 + amp * (-np.abs(np.cos(math.pi * n * X / w)) ** .8 * 1.1 + .25 * np.sin(TAU * 2 * X / w + graine))
    P = list(zip(X, Y_))
    t = piece(w, h, lambda d: d.courbe([(-30, h + 30)] + P + [(w + 30, h + 30)], True, .5).plein(), c0, c1, bord=("FFFFFF", 1, 7), ombre=(0, -6, 12, .34), relief=.25)
    t = sur(t, piece(w, h, lambda d: d.courbe([(x, y + 34) for x, y in P]).trait(6), "FFFFFF", **{**SEC, "opaque": .5}))
    t = sur(t, piece(w, h, lambda d: d.courbe([(x, y + 74 + 8 * math.sin(x / 60)) for x, y in P]).trait(4), "FFFFFF", **{**SEC, "opaque": .28}))
    return sur(t, piece(w, h, lambda d: [d.rond(float(r.uniform(0, w)), float(r.uniform(170, 620)), float(r.uniform(5, 15))).trait(3) for _ in range(44)], "FFFFFF", **{**SEC, "opaque": .5}))


@functools.lru_cache(maxsize=1)
def vagues():
    return [_vague(2200, 1500, 30, 9, "A8E4F8", "2E7AC0", 1), _vague(2200, 1500, 38, 7, "6AC4EE", "1A5AA4", 2), _vague(2200, 1500, 46, 6, "4AA8E0", "103E80", 3)]


def escargot(L=300):
    """Escargot de papier : coquille en spirale, cornes."""
    w, h = L + 60, int(L * .74)
    X, Y_ = lambda u: 30 + u * L, lambda v: h - 16 - v * L
    t = piece(w, h, lambda d: d.courbe([(X(.0), Y_(.0)), (X(.10), Y_(.07)), (X(.40), Y_(.10)), (X(.74), Y_(.12)), (X(.84), Y_(.34)), (X(.94), Y_(.38)), (X(1.0), Y_(.28)), (X(.95), Y_(.06)), (X(.80), Y_(-.01))], True, .8).plein(), "F0CC9A", "B88450", bord=("FFF6DC", .8, 4), ombre=(0, 6, 8, .45), relief=.3)
    t = sur(t, piece(w, h, lambda d: ([d.courbe([(X(a), Y_(.36)), (X(a + .02), Y_(.47)), (X(a + b), Y_(.55))]).trait(8) for a, b in ((.90, .00), (.96, .06))], [d.rond(X(a), Y_(.56), 9).plein() for a in (.90, 1.02)]), "E0B47E", "A87444", bord=("FFF6DC", .8, 2), ombre=(0, 3, 4, .4)))
    t = sur(t, piece(w, h, lambda d: [d.rond(X(a), Y_(.565), 4).plein() for a in (.905, 1.025)], "2A1A14", **SEC))
    c = piece(w, h, lambda d: d.rond(X(.42), Y_(.32), L * .27).plein(), "E8864A", "8A3A1E", bord=("FFE0C0", .9, 5), ombre=(0, 9, 12, .5), relief=.4)
    S = [(X(.42) + L * (.235 - .030 * a) * math.cos(a * 1.0 + 1.9), Y_(.32) + L * (.235 - .030 * a) * math.sin(a * 1.0 + 1.9)) for a in np.linspace(0, 7.4, 46)]
    c = sur(c, piece(w, h, lambda d: d.courbe(S).trait(11), "FFD8A8", "E8A060", ombre=(0, 3, 4, .5), relief=.3))
    t = sur(t, c)
    return sur(t, piece(w, h, lambda d: d.courbe([(X(.90), Y_(.20)), (X(.935), Y_(.17)), (X(.965), Y_(.20))]).trait(5), "6A3A20", **SEC))


class Frigo:
    """Réfrigérateur d'autrefois, en papier : caisse bombée, porte qui pivote, clayettes garnies, lampe. Repère : centre de la caisse."""
    L, HH = 560, 1180

    def __init__(self):
        L, h = self.L, self.HH
        w, hh = L + 80, h + 100

        def ro(d, m=0, q=74):                                                                        # rectangle aux angles arrondis
            x0, y0, x1, y1, c_ = 40 + m, 40 + m, w - 40 - m, hh - 62 - m, d.c
            c_.new_path()
            for x, y, a0, r_ in ((x1 - q, y0 + q, -math.pi / 2, q), (x1 - 26, y1 - 26, 0, 26), (x0 + 26, y1 - 26, math.pi / 2, 26), (x0 + q, y0 + q, math.pi, q)):
                c_.arc(x, y, r_, a0, a0 + math.pi / 2)
            c_.close_path()
            d.plein()
        k = dict(bord=("FFFFFF", .9, 5), ombre=(0, 16, 24, .55), relief=.32)
        c = piece(w, hh, lambda d: ro(d), "A8DCE4", "4E93A8", **k)
        c = sur(c, piece(w, hh, lambda d: [d.ligne([(x, hh - 72), (x + 54, hh - 72), (x + 44, hh - 34), (x + 10, hh - 34)], True).plein() for x in (80, w - 134)], "5A6A78", "2A343E", ombre=(0, 6, 8, .5)))
        self.fer = sur(c, piece(w, hh, lambda d: (d.courbe([(w - 110, 330), (w - 84, 340), (w - 84, 560), (w - 110, 570)]).trait(22)), "F4F8FC", "9AA8B8", bord=("FFFFFF", 1, 4), ombre=(0, 9, 11, .55), relief=.45))
        self.fer = sur(self.fer, piece(w, hh, lambda d: (d.c.rectangle(42, 300, w - 84, 9), d.plein()), "F4FDFF", "B8D0DC", ombre=(0, 5, 6, .5)))
        self.fer = sur(self.fer, piece(w, hh, lambda d: d.courbe([(w - 110, 180), (w - 84, 188), (w - 84, 262), (w - 110, 270)]).trait(20), "F4F8FC", "9AA8B8", bord=("FFFFFF", 1, 4), ombre=(0, 9, 11, .55), relief=.45))
        for x_, y_, c_, a_ in ((170, 420, "FF8A5A", .2), (270, 500, "FFD65A", -.15), (160, 590, "8AD87A", .1)):          # aimants et pense-bêtes
            self.fer = sur(self.fer, piece(w, hh, lambda d: d.ligne([(x_ + 46 * math.cos(a_ + q_), y_ + 46 * math.sin(a_ + q_)) for q_ in (.8, 2.35, 3.95, 5.5)], True).plein(), c_, melange(c_, "000000", .2), bord=("FFFFFF", .9, 3), ombre=(0, 6, 8, .45)))
            self.fer = sur(self.fer, piece(w, hh, lambda d: d.rond(x_, y_ - 30, 9).plein(), "E8503E", "9A2022", ombre=(0, 3, 4, .5)))
        # intérieur
        i = piece(w, hh, lambda d: ro(d, 26, 60), "F4FDFF", "9CCFE6", bord=("FFFFFF", .9, 5), ombre=None, relief=.1, lum=[(w / 2, 150, 340, "FFFFFF", .6)])
        for y in (430, 730, 1010):
            i = sur(i, piece(w, hh, lambda d: d.ligne([(74, y), (w - 74, y), (w - 66, y + 18), (66, y + 18)], True).plein(), "FFFFFF", "A8D8EC", bord=("FFFFFF", 1, 3), ombre=(0, 9, 12, .4)))
        q = dict(bord=("FFFFFF", .8, 3), ombre=(0, 6, 8, .4), relief=.32)
        B_ = lambda fn, a, b: piece(w, hh, fn, a, b, **q)
        i = sur(i, B_(lambda d: d.ligne([(96, 430), (96, 260), (122, 220), (122, 190), (160, 190), (160, 220), (186, 260), (186, 430)], True).plein(), "FFFFFF", "CCDCEC"))      # lait
        i = sur(i, B_(lambda d: (d.c.rectangle(96, 310, 90, 66), d.plein()), "6AB0F0", "2E6AB8"))
        i = sur(i, B_(lambda d: d.ligne([(220, 430), (220, 356), (390, 320), (400, 430)], True).plein(), "FFD65A", "D8942A"))                                                       # fromage
        i = sur(i, B_(lambda d: [d.rond(x, y, r_).plein() for x, y, r_ in ((262, 400, 13), (310, 378, 11), (352, 404, 14))], "E0A83A", "A8701A"))
        i = sur(i, B_(lambda d: [d.rond(x, 400, 26, 32).plein() for x in (446, 496, 540)], "FFF4E4", "E0C0A0"))                                                                       # œufs
        i = sur(i, B_(lambda d: [d.courbe([(x, 1010), (x + 60, 940), (x + 150, 912), (x + 158, 930), (x + 80, 980)], True, .5).plein() for x in (86, 130, 180)], "FF9A3E", "C8581A"))    # carottes
        i = sur(i, B_(lambda d: [d.courbe([(x + 150, 920), (x + 190, 880), (x + 204, 896), (x + 196, 920), (x + 158, 930)], True, .7).plein() for x in (86, 130, 180)], "7AC85A", "2E7A3A"))
        i = sur(i, B_(lambda d: d.courbe([(430, 1010), (400, 950), (420, 890), (480, 866), (540, 890), (560, 950), (530, 1010)], True, .9).plein(), "9ADC6A", "3E8A3E"))               # salade
        i = sur(i, B_(lambda d: [d.courbe([(480, 1000), (480 + a, 950), (480 + 1.5 * a, 900)]).trait(6) for a in (-34, -12, 12, 34)], "D8F8B0", "9ADC6A"))
        i = sur(i, piece(w, hh, lambda d: d.rond(w / 2, 96, 46, 22).plein(), "FFFFF0", "FFF0B0", bord=("FFFFFF", 1, 4), ombre=None))
        self.int = i
        # dos de la porte, avec balconnets
        p = piece(w, hh, lambda d: ro(d), "E4F4FA", "9CC4D8", **k)
        for y, g in ((420, 1), (760, 2), (1060, 3)):
            r = np.random.default_rng(g)
            for j in range(4):
                x, hb = 90 + 118 * j, float(r.uniform(110, 200))
                a, b = (("E8A83A", "A8621E"), ("7AB85A", "3A6A2A"), ("D85A3A", "7A2418"), ("F0E4C8", "B8A078"), ("B87AD8", "5A2A8A"))[int(r.integers(0, 5))]
                p = sur(p, B_(lambda d: d.ligne([(x, y), (x, y - hb * .68), (x + 26, y - hb * .8), (x + 26, y - hb), (x + 62, y - hb), (x + 62, y - hb * .8), (x + 88, y - hb * .68), (x + 88, y)], True).plein(), a, b))
            p = sur(p, B_(lambda d: (d.c.rectangle(70, y - 60, w - 140, 84), d.plein()), "FFFFFF", "B4D8EA"))
        self.dos = p
        self.w, self.h = w, hh

    def poser(self, img, x, y, ouv, ech=1.0, dedans=None, op=1.0):
        """ouv : angle de la porte, 0 à 2,1 rad ; dedans(img) dessine sur les clayettes, avant la porte."""
        a = pas(.02, .7, ouv)
        poser_libre(img, self.int, x, y, ech, 0, op, teinte=(mix(.30, 1, a),) * 3)
        if dedans is not None and ouv > .05:
            dedans(img)
        c = math.cos(ouv)
        g = x - (self.w / 2 - 40) * ech                                                              # charnière à gauche
        tx = self.fer if c >= 0 else self.dos
        s = max(abs(c), .02)
        l = 1 - .25 * math.sin(ouv)
        M = [[ech * s * (1 if c >= 0 else -1), 0, g - 40 * ech * s * (1 if c >= 0 else -1)], [0, ech, y - ech * self.h / 2]]
        N.poser(img, tx, M, op, (l, l, l), 0)


def tenue_hiver(L=300):
    """Bonnet à pompon et écharpe de laine : (bonnet, écharpe)."""
    k = dict(bord=("FFD8C8", .9, 4), ombre=(0, 8, 11, .45), relief=.34)
    b = piece(360, 320, lambda d: d.courbe([(70, 230), (84, 130), (150, 70), (180, 62), (210, 70), (276, 130), (290, 230)], True, .8).plein(), "F0563E", "A01E26", **k)
    b = sur(b, piece(360, 320, lambda d: [d.courbe([(180 + x * .35, 70), (180 + x * .85, 140), (180 + x, 228)]).trait(5) for x in (-84, -50, -17, 17, 50, 84)], "FFB0A0", **{**SEC, "opaque": .55}))
    b = sur(b, piece(360, 320, lambda d: d.courbe([(50, 222), (180, 204), (310, 222), (314, 276), (180, 260), (46, 276)], True, .5).plein(), "FFFFFF", "D0DCEC", **k))
    b = sur(b, piece(360, 320, lambda d: d.courbe([(180 + (40 if i % 2 else 32) * math.cos(TAU * i / 18), 46 + (40 if i % 2 else 32) * math.sin(TAU * i / 18)) for i in range(18)], True, .6).plein(), "FFFFFF", "CCD8EA", **k))
    e = piece(560, 300, lambda d: d.courbe([(60, 40), (280, 92), (500, 40), (516, 92), (280, 156), (44, 92)], True, .7).plein(), "F0563E", "A01E26", **k)
    e = sur(e, piece(560, 300, lambda d: d.ligne([(350, 110), (420, 96), (446, 256), (372, 268)], True).plein(), "F0563E", "8E1A22", **k))
    e = sur(e, piece(560, 300, lambda d: ([d.ligne([(360 + 4 * i, 150 + 34 * i), (432 + 4 * i, 140 + 34 * i)]).trait(10) for i in range(3)], [d.ligne([(x, 56 + .2 * abs(x - 280) * 0), (x - 6, 110)]).trait(8) for x in (120, 190, 260, 330, 400)]), "FFF0E0", **{**SEC, "opaque": .8}))
    return b, e
