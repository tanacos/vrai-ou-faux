# -*- coding: utf-8 -*-
"""Objets de la série « UN RÉCIT, DEUX TEXTES » (Bible et Coran), en théâtre d'ombres : silhouettes sombres devant une
lumière de lanterne. Même interface que objets.py : f(cv, gl, spec, cx, cy, R, a, t).

RÈGLE ABSOLUE : jamais Dieu, jamais un prophète, jamais un ange, ni visage ni silhouette humaine. On montre des lieux,
des objets, des animaux. Aucun type « personnage » ne doit être ajouté ici.

Types : livre (« couleur » : ambre pour la Bible, cyan pour le Coran), rouleau, tablettes, arche, vagues, montagne,
arbre, palmier, baton, couronne, harpe, poisson, etoiles, berceau, puits, tente."""
import math

import numpy as np

from .base import couleur, crisp_lines, crisp_fill, crisp_dot, circle_poly, gcircle

OMBRE = np.array([0.030, 0.018, 0.022], np.float32)
BORD = np.array([1.00, 0.72, 0.36], np.float32)


def _sil(cv, polys, a, col=None, bord=0.55, th=3):
    """Silhouette pleine et liseré de lumière."""
    polys = [np.asarray(p, float) for p in polys]
    crisp_fill(cv, polys, OMBRE if col is None else col, a)
    crisp_lines(cv, polys, BORD, bord * a, th, True)


def _p(cx, cy, R, pts):
    return np.array([(cx + x * R, cy + y * R) for x, y in pts])


def livre(cv, gl, s, cx, cy, R, a, t):
    c = couleur(s.get("couleur"), "ambre")
    gcircle(gl, (cx, cy - R * 0.2), R * 0.9, c * 0.10 * a, -1)
    for sg in (-1, 1):
        u = np.linspace(0, 1, 16)
        haut = np.stack([cx + sg * u * R, cy - R * 0.45 - 0.16 * R * np.sin(u * math.pi)], 1)
        bas = np.stack([cx + sg * u[::-1] * R, cy + R * 0.45 - 0.16 * R * np.sin(u[::-1] * math.pi)], 1)
        page = np.concatenate([haut, bas])
        crisp_fill(cv, [page + np.array([0, R * 0.09])], c * 0.45, a)
        crisp_fill(cv, [page], (0.93, 0.86, 0.72), a)
        crisp_lines(cv, [page], c, 0.9 * a, 4, True)
        for k in range(5):
            v = u[2:14]
            y = cy - R * 0.28 + k * R * 0.14 - 0.16 * R * np.sin(v * math.pi)
            crisp_lines(cv, [np.stack([cx + sg * v * R, y], 1)], (0.35, 0.26, 0.20), 0.55 * a, 3)
    crisp_lines(cv, [[(cx, cy - R * 0.45), (cx, cy + R * 0.50)]], OMBRE, 0.8 * a, 4)


def rouleau(cv, gl, s, cx, cy, R, a, t):
    crisp_fill(cv, [_p(cx, cy, R, [(-.62, -.62), (.62, -.62), (.62, .62), (-.62, .62)])], (0.88, 0.78, 0.60), a)
    crisp_lines(cv, [_p(cx, cy, R, [(-.42, y), (.42, y)]) for y in np.linspace(-.42, .42, 6)], (0.35, 0.26, 0.20),
                0.6 * a, 4)
    for x in (-.70, .70):
        _sil(cv, [_p(cx, cy, R, [(x - .10, -.85), (x + .10, -.85), (x + .10, .85), (x - .10, .85)])], a)


def tablettes(cv, gl, s, cx, cy, R, a, t):
    for x in (-.45, .45):
        th = np.linspace(math.pi, 2 * math.pi, 18)
        arc = [(x + .38 * math.cos(q), -.42 + .38 * math.sin(q)) for q in th]
        _sil(cv, [_p(cx, cy, R, arc + [(x + .38, .80), (x - .38, .80)])], a, (0.26, 0.21, 0.19))
        crisp_lines(cv, [_p(cx, cy, R, [(x - .22, y), (x + .22, y)]) for y in np.linspace(-.35, .55, 5)], BORD,
                    0.45 * a, 4)


