# -*- coding: utf-8 -*-
"""Cuisine en papier découpé (série « LA SCIENCE DANS L'ASSIETTE ») : viande, poêle, casserole, feu, vapeur, bulles, thermomètre, molécules,
planche, couteau, oignon… Même matière que les autres modules du film : papier éclairé de l'intérieur, vraie perspective, lumière.

Les couleurs sont des affirmations : viande crue rouge, bouillie grise, saisie brune. Les molécules sont des schémas simplifiés : l'écrire à l'écran.
Objets en volume : x à droite, y vers le haut, z vers le spectateur ; une poêle a un rayon de 1. Voir FILM.md, section « Cuisine »."""
import functools
import math

import cv2
import numpy as np

from . import nature as V
from . import noyau as N
from . import ornement as O
from .base import (H, TAU, W, Calque, Camera, Dessin, col, cles, decoupe, degrade, doux, flou, floutex, fond, halo, image8, melange, mix, papier, pas, poser_libre, sat, sortie,
                   vers8)
from .objets3d import Cam3D, nappe, normales

PLAT = dict(ombre=None, relief=0, bord=None, grain=.02)
GRAVE = dict(ombre=None, relief=.25, bord=None, grain=0)
CHAUD, BRAISE, CUIVRE, CREME = "FFB45A", "FF6A24", "D9824A", "F6EBD3"


def sur(*couches):
    """Empile des textures prémultipliées de même taille."""
    t = couches[0]
    for c in couches[1:]:
        t = O._sur(t, c)
    return t


def masque(w, h, f):
    d = Dessin(int(w), int(h))
    f(d)
    return d.alpha()


def grain_matiere(tex, force=.16, ech=.012, graine=3, sombre=None, seuil=.15):
    """Marbre une texture par un bruit (croûte, métal, peau) ; sombre : couleur des taches."""
    h, w = tex.shape[:2]
    N.graine(graine)
    a = N.bruit(w, h, graine * 1.7, graine * .9, ech, ech, graine * .31, 5, .55, 0, .9)
    N.graine(7)
    f = tex.astype(np.float32)
    if sombre is None:
        f[..., :3] *= (1 + force * a * 2)[..., None]
    else:
        q = np.clip((a - seuil) * 3.2, 0, 1)[..., None] * force
        f[..., :3] = f[..., :3] * (1 - q) + col(sombre) * f[..., 3:4] * q
    f[..., :3] = np.minimum(np.clip(f[..., :3], 0, 255), f[..., 3:4])
    return (f + .5).astype(np.uint8)


# ================================================================ volumes
def tour(profil, nu=64, a0=0.0, a1=TAU):
    """Surface de révolution : profil = [(rayon, hauteur), …] -> points (n, nu + 1, 3)."""
    a = np.linspace(a0, a1, nu + 1)
    p = np.asarray(profil, float)
    return np.stack([p[:, :1] * np.cos(a)[None], np.repeat(p[:, 1:], nu + 1, 1), p[:, :1] * np.sin(a)[None]], -1)


def eclairer(P, cam, sens=1, lum=(-.5, .75, .45), amb=.30, dif=.70, spec=.45, dur=22, teinte=(1, 1, 1), feu=0.0):
    """Gains de lumière d'une surface : diffuse, reflet, lueur du feu par-dessous (feu 0..1)."""
    n = normales(P) * sens
    l = np.asarray(lum, float)
    l /= np.linalg.norm(l)
    v = cam.pos - P
    v /= np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9
    m = l + v
    m /= np.linalg.norm(m, axis=-1, keepdims=True) + 1e-9
    d = np.clip((n * l).sum(-1), 0, 1)
    s = np.clip((n * m).sum(-1), 0, 1) ** dur
    g = (amb + dif * d)[..., None] * np.asarray(teinte, float) + (spec * s)[..., None]
    if feu:
        b = np.clip(-n[..., 1] * .9 + .35, 0, 1)[..., None]
        g = g + feu * b * np.array([1.25, .50, .16])
    return g


def trait3d(img, cam, P, ep, c, op=1.0, ferme=False, lueur=0.0):
    """Trait lisse le long de points 3D (arête éclairée)."""
    q = cam.proj(np.asarray(P, float).reshape(-1, 3))
    ok = q[:, 2] > .05
    if ok.sum() < 2 or op <= .003:
        return
    q = q[ok]
    m = int(ep * 2 + 6)
    x0, y0 = max(int(q[:, 0].min()) - m, 0), max(int(q[:, 1].min()) - m, 0)
    x1, y1 = min(int(q[:, 0].max()) + m, W), min(int(q[:, 1].max()) + m, H)
    if x1 - x0 < 3 or y1 - y0 < 3:
        return
    d = Dessin(x1 - x0, y1 - y0)
    d.ligne([(a - x0, b - y0) for a, b in q[:, :2]], ferme).trait(ep)
    r = img[y0:y1, x0:x1]
    a = (d.alpha() * op)[..., None]
    r *= 1 - a
    r += a * col(c)
    if lueur:
        g = cv2.GaussianBlur(d.alpha(), (0, 0), ep * 2.2)[..., None] * col(c) * lueur
        r += g * np.clip(1 - r * .7, 0, 1)


@functools.lru_cache(maxsize=8)
def metal(c0="4A4A52", c1="22222A", w=512, h=128, graine=4, brosse=26.0):
    """Métal brossé (bandes horizontales)."""
    N.graine(graine)
    a = N.bruit(w, h, 1, 2, .9 / brosse, .22, .3, 4, .6)
    b = N.bruit(w, h, 5, 3, .010, .02, .7, 3, .5)
    N.graine(7)
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    rgb = (col(c0) * (1 - g) + col(c1) * g) * (1 + .16 * a + .22 * b)[..., None]
    return vers8(np.clip(rgb, 0, 1), np.ones((h, w), np.float32))


@functools.lru_cache(maxsize=8)
def fond_metal(c0="33333A", c1="17171C", n=512, sillons=17, graine=6, op=1.0):
    """Disque de fonte ou d'acier vu de dessus : sillons concentriques, reflet en éventail."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x - n / 2 + .5) / (n / 2), (y - n / 2 + .5) / (n / 2)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    N.graine(graine)
    b = N.bruit(n, n, 2, 4, .02, .02, .2, 5, .6)
    N.graine(7)
    s = .5 + .5 * np.cos(r * sillons * TAU)
    ev = .5 + .5 * np.cos(2 * a - 1.1)
    g = np.clip(r, 0, 1)[..., None]
    rgb = (col(c0) * (1 - g) + col(c1) * g) * (.86 + .16 * s + .30 * ev ** 6 + .16 * b)[..., None]
    al = np.clip((1 - r) * n / 2, 0, 1) * op
    return vers8(np.clip(rgb, 0, 1), al)


class Poele:
    """Poêle en volume (rayon 1), manche à droite ou à gauche. rendre() pose la poêle ; son contenu se pose ensuite à la hauteur FOND, avec le même tampon zb."""
    FOND = .015

    def __init__(self, c0="45454E", c1="1C1C22", manche="5A3420", bord="E8D8C0", haut=.27):
        self.mt, self.fo, self.h, self.bord = metal(c0, c1), fond_metal(), haut, bord
        self.ma = metal(manche, "24120A", graine=9, brosse=60)
        self.vi = metal("C8B49A", "7A6650", graine=11)
        h = haut
        self.S = [(tour([(1.035, h), (1.0, h * .62), (.90, h * .16), (.80, -.035), (.50, -.045)]), 1, (.95, .8)), (tour([(1.0, h), (.96, h * .62), (.86, h * .16), (.79, .012)]), -1, (.55, .9)),
                  (tour([(1.0, h), (1.035, h)]), 1, (1.5, 1.2))]
        r = np.linspace(0, .80, 9)
        a = np.linspace(0, TAU, 65)
        self.D = np.stack([r[:, None] * np.cos(a), np.full((9, 65), .012), r[:, None] * np.sin(a)], -1)
        self.uvD = np.stack([.5 + .5 * (r / .80)[:, None] * np.cos(a), .5 + .5 * (r / .80)[:, None] * np.sin(a)], -1) * .998 + .001

    def rendre(self, img, cam, zb, base=(0, 0, 0), ang=0.0, feu=0.0, chaleur=0.0, ech=1.0, lum=(1, 1, 1), incl=0.0):
        """ang : direction du manche ; feu : lueur par-dessous ; chaleur 0..1 : le fond rougeoie ; incl : bascule vers le spectateur (radians)."""
        c, s, ci, si = math.cos(ang), math.sin(ang), math.cos(incl), math.sin(incl)

        def T(P):
            x, y, z = P[..., 0] * c + P[..., 2] * s, P[..., 1], -P[..., 0] * s + P[..., 2] * c
            y, z = y * ci - z * si, y * si + z * ci
            return np.stack([x, y, z], -1) * ech + np.asarray(base, float)
        self.T = T
        lum = np.asarray(lum, float)
        for k, (P, sens, (a, b)) in enumerate(self.S):
            Q = T(P)
            nappe(img, zb, cam, Q, self.mt if k < 2 else self.vi, eclairer(Q, cam, sens, amb=.42 * a, dif=.85 * a, spec=.55 * b, feu=feu if k == 0 else feu * .10) * lum)
        Q = T(self.D)
        g = eclairer(Q, cam, -1, amb=.75, dif=.55, spec=.30, dur=8) * lum
        if chaleur:
            r = np.linalg.norm(self.D, axis=-1, keepdims=True) / .8
            g = g + chaleur * np.exp(-(r / .85) ** 2) * np.array([5.2, 1.5, .35])
        nappe(img, zb, cam, Q, self.fo, g, uv=self.uvD)
        # manche : patte de métal puis bois
        for (x0, x1, w0, w1, y0, y1, ep, tex) in ((.97, 1.32, .10, .085, self.h * .72, self.h * 1.06, .035, self.vi), (1.28, 2.30, .085, .105, self.h * 1.02, self.h * 1.55, .055, self.ma)):
            u = np.linspace(0, 1, 13)
            X = mix(x0, x1, u)
            L = mix(w0, w1, u) * (1 + .22 * np.sin(u * math.pi) * (x1 > 2))
            Y_ = mix(y0, y1, u) + .05 * np.sin(u * math.pi)
            haut = np.stack([np.stack([X, Y_, v * L], -1) for v in (-1, -.6, 0, .6, 1)], 0)
            haut[1:4, :, 1] += ep * .55
            flanc = np.stack([np.stack([X, Y_, L], -1), np.stack([X, Y_ - ep, L * .9], -1), np.stack([X, Y_ - ep * 1.3, L * .3], -1)], 0)
            fl2 = flanc * np.array([1, 1, -1])
            for Q, sens in ((haut, 1), (flanc, 1), (fl2, -1)):
                Q = T(Q)
                nappe(img, zb, cam, Q, tex, eclairer(Q, cam, sens, amb=.55, dif=.75, spec=.35, feu=feu * .25) * lum)

    def arete(self, img, cam, c=None, op=.9, ep=3.0, devant=False, lueur=.35):
        """Liseré éclairé du bord (à appeler après le contenu, moitié avant seulement si devant)."""
        a = np.linspace(0, math.pi, 60) if devant else np.linspace(0, TAU, 90)
        P = np.stack([1.018 * np.cos(a), np.full_like(a, self.h + .004), 1.018 * np.sin(a)], -1)
        trait3d(img, cam, self.T(P), ep, c or self.bord, op, not devant, lueur)


class Casserole:
    """Casserole en volume (rayon 1, hauteur 1,15) ; eau() pose la surface de l'eau, bouillonnante."""

    def __init__(self, c0="C8744A", c1="5E2A1C", bord="FFE0B8", haut=1.15):
        self.h, self.bord = haut, bord
        self.mt = metal(c0, c1, graine=12)
        self.mi = metal("8A7A74", "4A3A38", graine=14)
        h = haut
        self.S = [(tour([(1.045, h), (1.0, h - .05), (1.0, .08), (.95, 0), (.6, -.01)]), 1), (tour([(1.0, h), (.965, h - .05), (.965, .05)]), -1), (tour([(1.0, h), (1.045, h)]), 1)]
        a = np.linspace(-.62, .62, 15)
        self.an = [np.stack([s * (1.0 + .26 * np.cos(a / .62 * math.pi / 2) ** .8), np.full_like(a, h - .24), .42 * a / .62], -1) for s in (-1, 1)]
        w = 480
        N.graine(8)
        self.br = [N.bruit(w, w, 3 * k, 5 * k, .020, .020, .3 + k, 4, .55, 1, .6) for k in range(2)]
        N.graine(7)
        yy, xx = np.mgrid[0:w, 0:w].astype(np.float32)
        self.xx, self.yy = (xx - w / 2 + .5) / (w / 2), (yy - w / 2 + .5) / (w / 2)
        self.al = np.clip((1 - np.hypot(self.xx, self.yy)) * w / 2, 0, 1)
        r = np.random.default_rng(3)
        n = 46
        q = np.sqrt(r.uniform(0, 1, n)) * .90
        t = r.uniform(0, TAU, n)
        self.bu = np.column_stack([q * np.cos(t), q * np.sin(t), r.uniform(.05, .15, n), r.uniform(0, 1, n), r.uniform(1.3, 2.4, n)])

    def rendre(self, img, cam, zb, base=(0, 0, 0), ech=1.0, feu=0.0, lum=(1, 1, 1)):
        self.T = lambda P: np.asarray(P, float) * ech + np.asarray(base, float)
        lum = np.asarray(lum, float)
        for k, (P, sens) in enumerate(self.S):
            Q = self.T(P)
            nappe(img, zb, cam, Q, self.mt if k != 1 else self.mi, eclairer(Q, cam, sens, amb=.42, dif=.90, spec=.75, dur=26, feu=feu if k == 0 else feu * .08) * lum)
        for P in self.an:
            Q = np.stack([P + np.array([0, .035, 0]), P + np.array([0, 0, .0]) * 1, P + np.array([0, -.035, 0])], 0)
            Q = self.T(Q)
            nappe(img, zb, cam, Q, self.mt, eclairer(Q, cam, 1, amb=.55, dif=.6, spec=.5) * lum)

    def eau(self, img, cam, zb, t, niveau=.80, agite=1.0, c0="BFEAF0", c1="1E6A84", op=.94):
        """Surface de l'eau : remous, bulles qui crèvent."""
        g = np.roll(self.br[0], int(t * 46) % 480, 0) * .5 + np.roll(self.br[1], -int(t * 60) % 480, 1) * .5
        r = np.hypot(self.xx, self.yy)
        m = np.clip(g * 1.1 - .25 + .25 * (1 - r), 0, 1)[..., None]
        rgb = (col(c1) * (1 - m) + col(c0) * m) * (1.08 - .35 * r)[..., None]
        d = Dessin(480, 480)
        for x, y, R, p, v in self.bu:
            u = (t * v * (.6 + .4 * agite) + p) % 1.0
            if u < .82 * min(agite, 1):
                d.c.set_source_rgba(1, 1, 1, .85 * (1 - u) ** .5)
                d.rond(240 + (x + .03 * math.sin(9 * p + 3 * t)) * 236, 240 + (y + .03 * math.cos(7 * p + 3 * t)) * 236, 240 * R * (.25 + .85 * u) * (.6 + .4 * agite)).trait(5.0 * (1 - .6 * u))
        a = d.alpha()[..., None]
        rgb = rgb * (1 - .75 * a) + col("F4FFFF") * .75 * a
        tex = vers8(np.clip(rgb, 0, 1), self.al * op)
        k = np.linspace(-.962, .962, 13)
        X, Z = np.meshgrid(k, k)
        Y_ = niveau + .012 * agite * np.sin(6 * X + 7 * t) * np.cos(5 * Z - 6 * t)
        nappe(img, zb, cam, self.T(np.stack([X, Y_, Z], -1)), tex, 1.0)

    def arete(self, img, cam, op=.9, ep=3.0, devant=False, lueur=.35):
        a = np.linspace(0, math.pi, 60) if devant else np.linspace(0, TAU, 90)
        P = np.stack([1.022 * np.cos(a), np.full_like(a, self.h + .004), 1.022 * np.sin(a)], -1)
        trait3d(img, cam, self.T(P), ep, self.bord, op, not devant, lueur)


# ================================================================ viande
CUISSONS = {  # viande (haut, bas), gras, veines, côté, taches
    "cru": (("C9343A", "8E1A26"), ("FFF0DC", "F2CDB0"), "FFD9C4", ("8E1C28", "5A0E18"), None),
    "bouilli": (("A89A90", "7A6E68"), ("E4DCD0", "BEB4A8"), "D0C6BC", ("7C706A", "554B48"), None),
    "saisi": (("A8562A", "6A2C12"), ("D8904A", "9A5420"), "C8803C", ("7A3818", "3E1A0A"), "3A1608"),
}
_BIFTECK = [(-.96, .06), (-.88, -.38), (-.54, -.64), (-.04, -.70), (.44, -.63), (.84, -.38), (1.0, .04), (.86, .40), (.55, .50), (.30, .66), (-.08, .72), (-.48, .62), (-.82, .44)]


