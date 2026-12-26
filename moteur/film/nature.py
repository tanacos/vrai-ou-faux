# -*- coding: utf-8 -*-
"""Formes de paysage en papier découpé : crêtes, herbes, arbres, palmiers, blé, nuages, rochers. Chaque fonction trace sur
un base.Dessin (silhouette pleine) ; base.decoupe() en fait ensuite un calque éclairé."""
import math

import numpy as np

from . import noyau as N
from .base import TAU, Dessin, mix


def bruit1(n, graine=0, freq=4.0, octaves=5, gain=.5, mode=0):
    """Bruit 1D (environ -1..1) sur n points, freq = nombre de bosses sur la largeur."""
    return N.bruit(n, 1, graine * 13.37 + .5, graine * 7.7 + .5, freq / n, 0.0, graine * .73, octaves, gain, mode)[0]


def crete(w, base, amp, graine=1, freq=3.0, genre="colline"):
    """Ligne de crête (y par colonne)."""
    if genre == "montagne":
        a = bruit1(w, graine, freq, 6, .52, 1)
        return base - amp * (a - .35) * 1.7
    if genre == "dune":
        x = np.arange(w) / w * freq + graine * .37
        f = x % 1.0
        s = np.where(f < .68, (f / .68) ** 1.6, 1 - (np.maximum(f - .68, 0) / .32) ** .8)
        return base - amp * (s * .8 + .2 * bruit1(w, graine, freq * .8, 2))
    if genre == "falaise":
        a = bruit1(w, graine, freq, 5, .55)
        return base - amp * np.tanh(a * 5) * .6 - amp * .18 * bruit1(w, graine + 3, freq * 5, 3)
    return base - amp * (bruit1(w, graine, freq, 4, .42) * 1.5)


def sol(d, y, x0=0):
    """Remplit sous la ligne y."""
    c = d.c
    n = len(y)
    pas = 2
    c.move_to(x0 - 2, d.h + 4)
    c.line_to(x0 - 2, float(y[0]))
    for i in range(0, n, pas):
        c.line_to(x0 + i, float(y[i]))
    c.line_to(x0 + n + 2, float(y[-1]))
    c.line_to(x0 + n + 2, d.h + 4)
    c.close_path()
    c.fill()
    return d


def _brin(c, x, y, h, dx, ep):
    c.move_to(x - ep, y)
    c.curve_to(x - ep * .6, y - h * .45, x + dx * .45, y - h * .8, x + dx, y - h)
    c.curve_to(x + dx * .55 + ep * .5, y - h * .72, x + ep * .9, y - h * .4, x + ep, y)
    c.close_path()


