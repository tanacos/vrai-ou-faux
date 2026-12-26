# -*- coding: utf-8 -*-
"""Accessoires en papier découpé et effets de matière pour la série : arche, tente, puits, ville, temple, barque, tablettes…
et feu, pluie, neige, sable, pétales, braises, éclair, vagues, serpent.

RÈGLE ABSOLUE : ni Dieu, ni prophète, ni ange, ni silhouette humaine, ni visage. Lieux, objets, animaux, traces, lumière.

Un objet = Objet(tex, ax, ay) : (ax, ay) est le point posé au sol. Poser : ob.calque(x, y, z).poser(img, cam) ou
ob.poser(img, x, y, ech). Un effet = fonction(img, …, t) appelée à chaque image."""
import functools
import math

import cv2
import numpy as np

from . import faune as F
from . import nature as V
from . import noyau as N
from . import ornement as O
from .base import H, TAU, W, Calque, Dessin, col, decoupe, halo, melange, mix, pas, poser_libre, sat, sortie


class Objet:
    def __init__(self, tex, ax=.5, ay=.98):
        self.tex, self.ax, self.ay = tex, ax, ay

    def calque(self, x, y, z=2.0, ech=1.0, **k):
        return Calque(self.tex, x, y, z, ech, ax=self.ax, ay=self.ay, **k)

    def poser(self, img, x, y, ech=1.0, rot=0.0, op=1.0, teinte=(1, 1, 1), sx=1.0):
        poser_libre(img, self.tex, x, y, ech, rot, op, 0, teinte, self.ax, self.ay, sx)


def _piler(w, h, couches, ax=.5, ay=.98):
    """couches : [(fonction(d), couleur haute, couleur basse, options de decoupe)], de la plus lointaine à la plus proche."""
    t = None
    for fn, c0, c1, *k in couches:
        d = Dessin(int(w), int(h))
        fn(d)
        q = decoupe(d.alpha(), c0, c1, **{**dict(ombre=(0, 5, 9, .45), bord=("FFE3B0", .45, 2.5), relief=.16), **(k[0] if k else {})})
        t = q if t is None else O._sur(t, q)
    return Objet(t, ax, ay)


PLAT = dict(ombre=None, relief=0, bord=None, grain=.02)
GRAVE = dict(ombre=None, relief=.25, bord=None, grain=0)


def _rect(d, x, y, w, h):
    d.c.rectangle(x, y, w, h)
    d.plein()


@functools.lru_cache(maxsize=4)
def arche(L=900, c0="9A6238", c1="4A2A18"):
    """Grande arche de bois : coque bordée, cabine à toit, fenêtre éclairée."""
    w, h = L * 1.08, L * .62
    X, Y = lambda u: w / 2 + u * L, lambda v: h * .95 - v * L

    def coque(d):
        d.courbe([(X(-.5), Y(.24)), (X(-.44), Y(.10)), (X(-.30), Y(.015)), (X(0), Y(0)), (X(.30), Y(.015)), (X(.44), Y(.10)), (X(.5), Y(.24)), (X(.36), Y(.205)), (X(0), Y(.19)), (X(-.36), Y(.205))], True).plein()

    def bordes(d):
        for k in range(6):
            v = .03 + .031 * k
            d.courbe([(X(-.47 + .05 * abs(k - 5) * .4), Y(v + .045)), (X(-.2), Y(v + .004)), (X(.2), Y(v + .004)), (X(.47 - .05 * abs(k - 5) * .4), Y(v + .045))]).trait(2.6)
        for k in range(13):
            u = -.40 + .8 * k / 12
            d.ligne([(X(u), Y(.02 + .10 * abs(u) ** 2)), (X(u * 1.05), Y(.19 + .10 * abs(u) ** 2))]).trait(1.6)

    def cabine(d):
        _rect(d, X(-.27), Y(.36), L * .54, L * .19)

    def toit(d):
        d.ligne([(X(-.32), Y(.35)), (X(-.22), Y(.455)), (X(.22), Y(.455)), (X(.32), Y(.35))], True).plein()

    def lames(d):
        for k in range(11):
            d.ligne([(X(-.27 + .054 * k), Y(.36)), (X(-.27 + .054 * k), Y(.19))]).trait(1.8)
        for k in range(1, 4):
            d.ligne([(X(-.32 + .025 * k), Y(.35 + .026 * k)), (X(.32 - .025 * k), Y(.35 + .026 * k))]).trait(1.8)

    def baies(d):
        for u in (-.19, -.095, 0, .095, .19):
            O.arc_plein(d.c, X(u), Y(.245), L * .040, L * .060)
    return _piler(w, h, [(cabine, c0, melange(c0, c1, .6)), (coque, c0, c1), (toit, melange(c0, "FFFFFF", .12), c0), (lambda d: (bordes(d), lames(d)), melange(c1, "000000", .3), c1, GRAVE),
                         (baies, "FFE9A8", "FFB84A", PLAT)], .5, .95)


