# -*- coding: utf-8 -*-
"""Décors et accessoires prêts à poser : soleil, lune, bancs de nuages, collines boisées, sable et traces de pas, vignettes
des jours, faisceaux. Aucune silhouette humaine : la présence se raconte par des traces, des objets, de la lumière."""
import functools
import math

import cv2
import numpy as np

from . import faune as F
from . import nature as V
from . import noyau as N
from . import ornement as O
from .base import (CX, H, TAU, W, Calque, Camera, Dessin, Etoiles, _projeter, brume, col, decoupe, degrade, doux, eclat, flou, floutex, fond, halo,
                   melange, mix, papier, pas, poser_libre, rayons_dieu, sat, sortie, vers8)


def soleil(R=120, c0="FFF3C4", c1="FFB23E", rayons=True):
    """Soleil de papier : couronnes superposées et rayons."""
    w = int(R * 3.6)
    x = w / 2
    t = np.zeros((w, w, 4), np.uint8)
    if rayons:
        for n, r1, a0, c in ((24, 1.62, 0, "F08A2C"), (24, 1.42, math.pi / 24, "FFA63A")):
            d = Dessin(w, w)
            O.petales(d, x, x, R * .9, R * r1, n, .62, a0).plein()
            d.rond(x, x, R * 1.06).plein()
            t = O._sur(t, decoupe(d.alpha(), c, c, ombre=(0, 4, 8, .30), bord=("FFE3A0", .4, 2)))
    for k, (q, a, b) in enumerate(((1.0, "FFC65A", "FF9E34"), (.84, "FFD67A", "FFB648"), (.66, c0, c1))):
        d = Dessin(w, w)
        d.rond(x, x, R * q).plein()
        t = O._sur(t, decoupe(d.alpha(), a, b, ombre=(0, 3, 7, .28), bord=("FFF6D8", .5, 2)))
    return t


def lune(R=95, croissant=0.0):
    """Lune de papier avec ses mers ; croissant 0 = pleine, ±1 = fin croissant (ombre à gauche ou à droite)."""
    w = int(R * 2.6)
    x = w / 2
    d = Dessin(w, w)
    d.rond(x, x, R).plein()
    m = d.alpha()
    t = decoupe(m, "F7F1DE", "C9C3B4", ombre=(0, 4, 9, .35), bord=("FFFFFF", .5, 2))
    r = np.random.default_rng(6)
    d = Dessin(w, w)
    for _ in range(15):
        a, q = r.uniform(0, TAU), R * r.uniform(.05, .72)
        d.rond(x + q * math.cos(a), x + q * math.sin(a), R * r.uniform(.05, .20)).plein()
    t = O._sur(t, decoupe(np.minimum(d.alpha(), m) * .55, "A9A294", "8E8779", ombre=None, relief=.2))
    if croissant:
        d = Dessin(w, w)
        d.rond(x + (1.0 - .62 * abs(croissant)) * R * (-1 if croissant > 0 else 1) * -.9, x, R * 1.02).plein()
        o = np.minimum(1 - d.alpha() if abs(croissant) < .01 else d.alpha(), m)
        n = Dessin(w, w)
        n.rond(x, x, R * 1.01).plein()
        omb = np.clip(n.alpha() * 1.0 - 0, 0, 1) * o
        t = O._sur(t, decoupe(omb * .93, "1A2348", "121A38", ombre=None, relief=0, grain=.03))
    return t


def banc_nuages(L, h, c0, c1, graine=1, bord=("FFF1D0", .4, 3), ombre=(0, 9, 16, .28)):
    d = Dessin(int(L * 1.25) + 40, int(h * 2.3) + 60)
    V.nuage(d, d.w / 2, d.h * .72, L, h, graine)
    return decoupe(d.alpha(), c0, c1, bord=bord, ombre=ombre)


def colline(w, tete, corps, amp, graine, freq=2.6, genre="colline", c0="6d3f55", c1="2a1a2c", plantes=None, herbe=None, lum=None,
            bord=("FFD9A0", .5, 2.5), ombre=(0, -7, 16, .32), pente=0.0, relief=.10):
    """Bande de terrain : (texture, y de crête par colonne dans la texture). tete = place au-dessus de la crête pour les arbres.
    plantes : fonction(dessin, y) ; herbe : (nombre, (hmin, hmax), graine)."""
    d = Dessin(w, tete + corps)
    y = V.crete(w, tete + amp, amp, graine, freq, genre) + pente * np.linspace(-1, 1, w)
    V.sol(d, y)
    if plantes:
        plantes(d, y)
    if herbe:
        V.herbe(d, y, herbe[0], herbe[1], herbe[2])
    return decoupe(d.alpha(), c0, c1, lum=lum, bord=bord, ombre=ombre, y0=max(tete - 200, 0), y1=tete + corps, relief=relief), y


