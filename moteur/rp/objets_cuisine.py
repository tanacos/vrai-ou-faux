# -*- coding: utf-8 -*-
"""Objets de cuisine des reportages « LA SCIENCE DANS L'ASSIETTE », dessinés de façon procédurale (aucune image
protégée). Même interface que objets.py : f(cv, gl, spec, cx, cy, R, a, t).

Types : steak (cuisson « cru » | « bouilli » | « saisi »), poele (contenu, gresille, vapeur, manche), casserole
(bouillons, vapeur, contenu), vapeur, sucre_mol (cycle d'un sucre, schéma), acide_amine (schéma), aromes (nuage de
petites molécules), pain (grille 0..1), frites, cafe (grain), oignon.

Les couleurs suivent la réalité (viande crue rouge, bouillie grise, saisie brune) ; les molécules sont des schémas
(couleurs des modèles moléculaires : O rouge, N bleu, C gris, H blanc) : le dire (« SCHÉMA ») dans la scène."""
import math

import cv2
import numpy as np

from .base import (WHITE, AMBER, LIGHT, couleur, clamp, add_pts_col, gline, gcircle, crisp_lines, crisp_fill,
                   crisp_dot, circle_poly, HW, HH)


def _halo(gl, cx, cy, r, c, i):
    if i <= 0.003:
        return
    cv2.circle(gl, (int(cx * 0.5), int(cy * 0.5)), max(int(r * 0.5), 1), tuple(float(v) * i for v in c), -1,
               cv2.LINE_AA)


def _forme(cx, cy, rx, ry, seed, n=90, rot=0.0, irr=0.07):
    """Contour arrondi irrégulier (morceau de viande, tranche…), stable dans le temps."""
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 2 * np.pi, 4)
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    k = 1 + irr * (np.sin(2 * th + ph[0]) * 0.6 + np.sin(3 * th + ph[1]) * 0.4 + np.sin(5 * th + ph[2]) * 0.25)
    # coins adoucis : un « carré arrondi » plutôt qu'une ellipse (super-ellipse d'exposant 2,6)
    c, s = np.cos(th), np.sin(th)
    p = 2.6
    sx = np.sign(c) * np.abs(c) ** (2 / p)
    sy = np.sign(s) * np.abs(s) ** (2 / p)
    x, y = sx * rx * k, sy * ry * k
    cr, sr = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * cr - y * sr, cy + x * sr + y * cr], 1)


STEAK = {
    "cru": dict(dessus=(0.66, 0.11, 0.14), cote=(0.42, 0.06, 0.08), gras=(0.96, 0.86, 0.84), bord=(0.80, 0.30, 0.30)),
    "bouilli": dict(dessus=(0.55, 0.50, 0.47), cote=(0.36, 0.32, 0.30), gras=(0.80, 0.77, 0.72), bord=(0.66, 0.62, 0.58)),
    "saisi": dict(dessus=(0.40, 0.19, 0.07), cote=(0.24, 0.10, 0.04), gras=(0.70, 0.46, 0.22), bord=(0.62, 0.33, 0.12)),
}


