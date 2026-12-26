# -*- coding: utf-8 -*-
"""Épisode 1 « La création en 6 jours » en documentaire animé : 22 plans, tous calés sur la narration.

Ni Dieu, ni prophète, ni ange, ni silhouette humaine : le Trône n'est pas représenté (lumière hors champ), l'être humain est
raconté par deux lignes d'empreintes. Bible = or et enluminure végétale ; Coran = bleu nuit, turquoise et géométrie."""
import math

import cv2
import numpy as np

from film import cartes as K
from film import decors as D
from film import faune as F
from film import nature as V
from film import noyau as N
from film import objets3d as T
from film import ornement as O
from film import typo as Y
from film.base import *  # noqa: F401,F403
from film.base import _projeter
from film.montage import Plan
from film.plans import Passages

CHAPITRES = [("LA QUESTION", "hook"), ("LA MÉTHODE", "methode"), ("LA BIBLE", "genese"), ("LE CORAN", "coran7"), ("FACE À FACE", "compare")]
FIN_SOUS_TITRES = "outro:debut-0.1"


# Genèse 1,1-8, Louis Segond 1910 (domaine public), relu sur bibleserver.com, lueur.org et blueletterbible.org
GENESE = ((1, "Au commencement, Dieu créa les cieux et la terre."),
          (2, "La terre était informe et vide: il y avait des ténèbres à la surface de l'abîme, et l'esprit de Dieu se mouvait au-dessus des eaux."),
          (3, "Dieu dit: Que la lumière soit! Et la lumière fut."),
          (4, "Dieu vit que la lumière était bonne; et Dieu sépara la lumière d'avec les ténèbres."),
          (5, "Dieu appela la lumière jour, et il appela les ténèbres nuit. Ainsi, il y eut un soir, et il y eut un matin: ce fut le premier jour."),
          (6, "Dieu dit: Qu'il y ait une étendue entre les eaux, et qu'elle sépare les eaux d'avec les eaux."),
          (7, "Et Dieu fit l'étendue, et il sépara les eaux qui sont au-dessous de l'étendue d'avec les eaux qui sont au-dessus de l'étendue. Et cela fut ainsi."),
          (8, "Dieu appela l'étendue ciel. Ainsi, il y eut un soir, et il y eut un matin: ce fut le second jour."))


def bande(w, tete, corps, base, z, *a, x=CX, **k):
    """Colline prête à poser : calque dont la crête moyenne tombe à y = base."""
    t, y = D.colline(w, tete, corps, *a, **k)
    c = Calque(t, x, base, z, ax=.5, ay=tete / t.shape[0])
    c.crete = y
    c.tete = tete
    return c