def ile(w, tete, h, amp=26, graine=6, c0="46546E", c1="1E2740", plantes=None, herbe=(420, (8, 24), 5), bord=("FFE0A8", .8, 3), larg=.86, fr=2.2):
    """Île : terrain qui s'affine vers ses rives, eau visible devant. Renvoie (texture, crête, y du rivage dans la texture)."""
    d = Dessin(w, tete + h + 30)
    x = np.linspace(-1, 1, w)
    env = np.clip(1 - np.abs(x / larg) ** 3.2, 0, 1) ** .6
    y = tete + h - (h * .62 + amp * V.bruit1(w, graine, fr, 4, .45)) * env
    bas = tete + h + 14 * env * (1 + .5 * V.bruit1(w, graine + 5, 9, 3))
    k = np.where(env > 0.02)[0]
    k = np.arange(k[0], k[-1] + 1, 2)
    d.ligne(np.concatenate([np.column_stack([k, y[k]]), np.column_stack([k[::-1], bas[k[::-1]]])]), True).plein()
    if plantes:
        plantes(d, y)
    if herbe:
        yy = y[k[0]:k[-1]]
        V.herbe(d, yy, herbe[0], herbe[1], herbe[2], x0=float(k[0]))
    return decoupe(d.alpha(), c0, c1, bord=bord, ombre=(0, 7, 12, .40), y0=tete - 120, y1=tete + h), y, tete + h


# ---------------------------------------------------------------- sable et empreintes
@functools.lru_cache(maxsize=2)
def sable(w=1400, h=2000, c0="E8B878", c1="A8683A", graine=4):
    """Texture de sable ridé (vue de dessus)."""
    N.graine(11)
    a = N.bruit(w, h, 1.3, 2.1, .0035, .012, .4, 4, .5, 0, .9)
    N.graine(7)
    y = np.arange(h, dtype=np.float32)[:, None]
    ride = np.sin((y * .125 + a * 9.0)) * .5 + .5
    ride = ride ** 1.6
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    rgb = (col(c0) * (1 - .3 * g) + col(c1) * .3 * g) * (.74 + .34 * ride + .10 * a)[..., None]
    rgb *= (1 + .06 * papier(h, w, graine))[..., None]
    return vers8(rgb, np.ones((h, w), np.float32))