def steak(cv, gl, s, cx, cy, R, a, t):
    """Steak vu de dessus (épaisseur suggérée). « cuisson » : cru, bouilli, saisi ; « ecrase » : aplatissement
    vertical (perspective dans une poêle) ; « vapeur » : volutes au-dessus."""
    p = STEAK.get(s.get("cuisson", "cru"), STEAK["cru"])
    ec = float(s.get("ecrase", 1.0))
    rx, ry = R * 1.05, R * 0.72 * ec
    rot = float(s.get("angle", -0.12))
    ep = R * 0.16 * (0.55 + 0.45 * ec)
    seed = int(s.get("graine", 3))
    haut = _forme(cx, cy - ep * 0.5, rx, ry, seed, rot=rot)
    bas = haut + np.array([0, ep])
    crisp_fill(cv, [bas], p["cote"], a)
    # tranche entre dessus et dessous
    crisp_fill(cv, [np.concatenate([haut[:45], bas[44::-1]])], np.array(p["cote"]) * 1.15, a)
    crisp_fill(cv, [haut], p["dessus"], a)
    # persillé / gras : quelques veines claires
    r = np.random.default_rng(seed + 10)
    veines = []
    for _ in range(5):
        u0, v0 = r.uniform(-0.7, 0.5), r.uniform(-0.55, 0.55)
        pts = []
        for k in range(7):
            u = u0 + k * 0.07
            v = v0 + 0.08 * math.sin(k * 1.3 + u0 * 5)
            x, y = cx + u * rx, cy - ep * 0.5 + v * ry
            pts.append((x, y))
        veines.append(np.array(pts))
    crisp_lines(cv, veines, p["gras"], 0.45 * a, max(int(R * 0.035), 2))
    # bord de gras sur un côté
    crisp_lines(cv, [haut[8:30]], p["gras"], 0.55 * a, max(int(R * 0.06), 3))
    if s.get("cuisson") == "saisi":
        # croûte : taches plus sombres et reflets dorés
        for k in range(26):
            u, v = r.uniform(-0.85, 0.85), r.uniform(-0.8, 0.8)
            if (u / 0.95) ** 2 + (v / 0.95) ** 2 > 1:
                continue
            crisp_dot(cv, cx + u * rx * 0.9, cy - ep * 0.5 + v * ry * 0.9, R * r.uniform(0.03, 0.07),
                      (0.20, 0.08, 0.02) if k % 3 else (0.66, 0.38, 0.12), 0.55 * a)
        _halo(gl, cx, cy, R * 1.25, (1.0, 0.55, 0.20), 0.05 * a)
    crisp_lines(cv, [haut], p["bord"], 0.5 * a, 3, True)
    # reflet
    crisp_lines(cv, [haut[52:70] + np.array([R * 0.06, R * 0.05])], (1, 1, 1), 0.18 * a, max(int(R * 0.03), 2))
    if s.get("vapeur"):
        vapeur(cv, gl, {"intensite": s.get("vapeur")}, cx, cy - ry - R * 0.2, R * 0.8, a, t)


def vapeur(cv, gl, s, cx, cy, R, a, t):
    """Volutes de vapeur qui montent et s'effacent (au-dessus de cy)."""
    k = float(s.get("intensite", 1.0))
    if k <= 0:
        return
    n = int(s.get("volutes", 5))
    lignes, alphas = [], []
    for j in range(n):
        ph = (t * 0.45 + j / n) % 1.0
        x0 = cx + (j - (n - 1) / 2) * R * 0.38
        v = np.linspace(0, 1, 26)
        y = cy - v * R * 1.5 - ph * R * 0.35
        x = x0 + np.sin(v * 5 + t * 2.1 + j * 1.7) * R * 0.10 * (0.4 + v)
        al = (1 - ph) * min(ph * 4, 1) * 0.55 * k * a
        lignes.append(np.stack([x, y], 1))
        alphas.append(al)
        for q in range(0, 26, 3):
            gcircle(gl, (x[q], y[q]), R * 0.10 * (0.5 + v[q]), np.array([0.85, 0.88, 0.92]) * al * 0.10, -1)
    for pts, al in zip(lignes, alphas):
        crisp_lines(cv, [pts], (0.90, 0.92, 0.95), al, max(int(R * 0.045), 2))


def _ellipse(cx, cy, rx, ry, n=90, a0=0.0, a1=2 * np.pi):
    th = np.linspace(a0, a1, n)
    return np.stack([cx + rx * np.cos(th), cy + ry * np.sin(th)], 1)