@functools.lru_cache(maxsize=12)
def steak(cuisson="cru", R=360, graine=2):
    """Entrecôte vue de dessus : barde de gras, noix, veines de gras ; croûte marbrée quand elle est saisie. Texture de 2,3 R x 1,75 R."""
    m, g, ve, _, ta = CUISSONS[cuisson]
    w, h = int(R * 2.3), int(R * 1.75)
    X, Y_ = lambda u: w / 2 + u * R, lambda v: h / 2 + v * R

    def P(k, dx=0.0, dy=0.0):
        return [(X(x * k + dx), Y_(y * k + dy)) for x, y in _BIFTECK]
    omb = dict(ombre=(0, 4, 7, .35))
    a = decoupe(masque(w, h, lambda d: d.courbe(P(1.0), True).plein()), g[0], g[1], bord=("FFFFFF", .35, 4), relief=.22, ombre=None)
    b = decoupe(masque(w, h, lambda d: d.courbe(P(.885, .012, .035), True).plein()), m[0], m[1], bord=("FFD0B0", .30, 3), relief=.20, lum=[(X(-.25), Y_(-.25), R * .75, "FFB890" if cuisson != "bouilli" else "FFFFFF", .16)], **omb)
    r = np.random.default_rng(graine)

    def gras(d):                                                                    # la ligne de gras qui sépare la noix de la bordure
        for q in ([(-.62, .40), (-.42, .18), (-.38, -.10), (-.20, -.34), (.10, -.42), (.40, -.36)], [(.62, .28), (.42, .16), (.30, .30), (.10, .44)]):
            for k in range(3):
                d.courbe([(X(x + r.normal(0, .010)), Y_(y + r.normal(0, .010))) for x, y in q]).trait(R * (.030 - .008 * k))
        for _ in range(30):                                                         # veines fines
            x, y, an = r.uniform(-.70, .72), r.uniform(-.44, .52), r.normal(.4, .9)
            if (x / .84) ** 2 + (y / .60) ** 2 > .86:
                continue
            L = r.uniform(.06, .19)
            q = [(x, y), (x + math.cos(an) * L * .5 + r.normal(0, .02), y + math.sin(an) * L * .5 + r.normal(0, .02)), (x + math.cos(an + .4) * L, y + math.sin(an + .4) * L)]
            d.courbe([(X(p), Y_(s)) for p, s in q]).trait(R * r.uniform(.006, .017))
    v = masque(w, h, gras) * masque(w, h, lambda d: d.courbe(P(.87, .012, .035), True).plein())
    t = sur(a, b, decoupe(v * (.92 if cuisson == "cru" else .70), ve, ve, relief=.25, ombre=(0, 2, 2, .25), grain=.03))
    if ta:                                                                          # croûte : marbrures brunes, éclats dorés, grains de poivre
        t = grain_matiere(t, .85, .013, 5, ta, .08)
        t = grain_matiere(t, .55, .045, 9, "240C04", .18)
        t = grain_matiere(t, .40, .026, 13, "E8843A", .30)
        c = masque(w, h, lambda d: [d.rond(X(x), Y_(y), R * q).plein() for x, y, q in zip(r.uniform(-.7, .7, 26), r.uniform(-.45, .5, 26), r.uniform(.006, .013, 26))])
        t = sur(t, decoupe(c, "1A0C08", "1A0C08", ombre=(0, 2, 2, .4), relief=.4))
    else:
        t = grain_matiere(t, .10, .016, 6)
    return t


@functools.lru_cache(maxsize=12)
def _flanc(cuisson, R=360, graine=2):
    """Silhouette pleine, couleur du côté (empilée, elle donne l'épaisseur)."""
    c = CUISSONS[cuisson][3]
    w, h = int(R * 2.3), int(R * 1.75)
    m = masque(w, h, lambda d: d.courbe([(w / 2 + x * R, h / 2 + y * R) for x, y in _BIFTECK], True).plein())
    g = CUISSONS[cuisson][1]
    t = decoupe(m, melange(c[0], g[1], .25), c[1], relief=.5, ombre=None, grain=.10)
    return grain_matiere(t, .30, .03, 4)


def rotation(ax=0.0, ay=0.0, az=0.0):
    """Matrice de rotation (radians) : az dans le plan de la table, ax bascule avant-arrière, ay bascule gauche-droite."""
    c, s = math.cos(ay), math.sin(ay)
    A = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Bz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    c, s = math.cos(az), math.sin(az)
    C = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return A @ Bz @ C


class Viande:
    """Steak en volume : tranche épaisse posée à plat (centre du dessous en « centre »), orientable. melange d'états pour changer de cuisson sous nos yeux."""

    def __init__(self, etats=("cru",), R=360, graine=2, epais=.17, n=11):
        self.f = {e: steak(e, R, graine) for e in etats}
        self.c = {e: _flanc(e, R, graine) for e in etats}
        self.ep, self.n, self.k = epais, n, (2.3 / 2, 1.75 / 2)

    def rendre(self, img, cam, zb, centre=(0, 0, 0), ech=.55, rot=None, etats=(("cru", 1.0),), lum=(1, 1, 1), dessous=None):
        """etats : ((cuisson, opacité), …) superposées ; dessous : états de l'autre face (même forme)."""
        M = rotation() if rot is None else rot
        kx, kz = self.k[0] * ech, self.k[1] * ech
        l = np.array([-.5, .75, .45]) / np.linalg.norm([-.5, .75, .45])
        nh = M @ np.array([0, 1.0, 0])
        lum = np.asarray(lum, float)
        G = np.array([[-kx, -kz], [kx, -kz], [-kx, kz], [kx, kz]])
        ordre = range(self.n + 1) if (cam.pos - np.asarray(centre)) @ nh >= 0 else range(self.n, -1, -1)
        F_, C_ = self._mele(etats)
        D_ = self._mele(dessous)[0] if dessous else F_
        for q in ordre:
            y = self.ep * ech * 1.8 * q / self.n
            bombe = 1 - .10 * (2 * q / self.n - 1) ** 4
            P = np.stack([G[:, 0] * bombe, np.full(4, y), G[:, 1] * bombe], -1) @ M.T + np.asarray(centre, float)
            face = q in (0, self.n)
            L = np.clip(.52 + .62 * abs(float((nh if q else -nh) @ l)), .4, 1.2) if face else .62 + .30 * q / self.n
            nappe(img, zb, cam, P.reshape(2, 2, 3), (F_ if q else D_) if face else C_, L * lum)

    def _mele(self, etats):
        """Textures (face, côté) de la cuisson du moment : chaque état recouvre le précédent à hauteur de son opacité."""
        f, c = self.f[etats[0][0]], self.c[etats[0][0]]
        for e, op in etats[1:]:
            if op > .004:
                f = self.f[e] if op > .996 else cv2.addWeighted(f, 1 - op, self.f[e], op, 0)
                c = self.c[e] if op > .996 else cv2.addWeighted(c, 1 - op, self.c[e], op, 0)
        return f, c


# ================================================================ feu, vapeur, bulles
@functools.lru_cache(maxsize=12)
def _flammes(larg, haut, c0, c1, n, langues, graine, amp=.34):
    """Boucle de n images d'un rideau de flammes en papier (demi-taille) : langues effilées qui ondulent."""
    w, h = int(larg / 2), int(haut / 2)
    r = np.random.default_rng(graine)
    m = langues * 2
    ph, kk = r.uniform(0, TAU, (m, 4)), r.integers(1, 3, (m, 4))
    hh = np.where(np.arange(m) % 2 == 0, r.uniform(.72, 1.0, m), r.uniform(.36, .62, m))
    out = []
    for i in range(n):
        a = TAU * i / n
        d = Dessin(w, h)
        c = d.c
        for j in range(m):
            x = w * (.07 + .86 * (j + .5) / m) + r.normal(0, .1) * 0
            env = .55 + .45 * math.sin(math.pi * (j + .5) / m)
            v = hh[j] * env * (1 - amp / 2 + amp / 2 * math.sin(kk[j, 0] * a + ph[j, 0]) + amp * .30 * math.sin(kk[j, 1] * 2 * a + ph[j, 1]))
            L = w / m * (1.05 if j % 2 == 0 else .80)
            q = math.sin(kk[j, 2] * a + ph[j, 2])
            xt, yt = x + L * (.50 * q + .25 * math.sin(2 * a + ph[j, 3])), h * (1 - .95 * v)
            yb, hv = h + 6, h * .95 * v
            c.move_to(x - L * 1.0, yb)
            c.curve_to(x - L * 1.25, yb - hv * .34, x - L * (.55 + .5 * q), yb - hv * .55, xt - L * .10, yt + hv * .20)
            c.curve_to(xt - L * .02, yt + hv * .12, xt, yt + hv * .06, xt, yt)
            c.curve_to(xt + L * .10, yt + hv * .16, x + L * (.95 - .25 * q), yb - hv * .52, x + L * 1.05, yb - hv * .30)
            c.curve_to(x + L * 1.15, yb - hv * .16, x + L * 1.1, yb - hv * .05, x + L * 1.0, yb)
            c.close_path()
        d.plein()
        out.append(decoupe(d.alpha(), c0, c1, bord=("FFF2C0", .60, 2), ombre=(0, -3, 6, .28), relief=.16, grain=.05, y0=0, y1=h))
    return out


class Flammes:
    """Feu de papier découpé : trois rideaux de flammes, du sombre au clair. poser(img, x, y, t) : base centrée en (x, y)."""

    def __init__(self, larg=900, haut=420, langues=7, palette=None, n=26, graine=1):
        p = palette or (("E2401A", "8E1A10"), ("FF7A22", "D03A12"), ("FFC24A", "FF7A1E"), ("FFF0B0", "FFC04A"))
        self.L, self.h, self.n = larg, haut, n
        self.c = [(_flammes(larg * (1 - .10 * k), haut * (1 - .21 * k), *p[k], n, max(langues - k, 3), graine + 3 * k), .021 + .006 * k) for k in range(len(p))]
        self.lu = col(p[1][0])

    def poser(self, img, x, y, t, force=1.0, ech=1.0, lueur=.55):
        if force <= .01:
            return
        halo(img, x, y - self.h * .30 * force * ech, max(self.L, self.h) * .62 * ech, self.lu, lueur * force * (1 + .10 * math.sin(t * 13)))
        for k, (im, dt) in enumerate(self.c):
            q = im[int(t / dt + 7 * k) % self.n]
            h, w = q.shape[:2]
            s = 2 * ech
            sy = s * (.25 + .75 * force)
            N.poser(img, q, [[s, 0, x - w * s / 2 + 8 * math.sin(t * 2.2 + k)], [0, sy, y - h * sy + 4]], min(force * 1.6, 1))


GAZ = (("2A5AE0", "14247A"), ("4A9AFF", "2A50D8"), ("BCE8FF", "5AA8FF"))


