# -*- coding: utf-8 -*-
"""Le voyage dans les livres : accessoires et plans du format « documentaire long » (demande de Nathan du 29/12/2026 : « beaucoup trop rapide et
pas assez dans le détail […] une vidéo documentaire, comme un voyage à travers les livres, une expérience vivante et d'aventure »).

Le spectateur est le voyageur : on ne montre jamais qui tient la lanterne (aucune main, aucune silhouette). Contenu du module :

  Lanterne        le fil rouge du voyage ; elle éclaire, se balance, s'éteint, se rallume
  eclairer        lumière mobile qui sculpte une image sombre (grotte, table, parchemin)
  Relief3D        décor en relief qui se dresse sur un livre ouvert, comme dans un livre animé
  anneau_roche    paroi de grotte percée ; en les empilant, on y entre
  jarre, rouleau  poterie à couvercle, rouleau de parchemin
  fragment        morceau de parchemin aux bords déchirés, vrai texte hébreu fourni
  MerPlafond      les eaux d'en haut : une mer suspendue, vue par-dessous
  GrandPoisson, Banc, Lezard     faune qui manquait
  PorteMonde      une porte étoilée numérotée s'ouvre sur un monde (un plan) et la caméra y entre

RÈGLE ABSOLUE : ni Dieu, ni prophète, ni ange, ni silhouette humaine, ni main, ni visage. Un livre sacré n'est jamais posé au sol."""
import functools
import math

import cv2
import numpy as np

from . import decors as D
from . import faune as F
from . import nature as V
from . import noyau as N
from . import objets as B
from . import objets3d as T
from . import ornement as O
from . import typo as Y
from . import vie as K
from .base import (CX, H, IVOIRE, OR, OR_CLAIR, TAU, TURQUOISE, W, Calque, Camera, Dessin, Etoiles, Poussieres, brume, col, decoupe, degrade, doux, eclat, flou, floutex, fond, halo,
                   image8, melange, mix, papier, pas, poser_libre, rayons_dieu, rebond, ressort, sat, sortie, vers8)
from .montage import Plan


# ================================================================ lumière
@functools.lru_cache(maxsize=1)
def _g8():
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    return x * 8 + 4, y * 8 + 4


def eclairer(img, sources, amb=(.10, .11, .16)):
    """Multiplie l'image par une carte de lumière : sources = [(x, y, rayon, couleur, force), …], amb = lumière ambiante."""
    gx, gy = _g8()
    m = np.zeros(gx.shape + (3,), np.float32) + np.float32(amb)
    for x, y, r, c, f in sources:
        d = ((gx - x) ** 2 + (gy - y) ** 2) / (r * r)
        m += ((np.exp(-d * 1.1) * .85 + .15 / (1 + 3 * d)) * f)[..., None] * col(c)
    img *= cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    return img


def vacille(t, k=0.0):
    """Tremblement naturel d'une flamme (autour de 1)."""
    return 1 + .05 * math.sin(t * 9.1 + k) * math.sin(t * 3.7 + 2 * k) + .035 * math.sin(t * 15.3 + 3 * k)


# ================================================================ lanterne
@functools.lru_cache(maxsize=2)
def _lanterne():
    w, h = 400, 640
    x = w / 2

    def dessin(fn, c0, c1, **k):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), c0, c1, y0=0, y1=h, **k)

    def verre(d):
        d.courbe([(x - 84, 176), (x - 104, 260), (x - 108, 340), (x - 100, 420), (x - 84, 478), (x + 84, 478), (x + 100, 420), (x + 108, 340), (x + 104, 260), (x + 84, 176)], True).plein()

    def montants_dos(d):
        for s in (-1, 1):
            d.courbe([(x + s * 34, 176), (x + s * 42, 330), (x + s * 34, 478)]).trait(7)

    def chapeau(d):
        d.courbe([(x - 20, 74), (x - 34, 104), (x - 78, 134), (x - 116, 160), (x + 116, 160), (x + 78, 134), (x + 34, 104), (x + 20, 74)], True, .35).plein()
        d.c.rectangle(x - 104, 158, 208, 22)
        d.plein()

    def jours(d):
        for k in range(5):
            u = (k - 2) / 2
            O.etoile(d, x + 66 * u, 140 - 14 * (1 - u * u), 8, 8, .55).plein()

    def cage(d):
        for s in (-1, 1):
            d.courbe([(x + s * 92, 172), (x + s * 112, 260), (x + s * 116, 340), (x + s * 108, 420), (x + s * 92, 482)]).trait(13)
        d.courbe([(x, 176), (x, 478)]).trait(6)
        for y in (262, 396):
            d.courbe([(x - 112, y), (x, y + 10), (x + 112, y)]).trait(6)

    def pied(d):
        d.c.rectangle(x - 112, 474, 224, 24)
        d.plein()
        d.courbe([(x - 100, 498), (x - 124, 532), (x - 128, 548), (x + 128, 548), (x + 124, 532), (x + 100, 498)], True, .3).plein()
        d.c.rectangle(x - 134, 544, 268, 18)
        d.plein()

    def anneau(d):
        d.rond(x, 34, 24).trait(9)
        d.c.rectangle(x - 9, 56, 18, 24)
        d.plein()
    or_ = dict(bord=("FFE9B0", .75, 4), ombre=(0, 6, 10, .5), relief=.30, grain=.07)
    m = Dessin(w, h)
    verre(m)
    a = m.alpha()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.exp(-(((xx - x) / 74) ** 2 + ((yy - 372) / 120) ** 2))
    dos = vers8(np.clip(col("8A4A1C") * (1 - g[..., None]) + col("FFD27A") * g[..., None], 0, 1), a * (.30 + .30 * g))
    dos = O._sur(dos, dessin(montants_dos, "6A421E", "3A2210", ombre=None, relief=.2))
    face = dessin(cage, "D39A48", "7A4A1E", **or_)
    # reflet du verre
    d = Dessin(w, h)
    d.courbe([(x - 78, 210), (x - 86, 300), (x - 80, 400), (x - 66, 400), (x - 70, 300), (x - 62, 210)], True).plein()
    face = O._sur(decoupe(flou(d.alpha(), 5) * .30, "FFF6DC", ombre=None, relief=0, grain=0), face)
    for fn in (pied, chapeau, anneau):
        face = O._sur(face, dessin(fn, "D9A04C", "6E4218", **or_))
    face = O._sur(face, dessin(jours, "FFF0C0", "FFC868", ombre=None, relief=0, grain=0))
    return dos, face


class Lanterne:
    """Lanterne de voyageur, suspendue par son anneau : (x, y) = anneau."""
    PY = 34                                                         # ordonnée de l'anneau dans la texture

    def __init__(self):
        self.dos, self.face = _lanterne()

    def flamme(self, x, y, ech, ang):
        """Place de la flamme à l'écran."""
        c, s = math.cos(ang), math.sin(ang)
        v = 380 - self.PY
        return x - v * s * ech, y + v * c * ech

    def poser(self, img, x, y, ech=1.0, ang=0.0, t=0.0, allumee=1.0, lueur=1.0, penche=0.0, op=1.0):
        """allumee 0..1 : force de la flamme ; penche : flamme couchée par le vent ; lueur : force du halo sur le décor."""
        fx, fy = self.flamme(x, y, ech, ang)
        v = vacille(t)
        if allumee > 0:
            halo(img, fx, fy, 620 * ech ** .7, "FFA84A", .42 * lueur * allumee * v)
        g = np.float32((.52, .50, .56)) * (1 - allumee) + np.float32((1.06, 1.0, .92)) * allumee
        poser_libre(img, self.dos, x, y, ech, ang, op * (.55 + .45 * allumee), teinte=tuple(g), ax=.5, ay=self.PY / 640)
        if allumee > .02:
            B.feu(img, fx + 26 * penche * ech, fy + 74 * ech, 74 * ech * (1 + .3 * abs(penche)), 190 * ech * v * (.45 + .55 * allumee) * (1 - .35 * abs(penche)), t, min(allumee * 1.2, 1), 7)
            halo(img, fx, fy, 120 * ech, "FFE2A0", .85 * allumee * v)
        poser_libre(img, self.face, x, y, ech, ang, op, teinte=tuple(g), ax=.5, ay=self.PY / 640)
        if allumee > .02:
            halo(img, fx, fy, 210 * ech, "FFC46A", .42 * allumee * v)
        return fx, fy