def poele(cv, gl, s, cx, cy, R, a, t):
    """Poêle vue de trois quarts, avec son « contenu » (un objet, ex. un steak saisi), des crépitements
    (« gresille ») et de la vapeur ; « manche » : gauche (défaut) ou droite."""
    rx, ry = R * 1.08, R * 0.62
    sens = 1 if s.get("manche", "gauche") == "droite" else -1
    # chaleur sous la poêle (feu)
    if s.get("feu", True):
        fl = 0.85 + 0.15 * math.sin(t * 9.0) * math.sin(t * 5.3)
        _halo(gl, cx, cy + ry * 1.25, R * 0.75, (1.0, 0.42, 0.10), 0.07 * a * fl)
    # manche
    xm0, xm1 = cx + sens * rx * 0.92, cx + sens * rx * 1.95
    manche = np.array([[xm0, cy - R * 0.06], [xm1, cy - R * 0.20], [xm1 + sens * R * 0.06, cy - R * 0.10],
                       [xm0, cy + R * 0.08]])
    crisp_fill(cv, [manche], (0.10, 0.09, 0.09), a)
    crisp_lines(cv, [manche[:2]], (0.40, 0.38, 0.38), 0.6 * a, 3)
    # corps : flanc puis intérieur
    flanc = np.concatenate([_ellipse(cx, cy, rx, ry, 60, 0, np.pi), _ellipse(cx, cy + R * 0.16, rx * 0.93, ry * 0.92,
                                                                           60, np.pi, 0)])
    crisp_fill(cv, [_ellipse(cx, cy + R * 0.16, rx * 0.93, ry * 0.92)], (0.11, 0.11, 0.12), a)
    crisp_fill(cv, [flanc], (0.16, 0.16, 0.18), a)
    crisp_fill(cv, [_ellipse(cx, cy, rx, ry)], (0.24, 0.24, 0.27), a)
    crisp_fill(cv, [_ellipse(cx, cy + R * 0.02, rx * 0.88, ry * 0.86)], (0.085, 0.085, 0.095), a)
    crisp_lines(cv, [_ellipse(cx, cy, rx, ry)], (0.55, 0.56, 0.60), 0.8 * a, 3, True)
    # reflet sur le fond
    crisp_lines(cv, [_ellipse(cx - rx * 0.1, cy + R * 0.02, rx * 0.70, ry * 0.62, 30, 3.6, 4.6)], (1, 1, 1), 0.12 * a,
                max(int(R * 0.05), 2))
    c = s.get("contenu")
    from . import objets as O
    if c:
        spec = dict(c)
        spec.setdefault("ecrase", 0.60)
        O.dessiner(cv, gl, spec, cx, cy + R * 0.04, R * 0.58, a, t)
    for k, m in enumerate(s.get("contenus", [])):          # plusieurs morceaux (poêle chargée)
        spec = dict(m.get("objet", m))
        spec.setdefault("ecrase", 0.60)
        spec.setdefault("graine", 3 + k)
        spec.setdefault("angle", (k % 3 - 1) * 0.5)
        O.dessiner(cv, gl, spec, cx + float(m.get("dx", 0)) * rx, cy + R * 0.04 + float(m.get("dy", 0)) * ry,
                   R * 0.58 * float(m.get("taille", 0.45)), a, t)
    g = float(s.get("gresille", 0.0))
    if g > 0:
        r = np.random.default_rng(int(t * 24) + 17)        # crépitements : nouvelles gouttelettes 24 fois par s
        n = int(26 * g)
        th = r.uniform(0, 2 * np.pi, n)
        rr = r.uniform(0.55, 0.95, n)
        xs = cx + np.cos(th) * rx * 0.80 * rr
        ys = cy + R * 0.04 + np.sin(th) * ry * 0.78 * rr - r.uniform(0, R * 0.25, n)
        cols = np.array([[1.0, 0.92, 0.70]] * n, np.float32)
        add_pts_col(gl, xs, ys, r.uniform(0.6, 1.6, n).astype(np.float32) * a * g, cols)
        for k in range(min(n, 12)):
            crisp_dot(cv, xs[k], ys[k], max(R * 0.012, 1.5), (1.0, 0.95, 0.8), 0.8 * a * g)
        # gouttes d'huile qui sautent (paraboles)
        for j in range(5):
            ph = (t * 1.6 + j * 0.37) % 1.0
            ang = -math.pi / 2 + (j - 2) * 0.45
            x = cx + math.cos(ang) * R * 0.9 * ph * (1 if j % 2 else -1) * 0.6
            y = cy - R * 0.1 - math.sin(-ang) * R * 0.9 * ph + 1.3 * R * ph * ph
            crisp_dot(cv, x, y, max(R * 0.014, 2), (1.0, 0.9, 0.6), 0.7 * a * g * (1 - ph))
    if s.get("vapeur"):
        vapeur(cv, gl, {"intensite": s.get("vapeur"), "volutes": 4}, cx, cy - ry * 0.4, R * 0.75, a, t)


