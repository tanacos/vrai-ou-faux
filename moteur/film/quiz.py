# -*- coding: utf-8 -*-
"""« Vrai ou faux ? » en film de papier découpé : tout ce qui revient d'un épisode à l'autre (depuis le 01/01/2027).

  Enonce      l'idée reçue s'écrit mot à mot, au rythme de la voix
  Jeu         deux pancartes « VRAI » et « FAUX » pendues à une corde, le compte à rebours, puis le verdict : la mauvaise pancarte tombe, la bonne
              vole vers l'écran, et reste en petit en haut à gauche pendant l'explication
  Question    base de plan : une scène, l'énoncé, le jeu ; il reste à écrire monter() et decor(t)
  Reponse     base de plan : une scène, la pancarte en rappel, un titre court ; il reste à écrire monter() et decor(t)
  Vitrine     quatre boules sur deux étagères, chacune contient la scène de sa question ; la caméra entre dans la suivante
  Confettis   éclats de papier

Chaque épisode dessine ses propres scènes (modèle : episodes/024-chaudfroid/film.py). Textes à l'écran : l'énoncé, le verdict, un titre court par
réponse, les chiffres clés, les sources à la fin ; ni bandeau, ni sous-titres (TEXTE_FIXE = False)."""
import functools
import math

import numpy as np

from . import decors as D
from . import echantillons as E
from . import nature as V
from . import noyau as N
from . import objets as B
from . import typo as Y
from . import vie as K
from .base import (CX, H, IVOIRE, OR, OR_CLAIR, TAU, W, Calque, Camera, Dessin, Etoiles, col, decoupe, degrade, doux, eclat, fond, halo, melange, mix, pas,
                   poser_libre, rebond, ressort, sat, sortie, vers8)
from .montage import Plan
from .voyage import recadrer

VERT, ROUGE = ("62CE8E", "1B7347"), ("F2714F", "97281B")
COUL = {"VRAI": VERT, "FAUX": ROUGE}


def sur(a, b):
    """Texture b (prémultipliée) posée sur la texture a, même taille."""
    k = 1 - b[..., 3:4].astype(np.float32) / 255
    return np.clip(a.astype(np.float32) * k + b, 0, 255).astype(np.uint8)


def coller(base, tex, x, y):
    """tex posée sur base, coin haut gauche en (x, y) ; ce qui dépasse est coupé."""
    h, w = base.shape[:2]
    x, y = int(round(x)), int(round(y))
    a, b, c, d = max(x, 0), max(y, 0), min(x + tex.shape[1], w), min(y + tex.shape[0], h)
    if c > a and d > b:
        base[b:d, a:c] = sur(base[b:d, a:c], tex[b - y:d - y, a - x:c - x])
    return base


def papier_mot(mot, nom, taille, c, esp=0.0, ombre=.75):
    """Mot en texture -> (texture, largeur utile, x du début, ligne de base)."""
    t, m, b = Y._tex(mot, nom, int(taille), tuple(round(float(v), 3) for v in col(c)), esp, ombre)
    return t, Y.largeur(mot, nom, int(taille), esp), m, b


# ---------------------------------------------------------------- énoncé
class Enonce:
    """L'idée reçue, en haut à gauche : chaque mot arrive quand la voix le dit. lignes : « le *métal* est plus froid » (accent en italique dorée).
    Autant de mots à l'écran que dans la bouche (le « Un. » du début ne compte pas : saute=1)."""

    def __init__(self, v, bloc, lignes, numero, t1, y=300, taille=82, saute=1, max_l=830, etiquette="IDÉE REÇUE", voile=("060D22", .46)):
        mots = [w for w in v.c["mots"] if w["b"] == bloc][saute:]
        self.L = [Y._morceaux(x) for x in lignes]
        plats = [m for x in self.L for m, _, _ in x]
        n = sum(any(c.isalnum() for c in m) for m in plats)
        if n != len(mots):
            raise ValueError(f"énoncé « {bloc} » : {n} mots à l'écran pour {len(mots)} mots dits ({' '.join(w['t'] for w in mots)})")
        self.T, k = [], -1
        for m in plats:                                                                             # une ponctuation seule arrive avec le mot qu'elle suit
            k += any(c.isalnum() for c in m)
            self.T.append(mots[max(k, 0)]["s"] + .30)
        self.t0, self.t1, self.y, self.voile = self.T[0] - .25, t1, y, voile
        while taille > 50 and max(Y.Carton._larg(x, taille) for x in self.L) > max_l:
            taille -= 2
        self.taille, self.et = taille, f"{etiquette} {numero}"

    def dessiner(self, img, t):
        if t < self.t0 or t > self.t1:
            return
        s, u, T = 1 - pas(self.t1 - .28, self.t1, t), t - self.t0, self.taille
        Y.assombrir(img, -300, self.y - 30, 1700, self.y + 20 + len(self.L) * T * 1.1, self.voile[1] * pas(0, .4, u) * s, self.voile[0])
        L = 58 * sortie(u / .45)
        if L > 1:
            m = np.zeros((9, 64, 4), np.uint8)
            m[2:6, 1:int(1 + L)] = np.append(np.clip(OR, 0, 1) * 255, 255).astype(np.uint8)
            N.poser(img, m, [[1, 0, Y.GAUCHE], [0, 1, self.y - 14]], s)
        Y.ecrire(img, self.et, Y.GAUCHE + 74, self.y, "fin", 30, OR, sat((u - .05) / .3) * s, 5.0)
        y, k = self.y + T * 1.02 + 18, 0
        for l in self.L:
            x = Y.GAUCHE - T * .02
            for i, (mot, acc, colle) in enumerate(l):
                w = t - self.T[k] + .10
                x += T * (.03 if colle else .24) if i else 0
                v = sortie(w / .30)
                x += Y.ecrire(img, mot, x, y + 34 * (1 - v), "titre_it" if acc else "titre", T, OR_CLAIR if acc else IVOIRE, min(v * 1.3, 1) * s, 0, .85)
                k += 1
            y += T * 1.10