@functools.lru_cache(maxsize=6)
def tente(h=300, c0="B0703C", c1="5A3220", raies="F0D09A"):
    """Tente de nomades : toile tendue sur trois mâts, bandes claires, entrée sombre."""
    w = h * 2.5
    X, Y = lambda u: w / 2 + u * h, lambda v: h * 1.08 - v * h * .95

    def toile(d):
        d.courbe([(X(-1.12), Y(0)), (X(-.70), Y(.56)), (X(-.52), Y(.74)), (X(-.26), Y(.70)), (X(0), Y(1.0)), (X(.26), Y(.70)), (X(.52), Y(.74)), (X(.70), Y(.56)), (X(1.12), Y(0))]).ligne([(X(1.12), Y(0)), (X(-1.12), Y(0))])
        d.plein()

    def bandes(d):
        for k in range(4):
            v = .16 + .15 * k
            q = 1 - v
            d.courbe([(X(-1.08 * q - .06), Y(v)), (X(-.4 * q), Y(v + .04)), (X(.4 * q), Y(v + .04)), (X(1.08 * q + .06), Y(v))]).trait(h * .020)

    def entree(d):
        d.courbe([(X(-.21), Y(0)), (X(-.12), Y(.34)), (X(0), Y(.62)), (X(.12), Y(.34)), (X(.21), Y(0))]).ligne([(X(.21), Y(0)), (X(-.21), Y(0))])
        d.plein()

    def mats(d):
        for u, v in ((-.52, .80), (0, 1.07), (.52, .80)):
            d.ligne([(X(u), Y(v)), (X(u), Y(v - .12))]).trait(h * .022)
        for u, s in ((-1.12, -1), (1.12, 1)):
            d.ligne([(X(u * .62), Y(.55)), (X(u + s * .10), Y(0))]).trait(2)
    return _piler(w, h * 1.12, [(mats, "3A2014", "2A160E", PLAT), (toile, c0, c1), (bandes, raies, raies, dict(PLAT, opaque=.75)), (entree, "FFC870", "8A4A20", PLAT)], .5, 1.08 / 1.12)


@functools.lru_cache(maxsize=4)
def puits(h=320, c0="A89070", c1="5C4A3A"):
    """Puits de pierre, portique de bois, corde et seau."""
    w = h * 1.05
    X, Y = lambda u: w / 2 + u * h, lambda v: h * 1.0 - v * h * .96

    def bois(d):
        for u in (-.32, .32):
            d.ligne([(X(u), Y(.35)), (X(u * .92), Y(.96))]).trait(h * .045)
        d.ligne([(X(-.38), Y(.93)), (X(.38), Y(.93))]).trait(h * .045)
        d.ligne([(X(0), Y(.93)), (X(0), Y(.56))]).trait(h * .012)

    def seau(d):
        d.ligne([(X(-.075), Y(.56)), (X(.075), Y(.56)), (X(.055), Y(.42)), (X(-.055), Y(.42))], True).plein()

    def margelle(d):
        d.ligne([(X(-.40), Y(.36)), (X(.40), Y(.36)), (X(.37), Y(0)), (X(-.37), Y(0))], True).plein()

    def pierres(d):
        for r in range(4):
            v = .09 * r + .09
            d.ligne([(X(-.385), Y(v)), (X(.385), Y(v))]).trait(2.4)
            for k in range(6):
                u = -.32 + .128 * k + (.064 if r % 2 else 0)
                if abs(u) < .36:
                    d.ligne([(X(u), Y(v)), (X(u), Y(v - .09))]).trait(2.4)
    return _piler(w, h * 1.03, [(bois, "6A4428", "3A2416"), (seau, "8A5A34", "4A2E1C"), (margelle, c0, c1), (pierres, "3A2E26", "2A201A", GRAVE), (lambda d: _rect(d, X(-.43), Y(.41), h * .86, h * .06), melange(c0, "FFFFFF", .2), c0)], .5, 1.0 / 1.03)


@functools.lru_cache(maxsize=4)
def panier(L=360, c0="C8945A", c1="7A5230"):
    """Corbeille de joncs tressés, linge clair."""
    w, h = L * 1.1, L * .62
    X, Y = lambda u: w / 2 + u * L, lambda v: h * .94 - v * L

    def corps(d):
        d.courbe([(X(-.46), Y(.30)), (X(-.42), Y(.12)), (X(-.28), Y(.015)), (X(0), Y(0)), (X(.28), Y(.015)), (X(.42), Y(.12)), (X(.46), Y(.30))]).ligne([(X(.46), Y(.30)), (X(-.46), Y(.30))])
        d.plein()

    def tresse(d):
        for k in range(6):
            v = .04 + .048 * k
            for i in range(19):
                u = -.43 + .048 * i + (.024 if k % 2 else 0)
                if abs(u) < .44 - .30 * max(.12 - v, 0) / .12:
                    d.rond(X(u), Y(v), L * .018, L * .011).trait(2.0)

    def linge(d):
        d.courbe([(X(-.42), Y(.29)), (X(-.25), Y(.37)), (X(0), Y(.34)), (X(.24), Y(.38)), (X(.42), Y(.29)), (X(.30), Y(.22)), (X(.10), Y(.26)), (X(-.12), Y(.22)), (X(-.30), Y(.25))], True).plein()

    def bord(d):
        d.courbe([(X(-.48), Y(.30)), (X(-.2), Y(.275)), (X(.2), Y(.275)), (X(.48), Y(.30))]).trait(L * .034)
    return _piler(w, h, [(corps, c0, c1), (tresse, "5A3A20", "4A2E18", GRAVE), (linge, "F6EBD2", "D8C49E"), (bord, melange(c0, "FFFFFF", .15), c0)], .5, .94)


