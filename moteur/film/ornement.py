# -*- coding: utf-8 -*-
"""Ornements : motif géométrique étoilé (méthode de Hankin), rosaces, rinceaux et lettrines, arcades, points du jour.
Côté Coran : géométrie et arabesque ; côté Bible : enluminure végétale. Même soin, même place pour les deux."""
import functools
import math

import numpy as np

from .base import TAU, Dessin, col, decoupe, mix
from .nature import feuille


# ---------------------------------------------------------------- géométrie étoilée
def _croise(p, u, q, v):
    d = u[0] * v[1] - u[1] * v[0]
    if abs(d) < 1e-9:
        return None
    t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / d
    return (p[0] + u[0] * t, p[1] + u[1] * t), t


def _hankin(poly, angle):
    """Rayons issus du milieu de chaque côté, prolongés jusqu'à leur voisin : étoile inscrite dans le polygone."""
    n = len(poly)
    c = np.mean(poly, 0)
    M, D = [], []
    for i in range(n):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % n])
        m = (a + b) / 2
        t = (b - a) / np.linalg.norm(b - a)
        k = np.array([-t[1], t[0]])
        if np.dot(k, c - m) < 0:
            k = -k
        M.append(m)
        D.append((t * math.cos(angle) + k * math.sin(angle), -t * math.cos(angle) + k * math.sin(angle)))
    seg = []
    for i in range(n):
        j = (i + 1) % n
        r = _croise(M[i], D[i][0], M[j], D[j][1])
        if r and r[1] > 0:
            x = r[0]
            seg.append((tuple(M[i]), x))
            seg.append((tuple(M[j]), x))
    return seg