# ---------------------------------------------------------------- éclats de papier
class Confettis:
    """Éclats de papier lancés en l'air au verdict ; ils retombent en tournoyant."""

    def __init__(self, couleurs, n=64, graine=5, portee=1.0):
        r = np.random.default_rng(graine)
        self.T = []
        for c in couleurs:
            for f in range(3):
                d = Dessin(46, 46)
                (d.ligne([(9, 13), (37, 9), (35, 33), (11, 36)], True) if f == 0 else d.ligne([(23, 7), (38, 35), (8, 33)], True) if f == 1 else d.rond(23, 23, 14)).plein()
                self.T.append(decoupe(d.alpha(), c, melange(c, "201018", .35), bord=("FFFFFF", .5, 2), ombre=(0, 2, 4, .35), graine=f + 1))
        a = r.uniform(-math.pi, 0, n) + r.normal(0, .35, n)
        v = r.uniform(420, 1500, n) * portee
        self.q = [(int(r.integers(len(self.T))), float(v[i] * math.cos(a[i])), float(v[i] * math.sin(a[i])), float(r.uniform(.45, 1.25)), float(r.uniform(3, 11)), float(r.uniform(0, TAU)),
                   float(r.uniform(-5, 5)), float(r.uniform(1.0, 2.1))) for i in range(n)]

    def poser(self, img, t, t0, x, y):
        w = t - t0
        if not 0 < w < 2.2:
            return
        for k, vx, vy, e, f, p, tr, vie in self.q:
            if w < vie:
                f_ = (1 - math.exp(-2.6 * w)) / 2.6                                                 # l'air freine vite un bout de papier
                X, Y_ = x + vx * f_ + 22 * math.sin(f * .6 * w + p), y + vy * f_ + 330 * w * w * .62
                if -60 < X < W + 60 and -60 < Y_ < H + 60:
                    poser_libre(img, self.T[k], X, Y_, e, tr * w + p, 1 - pas(vie - .35, vie, w), sx=max(abs(math.cos(f * w + p)), .12))


# ---------------------------------------------------------------- pancartes, compte à rebours, verdict
@functools.lru_cache(maxsize=4)
def pancarte(mot):
    """Pancarte de papier épais (640 x 320), deux œillets ; le mot est dans la texture."""
    c0, c1 = COUL[mot]
    w, h = 640, 320

    def planche(m, r=26):
        d = Dessin(w, h)
        x0, y0, x1, y1 = 26 + m, 34 + m, w - 26 - m, h - 28 - m
        P = [(x0 + r, y0), (x1 - r, y0 - 5), (x1, y0 + r), (x1 - 4, y1 - r), (x1 - r, y1), (x0 + r, y1 + 4), (x0, y1 - r), (x0 + 5, y0 + r)]
        d.ligne(P, True).plein()
        return d.alpha()
    t = decoupe(planche(0), c0, c1, bord=("FFFFFF", .55, 4), ombre=(0, 9, 14, .6), relief=.16, grain=.07, y0=30, y1=h - 20)
    a = planche(15, 20) - planche(20, 18)
    t = sur(t, decoupe(np.clip(a, 0, 1), "FFF6DC", "FFE2A4", ombre=None, relief=0, grain=0, opaque=.75))
    d = Dessin(w, h)
    for x in (92, w - 92):
        d.rond(x, 56, 11).plein()
    t = sur(t, decoupe(d.alpha(), "2A1810", "2A1810", ombre=None, relief=0, grain=0))
    x, L, m, b = papier_mot(mot, "noir", 168, "FFF9E8", 4.0, .9)
    return coller(t, x, w / 2 - L / 2 - m, 236 - b)


@functools.lru_cache(maxsize=1)
def _pince():
    d = Dessin(30, 74)
    d.ligne([(6, 4), (24, 4), (21, 66), (9, 66)], True).plein()
    t = decoupe(d.alpha(), "E8C48C", "A8743E", bord=("FFF2CC", .7, 2), ombre=(0, 3, 5, .5))
    d = Dessin(30, 74)
    d.ligne([(15, 6), (15, 64)]).trait(1.6)
    d.ligne([(7, 24), (23, 24)]).trait(3.4)
    return sur(t, decoupe(d.alpha(), "6A4424", ombre=None, relief=0, grain=0))