@functools.lru_cache(maxsize=4)
def tablettes(h=360, c0="B8AC98", c1="6E6456"):
    """Deux tables de pierre ; traits gravés abstraits (jamais de faux texte)."""
    w = h * 1.25
    X, Y = lambda u: w / 2 + u * h, lambda v: h * .98 - v * h * .95

    def dalle(s):
        def f(d):
            c = d.c
            x0, x1, r = X(s * .285 - .25), X(s * .285 + .25), .25 * h
            c.move_to(x0, Y(0))
            c.line_to(x0, Y(.72))
            c.curve_to(x0, Y(.72) - r, x1, Y(.72) - r, x1, Y(.72))
            c.line_to(x1, Y(0))
            c.close_path()
            d.plein()
        return f

    def traits(d):
        r = np.random.default_rng(3)
        for s in (-1, 1):
            for k in range(5):
                y = .70 - .135 * k
                x = s * .285 - .17
                while x < s * .285 + .15:
                    L = r.uniform(.03, .10)
                    d.ligne([(X(x), Y(y)), (X(min(x + L, s * .285 + .17)), Y(y))]).trait(h * .018)
                    x += L + .035
    return _piler(w, h, [(dalle(-1), c0, c1), (dalle(1), melange(c0, "FFFFFF", .12), c1), (traits, "3A3228", "2E261E", GRAVE)], .5, .98)


@functools.lru_cache(maxsize=8)
def ville(w=1400, h=360, graine=1, c0="C88A5A", c1="5A3828", fenetres="FFD98A", part=.45, remparts=False):
    """Ville antique d'Orient : maisons de brique crue à terrasses, coupoles, tours, fenêtres éclairées (part : proportion allumée)."""
    r = np.random.default_rng(graine)
    M = []
    for rang, (ha, hb) in enumerate(((.55, .95), (.34, .66), (.16, .42))):
        x = -40
        while x < w + 40:
            L = r.uniform(.16, .36) * h
            M.append((rang, x, L, r.uniform(ha, hb) * h, r.uniform()))
            x += L * r.uniform(.82, 1.05)
    sol = h * 1.22

    def bat(rang):
        def f(d):
            for q, x, L, k, g in M:
                if q != rang:
                    continue
                _rect(d, x, sol - k, L, k + 4)
                if g < .18:
                    d.c.arc(x + L / 2, sol - k, L * .36, math.pi, TAU)
                    d.plein()
                elif g < .55:
                    n = max(int(L / 16), 3)
                    for i in range(0, n, 2):
                        _rect(d, x + L * i / n, sol - k - 9, L / n, 10)
                elif g < .68:
                    _rect(d, x + L * .3, sol - k - h * .10, L * .32, h * .11)
        return f

    def baies(rang):
        def f(d):
            q = np.random.default_rng(graine + 10 + rang)
            for a, x, L, k, g in M:
                if a != rang:
                    continue
                for i in range(int(L / 34)):
                    for j in range(int(k / 58)):
                        if q.uniform() < part:
                            O.arc_plein(d.c, x + 20 + 34 * i, sol - k + 44 + 58 * j, 11, 19)
        return f
    C = []
    for g in range(3):
        a = melange(melange(c0, "FFE0B0", .25), c0, g / 2)
        C += [(bat(g), a, melange(c0, c1, .35 + .3 * g), dict(ombre=(0, -4, 10, .35))), (baies(g), fenetres, melange(fenetres, "E08030", .4), PLAT)]
    if remparts:
        def mur(d):
            _rect(d, -5, sol - h * .17, w + 10, h * .2)
            for i in range(0, int(w / 26), 2):
                _rect(d, i * 26, sol - h * .20, 26, h * .04)
            for x in (w * .22, w * .5, w * .78):
                _rect(d, x - h * .10, sol - h * .27, h * .20, h * .3)
        C.append((mur, melange(c0, c1, .5), c1, dict(ombre=(0, -4, 10, .4))))
        C.append((lambda d: O.arc_plein(d.c, w * .5, sol, h * .11, h * .19), "FFD98A", "C87830", PLAT))
    return _piler(w, h * 1.25, C, .5, 1.22 / 1.25)