def herbe(d, y, n=300, h=(14, 46), graine=1, vent=.25, x0=0, touffes=True):
    """Brins d'herbe posés sur la ligne y (tableau par colonne ou nombre)."""
    r = np.random.default_rng(graine)
    L = d.w if np.isscalar(y) else len(y)
    xs = r.uniform(0, L - 1, n)
    if touffes:
        cen = r.uniform(0, L, max(n // 14, 1))
        xs = np.clip(np.where(r.uniform(0, 1, n) < .7, cen[r.integers(0, len(cen), n)] + r.normal(0, 16, n), xs), 0, L - 1)
    for x in xs:
        yy = float(y if np.isscalar(y) else y[int(x)]) + 4
        hh = r.uniform(*h) * (1 if r.uniform() > .12 else 1.5)
        _brin(d.c, x0 + x, yy, hh, hh * (vent + r.normal(0, .28)), max(hh * .045, 1.0))
    d.c.fill()
    return d


def feuille(c, x, y, L, a, larg=.38):
    ca, sa = math.cos(a), math.sin(a)

    def p(u, v):
        return x + (u * ca - v * sa) * L, y + (u * sa + v * ca) * L
    c.move_to(x, y)
    c.curve_to(*p(.25, larg), *p(.7, larg * .8), *p(1, 0))
    c.curve_to(*p(.7, -larg * .8), *p(.25, -larg), x, y)
    c.close_path()


def _branche(d, x, y, L, a, ep, niv, r, bouts, etal, courbe=0.0):
    c = d.c
    n = 5
    px, py, pa = x, y, a
    pts = [(x, y)]
    for k in range(n):
        pa += r.normal(0, .07) + courbe / n
        px += math.cos(pa) * L / n
        py += math.sin(pa) * L / n
        pts.append((px, py))
    for k in range(n):
        c.set_line_width(max(ep * (1 - .42 * k / n), .8))
        c.move_to(*pts[k])
        c.line_to(*pts[k + 1])
        c.stroke()
    if niv <= 0:
        bouts.append((px, py, pa))
        return
    m = 2 if r.uniform() < .55 else 3
    for j in range(m):
        da = (j - (m - 1) / 2) * etal + r.normal(0, .13)
        _branche(d, px, py, L * r.uniform(.66, .84), pa + da, ep * .60, niv - 1, r, bouts, etal)
    if r.uniform() < .55:
        k = r.integers(2, n)
        _branche(d, *pts[k], L * .55, pa + r.choice([-1, 1]) * r.uniform(.5, .9), ep * .45, niv - 1, r, bouts, etal)


def arbre(d, x, y, h, graine=1, genre="chene", feuilles=1.0, vent=0.0, bouts_out=None):
    """Arbre à la base (x, y), de hauteur h environ. genre : chene, acacia, olivier, cypres, pin, mort."""
    r = np.random.default_rng(graine)
    c = d.c
    if genre == "cypres":
        n = 26
        g, dr = [], []
        for k in range(n + 1):
            u = k / n
            l = h * .115 * math.sin(math.pi * min(u * .92 + .08, 1)) ** .75 * (1 + r.normal(0, .05))
            g.append((x - l, y - h * .06 - u * h * .94))
            dr.append((x + l * (1 + r.normal(0, .05)), y - h * .06 - u * h * .94))
        d.courbe(g + dr[::-1], True).plein()
        for _ in range(int(h * .5)):
            u = r.uniform(.02, .98)
            l = h * .115 * math.sin(math.pi * min(u * .92 + .08, 1)) ** .75
            s = r.choice([-1, 1])
            feuille(c, x + s * l * .85, y - h * .06 - u * h * .94, h * .035, -math.pi / 2 + s * .5, .3)
        c.fill()
        c.rectangle(x - h * .012, y - h * .1, h * .024, h * .12)
        c.fill()
        return
    if genre == "pin":
        c.set_line_width(h * .03)
        c.move_to(x, y + 3)
        c.line_to(x, y - h * .96)
        c.stroke()
        for k in range(11):
            u = k / 10
            l = h * .24 * (1 - u) ** .85 + h * .015
            yy = y - h * (.16 + .80 * u)
            for s in (-1, 1):
                c.move_to(x, yy - h * .05)
                c.curve_to(x + s * l * .5, yy - h * .02, x + s * l * .9, yy + h * .02, x + s * l * r.uniform(.9, 1.1), yy + h * .045)
                c.curve_to(x + s * l * .6, yy + h * .035, x + s * l * .3, yy + h * .03, x, yy + h * .04)
                c.close_path()
        c.fill()
        return
    bouts = []
    niv, etal, L = {"chene": (4, .62, .26), "acacia": (4, .72, .27), "olivier": (4, .75, .20), "mort": (5, .60, .24)}[genre]
    _branche(d, x, y + 4, h * L, -math.pi / 2 + r.normal(0, .06) + vent * .1, h * (.055 if genre != "olivier" else .075), niv, r,
             bouts, etal, vent * .2)
    c.move_to(x - h * .05, y + 5)
    c.curve_to(x - h * .02, y - h * .03, x - h * .022, y - h * .06, x - h * .018, y - h * .10)
    c.line_to(x + h * .018, y - h * .10)
    c.curve_to(x + h * .022, y - h * .06, x + h * .02, y - h * .03, x + h * .05, y + 5)
    c.close_path()
    c.fill()
    if bouts_out is not None:
        bouts_out.extend(bouts)
    if genre == "mort" or feuilles <= 0:
        return
    tl = h * (.030 if genre != "olivier" else .026)
    for (bx, by, ba) in bouts:
        n = int((26 if genre == "chene" else 20) * feuilles)
        rr = h * (.085 if genre == "chene" else .070)
        for _ in range(n):
            a, q = r.uniform(0, TAU), rr * math.sqrt(r.uniform(0, 1))
            fx, fy = bx + q * math.cos(a) * (1.5 if genre == "acacia" else 1.15), by + q * math.sin(a) * (.42 if genre == "acacia" else .9)
            feuille(c, fx, fy, tl * r.uniform(.7, 1.35), r.uniform(0, TAU) if genre != "olivier" else ba + r.normal(0, .7),
                    .36 if genre != "olivier" else .2)
        c.fill()


def palmier(d, x, y, h, graine=1, vent=0.0, palmes=13, dattes=True, tete=None):
    """Palmier dattier. vent : inclinaison des palmes ; tete : liste qui reçoit la position du sommet."""
    r = np.random.default_rng(graine)
    c = d.c
    pen = r.uniform(-.16, .16)
    n = 26
    g, dr = [], []
    for k in range(n + 1):
        u = k / n
        cx = x + pen * h * u ** 1.7 + math.sin(u * 2.6 + graine) * h * .012
        ep = h * (.030 - .013 * u) * (1.10 if k % 2 else .92) + (h * .016 * (1 - u) ** 6)
        g.append((cx - ep, y + 4 - u * h * .78))
        dr.append((cx + ep, y + 4 - u * h * .78))
    d.ligne(g + dr[::-1], True).plein()
    tx, ty = (g[-1][0] + dr[-1][0]) / 2, g[-1][1]
    if tete is not None:
        tete.append((tx, ty))
    if dattes:
        for s in (-1, 1, .3):
            for k in range(9):
                a = math.pi / 2 - s * (.25 + .05 * k)
                q = h * (.05 + .011 * k)
                d.rond(tx + math.cos(a) * q * .8 + s * h * .01, ty + math.sin(a) * q, h * .010).plein()
    for k in range(palmes):
        a = -math.pi / 2 + (k - (palmes - 1) / 2) / ((palmes - 1) / 2) * 2.05 + r.normal(0, .06)
        L = h * r.uniform(.34, .43)
        m = 20
        pts = []
        for j in range(m + 1):
            u = j / m
            px = tx + math.cos(a) * L * u + vent * L * .28 * u * u
            py = ty + math.sin(a) * L * u * .92 + L * .62 * u ** 2.1 * (1 - .25 * abs(math.sin(a)))
            pts.append((px, py))
        for j in range(m):
            c.set_line_width(max(h * .007 * (1 - j / m), .7))
            c.move_to(*pts[j])
            c.line_to(*pts[j + 1])
            c.stroke()
        for j in range(2, m + 1):
            u = j / m
            px, py = pts[j]
            ta = math.atan2(pts[j][1] - pts[j - 1][1], pts[j][0] - pts[j - 1][0])
            lf = h * .105 * math.sin(math.pi * min(u * .86 + .14, 1)) ** .7 + h * .012
            for s in (-1, 1):
                fa = ta + s * (.85 - .45 * u) + .10 * r.normal()
                feuille(c, px, py, lf, fa + .20 * s * 0, .085)
        c.fill()


def ble(d, x, y, h, a=.12, graine=1):
    """Épi de blé."""
    c = d.c
    r = np.random.default_rng(graine)
    tx, ty = x + math.sin(a) * h, y - math.cos(a) * h
    c.set_line_width(max(h * .011, 1.1))
    c.move_to(x, y)
    c.curve_to(x + math.sin(a) * h * .2, y - h * .4, tx - math.sin(a) * h * .3, ty + h * .3, tx, ty)
    c.stroke()
    ta = -math.pi / 2 + a * 1.9
    for k in range(9):
        u = k / 8
        px, py = tx - math.cos(ta) * h * .27 * (1 - u), ty - math.sin(ta) * h * .27 * (1 - u)
        for s in (-1, 1):
            feuille(c, px, py, h * .075 * (1.1 - .35 * u), ta + s * .52, .34)
    feuille(c, tx, ty, h * .07, ta, .3)
    c.fill()
    c.set_line_width(max(h * .004, .7))
    for k in range(9):
        u = k / 8
        px, py = tx - math.cos(ta) * h * .27 * (1 - u), ty - math.sin(ta) * h * .27 * (1 - u)
        for s in (-1, 1):
            q = ta + s * .30 + r.normal(0, .04)
            c.move_to(px, py)
            c.line_to(px + math.cos(q) * h * .19, py + math.sin(q) * h * .19)
    c.stroke()
    feuille(c, x + math.sin(a) * h * .16, y - h * .35, h * .30, -math.pi / 2 + .55 + a, .07)
    c.fill()


def nuage(d, x, y, L, h, graine=1, base_plate=True):
    """Nuage de papier : bulles posées sur une base."""
    r = np.random.default_rng(graine)
    n = max(int(L / (h * .42)), 4)
    for k in range(n):
        u = (k + .5) / n
        env = math.sin(math.pi * u) ** .65
        rr = h * (.28 + .34 * env) * r.uniform(.8, 1.15)
        d.rond(x + (u - .5) * L, y - rr * .55 - env * h * .28 * r.uniform(.5, 1.1), rr).plein()
    for k in range(n * 2):
        u = r.uniform(.05, .95)
        env = math.sin(math.pi * u) ** .65
        d.rond(x + (u - .5) * L, y - h * .16 * env, h * .20 * (0.5 + env * .7)).plein()
    d.courbe([(x - L * .5, y - h * .10), (x - L * .3, y + h * .05), (x, y + h * .08), (x + L * .3, y + h * .05), (x + L * .5, y - h * .10),
              (x, y - h * .3)], True).plein()


def rocher(d, x, y, r0, graine=1):
    r = np.random.default_rng(graine)
    n = 9
    pts = [(x + r0 * math.cos(math.pi + math.pi * k / (n - 1)) * r.uniform(.85, 1.1),
            y + 6 + r0 * .72 * math.sin(math.pi + math.pi * k / (n - 1)) * r.uniform(.8, 1.15)) for k in range(n)]
    d.ligne(pts + [(x + r0, y + 12), (x - r0, y + 12)], True).plein()


def buisson(d, x, y, r0, graine=1, fleurs=None):
    r = np.random.default_rng(graine)
    for _ in range(int(60 + r0 * .8)):
        a, q = r.uniform(math.pi, TAU), r0 * math.sqrt(r.uniform(0, 1))
        feuille(d.c, x + math.cos(a) * q * 1.25, y + math.sin(a) * q, r0 * .22 * r.uniform(.7, 1.3), r.uniform(math.pi * 1.05, TAU * .975), .34)
    d.c.fill()
    d.rond(x, y - r0 * .25, r0 * .72, r0 * .5).plein()


def fougere(d, x, y, h, a=0.0, graine=1, n=9):
    """Touffe de grandes feuilles composées (premier plan de jardin)."""
    r = np.random.default_rng(graine)
    c = d.c
    for k in range(n):
        b = -math.pi / 2 + (k - (n - 1) / 2) / n * 2.0 + r.normal(0, .08) + a
        L = h * r.uniform(.7, 1.05)
        m = 18
        px, py, q = x, y, b
        for j in range(m):
            q += (1 if math.cos(b) >= 0 else -1) * .045
            nx, ny = px + math.cos(q) * L / m, py + math.sin(q) * L / m
            c.set_line_width(max(h * .010 * (1 - j / m), .8))
            c.move_to(px, py)
            c.line_to(nx, ny)
            c.stroke()
            if j > 1:
                lf = L * .20 * math.sin(math.pi * (j / m * .8 + .15))
                for s in (-1, 1):
                    feuille(c, nx, ny, lf, q + s * 1.05, .20)
                c.fill()
            px, py = nx, ny