def vagues(cv, gl, s, cx, cy, R, a, t):
    amp = float(s.get("hauteur", 1.0))
    for k, (y0, c) in enumerate(((-.05, (0.10, 0.13, 0.20)), (.22, (0.06, 0.08, 0.13)), (.50, (0.03, 0.03, 0.06)))):
        x = np.linspace(-1.5, 1.5, 70)
        y = y0 + amp * 0.09 * np.sin(x * 5 + t * (1.3 + .3 * k) + k * 2)
        ligne = np.stack([cx + x * R, cy + y * R], 1)
        crisp_fill(cv, [np.concatenate([ligne, [(cx + 1.5 * R, cy + .95 * R), (cx - 1.5 * R, cy + .95 * R)]])], c, a)
        crisp_lines(cv, [ligne], BORD, 0.4 * a, 3)


def arche(cv, gl, s, cx, cy, R, a, t):
    b = 0.03 * math.sin(t * 1.3)
    y = cy + b * R
    _sil(cv, [_p(cx, y, R, [(-1.05, .05), (1.05, .05), (.78, .52), (-.78, .52)]),
              _p(cx, y, R, [(-.62, -.30), (.62, -.30), (.62, .05), (-.62, .05)]),
              _p(cx, y, R, [(-.75, -.30), (0, -.66), (.75, -.30)])], a)
    crisp_fill(cv, [_p(cx, y, R, [(-.09, -.20), (.09, -.20), (.09, -.03), (-.09, -.03)])], BORD, 0.9 * a)
    vagues(cv, gl, {}, cx, cy + R * 0.50, R * 0.85, a, t)


def montagne(cv, gl, s, cx, cy, R, a, t):
    _sil(cv, [_p(cx, cy, R, [(-1.3, .7), (-.75, .05), (-.5, .25), (-.2, -.2), (.2, .7)])], a, (0.12, 0.08, 0.08), .3)
    _sil(cv, [_p(cx, cy, R, [(-.9, .7), (-.35, -.15), (-.2, -.05), (.12, -.75), (.38, -.25), (.55, -.32), (1.3, .7)])], a)


def arbre(cv, gl, s, cx, cy, R, a, t):
    _sil(cv, [_p(cx, cy, R, [(-.10, .85), (-.07, .1), (.07, .1), (.10, .85)])], a)
    r = np.random.default_rng(5)
    for _ in range(16):
        q, d = r.uniform(0, 2 * math.pi), r.uniform(0, .52)
        x, y = d * 1.25 * math.cos(q), -.30 + d * .85 * math.sin(q)
        crisp_dot(cv, cx + (x + .012 * math.sin(t + q)) * R, cy + y * R, R * .25, (0.05, 0.055, 0.035), a)
    for x, y in ((-.42, -.25), (.12, -.52), (.45, -.18), (-.10, -.08), (.30, .02)):
        crisp_dot(cv, cx + x * R, cy + y * R, R * .055, (1.0, 0.62, 0.25), a)


def palmier(cv, gl, s, cx, cy, R, a, t):
    u = np.linspace(0, 1, 14)
    x = .18 * np.sin(u * 1.8)
    g = np.stack([cx + (x - .05) * R, cy + (.85 - 1.3 * u) * R], 1)
    _sil(cv, [np.concatenate([g, g[::-1] + np.array([.10 * R, 0])])], a)
    tx, ty = g[-1] + np.array([.05 * R, 0])
    for q in np.linspace(-2.9, -.25, 8):
        v = np.linspace(0, 1, 14)
        q2 = q + .03 * math.sin(t * 1.2 + q)
        px = tx + v * .72 * R * math.cos(q2)
        py = ty + v * .60 * R * math.sin(q2) + v ** 2 * .42 * R
        w = .06 * R * np.sin(v * math.pi)
        _sil(cv, [np.concatenate([np.stack([px, py - w], 1), np.stack([px, py + w], 1)[::-1]])], a, bord=.35, th=2)


def baton(cv, gl, s, cx, cy, R, a, t):
    q = np.linspace(math.pi, 2.25 * math.pi, 18)
    pts = [(-.25, .95), (-.12, -.50)] + [(.10 + .22 * math.cos(k), -.50 + .24 * math.sin(k)) for k in q]
    crisp_lines(cv, [_p(cx, cy, R, pts)], BORD, .6 * a, max(int(R * .15), 5))
    crisp_lines(cv, [_p(cx, cy, R, pts)], OMBRE, a, max(int(R * .11), 3))