@functools.lru_cache(maxsize=4)
def temple(h=420, c0="E0C08A", c1="8A6238", n=6):
    """Édifice antique à colonnes et degrés, porte éclairée."""
    w = h * 1.65
    X, Y = lambda u: w / 2 + u * h, lambda v: h * 1.0 - v * h * .96

    def fond_(d):
        _rect(d, X(-.62), Y(.78), h * 1.24, h * .66)

    def porte(d):
        _rect(d, X(-.13), Y(.60), h * .26, h * .50)

    def colonnes(d):
        for k in range(n):
            u = -.60 + 1.2 * k / (n - 1)
            d.ligne([(X(u - .042), Y(.12)), (X(u - .034), Y(.72)), (X(u + .034), Y(.72)), (X(u + .042), Y(.12))], True).plein()
            _rect(d, X(u - .062), Y(.76), h * .124, h * .042)
            _rect(d, X(u - .058), Y(.145), h * .116, h * .035)

    def haut(d):
        _rect(d, X(-.72), Y(.86), h * 1.44, h * .10)
        _rect(d, X(-.68), Y(.93), h * 1.36, h * .07)

    def degres(d):
        for k in range(4):
            _rect(d, X(-.70 - .035 * k), Y(.12 - .03 * k), h * (1.40 + .07 * k), h * .034)
    return _piler(w, h * 1.03, [(fond_, melange(c0, c1, .7), c1), (porte, "FFF0B8", "FFB450", PLAT), (colonnes, melange(c0, "FFFFFF", .2), c0), (haut, c0, melange(c0, c1, .5)), (degres, c0, c1)], .5, 1.0 / 1.03)


@functools.lru_cache(maxsize=4)
def pyramide(h=360, c0="F0C888", c1="A06A3C"):
    w = h * 1.75
    X, Y = lambda u: w / 2 + u * h, lambda v: h * .99 - v * h * .95
    return _piler(w, h, [(lambda d: d.ligne([(X(-.80), Y(0)), (X(0), Y(1)), (X(.80), Y(0))], True).plein(), c0, c1), (lambda d: d.ligne([(X(.22), Y(0)), (X(0), Y(1)), (X(.80), Y(0))], True).plein(), melange(c1, "000000", .15), melange(c1, "000000", .35), dict(ombre=None, bord=None)),
                         (lambda d: [d.ligne([(X(-.80 * (1 - v)), Y(v)), (X(.80 * (1 - v)), Y(v))]).trait(1.6) for v in np.linspace(.06, .94, 15)], "6A4426", "4A2E1C", dict(GRAVE, opaque=.5))], .5, .99)


@functools.lru_cache(maxsize=4)
def barque(L=520, c0="8A5A34", c1="3E2416", voile="F2DDB0"):
    """Barque à voile carrée."""
    w, h = L * 1.1, L * 1.05
    X, Y = lambda u: w / 2 + u * L, lambda v: h * .97 - v * L
    return _piler(w, h, [(lambda d: (d.ligne([(X(0), Y(.10)), (X(0), Y(.98))]).trait(L * .020), d.ligne([(X(-.30), Y(.88)), (X(.30), Y(.88))]).trait(L * .014)), "5A3820", "3A2214"),
                         (lambda d: d.courbe([(X(-.29), Y(.87)), (X(.29), Y(.87)), (X(.33), Y(.58)), (X(.27), Y(.30)), (X(0), Y(.26)), (X(-.27), Y(.30)), (X(-.24), Y(.58))], True).plein(), voile, melange(voile, "B87840", .5)),
                         (lambda d: [d.courbe([(X(-.27 + .03 * k), Y(.72 - .14 * k)), (X(0), Y(.69 - .14 * k)), (X(.30 - .02 * k), Y(.72 - .14 * k))]).trait(2.2) for k in range(3)], "A8743C", "8A5A2C", GRAVE),
                         (lambda d: d.courbe([(X(-.5), Y(.25)), (X(-.40), Y(.06)), (X(-.2), Y(0)), (X(.2), Y(0)), (X(.40), Y(.06)), (X(.5), Y(.25)), (X(.34), Y(.15)), (X(0), Y(.125)), (X(-.34), Y(.15))], True).plein(), c0, c1),
                         (lambda d: [d.courbe([(X(-.43 + .03 * k), Y(.13 - .035 * k)), (X(0), Y(.09 - .035 * k)), (X(.43 - .03 * k), Y(.13 - .035 * k))]).trait(2.2) for k in range(3)], "2A160C", "1E0E08", GRAVE)], .5, .97)


@functools.lru_cache(maxsize=4)
def autel(h=240, c0="A09484", c1="4E463E"):
    """Autel de pierres brutes empilées (flammes à part : voir feu())."""
    w = h * 1.6
    r = np.random.default_rng(5)

    def rang(k):
        def f(d):
            y = h * .98 - k * h * .19
            x = w / 2 - h * (.62 - .06 * k)
            while x < w / 2 + h * (.62 - .06 * k) - 10:
                L = min(r.uniform(.18, .34) * h, w / 2 + h * (.62 - .06 * k) - x)
                P = [(x + 3, y - 2), (x + 2, y - h * .15), (x + L * .3, y - h * .19), (x + L * .8, y - h * .185), (x + L - 3, y - h * .13), (x + L - 4, y - 1)]
                d.courbe(P, True, .35).plein()
                x += L
        return f
    return _piler(w, h, [(rang(k), melange(c0, "FFFFFF", .05 * k), melange(c0, c1, .8 - .1 * k)) for k in range(5)], .5, .98)