def casserole(cv, gl, s, cx, cy, R, a, t):
    """Casserole d'eau qui bout, vue de trois quarts : bulles qui éclatent (« bouillons » 0..1), vapeur,
    « contenu » à moitié immergé (ex. steak bouilli)."""
    rx, ry = R * 0.95, R * 0.30
    yt, yb = cy - R * 0.38, cy + R * 0.62
    if s.get("feu", True):
        fl = 0.85 + 0.15 * math.sin(t * 8.0) * math.sin(t * 4.1)
        _halo(gl, cx, yb + ry + R * 0.25, R * 0.70, (1.0, 0.42, 0.10), 0.07 * a * fl)
    # anses
    for sg in (-1, 1):
        anse = np.array([[cx + sg * rx * 0.98, yt + R * 0.18], [cx + sg * rx * 1.28, yt + R * 0.12],
                         [cx + sg * rx * 1.30, yt + R * 0.24], [cx + sg * rx * 0.98, yt + R * 0.30]])
        crisp_fill(cv, [anse], (0.14, 0.14, 0.16), a)
    # corps (métal brossé : dégradé horizontal en bandes)
    corps = np.concatenate([[(cx - rx, yt)], _ellipse(cx, yb, rx, ry, 60, np.pi, 0), [(cx + rx, yt)]])
    crisp_fill(cv, [corps], (0.30, 0.32, 0.36), a)
    for k, (x0, x1, col) in enumerate(((-1.0, -0.55, (0.22, 0.23, 0.27)), (-0.25, 0.05, (0.46, 0.48, 0.53)),
                                       (0.55, 1.0, (0.20, 0.21, 0.25)))):
        band = np.array([[cx + x0 * rx, yt], [cx + x1 * rx, yt], [cx + x1 * rx, yb + ry * math.sqrt(max(0, 1 - x1 * x1))],
                         [cx + x0 * rx, yb + ry * math.sqrt(max(0, 1 - x0 * x0))]])
        crisp_fill(cv, [band], col, 0.55 * a)
    # ouverture : bord, eau
    crisp_fill(cv, [_ellipse(cx, yt, rx, ry)], (0.12, 0.13, 0.15), a)
    yw = yt + R * 0.06
    eau = _ellipse(cx, yw, rx * 0.90, ry * 0.82)
    crisp_fill(cv, [eau], (0.28, 0.40, 0.52), a)
    c = s.get("contenu")
    if c:
        from . import objets as O
        spec = dict(c)
        spec.setdefault("ecrase", 0.35)
        O.dessiner(cv, gl, spec, cx + R * 0.06, yw + R * 0.01, R * 0.42, a, t)
        crisp_fill(cv, [eau], (0.40, 0.55, 0.68), 0.16 * a)          # l'eau recouvre en partie
    b = float(s.get("bouillons", 1.0))
    if b > 0:
        r = np.random.default_rng(5)
        for j in range(int(22 * b)):
            ph = (t * r.uniform(1.4, 2.6) + r.uniform(0, 1)) % 1.0
            u, v = r.uniform(-0.8, 0.8), r.uniform(-0.7, 0.7)
            if u * u + v * v > 0.75:
                continue
            x, y = cx + u * rx * 0.9, yw + v * ry * 0.8
            rb = R * (0.025 + 0.05 * ph)
            al = (1 - ph ** 3) * 0.85 * a * b
            crisp_lines(cv, [circle_poly(x, y, rb, 18)], (0.85, 0.93, 1.0), al, 2, True)
            if ph > 0.85:                                            # éclatement
                gcircle(gl, (x, y), rb * 2.2, np.array([0.8, 0.9, 1.0]) * 0.5 * al, 1)
    crisp_lines(cv, [_ellipse(cx, yt, rx, ry)], (0.62, 0.64, 0.70), 0.9 * a, 4, True)
    if s.get("vapeur", 1.0):
        vapeur(cv, gl, {"intensite": float(s.get("vapeur", 1.0)), "volutes": 5}, cx, yt - R * 0.05, R * 0.85, a, t)