def couronne(cv, gl, s, cx, cy, R, a, t):
    _sil(cv, [_p(cx, cy, R, [(-.8, .45), (-.9, -.35), (-.42, .02), (0, -.6), (.42, .02), (.9, -.35), (.8, .45)])], a)
    for x, y in ((-.9, -.40), (0, -.66), (.9, -.40)):
        crisp_dot(cv, cx + x * R, cy + y * R, R * .07, BORD, a)


def harpe(cv, gl, s, cx, cy, R, a, t):
    cadre = _p(cx, cy, R, [(-.55, .75), (-.70, -.55), (-.35, -.80), (.10, -.55), (.70, -.65), (.45, .20), (-.05, .75)])
    crisp_lines(cv, [cadre], BORD, .6 * a, max(int(R * .13), 5), True)
    crisp_lines(cv, [cadre], OMBRE, a, max(int(R * .09), 3), True)
    crisp_lines(cv, [_p(cx, cy, R, [(x, -.55), (x * .8 - .05, .60)]) for x in np.linspace(-.45, .35, 6)], BORD, .8 * a, 3)


def poisson(cv, gl, s, cx, cy, R, a, t):
    v = np.linspace(0, 1, 30)
    w = .42 * np.sin(v ** .75 * math.pi)
    y = .04 * math.sin(t * 1.5)
    corps = [(-1.05 + 1.75 * k, y - h) for k, h in zip(v, w)] + [(-1.05 + 1.75 * k, y + h * .8) for k, h in
                                                               zip(v[::-1], w[::-1])]
    _sil(cv, [_p(cx, cy, R, [(.62, y), (1.12, y - .38), (.98, y), (1.12, y + .38)]), _p(cx, cy, R, corps)], a)
    crisp_dot(cv, cx - .68 * R, cy + (y - .08) * R, R * .04, BORD, a)


def etoiles(cv, gl, s, cx, cy, R, a, t):
    r = np.random.default_rng(int(s.get("graine", 8)))
    for k in range(int(s.get("nombre", 26))):
        x, y = r.uniform(-1.6, 1.6), r.uniform(-.85, .85)
        b = .6 + .4 * math.sin(t * 2 + k)
        crisp_dot(cv, cx + x * R, cy + y * R, R * r.uniform(.015, .04), (1.0, .93, .78), a * b)


def berceau(cv, gl, s, cx, cy, R, a, t):
    """Panier vide sur l'eau ou mangeoire vide : jamais d'enfant représenté."""
    q = np.linspace(0, math.pi, 20)
    _sil(cv, [_p(cx, cy, R, [(-.85, -.05)] + [(-.85 * math.cos(k), -.05 + .55 * math.sin(k)) for k in q])], a)
    crisp_lines(cv, [_p(cx, cy, R, [(-.70, y), (.70, y)]) for y in (.08, .20)], BORD, .4 * a, 3)
    if s.get("eau"):
        vagues(cv, gl, {}, cx, cy + .42 * R, R * .8, a, t)


def puits(cv, gl, s, cx, cy, R, a, t):
    _sil(cv, [_p(cx, cy, R, [(-.62, .10), (.62, .10), (.55, .78), (-.55, .78)]),
              _p(cx, cy, R, [(-.52, -.55), (-.44, -.55), (-.44, .10), (-.52, .10)]),
              _p(cx, cy, R, [(.44, -.55), (.52, -.55), (.52, .10), (.44, .10)]),
              _p(cx, cy, R, [(-.68, -.52), (0, -.86), (.68, -.52)])], a)
    crisp_lines(cv, [_p(cx, cy, R, [(0, -.52), (0, -.05)])], BORD, .8 * a, 3)


def tente(cv, gl, s, cx, cy, R, a, t):
    _sil(cv, [_p(cx, cy, R, [(-1.1, .62), (-.45, -.42), (0, -.62), (.45, -.42), (1.1, .62)])], a)
    crisp_fill(cv, [_p(cx, cy, R, [(-.18, .62), (0, -.25), (.18, .62)])], BORD, .75 * a)


FONCTIONS = dict(livre=livre, rouleau=rouleau, tablettes=tablettes, arche=arche, vagues=vagues, montagne=montagne,
                 arbre=arbre, palmier=palmier, baton=baton, couronne=couronne, harpe=harpe, poisson=poisson,
                 etoiles=etoiles, berceau=berceau, puits=puits, tente=tente)