@functools.lru_cache(maxsize=4)
def echelle(h=900, c0="FFE3A0", c1="C88A3C"):
    """Échelle dont les montants convergent vers le haut."""
    w = h * .42
    X, Y = lambda u: w / 2 + u * h, lambda v: h * .99 - v * h * .98
    L = lambda v: .17 * (1 - .62 * v)
    return _piler(w, h, [(lambda d: [d.ligne([(X(-L(v)), Y(v)), (X(L(v)), Y(v))]).trait(h * .012 * (1 - .5 * v)) for v in 1 - np.geomspace(1, .06, 22)], c0, c1),
                         (lambda d: [d.ligne([(X(s * L(0)) - h * .012, Y(0)), (X(s * L(1)) - h * .005, Y(1)), (X(s * L(1)) + h * .005, Y(1)), (X(s * L(0)) + h * .012, Y(0))], True).plein() for s in (-1, 1)], c0, c1)], .5, .99)


@functools.lru_cache(maxsize=4)
def gerbe(h=300, graine=2, c0="FFD87A", c1="A8702C"):
    """Gerbe d'épis liée."""
    w = h * .95
    r = np.random.default_rng(graine)

    def epis(d):
        for k in range(17):
            a = -.40 + .8 * k / 16 + r.uniform(-.03, .03)
            V.ble(d, w / 2 + a * h * .22, h * .98, h * r.uniform(.60, .76), a * .9, k)
    return _piler(w, h, [(epis, c0, c1, dict(ombre=(0, 3, 5, .4))), (lambda d: d.courbe([(w / 2 - h * .115, h * .74), (w / 2, h * .765), (w / 2 + h * .115, h * .74), (w / 2 + h * .11, h * .80), (w / 2, h * .825), (w / 2 - h * .11, h * .80)], True).plein(), "B0442E", "6A2418")], .5, .98)


@functools.lru_cache(maxsize=4)
def champ(w=1700, h=300, n=70, graine=4, c0="F6CE6A", c1="8A5A24"):
    """Champ de blé mûr, trois rangs serrés (toujours doré : en silhouette sombre, des épis isolés se lisent mal)."""
    r = np.random.default_rng(graine)

    def rang(q):
        def f(d):
            for k in range(n):
                x = (k + r.uniform(0, 1)) * w / n
                V.ble(d, x, h * 1.02, h * (.80 - .13 * q) * r.uniform(.86, 1.06), r.uniform(-.10, .16), int(r.integers(1, 999)))
        return f
    return _piler(w, h, [(rang(0), melange(c0, c1, .55), c1, dict(bord=None)), (rang(1), melange(c0, c1, .28), c1, dict(bord=("FFF0B8", .3, 2))), (rang(2), c0, melange(c0, c1, .7), dict(bord=("FFF8D8", .6, 2)))], .5, .99)


@functools.lru_cache(maxsize=4)
def tunique(h=420, couleurs=("C8442E", "E8A83C", "2E6A8A", "6A8A3E", "8A3E6A")):
    """Tunique vide, étendue sur un bâton : bandes de couleur, aucun corps."""
    w = h * 1.15
    X, Y = lambda u: w / 2 + u * h, lambda v: h * .98 - v * h * .95

    def coupe(d):
        d.ligne([(X(-.11), Y(.90)), (X(-.52), Y(.72)), (X(-.47), Y(.54)), (X(-.22), Y(.62)), (X(-.29), Y(.03)), (X(.29), Y(.03)), (X(.22), Y(.62)), (X(.47), Y(.54)), (X(.52), Y(.72)), (X(.11), Y(.90)), (X(0), Y(.84))], True)
    C = [(lambda d: d.ligne([(X(-.55), Y(.80)), (X(.55), Y(.80))]).trait(h * .022), "6A4428", "4A2E1C"), (lambda d: coupe(d) or d.plein(), "F0DDB4", "C8A878")]
    for k, c in enumerate(couleurs * 2):
        def bande(d, k=k):
            d.c.save()
            coupe(d)
            d.c.clip()
            _rect(d, 0, Y(.80 - .085 * k), w, h * .038)
            d.c.restore()
        C.append((bande, c, melange(c, "000000", .25), dict(ombre=None, relief=.1, bord=None)))
    return _piler(w, h, C, .5, .98)