def dallage(w=1000, h=1400, c0="A8764A", c1="6E4628", nx=2, ny=3, graine=11):
    """Sol de dalles de pierre, vu de dessus : joints creux, arêtes éclairées, chaque dalle a sa nuance."""
    N.graine(graine)
    a = N.bruit(w, h, 2, 5, .0045, .0045, .3, 5, .55, 0, 1.0)
    b = N.bruit(w, h, 8, 1, .035, .035, .9, 4, .5)
    N.graine(7)
    r = np.random.default_rng(graine)
    n = r.uniform(.86, 1.10, (ny, nx)).astype(np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    lx, ly = w / nx, h / ny
    i, j = np.minimum((y // ly).astype(int), ny - 1), np.minimum((x // lx).astype(int), nx - 1)
    dx, dy = np.minimum(x % lx, lx - x % lx), np.minimum(y % ly, ly - y % ly)
    bord = np.minimum(dx, dy) + 2.5 * b
    g = np.clip(.5 + .5 * a, 0, 1)[..., None]
    rgb = (col(c0) * g + col(c1) * (1 - g)) * (n[i, j] * (1 + .10 * b))[..., None] * (1 + .06 * papier(h, w, 5))[..., None]
    rgb = rgb * (1 - .78 * np.exp(-(np.maximum(bord, 0) / 5.0) ** 2))[..., None]
    clair = np.exp(-((np.minimum(x % lx, y % ly) - 13) / 4.0) ** 2) * .22
    return vers8(np.clip(rgb * (1 + clair)[..., None], 0, 1), np.ones((h, w), np.float32))


def empreinte(L=120, gauche=True):
    """Trace de pied nu dans le sable : talon, bord extérieur, avant-pied et cinq orteils séparés par un bourrelet. Pointe vers le haut."""
    w, h = int(L * .8), int(L * 1.45)
    s = -1 if gauche else 1
    x = w / 2
    pied, doigts = Dessin(w, h), Dessin(w, h)
    P = [(.015, .47), (.115, .43), (.150, .33), (.130, .19), (.120, .05), (.150, -.08), (.192, -.18), (.165, -.255), (.060, -.285), (-.060, -.300), (-.165, -.270),
         (-.200, -.185), (-.160, -.085), (-.050, .02), (-.030, .13), (-.085, .24), (-.125, .34), (-.090, .44)]
    pied.courbe([(x + s * px * L, h / 2 + py * L) for px, py in P], True).plein()
    for px, py, rx, ry, a in ((-.142, -.415, .058, .078, -.10), (-.030, -.450, .037, .050, -.02), (.050, -.432, .034, .044, .10), (.118, -.392, .031, .040, .22), (.178, -.335, .028, .035, .38)):
        c = doigts.c
        c.save()
        c.translate(x + s * px * L, h / 2 + py * L)
        c.rotate(s * a)
        c.scale(rx * L, ry * L)
        doigts.rond(0, 0, 1).plein()
        c.restore()
    m = np.maximum(pied.alpha(), doigts.alpha())
    f = flou(m, L * .010)
    creux = flou(m, L * .030) * f                                                   # plus profond au centre de chaque appui
    ref = np.clip(flou(np.roll(m, int(L * .035), 0), L * .012) - f, 0, 1)            # bourrelet éclairé, du côté opposé à la lumière
    omb = np.clip(f - flou(np.roll(m, int(L * .045), 0), L * .016), 0, 1)
    a = np.clip(f * .50 + creux * .22 + omb * .60 + ref * .60, 0, 1)
    rgb = np.zeros((h, w, 3), np.float32) + col("5A2E18")
    rgb = rgb * (1 - omb[..., None] * .6) + ref[..., None] * col("FFE0A8") * 1.5
    return vers8(np.clip(rgb, 0, 1), a)


# ---------------------------------------------------------------- vignettes des jours
@functools.lru_cache(maxsize=10)
def vignette(jour, w=360, h=560):
    """Petite scène en papier découpé pour chacun des sept jours (Genèse 1,1 à 2,3). RGB float (h, w, 3)."""
    img = np.zeros((h, w, 3), np.float32)

    def f(ar):
        img[:] = degrade(ar, h)[:, None, :]

    def pose(t, x, y, ax=.5, ay=.5, **k):
        poser_libre(img, t, x, y, ax=ax, ay=ay, **k)

    def hl(x, y, r, c, a):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        q = ((xx - x) ** 2 + (yy - y) ** 2) / r ** 2
        img[:] += (np.exp(-q) * .7 + .3 / (1 + 4 * q))[..., None] * col(c) * a * np.clip(1 - img * .6, 0, 1)

    def terre(y, amp, g, c0, c1, plantes=None, herbe=None, genre="colline", fr=2.0):
        t, yy = colline(w + 60, 260, h, amp, g, fr, genre, c0, c1, plantes, herbe, bord=("FFE0A8", .45, 2), ombre=(0, -4, 9, .35))
        pose(t, w / 2, y, .5, 260 / t.shape[0])
        return yy
    if jour == 1:                                                                  # la lumière séparée des ténèbres (Gn 1, 4) : ni foyer ni rayon, sinon on y lit un lever de soleil
        f([(0, "0C1230"), (.6, "1B2756"), (1, "0A1026")])
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        lim = w * .50 + 20 * np.sin(y / 58 + .6) + 7 * np.sin(y / 21)
        m = np.clip(lim - x + .5, 0, 1)[..., None]
        jour_ = degrade([(0, "FFF6DE"), (.6, "FFE8B8"), (1, "FFF0CC")], h)[:, None] * (.93 + .07 * np.clip((lim - x) / (w * .5), 0, 1))[..., None]
        img[:] = img * (1 - .55 * np.exp(-np.maximum(x - lim, 0) / 16))[..., None] * (1 - m) + jour_ * m
        img[:] += (np.exp(-((x - lim) / 2.4) ** 2) * .8)[..., None] * col("FFF6DC") * (1 - .4 * m)
        for k in range(5):
            d = Dessin(w + 80, 90)
            q = np.arange(w + 80)
            V.sol(d, 26 + 9 * np.sin(q / (17 + 7 * k) + k * 2))
            pose(decoupe(d.alpha(), melange("4E68A8", "16244E", k / 4), melange("22366C", "080E24", k / 4), lum=[(w * .16, 50, w * .42, "FFE2A8", .62 - .06 * k)], bord=("FFF0C8", .6 - .08 * k, 2),
                         ombre=(0, -3, 6, .3)), w / 2, h * (.60 + .085 * k), .5, 26 / 90)      # des eaux, pas de terre au jour 1
    elif jour == 2:
        f([(0, "1E4E8C"), (.45, "7FB4D8"), (.62, "F2E2BE"), (.64, "2E6E98"), (1, "0E2C52")])
        hl(w * .5, h * .60, w * .5, "FFF0CC", .5)
        for k, (x, y, L, hh) in enumerate(((.25, .16, .9, 54), (.80, .27, .8, 46), (.35, .40, .7, 34))):
            pose(banc_nuages(w * L, hh, "FFF6E6", "A9C6DA", k + 4), w * x, h * y)
        for k in range(5):
            d = Dessin(w + 80, 90)
            x = np.arange(w + 80)
            V.sol(d, 26 + 10 * np.sin(x / (19 + 6 * k) + k * 2.6))
            pose(decoupe(d.alpha(), melange("6FB6CC", "18507E", k / 4), melange("2E7DA0", "0A2446", k / 4), bord=("E8FBFF", .6, 2), ombre=(0, -3, 6, .3)),
                 w / 2, h * (.64 + .08 * k), .5, 26 / 90)
    elif jour == 3:
        f([(0, "3E8E9E"), (.5, "BFDCB0"), (.66, "FFE9B4"), (1, "6A8E4A")])
        hl(w * .6, h * .52, w * .5, "FFF0B8", .5)
        terre(h * .56, 26, 3, "8FB56A", "4E7A44")
        terre(h * .66, 22, 5, "5F8F4C", "2E5A36", lambda d, y: (V.arbre(d, 95, y[95], 185, 3), V.arbre(d, 335, y[335], 150, 8, "cypres"), V.arbre(d, 285, y[285], 120, 9, "cypres")))
        terre(h * .84, 14, 9, "35633A", "12301F", lambda d, y: [V.ble(d, 60 + 26 * k, y[60 + 26 * k] + 8, 92 + 14 * math.sin(k * 2), .12 * math.sin(k), k) for k in range(5)] and
              V.fougere(d, 330, y[330] + 8, 100, 0, 3), (160, (12, 34), 3))
    elif jour == 4:
        f([(0, "0C1440"), (.5, "2A2F70"), (.78, "8A5A8A"), (1, "2A1C40")])
        Et = Etoiles(120, 5, 0, h * .7, 0, w, .8)
        Et.z[:] = 20
        N.semer(img, np.column_stack([Et.x, Et.y, Et.r, Et.c, .4 + .6 * Et.m]), 0)
        hl(w * .30, h * .34, w * .42, "FFC25A", .8)
        pose(soleil(48), w * .30, h * .34)
        hl(w * .74, h * .52, w * .26, "BFD2FF", .5)
        pose(lune(34, .7), w * .74, h * .52)
        terre(h * .80, 26, 12, "3A2E58", "141028", None, None, "montagne", 2.4)
        terre(h * .90, 12, 4, "1C1834", "0A0816")
    elif jour == 5:
        f([(0, "F2A46A"), (.34, "FFD99A"), (.52, "FFF0C4"), (.54, "3C93A8"), (1, "0C3350")])
        hl(w * .5, h * .50, w * .45, "FFF3CC", .7)
        for k, (x, y, s, p) in enumerate(((.30, .16, 46, .08), (.62, .26, 38, .30), (.20, .35, 28, .72), (.80, .13, 26, .55))):
            d = Dessin(160, 160)
            F.oiseau(d, 80, 80, s, p, "grue")
            pose(decoupe(d.alpha(), "7A3A34", "4A2230", bord=("FFE8C0", .5, 2), ombre=(0, 4, 7, .25)), w * x, h * y)
        for k in range(4):
            d = Dessin(w + 80, 300)
            x = np.arange(w + 80)
            V.sol(d, 26 + 9 * np.sin(x / (18 + 6 * k) + k * 2.2))
            pose(decoupe(d.alpha() * .92, melange("7CD0D0", "1C6480", k / 3), melange("2E88A0", "082A48", k / 3), bord=("F0FFFF", .6, 2), ombre=(0, -3, 6, .3)),
                 w / 2, h * (.54 + .10 * k), .5, 26 / 300)
            if k in (1, 2, 3):
                d = Dessin(190, 130)
                F.poisson(d, 95, 65, 46 + 8 * (k == 2), .25 if k != 2 else -.3, k, "simple")
                pose(decoupe(d.alpha(), ("F6C46A", "F2A15A", "FFE0A0")[k - 1], "B5602E", bord=("FFF3D0", .5, 2), ombre=(0, 4, 7, .35)), w * (.28, .66, .40)[k - 1], h * (.70, .80, .90)[k - 1],
                     sx=(1, -1, 1)[k - 1])
    elif jour == 6:
        f([(0, "E8925A"), (.45, "FFD08A"), (.62, "FFEFC0"), (1, "B5703A")])
        hl(w * .62, h * .50, w * .34, "FFF6D8", 1.0)
        terre(h * .60, 20, 6, "D9945A", "A8623E", lambda d, y: V.arbre(d, 90, y[90], 170, 4, "acacia"))
        terre(h * .74, 14, 8, "9A5A38", "5E3226")
        for e, s, x, y in (("girafe", 78, .22, .755), ("elephant", 112, .66, .785)):
            a = F.Animal(e, s, "6E3A2C", "3A1C1C", n=4, bord=("FFD9A0", .6, 2))
            pose(a.im[1], w * x, h * y, a.ax, a.ay)
        terre(h * .86, 10, 11, "5A3022", "24120F", None, (150, (10, 30), 4))
        a = F.Animal("cerf", 56, "2E1712", "150A0A", n=4, bord=("FFC98A", .5, 2))
        pose(a.im[2], w * .27, h * .965, a.ax, a.ay)
    else:
        f([(0, "F0A85A"), (.40, "FFD58A"), (.60, "FFF4CC"), (.62, "F2B868"), (1, "8A4A2A")])
        hl(w / 2, h * .58, w * .55, "FFF0BE", 1.0)
        for k in range(3):
            d = Dessin(w, w)
            d.rond(w / 2, w / 2, w * (.13 + .10 * k)).trait(2.4)
            pose(decoupe(d.alpha() * (.75 - .2 * k), "FFF8E0", "FFE3A0", ombre=None, relief=0), w / 2, h * .46)
        pose(soleil(40, rayons=False), w / 2, h * .46)
        terre(h * .66, 16, 7, "C97F46", "8E4E30", lambda d, y: (V.arbre(d, 330, y[330], 190, 12, "olivier"), V.palmier(d, 80, y[80], 210, 3)))
        terre(h * .84, 8, 3, "6A3A26", "2E1712", None, (120, (10, 26), 8))
    img *= (1 + .04 * papier(h, w, 3))[..., None]
    return np.clip(img, 0, 1.2)


def faisceau(img, x0, y0, x1, y1, l0, l1, c, op, t=0.0, graine=0):
    """Faisceau de lumière évasé entre deux points (additif, bords doux, grain mouvant)."""
    if op <= .003:
        return
    d = Dessin(W // 4, H // 4)
    a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    for k in range(5):
        q = (k + 1) / 5
        P = [(x0 + math.cos(a) * l0 * q, y0 + math.sin(a) * l0 * q), (x1 + math.cos(a) * l1 * q, y1 + math.sin(a) * l1 * q),
             (x1 - math.cos(a) * l1 * q, y1 - math.sin(a) * l1 * q), (x0 - math.cos(a) * l0 * q, y0 - math.sin(a) * l0 * q)]
        d.c.set_source_rgba(1, 1, 1, .26)
        d.ligne([(u / 4, v / 4) for u, v in P], True).plein()
    m = cv2.GaussianBlur(d.alpha(), (0, 0), 3.2)
    b = N.bruit(W // 4, H // 4, graine * 3.0, -t * .9, .030, .008, t * .25 + graine, 3, .5)
    N.ajouter(img, (m * (.78 + .55 * b))[..., None] * col(c), op, True)