def reflet_astre(img, x, yh, larg, c, force, t, graine=0, y1=H):
    """Chemin de lumière brisé sur l'eau, sous un astre."""
    r = np.random.default_rng(graine)
    n = 46
    u = np.linspace(.02, 1, n) ** 1.5
    y = yh + 6 + u * (y1 - yh)
    b = .5 + .5 * np.sin(t * (1.6 + r.uniform(0, 1.4, n)) + r.uniform(0, 9, n))
    L = larg * (.35 + 1.6 * u) * (.35 + .65 * b)
    X = x + (r.uniform(-1, 1, n)) * larg * (.2 + 1.1 * u) + 6 * np.sin(t * 1.3 + u * 20)
    d = Dessin(W // 2, H // 2)
    for k in range(n):
        d.c.set_source_rgba(1, 1, 1, float(.25 + .75 * b[k]) * (1 - .55 * u[k]))
        d.rond(X[k] / 2, y[k] / 2, max(L[k] / 2, 1), max((2 + 7 * u[k]) / 2, .8)).plein()
    N.ajouter(img, d.alpha()[..., None] * col(c), force, True)


# ================================================================ OUVERTURE
class Ouverture(Plan):
    """Deux livres ouverts dans la nuit ; leurs lumières se rejoignent et font tourner un monde. Puis le monde se partage."""
    debut = 0.0
    etalon = "neutre"

    def preparer(self):
        v = self.v
        self.t6, self.tq, self.to = v("hook:6"), v("hook:alors"), v("hook:ouvrons")
        self.carton(-.9, v("hook:alors-0.35"), ["Bible et Coran :", "la *création*"], etiquette="LA CRÉATION DU MONDE", taille=92, voile=.30)
        self.carton("hook:alors-0.05", v("hook:ouvrons+0.10"), ["Disent-ils la", "*même chose* ?"], etiquette="LA QUESTION", taille=100, voile=.34)
        self.fd = fond([(0, "04071A"), (.35, "0C1640"), (.62, "1A1C46"), (.80, "1C1634"), (1, "0A0814")])
        n = N.bruit(W // 4, H // 4, 2, 5, .010, .010, .3, 5, .55, 0, 1.2)
        gx = np.linspace(-1, 1, W // 4, dtype=np.float32)[None, :]
        n = np.clip(n * 1.3 + .45, 0, 1) ** 2
        neb = (n * np.clip(.5 - gx, 0, 1))[..., None] * col("E08A3A") * .30 + (n * np.clip(.5 + gx, 0, 1))[..., None] * col("2A9AA8") * .30
        N.ajouter(self.fd, neb.astype(np.float32), 1.0, True)
        self.et = Etoiles(620, 21, -100, 1500)
        self.R = 236
        self.g0 = K.Globe(self.R)
        self.ga = K.Globe(self.R, mer=("9A6A36", "3A2412"), terre=("FFE2A0", "B9803A"))
        self.gb = K.Globe(self.R, mer=("0E3A72", "061634"), terre=("8FEDE4", "2A8A98"))
        self.A, self.B = T.Livre("bible", 1), T.Livre("coran", 2)
        d = Dessin(90, 90)
        O.etoile(d, 45, 45, 17, 8, .62).plein()
        self.lampe = decoupe(d.alpha(), "FFFBE6", "FFD27A", ombre=None, relief=0, grain=0)
        r = np.random.default_rng(9)
        n = self.np = 2600
        self.ph, self.vi = r.uniform(0, 1, n), r.uniform(.085, .17, n)
        self.cote = np.where(np.arange(n) % 2 == 0, -1.0, 1.0)
        self.a0, self.rr, self.la, self.ta = r.uniform(0, TAU, n), r.uniform(.25, 1, n), r.normal(0, .34, n), r.uniform(.9, 2.7, n)
        self.po = Poussieres(90, 3, (1, .9, .75), 3.0, 0, H, (5, -14), (.35, 1.5))
        self.gx = np.broadcast_to(self.g0.x, self.g0.al.shape)

    def monde(self, t):
        """(x, y, échelle) du globe."""
        e = pas(self.to - .1, self.t1, t)
        return 540, 878 - 26 * math.sin(t * .8) * .4 - 760 * e ** 1.5, mix(1.06, 1.0, doux(t / 2.6)) * (1 + .05 * pas(self.tq, self.to, t))

    def camera(self, t):
        a = doux(t / 2.8)
        e = doux((t - self.to + .15) / (self.t1 - self.to + .15))
        pos = np.array([mix(-.25, .12, pas(0, self.to, t)), mix(1.75, 2.05, a), mix(4.35, 4.75, a)])
        cib = np.array([0, .30, 0.0])
        pos2, cib2 = np.array([0, 4.15, 2.55]), np.array([0, 0, .06])              # elle s'élève : les deux livres vus d'en haut, à égalité
        return T.Cam3D(pos * (1 - e) + pos2 * e, cib * (1 - e) + cib2 * e, 1500, 540, mix(1385, 1010, e), .03 * math.sin(t * .5) * (1 - e))

    def flux(self, t, G):
        """Particules : colonne au-dessus de chaque livre, puis enroulement autour du globe."""
        gx, gy, ge = G
        s = (self.ph + self.vi * (t + 6)) % 1.0
        c3 = self.camera(t).proj(np.array([[-1.02, .15, 0], [1.02, .15, 0]]))
        x0, y0 = np.where(self.cote < 0, c3[0, 0], c3[1, 0]), np.where(self.cote < 0, c3[0, 1], c3[1, 1])
        R = self.R * ge
        u = np.clip(s / .52, 0, 1)
        k = u * u * (3 - 2 * u)
        ang = self.a0 + t * 1.7 * -self.cote + u * 7
        ray = (92 * (1 - u) ** .8 + 26) * self.rr
        ax, ay = gx + self.cote * R * .95, gy + R * .55
        X = x0 + (ax - x0) * k + np.cos(ang) * ray
        Y_ = y0 + (ay - y0) * u ** .85 + np.sin(ang) * ray * .28
        Z = np.sin(ang)
        w = np.clip((s - .50) / .50, 0, 1)
        fi = self.cote * (.35 + w * 5.2) + (math.pi / 2)
        ro = R * (1.10 + .30 * self.rr * (1 - .4 * w))
        X2, Y2, Z2 = gx + ro * np.sin(fi), gy + ro * np.cos(fi) * .30 + (self.la * (1 - w) + .10) * R + R * .22 * np.sin(fi) * .5, np.cos(fi)
        f = np.clip((s - .47) / .10, 0, 1)
        X, Y_, Z = X * (1 - f) + X2 * f, Y_ * (1 - f) + Y2 * f, Z * (1 - f) + Z2 * f
        a = np.clip(s / .05, 0, 1) * np.clip((1 - s) / .16, 0, 1)
        C = np.where(self.cote[:, None] < 0, col("FFBE5A")[None], col("58E0DC")[None])
        return X, Y_, Z, a, C

    def image(self, t):
        img = self.fd.copy()
        cam = Camera(x=30 * math.sin(t * .35), y=-20 * t, z=.02 * t)
        self.et.poser(img, cam, t, .95)
        G = gx, gy, ge = self.monde(t)
        c3 = self.camera(t)
        sort = pas(self.to - .1, self.to + .75, t)
        ecart = 118 * rebond(sat((t - self.tq + .15) / .75), 1.0) * (1 - .0 * sort)
        pg = 1 - sort
        halo(img, gx, gy, 430 * ge, "3E5CA8", .55 * pg)
        b = c3.proj(np.array([[-1.02, .1, 0], [1.02, .1, 0]]))
        fz = 1 + .10 * math.sin(t * 7) * math.sin(t * 3.1)
        for k, c in ((0, "FFB648"), (1, "3FD6D2")):
            s = -1 if k == 0 else 1
            D.faisceau(img, b[k, 0], b[k, 1], gx + s * self.R * .55, gy + self.R * .3, 60, 120, c, .75 * fz * pg, t, k)
        X, Y_, Z, a, C = self.flux(t, G)
        ar = Z < 0
        tail = (1.5 + 1.5 * self.rr)
        P = np.column_stack([X, Y_, tail * (1 + .25 * Z), C, a * .85 * (1 - .8 * sort)])
        N.semer(img, P[ar], 0)
        # le monde (entier, puis partagé)
        lon = 38 + t * 7
        if t < self.tq - .15:
            im, al = self.g0.rendre(lon, soleil=(-.5, .35, .75), ambiance=.32)
            self.poser_globe(img, im, al, gx, gy, ge, 1)
        else:
            q = pas(self.tq - .15, self.tq + .45, t)
            for s, g in ((-1, self.ga), (1, self.gb)):
                im, al = g.rendre(lon, soleil=(-.5, .35, .75), ambiance=.36)
                if q < 1:
                    i0, _ = self.g0.rendre(lon, soleil=(-.5, .35, .75), ambiance=.32)
                    im = i0 * (1 - q) + im * q
                m = np.clip((self.gx * s) * self.R * ge + .5, 0, 1)
                bord = np.exp(-np.abs(self.gx) * self.R / 5) * m
                im = im + (bord * 1.3 * q)[..., None] * (col("FFE0A0") if s < 0 else col("B8FFF8"))
                self.poser_globe(img, im, al * m, gx + s * ecart * .5, gy, ge, 1)
            halo(img, gx, gy, 60 + ecart * .9, "FFF6DC", .95 * q * pg)
            D.faisceau(img, gx, gy + 280, gx, gy - 280, 6 + ecart * .20, 6 + ecart * .20, "FFF4D8", .9 * q * pg, t, 5)
        # six lampes en orbite
        for k in range(6):
            tk = self.t6 + .075 * k
            v = t - tk
            if v < 0:
                continue
            an = TAU * k / 6 + .55 * t
            x, y, z = gx + 392 * ge * math.cos(an), gy + 118 * ge * math.sin(an) + 60 * math.cos(an), math.sin(an)
            e = ressort(v / .6) * (1 + .18 * z)
            al = (1 - pas(self.tq + .1, self.tq + .6, t)) if t > self.tq else 1
            if z < -.05 and abs(x - gx) < self.R * .9:
                al *= .25
            halo(img, x, y, 62 * e, "FFD27A", .85 * al)
            poser_libre(img, self.lampe, x, y, 1.15 * e, t * .8 + k, al)
        N.semer(img, P[~ar], 0)
        # les livres
        zb = np.full((H, W), 1e9, np.float32)
        ouv = lambda d: [((t * .16 + d + j * .33) % 1.0) for j in range(2)] if t < self.to - .1 else [((t * 1.55 + d + j * .21) % 1.0) for j in range(5)]
        omb = pas(0, 1, 1)
        self.A.rendre(img, c3, (-1.02, 0, 0), .80, .12, .12, ouv(.05), .85 * fz + .5 * sort, .50, zb, .16)
        self.B.rendre(img, c3, (1.02, 0, 0), .80, -.12, .12, ouv(.48), .85 * fz + .5 * sort, .50, zb, .16)
        halo(img, b[0, 0], b[0, 1] - 20, 150, "FFC868", .55 * fz)
        halo(img, b[1, 0], b[1, 1] - 20, 150, "6FE3E6", .50 * fz)
        eclat(img, .70, .55)
        self.po.poser(img, cam, t, .8)
        if sort > .3:
            halo(img, 540, 960, 820, "FFE8C4", .80 * pas(self.t1 - .55, self.t1, t))
        return img

    @staticmethod
    def poser_globe(img, im, al, x, y, e, op):
        n = im.shape[0]
        t = np.empty((n, n, 4), np.uint8)
        t[..., :3] = np.clip(im * al[..., None] * 255, 0, 255)
        t[..., 3] = al * 255
        poser_libre(img, t, x, y, e, 0, op)

    def moments(self):
        return [0.0, 2.2, self.t6 + .55, self.tq + .9, self.to + .25, self.to + .75]

    def sons(self):
        return [(0, "ouverture", {}), (0, "nuit", dict(d=self.t1)), (self.t6, "lampes", dict(n=6, pas=.075)), (self.tq - .1, "fracture", {}), (self.to - .15, "pages", dict(d=1.6)), (self.to + .2, "souffle", {})]


# ================================================================ LA MÉTHODE
class Frise(Plan):
    """La Bible commence par un récit suivi : sept arches, un seul fil d'or, jour après jour."""
    debut = "methode:debut-0.12"
    transition = ("traversee", .60, dict(cx=540, cy=960, fort=.8))
    etalon = "genese"
    voile_st = "2A140A"
    PAS, X0 = 408, 540

    def preparer(self):
        v = self.v
        self.tb, self.ts, self.tj = v("methode:bible"), v("methode:suivi"), v("methode:jour")
        self.carton("methode:debut", v("methode:bible-0.25"), ["D'abord,", "la *méthode*"], etiquette="LA MÉTHODE", taille=96, voile=.30, c_voile="2A140A")
        self.carton("methode:bible-0.05", self.t1 + .1, ["La Bible : un", "récit *suivi*"], etiquette="LA MÉTHODE", taille=90, voile=.60, c_voile="2A140A")
        P, X0 = self.PAS, self.X0
        L = P * 8 + 700
        self.L = L
        h = 1500
        xs = [350 + P * (k + .75) for k in range(7)]
        self.xs = xs
        # mur
        d = Dessin(L, h)
        d.c.rectangle(6, 6, L - 12, h - 12)
        d.plein()
        m = d.alpha()
        t = Dessin(L, h)
        for x in xs:
            O.arc_plein(t.c, x, 860, 306, 520)
        m = np.clip(m - t.alpha(), 0, 1)
        g = decoupe(m, "D9B070", "7A4A28", lum=[(L * .5, 420, 1500, "FFD890", .16)], bord=("FFEBC0", .5, 3), ombre=(0, 12, 20, .6), relief=.14, grain=.07, y0=0, y1=h)
        d = Dessin(L, h)
        for k, x in enumerate(xs):
            O.arcade(d, x, 862, 312, 524, 15)
            for s in (-1, 1):
                d.c.rectangle(x + s * 183 - 11, 560, 22, 312)
                d.plein()
                d.c.rectangle(x + s * 183 - 19, 545, 38, 18)
                d.plein()
                d.c.rectangle(x + s * 183 - 19, 866, 38, 20)
                d.plein()
        for k in range(6):
            x = (xs[k] + xs[k + 1]) / 2
            O.volute(d, x - 34, 322, 50, 3.3, 1, 1.3, 5.5)
            O.volute(d, x + 34, 322, 50, -.15, -1, 1.3, 5.5)
            O.petales(d, x, 410, 9, 27, 8).plein()
        O.frise_vegetale(d, 60, 232, L - 60, 232, 34, 4.6)
        for y in (178, 286 - 96 + 92, 905):
            d.c.rectangle(40, y, L - 80, 5)
            d.plein()
        g = O._sur(g, decoupe(d.alpha(), "FFE6A8", "B97C28", ombre=(0, 5, 8, .5), relief=.2, y0=150, y1=900))
        self.mur = Calque(g, 0, 0, 1.0, ax=0, ay=0)
        self.vi = [image8(D.vignette(j + 1)) for j in range(7)]
        # médaillons des jours
        self.med = []
        for j in range(7):
            d = Dessin(180, 180)
            O.petales(d, 90, 90, 40, 58, 12).plein()
            d.rond(90, 90, 46).plein()
            a = decoupe(d.alpha(), "FFD884", "B4741E", ombre=(0, 5, 8, .5), bord=("FFF6D8", .5, 2))
            d = Dessin(180, 180)
            d.rond(90, 90, 36).plein()
            self.med.append(O._sur(a, decoupe(d.alpha(), "5A2A18", "34150C", ombre=None)))
        d = Dessin(1400, 2300)
        for j in range(8):
            for i in range(5):
                q = 1 if (i + j) % 2 else -1
                O.volute(d, 140 + 280 * i, 150 + 285 * j, 118, .6 * q + (0 if q > 0 else math.pi), q, 1.45, 9)
        g = decoupe(d.alpha(), "8A5426", "5A3014", ombre=(0, 7, 12, .6), relief=.22, y0=0, y1=2300, lum=[(700, 1100, 900, "FFB860", .22)])
        self.cuir = Calque(g, 540, 960, 2.2)
        self.fd = fond([(0, "2E160C"), (.45, "6A381C"), (1, "2A130A")])
        self.po = Poussieres(110, 6, (1, .85, .55), 2.4, 200, 1700, (10, -10))

    def cadrage(self, t):
        """Position (x du mur au centre) et zoom : vue d'ensemble, puis parcours du jour 1 au jour 7."""
        a = doux((t - self.tb + .35) / .95)
        z = mix(.335, .92, a)
        b = doux((t - self.tb - .30) / (self.t1 - self.tb - .10))
        x = mix(self.L / 2, mix(self.xs[0] + 60, self.xs[6] - 60, b), a)
        return x, z + .025 * pas(self.t0, self.tb, t), mix(620, 640, a)

    def image(self, t):
        img = np.empty((H, W, 3), np.float32)
        img[:] = self.fd
        X, z, yc = self.cadrage(t)
        self.cuir.poser(img, Camera(x=(X - self.L / 2) * .16, z=.45 * (z - .33)), op=.95)
        ox, oy = 540 - X * z, 905 - yc * z
        f = (t - self.t0)
        for j, x in enumerate(self.xs):                                              # vignettes, un peu plus loin que le mur
            px = 540 + (x - X) * z * .94 + (x - X) * z * .06
            dec = (x - X) * .055 * z
            if -300 < px < W + 300:
                N.poser(img, self.vi[j], [[z * 1.06, 0, px - 180 * z * 1.06 - dec], [0, z * 1.0, oy + 322 * z]], 1, (1.06, 1.03, .98))
        self.mur.tex is not None and N.poser(img, self.mur.tex, [[z, 0, ox], [0, z, oy]], 1)
        # fil d'or et médaillons
        yf = oy + 1040 * z
        av = mix(self.xs[0] - 260, self.xs[6] + 260, sat((t - self.t0 - .15) / 1.5)) if t < self.tb - .3 else self.xs[6] + 260
        d = Dessin(W // 2, H // 2)
        n = 90
        pts = [(ox + (self.xs[0] - 260 + (av - self.xs[0] + 260) * k / n) * z, yf + 9 * z * math.sin(k * .55 + t * 2.2)) for k in range(n + 1)]
        d.ligne([(a / 2, b / 2) for a, b in pts]).trait(3.4 * max(z, .5))
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 7)[..., None] * col("FFB040"), 1.5, True)
        N.ajouter(img, m[..., None] * col("FFE9B0"), 1.0, True)
        tete = pts[-1]
        for j, x in enumerate(self.xs):
            px = ox + x * z
            vis = av >= x
            if not vis or not -120 < px < W + 120:
                continue
            tk = self.t0 + .15 + 1.5 * (x - self.xs[0] + 260) / (self.xs[6] - self.xs[0] + 520)
            e = ressort((t - tk) / .55) * z * 1.05
            pres = math.exp(-((px - 540) / 190) ** 2) * pas(self.tb, self.tb + .6, t)
            halo(img, px, yf, 110 * z, "FFC860", (.35 + .8 * pres))
            poser_libre(img, self.med[j], px, yf, e * (1 + .20 * pres))
            Y.ecrire(img, str(j + 1), px, yf + 17 * e * (1 + .2 * pres), "titre", 50, IVOIRE, 1, 0, .6, 0, ech=e * (1 + .2 * pres), note=False)
        if t < self.tb - .2:
            halo(img, tete[0], tete[1], 70, "FFF0C0", 1.2)
        halo(img, 540, 760, 700, "FFC878", .16)
        eclat(img, .74, .38)
        self.po.poser(img, Camera(x=X * .5), t, .8)
        return img

    def moments(self):
        return [self.t0 + .9, self.tb + .55, self.ts + .2, self.t1 - .5]

    def sons(self):
        return [(self.t0, "parchemin", {}), (self.t0 + .15, "fil", dict(d=1.5))] + [(self.tb + .55 + .30 * k, "perle", dict(k=k)) for k in range(7)]


class Constellation(Plan):
    """Le Coran : la création évoquée par passages, dans plusieurs sourates. Chaque médaillon porte un numéro de sourate."""
    debut = "methode:le+0.02"
    transition = ("etoile", .62, dict(cy=850))
    etalon = "coran"
    voile_st = "040A24"
    # sourate, x, y (place finale à l'écran), profondeur, rayon. Versets : 7:54, 10:3, 11:7, 25:59, 32:4, 41:9-12, 50:38, 57:4
    M = [(7, 262, 872, 1.5, 124), (10, 622, 834, 2.1, 92), (11, 884, 880, 1.9, 100), (25, 480, 1024, 2.6, 78), (32, 850, 1330, 1.3, 128), (41, 250, 1405, 1.25, 138),
         (50, 565, 1330, 2.0, 108), (57, 916, 508, 3.0, 78)]

    def preparer(self):
        v = self.v
        self.tp, self.tr, self.ts = v("methode:passages"), v("methode:repartis"), v("methode:sourates")
        self.carton("methode:coran#1", self.t1 + .05, ["Le Coran :", "par *passages*"], etiquette="LA MÉTHODE", ref="7:54 · 10:3 · 11:7 · 25:59 · 32:4 · 41:9-12 · 50:38 · 57:4", taille=92,
                    voile=.36, accent=TURQUOISE, c_voile="040A20")
        self.fd = fond([(0, "03071C"), (.45, "0B1E52"), (.75, "0A2A58"), (1, "040A22")])
        n = N.bruit(W // 4, H // 4, 7, 1, .009, .009, .9, 5, .55, 0, 1.3)
        N.ajouter(self.fd, (np.clip(n * 1.4 + .35, 0, 1) ** 2)[..., None] * col("1E7A90"), .42, True)
        self.et = Etoiles(800, 31, -200, H + 100)
        d = Dessin(1700, 2300)
        O.tracer_segments(d, O.etoiles8(300, 4, 5), 1, 3.4, 850, 1150)
        self.motif = Calque(decoupe(d.alpha() * .55, "3E78C0", "1E4A90", ombre=None, relief=0, grain=0), 540, 980, 5.5, ech=1.6)
        self.ros = [O.rosace(int(r * 1.35)) for (_, _, _, _, r) in self.M]
        self.po = Poussieres(120, 8, (.65, .95, 1), 2.4, 0, H, (4, -8))
        r = np.random.default_rng(2)
        self.av = [Calque(floutex(O.rosace(150), 7), 60, 260, .55, op=.55), Calque(floutex(O.rosace(120), 6), 1060, 1700, .60, op=.6)]
        # ordre d'allumage
        self.al = [self.t0 + .55, self.tp - .15, self.tp + .10, self.tp + .32, self.tr + .10, self.tr + .36, self.tr + .62, self.ts + .02]

    def cam(self, t):
        a = doux((t - self.t0 + .2) / 2.9)
        return Camera(x=mix(-330, 0, a) + 22 * math.sin(t * .7), y=mix(-150, 0, a), z=mix(.74, .0, a) - .03 * (t - self.t0) * 0, rot=mix(-.07, .0, a) + .010 * math.sin(t * .6))

    def image(self, t):
        img = self.fd.copy()
        cam = self.cam(t)
        self.et.poser(img, cam, t)
        self.motif.poser(img, cam, rot=.03 * t, op=.55 + .15 * math.sin(t))
        pos = []
        for (n, x, y, z, r) in self.M:
            pos.append(cam.point(x + 7 * math.sin(t * .9 + n), y + 9 * math.cos(t * .8 + n), z))
        # fils de lumière d'un passage à l'autre
        d = Dessin(W // 2, H // 2)
        for i in range(len(pos) - 1):
            u = pas(self.al[i], self.al[i + 1], t)
            if u <= 0:
                continue
            (x0, y0, _), (x1, y1, _) = pos[i], pos[i + 1]
            q = -.60 if i == len(pos) - 2 else .16                                # le dernier fil passe par la droite : il ne croise ni sous-titre ni référence
            mx, my = (x0 + x1) / 2 + (y1 - y0) * q, (y0 + y1) / 2 - (x1 - x0) * q
            P = [((1 - s) ** 2 * x0 + 2 * s * (1 - s) * mx + s * s * x1, (1 - s) ** 2 * y0 + 2 * s * (1 - s) * my + s * s * y1) for s in np.linspace(0, u, 26)]
            d.c.set_source_rgba(1, 1, 1, .8)
            d.ligne([(a / 2, b / 2) for a, b in P]).trait(1.5)
            if u < 1:
                halo(img, P[-1][0], P[-1][1], 70, "D8FFFA", 1.3)
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("35C4C8"), 1.6, True)
        N.ajouter(img, m[..., None] * col("FFE9B8"), .9, True)
        for i in sorted(range(len(pos)), key=lambda i: -self.M[i][3]):
            n, _, _, z, r = self.M[i]
            x, y, k = pos[i]
            on = pas(self.al[i] - .05, self.al[i] + .22, t)
            v = t - self.al[i]
            e = k * r / (r * 1.35) * (1 + (.16 * math.exp(-v * 6) * math.sin(v * 16) if v > 0 else 0))
            halo(img, x, y, r * k * 1.7, "2FB8C8", .15 + .70 * on)
            poser_libre(img, self.ros[i], x, y, e, .10 * t * (1 if i % 2 else -1), 1, teinte=tuple(mix(np.float32((.34, .38, .50)), np.float32((1.06, 1.06, 1.06)), on)))
            tl = int(max(min(r * k * .66, 170), 18))
            Y.ecrire(img, str(n), x, y + tl * .35, "titre", tl, mix(col("8090B8"), IVOIRE, on), .55 + .45 * on, 0, .7, 0, note=False)
            if -.12 < v < .6:
                halo(img, x, y, r * k * (1.2 + 2 * max(v, 0)), "FFE9B8", .9 * pas(-.12, .04, v) * (1 - max(v, 0) / .6))
        for c in self.av:
            c.poser(img, cam)
        eclat(img, .72, .45)
        self.po.poser(img, cam, t, .7)
        return img

    def moments(self):
        return [self.t0 + .5, self.tp + .3, self.tr + .5, self.t1 - .4]

    def sons(self):
        return [(self.t0 - .1, "etoile", {})] + [(a, "medaillon", dict(k=i)) for i, a in enumerate(self.al)]


class LivreGenese(Plan):
    """Le livre s'ouvre, les pages tournent, la caméra plonge dans la première lettre."""
    debut = "genese:debut-0.20"
    transition = ("fondu", .50)
    etalon = "genese"
    voile_st = "2A140A"
    force_st = .95

    def preparer(self):
        v = self.v
        self.carton("genese:voici+0.05", v("genese:1+0.02"), ["La Genèse,", "chapitre *1*"], etiquette="LA BIBLE", taille=96, voile=.30, c_voile="1A0C06")
        self.l = T.Livre("bible", 1)
        self.l.pg = T.page("bible", "gauche", graine=1, ech=2.4, lettre="A", texte=GENESE)
        self.fd = fond([(0, "140A08"), (.5, "3A1E12"), (1, "1A0D08")])
        d = Dessin(1800, 1500)
        d.c.rectangle(4, 4, 1792, 1492)
        d.plein()
        self.table = decoupe(d.alpha(), "6A3A20", "2A140A", grain=.16, ombre=None, relief=0)
        self.po = Poussieres(170, 12, (1, .84, .55), 2.4, 0, H, (7, -12))

    def image(self, t):
        u = self.u(t)
        e = doux(u * 1.04) ** 1.35
        # lettrine : page gauche, coin haut ; coordonnées sur la page (u depuis le dos, v depuis le haut)
        L = np.array([-(1 - (112 + 125) / 760), .10, (-.5 + (140 + 125) / 1040) * 1.36])
        pos = np.array([mix(.35, L[0] + .02, e), mix(3.1, .92, e), mix(2.6, L[2] + .34, e)])
        cib = np.array([mix(0, L[0], e), 0, mix(.05, L[2], e)])
        cam = T.Cam3D(pos, cib, 1500, mix(540, 400, e), mix(1010, 900, e), mix(-.10, .05, e))
        img = self.fd.copy()
        q = np.stack(np.meshgrid(np.linspace(-3, 3, 13), np.linspace(-2.6, 2.6, 13)), -1)
        P = np.stack([q[..., 0], np.full(q.shape[:2], -.14), q[..., 1]], -1)
        l = .40 + .85 * np.exp(-(q[..., 0] ** 2 + q[..., 1] ** 2) / 2.6)
        T.nappe(img, None, cam, P, self.table, l)
        pg = [sat((t - self.t0 + .30 - .17 * k) / .62) for k in range(5)]
        fz = 1 + .06 * math.sin(t * 9)
        self.l.rendre(img, cam, (0, 0, 0), 1.0, 0, .11, pg, .55 * fz, .60)
        b = cam.proj(np.array([[0, .2, -.1]]))[0]
        halo(img, b[0], b[1], 420, "FFC868", .50 * fz * (1 - .6 * e))
        halo(img, 400, 900, 560, "FFD890", .16)
        eclat(img, .74, .40)
        self.po.poser(img, Camera(z=.3 * u), t, .9)
        return img

    def moments(self):
        return [self.t0 + .35, self.t0 + 1.0, self.t1 - .30]

    def sons(self):
        return [(self.t0 - .1, "pages", dict(d=1.2)), (self.t1 - .7, "souffle", {})]


# ================================================================ LA BIBLE — jour 1
class JourUn(Plan):
    """Les eaux dans la nuit, sous des voiles de ténèbres ; au mot « lumière », les voiles s'écartent."""
    debut = "genese:1+0.18"
    transition = ("traversee", .62, dict(cx=390, cy=880, fort=1.1))
    etalon = "genese"

    def preparer(self):
        self.tl = self.v("genese:lumiere")
        self.yh = 1010
        self.carton("genese:le-0.12", self.t1 + .18, ["La *lumière*"], etiquette="JOUR 1", ref="Genèse 1, 3-5", taille=112, voile=.46, c_voile="1C1438", retard=self.tl - self.v("genese:le-0.12") - .16)
        self.cj = Y.CompteurJours(7)
        self.cs = degrade([(0, "4A5A96"), (.5, "26326A"), (1, "121A40")], 40)
        self.cj_ = degrade([(0, "FFF0C0"), (.18, "FFC46A"), (.45, "E0703E"), (.75, "6A4A86"), (1, "28356E")], 40)
        self.fn = fond([(0, "0A0E26"), (.30, "161E42"), (.525, "26315E"), (1, "0A0E22")])
        self.fj = fond([(0, "2C3C80"), (.18, "7A5392"), (.34, "E07A4A"), (.46, "FFC46A"), (.525, "FFF3CC"), (1, "FFE0A0")])
        self.po = Poussieres(130, 5, (1, .9, .7), 2.4, 300, 1700, (4, -22))
        # voiles, du plus profond au plus proche : (côté, écart au centre fermé, ouvert, phase, teinte de nuit, teinte éclairée)
        self.vo = []
        for k, (n, j) in enumerate((("4A5896", "F6D2A4"), ("38447C", "D9A0A0"), ("28315F", "8C74AC"), ("1A2148", "3C4684"))):
            for c in (-1, 1):
                self.vo.append((c, -190 + 52 * k, 96 + 104 * k, 1.3 * k + (2.1 if c > 0 else 0), col(n), col(j), k))
        self.gr = (1 + .055 * papier(self.yh + 14, W, 3))[..., None].astype(np.float32)

    def tenebres(self, img, t, l):
        """Voiles de papier sombre ; chacun a un bord ondulé qui se retire vers le côté, l'intérieur s'éclaire près de l'ouverture."""
        h = self.yh + 14
        y = np.arange(h, dtype=np.float32)[:, None]
        x = np.arange(W, dtype=np.float32)[None, :]
        ciel = img[:h]
        for c, ferme, ouvert, ph, nuit, jour, k in self.vo:
            u = sortie((t - self.tl + .16 - .045 * (3 - k)) / .72)
            pli = (12 + 14 * u) * np.sin(y / (150 + 16 * k) + ph + t * .9) + 5 * np.sin(y / 58 + 2 * ph - t * 1.3)
            X = 560 + c * (mix(ferme, ouvert, u) + 120 * u * (y / h) ** 2.2 + pli)
            d = (x - X) * c                                                       # > 0 : dans le voile
            a = np.clip(d + .5, 0, 1)
            ciel *= (1 - .42 * np.exp(np.minimum(d, 0) / 20) * (1 - a))[..., None]    # ombre portée sur ce qui est derrière
            dr = .5 + .5 * np.sin(d / 47 + .9 * np.sin(y / 190 + ph) + ph)
            v = (.84 + .26 * dr) * (.80 + .30 * y / h)
            c_ = (nuit * (1 - l) + jour * l) * v[..., None] * self.gr
            pres = np.exp(-np.maximum(d, 0) / 105) * l
            c_ = c_ + pres[..., None] * np.float32((.42, .27, .12)) + (np.exp(-((d - 2.2) / 1.9) ** 2) * (.045 + .765 * l))[..., None] * np.float32((1.0, .93, .74))
            ciel *= (1 - a)[..., None]
            ciel += c_ * a[..., None]

    def image(self, t):
        l = pas(self.tl - .10, self.tl + .42, t)
        fl = math.exp(-max(t - self.tl, 0) * 3.4) * pas(self.tl - .10, self.tl + .03, t)
        cam = Camera(z=.10 + .10 * self.u(t), y=-12 * self.u(t))
        img = cv2.addWeighted(self.fn, 1 - l, self.fj, l, 0) if l > .001 else self.fn.copy()
        x, yh = 560, self.yh
        if l > 0:
            halo(img, x, yh - 10, 260 + 640 * l, "FFD890", 1.15 * l)
            halo(img, x, yh - 10, 90 + 130 * l, "FFFFF0", 1.6 * l + 2.0 * fl)
        self.tenebres(img, t, l)
        ciel = self.cs * (1 - l) + self.cj_ * l
        N.eau(img, yh, ciel, t * 1.25, x, reflet=.03 + 1.82 * l + 1.2 * fl, agitation=.85, lumiere=mix(col("8AA0E0"), col("FFDC96"), l),
              fond=mix(col("0B1024"), col("3A2A48"), l), echelle=1.15, largeur=120 + 90 * l)
        gx = np.abs(np.arange(H) - yh)
        ln = np.exp(-(gx / 5.0) ** 2) * (.05 + .95 * l)
        img += (ln[:, None] * np.exp(-((np.arange(W) - x) / (260 + 420 * l)) ** 2))[..., None].astype(np.float32) * np.float32((1, .92, .74))
        brume(img, yh - 170, yh + 130, mix(col("4A5A98"), col("FFD9A0"), l), .55 - .20 * l, t, .010, .10, 2)
        if l > .02:
            rayons_dieu(img, x, yh - 14, .85 * l + .9 * fl, (1, .86, .58), .80, 1.0, 52, .974)
        eclat(img, .80, .35 + .5 * fl)
        self.po.poser(img, cam, t, .95 * l)
        return img

    def textes(self, img, t):
        self.cj.dessiner(img, t, [(1, self.tl)], pas(self.t0 + .3, self.t0 + .8, t))

    def moments(self):
        return [self.t0 + .5, self.tl + .06, self.t1 - .3]

    def sons(self):
        return [(self.t0, "mer_nuit", dict(d=self.t1 - self.t0 + 1.0)), (self.tl - 1.0, "montee", dict(d=1.0)), (self.tl, "lumiere", {})]


# ================================================================ jours 2 à 4 en accéléré
class JourQuatre(Plan):
    """Le ciel s'ouvre (jour 2), la terre sort des eaux (jour 3) ; au jour 4 seulement, le soleil se lève et passe, puis la lune et les étoiles."""
    debut = "genese:le#2+0.02"
    transition = ("fondu", .34)
    etalon = "genese"
    voile_st = "101C40"

    def preparer(self):
        self.ts = self.t0 + .36                                                  # le compteur marque 4 : le soleil peut paraître
        self.tl = self.v("genese:luminaires")
        self.te = self.v("genese:etoiles")
        self.yh = 1080
        self.carton(self.ts - .04, self.t1 + .1, ["Deux grands", "*luminaires*"], etiquette="JOUR 4", ref="Genèse 1, 14-19", taille=94, voile=.50, c_voile="1A2A5C", accent="FFE3A3")
        self.cj = Y.CompteurJours(7)
        self.so, self.lu = D.soleil(128), D.lune(92, .0)
        self.et = Etoiles(900, 9, -120, 1080, taille=1.15)
        self.et.ordre = np.clip(self.et.ordre * .7 + .3 * self.et.y / 1080, 0, 1)
        pl = lambda d, y: (V.palmier(d, 420, y[420], 330, 3), V.palmier(d, 545, y[545], 250, 8), V.arbre(d, 860, y[860], 280, 5), V.arbre(d, 1130, y[1130], 210, 11, "cypres"),
                           V.arbre(d, 1200, y[1200], 260, 14, "cypres"), V.arbre(d, 1010, y[1010], 190, 21, "olivier"))
        ti, yi, ri = D.ile(1420, 420, 170, 24, 6, "3F6A5C", "1C3B3C", pl)
        self.ile = Calque(ti, 590, 1262, 3.2, ax=.5, ay=ri / ti.shape[0])
        self.b = [bande(1700, 60, 420, 1050, 9, 60, 14, 2.4, "montagne", "8C93B8", "5A628E", x=600),
                  None,
                  bande(1500, 330, 700, 1610, 1.15, 34, 12, 1.9, "colline", "2F5A4C", "12302E",
                        lambda d, y: (V.fougere(d, 190, y[190] + 20, 300, .1, 2), V.fougere(d, 1330, y[1330] + 20, 340, -.1, 5), V.fougere(d, 820, y[820] + 30, 190, 0, 8)),
                        (1100, (30, 110), 9), x=540, bord=("FFE0A8", .6, 3))]
        self.ck = [(0, [(0, "E07850"), (.30, "FFB878"), (.565, "FFEBC0"), (1, "8AA8C0")]), (.14, [(0, "8496D8"), (.30, "FFCBA4"), (.565, "FFF2CE"), (1, "9AB8D0")]),
                   (.34, [(0, "4C9CD8"), (.30, "9AD0F0"), (.565, "FFF8E4"), (1, "A0C4DC")]), (.62, [(0, "4A8ED0"), (.30, "A8D2EE"), (.565, "FFF2D4"), (1, "98BCD8")]),
                   (.82, [(0, "5A4AA0"), (.30, "E87A62"), (.565, "FFCB80"), (1, "7A6A98")]), (1, [(0, "070B26"), (.30, "121A4C"), (.565, "46549C"), (1, "182044")])]
        self.nu = [Calque(D.banc_nuages(760, 120, "FFFFFF", "B8C6E0", 3), 180, 560, 9), Calque(D.banc_nuages(900, 140, "FFFFFF", "AEBBD8", 7), 960, 600, 7),
                   Calque(D.banc_nuages(680, 100, "FFFFFF", "C0CBE4", 9), 520, 420, 12)]

    # hauteur du soleil : lever -> zénith -> coucher pendant que la phrase avance
    def etat(self, t):
        a = pas(self.ts, self.te - .08, t)                                        # 0 sous l'horizon, 1 couché
        ang = math.pi * mix(-.13, 1.06, a)
        sx, sy = 590 - 470 * math.cos(ang), self.yh - (270 if math.sin(ang) > 0 else 600) * math.sin(ang) + 10 + 190 * pas(.86, 1, a)      # il passe sous le titre
        m = pas(self.tl + .28, self.t1 + .2, t)
        lx, ly = 1010 - 330 * m, self.yh + 110 - 470 * m
        return sx, sy, lx, ly, pas(self.te - .40, self.te + .25, t), a

    def image(self, t):
        sx, sy, lx, ly, nuit, av = self.etat(t)
        haut = sat((self.yh - sy) / 220)
        j = melange
        A = cles(self.ck, max(min(av / 1.0, .86), 0) if nuit <= 0 else mix(min(av, .86), 1, nuit))
        img = fond(A)
        cam = Camera(x=-26 + 60 * self.u(t), y=26 - 40 * self.u(t), z=.16 * self.u(t))
        self.et.poser(img, cam, t, nuit, allumage=1.2 * pas(self.te - .25, self.t1, t))
        leve = pas(self.yh + 150, self.yh - 60, sy)                              # avant le lever : une clarté diffuse, sans disque ni rayons
        if av > 0 and sy < self.yh + 160:
            f = (1 - nuit) * (.15 + .85 * leve)
            halo(img, sx, sy, 560, "FFCB70", .85 * f)
            halo(img, sx, sy, 200, "FFF4D0", 1.0 * f)
            poser_libre(img, self.so, sx, sy, 1, .25 * t, 1)
        if ly < self.yh + 80:
            halo(img, lx, ly, 420, "A8C0FF", .55 * nuit)
            poser_libre(img, self.lu, lx, ly, 1.0, -.2, 1)
        for k, n in enumerate(self.nu):
            tn = j(j("FFD0A0", "FFFFFF", haut), "4A5488", nuit)
            n.poser(img, cam, dx=(t - self.t0) * (120 + 40 * k), dy=-190 * (1 - pas(self.t0 - .1, self.t0 + .8, t)), teinte=tuple(tn), op=.95)
        b0 = self.b[0]
        em = lambda d, f: 1 - rebond(sat((t - self.t0 - d) / f), .9)               # la terre émerge
        teinte = lambda k: tuple(j(j(("F0B890", "FFFFFF")[0], "FFFFFF", haut), ("7A88C8", "6474B0", "8090C8")[k], nuit))
        b0.poser(img, cam, dy=300 * em(.19, .75), teinte=teinte(0))
        ciel = degrade([(0, A[2][1]), (.5, A[1][1]), (1, A[0][1])], 40)
        N.eau(img, self.yh, ciel, t * 1.2, sx if nuit < .5 else lx, reflet=1.1 * (1 - nuit) * pas(self.yh + 60, self.yh - 60, sy) + .55 * nuit,
              agitation=.75, lumiere=j("FFD890", "C8D8FF", nuit), fond=tuple(j("1E5A78", "080C22", nuit)), echelle=1.2, largeur=130)
        x, y, k = cam.point(self.ile.x, self.ile.y, self.ile.z)
        self.ile.poser(img, cam, dy=-460 * em(.19, .90) - 4, teinte=tuple(teinte(1) * np.float32((.55, .75, .85))), op=.40, sy=-.42, ymin=y)      # reflet
        self.ile.poser(img, cam, dy=460 * em(.19, .90), teinte=teinte(1), ymax=y + 6)
        brume(img, 940, 1230, j("FFF4DC", "5A68A8", nuit), .34, t, .010, .07, 4)
        if nuit < .9:
            rayons_dieu(img, sx, sy, .50 * (1 - nuit) * leve, (1, .86, .60), .82, .9)
        self.b[2].poser(img, cam, dy=780 * em(.19, .75), teinte=teinte(2))
        eclat(img, .82, .40)
        return img

    def textes(self, img, t):
        self.cj.dessiner(img, t, [(1, 0), (2, self.t0 + .02), (3, self.t0 + .19), (4, self.ts)], 1)

    def moments(self):
        return [self.t0 + .28, self.ts + .55, self.tl + .25, self.te + .35]

    def sons(self):
        return [(self.t0 - .1, "souffle", {}), (self.t0 + .15, "terre", {}), (self.ts, "carillon", dict(n=2)), (self.te, "etoiles", dict(d=1.4)), (self.t0, "vent", dict(d=3.0))]


# ================================================================ jour 6
class JourSix(Plan):
    """Travelling dans la savane au petit matin : les animaux marchent."""
    debut = "genese:le#3-0.05"
    transition = ("fondu", .36)
    etalon = "genese"
    voile_st = "3A1408"

    def preparer(self):
        self.t6 = self.v("genese:sixieme")
        self.carton("genese:sixieme", self.t1 + .1, ["Les *animaux*", "terrestres"], etiquette="JOUR 6", ref="Genèse 1, 24-25", taille=94, voile=.50, c_voile="4A1C10", accent="FFE3A3")
        self.cj = Y.CompteurJours(7)
        self.ciel = fond([(0, "C8643C"), (.20, "F0904E"), (.40, "FFC878"), (.53, "FFF0C4"), (1, "FFD890")])
        ac = lambda *P: (lambda d, y: [V.arbre(d, x, y[x], h, g, k) for x, h, g, k in P])
        self.b = [
            bande(2100, 60, 500, 985, 12, 74, 21, 3.0, "montagne", "E8A468", "C87A50", x=640),
            bande(2300, 330, 560, 1050, 6, 26, 5, 2.2, "colline", "CE8450", "9C5A3C", ac((300, 250, 4, "acacia"), (760, 190, 9, "acacia"), (1240, 270, 13, "acacia"), (1650, 200, 17, "acacia")), (500, (6, 16), 3), x=700),
            bande(2700, 520, 620, 1165, 3.2, 22, 8, 2.4, "colline", "A05E3A", "6A3626", ac((330, 470, 24, "acacia"), (1560, 430, 31, "acacia"), (2350, 460, 26, "acacia")), (900, (10, 28), 4), x=800),
            bande(3000, 160, 720, 1330, 1.9, 16, 11, 2.6, "colline", "7A402A", "3E1E1A", None, (1500, (14, 46), 6), x=900)]
        self.av = bande(3600, 260, 700, 1640, .86, 20, 15, 3.0, "colline", "3A1C18", "160A0C",
                        lambda d, y: [V.fougere(d, x, y[x] + 20, h, .1, g) for x, h, g in ((420, 330, 2), (1500, 380, 4), (2600, 340, 7), (3300, 360, 9))], (2200, (50, 170), 8), x=1200, bord=("FFC080", .5, 3))
        self.av.tex = floutex(self.av.tex, 2.2)
        q = lambda c0, c1, bd=.6: dict(c_haut=c0, c_bas=c1, bord=("FFE0A8", bd, 3), fond="E8A468")
        # (animal, x au départ, y du sol, z, phase)
        self.an = [(F.Animal("girafe", 150, **q("8E4E34", "5E2E24")), 150, 1172, 3.2, .0), (F.Animal("girafe", 128, **q("8E4E34", "5E2E24")), -70, 1166, 3.4, .4),
                   (F.Animal("elephant", 330, **q("5E3630", "2E181A", .75)), 640, 1352, 1.9, .15), (F.Animal("lion", 186, **q("74402A", "3E1E1A")), 190, 1345, 2.0, .6),
                   (F.Animal("cerf", 150, **q("6A3828", "381A18")), 1050, 1215, 2.7, .3), (F.Animal("belier", 112, **q("8A5438", "56302A")), 1230, 1240, 2.5, .8)]
        self.po = Poussieres(150, 7, (1, .86, .58), 2.4, 500, 1750, (-16, -8))

    def image(self, t):
        v = t - self.t0
        cam = Camera(x=-60 + 215 * v, y=0, z=.05 + .03 * v)
        img = self.ciel.copy()
        sx, sy = 660, 905
        halo(img, sx, sy, 620, "FFD27E", .75)
        halo(img, sx, sy, 190, "FFFBE6", 1.25)
        self.b[0].poser(img, cam)
        brume(img, 860, 1080, "FFE2A8", .55, t, .008, .05, 1)
        self.b[1].poser(img, cam)
        brume(img, 960, 1190, "FFD090", .42, t, .009, .06, 3)

        def betes(zmin, zmax):
            for a, x, y, z, p in sorted(self.an, key=lambda q: -q[3]):
                if zmin <= z < zmax:
                    X, Y_, k = cam.point(x + a.vitesse * v * z * .55 + 60 * v * (z - 1), y, z)
                    poser_libre(img, a.texture(t, p), X, Y_, k, ax=a.ax, ay=a.ay)
        self.b[2].poser(img, cam)
        betes(3.0, 9)
        rayons_dieu(img, sx, sy, .55, (1, .84, .54), .86, .95, 48, .972)
        betes(2.3, 3.0)
        self.b[3].poser(img, cam)
        betes(0, 2.3)
        brume(img, 1180, 1480, "E89A58", .24, t, .010, .09, 5)
        self.av.poser(img, cam)
        eclat(img, .84, .42)
        self.po.poser(img, cam, t, .9)
        return img

    def textes(self, img, t):
        self.cj.dessiner(img, t, [(1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, self.t0 + .02)], 1)

    def moments(self):
        return [self.t0 + .45, self.t1 - .5]

    def sons(self):
        return [(self.t0, "savane", dict(d=self.t1 - self.t0 + .6)), (self.t6 + .15, "pas_lourds", dict(d=1.7))]


class Empreintes(Plan):
    """« Puis l'être humain, homme et femme » : deux lignes d'empreintes naissent côte à côte dans le sable."""
    debut = "genese:puis-0.06"
    transition = ("fondu", .34)
    etalon = "genese"
    voile_st = "3A1408"

    def preparer(self):
        v = self.v
        self.th = v("genese:humain")
        self.carton("genese:letre-0.02", self.t1 + .1, ["L'être *humain*,", "homme et femme"], etiquette="JOUR 6", ref="Genèse 1, 27", taille=84, voile=.50, c_voile="4A1C10", accent="FFE3A3")
        self.cj = Y.CompteurJours(7)
        self.fd = fond([(0, "6A3A5A"), (.16, "C8604A"), (.32, "FFA85A"), (.415, "FFE6A8"), (1, "D8924A")])
        self.sable = D.sable()
        self.pied = [D.empreinte(210, True), D.empreinte(210, False)]
        self.b = [bande(1700, 40, 360, 800, 14, 46, 8, 2.2, "dune", "C8744A", "A85A3A", x=600),
                  bande(1700, 260, 330, 818, 8, 22, 15, 2.0, "dune", "9A4E38", "7A3A2C",
                        lambda d, y: (V.palmier(d, 330, y[330], 190, 3), V.palmier(d, 405, y[405], 150, 5), V.palmier(d, 1240, y[1240], 210, 9), V.palmier(d, 1330, y[1330], 160, 2)), x=560)]
        self.pas_ = []
        for k in range(15):
            z = 1.75 - .50 * k
            tk = self.th - .10 + .115 * k
            for c, x in ((0, -.46), (1, .46)):
                g = (k + c) % 2
                self.pas_.append((tk + .02 * c, x + (-.13 if g == 0 else .13) + .03 * math.sin(k * 1.7 + c), z + .05 * c, g, c))
        self.po = Poussieres(140, 14, (1, .85, .6), 2.2, 700, 1800, (22, -5))
        r = np.random.default_rng(3)
        self.gr = r.normal(0, 1, (len(self.pas_), 14, 3))

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        cam = T.Cam3D((mix(-.10, .06, u), mix(1.95, 2.25, u), mix(3.55, 3.05, u)), (0, mix(.55, .35, u), -1.6), 1500, 540, 1120, .01 * math.sin(t))
        yh = cam.proj(np.array([[0, 0, -400.0]]))[0, 1]
        sx = 640
        c2 = Camera(x=40 * u, z=.1 * u)
        halo(img, sx, yh - 20, 560, "FFD084", .9)
        halo(img, sx, yh - 26, 150, "FFFBE4", 1.5)
        for b in self.b:
            b.poser(img, c2, dy=yh - 806)
        n = 22
        zz = np.concatenate([np.linspace(3.0, -4, 16), np.geomspace(5, 60, 7) * -1])
        X, Z = np.meshgrid(np.linspace(-1, 1, 9), zz)
        L = 2.2 + 1.35 * (3.0 - Z)
        P = np.stack([X * L, np.zeros_like(X), Z], -1)
        uv = np.stack([(P[..., 0] / 7.0 + .5) % 1.0001, ((3.0 - Z) / 7.2)], -1)
        # sable : répété en miroir pour ne montrer ni couture ni bord
        U_ = P[..., 0] / 5.2 + .5
        V_ = (3.0 - Z) / 7.4
        for j in range(len(zz) - 1):
            za, zb_ = zz[j], zz[j + 1]
            La, Lb = min(2.2 + 1.35 * (3 - za), 60), min(2.2 + 1.35 * (3 - zb_), 90)
            xs = np.linspace(-1, 1, 9)
            Q = np.stack([np.stack([xs * La, 0 * xs, 0 * xs + za], -1), np.stack([xs * Lb, 0 * xs, 0 * xs + zb_], -1)], 0)
            va, vb = (3 - za) / 7.4, (3 - zb_) / 7.4
            m = lambda q: abs((q + 1) % 2 - 1)
            uu = np.stack([np.abs((xs * La / 5.2 + .5 + 1) % 2 - 1), np.abs((xs * Lb / 5.2 + .5 + 1) % 2 - 1)], 0)
            vv = np.stack([0 * xs + m(va), 0 * xs + m(vb)], 0)
            d0 = np.exp(-(3 - np.array([za, zb_])) / 9)[:, None]
            l = .62 + .30 * (1 - d0) + .55 * np.exp(-((Q[..., 0] - .25 * (3 - Q[..., 2])) / (1.2 + .35 * (3 - Q[..., 2]))) ** 2) * (.35 + .65 * (1 - d0))
            T.nappe(img, None, cam, Q, self.sable, l[..., None] * np.float32((1.05, .96, .88)), uv=np.stack([uu, vv], -1))
        N.voile(img, np.exp(-np.abs(np.arange(240) * 8 - yh - 10) / 95.0).astype(np.float32)[:, None] * np.ones((1, 135), np.float32), col("FFDCA0"), .75)
        for i, (tk, x, z, g, c) in enumerate(self.pas_):
            v = t - tk
            if v < 0:
                continue
            a = pas(0, .12, v)
            q = .50 * (1 + .10 * (1 - a))
            lx, lz = q * .8 / 1.45, q
            Q = np.array([[[x - lx / 2, .003, z - lz / 2], [x + lx / 2, .003, z - lz / 2]], [[x - lx / 2, .003, z + lz / 2], [x + lx / 2, .003, z + lz / 2]]])
            T.nappe(img, None, cam, Q, self.pied[g], (1, 1, 1), op=a * min(1, .35 + (z + 4) * .25))
            if v < .5:
                p = cam.proj(np.array([[x, .02, z]]))[0]
                k = 300 / p[2]
                gx = p[0] + self.gr[i, :, 0] * k * (.10 + v * .5)
                gy = p[1] - np.abs(self.gr[i, :, 1]) * k * v * .8 + 260 * v * v
                N.semer(img, np.column_stack([gx, gy, 1.2 + .8 * np.abs(self.gr[i, :, 2]), np.tile(col("FFDFA8"), (14, 1)), np.full(14, .8 * (1 - v / .5))]), 0)
        rayons_dieu(img, sx, yh - 24, .55, (1, .82, .52), .86, .95)
        eclat(img, .82, .42)
        self.po.poser(img, c2, t, .9)
        return img

    def textes(self, img, t):
        self.cj.dessiner(img, t, [(k, 0) for k in range(1, 7)], 1)

    def moments(self):
        return [self.t0 + .5, self.t1 - .35]

    def sons(self):
        return [(self.t0, "vent", dict(d=2.4))] + [(q[0], "pas_sable", dict(k=i)) for i, q in enumerate(self.pas_[::2])]


ROSE = [((180, 330), 1), ((180, 250), 2), ((205, 330), 3), ((180, 235), 4), ((190, 360), 5), ((200, 375), 6), ((180, 258), 7)]


class Rose:
    """Rosace des sept jours : six médaillons autour d'un centre d'or (le septième)."""

    def __init__(self, R=440):
        self.R = R
        w = self.w = 2 * R + 60
        c = w / 2
        r1, d1 = R * .285, R * .635
        self.r1, self.d1 = r1, d1
        self.ang = [-math.pi / 2 + TAU * k / 6 for k in range(6)]
        y, x = np.mgrid[0:int(2 * r1) + 6, 0:int(2 * r1) + 6].astype(np.float32)
        n = x.shape[0]
        ma = np.clip(r1 - np.hypot(x - n / 2 + .5, y - n / 2 + .5) + .5, 0, 1)
        self.im = []
        for (cx, cy), j in ROSE:
            v = D.vignette(j)
            q = 168
            sub = v[max(cy - q, 0):cy + q, max(cx - q, 0):cx + q]
            sub = cv2.resize(sub, (n, n), interpolation=cv2.INTER_CUBIC)
            self.im.append(vers8(np.clip(sub * 1.04, 0, 1), ma))
        # armature
        d = Dessin(w, w)
        d.rond(c, c, R).plein()
        m = d.alpha()
        t = Dessin(w, w)
        for a in self.ang:
            t.rond(c + d1 * math.cos(a), c + d1 * math.sin(a), r1).plein()
        t.rond(c, c, r1).plein()
        for a in self.ang:                                                        # petits jours entre les médaillons
            b = a + math.pi / 6
            for q, rr in ((.86, .070), (.415, .036)):
                t.rond(c + R * q * math.cos(b), c + R * q * math.sin(b), R * rr).plein()
            for s in (-1, 1):
                t.rond(c + R * .915 * math.cos(b + s * .155), c + R * .915 * math.sin(b + s * .155), R * .030).plein()
        self.trous = t.alpha()
        cadre = decoupe(np.clip(m - t.alpha(), 0, 1), "8A5A34", "4A2A18", bord=("FFE0A0", .5, 3), ombre=(0, 12, 20, .6), relief=.18, grain=.08)
        g = Dessin(w, w)
        for rr, e in ((R - 8, 7), (R - 24, 3)):
            g.rond(c, c, rr).trait(e)
        for a in self.ang:
            g.rond(c + d1 * math.cos(a), c + d1 * math.sin(a), r1 + 3).trait(9)
            b = a + math.pi / 6
            g.rond(c + R * .86 * math.cos(b), c + R * .86 * math.sin(b), R * .075).trait(4)
        g.rond(c, c, r1 + 3).trait(10)
        O.petales(g, c, c, r1 + 10, r1 + 30, 24, .5).plein()
        self.cadre = O._sur(cadre, decoupe(g.alpha(), "FFE8AC", "C08428", ombre=(0, 4, 7, .5), relief=.22))
        self.n = n

    def poser(self, img, x, y, ech, rot, poses, centre, t, op=1.0):
        """poses : pour chaque jour 1..6, avancement 0..1 de la mise en place ; centre 0..1 : éclat du septième."""
        c = math.cos
        for k in range(6):
            u = poses[k]
            if u <= 0:
                continue
            e = rebond(sat(u), 1.2)
            q = self.d1 * ech * (1 + 1.9 * (1 - e))
            a = self.ang[k] + rot + (1 - e) * 1.3
            px, py = x + q * math.cos(a), y + q * math.sin(a)
            poser_libre(img, self.im[k], px, py, ech * mix(.55, 1.015, sat(e)), 0, min(u * 3, 1) * op)
        r = self.r1 * ech
        if centre > 0:
            poser_libre(img, self.im[6], x, y, ech * 1.015, 0, op, teinte=tuple(np.float32((1, 1, 1)) * mix(.22, 1.1, centre)))
        else:
            halo(img, x, y, r * .8, "8A5A34", .25)


class RoseAchevee(Plan):
    """« L'œuvre est achevée » : les six jours s'emboîtent dans une rosace."""
    debut = "repos:debut-0.12"
    transition = ("lumiere", .46, dict(cy=900))
    etalon = "genese"
    voile_st = "1C0A06"

    def preparer(self):
        v = self.v
        self.ta = v("repos:achevee")
        self.carton("repos:chapitre", self.t1 + .1, [], etiquette="GENÈSE, CHAPITRE 2", ref="", voile=.30, c_voile="1C0A06")
        self.r = Rose(440)
        d = Dessin(1400, 2300)
        for j in range(8):
            for i in range(5):
                q = 1 if (i + j) % 2 else -1
                O.volute(d, 140 + 280 * i, 150 + 285 * j, 118, .6 * q + (0 if q > 0 else math.pi), q, 1.45, 9)
        self.mur = Calque(decoupe(d.alpha(), "6A3A20", "44220F", ombre=(0, 7, 12, .6), relief=.22, y0=0, y1=2300), 540, 960, 2.4)
        self.fd = fond([(0, "1E0D08"), (.45, "4A2614"), (1, "180A06")])
        self.po = Poussieres(170, 15, (1, .85, .55), 2.6, 0, H, (5, -10))

    def image(self, t):
        img = self.fd.copy()
        v = t - self.t0
        cam = Camera(z=.10 * v, x=12 * math.sin(t))
        x, y = 540, 778
        fin = pas(self.ta - .06, self.ta + .16, t)
        pul = math.exp(-max(t - self.ta, 0) * 2.6) * fin
        halo(img, x, y, 640, "FFB860", .30 + .50 * fin)
        self.mur.poser(img, cam, op=.95)
        halo(img, x, y, 470, "FFD890", .45 + .9 * pul)
        poses = [(t - (self.t0 + .12 + .235 * k)) / .48 for k in range(6)]
        rot = -.55 * (1 - doux(v / 1.9)) * 1.0
        e = mix(.98, .80, doux(v / 2.2)) * (1 + .03 * pul)
        self.r.poser(img, x, y, e, rot, poses, 0.001, t)
        poser_libre(img, self.r.cadre, x, y, e, rot, 1, teinte=tuple(np.float32((1, 1, 1)) * (.92 + .5 * pul)))
        Y.ecrire(img, "7", x, y + 34, "titre", 100, OR_CLAIR, .35 + .2 * math.sin(t * 3), 0, .5, 0, note=False)
        if fin > 0:
            rayons_dieu(img, x, y, .55 * fin + 1.0 * pul, (1, .84, .55), .70, .80, 44, .97)
            r = 390 * (1 + 1.3 * (t - self.ta))
            d = Dessin(W // 4, H // 4)
            d.rond(x / 4, y / 4, r / 4).trait(5)
            N.ajouter(img, cv2.GaussianBlur(d.alpha(), (0, 0), 3)[..., None] * col("FFE0A0"), 1.6 * pul, True)
        eclat(img, .74, .40)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.t0 + .75, self.ta - .25, self.ta + .10]

    def sons(self):
        return [(self.t0 + .12 + .235 * k + .33, "pierre", dict(k=k)) for k in range(6)] + [(self.ta, "accord", {})]


class JourSept(Plan):
    """Tout ralentit : un lac d'or, un cerf immobile sur la rive, trois grues qui planent au loin."""
    debut = "repos:le-0.10"
    transition = ("fondu", .60)
    etalon = "genese"
    voile_st = "4A2008"

    def preparer(self):
        v = self.v
        self.tr, self.tb, self.ts = v("repos:repose"), v("repos:benit"), v("repos:sanctifie")
        self.carton("repos:septieme+0.05", self.t1 + .1, ["Dieu se", "*repose*"], etiquette="JOUR 7", ref="Genèse 2, 2-3", taille=108, voile=.60, c_voile="5A2408", accent="FFE3A3")
        self.cj = Y.CompteurJours(7)
        self.yh = 1010
        self.fd = fond([(0, "A8603E"), (.14, "E89A54"), (.30, "FFC67A"), (.45, "FFE8AE"), (.527, "FFF6DA"), (1, "FFE0A0")])
        self.b = [bande(1700, 40, 330, 985, 14, 58, 31, 2.6, "montagne", "E8B47A", "D89A62", x=600, bord=("FFF4D8", .5, 2)),
                  bande(1700, 60, 260, 1000, 9, 34, 33, 2.4, "colline", "CE8E58", "B87848", lambda d, y: [V.arbre(d, x, y[x], h, g, k) for x, h, g, k in
                        ((180, 74, 3, "cypres"), (215, 60, 4, "cypres"), (1190, 70, 6, "chene"), (1260, 88, 8, "cypres"), (1420, 74, 9, "chene"))], x=600, bord=("FFF0CC", .5, 2))]
        ti, yi, ri = D.ile(1250, 640, 150, 18, 19, "7A4A2C", "3E2216", lambda d, y: (V.arbre(d, 860, y[860], 560, 12, "olivier"), V.arbre(d, 1010, y[1010], 300, 7, "cypres"), V.buisson(d, 700, y[700] + 6, 46, 4)),
                             (420, (8, 26), 4), ("FFE6B0", .7, 3), .84)
        self.rive = Calque(ti, 905, 1236, 3.0, ax=.5, ay=ri / ti.shape[0])
        self.cerf = F.Animal("cerf", 168, "5A3222", "2E1812", bord=("FFE0A8", .8, 3), marche=0, fond="FFE0A0", tete=-.05)
        self.yc = yi
        self.av = bande(1500, 860, 560, 1560, 1.2, 26, 41, 1.8, "colline", "3E2014", "160A07",
                        lambda d, y: (V.palmier(d, 236, y[236] + 30, 800, 6, .12), V.fougere(d, 330, y[330] + 20, 230, .1, 3), V.fougere(d, 1290, y[1290] + 24, 260, -.1, 5)), (900, (26, 100), 12), x=560,
                        bord=("FFCE8A", .5, 3))
        self.av2 = [(F.Vol(34, "7A4430", "5A3024", genre="grue", vitesse=.9), 700, 640, 0.0), (F.Vol(30, "7A4430", "5A3024", genre="grue", vitesse=.9), 628, 676, .4), (F.Vol(28, "7A4430", "5A3024", genre="grue", vitesse=.9), 640, 610, .7)]
        self.po = Poussieres(210, 16, (1, .92, .66), 2.7, 200, 1700, (3, -13), (.5, 2.2))

    def image(self, t):
        u = self.u(t)
        v = t - self.t0
        img = self.fd.copy()
        cam = Camera(x=-34 + 46 * u, y=-8 * u, z=.13 * u)
        yh = self.yh
        sx, sy = 470, 850
        ben, san = pas(self.tb - .1, self.tb + .6, t), pas(self.ts - .1, self.ts + .5, t)
        halo(img, sx, sy, 620 + 160 * ben, "FFD486", .85 + .25 * ben)
        halo(img, sx, sy, 170, "FFFFF0", 1.45 + .35 * ben)
        for vo, x, y, p in self.av2:
            X, Y_, k = cam.point(x + 26 * v, y - 9 * v, 9)
            poser_libre(img, vo.texture(t, p), X, Y_, k)
        self.b[0].poser(img, cam)
        brume(img, 900, 1030, "FFF0C8", .6, t, .008, .03, 2)
        self.b[1].poser(img, cam)
        ciel = degrade([(0, "FFF4D4"), (.25, "FFDA92"), (.6, "F0A85E"), (1, "B4683E")], 40)
        N.eau(img, yh, ciel, t * .55, sx, reflet=1.35 + .3 * ben, agitation=.42, lumiere=(1, .90, .62), fond=(.42, .22, .12), echelle=1.05, largeur=120)
        self.b[1].poser(img, cam, dy=22, sy=-.7, op=.30, ymin=yh, teinte=(.9, .8, .7))
        brume(img, 960, 1110, "FFF0C4", .50, t * .5, .008, .03, 4)
        X, Yr, k = cam.point(self.rive.x, self.rive.y, self.rive.z)
        self.rive.poser(img, cam, sy=-.55, op=.42, ymin=Yr, teinte=(.85, .7, .6))
        self.rive.poser(img, cam, ymax=Yr + 5)
        # le cerf, immobile ; seule la tête respire
        X, Y_, k = cam.point(690, 1196, self.rive.z)
        poser_libre(img, self.cerf.im[0], X, Y_, k * (1 + .003 * math.sin(t * 1.6)), .004 * math.sin(t * .9), ax=self.cerf.ax, ay=self.cerf.ay)
        rayons_dieu(img, sx, sy, .42 + .22 * ben, (1, .88, .58), .90, .92, 46, .972)
        for tt, f in ((self.tb, 1.0), (self.ts, .8)):                                # onde de lumière douce
            w = t - tt
            if 0 < w < 1.5:
                d = Dessin(W // 4, H // 4)
                d.rond(sx / 4, sy / 4, (110 + 900 * sortie(w / 1.5)) / 4).trait(14)
                N.ajouter(img, cv2.GaussianBlur(d.alpha(), (0, 0), 7)[..., None] * col("FFF0C0"), .75 * f * (1 - w / 1.5), True)
        self.av.poser(img, cam)
        eclat(img, .84, .42)
        self.po.poser(img, cam, t, .55 + .5 * san)
        return img

    def textes(self, img, t):
        self.cj.dessiner(img, t, [(k, 0) for k in range(1, 7)] + [(7, self.v("repos:septieme"))], 1)

    def moments(self):
        return [self.t0 + .8, self.tb + .5, self.t1 - .5]

    def sons(self):
        return [(self.t0, "lac", dict(d=self.t1 - self.t0 + .6)), (self.v("repos:septieme"), "cloche", {}), (self.tb, "souffle_doux", {}), (self.ts, "souffle_doux", {})]


# ================================================================ LE CORAN
class Portes(Plan):
    """Un réseau d'étoiles se dessine, devient une porte ajourée ; la lumière passe ; la porte s'ouvre."""
    debut = "coran7:debut-0.12"
    transition = ("lumiere", .60, dict(cx=540, cy=905, c=(.86, .95, 1.0)))
    etalon = "coran"
    voile_st = "040A24"

    def preparer(self):
        v = self.v
        self.tc, self.t7, self.to = v("coran7:coran"), v("coran7:7"), v("coran7:54-0.10")
        self.carton("coran7:voici+0.10", v("coran7:sourate-0.10"), ["Voici", "le *Coran*"], etiquette="LE CORAN", taille=108, voile=.56, accent=TURQUOISE, c_voile="040A20")
        self.carton("coran7:sourate", self.t1 + .05, ["Sourate *7*,", "verset 54"], etiquette="LE CORAN", taille=100, voile=.62, accent=TURQUOISE, c_voile="040A20")
        self.pas = 206
        self.p = T.Portes(620, 2060, "23509E", "0C2150", self.pas)
        self.seg = O.etoiles8(self.pas, 4, 6)
        self.ros = O.rosace(300)
        self.fd = fond([(0, "05103A"), (.45, "103070"), (1, "050E30")])
        self.lum = fond([(0, "2A5CB0"), (.28, "8AD0E8"), (.46, "FFF6DC"), (.66, "F6C878"), (1, "8A5A6A")])
        self.po = Poussieres(170, 18, (.75, .95, 1), 2.5, 0, H, (4, -12))

    def image(self, t):
        l = pas(self.t7 - .55, self.t7 + .55, t)
        o = doux((t - self.to) / (self.t1 + .30 - self.to)) ** .8
        img = cv2.addWeighted(self.fd, 1 - l, self.lum, l, 0)
        x, y = 540, 905
        halo(img, x, y, 420 + 300 * o, "FFFCEE", .25 * l + .9 * l * (.4 + o))
        if o > .02:
            for i in range(10):
                a = TAU * i / 10 + .25 * t
                D.faisceau(img, x, y, x + math.cos(a) * 1300, y + math.sin(a) * 1300, 8, 90, ("7FE4F4", "FFE0A0")[i % 2], .55 * o, t, i)
        cam = T.Cam3D((0, 0, mix(4.75, 4.6, self.u(t)) - 2.6 * o ** 2), (0, 0, 0), 1900, 540, 960, 0)
        k = 1900 / (cam.pos[2])
        d = sat((t - self.t0 + .15) / 1.75)
        vis = pas(.62, 1.0, d)
        haut = 2060 / 413.0
        larg = 620 / 413.0
        if vis > 0:
            base = img.copy() if vis < 1 else None
            self.p.rendre(img, cam, .80 * o, larg, haut, lum=mix(np.float32((.62, .72, 1.0)), np.float32((.60, .66, .86)), l) * (1 - .12 * l), lueur=tuple(np.float32((1.0, .74, .40)) * .75 * o * l))
            if base is not None:
                img = cv2.addWeighted(base, 1 - vis, img, vis, 0)
        if l > .02:
            rayons_dieu(img, x, y, (.62 + .35 * o) * l, (1, .90, .70), .70, .92, 50, .973)
        # tracé d'or progressif
        tr = 1 - pas(self.t7 - .4, self.t7 + .5, t)
        if tr > .01:
            q = Dessin(W // 2, H // 2)
            q.c.scale(.5, .5)
            O.tracer_segments(q, self.seg * (k / 413.0 * 1.0), d, 5.0, 540, 960, rayon=1050)
            m = q.alpha()
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 6)[..., None] * col("35C4E8"), 1.5 * tr, True)
            N.ajouter(img, m[..., None] * col("FFE6A8"), 1.0 * tr, True)
        # médaillon de la sourate
        a = pas(self.tc - .15, self.tc + .35, t)
        if a > 0:
            e = .92 * rebond(sat((t - self.tc + .15) / .6), 1.3) * (1 + 1.8 * o ** 2) * (k / 413.0) ** .3
            f = 1 - pas(.45, .85, o)
            on = pas(self.t7 - .1, self.t7 + .15, t)
            halo(img, x, y, 330 * e, "FFE6B0", .55 * f * (.4 + .6 * on))
            poser_libre(img, self.ros, x, y, e, .12 * (t - self.tc), a * f)
            if on > 0:
                Y.ecrire(img, "7", x, y + 62, "titre", 190, IVOIRE, on * f, 0, .7, 0, ech=e * (1 + .5 * (1 - sortie((t - self.t7 + .1) / .4))), note=False)
        eclat(img, .74, .45)
        self.po.poser(img, Camera(z=.3 * o), t, .7)
        return img

    def moments(self):
        return [self.t0 + .75, self.tc + .35, self.t7 + .7, self.t1 - .30]

    def sons(self):
        return [(self.t0, "trace", dict(d=1.7)), (self.tc, "medaillon", dict(k=3)), (self.t7 - .1, "lampes", dict(n=3, pas=.09)), (self.to, "porte", {})]


class CieuxTerre(Plan):
    """« Les cieux et la terre en 6 jours » : la terre se lève sous une voûte d'arcs sans nombre, six lampes s'allument ensemble."""
    debut = "coran7:dit+0.16"
    transition = ("traversee", .56, dict(cx=540, cy=905))
    etalon = "coran"
    voile_st = "040A24"

    def preparer(self):
        v = self.v
        self.tc, self.tt, self.t6 = v("coran7:cieux"), v("coran7:terre"), v("coran7:6")
        self.carton("coran7:dieu", self.t1 + .1, ["Les cieux et la terre", "en *6 jours*"], etiquette="LE CORAN", ref="Sourate 7, verset 54", taille=80, voile=.40, accent=TURQUOISE, c_voile="040A24")
        self.cj = Y.CompteurJours(6, mode="ensemble", accent=TURQUOISE)
        self.monde = MondeBleu()

    def image(self, t):
        u = self.u(t)
        lampes = pas(self.t6 - .05, self.t6 + .30, t)
        return self.monde.image(t, Camera(x=-20 + 40 * u, y=60 - 70 * u, z=.12 * u), (t - self.t0 + .12) / 1.5, sat((t - self.tt + 1.05) / 1.25), lampes, self.t6)

    def textes(self, img, t):
        self.cj.dessiner(img, t, [(k, self.t6) for k in range(1, 7)], 1, texte="6" if t >= self.t6 else "")

    def moments(self):
        return [self.t0 + .9, self.t6 + .35]

    def sons(self):
        return [(self.t0, "nuit", dict(d=6.0)), (self.t0 + .1, "arcs", dict(n=7, pas=.12)), (self.tt - .3, "terre", {}), (self.t6, "accord", {})]


class MondeBleu:
    """Voûte d'arcs sans nombre au-dessus d'une terre montagneuse, sous la nuit."""

    def __init__(self):
        self.fd = fond([(0, "030720"), (.40, "0A1C50"), (.64, "1C5A90"), (1, "061230")])
        self.et = Etoiles(900, 41, -900, 1400, taille=1.1)
        self.ciel = degrade([(0, "BFF4FA"), (.22, "5CC0DA"), (.55, "2A6EA8"), (1, "0C2250")], 40)
        # les cieux : la sourate 7 ne dit pas combien ; des arcs fins, trop serrés pour être comptés, qui se perdent dans la nuit
        R = self.R = 1190
        w, h = 2 * R + 40, R + 30
        self.voute = []
        for q in (0, 1):
            d = Dessin(w, h)
            for i in range(q, 34, 2):
                r = 212 + 28.5 * i
                d.c.set_source_rgba(1, 1, 1, min(1.0, 1.15 * math.exp(-i / 10.5)))
                d.c.new_sub_path()
                d.c.arc(w / 2, R + 10, r, math.pi, TAU)
                d.trait(4.0 if i % 5 == 0 else 1.7)
                if i % 5 == 2:
                    n = 9 + i
                    for k in range(n):
                        an = math.pi + math.pi * (k + .5) / n
                        O.etoile(d, w / 2 + r * math.cos(an), R + 10 + r * math.sin(an), 11, 8, .5, an).plein()
            self.voute.append(decoupe(d.alpha(), "FFF4CC", "E4B65A", ombre=(0, -3, 6, .30), relief=.14, grain=0))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.hypot(xx - w / 2, yy - R - 10)
        f = np.clip((r - 190) / 800, 0, 1)[..., None]
        onde = 1 + .10 * np.sin(r / 23)[..., None] * (1 - f)
        rgb = (col("A8F2F2") * (1 - f) + col("1B4F96") * f) * onde
        self.dome = vers8(np.clip(rgb, 0, 1), .80 * np.clip(1 - f[..., 0], 0, 1) ** 1.5 * np.clip((r - 150) / 60, 0, 1))
        P = lambda *q: (lambda d, y: [V.arbre(d, x, y[x], h, g, k) if k != "palmier" else V.palmier(d, x, y[x], h, g) for x, h, g, k in q])
        self.b = [bande(1700, 60, 900, 1052, 6, 130, 52, 2.6, "montagne", "6FC0D0", "2A6A92", x=580, bord=("E8FFFC", .7, 3)),
                  bande(1700, 60, 520, 1186, 3.6, 110, 57, 2.9, "montagne", "D8B06E", "5A4650", x=560, bord=("FFF0C0", .75, 3)),
                  bande(1700, 260, 560, 1370, 2.2, 34, 61, 2.0, "colline", "5E7A5C", "14303E", P((190, 200, 3, "cypres"), (250, 160, 5, "cypres"), (1310, 230, 7, "palmier"), (1420, 180, 9, "palmier"), (900, 150, 11, "olivier")),
                        (900, (10, 30), 5), x=560, bord=("FFE0A0", .55, 3)),
                  bande(1600, 330, 640, 1600, 1.15, 26, 66, 1.7, "colline", "1E3E4C", "0A1826", P((210, 300, 13, "olivier"), (1370, 330, 17, "cypres")), (900, (24, 90), 8), x=540, bord=("FFD890", .5, 3))]
        d = Dessin(150, 150)
        O.etoile(d, 75, 75, 34, 8, .62).plein()
        self.lampe = decoupe(d.alpha(), "FFFDF0", "FFD88A", ombre=None, relief=0, grain=0)
        self.po = Poussieres(130, 22, (.8, .96, 1), 2.4, 0, H, (5, -9))

    def image(self, t, cam, cieux, terre, lampes, tl, bas=0.0):
        img = self.fd.copy()
        self.et.poser(img, cam, t, 1.0)
        x, y, k0 = cam.point(540, 1190, 7)
        halo(img, x, y - 40, 420, "9CEBFF", .70)
        for k, tex in enumerate((self.dome, *self.voute)):                          # la voûte se déploie ; les deux trames d'arcs glissent l'une sur l'autre
            u = (cieux - .10 * k) / .80
            if u <= 0:
                continue
            X, Y_, z = cam.point(540, 1190, 6.4 - .8 * k)
            e = max(rebond(sat(u), 1.0), .001) * (1 + (0, .016, -.016)[k] * math.sin(t * 1.3))
            poser_libre(img, tex, X, Y_, z * e, (0, .014, -.014)[k] * math.sin(t * .8), min(u * 3, 1), ax=.5, ay=(self.R + 10) / tex.shape[0])
        halo(img, x, y - 30, 170, "E8FCFF", 1.15)
        N.eau(img, y, self.ciel, t * .9, x, reflet=.95, agitation=.55, lumiere=(.72, .96, 1.0), fond=(.02, .09, .22), echelle=1.1, largeur=150)
        rayons_dieu(img, x, y - 30, .42, (.70, .95, 1.0), .74, .9)
        for k in range(6):                                                                 # six lampes sur un arc, allumées ensemble
            a = math.pi + math.pi * (k + .5) / 6
            X, Y_, z = cam.point(540 + 452 * math.cos(a), 1130 + 470 * math.sin(a), 5)
            v = t - tl
            if lampes > 0:
                e = ressort(max(v, 0) / .55) if v < 1.2 else 1
                halo(img, X, Y_, 105 * e, "FFDC96", 1.15 * lampes)
                poser_libre(img, self.lampe, X, Y_, 1.0 * e, .5 * t + k, lampes)
            else:
                poser_libre(img, self.lampe, X, Y_, .42, k, .35, teinte=(.45, .6, .8))
        em = lambda d: (1 - rebond(sat((terre - d) / (1 - d)), 1.0))
        for i, (b, d) in enumerate(zip(self.b, (.0, .10, .22, .30))):
            b.poser(img, cam, dy=(420 + 120 * i) * em(d) + bas * (1 + .4 * i))
            if i < 2:
                brume(img, b.y + 60 + bas, b.y + 260 + bas, "9AE0EE", .34, t, .009, .05, 7 + i)
        eclat(img, .72, .45)
        self.po.poser(img, cam, t, .8)
        return img


class Trone(Plan):
    """Le Trône n'est pas représenté : la caméra s'élève à travers les cieux vers une lumière hors champ."""
    debut = "coran7:puis-0.06"
    transition = ("fondu", .30)
    etalon = "coran"
    voile_st = "0A2A5C"

    def preparer(self):
        self.tt = self.v("coran7:trone")
        self.carton("coran7:il", self.t1 + .1, ["Puis il s'établit", "sur le *Trône*"], etiquette="LE CORAN", ref="Sourate 7, verset 54 · Trône non représenté", taille=86, voile=.60, accent="FFE3A3", c_voile="0E4488", bande=True)
        self.fd = fond([(0, "FFFDF2"), (.12, "D8F6FC"), (.30, "7AD0EA"), (.58, "1E74B8"), (1, "071A50")])
        self.et = Etoiles(500, 43, -200, H + 500)
        r = np.random.default_rng(8)
        self.nu = []
        for k in range(11):
            y = 1750 - 260 * k + r.uniform(-50, 50)
            z = r.uniform(1.4, 4.0)
            q = sat(k / 10)
            self.nu.append(Calque(D.banc_nuages(r.uniform(700, 1100), r.uniform(110, 170), melange("3E94CC", "F4FCFF", q), melange("16508E", "8CCDE8", q), 50 + k, bord=("FFF6D8", .8, 4), ombre=(0, 10, 18, .22 + .1 * (1 - q))), r.uniform(100, 980), y, z))
        self.nu.sort(key=lambda c: -c.z)
        self.po = Poussieres(190, 24, (1, .96, .82), 2.6, 0, H, (0, 60))

    def image(self, t):
        u = doux((t - self.t0 + .15) / (self.t1 - self.t0 + .3))
        m = 900 * u
        img = np.empty((H, W, 3), np.float32)
        yy = np.clip(np.arange(H) - m * .55, 0, H - 1).astype(int)
        img[:] = self.fd[yy]
        cam = Camera(y=-1500 * u, z=.1 * u)
        self.et.poser(img, Camera(y=-3000 * u), t, .8 * (1 - .5 * u))
        f = .55 + .85 * u
        halo(img, 540, -60, 820, "E8FAFF", .85 * f)
        for i in range(7):
            a = math.pi / 2 + (i - 3) * .20 + .03 * math.sin(t + i)
            D.faisceau(img, 540, -160, 540 + math.cos(a) * 2300, -160 + math.sin(a) * 2300, 20, 150, "DDF8FF", .26 * f, t, i)
        for c in self.nu:
            c.poser(img, cam, dx=14 * math.sin(t * .6 + c.y))
        halo(img, 540, -40, 480, "FFFBEA", 1.25 * f)
        rayons_dieu(img, 540, 40, .55 * f, (1, .95, .80), .78, .95)
        eclat(img, .80, .42)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.t0 + .5, self.t1 - .3]

    def sons(self):
        return [(self.t0, "elevation", dict(d=self.t1 - self.t0))]


class AstresSoumis(Plan):
    """Un astrolabe : la lune sur un anneau, le soleil sur un autre, les étoiles sur un troisième ; au mot « soumis », tout prend la même allure."""
    debut = "coran7:le#3-0.12"
    transition = ("lumiere", .50, dict(cx=540, cy=200, c=(1, .95, .82)))
    etalon = "coran"
    voile_st = "040A24"
    RL, RS, RE = 250, 440, 600                                                # anneaux de la lune, du soleil, des étoiles

    def preparer(self):
        v = self.v
        self.ts, self.tl, self.te, self.tm, self.tc = v("coran7:soleil"), v("coran7:lune"), v("coran7:etoiles"), v("coran7:soumis"), v("coran7:commandement")
        self.carton("coran7:soleil-0.10", v("coran7:soumis-0.12"), ["Le soleil, la lune", "et les *étoiles*"], etiquette="LE CORAN", ref="Sourate 7, verset 54", taille=86, voile=.40, accent=TURQUOISE, c_voile="040A24")
        self.carton("coran7:soumis-0.05", self.t1 + .1, ["*Soumis* à son", "commandement"], etiquette="LE CORAN", ref="Sourate 7, verset 54", taille=88, voile=.56, accent=TURQUOISE, c_voile="040A24")
        self.fd = fond([(0, "040820"), (.5, "10265E"), (1, "050A24")])
        self.et = Etoiles(900, 47, -100, H + 100)
        self.an = []
        for R, n, e, st in ((self.RL, 60, 7, 0), (self.RS, 72, 6, 0), (self.RE, 96, 8, 24), (950, 132, 6, 0)):
            w = 2 * R + 90
            c = w / 2
            d = Dessin(w, w)
            d.rond(c, c, R).trait(e)
            d.rond(c, c, R - 34).trait(e * .45)
            for i in range(n):
                a = TAU * i / n
                q = 26 if i % 6 == 0 else 13
                d.c.move_to(c + (R - 4) * math.cos(a), c + (R - 4) * math.sin(a))
                d.c.line_to(c + (R - 4 - q) * math.cos(a), c + (R - 4 - q) * math.sin(a))
            d.trait(2.6)
            for i in range(st):
                a = TAU * (i + .5) / st
                O.etoile(d, c + (R - 17) * math.cos(a), c + (R - 17) * math.sin(a), 13, 8, .5, a).plein()
            self.an.append((decoupe(d.alpha(), "FFE6A8", "C98A2E", ombre=(0, 6, 10, .55), relief=.22, bord=("FFFBE6", .4, 2)), R))
        # araignée de l'astrolabe : huit bras fins entre le moyeu et l'anneau de la lune (surtout pas un disque sombre au centre : il ferait un œil)
        r0, w = self.RL - 32, 2 * self.RL + 60
        c = w / 2
        d = Dessin(w, w)
        for i in range(8):
            a = TAU * i / 8
            P = lambda r, b: (c + r * math.cos(a + b), c + r * math.sin(a + b))
            d.courbe([P(46, .16), P(110, .050), P(150, .085), P(r0, .012), P(r0, -.012), P(150, -.085), P(110, -.050), P(46, -.16)], True).plein()
            O.volute(d, *P(168, .27), 21, a + 1.2, 1, 1.2, 4.2)
            O.volute(d, *P(168, -.27), 21, a - 1.2, -1, 1.2, 4.2)
        O.etoile(d, c, c, 62, 8, .62, math.pi / 8).plein()
        self.bras = decoupe(d.alpha(), "FFE2A0", "B97C28", ombre=(0, 6, 10, .55), relief=.24, bord=("FFFBE6", .4, 2))
        d = Dessin(w, w)
        O.etoile(d, c, c, 30, 8, .60).plein()
        self.moyeu = decoupe(d.alpha(), "2B62A8", "123464", ombre=None, relief=.3, bord=("FFF0C0", .7, 2))
        self.so, self.lu = D.soleil(96), D.lune(74)
        d = Dessin(60, 60)
        O.etoile(d, 30, 30, 26, 8, .48).plein()
        self.st = decoupe(d.alpha(), "FFFDF0", "FFE09A", ombre=None, relief=0, grain=0)
        self.po = Poussieres(120, 27, (.8, .95, 1), 2.3, 0, H, (3, -6))
        # vitesses (rad/s) avant puis après « soumis » : lune, soleil, étoiles, couronne ; l'angle est l'intégrale, sans à-coup
        self.gt = np.linspace(self.t0 - 1, self.t1 + 1, 400)
        k = np.array([pas(self.tm - .1, self.tc + .1, x) for x in self.gt])[:, None]
        om = np.float32((.30, .42, -.46, .60)) * (1 - k) + .36 * k
        self.ga = np.cumsum(om, 0) * (self.gt[1] - self.gt[0])
        self.ga -= self.ga[np.searchsorted(self.gt, self.t0)]

    def image(self, t):
        img = self.fd.copy()
        v = t - self.t0
        cam2 = Camera(z=.04 * v, rot=.03 * v)
        self.et.poser(img, cam2, t, .9)
        x, y = 540, 1010
        ang = [np.interp(t, self.gt, self.ga[:, i]) for i in range(4)]
        incl = mix(.80, .93, doux(v / 3.0))                                       # plan incliné, vu en perspective simple
        e = mix(1.22, 1.0, doux(v / 2.0))
        halo(img, x, y, 640, "2E8CC0", .50)
        pul = math.exp(-max(t - self.tc, 0) * 3.0) * pas(self.tc - .12, self.tc + .03, t)

        def disque(tex, a, s, op=1.0, teinte=(1, 1, 1)):
            h, w = tex.shape[:2]
            c, n = math.cos(a) * s, math.sin(a) * s
            M = [[c, -n, x - (c * w / 2 - n * h / 2)], [n * incl, c * incl, y - (n * incl * w / 2 + c * incl * h / 2)]]
            N.poser(img, tex, M, op, teinte)
        g = 1 + .6 * pul
        for (tex, R), a, op in zip(self.an[::-1], ang[::-1], (.8, 1, .95, 1)):
            disque(tex, a, e, op, (g, g, g))
        disque(self.bras, ang[0], e, 1, (g, g, g))
        disque(self.moyeu, ang[1], e, 1, (g, g, g))
        # étoiles sur le grand anneau ; la lune et le soleil, chacun sur le sien et toujours de part et d'autre du moyeu
        ob = []
        for i in range(24):
            a = ang[2] + TAU * (i + .5) / 24
            ob.append((math.sin(a), self.RE - 17, a, "e", i))
        aS, aL = .72 + ang[1], -2.18 + ang[0]
        ob += [(math.sin(aS), self.RS - 17, aS, "s", 0), (math.sin(aL), self.RL - 17, aL, "l", 0)]
        for z, R, a, k, i in sorted(ob):
            X, Y_ = x + R * e * math.cos(a), y + R * e * incl * math.sin(a)
            p = 1 + .10 * z
            if k == "e":
                on = pas(self.te - .25 + .018 * i, self.te + .05 + .018 * i, t)
                halo(img, X, Y_, 46 * p, "FFE6A8", .75 * on + .6 * pul)
                poser_libre(img, self.st, X, Y_, p * (.55 + .55 * on), a, .35 + .65 * on)
            elif k == "s":
                on = pas(self.ts - .15, self.ts + .2, t)
                halo(img, X, Y_, 330 * p, "FFC05A", (.25 + .75 * on) * (1 + .5 * pul))
                poser_libre(img, self.so, X, Y_, p * (.80 + .18 * rebond(on)), .3 * t, 1, teinte=tuple(np.float32((1, 1, 1)) * mix(.55, 1.06, on)))
            else:
                on = pas(self.tl - .15, self.tl + .2, t)
                halo(img, X, Y_, 250 * p, "B8D4FF", (.12 + .62 * on) * (1 + .5 * pul))
                poser_libre(img, self.lu, X, Y_, p * (.95 + .30 * rebond(on)), -.2, 1, teinte=tuple(np.float32((1, 1, 1)) * mix(.45, 1.05, on)))
        if pul > .02:
            d = Dessin(W // 4, H // 4)
            for i in range(16):
                a = ang[0] + TAU * i / 16
                d.ligne([(x / 4 + 30 * math.cos(a), y / 4 + 30 * incl * math.sin(a)), (x / 4 + 330 * math.cos(a), y / 4 + 330 * incl * math.sin(a))]).trait(1.6)
            N.ajouter(img, cv2.GaussianBlur(d.alpha(), (0, 0), 1.6)[..., None] * col("FFE8B0"), 1.4 * pul, True)
        eclat(img, .72, .48)
        self.po.poser(img, cam2, t, .7)
        return img

    def moments(self):
        return [self.ts + .3, self.te + .35, self.tc + .15]

    def sons(self):
        return [(self.t0, "mecanique", dict(d=self.t1 - self.t0)), (self.ts, "medaillon", dict(k=1)), (self.tl, "medaillon", dict(k=5)), (self.te, "etoiles", dict(d=1.0)), (self.tc, "accord", {})]


class Portails(Plan):
    """« Aucune lassitude » : la caméra traverse des portes en étoile, toujours à la même vitesse."""
    debut = "coran50:debut-0.14"
    transition = ("etoile", .60, dict(cy=1010))
    etalon = "coran"
    voile_st = "040A24"
    DZ, VIT = .30, .56                                                        # une porte toutes les 0,54 s ; vitesse constante

    @staticmethod
    def coin(w):
        """Réseau d'étoiles des bords du panneau : masque coupé net sur un cercle, que deux filets referment."""
        s = O.etoiles8(150, 7, 7)
        m = s.mean(1)
        d, c = Dessin(w, w), Dessin(w, w)
        O.tracer_segments(d, s[(np.hypot(m[:, 0], m[:, 1]) > 560) & (np.abs(m).max(1) < w / 2 - 20)], 1, 3.2, w / 2, w / 2)
        c.rond(w / 2, w / 2, 676).plein()
        a = d.alpha() * (1 - c.alpha())
        c = Dessin(w, w)
        c.rond(w / 2, w / 2, 676).trait(5)
        c.rond(w / 2, w / 2, 664).trait(2.2)
        return np.maximum(a, c.alpha())

    def preparer(self):
        v = self.v
        self.t6, self.tl = v("coran50:6"), v("coran50:lassitude")
        self.carton("coran50:sourate-0.05", v("coran50:precise-0.15"), ["Sourate *50*,", "verset 38"], etiquette="LE CORAN", taille=100, voile=.42, accent=TURQUOISE, c_voile="040A24")
        self.carton("coran50:aucune-0.05", self.t1 + .1, ["*Aucune*", "lassitude"], etiquette="LE CORAN", ref="Sourate 50, verset 38", taille=108, voile=.42, accent=TURQUOISE, c_voile="040A24")
        self.cj = Y.CompteurJours(6, mode="ensemble", accent=TURQUOISE)
        w = 1980                                                                 # demi-côté plus grand que la diagonale visible : aucun coin à l'écran
        self.tex = []
        coin = self.coin(w)
        for c0, c1, c2 in (("2C66B4", "123A78", "35C4C8"), ("1E8A9C", "0C4660", "F2B84B"), ("3E4FA8", "1A2266", "A9F1EC")):
            d = Dessin(w, w)
            d.c.rectangle(3, 3, w - 6, w - 6)
            d.plein()
            m = d.alpha()
            t = Dessin(w, w)
            O.etoile(t, w / 2, w / 2, 292, 8, .765, math.pi / 8).plein()
            for k in range(16):
                a = TAU * (k + .5) / 16
                O.etoile(t, w / 2 + 452 * math.cos(a), w / 2 + 452 * math.sin(a), 40, 8, .55, a).plein()
            m = np.clip(m - t.alpha(), 0, 1)
            f = decoupe(m, c0, c1, lum=[(w / 2, w / 2, 430, c2, .60)], bord=("FFF3D0", .5, 3), ombre=(0, 12, 26, .7), relief=.16, y0=0, y1=w)
            g = Dessin(w, w)
            for r, e in ((303, 8), (330, 3), (540, 5), (560, 2.4)):
                O.etoile(g, w / 2, w / 2, r, 8, .765, math.pi / 8).trait(e) if r < 400 else g.rond(w / 2, w / 2, r).trait(e)
            for k in range(32):
                a = TAU * k / 32
                g.rond(w / 2 + 384 * math.cos(a), w / 2 + 384 * math.sin(a), 5).plein()
            O.petales(g, w / 2, w / 2, 568, 626, 40, .6).trait(2.4)
            self.tex.append(O._sur(f, decoupe(np.maximum(g.alpha(), coin), "FFE9B0", "D09A3A", ombre=(0, 4, 6, .5), relief=.22)))
        self.petit = [cv2.resize(x, (660, 660), interpolation=cv2.INTER_AREA) for x in self.tex]
        self.fd = fond([(0, "0A2A60"), (.5, "BFF2FF"), (1, "0A2A60")])
        r = np.random.default_rng(12)
        n = self.n = 900
        self.a, self.r, self.z, self.s = r.uniform(0, TAU, n), r.uniform(.10, 1.15, n), r.uniform(0, 8, n), r.uniform(.5, 1.6, n)
        self.c = np.where(r.uniform(0, 1, n)[:, None] < .5, col("FFE2A0")[None], col("9CF2F0")[None])

    def image(self, t):
        img = np.empty((H, W, 3), np.float32)
        img[:] = col("D4F8FF") * .92
        x, y = 540 + 16 * math.sin(t * .9), 1010 + 14 * math.cos(t * .7)
        d = (t - self.t0) * self.VIT
        n0 = int(math.floor(d / self.DZ))
        n = 12
        P = []
        for i in range(n0, n0 + n):
            z = i * self.DZ - d + .12
            if z > .075:
                P.append((z, i))
        halo(img, x, y, 260, "FFFFFF", .6)
        for z, i in sorted(P, reverse=True):
            s = .72 / z
            fog = math.exp(-z * .42)
            tex, k = (self.tex, s) if s > .34 else (self.petit, s * 3)
            f = pas(.075, .15, z)
            te = np.float32((1, 1, 1)) * mix(.55, 1.10, fog)
            poser_libre(img, tex[i % 3], x, y, k * .78, i * .39 + .10 * t * (1 if i % 2 else -1), f, teinte=tuple(te))
            if z > .5:
                N.voile(img, np.full((4, 4), 1.0, np.float32), col("6CCBE6"), .07 * pas(.5, 1.6, z))
        # particules qui filent
        zz = (self.z - d * 2.4) % 8 + .12
        X = x + np.cos(self.a) * self.r * 420 / zz
        Y_ = y + np.sin(self.a) * self.r * 420 / zz
        a = np.clip(zz / .5, 0, 1) * np.clip((8 - zz) / 3, 0, 1)
        N.semer(img, np.column_stack([X, Y_, np.clip(self.s * 2.0 / zz, .6, 7), self.c, a * .75]), 0)
        halo(img, x, y, 130, "FFFFFF", .55)
        rayons_dieu(img, x, y, .55, (.80, .96, 1.0), .72, .95, 46, .972)
        eclat(img, .80, .40)
        return img

    def textes(self, img, t):
        self.cj.dessiner(img, t, [(k, self.t6) for k in range(1, 7)], pas(self.t0 + .3, self.t0 + .7, t), texte="6" if t >= self.t6 else "")

    def moments(self):
        return [self.t0 + 1.2, self.t6 + .3, self.tl + .5, self.t1 - .5]

    def sons(self):
        q = []
        k = 1
        while self.t0 + k * self.DZ / self.VIT < self.t1:
            q.append((self.t0 + (k * self.DZ + .02) / self.VIT, "passage", dict(k=k)))
            k += 1
        return q + [(self.t6, "accord_doux", {})]


class Etapes(Plan):
    """Sourate 41 : le ciel n'est que fumée ; dessous, la terre, puis ses ressources ; ensuite sept cieux s'ouvrent dans cette fumée, et leurs lampes s'allument (ordre des versets 9 à 12)."""
    debut = "coran50:la#2-0.14"
    transition = ("fondu", .55)
    etalon = "coran"
    voile_st = "040A24"

    def preparer(self):
        v = self.v
        self.te, self.tt, self.tr, self.t7 = v("coran50:etapes"), v("coran50:terre"), v("coran50:ressources"), v("coran50:7")
        self.carton("coran50:sourate#2-0.05", v("coran50:decrit-0.05"), ["Sourate *41*,", "versets 9 à 12"], etiquette="LE CORAN", taille=96, voile=.40, accent=TURQUOISE, c_voile="040A24")
        self.carton("coran50:des-0.05", v("coran50:puis-0.02"), ["La terre, puis", "ses *ressources*"], etiquette="LE CORAN", ref="Sourate 41, versets 9-10", taille=88, voile=.40, accent=TURQUOISE, c_voile="040A24")
        self.carton("coran50:7-0.12", self.t1 + .1, ["*7* cieux"], etiquette="LE CORAN", ref="Sourate 41, verset 12", taille=120, voile=.40, accent=TURQUOISE, c_voile="040A24")
        self.fd = fond([(0, "040A28"), (.40, "123A74"), (.62, "3E93B4"), (1, "0A1C40")])
        self.et = Etoiles(900, 61, -300, 1300, taille=1.1)
        self.ros = O.rosace(300)
        N.graine(7)
        pal = [("E9FFFB", "8FE3EC"), ("B4F2F2", "5CC4DC"), ("84DCEA", "3EA2CC"), ("5CBCDC", "2C80B8"), ("4498CC", "2062A0"), ("3076B4", "174A84"), ("225A98", "0F3468")]
        self.ciel7 = []
        for k in range(7):
            R = 250 + 113 * k
            w = int(2 * R + 80)
            d = Dessin(w, R + 60)
            d.c.new_sub_path()
            d.c.arc(w / 2, R + 40, R, math.pi, TAU)
            d.c.arc_negative(w / 2, R + 40, R - 97, TAU, math.pi)
            d.c.close_path()
            d.c.fill()
            m = d.alpha()
            tr = Dessin(w, R + 60)
            n = 11 + 3 * k
            for i in range(n):
                a = math.pi + math.pi * (i + .5) / n
                (O.etoile(tr, w / 2 + (R - 52) * math.cos(a), R + 40 + (R - 52) * math.sin(a), 13 if k else 19, 8, .5, a) if i % 2 == 0 or k == 0 else
                 tr.rond(w / 2 + (R - 52) * math.cos(a), R + 40 + (R - 52) * math.sin(a), 5)).plein()
            f = decoupe(np.clip(m - tr.alpha(), 0, 1) * .93, pal[k][0], pal[k][1], bord=("FFF6D8", .8, 3), ombre=(0, -8, 16, .42), relief=.14)
            g = Dessin(w, R + 60)
            for q, e in ((R - 9, 3.6), (R - 88, 2.2)):
                g.c.new_sub_path()
                g.c.arc(w / 2, R + 40, q, math.pi, TAU)
                g.trait(e)
            self.ciel7.append((O._sur(f, decoupe(g.alpha(), "FFE8B0", "D9A040", ombre=None, relief=.2)), R))
        self.b = [bande(1700, 60, 900, 1120, 7, 120, 71, 2.7, "montagne", "8CC8CE", "3E7E98", x=590, bord=("F0FFFC", .7, 3)),
                  bande(1700, 60, 460, 1220, 4.2, 96, 77, 2.9, "montagne", "D9B272", "6A4E4C", x=560, bord=("FFF2C8", .75, 3)),
                  bande(1700, 60, 520, 1376, 2.4, 26, 79, 1.9, "colline", "9A8A52", "3A4438", None, (700, (8, 24), 6), x=560, bord=("FFF0C0", .6, 3)),
                  bande(1600, 60, 640, 1560, 1.35, 22, 83, 1.7, "colline", "4E5E3C", "14241E", None, (900, (18, 64), 9), x=540, bord=("FFE8A8", .55, 3))]
        self.pl = []                                                       # plantes : (texture, x, y au sol, z, délai)
        r = np.random.default_rng(5)

        def plante(fn, w, h, c0, c1, bord=("FFF0B8", .6, 2.5)):
            d = Dessin(w, h + 40)
            fn(d, w / 2, h + 22)
            return decoupe(d.alpha(), c0, c1, bord=bord, ombre=(0, 4, 8, .35))
        for i, (x, z, h) in enumerate(((190, 2.4, 330), (905, 2.4, 380), (1010, 2.5, 290))):
            self.pl.append((plante(lambda d, a, b: V.palmier(d, a, b, h, 3 + i), int(h * 1.1), h, "5E9A5A", "24483A"), x, 1418, z, .05 + .09 * i, h))
        for i, (x, z, h, g) in enumerate(((430, 2.45, 230, "olivier"), (690, 2.5, 270, "chene"))):
            self.pl.append((plante(lambda d, a, b: V.arbre(d, a, b, h, 12 + i, g), int(h * 1.3), h, "86A85A", "35543A"), x, 1412, z, .16 + .09 * i, h))
        for i in range(17):
            x = 40 + 62 * i + r.uniform(-16, 16)
            h = int(r.uniform(190, 270))
            self.pl.append((plante(lambda d, a, b: V.ble(d, a, b, h, r.uniform(-.14, .14), i), 190, h, "F6CE6A", "A8742A", ("FFF8D8", .6, 2)), x, 1620 + 95 * ((i * 7) % 11) / 10, 1.35, .22 + .022 * i, h))
        self.pl.sort(key=lambda q: -q[3])
        d = Dessin(150, 150)
        O.etoile(d, 75, 75, 30, 8, .60).plein()
        self.lampe = decoupe(d.alpha(), "FFFDF0", "FFD88A", ombre=None, relief=0, grain=0)
        self.po = Poussieres(150, 33, (.9, .97, 1), 2.4, 0, H, (5, -10))

    def fumee(self, img, t, op, c0, c1):
        """Volutes de fumée (bruit replié sur lui-même, en rotation lente)."""
        if op <= .01:
            return
        w, h = W // 4, H // 4
        a = N.bruit(w, h, .3 + t * .05, 1.2 - t * .22, .0088, .0070, t * .14, 5, .55, 0, 1.9)
        b = N.bruit(w, h, 5.3 - t * .04, 3.2 - t * .30, .0150, .0120, t * .20 + 3, 4, .5, 0, 1.4)
        m = np.clip(.5 + a * 1.15 + b * .45, 0, 1)
        m = m * m * (3 - 2 * m)
        gx, gy = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
        v = np.clip(1.25 - np.hypot(gx * .8, gy + .05) * .75, 0, 1)
        N.voile(img, (m * v).astype(np.float32), col(c0), op)
        N.ajouter(img, ((np.clip(a * 1.4 + .15, 0, 1) ** 2) * v)[..., None] * col(c1), .55 * op, True)

    def image(self, t):
        img = self.fd.copy()
        v = t - self.t0
        s7 = pas(self.t7 - .35, self.t1, t)
        haut = doux((t - self.t7 + .40) / 1.15)                                      # la caméra se redresse vers les cieux
        dy = 330 * haut
        cam = Camera(x=-24 + 8 * v, y=-10 * v * .5, z=.10 * pas(self.te - .5, self.tr, t))
        self.et.poser(img, cam, t, s7)                                              # aucune étoile avant les sept cieux (41:12)
        terre = lambda d: 1 - rebond(sat((t - self.tt + .95 - d) / .85), .9)
        # 41:11 : le ciel est encore fumée après la terre et ses ressources ; elle ne se dissipe qu'avec les sept cieux
        fum = (1 - .05 * pas(self.te - .2, self.tt + .1, t)) * (1 - pas(self.t7 - .28, self.t7 + .62, t))
        x, y, _ = cam.point(540, 1236 + dy, 9)
        halo(img, x, y - 60, 520, "8FE6F4", .45 + .35 * s7)
        for k in range(6, -1, -1):                                                 # 7 cieux
            u = (t - self.t7 + .20 - .095 * k) / .50
            if u <= 0:
                continue
            tex, R = self.ciel7[k]
            e = max(rebond(sat(u), 1.25), .001)
            poser_libre(img, tex, x, y, e, 0, min(u * 5, 1), ax=.5, ay=(R + 40) / tex.shape[0])
            if u < 1.4:
                halo(img, x, y - R * e, 120, "FFF4CC", .55 * (1 - sat(u / 1.4)))
        if t > self.t7 - .1:
            for i in range(9):                                                     # lampes du ciel le plus proche
                a = math.pi + math.pi * (i + .5) / 9
                on = pas(self.t7 + .10 + .03 * i, self.t7 + .35 + .03 * i, t)
                halo(img, x + 198 * math.cos(a), y + 198 * math.sin(a), 46, "FFE2A0", .9 * on)
        self.fumee(img, t, fum, "2E5E92", "9ADCEC")
        for i, b in enumerate(self.b):
            em = terre(.0 + .10 * i)
            if em < .995:
                b.poser(img, cam, dy=(330 + 120 * i) * em + dy * (1 + .32 * i))
                if i == 1:
                    brume(img, 1230 + dy, 1430 + dy, "CFF4F4", .40, t, .009, .05, 6)
            for tex, px, py, z, dl, h in self.pl:                               # les plantes poussent, chacune sur son plan
                if abs(z - self.b[i].z) < .12:
                    u = (t - self.tr + .30 - dl) / .60
                    if u > 0:
                        X, Y_, k = cam.point(px, py + dy * (1 + .32 * i), z)
                        e = rebond(sat(u), 1.5)
                        poser_libre(img, tex, X, Y_, k * max(e, .01), .035 * math.sin(t * 1.5 + px), 1, ay=(h + 22) / tex.shape[0])
        # médaillon de la sourate, qui se dissout dans la fumée
        a = pas(self.t0 + .15, self.t0 + .6, t) * (1 - pas(self.te - .55, self.te + .10, t))
        if a > .01:
            mx, my = 540, 905
            e = .92 * rebond(sat((t - self.t0 - .1) / .7), 1.2) * (1 + .7 * pas(self.te - .55, self.te + .1, t))
            halo(img, mx, my, 340 * e, "FFE6B0", .50 * a)
            poser_libre(img, self.ros, mx, my, e, -.14 * v, a)
            Y.ecrire(img, "41", mx, my + 56, "titre", 160, IVOIRE, a, 0, .7, 0, ech=e, note=False)
        rayons_dieu(img, x, y - 80, .35 + .25 * s7, (.80, .97, 1), .78, .9)
        eclat(img, .76, .42)
        self.po.poser(img, cam, t, .8 * pas(self.t7 + .1, self.t1, t))                # aucun point brillant dans la fumée : il se lirait comme une étoile
        return img

    def moments(self):
        return [self.t0 + 1.3, self.te + .55, self.tr + .30, self.t7 + .15, self.t1 - .15]

    def sons(self):
        return [(self.t0 + .1, "medaillon", dict(k=6)), (self.t0, "fumee", dict(d=self.te - self.t0 + .8)), (self.tt - .9, "terre", {}), (self.tr - .2, "pousse", {}), (self.t7 - .2, "arcs", dict(n=7, pas=.095))]


# ================================================================ FACE À FACE
class DeuxMondes:
    """Même paysage, deux lumières : or à gauche (Bible), nuit turquoise à droite (Coran)."""

    def __init__(self):
        self.f = [fond([(0, "6A2A20"), (.28, "C05A2E"), (.46, "F09A4A"), (.58, "FFD890"), (1, "E8A050")]), fond([(0, "040A2A"), (.28, "0E2E6A"), (.46, "1E6C9C"), (.58, "8ADCE8"), (1, "1C5A84")])]
        pl = lambda d, y: (V.arbre(d, 395, y[395], 430, 12, "olivier"), V.arbre(d, 1205, y[1205], 430, 12, "olivier"), V.arbre(d, 240, y[240], 260, 5, "cypres"), V.arbre(d, 1360, y[1360], 260, 5, "cypres"))
        neutre = [("F4F4F4", "C4C4C4"), ("D0D0D0", "8E8E8E"), ("9A9A9A", "4E4E4E"), ("5E5E5E", "222222")]
        T0_ = [(1.0, .80, .54), (.92, .60, .38), (.78, .44, .28), (.62, .34, .24)], [(.52, .84, .92), (.30, .66, .80), (.18, .48, .66), (.14, .34, .54)]
        self.t = T0_
        B = []
        for i, (args, k) in enumerate((((1700, 60, 420, 1052, 9, 90, 91, 2.6, "montagne"), dict(x=540)), ((1700, 60, 460, 1160, 5, 60, 95, 2.4, "montagne"), dict(x=540)),
                                       ((1600, 520, 560, 1290, 2.6, 22, 97, 1.8, "colline"), dict(plantes=pl, herbe=(700, (8, 26), 5), x=540)),
                                       ((1500, 330, 640, 1560, 1.2, 24, 99, 1.7, "colline"), dict(plantes=lambda d, y: (V.fougere(d, 170, y[170] + 20, 280, .1, 3), V.fougere(d, 1330, y[1330] + 20, 280, -.1, 3)), herbe=(900, (24, 96), 8), x=540)))):
            B.append(bande(*args, neutre[i][0], neutre[i][1], bord=("FFFFFF", .55, 3), **k))
        self.b = B

    def image(self, cote, t, cam, reflet=1.0):
        img = self.f[cote].copy()
        c = ("FFDC90", "A8F4F4")[cote]
        halo(img, 540, 1000, 480, c, .42 * reflet)
        halo(img, 540, 1010, 150, ("FFFBE4", "F0FFFF")[cote], .55 * reflet)
        for i, b in enumerate(self.b):
            b.poser(img, cam, teinte=self.t[cote][i])
            if i < 2:
                brume(img, b.y + 40, b.y + 220, c, .42, t, .009, .05, 3 + i)
        return img


class PointCommun(Plan):
    """Écran partagé : le même horizon, deux lumières, six lampes allumées des deux côtés au même instant."""
    debut = "compare:debut-0.16"
    transition = ("lumiere", .46, dict(cy=1000, c=(1, .97, .88)))
    etalon = "neutre"

    def preparer(self):
        v = self.v
        self.tp, self.tc, self.t6 = v("compare:point"), v("compare:createur"), v("compare:6")
        self.carton("compare:compare-0.10", v("compare:point-0.10"), ["On *compare*"], etiquette="FACE À FACE", taille=110, voile=.42)
        self.carton("compare:point", self.t1 + .1, ["Un Dieu créateur,", "*6 jours*"], etiquette="POINT COMMUN", ref="Genèse 1 · Sourates 7 et 50", taille=86, voile=.34, accent="9BE8A8")
        self.m = DeuxMondes()
        d = Dessin(150, 150)
        O.etoile(d, 75, 75, 36, 8, .62).plein()
        self.lampe = decoupe(d.alpha(), "FFFFFF", "F4F4F4", ombre=None, relief=0, grain=0)
        self.po = [Poussieres(90, 51, (1, .85, .5), 2.6, 0, H, (-14, -8)), Poussieres(90, 52, (.55, .95, 1), 2.6, 0, H, (14, -8))]

    def image(self, t):
        v = t - self.t0
        u = self.u(t)
        ouv = sortie((t - self.t0 + .1) / .8)
        cam = Camera(z=.14 * u, y=10 - 20 * u)
        A, B = self.m.image(0, t, cam), self.m.image(1, t, cam)
        img = A
        img[:, 540:] = B[:, 540:]
        # même ombre derrière les lampes des deux côtés, pour qu'elles brillent autant à gauche qu'à droite
        yy = (np.arange(240, dtype=np.float32)[:, None] + .5) * 8
        o_ = np.exp(-((yy - 812) / 105) ** 2) * np.ones((1, 135), np.float32)
        g_ = (np.arange(135) < 67).astype(np.float32)[None, :]
        N.voile(img, o_ * g_, col("6E2408"), .62)
        N.voile(img, o_ * (1 - g_), col("04204C"), .50)
        # six lampes de chaque côté, reliées deux à deux
        P = []
        for k in range(6):
            a = math.pi * (k + .75) / 7.0
            P.append((62 + 78 * k, 905 - 185 * math.sin(math.pi * (k + 1.4) / 8.2)))
        d = Dessin(W // 2, H // 2)
        for k, (x, y) in enumerate(P):
            tk = self.t6 - .06 + .05 * k
            u_ = pas(tk + .05, tk + .55, t)
            if u_ > 0:
                X2 = 1080 - x
                hh = 40 + (540 - x) * .42
                q = [((1 - s_) * x + s_ * X2, y - hh * 4 * s_ * (1 - s_) * .25) for s_ in np.linspace(0, u_, 30)]
                d.c.set_source_rgba(1, 1, 1, .75)
                d.ligne([(a_ / 2, b_ / 2) for a_, b_ in q]).trait(1.3)
        m = d.alpha()
        if m.max() > 0:
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 4)[..., None] * col("FFE8B0"), 1.0, True)
            N.ajouter(img, m[..., None] * col("FFFBEA"), .85, True)
        for c in (0, 1):
            for k, (x0, y0) in enumerate(P):
                x = x0 if c == 0 else 1080 - x0
                y = y0 + 5 * math.sin(t * 2 + k)
                tk = self.t6 - .06 + .05 * k
                on = pas(tk - .05, tk + .15, t)
                e = .46 + .40 * (ressort((t - tk) / .5) if t > tk else 0)
                q = ("FFAE3A", "18C8DC")[c]
                D_ = .40 * (1 - on)
                N.semer(img, np.array([[x, y, 30 * e + 4, *(col(("5A2A14", "0C2C54")[c])), .55]]), 2)
                halo(img, x, y, 84 * e, q, .85 * on)
                poser_libre(img, self.lampe, x, y, e, .4 * t + k, .45 + .55 * on, teinte=tuple(melange(("C89A70", "7AA8C4")[c], ("FFF6DA", "EEFFFE")[c], on)))
        # frontière de lumière
        l = 1 + .12 * math.sin(t * 6)
        com = pas(self.tc - .1, self.tc + .4, t)
        haut = img[:820].copy()
        D.faisceau(img, 540, -60, 540, H + 60, 5 + 26 * com, 5 + 26 * com, "FFF6DC", (.75 + .35 * com) * l * ouv, t, 2)
        img[:, 538:542] = np.minimum(img[:, 538:542] + .5 * ouv, 1.4)
        q = np.clip((np.arange(820, dtype=np.float32) - 694) / 115, 0, 1)[:, None, None]      # elle naît sous le titre et la référence, qui restent lisibles
        img[:820] = haut * (1 - q) + img[:820] * q
        halo(img, 540, 1000, 80 + 90 * com, "FFFDF0", .45 + .35 * com)
        rayons_dieu(img, 540, 1000, .26 + .16 * com, (1, .95, .84), .88, .92)
        eclat(img, .80, .42)
        self.po[0].poser(img, cam, t, .8)
        self.po[1].poser(img, cam, t, .8)
        return img

    def moments(self):
        return [self.t0 + .55, self.tc + .3, self.t6 + .4]

    def sons(self):
        return [(self.t0 + .02, "impact_doux", {}), (self.tc, "accord_doux", {}), (self.t6 - .06, "lampes", dict(n=6, pas=.035))]


class SuiteDesJours(Plan):
    """Genèse : un couloir de pierre et sept tableaux, éclairés l'un après l'autre ; le septième a un cadre d'or."""
    debut = "compare:la-0.10"
    transition = ("glisse", .46, dict(sens=-1))
    etalon = "genese"
    voile_st = "2A140A"

    def preparer(self):
        v = self.v
        self.ts, self.tr = v("compare:suit"), v("compare:repos")
        self.carton("compare:difference-0.02", v("compare:raconte-0.10"), ["Genèse : les jours", "*un par un*"], etiquette="DIFFÉRENCE", taille=84, voile=.46, c_voile="1C0A06")
        self.carton("compare:raconte-0.02", self.t1 + .1, ["Et le 7e jour,", "un *repos*"], etiquette="DIFFÉRENCE", ref="Genèse 2, 2-3", taille=92, voile=.46, c_voile="1C0A06")
        self.cj = Y.CompteurJours(7)
        self.fd = fond([(0, "2E160C"), (.5, "7C4619"), (1, "24100A")])
        self.tab = []
        for j in range(7):
            w, h = 420, 640
            im = image8(cv2.resize(D.vignette(j + 1), (360, 560)))
            d = Dessin(w, h)
            O.arc_plein(d.c, w / 2, h - 34, 348, 566)
            m = d.alpha()
            c = np.zeros((h, w, 4), np.uint8)
            c[40:600, 30:390] = im
            c = (c.astype(np.float32) * m[..., None]).astype(np.uint8)
            d = Dessin(w, h)
            O.arcade(d, w / 2, h - 34, 350, 568, 24)
            d.c.rectangle(6, h - 42, w - 12, 34)
            d.plein()
            cad = decoupe(d.alpha(), "FFE2A0" if j == 6 else "D9A85A", "8A5A22", bord=("FFF6D8", .6, 3), ombre=(0, 6, 12, .6), relief=.24)
            self.tab.append(O._sur(c, cad))
        self.sol = D.dallage(1000, 1400)                                         # de la pierre : jamais un motif de reliure sous les pas
        self.po = Poussieres(170, 63, (1, .86, .55), 2.5, 0, H, (4, -10))

    def zc(self, t):
        """Position de la caméra le long du couloir (0 = jour 1, 6 = jour 7)."""
        a = sat((t - self.ts + .25) / (self.tr - self.ts + .18))
        return 6.0 * (a * a * (3 - 2 * a) * .45 + a * .55)

    def image(self, t):
        img = self.fd.copy()
        p = self.zc(t)
        PAS = 1.55
        z = -p * PAS + 2.55 - .35 * pas(self.tr - .1, self.t1, t)
        cam = T.Cam3D((0.10 * math.sin(p * 1.6), 1.12, z), (0, 1.02, z - 3), 1360, 540, 905, .012 * math.sin(p * 2))
        zb = np.full((H, W), 1e9, np.float32)
        yh = 905
        halo(img, 540, yh, 520, "FFC060", .55)
        for i in range(-1, 13):                                                    # sol : dalles gaufrées
            za, ze = 2.6 - 2.2 * i, 2.6 - 2.2 * (i + 1)
            if za > z - .25 and ze > z - .25:
                continue
            q = min(za, z - .12)
            uv0 = (za - q) / 2.2
            for s in (-1, 1):
                X = np.array([[0, s * 1.6], [0, s * 1.6]])
                P = np.stack([X, np.zeros((2, 2)), np.array([[ze, ze], [q, q]])], -1)
                uv = np.array([[[0, 0], [1, 0]], [[0, 1 - uv0], [1, 1 - uv0]]])
                T.nappe(img, zb, cam, P, self.sol, .75 * math.exp(-max(z - (za + ze) / 2, 0) / 6.0), uv=uv)
        for j in range(6, -1, -1):
            zt = -j * PAS
            dz = z - zt
            if dz < .25 or dz > 12:
                continue
            s = -1 if j % 2 == 0 else 1
            cen = j == 6
            x = 0 if cen else s * .80
            a = 0 if cen else -s * .62
            w, h = (.78, 1.19) if not cen else (.98, 1.49)
            on = pas(j - .75, j - .15, p) if j else pas(self.t0 - .1, self.t0 + .3, t)
            c, n = math.cos(a), math.sin(a)
            P = np.array([[[x - w / 2 * c, 1.02 + h / 2, zt + w / 2 * n], [x + w / 2 * c, 1.02 + h / 2, zt - w / 2 * n]],
                          [[x - w / 2 * c, 1.02 - h / 2, zt + w / 2 * n], [x + w / 2 * c, 1.02 - h / 2, zt - w / 2 * n]]])
            U, V_ = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 7))
            P = (P[0, 0] * ((1 - U) * (1 - V_))[..., None] + P[0, 1] * (U * (1 - V_))[..., None] + P[1, 0] * ((1 - U) * V_)[..., None] + P[1, 1] * (U * V_)[..., None])
            c2 = cam.proj(np.array([[x, 1.02, zt]]))[0]
            k = 1360 / c2[2]
            halo(img, c2[0], c2[1], min(.75 * k, 900), "FFC860" if not cen else "FFE09A", (.70 if not cen else 1.1) * on * math.exp(-dz / 9))
            T.nappe(img, None, cam, P, self.tab[j], mix(.24, 1.08, on) * math.exp(-dz / 22), op=pas(.25, .6, dz))
        # fil d'or au sol
        zz = np.linspace(z - .5, -6 * PAS + .1, 40)
        q = cam.proj(np.column_stack([.16 * np.sin(zz * 1.4), 0 * zz + .02, zz]))
        d = Dessin(W // 2, H // 2)
        d.ligne([(a / 2, b / 2) for a, b, _ in q]).trait(3.2)
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 6)[..., None] * col("FFB040"), 1.5, True)
        N.ajouter(img, m[..., None] * col("FFE9B0"), .9, True)
        fin = pas(self.tr - .15, self.tr + .35, t)
        if fin > 0:
            rayons_dieu(img, 540, 860, .75 * fin, (1, .86, .55), .74, .92)
        eclat(img, .74, .42 + .2 * fin)
        self.po.poser(img, Camera(z=.05 * p), t, .9)
        return img

    def textes(self, img, t):
        p = self.zc(t)
        jours = [(1, 0)]
        for j in range(1, 7):
            if p >= j - .5:
                lo, hi = self.ts - .4, self.t1
                for _ in range(16):
                    mi = (lo + hi) / 2
                    lo, hi = (mi, hi) if self.zc(mi) < j - .5 else (lo, mi)
                jours.append((j + 1, hi))
        self.cj.dessiner(img, t, jours, 1)

    def moments(self):
        return [self.t0 + .55, self.ts + .9, self.tr + .35]

    def sons(self):
        q = []
        for j in range(7):
            lo, hi = self.ts - .5, self.t1
            for _ in range(16):
                mi = (lo + hi) / 2
                lo, hi = (mi, hi) if self.zc(mi) < j - .5 else (lo, mi)
            q.append((max(hi, self.t0 + .1), "perle", dict(k=j)))
        return q + [(self.tr, "cloche", {})]