@functools.lru_cache(maxsize=1)
def _cadran():
    R = 118
    d = Dessin(2 * R + 40, 2 * R + 40)
    c = R + 20
    d.rond(c, c, R).plein()
    t = decoupe(d.alpha(), "1C3E74", "0B1B3E", bord=("CFE8FF", .9, 4), ombre=(0, 8, 14, .65), relief=.2)
    d = Dessin(2 * R + 40, 2 * R + 40)
    for k in range(60):
        a = TAU * k / 60
        r0 = R - (20 if k % 5 == 0 else 14)
        d.ligne([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + (R - 8) * math.cos(a), c + (R - 8) * math.sin(a))]).trait(3.0 if k % 5 == 0 else 1.5)
    return sur(t, decoupe(d.alpha(), "CFE4FF", ombre=None, relief=0, grain=0, opaque=.7))


class Jeu:
    """Pancartes, compte à rebours et verdict d'une question. Instants : tq la corde tombe (fin de l'énoncé), tc le compte part, tv la voix répond,
    ti la bonne pancarte frappe l'écran (à la fin du mot « vrai » ou « faux »)."""
    XV, XF, XC, YR = 246, 654, 450, 1034                                                            # tout tient à gauche des boutons de TikTok
    GRAND, PETIT = (462, 880, 1.0), (246, 308, .42)

    def __init__(self, v, bloc, verdict):
        self.verdict = verdict
        self.tq = v(f"{bloc}_affirmation:fin") + .02
        self.tc = self.tq + .42
        self.tv = v(f"{bloc}_verdict:debut")
        self.ti = v(f"{bloc}_verdict:{verdict.lower()}>") + .03                                       # elle frappe juste après le mot : on l'entend, puis on la voit claquer
        self.pas = (self.tv - .10 - self.tc) / 3
        self.tr = self.ti + .95                                                                     # elle part se ranger en haut à gauche
        self.cf = Confettis((COUL[verdict][0], "FFE2A0", "FFFFFF", COUL[verdict][1]), 70, 7 if verdict == "VRAI" else 11)

    def corde_y(self, x, t):
        y = mix(-190, self.YR, ressort((t - self.tq) / .62, 1.2, 6.5))
        y -= 1500 * pas(self.ti - .10, self.ti + .45, t)
        return y + 34 * (1 - ((x - self.XC) / 620) ** 2) + 3 * math.sin(1.7 * t + x * .011)

    def dessiner(self, img, t):
        if t < self.tq:
            return
        if t < self.ti + .5:
            d = Dessin(W // 2, H // 2)
            P = [(x / 2, self.corde_y(x, t) / 2) for x in range(-20, W + 40, 20)]
            d.ligne(P).trait(3.2)
            a = d.alpha()
            N.voile(img, np.roll(a, 4, 0) * .5, (.03, .02, .05), .8)
            N.voile(img, a, col("E2C79A"), .95)
            self._cadran(img, t)
        for mot, x in (("VRAI", self.XV), ("FAUX", self.XF)):
            if mot != self.verdict:
                self._mauvaise(img, mot, x, t)
        self._bonne(img, t)
        self.cf.poser(img, t, self.ti, self.GRAND[0], self.GRAND[1])

    def _pend(self, x, t, k):
        """Place d'une pancarte pendue : (x, y du bord haut, balancement)."""
        w = max(t - self.tq, 0)
        return x, self.corde_y(x, t) - 6, (.20 * math.exp(-1.5 * w) * math.cos(7.5 * w + k) + .035 * math.sin(1.9 * t + 2 * k))

    def _pendue(self, img, mot, x, t, k, ech=.40, op=1.0):
        X, y, r = self._pend(x, t, k)
        poser_libre(img, pancarte(mot), X, y, ech, r, op, ax=.5, ay=46 / 320)
        for s in (-1, 1):
            dx = s * 88
            poser_libre(img, _pince(), X + dx * math.cos(r), y + dx * math.sin(r), .78, r, op, ax=.5, ay=.44)

    def _mauvaise(self, img, mot, x, t):
        k = 0 if mot == "VRAI" else 1.9
        if t < self.tv + .10:
            return self._pendue(img, mot, x, t, k)
        w = t - self.tv - .10                                                                       # la pince lâche : elle tombe en tournant
        X, y, r = self._pend(x, self.tv + .10, k)
        y2 = y + 60 + 1750 * w * w - 120 * w
        if y2 < H + 260:
            sens = -1 if x < self.XC else 1
            poser_libre(img, pancarte(mot), X + sens * 130 * w, y2, .40, r + sens * 2.6 * w * (1 + w), 1, teinte=(.86, .82, .86))

    def _bonne(self, img, t):
        mot, x = self.verdict, self.XV if self.verdict == "VRAI" else self.XF
        k = 0 if mot == "VRAI" else 1.9
        if t < self.tv + .25:
            return self._pendue(img, mot, x, t, k)
        X, y, r = self._pend(x, self.tv + .25, k)
        gx, gy, ge = self.GRAND
        if t < self.ti:                                                                             # elle recule un peu, puis fonce vers l'écran
            u = (t - self.tv - .25) / max(self.ti - self.tv - .25, .2)
            e = u * u * (2.9 * u - 1.9)
            cx, cy, s = mix(X, gx, doux(u)), mix(y + 50, gy, doux(u)), .40 + (ge * 1.16 - .40) * e
            return poser_libre(img, pancarte(mot), cx, cy, max(s, .30), mix(r, -.10, u), 1)
        u = pas(self.tr, self.tr + .50, t)
        w = t - self.ti
        s = ge * (1 + .16 * math.exp(-7 * w) * math.cos(17 * w))
        px, py, pe = self.PETIT
        if w < .5:
            halo(img, gx, gy, 620, COUL[mot][0], .55 * math.exp(-5 * w))
        cx, cy = mix(gx, px, u), mix(gy, py, u) - 110 * math.sin(math.pi * u)
        poser_libre(img, pancarte(mot), cx, cy, mix(s, pe, u), mix(-.10 + .05 * math.exp(-5 * w) * math.sin(20 * w), -.035, u), 1)

    def _cadran(self, img, t):
        """Cadran pendu entre les deux pancartes : l'anneau se vide, le chiffre saute ; il s'ouvre en onde à la fin du compte."""
        x, y = self.XC, self.corde_y(self.XC, t) + 104
        w = t - self.tv + .10
        if w > .45:
            return
        r = .05 * math.sin(1.6 * t)
        op = 1 - pas(0, .3, w)
        d = Dessin(W // 2, H // 2)
        d.ligne([(x / 2, (y - 104) / 2), (x / 2, (y - 84) / 2)]).trait(2)
        N.voile(img, d.alpha(), col("E2C79A"), .95 * op)
        poser_libre(img, _cadran(), x, y, .72 * (1 + .5 * sat(w / .45)), r, op)
        u = sat((t - self.tc) / (3 * self.pas))
        d = Dessin(200, 200)
        if u < 1:
            d.c.arc(100, 100, 72, -math.pi / 2 + TAU * u, 1.5 * math.pi)
            d.trait(9)
            a = d.alpha()
            c = melange("9CE0FF", "FF9A6A", u)
            t_ = np.dstack([a[..., None] * col(c), a]) * 255
            poser_libre(img, np.clip(t_, 0, 255).astype(np.uint8), x, y, 1.0, 0, op)
        if w > 0:                                                                                   # onde de la dernière seconde
            d = Dessin(W // 4, H // 4)
            d.rond(x / 4, y / 4, (80 + 620 * sortie(w / .45)) / 4).trait(3.2)
            N.ajouter(img, d.alpha()[..., None] * col("CFEAFF"), .9 * (1 - w / .45), True)

    def chiffre(self, img, t):
        """Le 3, 2, 1 (à écrire par-dessus l'image)."""
        u = (t - self.tc) / self.pas
        if 0 <= u < 3:
            k = int(u)
            f = u - k
            y = self.corde_y(self.XC, t) + 104
            e = .62 + .38 * ressort(f / .5, 2.2, 6)
            Y.ecrire(img, str(3 - k), self.XC, y + 34, "titre", 100, "FFF6DC", 1 - pas(.86, 1, f), 0, .8, align=0, ech=e)

    def noter(self, t):
        """Places des pancartes pour l'audit des zones sûres."""
        if Y.JOURNAL is None or t < self.tq + .8:
            return
        if t < self.tv:
            for m, x in (("VRAI", self.XV), ("FAUX", self.XF)):
                Y._note(m, x - 104, 1090, x + 104, 1150, 1.0)
        elif self.ti + .1 < t < self.tr:
            x, y, e = self.GRAND
            Y._note(self.verdict, x - 250 * e, y - 60 * e, x + 250 * e, y + 70 * e, 1.0)

    def secousse(self, img, t):
        """La pancarte frappe : l'image recule d'un coup et revient."""
        w = t - self.ti
        return recadrer(img, 1 + .045 * math.exp(-6.5 * w) * abs(math.cos(13 * w)), *self.GRAND[:2]) if 0 <= w < .7 else img

    def sons(self):
        """La corde tombe, les pancartes s'entrechoquent ; un coup de bois par seconde du compte, le tic entre deux ; la mauvaise pancarte lâche ; la bonne claque."""
        b = E.bruit
        L = [b(self.tq - .06, "corde_air", -7), b(self.tq + .26, "claves", -15, v=.72, pan=-.3), b(self.tq + .33, "claves", -17, v=.80, pan=.25)]
        for k in range(3):
            L += [b(self.tc + k * self.pas, "claves", -9 + k, v=.88 + .10 * k), b(self.tc + (k + .5) * self.pas, "tic", -15 + k)]
        L += [b(self.tv + .06, "claves", -14, v=1.35), b(self.tv + .12, "corde_air", -12, v=.8, pan=.3 if self.verdict == "VRAI" else -.3),
              b(max(self.ti - .36, self.tv), "passage", -3, v=1.1), b(self.ti, "planche", -4, d=1.1, rel=.6), b(self.ti, "impact", -11, d=.9, rel=.5),
              b(self.ti + .05, "page2", -13, d=1.3), b(self.tr + .02, "passage", -13, v=1.35)]
        return L


class Question(Plan):
    """Une idée reçue : la scène vit, l'énoncé s'écrit avec la voix, la corde tombe, on compte, le verdict frappe. À écrire : monter(), decor(t)."""
    n, bloc, lignes, verdict = 1, "i1", (), "FAUX"
    taille = 82
    cadre = 900                                                                                     # ordonnée du centre de la scène vue dans sa boule (Vitrine)
    voile = ("060D22", .46)                                                                         # voile derrière l'énoncé : couleur sombre de la scène, force

    def preparer(self):
        self.jeu = Jeu(self.v, self.bloc, self.verdict)
        self.en = Enonce(self.v, f"{self.bloc}_affirmation", self.lignes, self.n, self.jeu.ti - .12, taille=self.taille, voile=self.voile)
        self.monter()

    def image(self, t):
        img = self.decor(t)
        self.jeu.dessiner(img, t)
        return self.jeu.secousse(img, t)

    def textes(self, img, t):
        self.en.dessiner(img, t)
        self.jeu.chiffre(img, t)
        self.jeu.noter(t)

    def sons(self):
        return self.jeu.sons()

    def moments(self):
        return [self.t0 + .5, self.jeu.tq - .1, self.jeu.tc + 1.5 * self.jeu.pas, self.jeu.ti + .25]


class Reponse(Plan):
    """Une explication : la scène montre le mécanisme ; en haut à gauche, la pancarte du verdict, puis un titre court. À écrire : monter(), decor(t)."""
    verdict = "FAUX"
    titres = ()                                                                                     # (début, fin, [lignes], options du carton)
    voile = ("060D22", .40)

    def preparer(self):
        for a, b, L, o in self.titres:
            self.carton(a, self.t1 - .05 if b is None else b, L, **{**dict(y=444, taille=84, voile=self.voile[1], c_voile=self.voile[0]), **o})
        self.monter()

    def image(self, t):
        img = self.decor(t)
        x, y, e = Jeu.PETIT
        poser_libre(img, pancarte(self.verdict), x, y, e, -.035 + .012 * math.sin(1.7 * t), 1)
        return img


# ---------------------------------------------------------------- la vitrine aux quatre boules
_MINI = {}


def miniature(cls, v, t0, t1, t, d=760, cy=900):
    """Scène d'un autre plan, vue dans une boule : image du plan à l'instant t, recadrée en disque (texture d x d)."""
    import cv2
    cle = (cls.__name__, round(t, 2), d)
    if cle not in _MINI:
        p = cls(v, t0, t1)
        p.cartons = []
        p.preparer()
        im = p.image(t)
        im = cv2.resize(im[cy - 540:cy + 540], (d, d), interpolation=cv2.INTER_AREA)
        y, x = np.mgrid[0:d, 0:d].astype(np.float32)
        r = np.hypot(x - d / 2 + .5, y - d / 2 + .5) / (d / 2)
        k = 1 - .16 * np.clip(r, 0, 1) ** 2                                                          # loupe : le verre grossit le centre
        mx, my = d / 2 + (x - d / 2) * (.80 + .20 * r ** 2), d / 2 + (y - d / 2) * (.80 + .20 * r ** 2)
        im = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        _MINI[cle] = vers8(np.clip(im * k[..., None] * 1.06, 0, 1), np.clip((1 - r) * d / 2, 0, 1))
    return _MINI[cle]


@functools.lru_cache(maxsize=1)
def _verre(d=760):
    """Reflets du verre : liseré, grand éclat en haut à gauche, retour de lumière en bas à droite."""
    y, x = np.mgrid[0:d, 0:d].astype(np.float32)
    X, Y_ = (x - d / 2) / (d / 2), (y - d / 2) / (d / 2)
    r = np.hypot(X, Y_)
    a = np.clip((1 - r) * d / 2, 0, 1)
    bord = np.exp(-((r - .965) / .030) ** 2) * (.35 + .65 * np.clip(-(X + Y_) * .7, 0, 1)) + .30 * np.exp(-((r - .97) / .05) ** 2)
    e = np.exp(-(((X + .42) * .80 + (Y_ + .50) * .60) / .13) ** 2 - ((-(X + .42) * .60 + (Y_ + .50) * .80) / .30) ** 2) * .62
    e2 = np.exp(-((r - .86) / .035) ** 2) * np.clip((X + Y_) * .9 - .55, 0, 1) * .75
    s = np.clip(r - .55, 0, 1) ** 2 * .75                                                           # le verre s'assombrit vers le bord
    L = np.clip(bord + e + e2, 0, 1) * a
    A = np.clip(L + s * (1 - L), 0, 1) * a
    rgb = (L[..., None] * col("F4FBFF") + ((A - L)[..., None]) * col("0A1630")) / np.maximum(A, 1e-4)[..., None]
    return vers8(rgb, A)


@functools.lru_cache(maxsize=1)
def _pied():
    """Socle de bois tourné d'une boule (560 x 190)."""
    w, h = 560, 190
    d = Dessin(w, h)
    d.courbe([(70, 30), (490, 30), (516, 70), (506, 104), (534, 140), (530, 168), (30, 168), (26, 140), (54, 104), (44, 70)], True, .5).plein()
    t = decoupe(d.alpha(), "A9683A", "4A2412", bord=("FFDDA0", .8, 4), ombre=(0, 10, 16, .6), relief=.3, lum=[(190, 60, 120, "FFD9A0", .25)])
    d = Dessin(w, h)
    for y, e in ((72, 3), (106, 4), (142, 3)):
        d.ligne([(48, y), (512, y)]).trait(e)
    return sur(t, decoupe(d.alpha(), "3A1B0C", ombre=None, relief=0, grain=0, opaque=.55))


@functools.lru_cache(maxsize=8)
def _plaque(n):
    """Petite plaque de laiton, le numéro gravé dedans."""
    d = Dessin(150, 90)
    d.courbe([(18, 16), (132, 16), (138, 45), (132, 74), (18, 74), (12, 45)], True, .3).plein()
    t = decoupe(d.alpha(), "FFE2A0", "B9822E", bord=("FFFFFF", .8, 3), ombre=(0, 4, 7, .55), relief=.2)
    x, L, m, b = papier_mot(str(n), "titre", 62, "5A320E", 0, 0)
    return coller(t, x, 75 - L / 2 - m, 64 - b)


@functools.lru_cache(maxsize=1)
def _planche_etagere():
    w, h = 1500, 130
    d = Dessin(w, h)
    d.ligne([(0, 20)] + [(x, 20 + 2.2 * math.sin(x * .013)) for x in range(0, w + 1, 50)] + [(w, 96), (0, 96)], True).plein()
    t = decoupe(d.alpha(), "B97844", "6B3C1E", bord=("FFE3B0", .9, 5), ombre=(0, 16, 22, .65), relief=.2)
    d = Dessin(w, h)
    for k in range(5):
        d.courbe([(x, 34 + k * 12 + 3.5 * math.sin(x * .011 + 2 * k)) for x in range(0, w + 1, 75)]).trait(1.6)
    return sur(t, decoupe(d.alpha(), "4A2712", ombre=None, relief=0, grain=0, opaque=.45))


def _guirlande(n=26, graine=3, L=1500):
    """Branches de sapin couchées sur l'étagère, baies rouges."""
    r = np.random.default_rng(graine)
    d, b = Dessin(L, 150), Dessin(L, 150)
    for k in range(n * 3):
        x = L * (k + .5) / (n * 3) + r.uniform(-14, 14)
        a = r.uniform(-.55, .55) + (math.pi if k % 2 else 0)
        lon = r.uniform(70, 120)
        y = 78 + r.uniform(-10, 12)
        for q in range(15):
            u = q / 14
            X, Y_ = x + lon * u * math.cos(a), y - lon * u * math.sin(a) * .5
            for s in (-1, 1):
                aa = a + s * .95
                d.ligne([(X, Y_), (X + 24 * (1 - .5 * u) * math.cos(aa), Y_ - 24 * (1 - .5 * u) * math.sin(aa) * .9)]).trait(2.6)
    for k in range(n):
        x = L * (k + .5) / n + r.uniform(-16, 16)
        for q in range(int(r.integers(1, 4))):
            b.rond(x + 15 * q, 76 + r.uniform(-9, 9), 7.5).plein()
    t = decoupe(d.alpha(), "4E8A5C", "1A4232", bord=("DDF6D8", .35, 1.5), ombre=(0, 6, 9, .5))
    return sur(t, decoupe(b.alpha(), "F05A48", "A01E1A", bord=("FFD9D0", .9, 2.5), ombre=(0, 2, 3, .5)))


class Vitrine(Plan):
    """Une fenêtre, la nuit, il neige ; sur deux étagères, quatre boules de verre, une par idée reçue, chacune avec sa scène. La caméra entre dans la boule « vers ».

    scenes : les quatre plans de question ; vers : numéro de la boule où l'on entre (None : vue d'ensemble) ; depuis : boule d'où l'on part (None : ensemble) ;
    verdicts : verdicts déjà donnés, affichés sous les boules (liste de mots, ou None si pas encore répondu)."""
    etalon = "neutre"
    scenes, vers, depuis, verdicts = (), None, None, (None,) * 4
    P = ((296, 820), (784, 820), (296, 1336), (784, 1336))                                          # centres des boules, vue d'ensemble
    R = 196
    vue = (540, 960, 1.0)                                                                           # vue d'ensemble : centre, grandissement

    def preparer(self):
        self.mi = []
        for c in self.scenes:
            p0 = next((q for q in getattr(self, "toutes", ()) if q[0] is c), None)
            a = self.v(c.debut)
            self.mi.append(miniature(c, self.v, a, a + 9, a + .55, cy=getattr(c, "cadre", 900)) if p0 is None else None)
        self.ciel = fond([(0, "0A1534"), (.35, "16306A"), (.62, "3B5E9E"), (.80, "8FA8CC"), (1, "5A7098")])
        self.et = Etoiles(420, 5, 0, 900)
        self.lune = D.lune(74)
        g = lambda w, tete, corps, y, z, gr, c0, c1, pl: self._foret(w, tete, corps, y, z, gr, c0, c1, pl)
        self.fo = [g(1500, 330, 500, 1120, 6.0, 4, "6F86B6", "3E5486", 13), g(1500, 420, 560, 1250, 4.2, 9, "3D5590", "1F3262", 10), g(1500, 560, 560, 1420, 3.0, 15, "1E3366", "0E1C3E", 7)]
        self.ne = B.Meteo("neige", 130, 7)
        self.ca = self._cadre()
        self.te = K.Tenture(300, 1700, "8E2F3A", "3A0F1C", ("FFC890", .6, 4), 6)
        self.pl, self.gu = _planche_etagere(), _guirlande()
        r = np.random.default_rng(8)
        self.fl = [(float(r.uniform(0, TAU)), float(r.uniform(.15, .97)), float(r.uniform(.3, 1.1)), float(r.uniform(-1, 1)), float(r.uniform(.5, 1.3))) for _ in range(46)]
        self.am = [(40 + 1040 * (k + .5) / 15, float(r.uniform(-8, 8)), float(r.uniform(0, TAU)), ("FFD27A", "FF9A6A", "FFE9B8", "9CE4FF")[k % 4]) for k in range(15)]
        self.ta = [self.t0 + .25 if k + 1 == self.depuis else self.t0 - 1 for k in range(4)]         # le verdict de la boule que l'on quitte tombe ; les autres sont déjà là
        self.regler()

    def regler(self):
        pass

    @staticmethod
    def _foret(w, tete, corps, y, z, graine, c0, c1, n):
        r = np.random.default_rng(graine)
        pl = [("pin", float(w * (k + .5) / n + r.uniform(-30, 30)), float(r.uniform(.45, .92) * tete)) for k in range(n)]
        t, yy = D.colline(w, tete, corps, 34, graine, 2.2, "colline", c0, c1, plantes=lambda d, yc: [V.arbre(d, x, yc[int(min(x, len(yc) - 1))], h, int(7 * x) % 97, "pin") for _, x, h in pl],
                          bord=("F4FAFF", .95, 7))
        return Calque(t, CX, y, z, ax=.5, ay=tete / t.shape[0])

    def _cadre(self):
        """Montants de la fenêtre : six carreaux, givre dans les coins."""
        w, h = 1400, 2100
        d = Dessin(w, h)
        d.c.set_fill_rule(1)
        d.c.rectangle(0, 0, w, h)
        xs, ys = (206, 686, 714, 1194), (-60, 690, 722, 1330, 1362, 1990)
        for a, b in ((xs[0], xs[1]), (xs[2], xs[3])):
            for c, e in ((ys[0], ys[1]), (ys[2], ys[3]), (ys[4], ys[5])):
                d.c.rectangle(a, c, b - a, e - c)
        d.plein()
        t = decoupe(d.alpha(), "3E4E74", "1A2442", bord=("C8DCFF", .6, 5), ombre=(0, 10, 20, .6), relief=.2)
        g = Dessin(w, h)
        r = np.random.default_rng(3)
        for a, b in ((xs[0], xs[1]), (xs[2], xs[3])):
            for c, e in ((ys[0], ys[1]), (ys[2], ys[3]), (ys[4], ys[5])):
                for (x, y, sx, sy) in ((a, e, 1, -1), (b, e, -1, -1), (a, c, 1, 1), (b, c, -1, 1)):
                    for _ in range(9 if sy < 0 else 5):
                        fougere_givre(g, x + sx * r.uniform(0, 90), y + sy * r.uniform(0, 26), r.uniform(60, 190) * (1 if sy < 0 else .6), math.atan2(sy * r.uniform(.3, 1), sx * r.uniform(.3, 1)), r)
        return sur(decoupe(g.alpha(), "EAF6FF", "BFDDF8", ombre=None, relief=0, grain=0, opaque=.62), t)

    # -- caméra : centre et grandissement
    def cam(self, t):
        cx, cy, s = self.vue
        if self.depuis is not None:
            x, y = self.P[self.depuis - 1]
            cx, cy, s = x, y - 30, 2.1
        d = self.t1 - self.t0
        if self.vers is None:
            u = sat((t - self.t0) / d)
            return cx, cy - 14 * u, s * (1 + .045 * u)
        x, y = self.P[self.vers - 1]
        u = self.avance(t)
        S = mix(s, 2.95, u ** 2.2)
        # on passe par une vue un peu plus large entre deux boules
        if self.depuis is not None:
            S *= 1 - .30 * math.sin(math.pi * sat(u * 1.15)) * (1 - u)
        return mix(cx, x, doux(min(u * 1.25, 1))), mix(cy, y, doux(min(u * 1.25, 1))), S

    def avance(self, t):
        """Part du chemin vers la boule, de 0 à 1 (Ouverture la redéfinit : elle attend le titre)."""
        return sat((t - self.t0) / (self.t1 - self.t0 + self.sortie_))

    sortie_ = .28                                                                                    # la caméra avance encore pendant la transition suivante

    def image(self, t):
        cx, cy, s = self.cam(t)
        E_ = lambda x, y, z=1.0: (540 + (x - cx) * (1 + (s - 1) / z), 960 + (y - cy) * (1 + (s - 1) / z), 1 + (s - 1) / z)      # z : 1 = étagères, plus loin = bouge moins
        img = self.ciel.copy()
        k = Camera(x=(cx - 540) * .25, y=(cy - 960) * .25, zoom=1 + (s - 1) * .18)
        self.et.poser(img, k, t, .8)
        X, Y_, e = E_(872, 545, 7)
        halo(img, X, Y_, 330, "CFE2FF", .55)
        poser_libre(img, self.lune, X, Y_, e)
        for i, c in enumerate(self.fo):
            c.poser(img, k)
            self.ne.poser(img, t + 5 * i, 0, .5 + .2 * i) if i < 2 else None
        X, Y_, e = E_(540, 960, 1.9)
        poser_libre(img, self.ca, X, Y_, e * .93)
        for sens, x in ((1, -56), (-1, 1136)):
            X, Y_, e = E_(x, -40, 1.25)
            self.te.poser(img, X, Y_, t + sens, e, sens, .5)
        for i, y in enumerate((820, 1336)):
            X, Y_, e = E_(540, y + 262, 1.0)
            poser_libre(img, self.pl, X, Y_, e, ay=20 / 130)
        self._ampoules(img, t, E_)
        for i in (0, 1, 2, 3):
            self._boule(img, t, i, E_)
        for i, y in enumerate((820, 1336)):
            X, Y_, e = E_(540, y + 300, .94)
            poser_libre(img, self.gu, X, Y_, e, 0, 1, ay=.5)
        for i, mot in enumerate(self.verdicts):                                                      # verdicts, devant la guirlande
            a = pas(self.ta[i], self.ta[i] + .18, t) if mot else 0
            if a > 0:
                X, Y_, e = E_(*self.P[i])
                self._etiquette(img, t, i, mot, X, Y_ + 1.20 * self.R * e, e, a)
        eclat(img, .74, .40, (1, .93, .84))
        return img

    def _ampoules(self, img, t, E_):
        """Guirlande lumineuse le long de la fenêtre."""
        P = []
        d = Dessin(W // 2, H // 2)
        L = []
        for x, dy, p, c in self.am:
            y = 196 + 46 * math.sin(math.pi * ((x - 40) / 347 % 1)) + dy * .4
            X, Y_, e = E_(x, y, 1.15)
            L.append((X / 2, (Y_ - 14 * e) / 2))
            f = .55 + .45 * math.sin(1.6 * t + p)
            P.append((X, Y_, 62 * e, c, .55 * f))
            P.append((X, Y_, 15 * e, "FFFFFF", .85 * (.5 + .5 * f)))
        d.courbe(L).trait(1.6)
        N.voile(img, d.alpha(), (.05, .07, .10), .9)
        K.lueurs(img, P)

    def _boule(self, img, t, i, E_):
        x, y = self.P[i]
        X, Y_, e = E_(x, y)
        R = self.R * e
        if X + R < -40 or X - R > W + 40 or Y_ - R > H + 40 or Y_ + 1.5 * R < -40:
            return
        mot = self.verdicts[i]
        a = pas(self.ta[i], self.ta[i] + .25, t) if mot else 0
        poser_libre(img, _pied(), X, Y_ + .93 * R, R / 250, ay=.16)
        if a > 0:
            halo(img, X, Y_, 1.55 * R, COUL[mot][0], .42 * a * (1 + .10 * math.sin(3 * t + i)))
        poser_libre(img, self.mi[i], X, Y_, 2 * R / 760)
        # neige qui tourne dans la boule
        q = []
        for p, rr, v, z, tt in self.fl:
            an = p + v * .55 * t
            xx, yy = rr * math.sin(an) * .93, (((p * 3 + t * .16 * tt) % 2) - 1) * .93
            if xx * xx + yy * yy < .86:
                q.append([X + xx * R, Y_ + yy * R, (2.3 + 1.1 * z) * e * .9, 1, 1, 1, .80])
        if q:
            N.semer(img, np.float32(q), 0)
        poser_libre(img, _verre(), X, Y_, 2 * R / 760)
        if self.numeros and a <= 0:
            poser_libre(img, _plaque(i + 1), X, Y_ + 1.22 * R, .62 * e)

    numeros = True

    def _etiquette(self, img, t, i, mot, X, Y_, e, a):
        poser_libre(img, pancarte(mot), X, Y_ + 14 * e, .34 * e * ressort((t - self.ta[i]) / .5, 2.2, 6), .05 * math.sin(2 * t + i) * (1 if i % 2 else -1), a)


def fougere_givre(d, x, y, L, a, r, n=9):
    """Une fronde de givre sur une vitre."""
    c = r.uniform(-.5, .5)
    px, py = x, y
    for k in range(n):
        u = (k + 1) / n
        a += c / n
        nx, ny = px + L / n * math.cos(a), py + L / n * math.sin(a)
        d.ligne([(px, py), (nx, ny)]).trait(2.2 * (1 - .6 * u))
        for s in (-1, 1):
            l = L * .30 * (1 - u) + 5
            b = a + s * .95
            d.ligne([(nx, ny), (nx + l * math.cos(b), ny + l * math.sin(b))]).trait(1.3)
            for q in (.45, .8):
                d.ligne([(nx + q * l * math.cos(b), ny + q * l * math.sin(b)), (nx + q * l * math.cos(b) + .35 * l * math.cos(b + s * .7), ny + q * l * math.sin(b) + .35 * l * math.sin(b + s * .7))]).trait(.9)
        px, py = nx, ny


def sources(img, t, t0, t1, lignes, y=1150, taille=25):
    """Sources à l'écran, en petit, à la fin du film."""
    s = pas(t0, t0 + .4, t) * (1 - pas(t1 - .3, t1, t))
    if s <= 0:
        return
    Y.assombrir(img, -300, y - 40, 900, y + 34 * len(lignes), .55 * s)
    Y.ecrire(img, "SOURCES", Y.GAUCHE, y, "fin", 22, OR, s, 4.0)
    for k, l in enumerate(lignes):
        Y.ecrire(img, l, Y.GAUCHE, y + 36 + 32 * k, "moyen", taille, IVOIRE, .95 * s)