@functools.lru_cache(maxsize=8)
def etoiles8(pas, nx, ny, angle=67.5):
    """Segments d'un réseau d'étoiles à 8 branches (pavage octogones + carrés) centré en (0, 0)."""
    a = pas / (1 + math.sqrt(2))                                                          # côté de l'octogone
    seg = []
    th = math.radians(angle)
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            cx, cy = i * pas, j * pas
            R = a / 2 / math.sin(math.pi / 8)
            o = [(cx + R * math.cos(math.pi / 8 + k * math.pi / 4), cy + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
            seg += _hankin(o, th)
            qx, qy = cx + pas / 2, cy + pas / 2
            r = a / math.sqrt(2)
            seg += _hankin([(qx + r * math.cos(k * math.pi / 2), qy + r * math.sin(k * math.pi / 2)) for k in range(4)], th)
    return np.array(seg, float)


def tracer_segments(d, seg, u=1.0, ep=5.0, ox=0, oy=0, rayon=None, largeur=.35):
    """Trace les segments ; u 0..1 : dessin progressif depuis le centre (rayon = distance couverte à u = 1)."""
    c = d.c
    m = seg.mean(1)
    dist = np.hypot(m[:, 0], m[:, 1])
    R = rayon or dist.max()
    av = np.clip((u * (1 + largeur) - dist / R) / largeur, 0, 1) if u < 1 else np.ones(len(seg))
    c.set_line_width(ep)
    for (p, q), a in zip(seg, av):
        if a <= 0:
            continue
        c.move_to(ox + p[0], oy + p[1])
        c.line_to(ox + p[0] + (q[0] - p[0]) * a, oy + p[1] + (q[1] - p[1]) * a)
    c.stroke()
    return av


def etoile(d, x, y, r, n=8, creux=.765, a0=0.0):
    """Étoile à n branches (creux .765 = deux carrés croisés pour n = 8)."""
    d.ligne([(x + r * (1 if k % 2 == 0 else creux) * math.cos(a0 + math.pi * k / n), y + r * (1 if k % 2 == 0 else creux) * math.sin(a0 + math.pi * k / n))
             for k in range(2 * n)], True)
    return d


def petales(d, x, y, r0, r1, n=16, larg=.9, a0=0.0):
    """Couronne de n pétales pointus."""
    c = d.c
    for k in range(n):
        a = a0 + TAU * k / n
        w = math.pi / n * larg
        c.move_to(x + r0 * math.cos(a - w), y + r0 * math.sin(a - w))
        rm = mix(r0, r1, .55)
        c.curve_to(x + rm * math.cos(a - w * 1.05), y + rm * math.sin(a - w * 1.05), x + mix(r0, r1, .85) * math.cos(a - w * .35),
                   y + mix(r0, r1, .85) * math.sin(a - w * .35), x + r1 * math.cos(a), y + r1 * math.sin(a))
        c.curve_to(x + mix(r0, r1, .85) * math.cos(a + w * .35), y + mix(r0, r1, .85) * math.sin(a + w * .35), x + rm * math.cos(a + w * 1.05),
                   y + rm * math.sin(a + w * 1.05), x + r0 * math.cos(a + w), y + r0 * math.sin(a + w))
        c.close_path()
    return d


def _sur(a, b):
    fa, fb = a.astype(np.float32), b.astype(np.float32)
    return np.clip(fb + fa * (1 - fb[..., 3:4] / 255) + .5, 0, 255).astype(np.uint8)


def rosace(R, fond=("13265C", "0A1534"), trait="F2B84B", accent="35C4C8", centre=("1B3A7A", "0E1F4C"), n=16):
    """Médaillon d'enluminure géométrique (repère de sourate) : couches de papier superposées. Centre libre pour un nombre."""
    w = int(2 * R + 70)
    x = y = w / 2
    # couronne extérieure
    d = Dessin(w, w)
    petales(d, x, y, R * .70, R, n).plein()
    d.rond(x, y, R * .80).plein()
    t = decoupe(d.alpha(), fond[0], fond[1], bord=(trait, .55, 2), ombre=(0, 8, 12, .55))
    d = Dessin(w, w)
    petales(d, x, y, R * .72, R * .93, n, .62).trait(max(R * .010, 1.4))
    for k in range(n):
        a = TAU * (k + .5) / n
        d.rond(x + R * .86 * math.cos(a), y + R * .86 * math.sin(a), R * .022).plein()
    d.rond(x, y, R * .70).trait(max(R * .018, 1.8))
    t = _sur(t, decoupe(d.alpha(), "FFE3A3", trait, ombre=None, relief=.12))
    # anneau d'entrelacs
    d = Dessin(w, w)
    d.rond(x, y, R * .675).plein()
    t = _sur(t, decoupe(d.alpha(), centre[0], centre[1], bord=(accent, .35, 2), ombre=(0, 5, 9, .5)))
    d = Dessin(w, w)
    m = 12
    d.c.set_line_width(max(R * .014, 1.6))
    for s in (0, 1):
        pts = [(x + (R * .575 + R * .050 * math.cos(m * a + s * math.pi)) * math.cos(a), y + (R * .575 + R * .050 * math.cos(m * a + s * math.pi)) * math.sin(a))
               for a in np.linspace(0, TAU, 240, endpoint=False)]
        d.ligne(pts, True).c.stroke()
    t = _sur(t, decoupe(d.alpha(), accent, accent, ombre=None, relief=.10))
    # étoile centrale
    d = Dessin(w, w)
    etoile(d, x, y, R * .50, 8, .765, math.pi / 8).plein()
    t = _sur(t, decoupe(d.alpha(), "24509A", "122C62", bord=(trait, .7, 2.5), ombre=(0, 5, 9, .55)))
    d = Dessin(w, w)
    etoile(d, x, y, R * .465, 8, .765, math.pi / 8).trait(max(R * .012, 1.5))
    t = _sur(t, decoupe(d.alpha(), "FFE3A3", trait, ombre=None))
    return t


# ---------------------------------------------------------------- enluminure végétale
def volute(d, x, y, r, a0, sens=1, tours=1.35, ep=5, feuilles=True, u=1.0, graine=0):
    """Tige qui s'enroule en spirale, avec feuilles et petites boules ; u : tracé progressif."""
    c = d.c
    n = 60
    pts = []
    for k in range(int(n * u) + 1):
        v = k / n
        a = a0 + sens * TAU * tours * v
        q = r * (1 - v) ** .85
        pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    if len(pts) < 2:
        return pts
    for k in range(len(pts) - 1):
        c.set_line_width(ep * (1 - .55 * k / n))
        c.move_to(*pts[k])
        c.line_to(*pts[k + 1])
        c.stroke()
    if feuilles:
        for k in range(6, len(pts) - 1, 9):
            ta = math.atan2(pts[k + 1][1] - pts[k][1], pts[k + 1][0] - pts[k][0])
            L = r * .42 * (1 - .5 * k / n)
            feuille(c, *pts[k], L, ta - sens * .95, .30)
            feuille(c, *pts[k], L * .62, ta + sens * .80, .30)
        c.fill()
    if u >= .98:
        d.rond(*pts[-1], ep * 1.25).plein()
    return pts


def frise_vegetale(d, x0, y0, x1, y1, r=34, ep=4.5, u=1.0):
    """Rinceau le long d'un segment : volutes alternées."""
    L = math.hypot(x1 - x0, y1 - y0)
    ta = math.atan2(y1 - y0, x1 - x0)
    n = max(int(L / (r * 2.1)), 1)
    for k in range(n):
        v = sat_(u * (n + 1) - k)
        if v <= 0:
            continue
        m = (k + .5) / n
        s = 1 if k % 2 else -1
        x, y = mix(x0, x1, m), mix(y0, y1, m)
        volute(d, x, y, r, ta + math.pi * (0 if s > 0 else 1) + s * .2, s, 1.2, ep, True, v)


def sat_(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def arcade(d, x, y, w, h, ep=16, colonnes=True):
    """Arc en plein cintre (cadre) : intérieur laissé vide."""
    c = d.c
    r = w / 2
    c.set_fill_rule(1)
    c.move_to(x - r - ep, y)
    c.line_to(x - r - ep, y - h + r)
    c.arc(x, y - h + r, r + ep, math.pi, TAU)
    c.line_to(x + r + ep, y)
    c.close_path()
    c.move_to(x - r, y)
    c.line_to(x - r, y - h + r)
    c.arc(x, y - h + r, r, math.pi, TAU)
    c.line_to(x + r, y)
    c.close_path()
    c.fill()
    c.set_fill_rule(0)


def arc_plein(c, x, y, w, h):
    """Ouverture en plein cintre, base centrée en (x, y) ; remplit la forme."""
    r = w / 2
    c.move_to(x - r, y)
    c.line_to(x - r, y - h + r)
    c.arc(x, y - h + r, r, math.pi, TAU)
    c.line_to(x + r, y)
    c.close_path()
    c.fill()


def arc_brise(c, x, y, w, h):
    """Chemin d'un arc brisé outrepassé simple (porte orientale), base centrée en (x, y)."""
    r = w / 2
    c.move_to(x - r, y)
    c.line_to(x - r, y - h * .60)
    c.curve_to(x - r, y - h * .82, x - r * .42, y - h * .92, x, y - h)
    c.curve_to(x + r * .42, y - h * .92, x + r, y - h * .82, x + r, y - h * .60)
    c.line_to(x + r, y)
    c.close_path()