class PassagesLus(Passages):
    """Coran : trois arches ; dans chacune, la scène d'un passage déjà lu reprend (sourates 7, 50 et 41). Aucune ne montre de repos, aucune n'est vide."""
    debut = "compare:les#2-0.10"
    transition = ("glisse", .46, dict(sens=1))
    passages = ((7, Trone, "compare:passages-0.12", "coran7:puis+0.10"), (50, Portails, "compare:passages+0.22", "coran50:debut+0.90"), (41, Etapes, "compare:lus-0.05", "coran50:7-0.75"))
    ensemble = "compare:mentionnent"
    titres = (("compare:passages-0.25", None, ["Coran : pas de *repos*", "dans ces passages"], dict(ref="Lus ici : 7:54 · 50:38 · 41:9-12")),)


class Hebreu(Plan):
    """Le verbe hébreu s'écrit au calame, de droite à gauche ; deux traits en partent : « se reposer », sa traduction, et « cesser », son sens premier."""
    debut = "piege:debut-0.16"
    transition = ("page", .80, {})
    etalon = "parchemin"
    force_st = 0.0
    encre = ("2E170A", "B4481A")

    def preparer(self):
        v = self.v
        self.th, self.tv, self.tr, self.tc = v("piege:hebreu"), v("piege:verbe"), v("piege:reposer"), v("piege:cesser")
        self.carton("piege:une", v("piege:en-0.02"), ["Une *nuance*"], etiquette="FACE À FACE", taille=110, voile=0, accent="8A4A1A", encre=("2E170A", "A8421A"))
        self.carton("piege:hebreu-0.10", self.t1 + .1, ["En *hébreu*"], etiquette="UNE NUANCE", ref="Genèse 2, 2 · verbe shabat", taille=104, voile=0, accent="8A4A1A", encre=("2E170A", "A8421A"))
        h, w = 2200, 1400
        N.graine(19)
        a = N.bruit(w, h, 1, 2, .0022, .0022, .5, 5, .55, 0, 1.0)
        b = N.bruit(w, h, 4, 7, .014, .014, 1.5, 4, .5)
        N.graine(7)
        rgb = np.empty((h, w, 3), np.float32)
        rgb[:] = col("F6DDA6")
        rgb *= (1 + .13 * a + .05 * b)[..., None] * (1 + .055 * papier(h, w, 3))[..., None]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        bx = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy))
        rgb *= (1 - .55 * np.exp(-(bx + 34 * a) / 70))[..., None]
        al = np.clip((bx - 16 - 26 * np.abs(b)) / 3, 0, 1)
        im = vers8(np.clip(rgb, 0, 1), al)
        d = Dessin(w, h)
        for y in range(330, h - 260, 118):                                          # réglure à la pointe sèche
            d.c.move_to(150, y)
            d.c.line_to(w - 150, y)
        d.trait(1.6)
        im = O._sur(im, decoupe(d.alpha() * .38, "9A7440", "9A7440", ombre=None, relief=0, grain=0))
        d = Dessin(w, h)
        O.frise_vegetale(d, 96, 300, 96, h - 240, 38, 5)
        O.frise_vegetale(d, w - 96, 300, w - 96, h - 240, 38, 5)
        im = O._sur(im, decoupe(d.alpha(), "C98A34", "8A5218", ombre=(0, 2, 3, .3), relief=.2))
        self.par = Calque(im, 540, 980, 1.0)
        # lettres : masque du glyphe et tracé de la main (points dans la boîte du glyphe)
        from PIL import Image, ImageDraw
        S = 400
        f = Y.police("hebreu", S)
        tr = {"\u05e9": [[(.96, .02), (.90, .50), (.70, .93)], [(.80, .95), (.45, .97), (.14, .92)], [(.50, .05), (.50, .45), (.40, .90)], [(.04, .02), (.08, .50), (.20, .95)]],
              "\u05d1": [[(.04, .10), (.45, .10), (.78, .16), (.82, .45), (.80, .90)], [(1.0, .92), (.5, .93), (.0, .93)]],
              "\u05ea": [[(.06, .10), (.5, .09), (.86, .16), (.92, .5), (.91, 1.0)], [(.27, .12), (.29, .5), (.24, .88), (.02, .97)]]}
        self.let = []
        x = 905
        for i, ch in enumerate("\u05e9\u05d1\u05ea"):
            bb = f.getbbox(ch, anchor="ls")
            gw, gh = bb[2] - bb[0], bb[3] - bb[1]
            m = Image.new("L", (gw + 80, gh + 80), 0)
            ImageDraw.Draw(m).text((40 - bb[0], 40 - bb[1]), ch, font=f, fill=255, anchor="ls")
            g = np.asarray(m, np.float32) / 255
            x -= gw
            self.let.append((g, x, bb[1], gw, gh, tr[ch]))
            x -= 46
        dx = (540 - (self.let[-1][1] + 905) / 2)
        self.let = [(g, a_ + dx, b_, c_, d_, e_) for g, a_, b_, c_, d_, e_ in self.let]
        self.base = 893
        self.deb = [self.th - .02, self.th + .72, self.th + 1.16]
        self.dur = [.66, .40, .46]
        # calame
        d = Dessin(150, 780)
        d.ligne([(75, 772), (58, 700), (52, 640), (50, 30), (75, 12), (100, 30), (98, 640), (92, 700)], True).plein()
        a_ = decoupe(d.alpha(), "C89A54", "8A5E2C", lum=[(60, 380, 60, "FFE6B0", .3)], ombre=(16, 14, 16, .5), bord=("FFF0CC", .4, 3), relief=.25)
        d = Dessin(150, 780)
        d.ligne([(75, 774), (62, 716), (88, 716)], True).plein()
        for y in (210, 430):
            d.c.rectangle(49, y, 53, 7)
            d.plein()
        self.calame = O._sur(a_, decoupe(d.alpha(), "3A2212", "1A0E08", ombre=None))
        # ombres de palmes que le vent promène sur la page
        self.omb = []
        for gr, L, fl in ((3, 1150, 13), (8, 900, 22)):
            d = Dessin(1300, 1300)
            for k_, an in enumerate((2.0, 2.55, 1.5)):
                V.fougere(d, 90, 120 + 60 * k_, L, an, gr + k_, 11)
            self.omb.append(floutex(decoupe(d.alpha(), "6A3E16", ombre=None, relief=0, grain=0, bord=None), fl))
        # encrier vu de dessus
        R = 128
        d = Dessin(2 * R + 180, 2 * R + 180)
        O.etoile(d, R + 90, R + 90, R, 16, .90, 0).plein()
        d.rond(R + 90, R + 90, R * .93).plein()
        e = decoupe(d.alpha(), "D9A548", "8A5A20", bord=("FFF0C0", .7, 4), ombre=(18, 20, 18, .55), relief=.45)
        d = Dessin(2 * R + 180, 2 * R + 180)
        for q in range(16):
            an = q * TAU / 16
            d.rond(R + 90 + R * .80 * math.cos(an), R + 90 + R * .80 * math.sin(an), 5.5).plein()
        d.rond(R + 90, R + 90, R * .70).trait(5)
        e = O._sur(e, decoupe(d.alpha(), "5E3A12", "3E240A", ombre=None, relief=.3))
        d = Dessin(2 * R + 180, 2 * R + 180)
        d.rond(R + 90, R + 90, R * .64).plein()
        self.encrier = O._sur(e, decoupe(d.alpha(), "0C0708", "1C100E", ombre=None, relief=.5, grain=0, bord=("6A3A1A", .8, 5)))
        self.ex, self.ey = 790, 1440                                             # à droite : le calame ne passe pas sur les sous-titres
        self.po = Poussieres(150, 81, (1, .88, .62), 2.6, 0, H, (5, -8))
        self.fd = fond([(0, "1A0C06"), (.5, "3A1E0E"), (1, "140804")])

    @staticmethod
    def longueur(P):
        P = np.asarray(P, float)
        return np.hypot(*np.diff(P, axis=0).T).sum()

    def image(self, t):
        img = self.fd.copy()
        u = self.u(t)
        z = mix(1.0, 1.09, u)
        cam = Camera(x=-10 + 22 * u, y=mix(14, -14, u), z=1 - 1 / z, rot=.014 * math.sin(t * .35) - .012)
        self.par.poser(img, cam)
        pointe = None
        c3 = pas(self.tc - .25, self.tc + .15, t)
        for i, (g, x, oy, gw, gh, S) in enumerate(self.let):
            v = (t - self.deb[i]) / self.dur[i]
            if v <= 0:
                continue
            h, w = g.shape
            if v < 1.05:
                L = [self.longueur([(a * gw, b * gh) for a, b in s]) for s in S]
                tot = sum(L)
                reste = sat(v) * tot
                d = Dessin(w, h)
                for s, l in zip(S, L):
                    if reste <= 0:
                        break
                    P = np.array([(40 + a * gw, 40 + b * gh) for a, b in s])
                    seg = np.hypot(*np.diff(P, axis=0).T)
                    r, Q = reste, [P[0]]
                    for q in range(len(seg)):
                        if r >= seg[q]:
                            Q.append(P[q + 1])
                            r -= seg[q]
                        else:
                            Q.append(P[q] + (P[q + 1] - P[q]) * r / seg[q])
                            break
                    if len(Q) > 1:
                        d.courbe(Q).trait(gh * .42)
                    pointe = (x + Q[-1][0] - 40, self.base + oy + Q[-1][1] - 40)
                    reste -= l
                m = np.minimum(flou(d.alpha(), 2.0), g)
            else:
                m = g
            hum = math.exp(-max(t - self.deb[i] - self.dur[i], 0) * 1.4)                    # encre fraîche : reflet
            c = melange(melange("1E120C", "3A2A20", hum * .6), "C8882A", c3)
            tex = decoupe(m, c, c * .82, bord=("FFE8B0", .20 + .5 * hum + .5 * c3, 3), ombre=(0, 3, 6, .22 + .2 * c3), relief=.10 + .16 * c3, grain=.05)
            X, Y_, k = cam.point(x + gw / 2, self.base + oy + gh / 2, 1.0)
            if c3 > 0:
                halo(img, X, Y_, 230, "FFC860", .35 * c3)
            poser_libre(img, tex, X, Y_, k, cam.rot)
        # vent dans les palmes : deux ombres portées qui se croisent
        for q, tex in enumerate(self.omb):
            b = math.sin(t * (1.15 + .35 * q) + q * 2) + .45 * math.sin(t * (2.3 + .4 * q) + q)
            X, Y_, k = cam.point((-170, 1290)[q] + (46, -38)[q] * b, (-60, 700)[q] + 24 * b, 1.0)
            poser_libre(img, tex, X, Y_, k * (1.25, 1.35)[q], (0, 1.2)[q] + (.060, -.050)[q] * b, (.46, .38)[q], ax=.10, ay=.12)
        # encrier : l'encre frémit quand le calame en sort
        X, Y_, k = cam.point(self.ex, self.ey, 1.0)
        poser_libre(img, self.encrier, X, Y_, k, cam.rot)
        tp0 = self.t0 + .62
        for q in range(3):
            v = (t - tp0 - .16 * q) / .9
            if 0 < v < 1:
                d = Dessin(200, 200)
                d.rond(100, 100, 12 + 66 * sortie(v)).trait(4 * (1 - v) + .8)
                m = d.alpha()
                poser_libre(img, decoupe(m, "E8B060", ombre=None, relief=0, grain=0), X, Y_, k, 0, .7 * (1 - v))
        halo(img, X - 26 + 10 * math.sin(t * 1.7), Y_ - 30, 30, "FFD9A0", .30 + .10 * math.sin(t * 7))
        # sens : se reposer -> cesser
        fl = .92 + .08 * math.sin(t * 11) * math.sin(t * 4.3)
        halo(img, 250, 420, 760, "FFC070", .34 * fl)
        halo(img, 800, 1400, 700, "FF9A40", .14 * fl)
        if pointe is not None and t < self.deb[2] + self.dur[2] + .30:
            s = pas(self.deb[2] + self.dur[2], self.deb[2] + self.dur[2] + .30, t)
            X, Y_, k = cam.point(pointe[0], pointe[1], 1.0)
            poser_libre(img, self.calame, X + 260 * s, Y_ - 300 * s, .95 * k, .62 + .04 * math.sin(t * 17), 1 - s, ax=.5, ay=.992)
        elif pointe is None and t < self.deb[-1]:                                     # le calame prend de l'encre, va d'une lettre à l'autre
            bout = lambda q, fin: np.float32((self.let[q][1] + self.let[q][5][-fin][-fin][0] * self.let[q][3], self.base + self.let[q][2] + self.let[q][5][-fin][-fin][1] * self.let[q][4]))
            q = sum(t >= x for x in self.deb)                                         # prochaine lettre à écrire
            d0 = tp0 if q == 0 else self.deb[q - 1] + self.dur[q - 1]
            v = doux((t - d0) / max(self.deb[q] - d0, .01))
            A, B = np.float32((self.ex, self.ey + 6)) if q == 0 else bout(q - 1, 1), bout(q, 0)
            P = A * (1 - v) + B * v + (np.float32((90, -150)) if q == 0 else np.float32((20, -40))) * math.sin(math.pi * v)
            pl = 12 * math.sin(sat((t - self.t0) / .62) * math.pi) if t < tp0 else 0
            X, Y_, k = cam.point(P[0], P[1] + pl, 1.0)
            poser_libre(img, self.calame, X, Y_, (.95 + .10 * math.sin(math.pi * v)) * k, mix(.34, .62, v) if q == 0 else .62, 1, ax=.5, ay=.992)
        gx, gy = np.meshgrid(np.linspace(-1, 1, W // 8), np.linspace(-1, 1, H // 8))
        N.voile(img, np.clip(np.hypot(gx * .95, gy * .86) - .62, 0, 1).astype(np.float32) * 1.1, col("2A1206"), .70)
        eclat(img, .84, .34)
        self.po.poser(img, cam, t, .8)
        return img

    def textes(self, img, t):
        Y.sens_du_mot(img, t, (("traduit par", "se reposer", self.tr, False), ("d'abord", "cesser", self.tc, True)), (540, 912))

    def moments(self):
        return [self.t0 + .8, self.th + .45, self.tr + .1, self.tc + .35]

    def sons(self):
        return [(self.t0 - .1, "parchemin", {}), (self.t0 + .60, "goutte", {})] + [(a, "calame", dict(d=b)) for a, b in zip(self.deb, self.dur)] + [(self.tc - .1, "accord_doux", {})]


class Cesser(Plan):
    """La roue des jours tourne, puis s'arrête sans que la lumière baisse : un arrêt, pas une fatigue."""
    debut = "piege:selon-0.12"
    transition = ("fondu", .56)
    etalon = "genese"
    voile_st = "1C0A06"

    def preparer(self):
        v = self.v
        self.tr, self.tp = v("piege:repos"), v("piege:pas")
        self.carton("piege:commentaires-0.30", self.t1 + .1, ["Un arrêt,", "pas une *fatigue*"], etiquette="SELON 2 COMMENTAIRES", ref="NET Bible · United Bible Societies", taille=88, voile=.44, c_voile="1C0A06")
        self.r = Rose(440)
        self.fd = fond([(0, "2A120A"), (.5, "7A4418"), (1, "1C0C06")])
        self.po = Poussieres(200, 91, (1, .86, .55), 2.6, 0, H, (4, -10))
        self.tf = v("piege:vient")

    def angle(self, t):
        """Rotation qui ralentit jusqu'à l'arrêt complet à tf (le jour 7 au centre reste allumé)."""
        x = max(self.tf - t, 0)
        return -.30 * x ** 1.75

    def image(self, t):
        img = self.fd.copy()
        v = t - self.t0
        x, y = 540, 1412
        e = 1.48 + .05 * pas(self.t0, self.t1, t)
        l = pas(self.tf - .5, self.tf + .4, t)
        halo(img, x, y - 200, 900, "FFB450", .55 + .45 * l)
        r = self.angle(t)
        self.r.poser(img, x, y, e, r, [9] * 6, .75 + .45 * l, t)
        g = 1 + .16 * l
        poser_libre(img, self.r.cadre, x, y, e, r, 1, teinte=(g, g, g))
        halo(img, x, y, 230 * (1 + .3 * l), "FFE4A0", .45 + .75 * l)
        rayons_dieu(img, x, y, .30 + .50 * l, (1, .84, .52), .76, .92, 46, .973)
        w = t - self.tf
        if 0 < w < 1.3:
            d = Dessin(W // 4, H // 4)
            d.rond(x / 4, y / 4, (220 + 1100 * sortie(w / 1.3)) / 4).trait(9)
            N.ajouter(img, cv2.GaussianBlur(d.alpha(), (0, 0), 5)[..., None] * col("FFE8B0"), 1.1 * (1 - w / 1.3), True)
        eclat(img, .76, .45)
        self.po.poser(img, Camera(z=.05 * v), t, .7 + .4 * l)
        return img

    def moments(self):
        return [self.t0 + .8, self.tr + .1, self.t1 - .5]

    def sons(self):
        return [(self.t0, "roue", dict(d=self.tf - self.t0)), (self.tf, "cloche", {})]


class Jardin(Plan):
    """Prochain épisode : un jardin au crépuscule, un arbre aux fruits lumineux."""
    debut = "outro:debut-0.20"
    transition = ("fondu", .50)
    etalon = "neutre"

    def preparer(self):
        v = self.v
        self.ta, self.ti, self.ts = v("outro:adam"), v("outro:interdit"), v("outro:sources")
        self.carton("outro:prochain+0.05", self.t1 + 1, ["Adam et l'arbre", "*interdit*"], etiquette="PROCHAIN ÉPISODE", taille=104, voile=.44, c_voile="081024")
        self.fd = fond([(0, "070C2C"), (.28, "1E2A6A"), (.48, "6A4A9A"), (.60, "E0808A"), (.68, "FFC89A"), (1, "2A2046")])
        self.et = Etoiles(420, 95, 0, 900)
        self.b = [bande(1700, 330, 420, 1120, 9, 30, 101, 2.3, "colline", "7A5A9C", "4A3A78", lambda d, y: [V.arbre(d, x, y[x], h, g, k) for x, h, g, k in
                        ((150, 190, 3, "cypres"), (240, 250, 4, "chene"), (420, 150, 6, "cypres"), (1180, 260, 7, "chene"), (1330, 200, 8, "cypres"), (1450, 240, 9, "chene"))], x=560, bord=("FFC8B0", .5, 2.5)),
                  bande(1700, 420, 900, 1215, 5, 26, 105, 2.0, "colline", "4A3E7C", "2A2456", lambda d, y: (V.palmier(d, 260, y[260], 360, 4), V.palmier(d, 1290, y[1290], 390, 7), V.arbre(d, 1450, y[1450], 330, 12, "olivier"), V.arbre(d, 110, y[110], 300, 14, "olivier")),
                        (500, (8, 24), 4), x=560, bord=("FFB8B0", .5, 2.5))]
        d = Dessin(1500, 2000)
        bts = []
        y0 = 1290
        yy = V.crete(1500, y0 + 16, 16, 109, 1.6)
        V.sol(d, yy)
        V.arbre(d, 750, yy[750] + 6, 1010, 23, "chene", 1.15, bouts_out=bts)
        V.herbe(d, yy, 800, (12, 46), 6)
        self.arbre = Calque(decoupe(d.alpha(), "2E4A52", "0E1C30", lum=[(750, 640, 620, "FFB46A", .18)], bord=("FFD0A0", .55, 3), ombre=(0, 6, 14, .4), y0=250, y1=1900), 560, 1330, 2.4, ax=.5, ay=y0 / 2000)
        r = np.random.default_rng(6)
        S = np.array(bts)[:, :2]
        ok = S[(S[:, 1] < 860)]
        self.fr = ok[r.permutation(len(ok))[:17]] - np.array([750, y0]) + np.array([0, 16])
        k = int(np.argmin(np.hypot(self.fr[:, 0] + 120, self.fr[:, 1] + 520)))
        self.fr[[0, k]] = self.fr[[k, 0]]
        g = Dessin(90, 90)
        g.rond(45, 50, 25).plein()
        a = decoupe(g.alpha(), "FFD27A", "D85A2A", bord=("FFF8DC", .8, 4), ombre=None, relief=.3)
        g = Dessin(90, 90)
        V.feuille(g.c, 45, 26, 24, -.6, .34)
        g.c.fill()
        self.fruit = O._sur(a, decoupe(g.alpha(), "6A9A5A", "3A6A4A", ombre=None))
        self.av = [bande(1500, 560, 900, 1600, 1.35, 26, 111, 1.7, "colline", "14203A", "060A18", lambda d, y: (V.fougere(d, 150, y[150] + 30, 460, .15, 3), V.fougere(d, 1350, y[1350] + 30, 480, -.15, 6), V.fougere(d, 760, y[760] + 40, 240, 0, 9)),
                         (1100, (30, 120), 9), x=560, bord=("8FA8E8", .45, 3))]
        d = Dessin(900, 1300)
        V.fougere(d, 60, 60, 760, 2.3, 21, 7)
        V.fougere(d, 40, 480, 560, 1.7, 22, 6)
        self.cadre = floutex(decoupe(d.alpha(), "0C1428", "050814", bord=("6A80C0", .3, 3), ombre=None), 7)
        self.pet = []
        for q, (c0, c1) in enumerate((("FFD9E0", "F29AB0"), ("FFE9C8", "F2B27A"), ("F6C8F0", "B07AC8"))):
            g = Dessin(70, 70)
            V.feuille(g.c, 35, 62, 54, -math.pi / 2, .52)
            g.c.fill()
            self.pet.append(decoupe(g.alpha(), c0, c1, bord=("FFFFFF", .5, 2.5), ombre=None, relief=.25))
        m = self.m = 46
        self.px, self.py, self.pp, self.pz = r.uniform(-60, W + 60, m), r.uniform(-200, H, m), r.uniform(0, TAU, m), r.uniform(1.1, 3.2, m)
        n = self.n = 70
        self.lx, self.ly, self.lp, self.lz = r.uniform(0, W, n), r.uniform(760, 1640, n), r.uniform(0, TAU, n), r.uniform(1.0, 4, n)

    def image(self, t):
        v = t - self.t0
        img = self.fd.copy()
        cam = Camera(z=mix(-.20, .22, doux(v / 4.8)), x=mix(-40, 14, doux(v / 4.5)), y=-16 * v, cy=1010)
        self.et.poser(img, cam, t, .9)
        halo(img, 600, 1140, 620, "FFB090", .60)
        for i, b in enumerate(self.b):
            b.poser(img, cam)
            brume(img, 1080 + 80 * i, 1330 + 60 * i, "E8A0B0", .42, t, .008, .04, 8 + i)
        halo(img, 560, 760, 420, "FFC07A", .45 + .08 * math.sin(t * 2))
        self.arbre.poser(img, cam)
        for i, (fx, fy) in enumerate(self.fr):
            X, Y_, k = cam.point(self.arbre.x + fx, self.arbre.y + fy, 2.4)
            b = 3.0 * math.sin(t * 1.3 + i)
            if i == 0:
                on = pas(self.ta, self.ti + .1, t)
                q = 1 + .10 * math.sin(t * 5) * on
                halo(img, X, Y_ + 14, (90 + 110 * on) * k, "FFC25A", (.6 + 1.1 * on) * q)
                poser_libre(img, self.fruit, X + b, Y_ + 14, k * (1.15 + .55 * rebond(on)), .05 * math.sin(t * 1.3), 1, teinte=tuple(np.float32((1, 1, 1)) * (1 + .3 * on)))
                pt = (X, Y_ + 14, on)
            else:
                halo(img, X, Y_ + 10, 44 * k, "FF9A50", .42)
                poser_libre(img, self.fruit, X + b, Y_ + 10, k * .78, .05 * math.sin(t * 1.3 + i), 1)
        rayons_dieu(img, pt[0], pt[1], .55 * pt[2], (1, .80, .45), .80, .55)
        x = self.lx + 34 * np.sin(t * .7 + self.lp) + 12 * np.sin(t * 1.9 + self.lp * 3)
        y = self.ly + 26 * np.cos(t * .6 + self.lp * 2)
        X, Y_, k = _projeter(cam, x, y, self.lz)
        a = np.clip(np.sin(t * 1.6 + self.lp * 5) * 1.3, 0, 1)
        C = np.tile(col("FFE48A"), (self.n, 1))
        N.semer(img, np.column_stack([X, Y_, 2.6 * k, C, a]), 0)
        N.semer(img, np.column_stack([X, Y_, 13 * k, C, a * .20]), 0)
        brume(img, 1330, 1900, "8A78D0", .46, t, .010, .22, 21)
        for i in range(self.m):                                                       # pétales
            p, z = self.pp[i], self.pz[i]
            y = (self.py[i] + (150 + 60 * math.sin(p)) * v * 1.5 + 200) % (H + 260) - 200
            x = self.px[i] + 90 * math.sin(t * .9 + p) + 40 * v
            X, Y_, k = cam.point(x, y, z)
            poser_libre(img, self.pet[i % 3], X, Y_, min(.62 * k, 1.5) * (.35 + .65 * abs(math.cos(t * 1.7 + p))), p + t * (1.1 + .5 * math.sin(p * 3)), .92)
        for b in self.av:
            b.poser(img, cam, dx=9 * math.sin(t * 1.4))
        brume(img, 1500, 2050, "5A58B8", .34, t, .012, -.20, 25)
        w1, w2 = .030 * math.sin(t * 1.5), .030 * math.sin(t * 1.3 + 1)
        poser_libre(img, self.cadre, -250 - 34 * v, -250 - 8 * v, .92 + .05 * v, w1, .97, ax=0, ay=0)
        poser_libre(img, self.cadre, W + 260 + 34 * v, -300 - 8 * v, .92 + .05 * v, w2, .97, ax=0, ay=0, sx=-1)
        eclat(img, .74, .48)
        return img

    def textes(self, img, t):
        a = pas(self.ts - .1, self.ts + .3, t)
        if a > .01:
            Y.assombrir(img, 60, 1130, 460, 1190, .40 * a, "060A18")
            Y.ecrire(img, "Sources en description", 120, 1172, "fin", 36, (.95, .93, .88), a, 1.0, .9)

    def moments(self):
        return [self.t0 + .7, self.ti + .3, self.t1 - .3]

    def sons(self):
        return [(self.t0, "jardin", dict(d=self.t1 - self.t0)), (self.ti, "accord", {})]


PLANS = [Ouverture, Frise, Constellation, LivreGenese, JourUn, JourQuatre, JourSix, Empreintes, RoseAchevee, JourSept, Portes, CieuxTerre, Trone,
         AstresSoumis, Portails, Etapes, PointCommun, SuiteDesJours, PassagesLus, Hebreu, Cesser, Jardin]

# musique : (début, fin, accords, genre, niveau) — mêmes harmonies pour les deux textes
MUSIQUE = [("0", "hook:alors-0.2", ["Dm", "Bb"], "tension", 1.0), ("hook:alors-0.2", "methode:debut-0.1", ["Gm", "A7"], "tension", 1.1),
           ("methode:debut-0.1", "genese:debut-0.2", ["Dm", "F", "C", "Gm"], "elan", .85), ("genese:debut-0.2", "genese:lumiere", ["Dsus"], "calme", .7),
           ("genese:lumiere", "genese:le#3", ["D", "G"], "ample", 1.0), ("genese:le#3", "repos:debut-0.1", ["Bm", "G", "A7"], "elan", .95),
           ("repos:debut-0.1", "repos:le", ["D", "A7"], "ample", .9), ("repos:le", "coran7:debut-0.1", ["G", "D"], "calme", .85),
           ("coran7:debut-0.1", "coran7:dit", ["Dm", "Bb"], "corde", .95), ("coran7:dit", "coran7:puis", ["F", "C"], "ample", .95), ("coran7:puis", "coran7:le#3", ["Dsus"], "calme", .9),
           ("coran7:le#3", "coran50:debut-0.1", ["Bb", "C"], "corde", 1.0), ("coran50:debut-0.1", "coran50:la#2", ["Dm", "Bb", "F", "C"], "elan", .85),
           ("coran50:la#2", "coran50:terre-0.5", ["Gm", "Am"], "corde", .85), ("coran50:terre-0.5", "compare:debut-0.1", ["Bb", "D"], "ample", 1.0),
           ("compare:debut-0.1", "compare:la-0.1", ["Dm", "F"], "tension", .95), ("compare:la-0.1", "piege:debut-0.1", ["Bb", "G", "Dm"], "elan", .85),
           ("piege:debut-0.1", "piege:selon", ["Dsus", "Gm"], "calme", .75), ("piege:selon", "outro:debut-0.1", ["G", "D"], "ample", .85), ("outro:debut-0.1", "fin", ["Bb", "Dm"], "corde", 1.0)]
