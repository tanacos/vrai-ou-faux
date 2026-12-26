# -*- coding: utf-8 -*-
"""Terres émergées (Natural Earth, domaine public) : globe qui tourne et cartes. Aucune frontière politique."""
import functools
import math
import os

import cv2
import numpy as np

from . import noyau as N
from .base import Dessin, col, decoupe, flou, papier

ICI = os.path.dirname(os.path.abspath(__file__))


@functools.lru_cache(maxsize=2)
def terres(jeu="monde"):
    z = np.load(os.path.join(ICI, "donnees", "terres.npz"))
    p, i = z[jeu], z[jeu + "_i"]
    return [p[a:b] for a, b in zip(i[:-1], i[1:])]


@functools.lru_cache(maxsize=2)
def masque_monde(w=2048):
    """Masque des terres en projection équirectangulaire (w x w/2)."""
    h = w // 2
    d = Dessin(w, h)
    d.c.set_fill_rule(1)
    for p in terres():
        lo = np.degrees(np.unwrap(np.radians(p[:, 0].astype(float))))         # anneaux qui passent l'antiméridien
        la = p[:, 1].astype(float)
        if abs(lo[-1] - lo[0]) > 300:                                         # Antarctique : fermé par le pôle
            lo, la = np.append(lo, [lo[-1], lo[0]]), np.append(la, [-90, -90])
        for dec in (-360, 0, 360):
            x = (lo + dec + 180) / 360 * w
            if x.max() > 0 and x.min() < w:
                d.ligne(np.column_stack([x, (90 - la) / 180 * h]), True)
    d.c.fill()
    return d.alpha()


class Globe:
    """Terre en papier découpé, en rotation. rayon en pixels ; axe incliné de « inclinaison » degrés."""

    def __init__(self, rayon, mer=("1C4F7A", "0A1E3C"), terre=("E9C27A", "8F5E2A"), inclinaison=18, lat=18):
        R = self.R = int(rayon)
        n = 2 * R + 8
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        x, y = (x - n / 2 + .5) / R, (y - n / 2 + .5) / R
        r2 = x * x + y * y
        z = np.sqrt(np.clip(1 - r2, 0, 1))
        self.al = np.clip((1 - np.sqrt(r2)) * R + .5, 0, 1)
        a, b = math.radians(inclinaison), math.radians(lat)
        X, Y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        Y2, Z2 = -Y * math.cos(b) + z * math.sin(b), Y * math.sin(b) + z * math.cos(b)
        self.lat = np.arcsin(np.clip(Y2, -1, 1))
        self.lon = np.arctan2(X, Z2)
        self.x, self.y, self.z = x, y, z
        w = 2048
        m = masque_monde(w)
        g = papier(w // 2, w, 3)
        yy = np.linspace(0, 1, w // 2, dtype=np.float32)[:, None, None]
        t = col(terre[0]) * (1 - yy * .4) + col(terre[1]) * yy * .4
        s = np.roll(flou(m, 5), 5, 0)
        e = np.roll(flou(m, 1.2), 2, 0) - np.roll(flou(m, 1.2), -2, 0)
        mer_ = col(mer[0]) * (1 - .55 * s[..., None]) + 0 * yy
        self.im = (mer_ * (1 - m[..., None]) + t * m[..., None] * (1 - .28 * np.clip(e, -1, 1))[..., None]) * (1 + .05 * g[..., None])
        self.im = np.concatenate([self.im, self.im[:, :8]], 1).astype(np.float32)
        self.fond = col(mer[1])
        self.w = w

    def rendre(self, lon0, soleil=(-.55, -.45, .70), ambiance=.22, terres_op=1.0):
        """(rgb droit, alpha) ; lon0 : longitude au centre, en degrés."""
        u = ((self.lon + math.radians(lon0 + 180)) / (2 * math.pi) % 1.0) * self.w
        v = (math.pi / 2 - self.lat) / math.pi * (self.w / 2)
        im = cv2.remap(self.im, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        s = np.array(soleil, np.float32)
        s /= np.linalg.norm(s)
        l = np.clip(self.x * s[0] + self.y * s[1] + self.z * s[2], 0, 1) ** .8
        lim = (1 - self.z) ** 3
        im = im * (ambiance + 1.05 * l)[..., None] + (lim * (.25 + l))[..., None] * np.array([.35, .62, .95], np.float32) * .55
        return im, self.al


def projeter(p, lon0, lat0, ech, cx=540, cy=960):
    """Mercator local : (n, 2) lon/lat -> pixels ; ech = pixels par degré de longitude."""
    p = np.asarray(p, float)
    f = lambda la: np.degrees(np.log(np.tan(np.pi / 4 + np.radians(la) / 2)))
    return np.column_stack([cx + (p[:, 0] - lon0) * ech, cy - (f(p[:, 1]) - f(lat0)) * ech])


def carte(w, h, lon0, lat0, ech, terre=("E7CFA0", "B98E56"), jeu="orient", bord=("FFF0C8", .4, 2)):
    """Calque des terres en papier découpé (à poser sur une mer) ; mêmes conventions que projeter()."""
    d = Dessin(w, h)
    d.c.set_fill_rule(1)
    for p in terres(jeu):
        q = projeter(p, lon0, lat0, ech, w / 2, h / 2)
        if q[:, 0].max() < 0 or q[:, 0].min() > w or q[:, 1].max() < 0 or q[:, 1].min() > h:
            continue
        d.ligne(q, True)
    d.c.fill()
    return decoupe(d.alpha(), terre[0], terre[1], bord=bord, ombre=(3, 10, 16, .55), y0=0, y1=h)