def _boule(cv, gl, x, y, r, col, a):
    col = np.asarray(col, np.float32)
    crisp_dot(cv, x, y, r, col * 0.75, a)
    crisp_dot(cv, x - r * 0.18, y - r * 0.18, r * 0.72, np.minimum(col * 1.05, 1), a)
    crisp_dot(cv, x - r * 0.38, y - r * 0.40, r * 0.22, (1, 1, 1), 0.55 * a)
    gcircle(gl, (x, y), r * 1.1, col * 0.15 * a, -1)


C_O, C_N, C_C, C_H, C_R = (0.92, 0.25, 0.22), (0.30, 0.48, 1.0), (0.55, 0.57, 0.62), (0.95, 0.96, 0.98), (0.35, 0.85, 0.5)


def sucre_mol(cv, gl, s, cx, cy, R, a, t):
    """Schéma d'un sucre simple : un cycle de 6 atomes (5 carbones gris, 1 oxygène rouge) et des groupes OH."""
    rot = 0.15 * math.sin(t * 0.9) + float(s.get("angle", 0.0))
    pts = [(cx + R * 0.62 * math.cos(rot + k * math.pi / 3 + math.pi / 6),
            cy + R * 0.62 * math.sin(rot + k * math.pi / 3 + math.pi / 6)) for k in range(6)]
    liens = [[pts[k], pts[(k + 1) % 6]] for k in range(6)]
    oh = []
    for k in (1, 2, 3, 4):
        x, y = pts[k]
        d = (x - cx, y - cy)
        n = math.hypot(*d) or 1
        oh.append((x + d[0] / n * R * 0.42, y + d[1] / n * R * 0.42))
    crisp_lines(cv, liens + [[pts[k], o] for k, o in zip((1, 2, 3, 4), oh)], LIGHT, 0.75 * a, max(int(R * 0.06), 3))
    for k, p in enumerate(pts):
        _boule(cv, gl, p[0], p[1], R * (0.17 if k == 0 else 0.15), C_O if k == 0 else C_C, a)
    for o in oh:
        _boule(cv, gl, o[0], o[1], R * 0.12, C_O, a)
    _halo(gl, cx, cy, R * 1.1, couleur(s.get("couleur"), "ambre"), 0.06 * a)


def acide_amine(cv, gl, s, cx, cy, R, a, t):
    """Schéma d'un acide aminé : un carbone central, le groupe amine (azote bleu), le groupe acide (oxygènes
    rouges) et une chaîne latérale (vert, propre à chaque acide aminé)."""
    rot = 0.15 * math.sin(t * 1.1 + 1.0) + float(s.get("angle", 0.0))

    def P(dx, dy):
        cr, sr = math.cos(rot), math.sin(rot)
        return (cx + (dx * cr - dy * sr) * R, cy + (dx * sr + dy * cr) * R)
    C0, N, C1, O1, O2, Rg = P(0, 0), P(-0.62, -0.22), P(0.60, -0.18), P(0.95, -0.55), P(0.98, 0.15), P(0.0, 0.68)
    H1, H2 = P(-0.95, -0.55), P(-0.98, 0.10)
    crisp_lines(cv, [[C0, N], [C0, C1], [C1, O1], [C1, O2], [C0, Rg], [N, H1], [N, H2]], LIGHT, 0.75 * a,
                max(int(R * 0.06), 3))
    _boule(cv, gl, *Rg, R * 0.22, C_R, a)
    _boule(cv, gl, *C0, R * 0.17, C_C, a)
    _boule(cv, gl, *C1, R * 0.15, C_C, a)
    _boule(cv, gl, *N, R * 0.17, C_N, a)
    _boule(cv, gl, *O1, R * 0.14, C_O, a)
    _boule(cv, gl, *O2, R * 0.14, C_O, a)
    _boule(cv, gl, *H1, R * 0.10, C_H, a)
    _boule(cv, gl, *H2, R * 0.10, C_H, a)