@functools.lru_cache(maxsize=4)
def lampe(L=260, c0="C8843E", c1="6A3E1E"):
    """Lampe à huile (la flamme se pose à part : feu())."""
    w, h = L * 1.15, L * .55
    X, Y = lambda u: w / 2 + u * L, lambda v: h * .95 - v * L
    return _piler(w, h, [(lambda d: d.courbe([(X(-.46), Y(.24)), (X(-.52), Y(.12)), (X(-.38), Y(.10)), (X(-.36), Y(.22))], True).trait(L * .035), c0, c1),
                         (lambda d: d.courbe([(X(-.38), Y(.20)), (X(-.30), Y(.06)), (X(0), Y(0)), (X(.24), Y(.06)), (X(.50), Y(.24)), (X(.38), Y(.27)), (X(.18), Y(.25)), (X(-.10), Y(.30)), (X(-.30), Y(.27))], True).plein(), c0, c1),
                         (lambda d: [d.rond(X(-.10 + .09 * k), Y(.135), L * .020).plein() for k in range(4)], "FFE0A0", "C88A3C", GRAVE)], .5, .95)


@functools.lru_cache(maxsize=4)
def couronne(L=320, c0="FFD978", c1="B8782A", pierres=("C8382E", "2E7AB8", "3E9A5A")):
    w, h = L * 1.1, L * .74
    X, Y = lambda u: w / 2 + u * L, lambda v: h * .95 - v * L

    def corps(d):
        P = [(X(-.42), Y(.0)), (X(-.48), Y(.44))]
        for k in range(4):
            a = -.48 + .24 * k
            P += [(X(a + .12), Y(.20)), (X(a + .24), Y((.56, .62, .56, .44)[k]))]
        d.ligne(P + [(X(.42), Y(0))], True).plein()
    return _piler(w, h, [(corps, c0, c1), (lambda d: _rect(d, X(-.43), Y(.115), L * .86, L * .115), melange(c0, "FFFFFF", .2), c0)]
                  + [(lambda d, k=k: d.rond(X(-.28 + .14 * k), Y(.057), L * .030).plein(), pierres[k % 3], melange(pierres[k % 3], "000000", .3), dict(ombre=None, bord=("FFFFFF", .6, 2))) for k in range(5)], .5, .95)


# ---------------------------------------------------------------- serpent
class Serpent:
    """Serpent qui ondule. mode « sol » : rampe vers la droite ; « branche » : enroulé autour d'une branche horizontale."""

    def __init__(self, L=420, c0="5E8A4A", c1="2A4428", mode="sol", n=26):
        self.im, self.n, self.mode, self.L = [], n, mode, L
        w, h = int(L * 1.25), int(L * .60)
        for k in range(n):
            ph = TAU * k / n
            u = np.linspace(0, 1, 46)
            x = w * .08 + L * u
            amp = L * (.075 if mode == "sol" else .085) * np.sin(np.pi * np.clip(u * 1.1 + .02, 0, 1)) ** .6
            y = h * .62 + amp * np.sin(u * (13 if mode == "sol" else 17) - ph)
            if mode == "sol":                                                               # tête dressée
                y = y - L * .20 * np.clip((u - .78) / .22, 0, 1) ** 1.6
                x = x - L * .05 * np.clip((u - .85) / .15, 0, 1) ** 2
            e = L * .060 * np.clip(u / .35, .06, 1) ** .8 * (1 - .35 * np.clip((u - .82) / .12, 0, 1))
            d = Dessin(w, h)
            F._membre(d, list(zip(x, y)), list(e))
            a = math.atan2(y[-1] - y[-4], x[-1] - x[-4])
            c = d.c
            c.save()
            c.translate(x[-1], y[-1])
            c.rotate(a)
            d.courbe([(-L * .02, -L * .022), (L * .02, -L * .034), (L * .070, -L * .014), (L * .078, 0), (L * .070, L * .014), (L * .02, L * .034), (-L * .02, L * .022)], True).plein()
            c.restore()
            t = decoupe(d.alpha(), c0, c1, ombre=(0, 5, 7, .45), bord=("F0FFC0", .6, 2.5), relief=.35)
            d = Dessin(w, h)
            for i in range(4, 42, 2):
                d.rond(x[i], y[i], max(e[i] * .22, 1), max(e[i] * .15, .8)).plein()
            t = O._sur(t, decoupe(d.alpha(), "E8D070", "B89A40", ombre=None, relief=0, grain=0))
            d = Dessin(w, h)
            c = d.c
            c.translate(x[-1], y[-1])
            c.rotate(a)
            d.rond(L * .035, -L * .012, L * .0065).plein()
            if k % 9 < 4:
                for s in (-1, 1):
                    d.ligne([(L * .078, 0), (L * .115, 0), (L * .135, s * L * .012)]).trait(L * .006)
            t = O._sur(t, decoupe(d.alpha(), "C83A2A", "C83A2A", ombre=None, relief=0, grain=0))
            self.im.append(t)

    def poser(self, img, x, y, t, ech=1.0, rot=0.0, op=1.0, vit=1.0, teinte=(1, 1, 1)):
        poser_libre(img, self.im[int(t * vit * self.n * .9) % self.n], x, y, ech, rot, op, 0, teinte, .5, .66)