def vapeur(img, x, y, larg, haut, t, force=1.0, n=5, graine=0, c="FFFFFF", ep=26, vit=.32):
    """Volutes de vapeur : rubans qui montent, s'enroulent et s'effacent. Base centrée en (x, y)."""
    if force <= .01:
        return
    d = Dessin(W // 2, H // 2)
    c_ = d.c
    r = np.random.default_rng(graine)
    for k in range(n):
        p, dx, s = r.uniform(0, 1), (k - (n - 1) / 2) / max(n, 1) * larg + r.uniform(-.06, .06) * larg, r.choice([-1, 1])
        u = (t * vit * r.uniform(.8, 1.2) + p) % 1.0
        al = math.sin(math.pi * min(u * 1.06, 1)) ** .8 * force
        q = np.linspace(0, 1, 26)
        yy = y - haut * (u * .55 + q * .62)
        amp = larg * .10 * (.25 + q) * (1 + .4 * u)
        xx = x + dx * (1 + .35 * u) + s * amp * np.sin(q * 6.2 + t * 1.5 + p * 9) + 10 * np.sin(t * .8 + k)
        e = ep * (.30 + .9 * np.sin(math.pi * np.clip(q * .96 + .03, 0, 1)) ** .7) * (.7 + .6 * u)
        tx, ty = np.gradient(xx), np.gradient(yy)
        L = np.hypot(tx, ty) + 1e-6
        nx, ny = -ty / L * e / 2, tx / L * e / 2
        c_.set_source_rgba(1, 1, 1, min(al, 1) * .75)
        d.ligne(np.concatenate([np.column_stack([xx + nx, yy + ny]), np.column_stack([xx - nx, yy - ny])[::-1]]) / 2, True).plein()
    a = d.alpha()
    N.ajouter(img, cv2.GaussianBlur(a, (0, 0), 9)[..., None] * col(c), .55, True)
    N.ajouter(img, cv2.GaussianBlur(a, (0, 0), 1.6)[..., None] * col(c), .40, True)


@functools.lru_cache(maxsize=24)
def bulle(r=40, c="DFFBFF", op=.30):
    """Bulle de papier calque : disque translucide, bord clair, reflet en croissant."""
    w = int(2 * r + 16)
    x = w / 2
    a = decoupe(masque(w, w, lambda d: d.rond(x, x, r).plein()) * op, c, melange(c, "3A9AB8", .5), ombre=None, relief=0, grain=.03)
    b = decoupe(masque(w, w, lambda d: d.rond(x, x, r * .965).trait(max(r * .070, 1.6))) * .90, "FFFFFF", c, ombre=None, relief=.1, grain=0)
    e = masque(w, w, lambda d: (d.c.arc(x, x, r * .70, math.pi * 1.10, math.pi * 1.55), d.trait(max(r * .13, 1.6))))
    return sur(a, b, decoupe(e * .9, "FFFFFF", "FFFFFF", ombre=None, relief=0, grain=0))


class Bulles:
    """Bulles qui montent dans l'eau, en profondeur ; les plus proches sont floues."""

    def __init__(self, n=80, graine=1, x=(-60, W + 60), y=(300, H + 80), z=(.7, 4.0), r=(16, 46), vit=430, c="DFFBFF"):
        g = np.random.default_rng(graine)
        self.x, self.p, self.v = g.uniform(*x, n), g.uniform(0, 1, n), g.uniform(.7, 1.3, n) * vit
        self.z = np.sort(g.uniform(*z, n))[::-1]
        self.r, self.ph = g.uniform(*r, n), g.uniform(0, TAU, n)
        self.y0, self.y1, self.c, self.n = y[0], y[1], c, n
        self.t = [bulle(q, c) for q in (18, 40, 84)]
        self.f = floutex(bulle(84, c, .4), 9)

    def poser(self, img, cam, t, op=1.0, zmin=0, zmax=99, eviter=None):
        """zmin, zmax : seulement les bulles de cette tranche de profondeur (pour passer derrière puis devant un objet)."""
        L = self.y1 - self.y0
        for i in range(self.n):
            z = self.z[i]
            if not zmin <= z < zmax or i >= self.n * min(op * 1.3, 1):
                continue
            u = (self.p[i] + t * self.v[i] / z ** .5 / L) % 1.0
            y = self.y1 - L * u
            x = self.x[i] + 24 * math.sin(t * 2.3 + self.ph[i] + u * 9)
            X, Y_, k = cam.point(x, y, z)
            r = self.r[i] * k * (.55 + .6 * u) / z ** .55
            a = op * min(u * 9, 1) * min((1 - u) * 16, 1)
            s = 1 + .07 * math.sin(t * 11 + self.ph[i])
            tex, r0 = (self.f, 84) if z < 1.0 else (self.t[0], 18) if r < 22 else (self.t[1], 40) if r < 54 else (self.t[2], 84)
            poser_libre(img, tex, X, Y_, r / r0, 0, a * (.75 if z < 1 else 1), sx=s)


class Eclats:
    """Gouttelettes qui sautent (grésillement, éclaboussures) : paraboles autour d'une source, dans l'image."""

    def __init__(self, n=60, graine=1, c="FFE0A0", vie=(.25, .7), vit=(260, 900), g=1900, taille=(1.4, 4.2)):
        r = np.random.default_rng(graine)
        self.n, self.c, self.g = n, col(c), g
        self.vie, self.p = r.uniform(*vie, n), r.uniform(0, 1, n)
        self.u, self.a, self.v, self.r = r.uniform(-1, 1, n), r.normal(0, .50, n), r.uniform(*vit, n), r.uniform(*taille, n)
        self.al = r.uniform(0, 1, (n, 16))

    def poser(self, img, x, y, larg, t, force=1.0, haut=0.0):
        """Source : segment horizontal de demi-largeur larg, à hauteur y (haut : demi-hauteur, pour une source elliptique)."""
        if force <= .01:
            return
        q = t / self.vie + self.p
        k, w = np.floor(q).astype(int), (q % 1.0) * self.vie
        al = self.al[np.arange(self.n), k % 16]
        an = al * TAU
        X0, Y0 = x + larg * np.cos(an), y + haut * np.sin(an)
        a = -math.pi / 2 + self.a + .5 * np.cos(an)
        v = self.v * (.5 + .8 * self.al[np.arange(self.n), (k + 5) % 16])
        X = X0 + np.cos(a) * v * w
        Y_ = Y0 + np.sin(a) * v * w + .5 * self.g * w ** 2
        op = np.clip(1.15 - w / self.vie, 0, 1) * force * (al < force)
        C = np.tile(self.c, (self.n, 1))
        N.semer(img, np.column_stack([X, Y_, self.r, C, op]), 0)
        N.semer(img, np.column_stack([X, Y_, self.r * 4, C, op * .18]), 0)


# ================================================================ lieu : la cuisine
@functools.lru_cache(maxsize=6)
def carreaux(w=1500, h=2000, pas_=150, c0="7A3A28", c1="4A1E18", joint="2A100C", graine=5, eclat_=.10):
    """Mur de carreaux émaillés : chaque carreau a sa nuance, son arête éclairée, son reflet."""
    r = np.random.default_rng(graine)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    j, i = (y // pas_).astype(int), (x // pas_).astype(int)
    n = r.uniform(.80, 1.18, (h // pas_ + 2, w // pas_ + 2)).astype(np.float32)
    m = r.uniform(0, 1, (h // pas_ + 2, w // pas_ + 2)).astype(np.float32)
    dx, dy = x % pas_, y % pas_
    b = np.minimum(np.minimum(dx, pas_ - dx), np.minimum(dy, pas_ - dy))
    N.graine(graine)
    q = N.bruit(w, h, 2, 5, .012, .012, .3, 4, .5)
    N.graine(7)
    g = (y / h)[..., None]
    k = np.clip(m[j, i][..., None] * .35 + g * .65, 0, 1)
    rgb = (col(c0) * (1 - k) + col(c1) * k) * (n[j, i] * (1 + .12 * q))[..., None]
    ar = np.exp(-((np.minimum(dx, dy) - 7) / 3.2) ** 2) * .34 - np.exp(-((np.minimum(pas_ - dx, pas_ - dy) - 7) / 3.6) ** 2) * .30
    rf = np.clip(1 - np.abs((dx - dy * .55) - pas_ * .30) / (pas_ * .10), 0, 1) * eclat_ * (dy < pas_ * .7)
    rgb = rgb * (1 + ar + rf)[..., None]
    jt = np.clip((4.2 - b) / 2.0, 0, 1)[..., None]
    rgb = rgb * (1 - jt) + col(joint) * jt
    return vers8(np.clip(rgb * (1 + .04 * papier(h, w, 3))[..., None], 0, 1), np.ones((h, w), np.float32))


def _objet(w, h, couches, ax=.5, ay=.98):
    from .objets import _piler
    return _piler(w, h, couches, ax, ay)


@functools.lru_cache(maxsize=4)
def ustensiles(w=1300, h=560, c0="E08A4E", c1="7A3018", barre="3A1A12"):
    """Barre de cuisine : poêlons de cuivre, louche, fouet, spatule, écumoire. Accrochée en haut."""
    def tringle(d):
        d.c.rectangle(10, 34, w - 20, 12)
        d.plein()

    def poelon(x, r, L):
        def f(d):
            d.c.rectangle(x - 7, 40, 14, L)
            d.plein()
            d.rond(x, 40 + L + r * .9, r).plein()
        return f

    def creux(x, r, L):
        return lambda d: d.rond(x, 40 + L + r * .9, r * .80).plein()

    def louche(d):
        x = w * .40
        d.c.rectangle(x - 5, 40, 10, 270)
        d.plein()
        d.c.arc(x, 312, 44, 0, math.pi)
        d.plein()

    def spatule(d):
        x = w * .505
        d.c.rectangle(x - 5, 40, 10, 210)
        d.plein()
        d.ligne([(x - 30, 246), (x + 30, 246), (x + 36, 360), (x - 36, 360)], True).plein()

    def fentes(d):
        x = w * .505
        for q in (-18, 0, 18):
            d.c.rectangle(x + q - 4, 268, 8, 72)
            d.plein()

    def fouet(d):
        x = w * .60
        d.c.rectangle(x - 8, 40, 16, 130)
        d.plein()
        for q in (.25, .6, 1.0):
            d.courbe([(x - 3, 168), (x - 44 * q, 270), (x - 30 * q, 340), (x, 356), (x + 30 * q, 340), (x + 44 * q, 270), (x + 3, 168)]).trait(4.5)

    def ecumoire(d):
        x = w * .90
        d.c.rectangle(x - 5, 40, 10, 240)
        d.plein()
        d.rond(x, 320, 52).plein()

    def trous(d):
        x = w * .90
        for k in range(12):
            a, q = TAU * k / 8, 32 if k < 8 else 13
            d.rond(x + q * math.cos(a if k < 8 else TAU * k / 4), 320 + q * math.sin(a if k < 8 else TAU * k / 4), 6).plein()
    P = ((w * .10, 92, 150), (w * .265, 74, 120), (w * .755, 100, 165))
    C = [(tringle, barre, "1E0C08")]
    for x, r, L in P:
        C += [(poelon(x, r, L), c0, c1), (creux(x, r, L), melange(c1, c0, .35), melange(c1, "000000", .25), dict(ombre=None, relief=.3, bord=("FFD0A0", .25, 3)))]
    C += [(louche, melange(c0, "FFE0C0", .3), c1), (spatule, "C8A078", "6A4430"), (fentes, "2A120C", "2A120C", GRAVE), (fouet, "E0C8B0", "8A6650"), (ecumoire, melange(c0, "FFE0C0", .2), c1), (trous, "2A120C", "2A120C", GRAVE)]
    return _objet(w, h, C, .5, .07)


@functools.lru_cache(maxsize=4)
def etagere(w=1300, h=430, graine=3, bois=("8A4E2C", "4A2414")):
    """Étagère de bois : bocaux, bouteilles d'huile, bols, plante."""
    r = np.random.default_rng(graine)
    y = h * .84
    B_, x = [], 40.0
    while x < w - 120:
        g = r.choice(["bocal", "bouteille", "bol", "pot", "bocal"])
        L = dict(bocal=96, bouteille=60, bol=140, pot=104)[g] * r.uniform(.9, 1.12)
        B_.append((g, x + L / 2, L, r.uniform(.75, 1.1), int(r.integers(0, 6))))
        x += L + r.uniform(16, 60)
    teintes = (("E8A83C", "9A5A1A"), ("B8402A", "6A1C14"), ("7A9A4A", "3E5A24"), ("F0D8A8", "A8804A"), ("8A4A2A", "4A2212"), ("D8783A", "8A3A18"))

    def corps(genres, dedans=False):
        def f(d):
            for g, cx, L, k, c in B_:
                if g not in genres:
                    continue
                if g == "bocal":
                    hh = 150 * k
                    m = 10 if dedans else 0
                    if dedans:
                        d.c.rectangle(cx - L / 2 + m, y - hh * .72, L - 2 * m, hh * .72 - m)
                    else:
                        d.courbe([(cx - L / 2, y), (cx - L / 2, y - hh * .82), (cx - L * .38, y - hh), (cx + L * .38, y - hh), (cx + L / 2, y - hh * .82), (cx + L / 2, y)], True, .5)
                    d.plein()
                elif g == "bouteille":
                    hh = 230 * k
                    d.courbe([(cx - L / 2, y), (cx - L / 2, y - hh * .55), (cx - L * .16, y - hh * .74), (cx - L * .15, y - hh), (cx + L * .15, y - hh), (cx + L * .16, y - hh * .74), (cx + L / 2, y - hh * .55), (cx + L / 2, y)], True, .6).plein()
                elif g == "bol":
                    d.c.save()
                    d.c.translate(cx, y - 62 * k)
                    d.c.scale(L / 2, 62 * k)
                    d.c.arc(0, 0, 1, 0, math.pi)
                    d.c.restore()
                    d.plein()
                else:
                    d.ligne([(cx - L * .38, y), (cx - L / 2, y - 92 * k), (cx + L / 2, y - 92 * k), (cx + L * .38, y)], True).plein()
        return f

    def bouchons(d):
        for g, cx, L, k, c in B_:
            if g == "bocal":
                d.c.rectangle(cx - L * .42, y - 150 * k - 20, L * .84, 24)
            elif g == "bouteille":
                d.c.rectangle(cx - L * .15, y - 230 * k - 18, L * .30, 22)
        d.plein()

    def feuilles(d):
        for g, cx, L, k, c in B_:
            if g == "pot":
                V.buisson(d, cx, y - 88 * k, L * .62, 4 + c)

    def planche_(d):
        d.c.rectangle(0, y, w, 26)
        d.plein()
        for q in (.16, .84):
            d.ligne([(w * q - 12, y + 26), (w * q + 12, y + 26), (w * q + 5, h - 4), (w * q - 5, h - 4)], True).plein()
    C = [(feuilles, "7A9A54", "2E4A28"), (corps(("bocal",)), "F2DCC0", "B89878", dict(opaque=.55))]
    C += [((lambda d, q=q: [None for b in [None]] and _filtre(d, B_, q, y)), *teintes[q], dict(ombre=None, relief=.2, bord=None)) for q in range(6)]
    C += [(corps(("bouteille",)), "8AA05A", "2E4420"), (corps(("bol",)), "F0E0C8", "B08A68"), (corps(("pot",)), "C86A3E", "7A3018"), (bouchons, "C89A60", "6A3E20"), (planche_, *bois)]
    return _objet(w, h, C, .5, .84)


def _filtre(d, B_, q, y):
    for g, cx, L, k, c in B_:
        if g == "bocal" and c == q:
            d.c.rectangle(cx - L / 2 + 10, y - 150 * k * .72, L - 20, 150 * k * .72 - 8)
    d.plein()


@functools.lru_cache(maxsize=4)
def bois_table(w=1000, h=1000, c0="A8663A", c1="6A3820", lames=5, graine=6):
    """Plateau de bois vu de dessus : lames, veines, nœuds."""
    r = np.random.default_rng(graine)
    N.graine(graine)
    a = N.bruit(w, h, 1.3, 2.2, .0022, .022, .2, 5, .55, 0, .8)
    b = N.bruit(w, h, 4.1, 7.7, .010, .20, .6, 3, .5)
    N.graine(7)
    y = np.arange(h)
    l = (y * lames // h).astype(int)
    n = r.uniform(.82, 1.14, lames + 1)[l][:, None]
    ve = .5 + .5 * np.sin(a * 26 + l[:, None] * 2.1)
    g = np.clip(.5 + .5 * a, 0, 1)[..., None]
    rgb = (col(c0) * g + col(c1) * (1 - g)) * (n * (.84 + .20 * ve + .12 * b))[..., None]
    d = (y * lames / h) % 1.0 * h / lames
    j = np.exp(-(np.minimum(d, h / lames - d) / 2.6) ** 2)[:, None, None]
    rgb = rgb * (1 - .72 * j) * (1 + .05 * papier(h, w, 5))[..., None]
    return vers8(np.clip(rgb, 0, 1).astype(np.float32), np.ones((h, w), np.float32))


class Cuisine:
    """Fond de cuisine en profondeur : mur de carreaux, étagère, barre d'ustensiles, lampe. nuance : « chaud », « froid » ou « nuit »."""
    NUANCES = {"chaud": (("8A4430", "4E2018", "2E120E"), (1, 1, 1), "FFB868", .55), "froid": (("3E6A80", "1E3A50", "0E2030"), (.58, .78, .95), "BFE4F4", .42), "nuit": (("3A2C50", "1E1634", "100A20"), (.58, .52, .85), "FFB070", .40),
               "matin": (("D8A070", "A86A44", "6A3C28"), (1.08, 1.0, .92), "FFE8C0", .60)}

    def __init__(self, nuance="chaud", etagere_y=800, barre_y=330, flou_=2.4, lampe=(560, 250)):
        (a, b, j), self.te, self.lu, self.fl = self.NUANCES[nuance]
        self.lampe = lampe
        self.mur = Calque(floutex(carreaux(1500, 2300, 150, a, b, j), flou_ * .8), 540, 900, 6.5, ech=1.12)
        self.et = etagere(1300, 430)
        self.et = Calque(floutex(self.et.tex, flou_), 560, etagere_y, 4.6, ay=.5) if etagere_y else None
        u = ustensiles()
        self.us = Calque(floutex(u.tex, flou_ * .7), 540, barre_y, 3.4, ay=0) if barre_y is not None else None

    def poser(self, img, cam, t, teinte=(1, 1, 1), lum=1.0):
        k = np.asarray(self.te) * np.asarray(teinte)
        self.mur.poser(img, cam, teinte=tuple(k))
        if self.lampe:
            x, y, s = cam.point(*self.lampe, 5.0)
            halo(img, x, y + 330, 780, self.lu, self.fl * lum * (1 + .03 * math.sin(t * 7)))
        if self.et:
            self.et.poser(img, cam, teinte=tuple(k))
        if self.us:
            self.us.poser(img, cam, rot=.006 * math.sin(t * 1.1), teinte=tuple(k * .92))


# ================================================================ thermomètre
class Thermometre:
    """Grand thermomètre de cuisine : échelle de vmin à vmax, liquide rouge qui monte. (x, y) : centre de la réserve."""

    def __init__(self, h=880, vmin=0, vmax=200, pas_=20, larg=86, plaque=("F2E2C4", "C8A878"), liquide=("FF5A3A", "C01E1A")):
        self.h, self.v0, self.v1, self.L = h, vmin, vmax, larg
        w, H_ = int(larg * 4.2), int(h + larg * 5.2)
        self.w, self.H_ = w, H_
        x = self.x = w / 2
        self.yb = yb = H_ - larg * 2.05                                            # centre de la réserve
        self.y0, self.y1 = yb - larg * 1.25, yb - larg * 1.25 - h * .90             # hauteurs de vmin et vmax
        R, r = larg * .78, larg * .27

        def fond_(d):
            c = d.c
            q = larg * .55
            c.new_path()
            c.arc(x, self.y1 - larg * .55, larg * 1.35, math.pi, TAU)
            c.line_to(x + larg * 1.35, yb)
            c.arc(x, yb, larg * 1.35, 0, math.pi)
            c.close_path()
            d.plein()

        def tube(k):
            def f(d):
                d.c.rectangle(x - r * k, self.y1 - larg * .50, 2 * r * k, yb - self.y1 + larg * .5)
                d.plein()
                d.rond(x, self.y1 - larg * .50, r * k).plein()
                d.rond(x, yb, R * k + (r * (k - 1))).plein()
            return f

        def ticks(d):
            n = int((vmax - vmin) / pas_)
            for i in range(n * 2 + 1):
                y = mix(self.y0, self.y1, i / (n * 2))
                a = larg * (.42 if i % 2 == 0 else .24)
                for s in (-1, 1):
                    d.c.rectangle(x + s * larg * .42 if s > 0 else x - larg * .42 - a, y - (2.6 if i % 2 == 0 else 1.6), a, 5.2 if i % 2 == 0 else 3.2)
            d.plein()
        self.fond = sur(decoupe(masque(w, H_, fond_), *plaque, bord=("FFFFFF", .5, 4), ombre=(0, 14, 22, .55), relief=.22, grain=.06), decoupe(masque(w, H_, ticks), "4A2A1A", "4A2A1A", **PLAT),
                        decoupe(masque(w, H_, tube(1.22)), "B8A48A", "8A745A", ombre=None, relief=.3), decoupe(masque(w, H_, tube(1.0)), "2E2A34", "3E3A46", ombre=None, relief=.3, grain=.02))
        self.reserve = decoupe(masque(w, H_, lambda d: d.rond(x, yb, R * .86).plein()), *liquide, ombre=None, bord=("FFD0B0", .5, 3), relief=.3, lum=[(x - R * .3, yb - R * .3, R * .6, "FFC0A0", .5)])
        self.liq = decoupe(masque(w, H_, lambda d: (d.c.rectangle(x - r * .72, self.y1 - larg * .4, r * 1.44, yb - self.y1 + larg * .4), d.plein())), liquide[0], liquide[1], ombre=None, relief=0, bord=None, grain=.02)
        v = masque(w, H_, lambda d: (d.c.rectangle(x - r * .62, self.y1 - larg * .45, r * .30, yb - self.y1), d.plein(), d.c.arc(x, yb, R * .66, math.pi * 1.05, math.pi * 1.45), d.trait(R * .13)))
        self.verre = decoupe(flou(v, 1.2) * .55, "FFFFFF", "FFFFFF", ombre=None, relief=0, grain=0)

    def y(self, v):
        """Hauteur (texture) de la valeur v."""
        return mix(self.y0, self.y1, (v - self.v0) / (self.v1 - self.v0))

    def poser(self, img, x, y, v, t=0.0, ech=1.0, op=1.0, lueur=.5):
        """Renvoie une fonction valeur -> y à l'écran."""
        X, Y_ = x - self.x * ech, y - self.yb * ech
        M = [[ech, 0, X], [0, ech, Y_]]
        N.poser(img, self.fond, M, op)
        yv = Y_ + self.y(v) * ech
        if lueur:
            halo(img, x, y, self.L * 2.6 * ech, "FF5A30", lueur * op)
        N.poser(img, self.liq, M, op, ymin=yv)
        N.poser(img, self.reserve, M, op)
        if lueur:
            halo(img, x, yv, self.L * 1.1 * ech, "FF9A60", lueur * .9 * op)
        N.poser(img, self.verre, M, op)
        return lambda q: Y_ + self.y(q) * ech


# ================================================================ molécules (schémas)
ATOMES = {"C": (("6A6E7C", "3A3C48"), .34), "O": (("F0503C", "A82018"), .32), "N": (("5A8CF0", "2646A8"), .32), "S": (("FFD84A", "D8941A"), .40), "H": (("FFFFFF", "C8CCD8"), .20), "R": (("6CC87A", "2E7A44"), .38)}


@functools.lru_cache(maxsize=24)
def molecule(atomes, liens, r=70, lien="E8DCC8", bord="FFFFFF"):
    """Schéma d'une molécule : atomes = ((x, y, genre), …) en unités de liaison ; liens = ((i, j, ordre), …). Papier découpé, atomes en relief."""
    P = np.array([(a[0], a[1]) for a in atomes], float)
    m = .75
    x0, y0 = P.min(0) - m
    w, h = ((P.max(0) + m - (x0, y0)) * r).astype(int) + 8
    X = (P - (x0, y0)) * r

    def traits(d):
        for i, j, o in liens:
            (xa, ya), (xb, yb) = X[i], X[j]
            L = math.hypot(xb - xa, yb - ya)
            nx, ny = -(yb - ya) / L, (xb - xa) / L
            for k in range(o):
                e = (k - (o - 1) / 2) * r * .20
                d.ligne([(xa + nx * e, ya + ny * e), (xb + nx * e, yb + ny * e)]).trait(r * (.12 if o == 1 else .085))
    t = decoupe(masque(w, h, traits), lien, melange(lien, "8A7A66", .5), ombre=(0, 5, 7, .45), relief=.3, bord=(bord, .4, 2))
    for g, ((a, b), q) in ATOMES.items():
        I = [k for k, c in enumerate(atomes) if c[2] == g]
        if I:
            t = sur(t, decoupe(masque(w, h, lambda d: [d.rond(*X[k], r * q).plein() for k in I]), a, b, ombre=(0, 6, 9, .5), relief=.25, bord=(bord, .5, 3),
                               lum=[(X[k][0] - r * q * .3, X[k][1] - r * q * .35, r * q * .5, "FFFFFF", .34) for k in I]))
    return t


def _anneau(n=6, r=1.0, a0=-math.pi / 2):
    return [(r * math.cos(a0 + TAU * k / n), r * math.sin(a0 + TAU * k / n)) for k in range(n)]


def sucre(r=70):
    """Un sucre (glucose, forme cyclique) : cycle de 5 carbones et 1 oxygène ; hydrogènes omis."""
    c = _anneau(6, 1.0, -math.pi / 6)
    at = [(x, y, "O" if k == 0 else "C") for k, (x, y) in enumerate(c)]
    li = [(k, (k + 1) % 6, 1) for k in range(6)]
    for k in (1, 2, 3, 4):                                                          # quatre OH
        x, y = c[k]
        at.append((x * 1.95, y * 1.95, "O"))
        li.append((k, len(at) - 1, 1))
    x, y = c[5]                                                                     # CH2-OH
    at += [(x * 1.95, y * 1.95, "C"), (x * 1.95 + .85, y * 1.95 - .45, "O")]
    li += [(5, len(at) - 2, 1), (len(at) - 2, len(at) - 1, 1)]
    return molecule(tuple(at), tuple(li), r)


def acide_amine(r=70):
    """Un acide aminé (forme générale) : azote, carbone central, groupe acide ; en vert, la partie qui change d'un acide aminé à l'autre."""
    return molecule(((0, 0, "C"), (-.95, .35, "N"), (.95, .30, "C"), (1.35, 1.15, "O"), (1.70, -.35, "O"), (0, -1.05, "R")), ((0, 1, 1), (0, 2, 1), (2, 3, 2), (2, 4, 1), (0, 5, 1)), r)


# ================================================================ rubans d'arômes
def ruban(img, pts, ep, c0, c1, op=1.0, pli=.5, t=0.0):
    """Ruban de papier le long d'une courbe (épaisseur ep), dont la largeur respire : un arôme qu'on suit des yeux."""
    p = np.asarray(pts, float)
    n = len(p)
    if n < 4 or op <= .01:
        return
    u = np.linspace(0, 1, n)
    d = np.gradient(p, axis=0)
    L = np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6
    no = np.stack([-d[:, 1], d[:, 0]], 1) / L
    e = ep * np.sin(math.pi * np.clip(u * .97 + .015, 0, 1)) ** .6 * (1 - pli * .5 + pli * .5 * np.cos(u * 14 - t * 2.4))
    A, B_ = p + no * e[:, None] / 2, p - no * e[:, None] / 2
    x0, y0 = np.floor(np.minimum(A, B_).min(0) - 14).astype(int)
    x1, y1 = np.ceil(np.maximum(A, B_).max(0) + 24).astype(int)
    x0, y0, x1, y1 = max(x0, -40), max(y0, -40), min(x1, W + 40), min(y1, H + 40)
    if x1 - x0 < 4 or y1 - y0 < 4:
        return
    q = Dessin((x1 - x0) // 2 + 1, (y1 - y0) // 2 + 1)
    q.ligne(np.concatenate([(A - (x0, y0)) / 2, ((B_ - (x0, y0)) / 2)[::-1]]), True).plein()
    m = q.alpha()
    tex = decoupe(m, c0, c1, bord=("FFFFFF", .55, 2), ombre=(0, 3, 5, .30), relief=.18, grain=.04)
    N.poser(img, tex, [[2, 0, x0], [0, 2, y0]], op)


# ================================================================ eau
def couronne(img, x, y, v, larg=420, haut=460, c0="E8FCFF", c1="5AB4CA", n=11, graine=1, duree=.62):
    """Gerbe d'éclaboussure en papier, v secondes après l'impact : une couronne de langues d'eau et ses gouttes."""
    if v < 0 or v > duree * 1.6:
        return
    u = sat(v / duree)
    r = np.random.default_rng(graine)
    w, h = int(larg * 2.6 / 2), int(haut * 1.5 / 2)
    d = Dessin(w, h)
    c = d.c
    yb = h - larg * .10
    for rang, (k, e, dy) in enumerate(((1.0, 1.0, -.05), (.80, .72, .08))):
        for j in range(n):
            q = (j + .5) / n * 2 - 1
            hh = h * .80 * e * math.sin(math.pi * min(u * (1.02 + .25 * r.uniform()), 1)) ** .8 * (.45 + .55 * r.uniform()) * (1 - .25 * abs(q))
            by = yb + dy * larg * .5 + larg * .055 * (1 - q * q) * (1 if rang else -1)
            bx = w / 2 + q * w * .20 * k * (.65 + .6 * u)
            tx = bx + q * w * .22 * k * (.25 + 1.1 * u) + r.normal(0, w * .012)
            L = w * .024 * (1.15 - .5 * u) * r.uniform(.7, 1.3)
            ty = by - hh
            c.move_to(bx - L * 1.8, by + 5)
            c.curve_to(bx - L * .8, by - hh * .30, tx - L * .5, ty + hh * .35, tx - L * .1, ty)
            c.curve_to(tx + L * .8, ty + hh * .30, bx + L * 1.1, by - hh * .30, bx + L * 1.8, by + 5)
            c.close_path()
            d.rond(tx, ty - L * .4, L * (.9 + .5 * u))
    d.plein()
    for j in range(22):
        q, k = r.uniform(-1, 1), r.uniform(.5, 1.25)
        X = w / 2 + q * w * .44 * u ** .7
        Y_ = yb - h * .98 * k * (u * 2.0 - 1.35 * u * u) * (1 - .35 * abs(q))
        d.rond(X, Y_, max(w * .010 * r.uniform(.4, 1.6) * (1 - .4 * u), .8)).plein()
    t = decoupe(d.alpha(), c0, c1, bord=("FFFFFF", .7, 2), ombre=(0, 4, 7, .30), relief=.2, y0=0, y1=h)
    N.poser(img, t, [[2, 0, x - w], [0, 2, y - 2 * yb]], 1 - pas(.85, 1.5, v / duree))


@functools.lru_cache(maxsize=6)
def _nappe_eau(w, h, c0, c1, graine, amp, ecume, op=1.0):
    x = np.arange(w)
    y = 60 + amp * (.6 * np.sin(x / 105.0 + graine) + .4 * np.sin(x / 47.0 + 2.1 * graine)) + 5 * V.bruit1(w, graine, 26, 3)
    d = Dessin(w, h)
    d.ligne(np.vstack([np.column_stack([x, y]), [(w, h), (0, h)]]), True).plein()
    return decoupe(d.alpha() * op, c0, c1, bord=(ecume, .95, 5), ombre=(0, -7, 14, .30), y0=20, y1=h)


class DansLEau:
    """L'intérieur d'une casserole vue sous l'eau : parois de cuivre, lumière qui descend de la surface, fond chauffé, bulles à toutes les profondeurs.
    fond(img, cam, t) puis devant(img, cam, t) ; l'objet plongé se pose entre les deux."""

    def __init__(self, surface=250, graine=1, chaud=.8, n=110, parois=True):
        self.ys, self.ch = surface, chaud
        self.fd = fond([(0, "BFEFF2"), (.16, "6CC4D2"), (.42, "2A8AA6"), (.72, "14566E"), (.92, "2A3A46"), (1, "6A3A2A")])
        N.graine(graine + 20)
        a = N.bruit(W // 4, H // 4, 2, 7, .016, .004, .3, 4, .55, 0, 1.0)
        N.graine(7)
        N.ajouter(self.fd, (np.clip(a * 1.6 + .10, 0, 1) ** 1.5 * np.linspace(1, .1, H // 4, dtype=np.float32)[:, None])[..., None] * col("BFF4F4"), .42, True)
        self.bu = Bulles(n, graine, y=(surface + 10, H + 60))
        self.su = [Calque(_nappe_eau(1700, 420, *c, 3 + k, 12 + 5 * k, "FFFFFF", .85), 540, surface - 40 - 34 * k, 2.6 - .5 * k, ax=.5, ay=60 / 420) for k, c in enumerate((("DDF8FA", "9ADCE4"), ("C2EEF2", "7ACCD8")))]
        self.pa = None
        if parois:
            w = 330
            d = Dessin(w, 2300)
            y = np.linspace(0, 2300, 60)
            xx = 190 + 46 * ((y - 1000) / 1100) ** 2
            d.ligne(np.vstack([np.column_stack([xx, y]), [(0, 2300), (0, 0)]]), True).plein()
            t = grain_matiere(decoupe(d.alpha(), "D8824E", "6A2E1C", bord=("FFE0B8", .8, 5), ombre=(14, 0, 22, .55), relief=.2, grain=.08), .14, .01, 5)
            self.pa = [(Calque(t, -70, 960, 1.05, ax=0), 1), (Calque(t, W + 70, 960, 1.05, ax=0), -1)]
        self.po = None

    def fond(self, img_ou_none, cam, t, lum=1.0):
        img = self.fd * lum if lum != 1 else self.fd.copy()
        from . import decors as D
        for k in range(5):
            x = 90 + 235 * k + 40 * math.sin(t * .5 + k)
            D.faisceau(img, x, self.ys - 60, x + 130 * math.sin(t * .23 + 2 * k), 1650, 50, 190, "D8FBFA", .30 * (.6 + .4 * math.sin(t * .9 + 1.7 * k)), t, k)
        if self.ch:
            halo(img, 540, H + 40, 760, "FF7A30", .62 * self.ch * (1 + .06 * math.sin(t * 9)))
        for k, c in enumerate(self.su):
            c.poser(img, cam, dx=(60 if k else -50) * math.sin(t * .8 + k), dy=10 * math.sin(t * 1.9 + 2 * k), sy=-1)
        self.bu.poser(img, cam, t, 1, zmin=1.35)
        return img

    def devant(self, img, cam, t, force=1.0):
        self.bu.poser(img, cam, t, force, zmax=1.35)
        if self.pa:
            for c, s in self.pa:
                c.poser(img, cam, sx=s)


# ================================================================ gros plan de viande
@functools.lru_cache(maxsize=4)
def chair(cuisson="cru", w=1500, h=1800, graine=3):
    """La surface de la viande en très gros plan : fibres, rivières de gras, gouttes de jus (crue) ou croûte craquelée (saisie)."""
    m, g, ve, _, ta = CUISSONS[cuisson]
    N.graine(graine)
    a = N.bruit(w, h, 1, 3, .0016, .0024, .2, 5, .55, 0, 1.1)
    b = N.bruit(w, h, 7, 2, .012, .060, .5, 4, .55, 0, .4)
    f = N.bruit(w, h, 3, 9, .0030, .0038, .9, 4, .5, 1, .9)
    N.graine(7)
    fib = .5 + .5 * np.sin((np.arange(h)[:, None] * .11 + a * 34))
    k = np.clip(.5 + .7 * a, 0, 1)[..., None]
    rgb = (col(m[0]) * k + col(m[1]) * (1 - k)) * (.72 + .36 * fib ** .8 + .20 * b)[..., None]
    q = np.clip((f - .70) / .06, 0, 1) * np.clip((a + .45) * 4, 0, 1)
    q2 = flou(q.astype(np.float32), 2.0)
    e = np.roll(q2, 3, 0) - np.roll(q2, -3, 0)
    rgb = rgb * (1 - q[..., None]) + (col(ve) * (.88 + .12 * fib[..., None])) * q[..., None]
    rgb = rgb * (1 - .9 * np.clip(e, -1, 1))[..., None]
    if ta:
        n = N.bruit(w, h, 5, 5, .010, .010, .4, 5, .55, 0, 1.0)
        c = np.clip((n - .02) * 3, 0, 1)[..., None]
        rgb = rgb * (1 - .72 * c) + col("2A0E04") * .72 * c
        d = np.clip((N.bruit(w, h, 8, 1, .022, .022, .8, 4, .5) - .22) * 4, 0, 1)[..., None]
        rgb = rgb * (1 - .55 * d) + col("F09A48") * .55 * d
    rgb = rgb * (1 + .06 * papier(h, w, 3))[..., None]
    t = vers8(np.clip(rgb, 0, 1).astype(np.float32), np.ones((h, w), np.float32))
    if not ta and cuisson == "cru":
        r = np.random.default_rng(graine)
        P = [(r.uniform(30, w - 30), r.uniform(30, h - 30), r.uniform(5, 26) * r.uniform(.5, 1)) for _ in range(230)]
        d = masque(w, h, lambda d: [d.rond(x, y, q).plein() for x, y, q in P])
        t = sur(t, decoupe(d * .42, "FFC0B0", "8A1A20", ombre=(3, 5, 6, .6), relief=.5, bord=("FFFFFF", .8, 2.5), grain=0),
                decoupe(masque(w, h, lambda d: [d.rond(x - q * .32, y - q * .36, q * .20).plein() for x, y, q in P]), "FFFFFF", "FFFFFF", ombre=None, relief=0, grain=0))
    return t


# ================================================================ gestes et accessoires
@functools.lru_cache(maxsize=2)
def essuie_tout(w=820, h=760):
    """Feuille de papier absorbant : gaufrage en losanges, bord dentelé."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (x + y) / 58, (x - y) / 58
    g = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
    c = np.hypot(((x + y) / 58) % 1 - .5, ((x - y) / 58) % 1 - .5)
    rgb = np.empty((h, w, 3), np.float32)
    rgb[:] = col("FBF6EC")
    rgb *= (1 - .15 * np.exp(-(g / .045) ** 2) + .05 * np.exp(-(c / .20) ** 2))[..., None] * (1 + .035 * papier(h, w, 3))[..., None]

    def bord_(d):
        n = 41
        d.ligne([(14 + (w - 28) * k / (n - 1), 14 + (7 if k % 2 else 0)) for k in range(n)] + [(w - 14, 14 + (h - 28) * k / 38) for k in range(39)] +
                [(w - 14 - (w - 28) * k / (n - 1), h - 14 - (7 if k % 2 else 0)) for k in range(n)] + [(14, h - 14 - (h - 28) * k / 38) for k in range(39)], True).plein()
    m = masque(w, h, bord_)
    return vers8(np.clip(rgb, 0, 1), m)


@functools.lru_cache(maxsize=4)
def sablier(h=700, bois=("A8663A", "5A2E18")):
    """Sablier de cuisine (sans le sable, animé à part) : (texture arrière, texture verre, géométrie)."""
    w = int(h * .62)
    x, X = w / 2, lambda u: w / 2 + u * h
    Y_ = lambda v: h * (1 - v)

    def verre(d):
        d.courbe([(X(-.17), Y_(.90)), (X(-.19), Y_(.76)), (X(-.13), Y_(.60)), (X(-.016), Y_(.50)), (X(-.13), Y_(.40)), (X(-.19), Y_(.24)), (X(-.17), Y_(.10)),
                  (X(.17), Y_(.10)), (X(.19), Y_(.24)), (X(.13), Y_(.40)), (X(.016), Y_(.50)), (X(.13), Y_(.60)), (X(.19), Y_(.76)), (X(.17), Y_(.90))], True, .8).plein()

    def montants(d):
        for s in (-1, 1):
            d.ligne([(X(s * .235), Y_(.05)), (X(s * .235), Y_(.95))]).trait(h * .026)

    def socles(d):
        for a, b in ((.02, .095), (.905, .98)):
            d.c.rectangle(X(-.29), Y_(b), h * .58, h * (b - a))
            d.plein()
    v = masque(w, h, verre)
    ar = sur(decoupe(masque(w, h, montants), *bois, bord=("FFE0B0", .5, 3)), decoupe(v * .34, "E8FBFF", "8AC4D4", ombre=None, relief=.1, grain=.02))
    av = sur(decoupe(np.clip(v - flou(np.minimum(np.roll(v, 5, 1), np.roll(v, -5, 1)), 1), 0, 1) * .8, "FFFFFF", "D8F4FA", ombre=None, relief=0, grain=0),
             decoupe(masque(w, h, lambda d: [d.courbe([(X(-.145), Y_(b + .22)), (X(-.16), Y_(b + .12)), (X(-.13), Y_(b + .03))]).trait(h * .012) for b in (.60, .12)]) * .7, "FFFFFF", "FFFFFF", ombre=None, relief=0, grain=0),
             decoupe(masque(w, h, socles), *bois, bord=("FFE0B0", .5, 3)))
    return ar, av, v


class Sablier:
    """Sablier dont le sable s'écoule : avancement 0..1. lent=True : les grains tombent un à un."""

    def __init__(self, h=700, sable=("FFD88A", "D8923A")):
        self.h, (self.ar, self.av, self.v) = h, sablier(h)
        self.w = self.ar.shape[1]
        self.sa = sable

    def poser(self, img, x, y, u, t, ech=1.0, rot=0.0, lent=False):
        h, w = self.h, self.w
        d = Dessin(w // 2, h // 2)
        Y_ = lambda v: h * (1 - v)
        a = mix(.80, .52, u)
        d.courbe([(0, Y_(a)), (w * .5, Y_(a - .045 * (1 - u))), (w, Y_(a))]).ligne([(w, Y_(a)), (w, Y_(.50)), (0, Y_(.50))])
        d = Dessin(w // 2, h // 2)
        d.ligne([(0, Y_(a) / 2), (w * .25, Y_(a - .05 * (1 - u)) / 2), (w / 2, Y_(a) / 2), (w / 2, Y_(.50) / 2), (0, Y_(.50) / 2)], True).plein()
        b = mix(.115, .32, u)
        d.courbe([(-10, Y_(.10) / 2), (w * .10, Y_(.10 + (b - .10) * .35) / 2), (w * .25, Y_(b) / 2), (w * .40, Y_(.10 + (b - .10) * .35) / 2), (w / 2 + 10, Y_(.10) / 2)], True).plein()
        m = cv2.resize(d.alpha(), (w, h)) * (self.v > .5)
        s = decoupe(m, *self.sa, ombre=None, relief=.2, grain=.10, bord=("FFF6D0", .5, 2), y0=0, y1=h)
        poser_libre(img, self.ar, x, y, ech, rot)
        poser_libre(img, s, x, y, ech, rot)
        c, n = math.cos(rot) * ech, math.sin(rot) * ech
        if lent:
            q = (t * 1.15) % 1.0
            yy = mix(Y_(.50), Y_(b), q ** 2) - h / 2
            N.semer(img, np.array([[x - n * yy, y + c * yy, 6.5 * ech, *col(self.sa[0]), 1]]), 2)
        else:
            r = np.random.default_rng(int(t * 30))
            q = r.uniform(0, 1, 40)
            yy = mix(Y_(.50), Y_(b), q) - h / 2
            N.semer(img, np.column_stack([x - n * yy + r.normal(0, 2.4, 40), y + c * yy, r.uniform(1.4, 3.0, 40) * ech, np.tile(col(self.sa[0]), (40, 1)), np.full(40, .95)]), 2)
        poser_libre(img, self.av, x, y, ech, rot)


# ================================================================ laboratoire d'autrefois
@functools.lru_cache(maxsize=8)
def ballon(h=420, genre="ballon", liquide=("F2A43A", "A8481A"), niveau=.42, verre="DDF4F2"):
    """Verrerie de laboratoire : « ballon », « erlen », « cornue » ou « flacon ». (ax, ay) au pied."""
    w = h * (1.25 if genre == "cornue" else .85)
    X, Y_ = lambda u: w / 2 + u * h, lambda v: h * .97 - v * h * .94

    def forme(d):
        if genre == "ballon":
            d.rond(X(0), Y_(.29), h * .27).plein()
            d.ligne([(X(-.062), Y_(.50)), (X(-.055), Y_(.96)), (X(-.085), Y_(1.0)), (X(.085), Y_(1.0)), (X(.055), Y_(.96)), (X(.062), Y_(.50))], True).plein()
        elif genre == "erlen":
            d.courbe([(X(-.33), Y_(.03)), (X(-.30), Y_(.14)), (X(-.07), Y_(.68)), (X(-.062), Y_(.96)), (X(-.09), Y_(1.0)), (X(.09), Y_(1.0)), (X(.062), Y_(.96)), (X(.07), Y_(.68)), (X(.30), Y_(.14)), (X(.33), Y_(.03)), (X(0), Y_(0))], True, .55).plein()
        elif genre == "cornue":
            d.rond(X(-.22), Y_(.32), h * .28).plein()
            d.courbe([(X(-.44), Y_(.48)), (X(-.30), Y_(.74)), (X(0), Y_(.80)), (X(.62), Y_(.42)), (X(.60), Y_(.36)), (X(.10), Y_(.58)), (X(.02), Y_(.46))], True, .8).plein()
        else:
            d.ligne([(X(-.22), Y_(0)), (X(-.22), Y_(.62)), (X(-.09), Y_(.74)), (X(-.09), Y_(.90)), (X(.09), Y_(.90)), (X(.09), Y_(.74)), (X(.22), Y_(.62)), (X(.22), Y_(0))], True).plein()
    W_, H_ = int(w), int(h * 1.02)
    v = masque(W_, H_, forme)
    yl = int(Y_(niveau))
    l = v.copy()
    l[:yl] = 0
    l = np.minimum(l, flou(np.minimum(np.minimum(np.roll(v, 7, 1), np.roll(v, -7, 1)), np.roll(v, -7, 0)), 1.5))
    t = decoupe(v * .30, verre, melange(verre, "5A8A9A", .5), ombre=(0, 8, 12, .35), relief=.1, grain=.02)
    t = sur(t, decoupe(l * .93, *liquide, ombre=None, relief=.25, bord=("FFF0C0", .7, 4), grain=.05, lum=[(X(-.08), Y_(.22), h * .16, "FFE8A0", .35)]))
    bo = np.clip(v - flou(np.minimum(np.minimum(np.roll(v, 4, 1), np.roll(v, -4, 1)), np.minimum(np.roll(v, 4, 0), np.roll(v, -4, 0))), .8), 0, 1)
    t = sur(t, decoupe(bo * .85, "FFFFFF", verre, ombre=None, relief=0, grain=0))
    cx, q = (X(-.22), .20) if genre == "cornue" else (X(0), .19)
    if genre in ("ballon", "cornue"):
        t = sur(t, decoupe(masque(W_, H_, lambda d: (d.c.arc(cx, Y_(.30), h * q, math.pi * 1.05, math.pi * 1.45), d.trait(h * .022))) * .8, "FFFFFF", "FFFFFF", ombre=None, relief=0, grain=0))
    from .objets import Objet
    return Objet(t, .5, .97 / 1.02)


# ================================================================ ce que la réaction dore : pain, frites, café
@functools.lru_cache(maxsize=4)
def miche(L=560, graine=2):
    """Miche de pain : croûte dorée, grignes, farine."""
    w, h = int(L * 1.1), int(L * .66)
    X, Y_ = lambda u: w / 2 + u * L, lambda v: h * .94 - v * L

    def corps(d):
        d.courbe([(X(-.49), Y_(.14)), (X(-.44), Y_(.34)), (X(-.24), Y_(.48)), (X(0), Y_(.52)), (X(.25), Y_(.48)), (X(.44), Y_(.34)), (X(.49), Y_(.14)), (X(.38), Y_(.01)), (X(0), Y_(-.01)), (X(-.38), Y_(.01))], True).plein()
    t = decoupe(masque(w, h, corps), "D88A3E", "7A3614", ombre=(0, 10, 16, .5), bord=("FFE0A0", .6, 5), relief=.3, lum=[(X(-.10), Y_(.40), L * .30, "FFC870", .30)])
    t = grain_matiere(t, .45, .018, graine + 3, "5A2208", .14)

    def grignes(d):
        for u in (-.27, -.09, .09, .27):
            d.courbe([(X(u - .07), Y_(.19 - .10 * u * u)), (X(u - .005), Y_(.33 - .3 * u * u)), (X(u + .085), Y_(.455 - .55 * u * u)), (X(u + .055), Y_(.32 - .3 * u * u)), (X(u - .03), Y_(.18 - .10 * u * u))], True).plein()
    t = sur(t, decoupe(masque(w, h, grignes), "FFE6B4", "E8B066", ombre=(0, 4, 6, .55), relief=.35, bord=("FFFFFF", .4, 3)))
    r = np.random.default_rng(graine)
    f = masque(w, h, lambda d: [d.rond(X(r.normal(0, .20)), Y_(.36 + r.normal(0, .06)), L * r.uniform(.001, .004)).plein() for _ in range(240)])
    from .objets import Objet
    return Objet(sur(t, decoupe(f * .8, "FFF6E4", "FFF6E4", ombre=None, relief=0)), .5, .94)


@functools.lru_cache(maxsize=2)
def cornet(h=520, graine=4):
    """Cornet de frites dorées."""
    w = int(h * .95)
    X, Y_ = lambda u: w / 2 + u * h, lambda v: h * .98 - v * h * .96
    r = np.random.default_rng(graine)
    F_ = [(r.uniform(-.24, .24), r.uniform(.70, 1.0), r.normal(0, .16)) for _ in range(17)]

    def frites(k0, k1):
        def f(d):
            for u, v, a in F_[k0:k1]:
                d.ligne([(X(u * .8), Y_(.40)), (X(u * 1.25 + a * .5), Y_(v))]).trait(h * .058)
        return f

    def papier_(d):
        d.ligne([(X(-.30), Y_(.62)), (X(-.14), Y_(.655)), (X(.02), Y_(.61)), (X(.17), Y_(.66)), (X(.30), Y_(.60)), (X(.055), Y_(0)), (X(-.055), Y_(0))], True).plein()

    def raies(d):
        for q in (-.20, -.07, .06, .19):
            d.ligne([(X(q), Y_(.62)), (X(q * .18), Y_(.01))]).trait(h * .030)
    k = dict(ombre=(0, 5, 7, .5), relief=.35, bord=("FFF4C0", .6, 3))
    t = _objet(w, h, [(frites(0, 6), "E8A83A", "B8681E", k), (frites(6, 12), "FFC85A", "D88A2A", k), (frites(12, 17), "FFD878", "E89A34", k), (papier_, "F6EBD6", "D0B48C"), (raies, "C8402C", "8A2018", dict(ombre=None, relief=.1, bord=None))], .5, .98)
    return t


@functools.lru_cache(maxsize=6)
def grain_cafe(R=46, c0="9A5A30", c1="3E1C0C"):
    """Grain de café torréfié."""
    w = int(R * 2.4)
    x = w / 2
    t = decoupe(masque(w, w, lambda d: d.rond(x, x, R, R * .70).plein()), c0, c1, ombre=(0, 5, 7, .5), relief=.4, bord=("FFC890", .5, 3), lum=[(x - R * .3, x - R * .25, R * .5, "FFB878", .30)])
    return sur(t, decoupe(masque(w, w, lambda d: d.courbe([(x - R * .92, x + R * .05), (x - R * .4, x - R * .14), (x + R * .1, x + R * .12), (x + R * .92, x - R * .05)]).trait(R * .13)), "2A1006", "2A1006", ombre=None, relief=.5))


@functools.lru_cache(maxsize=2)
def tasse(h=300):
    """Tasse de café fumante et sa soucoupe."""
    w = int(h * 1.75)
    X, Y_ = lambda u: w / 2 + u * h, lambda v: h * .95 - v * h * .9
    return _objet(w, h, [(lambda d: d.rond(X(0), Y_(.05), h * .72, h * .085).plein(), "F6E8D0", "C8A888"), (lambda d: (d.c.arc(X(.47), Y_(.56), h * .15, -1.6, 1.7), d.trait(h * .055)), "F0DEC2", "B8987A"),
                         (lambda d: (d.courbe([(X(-.46), Y_(.88)), (X(-.44), Y_(.50)), (X(-.24), Y_(.12)), (X(.24), Y_(.12)), (X(.44), Y_(.50)), (X(.46), Y_(.88))], False, .8), d.c.close_path(), d.plein()), "FBF0DC", "C8A684"),
                         (lambda d: d.rond(X(0), Y_(.88), h * .46, h * .085).plein(), "E8D4B4", "C0A07C", dict(ombre=None)), (lambda d: d.rond(X(0), Y_(.865), h * .40, h * .062).plein(), "7A4422", "3A1A0A", dict(ombre=None, bord=("F0B070", .8, 3)))], .5, .95)


# ================================================================ oignon
@functools.lru_cache(maxsize=6)
def oignon(R=300, graine=1, pelure=("E8A04A", "8A3E16")):
    """Oignon entier : pelure cuivrée nervurée, racines, tige sèche."""
    w, h = int(R * 2.3), int(R * 2.9)
    x, y = w / 2, h * .57
    r = np.random.default_rng(graine)

    def contour(k=1.0):
        return [(x - R * .10 * k, y - R * 1.06), (x - R * .34 * k, y - R * .84), (x - R * .86 * k, y - R * .42), (x - R * 1.0 * k, y + R * .10), (x - R * .78 * k, y + R * .60), (x - R * .30 * k, y + R * .86),
                (x + R * .30 * k, y + R * .86), (x + R * .78 * k, y + R * .60), (x + R * 1.0 * k, y + R * .10), (x + R * .86 * k, y - R * .42), (x + R * .34 * k, y - R * .84), (x + R * .10 * k, y - R * 1.06)]

    def tige(d):
        for q in (-.10, -.02, .07, .13):
            d.courbe([(x + q * R * .8, y - R * .95), (x + q * R * 1.4, y - R * 1.25), (x + q * R * 3.2, y - R * r.uniform(1.42, 1.62))]).trait(R * .085)

    def racines(d):
        for k in range(17):
            u = -.22 + .44 * k / 16
            d.courbe([(x + u * R, y + R * .83), (x + u * R * 1.5, y + R * 1.0), (x + u * R * 1.9 + r.normal(0, R * .04), y + R * r.uniform(1.06, 1.24))]).trait(R * .020)
    a = decoupe(masque(w, h, racines), "D8B488", "7A5636", ombre=(0, 4, 5, .4))
    a = sur(a, decoupe(masque(w, h, tige), "D8A868", "8A5426", ombre=(0, 4, 6, .4), bord=("FFE8C0", .4, 3)))
    a = sur(a, decoupe(masque(w, h, lambda d: d.courbe(contour(), True).plein()), *pelure, ombre=(0, 10, 16, .5), bord=("FFE8B8", .6, 6), relief=.3, lum=[(x - R * .35, y - R * .30, R * .62, "FFD890", .42)]))
    m = masque(w, h, lambda d: d.courbe(contour(.985), True).plein())

    def nervures(d):
        for k in range(-7, 8):
            q = math.sin(k / 7.6 * math.pi / 2)
            d.courbe([(x + q * R * .10, y - R * 1.02), (x + q * R * .50, y - R * .72), (x + q * R * .97, y - R * .10), (x + q * R * .90, y + R * .42), (x + q * R * .30, y + R * .84)]).trait(R * (.016 if k % 2 else .026))
    a = sur(a, decoupe(masque(w, h, nervures) * m * .75, "7A3412", "5A220A", ombre=None, relief=.4))
    n = np.minimum(masque(w, h, lambda d: d.courbe([(x + R * .30, y - R * .86), (x + R * .84, y - R * .40), (x + R * .97, y + R * .10), (x + R * .72, y + R * .62), (x + R * .62, y + R * .20), (x + R * .52, y - R * .34)], True).plein()), m)
    a = sur(a, decoupe(n * .35, "5A1E08", "3A1206", ombre=None, relief=0))
    from .objets import Objet
    return Objet(grain_matiere(a, .10, .014, 5), .5, (y + R * .88) / h)


@functools.lru_cache(maxsize=6)
def demi_oignon(R=300, graine=1, chair=("FFFDF2", "E8E8C0"), anneaux=9):
    """Oignon coupé en deux, vu de face : couches concentriques, cœur, bord de pelure."""
    w, h = int(R * 2.3), int(R * 2.5)
    x, y = w / 2, h * .50

    def contour(k, dy=0.0):
        P = [(-.09, -1.02), (-.36, -.84), (-.84, -.42), (-1.0, .08), (-.78, .58), (-.30, .84), (.30, .84), (.78, .58), (1.0, .08), (.84, -.42), (.36, -.84), (.09, -1.02)]
        return [(x + a * R * k, y + (b * k + dy) * R) for a, b in P]
    t = decoupe(masque(w, h, lambda d: d.courbe(contour(1.0), True).plein()), "E8A04A", "8A3E16", ombre=(0, 10, 16, .5), bord=("FFE8B8", .6, 5), relief=.3)
    for k in range(anneaux):
        u = 1 - .035 - k / anneaux * .90
        q = k / (anneaux - 1)
        c = (melange(chair[0], "D8E8A0", .10 + .45 * q), melange(chair[1], "A8C860", .10 + .55 * q))
        t = sur(t, decoupe(masque(w, h, lambda d: d.courbe(contour(u, .02 * q), True).plein()), c[0], c[1], ombre=(0, 5, 7, .42), bord=("FFFFFF", .75, 4), relief=.22, grain=.03))
    t = sur(t, decoupe(masque(w, h, lambda d: d.courbe([(x - R * .16, y + R * .84), (x - R * .07, y + R * .62), (x, y + R * .56), (x + R * .07, y + R * .62), (x + R * .16, y + R * .84)], True).plein()), "D8C090", "9A7A4A", ombre=None, relief=.3))
    from .objets import Objet
    return Objet(t, .5, .5)


# ================================================================ fourneau, bouffées, brunissement
@functools.lru_cache(maxsize=2)
def _fourneau(w=1400, h=460):
    def plaque(d):
        d.courbe([(0, 40), (w * .5, 26), (w, 40)]).ligne([(w, 40), (w, h), (0, h)])
        d.c.rectangle(0, 34, w, h)
        d.plein()

    def rebord(d):
        d.c.rectangle(0, 30, w, 34)
        d.plein()

    def boutons(d):
        for k in range(5):
            d.rond(w * (.14 + .18 * k), 168, 40).plein()

    def crans(d):
        for k in range(5):
            x, a = w * (.14 + .18 * k), -math.pi / 2 + (.9 if k == 2 else .2 * k)
            d.ligne([(x, 168), (x + 34 * math.cos(a), 168 + 34 * math.sin(a))]).trait(8)

    def grille(d):
        for k in range(6):
            x = w * (.10 + .16 * k)
            d.ligne([(x - 74, 34), (x - 58, 2), (x + 58, 2), (x + 74, 34)], True).plein()
    t = _objet(w, h, [(grille, "2A2A32", "121218", dict(bord=("FFB070", .8, 4))), (plaque, "3A3036", "120E12", dict(bord=None)), (rebord, "6A5A5A", "2A2226", dict(bord=("FFC890", .8, 4))),
                      (boutons, "E8A860", "7A4420"), (crans, "3A1C0C", "2A1208", GRAVE)], .5, 0)
    return t.tex


def fourneau(y=1690, z=1.0):
    """Devant de cuisinière en fonte, boutons de laiton : cache le pied des flammes."""
    return Calque(_fourneau(), 540, y, z, ax=.5, ay=30 / 460)


@functools.lru_cache(maxsize=8)
def _nuee(graine=1, c0="FFFFFF", c1="C8D4DC"):
    d = Dessin(420, 320)
    r = np.random.default_rng(graine)
    for k in range(9):
        a, q = r.uniform(0, TAU), r.uniform(.1, .6)
        d.rond(210 + 150 * q * math.cos(a), 170 + 95 * q * math.sin(a), r.uniform(48, 92)).plein()
    return decoupe(d.alpha(), c0, c1, bord=("FFFFFF", .6, 4), ombre=(0, 8, 14, .30), relief=.2, grain=.05)


def bouffee(img, x, y, v, ech=1.0, graine=0, duree=1.0, c0="FFFFFF", c1="C8D4DC", op=.92):
    """Bouffée de vapeur en papier, v secondes après sa naissance : elle gonfle, monte et s'efface."""
    if v < 0 or v > duree:
        return
    u = v / duree
    r = np.random.default_rng(graine)
    for k in range(4):
        s, q = r.uniform(.7, 1.15), r.uniform(-1, 1)
        e = ech * s * (.22 + .95 * sortie(u, 2.2))
        a = op * (1 - pas(.45, 1, u)) * pas(0, .06, u)
        poser_libre(img, _nuee(1 + (graine + k) % 5, c0, c1), x + q * 120 * ech * u ** .6, y - ech * (60 * k * u + 330 * u ** .9 * s), e, .5 * q * u + k, a)


class Brunissement:
    """La réaction gagne la viande : un front de braise part d'un point, la surface devient brune derrière lui."""

    def __init__(self, R=430, de="cru", vers="saisi", graine=4, centre=(.42, .52)):
        self.a, self.b = steak(de, R).astype(np.float32), steak(vers, R).astype(np.float32)
        h, w = self.a.shape[:2]
        self.w, self.h = w, h
        N.graine(graine)
        n = N.bruit(w, h, 3, 1, .0080, .0080, .4, 5, .58, 0, 1.0)
        N.graine(7)
        n = (n - n.min()) / (n.max() - n.min())
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.hypot((x / w - centre[0]) * 1.3, y / h - centre[1])
        self.n = (n * .42 + r / r.max() * .75).astype(np.float32)
        m = self.a[..., 3] > 128                                                     # avancée égale en surface : chaque pixel de viande a son rang d'arrivée
        o = np.argsort(self.n[m])
        g = np.empty(len(o), np.float32)
        g[o] = np.linspace(0, 1, len(o), dtype=np.float32)
        v = self.n.copy()
        v[m] = g
        v[~m] = np.clip(np.interp(self.n[~m], self.n[m][o][::400], g[o][::400]), 0, 1)
        self.n = v

    def poser(self, img, x, y, u, t, ech=1.0, rot=0.0, braise=1.0):
        """u 0..1 : avancée du front."""
        b = .055
        s = mix(-b * 2, 1 + b * 2, u)
        m = np.clip((s - self.n) / b + .5, 0, 1)
        e = np.exp(-((self.n - s) / (b * .75)) ** 2) * (self.a[..., 3] / 255) * braise * (1 if 0 < u < 1 else 0)
        tex = self.a + (self.b - self.a) * m[..., None]
        poser_libre(img, tex.astype(np.uint8), x, y, ech, rot)
        if e.max() > .02:
            f = np.empty((self.h, self.w, 4), np.float32)
            f[..., :3] = np.clip(e[..., None] * col("FFA040") * 1.15 + (e ** 3)[..., None] * col("FFF0B0"), 0, 1)
            f[..., 3] = 0
            poser_libre(img, (f * 255).astype(np.uint8), x, y, ech, rot, .95 + .05 * math.sin(t * 17), 1)
            g = cv2.resize(e, (self.w // 6, self.h // 6), interpolation=cv2.INTER_AREA)
            g = cv2.GaussianBlur(np.pad(g, 16), (0, 0), 6)
            h, w = g.shape
            q = np.zeros((h, w, 4), np.uint8)
            q[..., :3] = np.clip(g[..., None] * col("FF7A24") * 300, 0, 255)
            poser_libre(img, q, x, y, ech * 6, rot, 1.0, 1)


@functools.lru_cache(maxsize=4)
def trepied(h=300, larg=230):
    """Trépied de fer de laboratoire ; (ax, ay) au centre de l'anneau."""
    w = int(larg * 1.5)
    x = w / 2

    def pieds(d):
        for s, k in ((-1, .98), (1, .98), (.16, .90)):
            d.ligne([(x + s * larg * .40, 26), (x + s * larg * .62, h * k)]).trait(11)

    def anneau(d):
        d.rond(x, 24, larg * .48, 15).trait(11)
    return _objet(w, h * 1.05, [(pieds, "5A5058", "1E1A20", dict(bord=("FFD8A0", .6, 3))), (anneau, "7A6E72", "2E282E", dict(bord=("FFE8C0", .8, 3)))], .5, 24 / (h * 1.05))


# ================================================================ oignon en volume
_PROFIL = [(.0, -1.0), (.20, -1.0), (.42, -.93), (.70, -.72), (.90, -.42), (.985, -.08), (.955, .22), (.82, .48), (.60, .70), (.36, .88), (.20, 1.03), (.125, 1.20), (.10, 1.36), (.0, 1.40)]


def _lisse(P, n):
    """Points réguliers le long d'une courbe lisse (Catmull-Rom)."""
    p = np.asarray(P, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]
        for u in np.linspace(0, 1, 9, endpoint=False):
            out.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    out = np.array(out + [p[-1]])
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(out, axis=0).T))])
    x = np.linspace(0, L[-1], n)
    return np.column_stack([np.maximum(np.interp(x, L, out[:, 0]), 0), np.interp(x, L, out[:, 1])])


@functools.lru_cache(maxsize=6)
def _peau_oignon(c0="F0AE54", c1="9A4418", graine=2, w=900, h=620):
    """Pelure déroulée : nervures verticales, reflets de cuivre."""
    x = np.arange(w)
    N.graine(graine)
    a = N.bruit(w, h, 1, 2, .030, .0040, .4, 4, .55, 0, .5)
    b = N.bruit(w, h, 6, 2, .008, .006, .7, 4, .55)
    N.graine(7)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]                             # 0 : haut (tige)
    nv = np.abs(((x / w * 26) + .5 * a * 1.0) % 1 - .5) * 2
    n = np.exp(-(nv / .14) ** 2)
    g = np.clip(.18 + .60 * y + .22 * b, 0, 1)[..., None]
    rgb = (col(c0) * (1 - g) + col(c1) * g) * (1 + .22 * a + .12 * b)[..., None]
    rgb = rgb * (1 - .52 * n)[..., None] * (1 + .05 * papier(h, w, 3))[..., None]
    t = np.clip((.10 - y) / .06, 0, 1)[..., None]
    rgb = rgb * (1 - t) + col("B08A50") * (.8 + .3 * a[..., None]) * t
    return vers8(np.clip(rgb, 0, 1).astype(np.float32), np.ones((h, w), np.float32))


@functools.lru_cache(maxsize=6)
def coeur_oignon(R=300, anneaux=9, teinte="D8E8A0", marge=20):
    """Face coupée, au même profil que l'oignon en volume : anneaux emboîtés, cœur vert pâle. Texture de 2 R + marges x 2,4 R + marges."""
    w, h = int(2 * R + 2 * marge), int(2.44 * R + 2 * marge)
    P = _lisse(_PROFIL, 90)
    x, y0 = w / 2, marge + 1.42 * R

    def forme(k, dy=0.0, haut=1.0):
        q = P.copy()
        q[:, 1] = np.where(q[:, 1] > 0, q[:, 1] * haut, q[:, 1])
        d_ = [(x + a * R * k, y0 - (b * k + dy) * R) for a, b in q]
        return d_ + [(2 * x - a, b) for a, b in d_[::-1]]
    t = decoupe(masque(w, h, lambda d: d.ligne(forme(1.0), True).plein()), "E8A050", "8A3E16", bord=("FFE8B8", .5, 4), ombre=None, relief=.2)
    for k in range(anneaux):
        q = k / (anneaux - 1)
        u = .955 - .86 * q ** .92
        t = sur(t, decoupe(masque(w, h, lambda d: d.ligne(forme(u, -.015 - .05 * q, mix(.90, .74, q)), True).plein()), melange("FFFEF4", teinte, .05 + .50 * q), melange("ECE9C8", "A8C860", .08 + .52 * q),
                           ombre=(0, 4, 6, .42), bord=("FFFFFF", .80, 4), relief=.22, grain=.03))
    return sur(t, decoupe(masque(w, h, lambda d: d.courbe([(x - R * .19, y0 + R * .99), (x - R * .10, y0 + R * .80), (x, y0 + R * .74), (x + R * .10, y0 + R * .80), (x + R * .19, y0 + R * .99)], True).plein()), "D8C090", "9A7A4A", ombre=None, relief=.3))


class Oignon:
    """Oignon en volume (rayon 1, posé sur y = 0), entier ou ouvert en deux moitiés qui s'écartent et tournent leur face vers nous."""

    def __init__(self, pelure=("F0AE54", "9A4418"), teinte="D8E8A0", nu=44):
        P = _lisse(_PROFIL, 46)
        self.P = np.column_stack([P[:, 0], P[:, 1] + 1.0])
        self.pe, self.fa = _peau_oignon(*pelure), coeur_oignon(300, 9, teinte)
        self.nu, self.sens = nu, -1
        a = np.linspace(-math.pi / 2, math.pi / 2, nu + 1)                          # demi-tour : moitié côté +x
        self.S = np.stack([self.P[:, :1] * np.cos(a)[None], np.repeat(self.P[:, 1:], nu + 1, 1), self.P[:, :1] * np.sin(a)[None]], -1)
        v = 1 - (self.P[:, 1] / 2.40)
        self.uv = np.stack([np.repeat(np.linspace(0, .5, nu + 1)[None], len(P), 0), np.repeat(np.clip(v, .001, .999)[:, None], nu + 1, 1)], -1)
        m = 20 / 300
        self.F = np.array([[[0, 2.42 + m, -1 - m], [0, 2.42 + m, 1 + m]], [[0, -.02 - m, -1 - m], [0, -.02 - m, 1 + m]]])
        r = np.random.default_rng(4)
        self.rac = [(r.uniform(0, TAU), r.uniform(.04, .17), r.uniform(.10, .22)) for _ in range(22)]

    def rendre(self, img, cam, zb, base=(0, 0, 0), ech=1.0, ang=0.0, ecart=0.0, ouvre=0.0, lum=(1, 1, 1), incl=0.0, moities=(1, -1), racines=True):
        """ecart : distance entre les moitiés ; ouvre : rotation (radians) de chaque moitié vers le spectateur ; ang : orientation d'ensemble (0 : la coupe est face à la caméra par la tranche)."""
        base, lum = np.asarray(base, float), np.asarray(lum, float)
        for s in moities:
            t = ang + (math.pi if s < 0 else 0)

            def T(P, o=0.0):
                x, y, z = P[..., 0], P[..., 1], P[..., 2]
                if incl:                                                             # la moitié se couche vers l'extérieur
                    c, n = math.cos(incl), math.sin(incl)
                    x, y = x * c + y * n, y * c - x * n + n * .9
                c, n = math.cos(o), math.sin(o)
                x, z = x * c - z * n, x * n + z * c
                x = x + ecart / 2
                c, n = math.cos(t), math.sin(t)
                return np.stack([x * c - z * n, y, x * n + z * c], -1) * ech + base
            o = -ouvre * s
            Q = T(self.S, o)
            uv = self.uv.copy()
            if s < 0:
                uv[..., 0] += .5
            nappe(img, zb, cam, Q, self.pe, eclairer(Q, cam, self.sens, amb=.46, dif=.80, spec=.42, dur=14) * lum, uv=uv)
            if ecart > .002 or ouvre > .002:
                F_ = T(self.F, o)
                n = np.cross(F_[0, 1] - F_[0, 0], F_[1, 0] - F_[0, 0])
                n = n / (np.linalg.norm(n) + 1e-9)
                v = cam.pos - F_.mean((0, 1))
                l = .74 + .42 * abs(float(n @ (np.array([-.45, .60, .66]) / 1.0)))
                nappe(img, zb, cam, F_, self.fa, l * lum)
            if racines:
                for a, r0, L in self.rac:
                    if (math.cos(a) >= 0) != (s > 0):
                        continue
                    a_ = a if s > 0 else a - math.pi
                    P = np.array([[r0 * math.cos(a_), .02, r0 * math.sin(a_)], [r0 * 1.7 * math.cos(a_), -.02, r0 * 1.7 * math.sin(a_)], [(r0 * 2 + L) * math.cos(a_), .01, (r0 * 2 + L) * math.sin(a_)]])
                    trait3d(img, cam, T(P, o), 3.0, "D8B888", .85)


class Rondelle:
    """Tranche d'oignon en volume : anneaux vus de dessus, posée à plat ou inclinée."""

    def __init__(self, R=260, epais=.05, n=6, teinte="D8E8A0"):
        w = int(2 * R + 30)
        x = w / 2
        t = decoupe(masque(w, w, lambda d: d.rond(x, x, R).plein()), "F4C27A", "C07A34", bord=("FFF0C8", .6, 4), ombre=None, relief=.2)
        for k in range(8):
            q = k / 7
            t = sur(t, decoupe(masque(w, w, lambda d: d.rond(x + 2 * math.sin(k * 2), x + 2 * math.cos(k * 3), R * (.955 - .85 * q)).plein()), melange("FFFEF4", teinte, .05 + .45 * q), melange("ECE9C8", "A8C860", .05 + .45 * q),
                               ombre=(0, 4, 6, .42), bord=("FFFFFF", .8, 4), relief=.22, grain=.03))
        self.f, self.c = t, decoupe(masque(w, w, lambda d: d.rond(x, x, R).plein()), "F2EFD4", "C8C49A", ombre=None, relief=.4)
        self.ep, self.n, self.k = epais, n, w / 2 / R

    def rendre(self, img, cam, zb, centre=(0, 0, 0), ech=.8, rot=None, lum=(1, 1, 1)):
        M = rotation() if rot is None else rot
        k = self.k * ech
        G = np.array([[-k, 0, -k], [k, 0, -k], [-k, 0, k], [k, 0, k]])
        nh = M @ np.array([0, 1.0, 0])
        ordre = range(self.n + 1) if (cam.pos - np.asarray(centre)) @ nh >= 0 else range(self.n, -1, -1)
        for q in ordre:
            P = (G + np.array([0, self.ep * q / self.n, 0])) @ M.T + np.asarray(centre, float)
            nappe(img, zb, cam, P.reshape(2, 2, 3), self.f if q in (0, self.n) else self.c, (.98 if q in (0, self.n) else .72) * np.asarray(lum, float))


# ================================================================ couteau
@functools.lru_cache(maxsize=4)
def couteau(L=900, emousse=False):
    """Couteau de cuisine vu de profil, pointe à gauche, tranchant en bas. (ax, ay) : milieu du tranchant."""
    w, h = int(L * 1.06), int(L * .30)
    X, Y_ = lambda u: L * .03 + u * L, lambda v: h * .50 + v * L

    def lame(d):
        c = d.c
        c.move_to(X(.0), Y_(.075))
        c.curve_to(X(.10), Y_(-.045), X(.22), Y_(-.085), X(.36), Y_(-.09))
        c.line_to(X(.64), Y_(-.09))
        c.line_to(X(.64), Y_(.095))
        c.curve_to(X(.40), Y_(.115), X(.16), Y_(.110), X(.0), Y_(.075))
        c.close_path()
        d.plein()

    def fil(d):
        d.courbe([(X(.0), Y_(.075)), (X(.16), Y_(.103)), (X(.38), Y_(.108)), (X(.64), Y_(.095))]).trait(L * (.020 if emousse else .014))

    def manche(d):
        d.courbe([(X(.66), Y_(-.085)), (X(.80), Y_(-.075)), (X(.96), Y_(-.080)), (X(1.0), Y_(-.03)), (X(.98), Y_(.045)), (X(.90), Y_(.030)), (X(.78), Y_(.020)), (X(.66), Y_(.035))], True, .7).plein()

    def mitre(d):
        d.ligne([(X(.625), Y_(-.092)), (X(.675), Y_(-.088)), (X(.675), Y_(.045)), (X(.640), Y_(.098)), (X(.625), Y_(.098))], True).plein()
    c = ("8A9098", "5A5E68") if emousse else ("DCE6EE", "8494A8")
    m = masque(w, h, lame)
    t = decoupe(m, *c, ombre=(0, 10, 14, .45), bord=("FFFFFF", .6, 4), relief=.25, lum=[(X(.30), Y_(-.02), L * .16, "FFFFFF", .10 if emousse else .30)])
    t = grain_matiere(t, .16 if emousse else .06, .010, 5, None if not emousse else "4A3A30", .10)
    if emousse:
        r = np.random.default_rng(3)
        e = masque(w, h, lambda d: [d.rond(X(u), Y_(.110), L * r.uniform(.006, .013)).plein() for u in r.uniform(.06, .60, 11)])
        t = sur(t, decoupe(masque(w, h, fil) * m, "6A6A70", "4A4A50", **PLAT))
        t = (t.astype(np.float32) * (1 - e)[..., None]).astype(np.uint8)
    else:
        t = sur(t, decoupe(masque(w, h, fil) * m, "FFFFFF", "F0F8FF", **PLAT), decoupe(masque(w, h, lambda d: d.courbe([(X(.06), Y_(.010)), (X(.24), Y_(-.055)), (X(.62), Y_(-.062))]).trait(L * .006)) * .8, "FFFFFF", "FFFFFF", **PLAT))
    t = sur(t, decoupe(masque(w, h, manche), "6A3A22", "2E160C", bord=("FFC890", .5, 4), relief=.3), decoupe(masque(w, h, mitre), "E8D0A8", "8A6A40", bord=("FFFFFF", .5, 3)),
            decoupe(masque(w, h, lambda d: [d.rond(X(u), Y_(-.028), L * .011).plein() for u in (.73, .82, .91)]), "F0D8A8", "A8804A", ombre=None, relief=.4))
    from .objets import Objet
    return Objet(t, X(.36) / w, Y_(.112) / h)


@functools.lru_cache(maxsize=2)
def lame_face(h=900):
    """Couteau vu par la tranche (de face) : mince lame d'acier et dos ; (ax, ay) : le fil, en bas."""
    w = 90
    return _objet(w, h, [(lambda d: d.ligne([(45, h * .985), (30, h * .60), (28, 8), (62, 8), (60, h * .60)], True).plein(), "E8F0F6", "8A9AAC", dict(bord=("FFFFFF", .8, 4))), (lambda d: d.ligne([(45, h * .985), (45, h * .60), (45, 8), (62, 8), (60, h * .60)], True).plein(), "A8B6C6", "5A6878", dict(ombre=None, bord=None))], .5, .985)


# ================================================================ œil
class Oeil:
    """Un œil en papier découpé, plein cadre : paupières en couches, iris à pétales, larmes. Tout est animable : ouverture, regard, rougeur, eau, nerfs."""

    def __init__(self, y=900, larg=430, peau=("F2B48C", "C8714E", "8E3E34", "5A2430", "34142A"), iris=("8AC46A", "3E7A4A", "C8A03A"), graine=2):
        self.y, self.L = y, larg
        self.peau = peau
        R = self.R = int(larg * .50)
        w = int(2 * R + 40)
        x = w / 2
        r = np.random.default_rng(graine)
        t = decoupe(masque(w, w, lambda d: d.rond(x, x, R).plein()), melange(iris[1], "000000", .45), melange(iris[1], "000000", .62), ombre=(0, 6, 14, .5), relief=.1)
        for n, a, b, c0, c1, l in ((46, .36, .97, iris[0], iris[1], .95), (38, .34, .80, melange(iris[0], "FFFFFF", .22), iris[0], .80), (30, .30, .58, iris[2], melange(iris[2], iris[1], .4), .85)):
            t = sur(t, decoupe(masque(w, w, lambda d: O.petales(d, x, x, R * a, R * b, n, l, r.uniform(0, 1)).plein()), c0, c1, ombre=(0, 3, 5, .45), bord=("FFFFFF", .35, 2), relief=.25))
        self.ir = t
        self.pu = decoupe(masque(w, w, lambda d: d.rond(x, x, R * .40).plein()), "140A12", "05030A", ombre=(0, 4, 10, .6), relief=.2)
        self.re = decoupe(flou(masque(w, w, lambda d: (d.rond(x - R * .30, x - R * .36, R * .155).plein(), d.rond(x + R * .24, x + R * .30, R * .070).plein())), 1.2), "FFFFFF", "FFFFFF", ombre=None, relief=0, grain=0)
        W_, H_ = int(larg * 2.4), int(larg * 1.9)
        yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
        q = ((xx - W_ / 2) / (larg * 1.12)) ** 2 + ((yy - H_ / 2) / (larg * .92)) ** 2
        rgb = col("FFF8F0") * (1.02 - .38 * np.clip(q, 0, 1.4))[..., None] * (1 + .03 * papier(H_, W_, 3))[..., None]
        rgb = rgb * (1 - np.clip(q - .45, 0, 1)[..., None] * np.array([.02, .16, .18]))
        self.bl = vers8(np.clip(rgb, 0, 1).astype(np.float32), np.ones((H_, W_), np.float32))

        def veines(d):
            for s in (-1, 1):
                for k in range(9):
                    y0 = H_ / 2 + (k - 4) * larg * .085
                    P = [(W_ / 2 + s * larg * 1.05, y0 + r.normal(0, 8))]
                    for j in range(6):
                        P.append((P[-1][0] - s * larg * r.uniform(.05, .11), P[-1][1] + r.normal(0, larg * .030) + (H_ / 2 - P[-1][1]) * .06))
                    d.courbe(P).trait(r.uniform(2.0, 4.4))
                    j = r.integers(2, 5)
                    d.courbe([P[j], (P[j][0] - s * larg * .06, P[j][1] + r.choice([-1, 1]) * larg * .05), (P[j][0] - s * larg * .12, P[j][1] + r.choice([-1, 1]) * larg * .07)]).trait(1.8)
        self.ve = decoupe(masque(W_, H_, veines) * .85, "D83A34", "B8242A", ombre=None, relief=.2, grain=.02)
        # nerfs de la cornée : ramures qui partent du bord et gagnent le centre
        self.nf = []
        for k in range(16):
            a = TAU * (k + r.uniform(-.2, .2)) / 16
            P, q = [], 1.02
            while q > .30:
                P.append((q, a))
                a += r.normal(0, .10)
                q -= r.uniform(.09, .15)
            self.nf.append((P, r.uniform(0, 1), [(int(r.integers(1, max(len(P) - 1, 2))), r.choice([-1, 1]) * r.uniform(.25, .5)) for _ in range(2)]))
        self.ci = [(u, r.uniform(-.05, .05), r.uniform(.85, 1.1)) for u in np.linspace(-.92, .92, 23)]

    def amande(self, o, k=1.0, n=40, bas=1.0):
        """Contour de l'ouverture (o : 0 fermé, 1 ouvert ; k : agrandissement) -> (haut, bas), points à l'écran relatifs au centre."""
        L = self.L * (1.10 + .34 * (k - 1))
        u = np.linspace(-1, 1, n)
        f = (1 - np.abs(u) ** 2.1)
        h0 = self.L * (.66 * o * f ** .72) + self.L * .52 * (k - 1) * f ** .45
        h1 = self.L * (.50 * o * f ** .85) + self.L * .52 * (k - 1) * f ** .45
        cl = self.L * .16 * (1 - o) * f                                             # paupière close : elle descend sous l'axe
        return np.column_stack([u * L, -h0 + cl + u * self.L * .035]), np.column_stack([u * L, h1 * bas + cl + u * self.L * .035])

    def poser(self, img, t, x=540, ouvert=1.0, regard=(0, 0), rouge=0.0, eau=0.0, nerfs=0.0, pupille=1.0, ech=1.0, teinte=(1, 1, 1), fond_plein=True, larmes=()):
        """larmes : instants de départ de gouttes qui coulent (secondes). Renvoie le contour bas (écran)."""
        y, L = self.y, self.L
        P = lambda q: (x + q[0] * ech, y + q[1] * ech)
        poser_libre(img, self.bl, x, y, ech, 0, 1, teinte=tuple(np.float32(teinte) * np.float32((1, 1 - .16 * rouge, 1 - .18 * rouge))))
        if rouge > .01:
            poser_libre(img, self.ve, x, y, ech, 0, min(rouge, 1))
        ix, iy = x + regard[0] * L * ech, y + (regard[1] - .02) * L * ech
        halo(img, ix, iy, self.R * 1.5 * ech, "B8E0C0", .10)
        poser_libre(img, self.ir, ix, iy, ech, .02 * math.sin(t * .7), teinte=teinte)
        poser_libre(img, self.pu, ix, iy, ech * pupille * (1 + .02 * math.sin(t * 1.9)))
        if nerfs > .01:
            d = Dessin(W // 2, H // 2)
            for q, p, br in self.nf:
                f = nerfs * (.35 + .65 * max(math.sin(t * 9 + p * 9), 0) ** 2)
                d.c.set_source_rgba(1, 1, 1, min(f, 1))
                Q = [((ix + r_ * self.R * 1.25 * ech * math.cos(a)) / 2, (iy + r_ * self.R * 1.25 * ech * math.sin(a)) / 2) for r_, a in q]
                d.courbe(Q).trait(2.2)
                for j, da in br:
                    if j < len(q):
                        r_, a = q[j]
                        d.courbe([Q[j], ((ix + (r_ - .10) * self.R * 1.25 * ech * math.cos(a + da * .5)) / 2, (iy + (r_ - .10) * self.R * 1.25 * ech * math.sin(a + da * .5)) / 2),
                                  ((ix + (r_ - .17) * self.R * 1.25 * ech * math.cos(a + da)) / 2, (iy + (r_ - .17) * self.R * 1.25 * ech * math.sin(a + da)) / 2)]).trait(1.3)
            m = d.alpha()
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("FF6A3A"), 1.9, True)
            N.ajouter(img, m[..., None] * col("FFE8C0"), 1.1, True)
        poser_libre(img, self.re, ix, iy, ech, 0, .95)
        ha, ba = self.amande(ouvert)
        if eau > .01:                                                                # l'eau monte le long de la paupière du bas
            n = len(ba)
            hh = L * .17 * eau * np.sin(np.linspace(0, math.pi, n)) ** .7 * (1 + .06 * np.sin(np.linspace(0, 20, n) + t * 5))
            d = Dessin(W // 2, H // 2)
            d.ligne([((x + a * ech) / 2, (y + b * ech + 6) / 2) for a, b in ba] + [((x + a * ech) / 2, (y + (b - e) * ech) / 2) for (a, b), e in zip(ba[::-1], hh[::-1])], True).plein()
            N.poser(img, decoupe(d.alpha() * .62, "E8FAFF", "8ACCE8", bord=("FFFFFF", 1.0, 3), ombre=None, relief=.2, grain=0), [[2, 0, 0], [0, 2, 0]], 1)
        # paupières : couches de papier, de la plus profonde à la plus proche
        for k, c in enumerate(self.peau):
            e = 1 + .30 * k + .02 * k * math.sin(t * .9 + k)
            a, b = self.amande(ouvert if k == 0 else min(ouvert + .12 * k, 1), e)
            d = Dessin(W // 2 + 16, H // 2 + 16)                                      # marge : le bord d'une texture est transparent
            cr = d.c
            cr.translate(8, 8)
            cr.set_fill_rule(1)                                                      # pair-impair : l'ouverture reste vide
            if fond_plein:
                cr.rectangle(-12, -12, W // 2 + 24, H // 2 + 24)
            Q = [((x + p * ech) / 2, (y + q * ech) / 2) for p, q in np.vstack([a, b[::-1]])]
            d.ligne(Q, True).plein()
            m = d.alpha()
            c1 = self.peau[min(k + 1, len(self.peau) - 1)]
            N.poser(img, decoupe(m, melange(c, "FFFFFF", .06), melange(c, c1, .55), bord=("FFE8D0", .55, 2), ombre=(0, 7, 11, .50), relief=.16, grain=.05, y0=0, y1=H // 2), [[2, 0, -16], [0, 2, -16]], 1, tuple(teinte))
        # cils du haut
        d = Dessin(W // 2, H // 2)
        for u, da, e in self.ci:
            j = int((u + 1) / 2 * (len(ha) - 1))
            a0 = -math.pi / 2 + u * .95 + da + (1 - ouvert) * (math.pi - 2 * abs(u) * .2) * (1 if u >= 0 else -1) * .62
            l = L * .24 * e * (1 - .35 * abs(u))
            X, Y_ = P(ha[j])
            tx, ty = X + math.cos(a0) * l * ech, Y_ + math.sin(a0) * l * ech
            nx, ny = -math.sin(a0) * 9 * ech, math.cos(a0) * 9 * ech
            mx, my = (X + tx) / 2 + u * l * .16, (Y_ + ty) / 2 + l * .06
            d.c.move_to((X - nx) / 2, (Y_ - ny) / 2)
            d.c.curve_to((mx - nx * .7) / 2, (my - ny * .7) / 2, tx / 2, ty / 2, tx / 2, ty / 2)
            d.c.curve_to(tx / 2, ty / 2, (mx + nx * .7) / 2, (my + ny * .7) / 2, (X + nx) / 2, (Y_ + ny) / 2)
            d.c.close_path()
        d.plein()
        N.poser(img, decoupe(d.alpha(), "3A1A20", "1A0A10", bord=("FFC8A0", .35, 2), ombre=(0, 5, 6, .4), relief=.2), [[2, 0, 0], [0, 2, 0]], 1)
        for i, tk in enumerate(larmes):                                              # gouttes qui débordent et roulent
            w = t - tk
            if 0 < w < 2.6:
                j = int(len(ba) * (.34 + .32 * ((i * .618) % 1)))
                X, Y_ = P(ba[j])
                g = min(w / .45, 1)
                yy = Y_ + 14 * g + 760 * max(w - .40, 0) ** 1.9
                poser_libre(img, larme(), X + 7 * math.sin(yy / 70), yy, (.45 + .75 * g) * ech, 0, min(w * 6, 1) * (1 - pas(2.2, 2.6, w)))
        return [P(q) for q in ba]


@functools.lru_cache(maxsize=2)
def larme(R=40):
    """Goutte de papier calque, pointe en haut."""
    d = Dessin(100, 130)
    c = d.c
    c.move_to(50, 10)
    c.curve_to(56, 42, 84, 62, 84, 86)
    c.curve_to(84, 108, 68, 120, 50, 120)
    c.curve_to(32, 120, 16, 108, 16, 86)
    c.curve_to(16, 62, 44, 42, 50, 10)
    d.plein()
    return sur(decoupe(d.alpha() * .88, "E8FAFF", "5AB0D8", bord=("FFFFFF", .9, 4), ombre=(0, 5, 8, .35), relief=.3, lum=[(40, 84, 20, "FFFFFF", .5)]),
               decoupe(masque(100, 130, lambda q: (q.c.arc(50, 86, 22, math.pi * .75, math.pi * 1.25), q.trait(6))) * .9, "FFFFFF", "FFFFFF", **PLAT))


# ================================================================ chimie de l'oignon (schémas simplifiés)
def compose_soufre(r=46):
    """S-1-propényl-cystéine sulfoxyde : le composé soufré de départ (hydrogènes omis)."""
    return molecule(((0, 0, "C"), (1, -.5, "C"), (2, 0, "C"), (3, -.5, "S"), (3, -1.6, "O"), (4, 0, "C"), (5, -.5, "C"), (5, -1.6, "N"), (6, 0, "C"), (6, 1.1, "O"), (7, -.5, "O")),
                    ((0, 1, 1), (1, 2, 2), (2, 3, 1), (3, 4, 2), (3, 5, 1), (5, 6, 1), (6, 7, 1), (6, 8, 1), (8, 9, 2), (8, 10, 1)), r)


def acide_sulfenique(r=60):
    """Acide 1-propénylsulfénique : CH3-CH=CH-S-OH."""
    return molecule(((0, 0, "C"), (1, -.5, "C"), (2, 0, "C"), (3, -.5, "S"), (4, 0, "O"), (4.75, -.4, "H")), ((0, 1, 1), (1, 2, 2), (2, 3, 1), (3, 4, 1), (4, 5, 1)), r)


def facteur_lacrymal(r=60):
    """Propanethial-S-oxyde : CH3-CH2-CH=S=O, l'irritant."""
    return molecule(((0, 0, "C"), (1, -.5, "C"), (2, 0, "C"), (3, -.5, "S"), (4, 0, "O")), ((0, 1, 1), (1, 2, 1), (2, 3, 2), (3, 4, 2)), r, "E8F8B0")


@functools.lru_cache(maxsize=8)
def enzyme(R=200, c0="B07AF0", c1="4E2A9A", graine=3, poche=0.0):
    """Une enzyme : pelote de papier repliée, avec une poche à droite (angle poche) où vient se loger une molécule."""
    w = int(R * 2.7)
    x = w / 2
    r = np.random.default_rng(graine)
    A = np.linspace(0, TAU, 60, endpoint=False)
    ph = r.uniform(0, TAU, 4)

    def rayon(a, k=1.0):
        q = 1 + .09 * np.sin(3 * a + ph[0]) + .07 * np.sin(5 * a + ph[1]) + .04 * np.sin(8 * a + ph[2])
        d = np.abs((a - poche + math.pi) % TAU - math.pi)
        return R * k * q * (1 - .52 * np.exp(-(d / .34) ** 2))

    def forme(k):
        return lambda d: d.courbe([(x + q * math.cos(a), x + q * math.sin(a)) for a, q in zip(A, rayon(A, k))], True).plein()
    t = decoupe(masque(w, w, forme(1.0)), c0, c1, ombre=(0, 14, 22, .5), bord=("FFFFFF", .55, 5), relief=.3, lum=[(x - R * .3, x - R * .35, R * .6, "FFFFFF", .22)])
    for k, (e, c) in enumerate(((.80, melange(c0, "FFFFFF", .14)), (.58, melange(c0, "FFFFFF", .26)))):
        t = sur(t, decoupe(masque(w, w, forme(e)) * .92, c, melange(c0, c1, .55), ombre=(0, 6, 9, .45), bord=("FFFFFF", .5, 4), relief=.25))

    def rubans(d):                                                                   # hélices et feuillets, façon ruban de protéine
        for k in range(7):
            a0, q = r.uniform(0, TAU), r.uniform(.18, .62)
            P = [(x + R * (q + .10 * math.sin(j * 1.5)) * math.cos(a0 + j * .22), x + R * (q + .10 * math.cos(j * 1.5)) * math.sin(a0 + j * .22)) for j in range(9)]
            d.courbe(P).trait(R * .052)
    m = masque(w, w, rubans) * masque(w, w, forme(.86))
    return sur(t, decoupe(m * .85, melange(c0, "FFFFFF", .50), melange(c0, "FFFFFF", .10), ombre=(0, 4, 5, .5), bord=("FFFFFF", .5, 2), relief=.35))


# ================================================================ lunettes, menthe
@functools.lru_cache(maxsize=2)
def lunettes(L=820, c0="2E7AD8", c1="123A80"):
    """Lunettes de natation : deux verres bleutés, joint souple, sangle. Le verre est translucide."""
    w, h = int(L * 1.5), int(L * .52)
    X, Y_ = lambda u: w / 2 + u * L, lambda v: h / 2 + v * L

    def verre(s, k):
        P = [(-.215, -.03), (-.17, -.125), (-.02, -.150), (.13, -.125), (.205, -.03), (.185, .085), (.08, .140), (-.08, .135), (-.18, .075)]
        return [(X(s * .255 + s * a * k), Y_(b * k)) for a, b in P]

    def sangle(d):
        for s in (-1, 1):
            d.ligne([(X(s * .42), Y_(-.045)), (X(s * .80), Y_(-.075)), (X(s * .80), Y_(.045)), (X(s * .42), Y_(.040))], True).plein()

    def pont(d):
        d.courbe([(X(-.09), Y_(-.02)), (X(0), Y_(-.055)), (X(.09), Y_(-.02))]).trait(L * .032)

    def joint(d):
        for s in (-1, 1):
            d.courbe(verre(s, 1.17), True).plein()

    def verres(d, k=1.0):
        for s in (-1, 1):
            d.courbe(verre(s, k), True).plein()
    j = np.clip(masque(w, h, joint) - masque(w, h, lambda d: verres(d, .94)), 0, 1)
    t = sur(decoupe(masque(w, h, sangle), "2A2E3A", "12141C", bord=("BFD8FF", .4, 4)), decoupe(masque(w, h, pont), c0, c1, bord=("E0F0FF", .6, 4)), decoupe(j, c0, c1, bord=("E8F4FF", .8, 5), ombre=(0, 12, 18, .5), relief=.35))
    t = sur(t, decoupe(masque(w, h, lambda d: verres(d, .97)) * .34, "8AD0FF", "2A6AC0", ombre=None, relief=.1, grain=.02))
    r = masque(w, h, lambda d: [d.ligne([(X(s * .255 + q - .055), Y_(.10)), (X(s * .255 + q + .015), Y_(-.13)), (X(s * .255 + q + .050), Y_(-.13)), (X(s * .255 + q - .020), Y_(.10))], True).plein() for s in (-1, 1) for q in (-.06, .035)]) * masque(w, h, lambda d: verres(d, .90))
    return sur(t, decoupe(r * .36, "FFFFFF", "FFFFFF", **PLAT))


@functools.lru_cache(maxsize=6)
def feuille_menthe(L=420, c0="7AD88A", c1="1E7A4E", graine=1):
    """Feuille de menthe : bord dentelé, nervures en creux. (ax, ay) au pétiole, pointe en haut."""
    w, h = int(L * .80), int(L * 1.12)
    x = w / 2
    n = 15

    def bord_(d):
        P = []
        for s in (1, -1):
            for k in range(n * 2 + 1):
                u = k / (n * 2) if s > 0 else 1 - k / (n * 2)
                e = math.sin(math.pi * min(u * .94 + .03, 1) ** .82) ** .85 * L * .30
                e *= 1.0 if k % 2 == 0 else 1.10
                P.append((x + s * e, h * .93 - u * L * .98 - (L * .012 if k % 2 else 0)))
        d.ligne(P, True).plein()

    def nerv(d):
        d.courbe([(x, h * .985), (x + L * .006, h * .60), (x, h * .93 - L * .95)]).trait(L * .016)
        for k in range(7):
            u = .10 + .115 * k
            e = math.sin(math.pi * min(u * .94 + .03, 1) ** .82) ** .85 * L * .26
            for s in (-1, 1):
                d.courbe([(x, h * .93 - u * L * .98), (x + s * e * .55, h * .93 - (u + .055) * L * .98), (x + s * e, h * .93 - (u + .13) * L * .98)]).trait(L * .009)
    t = decoupe(masque(w, h, bord_), c0, c1, ombre=(0, 10, 16, .45), bord=("E8FFD8", .7, 5), relief=.3, lum=[(x - L * .10, h * .45, L * .28, "E0FFC0", .30)])
    t = grain_matiere(t, .16, .020, graine)
    m = masque(w, h, nerv)
    t = sur(t, decoupe(np.roll(m, 3, 0) * .7, "E0FFD0", "A8E8A8", **PLAT), decoupe(m * .85, "1A6A42", "0E4A30", **GRAVE))
    from .objets import Objet
    return Objet(t, .5, .97)


# ================================================================ cellules, froid, frigo
@functools.lru_cache(maxsize=8)
def cellule(w=470, h=330, graine=1, sac=True, paroi=("C8A8E8", "7A58B0"), dedans=("4A3478", "281A4C")):
    """Une cellule végétale en papier (schéma) : paroi, intérieur, et le petit sac (vacuole) où l'enzyme est gardée. Renvoie (texture, centre du sac, demi-axes du sac)."""
    r = np.random.default_rng(graine)
    m = 26
    n = 26
    A = np.linspace(0, TAU, n, endpoint=False)
    ph = r.uniform(0, TAU, 3)

    def forme(k, dx=0.0, dy=0.0, a=w / 2 - m, b=h / 2 - m, e=.36):
        c, s = np.cos(A), np.sin(A)
        q = 1 + .025 * np.sin(3 * A + ph[0]) + .020 * np.sin(5 * A + ph[1])
        X = w / 2 + dx + np.sign(c) * np.abs(c) ** e * a * k * q
        Y_ = h / 2 + dy + np.sign(s) * np.abs(s) ** e * b * k * q
        return list(zip(X, Y_))
    t = decoupe(masque(w, h, lambda d: d.courbe(forme(1.0), True).plein()), *paroi, ombre=(0, 7, 12, .55), bord=("FFFFFF", .55, 4), relief=.25)
    t = sur(t, decoupe(masque(w, h, lambda d: d.courbe(forme(.925), True).plein()), *dedans, ombre=None, bord=None, relief=.1, lum=[(w * .40, h * .36, w * .34, "B890FF", .22)]))
    sx, sy = r.uniform(-.06, .06) * w, r.uniform(-.05, .05) * h
    a, b = w * .25, h * .29
    if sac:
        P = [(w / 2 + sx + a * math.cos(u) * (1 + .05 * math.sin(3 * u + ph[2])), h / 2 + sy + b * math.sin(u) * (1 + .06 * math.cos(2 * u + ph[0]))) for u in np.linspace(0, TAU, 22, endpoint=False)]
        q = masque(w, h, lambda d: d.courbe(P, True).plein())
        t = sur(t, decoupe(q * .92, "8A54D8", "4A2496", ombre=(0, 5, 9, .5), bord=("F0D8FF", .8, 5), relief=.3, lum=[(w / 2 + sx - a * .4, h / 2 + sy - b * .4, a * .8, "E0B8FF", .32)]))
        t = sur(t, decoupe(masque(w, h, lambda d: d.courbe(P, True).trait(6)), "F0DCFF", "B890E8", ombre=None, relief=.3))
    return t, (w / 2 + sx, h / 2 + sy), (a, b)


@functools.lru_cache(maxsize=6)
def flocon(R=120, graine=1, c0="FFFFFF", c1="9FD8F4"):
    """Flocon de papier ciselé, six branches."""
    r = np.random.default_rng(graine)
    w = int(2 * R + 30)
    x = w / 2
    b = sorted(r.uniform(.30, .92, 4))
    l = [r.uniform(.16, .34) * (1.15 - q) + .08 for q in b]

    def f(d):
        for k in range(6):
            a = TAU * k / 6 - math.pi / 2
            c, s = math.cos(a), math.sin(a)
            d.ligne([(x, x), (x + c * R, x + s * R)]).trait(R * .070)
            for q, L in zip(b, l):
                for e in (-1, 1):
                    d.ligne([(x + c * R * q, x + s * R * q), (x + c * R * q + math.cos(a + e * .95) * R * L, x + s * R * q + math.sin(a + e * .95) * R * L)]).trait(R * .052)
        d.c.save()
        d.ligne([(x + R * .20 * math.cos(TAU * k / 6), x + R * .20 * math.sin(TAU * k / 6)) for k in range(6)], True).plein()
        d.c.restore()
    return decoupe(masque(w, w, f), c0, c1, ombre=(0, 5, 8, .4), bord=("FFFFFF", .7, 3), relief=.3)


@functools.lru_cache(maxsize=4)
def seigaiha(w=1500, h=700, R=150, c0="F2D8B0", c1="B8322E", trait="FFF2D8", graine=1):
    """Vagues japonaises en écailles (motif traditionnel seigaiha) : arcs concentriques de papier."""
    t = None
    d0 = []
    nj = int(h / (R * .5)) + 3
    out = np.zeros((h, w, 4), np.uint8)
    k_ = max(int(2 * R + 24), 8)
    x = k_ / 2
    e = None
    for j, (q, c) in enumerate(((1.0, trait), (.90, c1), (.70, c0), (.52, c1), (.34, trait), (.20, c1))):
        p = decoupe(masque(k_, k_, lambda d: d.rond(x, x, R * q).plein()), c, melange(c, "000000", .28), ombre=(0, 3, 6, .5) if j == 0 else (0, 2, 3, .35), bord=("FFFFFF", .30, 2), relief=.2, graine=3 + j % 3)
        e = p if e is None else sur(e, p)
    f = np.zeros((h, w, 3), np.float32)
    a = np.zeros((h, w), np.float32)
    for j in range(nj):
        y = R * 1.0 + j * R * .5
        for i in range(-1, int(w / (2 * R)) + 2):
            X, Y_ = int(i * 2 * R + (R if j % 2 else 0) - x), int(y - x)
            x0, y0, x1, y1 = max(X, 0), max(Y_, 0), min(X + k_, w), min(Y_ + k_, h)
            if x1 <= x0 or y1 <= y0:
                continue
            s = e[y0 - Y_:y1 - Y_, x0 - X:x1 - X].astype(np.float32) / 255
            al = s[..., 3:4]
            f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - al) + s[..., :3]
            a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - al[..., 0]) + al[..., 0]
    out[..., :3], out[..., 3] = np.clip(f * 255 + .5, 0, 255), np.clip(a * 255 + .5, 0, 255)
    out[0], out[-1], out[:, 0], out[:, -1] = 0, 0, 0, 0
    return out


@functools.lru_cache(maxsize=2)
def _frigo_tex(c0="DCE8EE", c1="8AA8BC"):
    """Façade, intérieur de porte, fond et côtés d'un réfrigérateur."""
    w, h = 700, 1300
    f = decoupe(masque(w, h, lambda d: d.courbe([(30, 10), (w - 30, 10), (w - 10, 34), (w - 10, h - 34), (w - 30, h - 10), (30, h - 10), (10, h - 34), (10, 34)], True, .3).plein()), c0, c1, ombre=None, bord=("FFFFFF", .8, 6), relief=.35,
                lum=[(w * .30, h * .25, w * .55, "FFFFFF", .18)])
    f = grain_matiere(f, .05, .006, 4)
    p = sur(decoupe(masque(w, h, lambda d: (d.c.rectangle(0, 0, w, h), d.plein())), "E8F2F6", "A8C4D4", ombre=None, relief=0), decoupe(masque(w, h, lambda d: d.courbe([(60, 50), (w - 60, 50), (w - 40, 76), (w - 40, h - 76), (w - 60, h - 50), (60, h - 50), (40, h - 76), (40, 76)], True, .3).plein()), "F8FCFE", "C4DAE6", ombre=(0, 6, 10, .4), relief=.3))
    for y, g in ((360, 1), (700, 2), (1080, 3)):                                     # balconnets garnis
        r = np.random.default_rng(g)
        x = 90
        while x < w - 130:
            l, k = r.uniform(62, 100), r.uniform(120, 230)
            c = [("E8A83A", "A8621E"), ("7AB85A", "3A6A2A"), ("D85A3A", "7A2418"), ("F0E4C8", "B8A078"), ("5AA8C8", "1E5A7A")][int(r.integers(0, 5))]
            p = sur(p, decoupe(masque(w, h, lambda d: d.courbe([(x, y), (x + 4, y - k * .62), (x + l * .32, y - k * .72), (x + l * .32, y - k), (x + l * .68, y - k), (x + l * .68, y - k * .72), (x + l - 4, y - k * .62), (x + l, y)], True, .25).plein()), *c, bord=("FFFFFF", .6, 4), ombre=(0, 5, 8, .4), relief=.3))
            x += l + r.uniform(16, 34)
        p = sur(p, decoupe(masque(w, h, lambda d: (d.c.rectangle(50, y - 62, w - 100, 84), d.plein())) * .80, "F4FBFF", "9FC4DA", bord=("FFFFFF", .9, 4), ombre=(0, 8, 12, .4), relief=.25))
    i = decoupe(masque(w, h, lambda d: (d.c.rectangle(0, 0, w, h), d.plein())), "F4FCFF", "9FCBE2", ombre=None, relief=0, lum=[(w / 2, h * .16, w * .7, "FFFFFF", .35)])
    n = masque(w, h, lambda d: [(d.c.rectangle(q, 0, 8, h), d.plein()) for q in range(40, w, 88)])
    i = sur(i, decoupe(n * .35, "8AB8D0", "6A9AB8", **GRAVE))
    c = decoupe(masque(400, h, lambda d: (d.c.rectangle(0, 0, 400, h), d.plein())), "E4F2F8", "86B0C8", ombre=None, relief=0)
    v = decoupe(masque(w, 300, lambda d: (d.c.rectangle(0, 0, w, 300), d.plein())) * .62, "F0FAFF", "A8D4EA", ombre=None, relief=0)
    return f, p, i, c, v


class Frigo:
    """Réfrigérateur en volume (demi-largeur 1, hauteur 3,7, fond à z = -1,3), porte qui pivote à gauche, clayettes de verre. y = 0 : sol."""
    LARG, HAUT, PROF = 1.0, 3.7, 1.3

    def __init__(self):
        self.f, self.p, self.i, self.c, self.v = _frigo_tex()
        self.cl = (.85, 1.62, 2.50)                                                  # hauteurs des clayettes

    def rendre(self, img, cam, zb, ouv=0.0, lum=1.0, contenu=None):
        """ouv : angle de la porte (radians) ; contenu(zb) : dessine ce qui est sur les clayettes, entre le fond et la porte."""
        a, h, z = self.LARG, self.HAUT, self.PROF
        g = np.array([.92, 1.0, 1.06])

        def quad(p, tex, l, u0=0.0, u1=1.0, v0=0.0, v1=1.0, n=6, op=1.0):
            p = np.asarray(p, float).reshape(2, 2, 3)
            s, t = np.linspace(0, 1, n), np.linspace(0, 1, n)
            P = (p[0, 0][None, None] * (1 - s)[None, :, None] + p[0, 1][None, None] * s[None, :, None]) * (1 - t)[:, None, None] + (p[1, 0][None, None] * (1 - s)[None, :, None] + p[1, 1][None, None] * s[None, :, None]) * t[:, None, None]
            U, V_ = np.meshgrid(np.clip(u0 + (u1 - u0) * s, .003, .997), np.clip(v0 + (v1 - v0) * t, .003, .997))
            L = l(P) if callable(l) else np.broadcast_to(np.asarray(l, float) * g, P.shape)
            nappe(img, zb, cam, P, tex, L, op, uv=np.stack([U, V_], -1))

        def interieur(P):                                                            # lampe en haut
            d = np.linalg.norm(P - np.array([0, h - .2, -.5]), axis=-1)
            return (lum * (.42 + .95 * np.exp(-(d / 2.0) ** 2)))[..., None] * g
        quad([[-a, h, -z], [a, h, -z], [-a, 0, -z], [a, 0, -z]], self.i, interieur)
        quad([[-a, h, 0], [-a, h, -z], [-a, 0, 0], [-a, 0, -z]], self.c, lambda P: interieur(P) * .84)
        quad([[a, h, -z], [a, h, 0], [a, 0, -z], [a, 0, 0]], self.c, lambda P: interieur(P) * .78)
        quad([[-a, 0, -z], [a, 0, -z], [-a, 0, 0], [a, 0, 0]], self.v, lambda P: interieur(P) * .9)
        quad([[-a, h, -z], [a, h, -z], [-a, h, 0], [a, h, 0]], self.v, lambda P: interieur(P) * 1.1)
        for y in self.cl:
            quad([[-a, y, -z], [a, y, -z], [-a, y, -.06], [a, y, -.06]], self.v, lambda P: interieur(P) * 1.05, op=.80)
            trait3d(img, cam, [[-a, y, -.06], [a, y, -.06]], 7, "FFFFFF", .85)
        if contenu:
            contenu(zb)
        k = .10                                                                      # caisse : montants, dessus, socle
        quad([[-a - k, h + k, .0], [-a, h + k, .0], [-a - k, -k, .0], [-a, -k, .0]], self.c, .74)
        quad([[a, h + k, .0], [a + k, h + k, .0], [a, -k, .0], [a + k, -k, .0]], self.c, .66)
        quad([[-a, h + k, .0], [a, h + k, .0], [-a, h, .0], [a, h, .0]], self.c, .84)
        quad([[-a, 0, .0], [a, 0, .0], [-a, -k, .0], [a, -k, .0]], self.c, .50)
        c, s = math.cos(ouv), math.sin(ouv)
        X = lambda u, d=0.0: np.array([-a - k + u * c * (2 * a + 2 * k) - d * s, 0, .02 + u * s * (2 * a + 2 * k) + d * c])
        e = .20
        y0, y1 = -k, h + k

        def bord(u, d, y):
            q = X(u, d)
            return [q[0], y, q[2]]
        vu = cam.pos[0] - X(0)[0], cam.pos[2] - X(0)[2]
        face = -s * vu[0] + c * vu[1]                                                # > e : façade visible
        dd = lum * .55 * max(s, 0)
        if face > e:
            quad([bord(0, e, y1), bord(1, e, y1), bord(0, e, y0), bord(1, e, y0)], self.f, .62 + .34 * c)
            P = [bord(.93, e + .05, 2.25), bord(.93, e + .05, 1.35)]
            trait3d(img, cam, P, 34, "3A4A5A", .5 if c > .2 else 0)
            trait3d(img, cam, P, 24, "F4FAFF", 1.0 if c > .2 else 0)
        else:
            quad([bord(0, 0, y1), bord(1, 0, y1), bord(0, 0, y0), bord(1, 0, y0)], self.p, .50 + dd)
        quad([bord(1, 0, y1), bord(1, e, y1), bord(1, 0, y0), bord(1, e, y0)], self.c, .80)