_AR = np.random.default_rng(42)
AR_N = 160
AR_ANG = _AR.uniform(0, 2 * np.pi, AR_N)
AR_RAD = _AR.uniform(0.15, 1.0, AR_N) ** 0.7
AR_PH = _AR.uniform(0, 2 * np.pi, AR_N)
AR_COL = np.array([[1.0, 0.68, 0.26], [1.0, 0.52, 0.42], [1.0, 0.84, 0.40], [0.80, 0.45, 1.0], [0.30, 1.0, 0.55],
                   [0.38, 0.82, 1.0]], np.float32)[_AR.integers(0, 6, AR_N)]


def aromes(cv, gl, s, cx, cy, R, a, t):
    """Nuage de petites molécules d'arôme (points de couleurs) qui tournent et montent doucement : illustration
    de « centaines de molécules », pas un décompte."""
    exp = float(s.get("expansion", 1.0))
    rr = R * AR_RAD * exp
    ang = AR_ANG + t * 0.25 * (1.2 - AR_RAD)
    xs = cx + np.cos(ang) * rr
    ys = cy + np.sin(ang) * rr * 0.85 - (t * 18 % 40)
    tw = 0.6 + 0.4 * np.sin(AR_PH + t * 3.0)
    add_pts_col(gl, xs, ys, (2.2 * tw * a).astype(np.float32), AR_COL)
    for k in range(0, AR_N, 2):
        crisp_dot(cv, xs[k], ys[k], max(R * 0.032, 2.5), AR_COL[k], 0.9 * a * tw[k])


def pain(cv, gl, s, cx, cy, R, a, t):
    """Tranche de pain : mie plus ou moins dorée (« grille » 0 = pâle, 1 = bien dorée), croûte brune."""
    g = clamp(float(s.get("grille", 1.0)))
    th = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    pts = []
    for an in th:
        c, sn = math.cos(an), math.sin(an)
        if sn < 0:                                   # haut bombé (deux lobes)
            x = c * R * 0.95
            y = sn * R * 0.62 - R * 0.30 - abs(math.sin(an * 2)) * R * 0.10
        else:                                        # bas presque carré
            x = np.sign(c) * abs(c) ** 0.6 * R * 0.82
            y = sn ** 0.5 * R * 0.80 - R * 0.10
        pts.append((cx + x, cy + y))
    pts = np.array(pts)
    crisp_fill(cv, [pts], (0.50, 0.28, 0.10), a)
    mie = cx + (pts[:, 0] - cx) * 0.86, cy + (pts[:, 1] - cy) * 0.86
    mie = np.stack(mie, 1)
    col = np.array([0.95, 0.88, 0.72]) * (1 - g) + np.array([0.80, 0.52, 0.20]) * g
    crisp_fill(cv, [mie], col, a)
    r = np.random.default_rng(7)
    for _ in range(40):
        u, v = r.uniform(-0.65, 0.65), r.uniform(-0.75, 0.55)
        crisp_dot(cv, cx + u * R, cy + v * R, R * r.uniform(0.012, 0.03), col * 0.75, 0.6 * a)
    if g > 0.5:
        _halo(gl, cx, cy, R * 1.1, (1.0, 0.60, 0.22), 0.05 * a * g)


def frites(cv, gl, s, cx, cy, R, a, t):
    """Cornet de frites (illustration)."""
    r = np.random.default_rng(11)
    for k in range(9):
        x = cx + (k - 4) * R * 0.15 + r.uniform(-0.03, 0.03) * R
        h = R * r.uniform(0.75, 1.15)
        ang = (k - 4) * 0.06
        top = (x + math.sin(ang) * h, cy - h * 0.55)
        w = R * 0.07
        frite = np.array([[x - w, cy + R * 0.2], [x + w, cy + R * 0.2], [top[0] + w, top[1]], [top[0] - w, top[1]]])
        crisp_fill(cv, [frite], (0.96, 0.76, 0.32), a)
        crisp_fill(cv, [np.array([[top[0] - w, top[1]], [top[0] + w, top[1]], [top[0] + w * 0.9, top[1] + R * 0.08],
                                  [top[0] - w * 0.9, top[1] + R * 0.08]])], (0.74, 0.46, 0.14), a)
    cornet = np.array([[cx - R * 0.72, cy - R * 0.05], [cx + R * 0.72, cy - R * 0.05], [cx + R * 0.55, cy + R * 0.95],
                       [cx - R * 0.55, cy + R * 0.95]])
    crisp_fill(cv, [cornet], (0.86, 0.20, 0.20), a)
    crisp_lines(cv, [cornet[:2]], (1.0, 0.55, 0.50), 0.8 * a, 4)
    crisp_fill(cv, [circle_poly(cx, cy + R * 0.42, R * 0.18, 30)], (1.0, 0.85, 0.35), 0.9 * a)
    _halo(gl, cx, cy, R * 1.1, (1.0, 0.6, 0.2), 0.04 * a)