# ---------------------------------------------------------------- matières animées
def feu(img, x, y, larg, haut, t, force=1.0, graine=0, c0="FF4A10", c1="FFD060"):
    """Flammes : base centrée en (x, y), montent de « haut » pixels. À poser derrière et devant l'objet qui brûle."""
    if force <= .01:
        return
    q = 3
    w, h = max(int(larg * 1.5 / q), 8), max(int(haut * 1.25 / q), 8)
    gx = (np.arange(w, dtype=np.float32) + .5) / w * 2 - 1
    gy = 1 - (np.arange(h, dtype=np.float32) + .5) / h                                       # 0 en bas, 1 en haut
    e = 3.2 / w
    b = N.bruit(w, h, graine * 7.3, t * 2.6 + graine, e, e * .55 * w / h * (haut / larg), t * .7 + graine, 4, .55, 0, .35)
    Yg = gy[:, None]
    lg = .70 * np.sqrt(np.clip(Yg / .13 + .10, 0, 1)) * (1 - .70 * Yg ** 1.2)                  # largeur : base ronde, pointe effilée
    g = np.clip(1.25 - np.abs(gx)[None, :] / np.maximum(lg, .04), 0, 1)
    v = np.clip(g * 1.35 + b * 1.05 * np.clip(g * 3, 0, 1) - Yg * 1.20, 0, 1.4) * np.clip((1 - Yg) / .2, 0, 1) * np.clip(Yg / .05, 0, 1) * np.clip((1 - np.abs(gx)[None, :]) / .15, 0, 1)
    v = np.clip(v, 0, 1.2)
    rgb = v[..., None] * col(c0) * 1.3 + (v ** 2.2)[..., None] * col(c1) * 1.1 + (v ** 6)[..., None] * .8
    x0, y0 = int(x - larg * .75), int(y - haut * 1.25)
    p = cv2.resize(rgb.astype(np.float32), (int(larg * 1.5), int(haut * 1.25)), interpolation=cv2.INTER_LINEAR)
    a0, b0, a1, b1 = max(x0, 0), max(y0, 0), min(x0 + p.shape[1], W), min(y0 + p.shape[0], H)
    if a1 > a0 and b1 > b0:
        s = p[b0 - y0:b1 - y0, a0 - x0:a1 - x0] * force
        r = img[b0:b1, a0:a1]
        img[b0:b1, a0:a1] = 1 - (1 - np.clip(r, 0, 1)) * (1 - np.clip(s, 0, .98)) + np.clip(r - 1, 0, None)
    halo(img, x, y - haut * .45, max(larg, haut) * 1.1, "FF8A30", (.55 + .10 * math.sin(t * 13 + graine)) * force)