def fumee_filet(img, x, y, t, op=1.0, haut=520, c="9FB0D0"):
    """Filet de fumée qui monte d'une mèche éteinte."""
    if op <= .01:
        return
    d = Dessin(W // 2, H // 2)
    for q, (a, e) in enumerate(((1.0, 7), (.55, 15), (.28, 30))):
        P = []
        for k in range(26):
            u = k / 25
            P.append(((x + (10 + 74 * u) * math.sin(t * 1.5 - u * 5.2 + q * .5) * u ** .8 + 16 * math.sin(t * .7 + 3 * u)) / 2, (y - haut * u) / 2))
        for k in range(25):
            u = k / 25
            d.c.set_source_rgba(1, 1, 1, a * (1 - u) ** 1.2 * min(u * 9, 1) * .8)
            d.ligne([P[k], P[k + 1]]).trait(e * (.35 + 1.1 * u) / 2)
    m = cv2.GaussianBlur(d.alpha(), (0, 0), 2.2)
    N.ajouter(img, m[..., None] * col(c), .62 * op, True)


# ================================================================ livre animé (relief qui se dresse)
class Relief3D:
    """Plans de papier dressés sur un livre ouvert (repère de objets3d.Livre). plans : [(texture, largeur, hauteur, z, délai)], du fond vers l'avant."""

    def __init__(self, plans):
        self.pl = plans

    @staticmethod
    def placer(P, base, ang, ech, incl):
        ci, si, c, s = math.cos(incl), math.sin(incl), math.cos(ang), math.sin(ang)
        x, y, z = P[..., 0] * ech, P[..., 1] * ech, P[..., 2] * ech
        y, z = y * ci - z * si, y * si + z * ci
        return np.stack([base[0] + x * c + z * s, base[1] + y, base[2] - x * s + z * c], -1)

    def poser(self, img, cam, base, ech, ang, incl, u, t, lum=(1, 1, 1), y0=.07):
        """u 0..1 : dressé."""
        for k, (tex, L, h, z, d) in enumerate(self.pl):
            a = rebond(sat((u - d) / .45), 1.1) * math.pi / 2
            if a <= .02:
                continue
            a += .012 * math.sin(t * 1.4 + 1.7 * k)
            X, Vv = np.meshgrid(np.linspace(-L / 2, L / 2, 5), np.linspace(1, 0, 3))
            P = np.stack([X, y0 + Vv * h * math.sin(a), z - Vv * h * math.cos(a)], -1)
            T.nappe(img, None, cam, self.placer(P, base, ang, ech, incl), tex, np.float32(lum) * (.55 + .50 * math.sin(min(a, math.pi / 2))))


@functools.lru_cache(maxsize=4)
def relief_monde(genre="bible"):
    """Le même petit monde pour les deux livres, dans la couleur de chacun : une arche de ciel, des montagnes, des arbres, des collines, des vagues."""
    ciel, mont, bois, coll, eau_, fil = dict(
        bible=(("2C2560", "F4A45C"), ("FFE6B8", "C98A4C"), ("7A3F1C", "3E1D0E"), ("E3A24A", "8A4E1E"), ("FFF4D6", "E2AC55"), "FFE2A0"),
        coran=(("0A1C58", "45BFD0"), ("D4F8F4", "4F9FBE"), ("0F4C72", "071F3E"), ("4FBCC6", "155A80"), ("EDFFFE", "6CCBD8"), "FFE2A0"))[genre]
    w = 1200

    def net(t):
        """Bords francs, comme une découpe de livre animé (et aucune ligne parasite en haut de la texture)."""
        t = t.copy()
        t[:8] = 0
        t[:, :8] = 0
        t[:, -8:] = 0
        return t

    def terre(tete, corps, amp, g, fr, sorte, c, plantes=None, herbe=None, bord=("FFFFFF", .6, 4)):
        return net(D.colline(w, tete, corps, amp, g, fr, sorte, c[0], c[1], plantes, herbe, bord=bord, ombre=(0, 6, 12, .5))[0])
    # arche de ciel
    h, R = 1560, 560
    arc = lambda d, r: (d.c.move_to(600 - r, h - 6), d.c.line_to(600 - r, 40 + R), d.c.arc(600, 40 + R, r, math.pi, TAU), d.c.line_to(600 + r, h - 6))
    d = Dessin(w, h)
    arc(d, R)
    d.c.close_path()
    d.plein()
    t = decoupe(d.alpha(), *ciel, y0=0, y1=h * .82, bord=(fil, .9, 6), ombre=(0, 8, 14, .5), relief=.14)
    d = Dessin(w, h)
    for r, e in ((R - 18, 7), (R - 34, 2.5)):
        arc(d, r)
        d.trait(e)
    for k in range(7):
        d.c.new_sub_path()
        d.c.arc(600, 40 + R + 130, R - 120 - 52 * k, math.pi * 1.04, math.pi * 1.96)
        d.trait(2.6)
    t = O._sur(t, decoupe(d.alpha(), fil, melange(fil, ciel[1], .35), ombre=(0, 2, 4, .4), relief=.2, grain=0))
    d = Dessin(w, h)
    for x, y, L, a, g in ((330, 520, 330, 74, 3), (860, 420, 300, 66, 6), (690, 700, 360, 80, 9)):
        V.nuage(d, x, y, L, a, g)
    t = O._sur(t, decoupe(d.alpha(), "FFFFFF", melange(ciel[1], "FFFFFF", .55), ombre=(0, 8, 12, .4), bord=("FFFFFF", .6, 3)))
    ar = lambda *Q: (lambda d, y: [V.palmier(d, x, y[x], a, g) if k == "palmier" else V.arbre(d, x, y[x], a, g, k) for x, a, g, k in Q])
    pl = [(net(t), 1.50, 1.50 * h / w, -.46, 0.0),
          (terre(190, 640, 230, 5, 2.7, "montagne", mont), 1.56, 1.56 * 830 / w, -.24, .09),
          (terre(440, 250, 30, 8, 2.0, "colline", bois, ar((150, 330, 3, "cypres"), (235, 270, 5, "cypres"), (985, 400, 7, "palmier"), (1095, 310, 9, "palmier"), (560, 250, 11, "olivier")), (380, (10, 34), 4)), 1.60, 1.60 * 690 / w, -.02, .18),
          (terre(210, 215, 26, 12, 2.4, "colline", coll, ar((330, 170, 15, "olivier"), (800, 200, 18, "chene")), (420, (12, 40), 6)), 1.64, 1.64 * 425 / w, .18, .27)]
    d = Dessin(w, 250)
    x = np.arange(w)
    d.ligne(np.vstack([np.column_stack([x, 92 + 26 * np.sin(x / 46) - 20 * np.abs(np.sin(x / 92 + .4))]), [(w - 6, 246), (6, 246)]]), True).plein()
    pl.append((net(decoupe(d.alpha(), eau_[0], eau_[1], bord=("FFFFFF", .9, 5), ombre=(0, 5, 9, .4))), 1.68, 1.68 * 250 / w, .40, .36))
    return Relief3D(pl)


# ================================================================ grotte
def _bord_bruite(w, h, cx, cy, rx, ry, graine, rug=.16):
    """Distance normalisée à une ouverture irrégulière (1 = bord)."""
    r = np.random.default_rng(graine)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = (x - cx) / rx, (y - cy) / ry
    a = np.arctan2(dy, dx)
    f = np.ones_like(a)
    for k in range(2, 8):
        f += rug / k * 1.3 * np.sin(k * a + r.uniform(0, TAU)) * r.uniform(.5, 1)
    N.graine(graine)
    f += rug * .55 * N.bruit(w, h, graine * 1.7, graine * .9, .010, .010, graine * .3, 5, .55)
    N.graine(7)
    return np.hypot(dx, dy) / f


def anneau_roche(cx=540, cy=960, rx=330, ry=430, graine=1, c0="8A5A3E", c1="3A2218", w=1500, h=2400, lisere=("FFCB8A", .75, 5), clair=None, strate=120):
    """Paroi de roche percée d'une ouverture irrégulière centrée en (cx, cy) (dans la texture). Strates, fissures, arête éclairée."""
    d = _bord_bruite(w, h, cx, cy, rx, ry, graine)
    m = np.clip((d - 1) * min(rx, ry) / 1.6 + .5, 0, 1).astype(np.float32)
    t = decoupe(m, c0, c1, y0=0, y1=h, bord=lisere, ombre=(0, 10, 26, .75), relief=.30, grain=.09, graine=graine % 5 + 1,
                lum=[(cx, cy, max(rx, ry) * 1.5, clair or "FFB45A", .16)])
    N.graine(graine + 40)
    s = N.bruit(w, h, 1.3, graine, .0020, .0032, graine * .2, 5, .55)                 # ondulation des strates
    q = N.bruit(w, h, 4.1, graine, .012, .012, .7, 5, .5, 1, .6)                      # éclats
    e = N.bruit(w, h, 7.7, graine, .0060, .0060, 1.1, 4, .5)                          # bancs plus ou moins épais
    N.graine(7)
    y = np.arange(h, dtype=np.float32)[:, None]
    L = y / strate + 2.6 * s + .55 * e                                                # bancs de roche superposés, comme des feuilles de papier déchirées
    f1 = L - np.floor(L)
    L2 = y / (strate * .36) + 5.2 * s + .9 * e
    f2 = L2 - np.floor(L2)
    g = .74 + .40 * f1 ** 1.3 + .13 * f2 + .14 * (q - .5) + .16 * e
    g += .42 * np.exp(-((1 - f1) / .045) ** 2) - .34 * np.exp(-(f1 / .06) ** 2)        # arête éclairée, creux dessous
    f = t.astype(np.float32)
    f[..., :3] = np.minimum(f[..., :3] * g[..., None], f[..., 3:4])
    return np.clip(f, 0, 255).astype(np.uint8)


@functools.lru_cache(maxsize=4)
def jarre(h=520, c0="C98A58", c1="6A3C22", couvercle=True):
    """Jarre de terre cuite à couvercle, comme celles des grottes de Qumrân (haute, cylindrique, petites anses absentes)."""
    w = h * .62
    X, Yy = lambda u: w / 2 + u * h, lambda v: h * .97 - v * h * .93

    def corps(d):
        d.courbe([(X(-.10), Yy(0)), (X(-.175), Yy(.05)), (X(-.205), Yy(.22)), (X(-.205), Yy(.52)), (X(-.19), Yy(.68)), (X(-.125), Yy(.775)), (X(-.118), Yy(.82)),
                  (X(.118), Yy(.82)), (X(.125), Yy(.775)), (X(.19), Yy(.68)), (X(.205), Yy(.52)), (X(.205), Yy(.22)), (X(.175), Yy(.05)), (X(.10), Yy(0))], True).plein()

    def filets(d):
        for v in (.10, .16, .60, .655, .70):
            q = .205 if .2 < v < .55 else .196 if v < .2 else .19
            d.courbe([(X(-q), Yy(v)), (X(0), Yy(v - .022)), (X(q), Yy(v))]).trait(h * .006)

    def bouchon(d):
        d.courbe([(X(-.150), Yy(.825)), (X(-.135), Yy(.875)), (X(-.055), Yy(.915)), (X(-.042), Yy(.955)), (X(.042), Yy(.955)), (X(.055), Yy(.915)), (X(.135), Yy(.875)), (X(.150), Yy(.825))], True, .4).plein()

    def ombre_flanc(d):
        d.courbe([(X(.205), Yy(.52)), (X(.205), Yy(.22)), (X(.175), Yy(.05)), (X(.10), Yy(0)), (X(.03), Yy(0)), (X(.10), Yy(.2)), (X(.11), Yy(.55)), (X(.06), Yy(.78)), (X(.125), Yy(.775)), (X(.19), Yy(.68))], True).plein()
    C = [(corps, c0, c1), (ombre_flanc, "2A140A", "1A0C06", dict(ombre=None, relief=0, bord=None, grain=.04, opaque=.34)), (filets, "5A3018", "3A1E10", dict(ombre=None, relief=.2, bord=None, grain=0))]
    if couvercle:
        C.append((bouchon, melange(c0, "FFFFFF", .10), melange(c0, c1, .6)))
    return B._piler(w, h, C, .5, .97)


@functools.lru_cache(maxsize=4)
def rouleau(L=460, c0="E9CE9A", c1="A0713E"):
    """Rouleau de parchemin posé, vu de trois quarts : tranche en spirale, lien de cuir."""
    w, h = L * 1.1, L * .34
    X, Yy = lambda u: w / 2 + u * L, lambda v: h * .55 + v * L
    r = .115

    def tube(d):
        d.courbe([(X(-.43), Yy(-r)), (X(0), Yy(-r * 1.04)), (X(.43), Yy(-r)), (X(.43), Yy(r)), (X(0), Yy(r * 1.04)), (X(-.43), Yy(r))], True, .2).plein()
        d.rond(X(-.43), Yy(0), L * .046, L * r).plein()

    def bout(d):
        d.rond(X(.43), Yy(0), L * .046, L * r).plein()

    def spirale(d):
        P = []
        for k in range(110):
            a = k * .30
            q = 1 - k / 118
            P.append((X(.43) + L * .042 * q * math.cos(a), Yy(0) + L * r * .92 * q * math.sin(a)))
        d.ligne(P).trait(L * .0055)

    def lignes(d):
        g = np.random.default_rng(4)
        for k in range(5):
            y = -r * .72 + r * .36 * k
            x = -.40
            while x < .36:
                l = g.uniform(.02, .07)
                d.ligne([(X(x), Yy(y)), (X(min(x + l, .37)), Yy(y))]).trait(L * .0042)
                x += l + .018

    def lien(d):
        d.courbe([(X(-.05), Yy(-r * 1.05)), (X(-.03), Yy(0)), (X(-.05), Yy(r * 1.05))]).trait(L * .026)
    G = dict(ombre=None, relief=.1, bord=None, grain=0)
    return B._piler(w, h, [(tube, c0, c1), (lignes, "8A6238", "6A4624", dict(G, opaque=.55)), (bout, melange(c0, "FFFFFF", .2), melange(c0, c1, .5)), (spirale, "6A4424", "4A2E18", G), (lien, "7A3E22", "4A2212", dict(ombre=(0, 2, 4, .4), relief=.25))], .5, .88)


def fragment(lignes, w=1180, h=1240, taille=92, inter=118, graine=5, c0="C89A5E", c1="7A4E28", encre="24140A"):
    """Morceau de parchemin aux bords rongés, portant un vrai texte hébreu (lignes de droite à gauche). Renvoie (parchemin sans texte, texte (masque),
    boîtes des mots [(ligne, mot, x0, y0, x1, y1)])."""
    from PIL import Image, ImageDraw
    N.graine(graine + 3)
    n1, n2 = N.bruit(w, h, 1, 2, .0052, .0052, .3, 6, .58), N.bruit(w, h, 5, 1, .022, .022, .8, 5, .55)
    ta = N.bruit(w, h, 9, 4, .0040, .0040, .1, 5, .55, 0, 1.2)
    N.graine(7)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    b = np.minimum(np.minimum(x - 70, w - 70 - x), np.minimum(y - 70, h - 70 - y))
    m = np.clip((b + 62 * n1 + 20 * n2) / 2.2 + .5, 0, 1)
    # deux trous et une fente : l'usure du temps
    for cx, cy, rx, ry in ((w * .30, h * .66, 46, 62), (w * .72, h * .80, 30, 24)):
        m *= np.clip((np.hypot((x - cx) / rx, (y - cy) / ry) + .5 * n2 - 1) * 16 + .5, 0, 1)
    base = decoupe(m.astype(np.float32), c0, c1, y0=0, y1=h, bord=("FFE2AE", .8, 5), ombre=(0, 16, 26, .65), relief=.34, grain=.10)
    f = base.astype(np.float32)
    g = (1 + .20 * ta + .10 * n2 - .26 * np.exp(-np.maximum(b + 62 * n1, 0) / 46))[..., None]
    f[..., :3] = np.minimum(f[..., :3] * g, f[..., 3:4])
    base = np.clip(f, 0, 255).astype(np.uint8)
    d = Dessin(w, h)
    for k in range(len(lignes) + 1):                                                 # réglure à la pointe sèche : le texte y est suspendu
        yy = 250 + inter * k - taille * .74
        d.ligne([(60, yy), (w - 60, yy)]).trait(1.5)
    base = O._sur(base, decoupe(d.alpha() * m * .32, "5A3818", ombre=None, relief=0, grain=0))
    im = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(im)
    P = Y.police("hebreu", taille)
    esp = taille * .30
    boites = []
    for k, l in enumerate(lignes):
        xx, yy = w - 128, 250 + inter * k
        for q, mot in enumerate(l.split()):
            L = P.getlength(mot, direction="rtl")
            dr.text((xx - L, yy), mot, font=P, fill=255, anchor="ls", direction="rtl")
            boites.append((k, q, xx - L, yy - taille * .78, xx, yy + taille * .16))
            xx -= L + esp
    tx = np.asarray(im, np.float32) / 255 * m
    tx = tx * np.clip(.86 + .35 * n2 + .25 * ta, .30, 1)                             # encre inégale
    return base, tx.astype(np.float32), boites


# ================================================================ mers
class MerPlafond:
    """Les eaux d'en haut (Genèse 1,7) : crêtes de papier retournées, suspendues au-dessus de nous ; la lumière filtre à travers."""

    def __init__(self, n=4, c0="7CD6E2", c1="0F4C78", graine=4, amp=56, ecume="F2FEFF"):
        r = np.random.default_rng(graine)
        self.c = []
        for k in range(n):
            u = k / max(n - 1, 1)
            w, h = 2300, 1000
            x = np.arange(w)
            y = 130 + amp * (.55 + .6 * u) * (.6 * np.sin(x / (118 + 62 * u) + r.uniform(0, 6)) + .5 * np.abs(np.sin(x / (164 + 66 * u) + r.uniform(0, 6))) * 2 - .5) + 7 * V.bruit1(w, graine + k, 24, 3)
            d = Dessin(w, h)
            d.ligne(np.vstack([np.column_stack([x, y]), [(w, h), (0, h)]]), True).plein()
            t = decoupe(d.alpha(), melange(c0, c1, .10 + .50 * u), melange(c0, c1, .40 + .60 * u), bord=(ecume, .95, 5), ombre=(0, -8, 18, .38), y0=50, y1=h)[::-1].copy()
            self.c.append((Calque(t, W / 2, 0, 5.4 - 3.6 * u, ax=.5, ay=1 - 130 / h), r.uniform(0, 6), 1 if k % 2 else -1))

    def poser(self, img, cam, t, y, pas_y=84, houle=1.0, teinte=(1, 1, 1), op=1.0):
        """y : hauteur du ventre de la vague la plus lointaine ; les plus proches pendent plus haut."""
        for k, (c, p, s) in enumerate(self.c):
            c.poser(img, cam, dx=s * 140 * math.sin(t * .50 + p) + 100 * s * math.sin(t * .17 + 2 * p), dy=y - pas_y * k + 18 * houle * math.sin(t * 1.15 + p), rot=.016 * houle * math.sin(t * .8 + p), teinte=teinte, op=op)


class Gouttes:
    """Gouttes qui perlent sous une surface puis tombent."""

    def __init__(self, n=70, graine=3, c="EAFBFF"):
        r = np.random.default_rng(graine)
        self.n, self.c = n, col(c)
        self.x, self.p, self.z, self.per = r.uniform(-60, W + 60, n), r.uniform(0, 1, n), r.uniform(.8, 3.4, n), r.uniform(1.5, 3.4, n)

    def poser(self, img, t, y0, y1, op=1.0):
        if op <= .01:
            return
        d = Dessin(W // 2, H // 2)
        for i in range(self.n):
            u = ((t / self.per[i] + self.p[i]) % 1.0)
            k = 1 / self.z[i]
            v = max(u - .25, 0) / .75
            y = y0 + 10 * min(u / .25, 1) + (y1 - y0) * v * v
            L = 10 + 120 * v * k
            d.c.set_source_rgba(1, 1, 1, min(.95 * k + .1, .9) * (1 - v ** 6))
            d.ligne([(self.x[i] / 2, y / 2), (self.x[i] / 2, (y - L) / 2)]).trait(max(2.0 * k, .7))
        N.ajouter(img, d.alpha()[..., None] * self.c, .85 * op, True)


# ================================================================ faune du voyage
class GrandPoisson:
    """Très grand poisson de papier, écailles découpées, corps qui ondule. L : longueur en pixels ; nage vers la droite."""

    def __init__(self, L=1100, c0="F0B45E", c1="6A2E2A", n=26, graine=2, bord=("FFF0C8", .8, 4), ecaille="FFE6AE"):
        self.im, self.n = [], n
        w, h = int(L * 1.18), int(L * .62)
        u = np.linspace(0, 1, 40)                                                     # 0 : museau, 1 : racine de la queue
        haut = .155 * np.sin(np.pi * u ** .62) ** .8 * (1 - .30 * u) + .010
        bas = .135 * np.sin(np.pi * u ** .70) ** .85 * (1 - .30 * u) + .010
        for k in range(n):
            ph = TAU * k / n
            y = .042 * np.sin(u * 4.3 - ph) * u ** 1.25
            X, Yy = lambda q: w * .93 - q * L * .82, lambda q: h * .50 + q * L
            ax = lambda q: float(np.interp(q, u, y))

            def corps(d):
                d.courbe([(X(a), Yy(b - c)) for a, b, c in zip(u, y, haut)] + [(X(a), Yy(b + c)) for a, b, c in zip(u[::-1], y[::-1], bas[::-1])], True).plein()

            def nageoires(d):
                q1 = .06 * math.sin(4.3 - ph + .7)
                qx, qy = X(1.0), Yy(ax(1))
                d.courbe([(qx + L * .03, qy - L * .018), (qx - L * .07, qy - L * (.13 - q1)), (qx - L * .16, qy - L * (.20 - q1)), (qx - L * .115, qy + L * q1 * .5), (qx - L * .16, qy + L * (.20 + q1)),
                          (qx - L * .07, qy + L * (.13 + q1)), (qx + L * .03, qy + L * .018)], True).plein()
                d.courbe([(X(.26), Yy(ax(.26) - .13)), (X(.40), Yy(ax(.4) - .235)), (X(.58), Yy(ax(.58) - .215)), (X(.72), Yy(ax(.72) - .10))], True).plein()
                d.courbe([(X(.52), Yy(ax(.52) + .10)), (X(.62), Yy(ax(.62) + .185)), (X(.72), Yy(ax(.72) + .165)), (X(.74), Yy(ax(.74) + .06))], True).plein()

            def pectorale(d):
                b = .05 * math.sin(ph + .8)
                d.courbe([(X(.24), Yy(ax(.24) + .035)), (X(.32), Yy(ax(.3) + .12 + b)), (X(.42), Yy(ax(.4) + .175 + b)), (X(.40), Yy(ax(.4) + .10 + b * .5)), (X(.32), Yy(ax(.3) + .03))], True).plein()

            def ecailles(d):
                for j in range(9):
                    for i in range(17):
                        q = .245 + .042 * i + (.021 if j % 2 else 0)
                        if q > .93:
                            continue
                        v = -.82 + 1.64 * j / 8
                        e = float(np.interp(q, u, haut if v < 0 else bas))
                        if abs(v) * e < e - .012:
                            d.c.new_sub_path()
                            d.c.arc(X(q), Yy(ax(q) + v * e), L * .0145 * (1.15 - .45 * q), math.pi * .5, math.pi * 1.5)
                d.trait(L * .0034)

            def details(d):
                d.courbe([(X(.185), Yy(ax(.18) - .085)), (X(.215), Yy(ax(.2))), (X(.185), Yy(ax(.18) + .075))]).trait(L * .006)
                d.courbe([(X(.004), Yy(ax(0) + .016)), (X(.045), Yy(ax(.05) + .030)), (X(.085), Yy(ax(.08) + .026))]).trait(L * .0045)
                for a0 in (.40, .47, .54, .61):
                    d.ligne([(X(a0), Yy(ax(a0) - .150)), (X(a0 + .025), Yy(ax(a0) - .205))]).trait(L * .003)

            def oeil(d):
                d.rond(X(.098), Yy(ax(.1) - .034), L * .0125).plein()
            G = dict(ombre=None, relief=.12, grain=0)
            q = lambda fn, a, b, **o: self._c(w, h, fn, a, b, **o)
            t = q(nageoires, melange(c0, c1, .30), c1, bord=bord, ombre=(0, 8, 14, .4), relief=.2)
            t = O._sur(t, q(corps, c0, c1, bord=bord, ombre=(0, 10, 18, .45), relief=.28))
            t = O._sur(t, q(ecailles, ecaille, melange(ecaille, c1, .45), **G))
            t = O._sur(t, q(details, melange(c1, "000000", .35), melange(c1, "000000", .5), **G))
            t = O._sur(t, q(oeil, "FFF6DC", "FFD98A", **G))
            self.im.append(O._sur(t, q(pectorale, melange(c0, "FFFFFF", .12), melange(c0, c1, .6), bord=bord, ombre=(0, 8, 12, .45), relief=.2)))

    @staticmethod
    def _c(w, h, fn, a, b, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, y0=0, y1=h, **o)

    def texture(self, t, vit=.55):
        return self.im[int(t * vit * self.n) % self.n]


class Banc:
    """Banc de petits poissons qui tourne d'un seul mouvement."""

    def __init__(self, n=60, taille=(20, 46), graine=1, couleurs=(("FFD98A", "D8783A"), ("BDF0EE", "3E9CB4"), ("FFB48A", "B8503A")), k=14):
        r = np.random.default_rng(graine)
        self.k = k
        self.tex = []
        for a, b in couleurs:
            L = []
            for i in range(k):
                d = Dessin(150, 100)
                F.poisson(d, 78, 50, 44, 0, TAU * i / k)
                L.append(decoupe(d.alpha(), a, b, bord=("FFFFFF", .7, 3), ombre=(0, 4, 6, .30), relief=.2))
            self.tex.append(L)
        self.n = n
        self.u, self.v, self.p, self.s, self.c = r.normal(0, 1, n), r.normal(0, 1, n), r.uniform(0, 1, n), r.uniform(*taille, n), r.integers(0, len(couleurs), n)
        self.z = r.uniform(1.2, 4.5, n)

    def poser(self, img, cam, t, x, y, larg=420, haut=190, sens=1, op=1.0, teinte=(1, 1, 1), incl=0.0):
        for i in np.argsort(-self.z):
            w = 1 + .16 * math.sin(t * .8 + 6 * self.p[i])
            px = x + self.u[i] * larg * w * .62 + 26 * math.sin(t * 1.1 + 9 * self.p[i])
            py = y + self.v[i] * haut * w * .62 + 16 * math.sin(t * 1.7 + 12 * self.p[i])
            X, Yy, k = cam.point(px, py, self.z[i])
            if -80 < X < W + 80 and -80 < Yy < H + 80:
                T_ = self.tex[self.c[i]][int((t * 2.2 + self.p[i]) * self.k) % self.k]
                poser_libre(img, T_, X, Yy, self.s[i] / 44 * k * .92, incl + .10 * math.sin(t * 1.3 + 7 * self.p[i]), op, teinte=teinte, sx=sens)


class Lezard:
    """Lézard de papier vu de dessus, qui rampe vers le haut de la texture."""

    def __init__(self, L=520, c0="C8B04A", c1="4A5A28", n=20, bord=("FFF6C0", .7, 3)):
        self.im, self.n = [], n
        w, h = int(L * .62), int(L * 1.12)
        for k in range(n):
            ph = TAU * k / n
            u = np.linspace(0, 1, 44)
            am = .040 + .075 * u ** 1.6
            x = w / 2 + L * am * np.sin(u * 6.4 - ph)
            y = h * .055 + L * u
            e = L * np.interp(u, [0, .05, .11, .17, .22, .34, .48, .56, .72, 1], [.030, .070, .094, .070, .078, .112, .092, .054, .026, .004])
            d = Dessin(w, h)
            for q, s0 in ((.235, 0.0), (.50, math.pi)):                              # pattes avant puis arrière
                i = int(q * 43)
                for s in (-1, 1):
                    a = math.sin(ph + s0 + (0 if s > 0 else math.pi)) * .55
                    bx, by = x[i] + s * L * .035, y[i]
                    cx, cy = bx + s * L * .115, by - L * (.045 + .040 * a) * (1 if q < .4 else -1)
                    px, py = cx + s * L * .035, cy - L * (.060 + .055 * a)
                    F._membre(d, [(bx, by), (cx, cy), (px, py)], [L * .040, L * .028, L * .018])
                    for z in (-.8, -.3, .3, .8):
                        d.ligne([(px, py), (px + L * .034 * math.sin(z + .3 * s), py - L * .036 * math.cos(z))]).trait(L * .008)
            F._membre(d, list(zip(x, y)), list(e))
            t = decoupe(d.alpha(), c0, c1, y0=0, y1=h, bord=bord, ombre=(8, 14, 14, .50), relief=.36, grain=.06)
            d = Dessin(w, h)
            for i in range(5, 34, 2):
                d.rond(x[i], y[i], max(e[i] * .17, 1.2)).plein()
            for s in (-1, 1):
                d.rond(x[3] + s * L * .026, y[3], L * .0085).plein()
            self.im.append(O._sur(t, decoupe(d.alpha(), "3A2E12", "2A2410", ombre=None, relief=.15, grain=0)))

    def poser(self, img, x, y, t, ech=1.0, rot=0.0, teinte=(1, 1, 1), vit=1.0, op=1.0):
        poser_libre(img, self.im[int(t * vit * self.n) % self.n], x, y, ech, rot, op, teinte=teinte)


# ================================================================ portes
class PorteMonde(Plan):
    """« On avance de porte en porte » : une porte étoilée porte le numéro d'une sourate ; elle s'ouvre, la caméra la franchit et entre dans un monde.
    Une sous-classe donne monde(t) (l'image derrière la porte) et prépare la sienne dans decor()."""
    numero, quand_numero, quand_ouvre, duree_ouverture = 7, None, None, 1.5
    etalon, voile_st = "coran", "040A24"
    lueur_porte = "FFE6B0"
    gerbe = True                                                                    # des grains de lumière jaillissent à l'ouverture (non quand le texte interdit tout point brillant)

    def preparer(self):
        self.tn = self.v(self.quand_numero) if self.quand_numero is not None else self.t0 + .5
        self.to = self.v(self.quand_ouvre) if self.quand_ouvre is not None else self.t0 + 1.8
        self.affiche = [f"numéro de sourate sur la porte : {self.numero}"]
        self.p = T.Portes(620, 2060, "23509E", "0C2150", 206)
        self.ros = O.rosace(300)
        # le mur autour de la porte : on ne voit pas de bord pendant l'approche
        self.po_ = Poussieres(120, 18, (.75, .95, 1), 2.5, 0, H, (4, -12))
        self.lv_ = K.LampeVerre()
        self.decor()

    def decor(self):
        """Crochet : textures du monde."""

    def monde(self, t):
        raise NotImplementedError

    def image(self, t):
        o = doux((t - self.to) / self.duree_ouverture)
        img = self.monde(t)
        if o >= .999:
            return img
        x, y = 540, 905
        n = len(str(self.numero))
        nuit = 1 - .62 * (1 - pas(0, .5, o))                                          # derrière la porte close, le monde est dans l'ombre
        if nuit < 1:
            img *= nuit
        on = pas(self.tn - .10, self.tn + .15, t)
        halo(img, x, y, 460 + 300 * o, self.lueur_porte, (.30 + .25 * on) * (1 - pas(.55, 1, o)))
        cam = T.Cam3D((0, 0, mix(5.05, 4.55, sat((t - self.t0) / max(self.to - self.t0, .5))) - 3.55 * o ** 1.7), (0, 0, 0), 1900, 540, 960, 0)
        k = 1900 / cam.pos[2]
        base = img.copy() if o > .72 else None
        g = np.float32((.58, .68, .98)) * (1 - .10 * o)
        self.p.rendre(img, cam, .92 * o, 620 / 413.0, 2060 / 413.0, lum=g, lueur=tuple(np.float32((1.0, .78, .46)) * .70 * (.25 * on + o)))
        if base is not None:
            v = pas(.72, .98, o)
            img = cv2.addWeighted(img, 1 - v, base, v, 0)
        if on > 0 and o < .9:                                                            # la lumière du monde passe déjà par les étoiles ajourées
            rayons_dieu(img, x, y, .34 * on * (1 - o), (1, .88, .64), .74, .92, 40, .968)
        z_ = (k / (1900 / 5.05)) ** 1.25
        for i, c_ in enumerate((-1, 1)):                                                  # deux lampes veillent de part et d'autre ; on passe entre elles
            self.lv_.poser(img, x + c_ * 402 * z_, y - 640 * z_, t, .30 + .70 * on, 1.02 * z_, 2 * i, 1 - pas(.55, .85, o))
        K.trainee(img, lambda q: (x + 262 * math.cos(3.1 * (q - self.tn)), y + 262 * math.sin(3.1 * (q - self.tn))), t, 70, 1.1, ("FFE6B0", "FFFFFF", "8AE4F0"), 3.0, (0, 40), 90, .95 * (1 - pas(.1, .5, o)), 81, self.tn - .1, self.to + .3)
        if self.gerbe:
            K.trainee(img, lambda q: (x + 30 * math.sin(40 * q), y + 760 * math.sin(97.3 * q)), t, 170, 1.3, ("FFE6B0", "FFFFFF", "8AE4F0"), 3.2, (0, -30), 420, .95, 83, self.to + .05, self.to + .8)          # la porte s'entrouvre : une gerbe de lumière
        a = 1 - pas(.18, .60, o)                                                        # le médaillon est là dès le début ; il s'éclaire quand la voix dit son numéro
        if a > 0:
            e = .92 * (1 + .06 * math.sin(math.pi * sat((t - self.tn + .1) / .5))) * (1 + 1.5 * o ** 1.5) * (k / 413.0) ** .5
            halo(img, x, y, 330 * e, "FFE6B0", .55 * a * (.20 + .80 * on))
            poser_libre(img, self.ros, x, y, e, .10 * (t - self.tn), a, teinte=(mix(.62, 1.0, on),) * 3)
            Y.ecrire(img, str(self.numero), x, y + (62, 54, 44)[n - 1], "titre", (190, 160, 128)[n - 1], IVOIRE, mix(.50, 1, on) * a, 0, .7, 0, ech=e, note=False)
        self.po_.poser(img, Camera(z=.3 * o), t, .6 * (1 - o))
        return img

    def sons_porte(self):
        return [(self.tn - .12, "medaillon", dict(k=3)), (self.tn - .1, "lampes", dict(n=3, pas=.09)), (self.to, "porte", {})]


# ================================================================ galerie des jours
@functools.lru_cache(maxsize=9)
def tableau(jour, w=520, h=800, numero=True):
    """Une journée de la Genèse dans une arche d'or, comme un tableau (scènes de decors.vignette)."""
    v = D.vignette(jour)
    W_, H_ = w + 140, h + 170
    d = Dessin(W_, H_)
    O.arc_plein(d.c, W_ / 2, 60 + h, w, h)
    d.plein()
    m = d.alpha()
    im = cv2.resize(np.clip(v, 0, 1).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    rgb = np.zeros((H_, W_, 3), np.float32)
    x0 = (W_ - w) // 2
    rgb[60:60 + h, x0:x0 + w] = np.clip(im, 0, 1)
    t = vers8(rgb, m)
    d = Dessin(W_, H_)
    O.arcade(d, W_ / 2, 60 + h, w + 16, h + 8, 26)
    f = decoupe(d.alpha(), "FFE2A0", "9A6224", bord=("FFF6DC", .8, 4), ombre=(0, 10, 18, .55), relief=.38)
    t = O._sur(t, f)
    d = Dessin(W_, H_)                                                                # seuil : deux degrés
    for k, (l, h_) in enumerate(((w + 76, 26), (w + 120, 30))):
        d.c.rectangle(W_ / 2 - l / 2, 60 + h + 4 + 26 * k, l, h_)
        d.plein()
    t = O._sur(t, decoupe(d.alpha(), "F0C478", "8A5622", bord=("FFF6DC", .7, 4), ombre=(0, 8, 14, .5), relief=.34, y0=60 + h, y1=60 + h + 64))
    if numero:
        d = Dessin(W_, H_)
        d.rond(W_ / 2, 60 + h + 40, 50).plein()
        t = O._sur(t, decoupe(d.alpha(), "1B3A7A", "0A1840", bord=("FFE2A0", .9, 5), ombre=(0, 6, 10, .5), relief=.3))
        a, _, _ = Y._tex(str(jour), "titre", 58, tuple(col(IVOIRE)), 0, 0)
        z = np.zeros((H_, W_, 4), np.uint8)
        q = a[..., 3] > 8
        ys, xs = np.where(q)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        y, x = int(60 + h + 40 - a.shape[0] / 2), int(W_ / 2 - a.shape[1] / 2)
        z[y:y + a.shape[0], x:x + a.shape[1]] = a
        t = O._sur(t, z)
    return t


@functools.lru_cache(maxsize=2)
def mur_etude(c0="6E5474", c1="2A2040", w=1600, h=2300, cx=800, base=1130, larg=560, haut=720, brise=False):
    """Mur d'une salle d'étude ancienne : assises de pierre, fenêtre (vide) en plein cintre, ou en arc brisé avec un treillis étoilé en haut (brise).
    Renvoie la texture."""
    d = Dessin(w, h)
    d.c.rectangle(0, 0, w, h)
    d.plein()
    m = d.alpha()
    f = Dessin(w, h)
    (O.arc_brise if brise else O.arc_plein)(f.c, cx, base, larg, haut)
    f.plein()
    vide = f.alpha()
    m = np.clip(m - vide, 0, 1)
    t = decoupe(m, c0, c1, y0=0, y1=h, bord=("FFD9A8", .75, 6), ombre=(0, 12, 26, .6), relief=.20, grain=.09)
    # assises : joints creux et arêtes claires, chaque pierre a sa nuance
    r = np.random.default_rng(8)
    g = np.ones((h, w), np.float32)
    y = 0
    k = 0
    while y < h:
        e = int(r.uniform(96, 132))
        x = -int(r.uniform(0, 160))
        while x < w:
            l = int(r.uniform(170, 300))
            a, b = max(x + 4, 0), min(x + l - 4, w)
            if b > a:
                q = np.linspace(1.08, .90, e)[:, None] * r.uniform(.86, 1.12)
                g[y + 4:min(y + e - 4, h), a:b] = q[4:e - 4][:max(min(y + e - 4, h) - y - 4, 0)]
                g[y + 4:y + 7, a:b] *= 1.22
            for z in (x, x + l):
                pass
            x += l
        g[max(y - 4, 0):y + 4] = .62
        y += e
        k += 1
    n = N.bruit(w, h, 2.2, 3.1, .008, .008, .4, 5, .55)
    g = cv2.GaussianBlur(g, (0, 0), 1.3) * (1 + .16 * n)
    a = t.astype(np.float32)
    a[..., :3] = np.minimum(a[..., :3] * g[..., None], a[..., 3:4])
    t = np.clip(a, 0, 255).astype(np.uint8)
    # encadrement de la fenêtre et appui
    d = Dessin(w, h)
    if brise:
        e = Dessin(w, h)
        O.tracer_segments(e, O.etoiles8(112, 7, 8), 1, 7.0, cx, base - haut * .62)
        e.c.rectangle(cx - larg / 2, base - haut * .52, larg, 9)
        e.plein()
        k = e.alpha() * vide * (np.arange(h)[:, None] < base - haut * .52 + 9)
        t = O._sur(t, decoupe(k.astype(np.float32), melange(c0, "FFE2B0", .35), melange(c1, "B07A4A", .30), y0=base - haut, y1=base, bord=("FFF0CC", .7, 3), ombre=(0, 5, 8, .5), relief=.3))
        O.arc_brise(d.c, cx, base, larg + 30, haut + 22)
        d.trait(30)
    else:
        O.arcade(d, cx, base, larg + 20, haut + 10, 26)
    d.c.rectangle(cx - larg / 2 - 60, base - 6, larg + 120, 40)
    d.plein()
    t = O._sur(t, decoupe(d.alpha(), melange(c0, "FFE2B0", .55), melange(c1, "B07A4A", .45), bord=("FFF0CC", .8, 5), ombre=(0, 12, 20, .55), relief=.34))
    return t


@functools.lru_cache(maxsize=16)
def corail(h=300, graine=1, c0="FF9A7A", c1="A8344A"):
    """Corail de papier : éventail, tubes ou branches, selon la graine. Pied au milieu du bas de la texture."""
    w = int(h * 1.15)
    r = np.random.default_rng(graine)
    d = Dessin(w, h + 20)
    x, y = w / 2, h + 8
    if graine % 3 == 0:
        for k in range(7):
            a = (k - 3) * .17 + r.normal(0, .04)
            H_ = h * (.95 - .10 * abs(k - 3)) * r.uniform(.85, 1)
            P = [(x + math.sin(a) * H_ * u + 9 * math.sin(6 * u + k), y - H_ * u * math.cos(a)) for u in np.linspace(0, 1, 9)]
            for i in range(8):
                d.ligne([P[i], P[i + 1]]).trait(h * .075 * (1.05 - .35 * i / 8))
            d.rond(P[-1][0], P[-1][1], h * .042).plein()
    elif graine % 3 == 1:
        def br(x, y, L, a, e, n):
            x1, y1 = x + math.sin(a) * L, y - math.cos(a) * L
            d.ligne([(x, y), (x1, y1)]).trait(e)
            if n:
                for s in (-1, 0, 1):
                    if r.uniform() < .88:
                        br(x1, y1, L * r.uniform(.62, .80), a + s * r.uniform(.34, .56) + r.normal(0, .06), e * .74, n - 1)
            else:
                d.rond(x1, y1, e * .72).plein()
        br(x, y, h * .30, 0, h * .070, 4)
    else:
        for k in range(26):
            a = (k - 12.5) * .092
            P = [(x + math.sin(a * u ** .7) * h * .92 * u, y - math.cos(a * u) * h * .92 * u) for u in np.linspace(0, 1, 8)]
            d.courbe(P).trait(h * .014)
        for q in (.35, .5, .65, .8, .92):
            d.courbe([(x + math.sin((k - 12.5) * .092) * h * .92 * q, y - math.cos((k - 12.5) * .092 * q) * h * .92 * q) for k in range(26)]).trait(h * .010)
    return decoupe(d.alpha(), c0, c1, y0=0, y1=h, bord=("FFFFFF", .6, 3), ombre=(0, 8, 12, .4), relief=.32)


class OiseauHaut:
    """Oiseau vu de dessus ou de dessous, ailes déployées : corps, deux ailes à rémiges, queue en éventail. Vole vers la droite de la texture ;
    s : demi-envergure en pixels ; bout : couleur du bout des ailes (cigogne) ou None."""

    def __init__(self, s=120, aile=("FFFFFF", "B8C8E4"), corps=("FFFFFF", "D8E0F0"), bout=("3A3A52", "1A1A2A"), n=18, bec="E88A3A", bord=("FFFFFF", .7, 3), vitesse=1.2):
        self.im, self.v, self.n = [], vitesse, n
        w = int(s * 2.3) + 24
        c = w / 2
        for k in range(n):
            ph = TAU * k / n
            e = .70 + .30 * math.cos(ph)                                                 # raccourci de l'aile qui monte ou descend
            rec = -.10 * math.sin(ph)                                                   # le bout traîne derrière
            X, Y_ = lambda u: c + u * s, lambda v: c + v * s

            def aile_(d, pointe=False):
                for q in (-1, 1):
                    av = [(.17, .05), (.27, .24 * e), (.25, .50 * e), (.12 + rec * .6, .78 * e), (-.06 + rec, 1.0 * e)]
                    ar = []
                    for j, v in enumerate((.90, .78, .66, .54, .42, .30, .18)):
                        ar += [(-.22 + rec * (v ** 2) - .05 * (1 - v), v * e + .030), (-.13 + rec * v ** 2, v * e - .030)]
                    P = [(X(a), Y_(q * b)) for a, b in av + ar + [(-.16, .05)]]
                    d.courbe(P, True, .35).plein()

            def bouts(d):
                aile_(d)
                d.c.set_operator(1 and __import__("cairocffi").OPERATOR_DEST_IN)
                for q in (-1, 1):
                    d.c.rectangle(0, Y_(q * .62 * e) if q > 0 else 0, w, w if q > 0 else Y_(-.62 * e))
                d.c.fill()
                d.c.set_operator(__import__("cairocffi").OPERATOR_OVER)

            def corps_(d):
                d.courbe([(X(-.42), Y_(-.10)), (X(-.28), Y_(-.055)), (X(0), Y_(-.085)), (X(.22), Y_(-.055)), (X(.44), Y_(-.030)), (X(.56), Y_(-.036)), (X(.62), Y_(0)),
                          (X(.56), Y_(.036)), (X(.44), Y_(.030)), (X(.22), Y_(.055)), (X(0), Y_(.085)), (X(-.28), Y_(.055)), (X(-.42), Y_(.10)), (X(-.38), Y_(0))], True, .5).plein()

            def bec_(d):
                d.ligne([(X(.59), Y_(-.018)), (X(.76), Y_(0)), (X(.59), Y_(.018))], True).plein()

            def tr(fn, a, b, **o):
                d = Dessin(w, w)
                fn(d)
                return decoupe(d.alpha(), a, b, y0=0, y1=w, **o)
            t = tr(bec_, bec, melange(bec, "000000", .25), ombre=None, relief=0, grain=0)
            t = O._sur(t, tr(aile_, *aile, bord=bord, ombre=(0, 5, 8, .30), relief=.18))
            if bout:
                t = O._sur(t, tr(bouts, *bout, bord=bord, ombre=None, relief=.12))
            t = O._sur(t, tr(corps_, *corps, bord=bord, ombre=(0, 3, 5, .35), relief=.25))
            self.im.append(t)

    def texture(self, t, ph=0.0):
        return self.im[int((t * self.v + ph) * self.n) % self.n]


# ================================================================ matière informe
def strates(n, k, pal, bord="7C9CF0", ombre=.55, lum=.55, larg=.055):
    """Champ (h, w) entre 0 et 1 -> feuilles de papier empilées (courbes de niveau) : k feuilles, palette [(0..1, couleur), …], arête éclairée, ombre portée."""
    g = np.minimum(cv2.resize(n.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * k, k - .45)
    b = np.floor(g)
    f = g - b
    lut = degrade(pal, 256)
    img = lut[np.clip(b / k * 255, 0, 255).astype(np.int32)]
    s = .82 + .22 * f - ombre * np.exp(-f / (larg * 2.4))
    img = img * s[..., None]
    img += (lum * np.exp(-((1 - f) / larg) ** 2) * (.35 + .65 * b / k))[..., None] * col(bord)
    return img.astype(np.float32)


class Tourbillon:
    """Le « tohu-bohu » : des feuilles de papier sombre qui tournent en spirale vers un gouffre. Aucune étoile, aucun astre."""

    def __init__(self, graine=3, cx=540, cy=900, bras=1.35):
        N.graine(graine)
        n = 768
        ex, ey = .0062, .0084
        q = lambda i, j: N.bruit(n, n, 1.3 + i * n * ex, 2.7 + j * n * ey, ex, ey, .4, 4, .46, 0, 1.0)
        a, b, c, d = q(0, 0), q(1, 0), q(0, 1), q(1, 1)                                 # suite du même bruit : raccord en angle et en profondeur
        N.graine(7)
        u = np.linspace(0, 1, n, dtype=np.float32)
        ux, uy = u[None], u[:, None]
        e = (a * ux + b * (1 - ux)) * uy + (c * ux + d * (1 - ux)) * (1 - uy)
        e = (e - e.min()) / (e.max() - e.min())
        self.n, self.tex = n, e.astype(np.float32)
        w, h = W // 4, H // 4
        x, y = np.meshgrid(np.arange(w, dtype=np.float32) * 4 + 2 - cx, (np.arange(h, dtype=np.float32) * 4 + 2 - cy) * 1.12)
        r = np.hypot(x, y) + 1e-3
        self.r = r
        self.a = np.arctan2(y, x) / TAU
        self.l = np.log(r / 1100.0)
        self.b = bras

    def champ(self, t, tour=.030, chute=.040):
        u = ((self.a + self.b * self.l * .28 + t * tour) % 1.0) * self.n
        v = ((self.l * .34 - t * chute) % 1.0) * self.n
        g = cv2.remap(self.tex, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        return cv2.GaussianBlur(g, (0, 0), .8)

    def image(self, t, pal, k=8, gouffre=250, **o):
        g = self.champ(t)
        p = np.clip((self.r - gouffre * .30) / (gouffre * 1.5), 0, 1)
        p = p * p * (3 - 2 * p)
        img = strates(np.clip(g * (.35 + .65 * p) + .10 * p, 0, .999), k, pal, **o)
        return img * cv2.resize(.02 + .98 * p, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]


def recadrer(img, z, cx, cy, x=None, y=None):
    """Zoom de prise de vue : agrandit l'image de z autour du point (cx, cy), amené en (x, y) à l'écran (au même endroit par défaut)."""
    if abs(z - 1) < 1e-3 and x is None and y is None:
        return img
    x, y = cx if x is None else x, cy if y is None else y
    return cv2.warpAffine(img, np.float32([[z, 0, x - z * cx], [0, z, y - z * cy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def feuille_parchemin(w, h, graine=19, c="F2D9A4"):
    """Grande feuille de parchemin clair, bords brunis et irréguliers (texture)."""
    N.graine(graine)
    a = N.bruit(w, h, 1, 2, .0022, .0022, .5, 5, .55, 0, 1.0)
    b = N.bruit(w, h, 4, 7, .014, .014, 1.5, 4, .5)
    N.graine(7)
    rgb = np.empty((h, w, 3), np.float32)
    rgb[:] = col(c)
    rgb *= (1 + .13 * a + .05 * b)[..., None] * (1 + .055 * papier(h, w, 3))[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bx = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy))
    rgb *= (1 - .55 * np.exp(-(bx + 34 * a) / 70))[..., None]
    return vers8(np.clip(rgb, 0, 1), np.clip((bx - 16 - 26 * np.abs(b)) / 3, 0, 1))