def cafe(cv, gl, s, cx, cy, R, a, t):
    """Grain de café torréfié (brun), avec son sillon central."""
    rot = float(s.get("angle", 0.5)) + 0.08 * math.sin(t * 0.9)
    th = np.linspace(0, 2 * np.pi, 80)
    x, y = np.cos(th) * R * 0.62, np.sin(th) * R * 0.88
    cr, sr = math.cos(rot), math.sin(rot)
    pts = np.stack([cx + x * cr - y * sr, cy + x * sr + y * cr], 1)
    crisp_fill(cv, [pts], (0.36, 0.20, 0.09), a)
    crisp_fill(cv, [pts * 0.0 + np.stack([cx + (x * 0.8 - R * 0.08) * cr - (y * 0.8) * sr,
                                         cy + (x * 0.8 - R * 0.08) * sr + (y * 0.8) * cr], 1)], (0.48, 0.28, 0.12), 0.7 * a)
    v = np.linspace(-0.8, 0.8, 30)
    sx = np.sin(v * 3.2) * R * 0.10
    sy = v * R * 0.88
    sillon = np.stack([cx + sx * cr - sy * sr, cy + sx * sr + sy * cr], 1)
    crisp_lines(cv, [sillon], (0.16, 0.08, 0.03), 0.9 * a, max(int(R * 0.06), 3))
    _halo(gl, cx, cy, R * 1.0, (1.0, 0.55, 0.2), 0.05 * a)


def oignon(cv, gl, s, cx, cy, R, a, t):
    """Oignon jaune : bulbe doré plus large en bas, col effilé en haut, racines, lignes des couches."""
    v = np.linspace(-1.0, 1.0, 70)
    w = R * 0.92 * np.sqrt(np.clip(1 - v ** 2, 0, 1)) * (0.45 + 0.55 * ((v + 1) / 2) ** 0.55)
    w = np.where(v < -0.80, w * np.clip((v + 1.0) / 0.20, 0.25, 1), w)
    ys = cy + v * R * 0.95
    pts = np.concatenate([np.stack([cx - w, ys], 1), np.stack([cx + w, ys], 1)[::-1]])
    crisp_fill(cv, [pts], (0.80, 0.52, 0.24), a)
    for k in (-0.6, -0.3, 0.0, 0.3, 0.6):
        crisp_lines(cv, [np.stack([cx + k * w, ys], 1)[4:-3]], (0.56, 0.32, 0.11), 0.6 * a, 2)
    crisp_lines(cv, [np.stack([cx - w * 0.55, ys], 1)[10:45]], (1.0, 0.85, 0.6), 0.25 * a, max(int(R * 0.05), 2))
    crisp_lines(cv, [[(cx, cy - R * 0.93), (cx + R * 0.06, cy - R * 1.22)]], (0.55, 0.36, 0.16), a,
                max(int(R * 0.06), 3))
    for k in range(-3, 4):
        crisp_lines(cv, [[(cx + k * R * 0.04, cy + R * 0.92), (cx + k * R * 0.11, cy + R * 1.12)]],
                    (0.88, 0.82, 0.70), 0.8 * a, 2)
    _halo(gl, cx, cy, R * 1.1, (1.0, 0.7, 0.3), 0.04 * a)


FONCTIONS = dict(steak=steak, vapeur=vapeur, poele=poele, casserole=casserole, sucre_mol=sucre_mol,
                 acide_amine=acide_amine, aromes=aromes, pain=pain, frites=frites, cafe=cafe, oignon=oignon)