class Meteo:
    """Pluie, neige, sable, cendres, pétales, braises ou lucioles, en profondeur. genre au choix ; n : densité."""
    REGLAGES = {  # n, vitesse (vx, vy) en px/s à z = 1, taille, couleur
        "pluie": (760, (-300, 2300), 2.2, "CFE0F8"), "neige": (260, (30, 190), 4.0, "FFFFFF"), "sable": (520, (900, 60), 2.0, "FFD9A0"), "cendres": (240, (40, 120), 3.0, "C8C0C0"),
        "braises": (190, (40, -260), 2.6, "FFA040"), "petales": (54, (40, 170), 1.0, "FFD0DC"), "feuilles": (44, (150, 200), 1.0, "D8883A"), "lucioles": (80, (0, 0), 2.6, "FFE48A")}

    def __init__(self, genre="pluie", n=None, graine=1, y0=0, y1=H):
        m, self.v, self.t, c = self.REGLAGES[genre]
        n = self.n = n or m
        r = np.random.default_rng(graine)
        self.g, self.c = genre, col(c)
        self.x, self.y, self.z, self.p = r.uniform(-200, W + 200, n), r.uniform(-120, H + 120, n), r.uniform(.8, 3.6, n), r.uniform(0, TAU, n)
        self.y0, self.y1 = y0, y1
        self.im = []
        if genre in ("petales", "feuilles"):
            for a, b in ((("FFD9E0", "F29AB0"), ("FFE9C8", "F2B27A"), ("F6C8F0", "B07AC8")) if genre == "petales" else (("E8A83C", "A85A20"), ("C8582E", "7A2E18"), ("A8983C", "5E5A20"))):
                d = Dessin(70, 70)
                V.feuille(d.c, 35, 62, 54, -math.pi / 2, .52)
                d.c.fill()
                self.im.append(decoupe(d.alpha(), a, b, bord=("FFFFFF", .5, 2.5), ombre=None, relief=.25))

    def poser(self, img, t, force=1.0, dx=0.0):
        if force <= .01:
            return
        k = 1 / self.z
        n = max(int(self.n * min(force, 1)), 1)
        x = (self.x + self.v[0] * t * k + dx * k + 200) % (W + 400) - 200
        y = (self.y + self.v[1] * t * k + 120) % (H + 240) - 120
        if self.g == "pluie":
            d = Dessin(W // 2, H // 2)
            a, L = self.v[0] / self.v[1], 118 * k
            for i in range(n):
                d.c.set_source_rgba(1, 1, 1, min(.9 * k[i], .8))
                d.ligne([(x[i] / 2, y[i] / 2), ((x[i] - a * L[i]) / 2, (y[i] - L[i]) / 2)]).trait(max(1.3 * k[i], .5))
            N.ajouter(img, d.alpha()[..., None] * self.c, .70 * force, True)
            return
        if self.im:
            x = x + 60 * np.sin(t * .9 + self.p) * k
            for i in range(n):
                poser_libre(img, self.im[i % 3], x[i], y[i], min(1.0 * k[i], 1.3) * (.35 + .65 * abs(math.cos(t * 1.7 + self.p[i]))), self.p[i] + t * (1.1 + .5 * math.sin(self.p[i] * 3)), .92 * min(force * 1.4, 1))
            return
        if self.g == "lucioles":
            x, y = self.x + 34 * np.sin(t * .7 + self.p), self.y0 + (self.y1 - self.y0) * ((self.y + 120) / (H + 240)) + 26 * np.cos(t * .6 + self.p * 2)
            a = np.clip(np.sin(t * 1.6 + self.p * 5) * 1.3, 0, 1)
        elif self.g == "braises":
            x = x + 40 * np.sin(t * 1.6 + self.p) * k
            a = .45 + .55 * np.sin(t * 9 + self.p * 7) ** 2
        else:
            x = x + 26 * np.sin(t * 1.1 + self.p) * k
            a = np.full(self.n, .75)
        C = np.tile(self.c, (n, 1))
        s = np.clip(self.t * k * 1.5, .6, 7)
        N.semer(img, np.column_stack([x[:n], y[:n], s[:n], C, a[:n] * force]), 0)
        if self.g in ("lucioles", "braises"):
            N.semer(img, np.column_stack([x[:n], y[:n], s[:n] * 5, C, a[:n] * .20 * force]), 0)


def eclair(img, x, y0, y1, t, tk, graine=1, force=1.0):
    """Éclair à l'instant tk : trait brisé et ciel qui s'illumine (0,35 s)."""
    v = t - tk
    if v < 0 or v > .38:
        return
    f = force * (1 if v < .05 else .35 if v < .09 else .9 if v < .14 else (1 - (v - .14) / .24))
    r = np.random.default_rng(graine)
    d = Dessin(W // 2, H // 2)

    def branche(xa, ya, yb, ep, niv):
        P = [(xa, ya)]
        while P[-1][1] < yb:
            P.append((P[-1][0] + r.normal(0, 34) * (1.5 if niv else 1), P[-1][1] + r.uniform(24, 62)))
            if niv < 2 and r.uniform() < .22:
                branche(P[-1][0], P[-1][1], P[-1][1] + r.uniform(90, 260), ep * .5, niv + 1)
        d.ligne([(a / 2, b / 2) for a, b in P]).trait(ep)
    branche(x, y0, y1, 3.0, 0)
    m = d.alpha()
    N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 9)[..., None] * col("8FA8FF"), 2.2 * f, True)
    N.ajouter(img, m[..., None] * np.float32((1, 1, 1)), 1.4 * f, True)
    halo(img, x, (y0 + y1) / 2, 900, "A8B8FF", .55 * f)


class Vagues:
    """Mer démontée en papier découpé : plusieurs crêtes qui se croisent. poser(img, cam, t, y, houle)."""

    def __init__(self, n=5, c0="4FA8C8", c1="0E2A4E", graine=2, amp=70, ecume="E8FAFF"):
        self.c = []
        r = np.random.default_rng(graine)
        for k in range(n):
            u = k / max(n - 1, 1)
            w, h = 2400, 1100
            x = np.arange(w)
            y = 150 + amp * (.5 + .7 * u) * (.6 * np.sin(x / (120 + 60 * u) + r.uniform(0, 6)) + .4 * np.abs(np.sin(x / (170 + 70 * u) + r.uniform(0, 6))) * 2 - .4) + 8 * V.bruit1(w, graine + k, 26, 3)
            d = Dessin(w, h)
            d.ligne(np.vstack([np.column_stack([x, y]), [(w, h), (0, h)]]), True).plein()
            a, b = melange(c0, c1, .15 + .55 * u), melange(c0, c1, .45 + .55 * u)
            t = decoupe(d.alpha(), a, b, bord=(ecume, .95, 5), ombre=(0, -8, 16, .35), y0=60, y1=h)
            self.c.append((Calque(t, W / 2, 0, 5.0 - 3.6 * u, ax=.5, ay=150 / h), r.uniform(0, 6), 1 if k % 2 else -1))

    def poser(self, img, cam, t, y, pas_y=95, houle=1.0, entre=None, teinte=(1, 1, 1)):
        """entre : fonction(k) appelée avant la vague k (pour poser une arche, une barque…)."""
        for k, (c, p, s) in enumerate(self.c):
            if entre:
                entre(k)
            c.poser(img, cam, dx=s * 150 * math.sin(t * .55 + p) + 120 * s * math.sin(t * .17 + 2 * p), dy=y + pas_y * k + 22 * houle * math.sin(t * 1.25 + p), rot=.018 * houle * math.sin(t * .9 + p), teinte=teinte)
