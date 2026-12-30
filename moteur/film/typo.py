# -*- coding: utf-8 -*-
"""Typographie du film : cartons de titre (façon générique de documentaire), sous-titres calés sur la voix, repère de série,
compteur des jours. Tout texte est journalisé (JOURNAL) pour l'audit des zones sûres TikTok.

Zones : texte entre x = 120 et 960 (780 sous y = 840) et entre y = 240 et 1260. Axe de lecture : bord gauche x = 120."""
import functools
import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import noyau as N
from . import ornement as O
from .base import H, W, TAU, Dessin, col, decoupe, flou, mix, pas, poser_libre, rebond, sat, sortie, vers8, OR, OR_CLAIR, IVOIRE

ICI = os.path.dirname(os.path.abspath(__file__))
PD = os.path.join(os.path.dirname(ICI), "assets", "polices")
INTER = os.environ.get("VF_FONTS", "/usr/share/fonts/opentype/inter/")
POLICES = {
    "titre": (os.path.join(PD, "PlayfairDisplay[wght].ttf"), 800),
    "titre_it": (os.path.join(PD, "PlayfairDisplay-Italic[wght].ttf"), 700),
    "corps": (INTER + "InterDisplay-Bold.otf", None),
    "fin": (INTER + "InterDisplay-SemiBold.otf", None),
    "moyen": (INTER + "InterDisplay-Medium.otf", None),
    "noir": (INTER + "InterDisplay-Black.otf", None),
    "hebreu": (os.path.join(PD, "Cardo-Bold.ttf"), None),
    "livre": (os.path.join(PD, "Cardo-Regular.ttf"), None),
    "arabe": (os.path.join(PD, "Amiri-Arabe-Bold.ttf"), None),
}
GAUCHE, DROITE, DROITE_BAS, HAUT, BAS = 120, 960, 780, 240, 1260
JOURNAL = None                                                      # liste (texte, x0, y0, x1, y1, opacité) pendant un audit
A_SEC = [False]                                                     # audit : note les textes sans rien dessiner


@functools.lru_cache(maxsize=64)
def police(nom, taille):
    chemin, graisse = POLICES[nom]
    f = ImageFont.truetype(chemin, int(taille), layout_engine=ImageFont.Layout.RAQM)
    if graisse:
        f.set_variation_by_axes([graisse])
    return f


def largeur(txt, nom, taille, esp=0.0):
    txt = txt.replace("'", "’")
    f = police(nom, taille)
    return f.getlength(txt) + esp * max(len(txt) - 1, 0)


@functools.lru_cache(maxsize=900)
def _tex(txt, nom, taille, c, esp, ombre):
    """Texture d'un texte (ombre douce incluse) -> (rgba prémultiplié, décalage x, décalage de la ligne de base)."""
    txt = txt.replace("'", "’")
    f = police(nom, taille)
    asc, desc = f.getmetrics()
    m = int(26 + taille * .22)
    w, h = int(largeur(txt, nom, taille, esp)) + 2 * m + 6, asc + desc + 2 * m
    im = Image.new("L", (w * 2, h * 2), 0)
    f2 = police(nom, taille * 2)
    d = ImageDraw.Draw(im)
    if esp:
        x = 0.0
        for ch in txt:
            d.text((m * 2 + x * 2, (m + asc) * 2), ch, font=f2, fill=255, anchor="ls")
            x += f.getlength(ch) + esp
    else:
        d.text((m * 2, (m + asc) * 2), txt, font=f2, fill=255, anchor="ls")
    a = np.asarray(im.resize((w, h), Image.BOX), np.float32) / 255
    s = np.clip(flou(np.roll(a, 3, 0), 4) * 1.0 + flou(np.roll(a, 4, 0), 15) * .95, 0, 1) * ombre
    A = a + s * (1 - a)
    rgb = np.broadcast_to(np.float32(c), (h, w, 3)) * (a / np.maximum(A, 1e-4))[..., None]
    return vers8(rgb, A), m, m + asc


def _note(txt, x0, y0, x1, y1, a):
    if JOURNAL is not None and a > .05:
        JOURNAL.append((txt, x0, y0, x1, y1, a))


def ecrire(img, txt, x, y, nom="corps", taille=54, c=(1, 1, 1), op=1.0, esp=0.0, ombre=.75, align=-1, ech=1.0, note=True, rot=0.0):
    """Écrit txt, ligne de base en y ; align -1 gauche, 0 centré, 1 droite. Renvoie la largeur."""
    L = largeur(txt, nom, taille, esp)
    if op <= .004 or not txt:
        return L
    x0 = x if align < 0 else x - L / 2 if align == 0 else x - L
    if A_SEC[0]:
        if note:
            _note(txt, x0, y - taille * .74, x0 + L, y + taille * .22, op)
        return L
    t, m, b = _tex(txt, nom, int(taille), tuple(round(float(v), 3) for v in col(c)), round(esp, 2), ombre)
    if ech == 1.0 and rot == 0:
        N.poser(img, t, [[1, 0, x0 - m], [0, 1, y - b]], op)
    else:
        poser_libre(img, t, x0 + L / 2, y - taille * .34, ech, rot, op, ax=(m + L / 2) / t.shape[1], ay=(b - taille * .34) / t.shape[0])
    if note:
        _note(txt, x0, y - taille * .74, x0 + L, y + taille * .22, op)
    return L


@functools.lru_cache(maxsize=16)
def _pan(x0, y0, x1, y1, doux):
    w, h = 135, 240
    x, y = (np.arange(w) + .5) * 8, (np.arange(h) + .5) * 8
    fx = np.clip((x - x0) / doux + 1, 0, 1) * np.clip((x1 - x) / doux + 1, 0, 1)
    fy = np.clip((y - y0) / doux + 1, 0, 1) * np.clip((y1 - y) / doux + 1, 0, 1)
    f = lambda v: v * v * v * (v * (6 * v - 15) + 10)
    m = (f(fx)[None, :] * f(fy)[:, None]).astype(np.float32)
    return flou(m, 7)


def assombrir(img, x0, y0, x1, y1, op, c=(.015, .012, .025), doux=300):
    """Voile sombre et doux derrière un texte posé sur une image claire."""
    if op > .003 and not A_SEC[0]:
        N.voile(img, _pan(x0, y0, x1, y1, doux), col(c), op)


def _morceaux(ligne):
    """« La *lumière* » -> mots avec leur style (les mots entre astérisques sont en italique dorée)."""
    out, espace = [], True
    for k, m in enumerate(ligne.split("*")):
        for i, mot in enumerate(m.split()):
            colle = bool(out) and i == 0 and not espace and not m[:1].isspace()          # « *mot*, » : pas d'espace
            out.append((mot, k % 2 == 1, colle))
        if m:
            espace = m[-1:].isspace()
    return out


class Carton:
    """Titre de plan : filet doré + étiquette, une à trois lignes, référence. Apparition mot à mot, sortie en fondu."""

    def __init__(self, t0, t1, lignes, etiquette="", ref="", accent=OR, taille=92, y=402, max_l=800, voile=.42, x=GAUCHE, c_voile=(.015, .012, .025),
                 encre=None, retard=0.0, bande=False):
        """retard : secondes entre l'étiquette (avec la référence) et les mots du titre, pour qu'une référence reste lisible assez longtemps.
        bande : voile sur toute la largeur, pour un ciel clair où le bord droit d'un voile se verrait."""
        self.retard = retard
        self.t0, self.t1, self.lignes, self.et, self.ref = t0, t1, [_morceaux(l) for l in lignes], etiquette, ref
        self.accent, self.y, self.voile, self.x, self.cv = col(accent), y, voile, x, c_voile
        # encre = (couleur du texte, couleur d'accent) : texte sombre sans ombre, pour un fond clair (parchemin)
        self.c0, self.c1, self.omb = (IVOIRE, OR_CLAIR, .85) if encre is None else (col(encre[0]), col(encre[1]), 0.0)
        while taille > 44 and max((self._larg(l, taille) for l in self.lignes), default=0) > max_l:
            taille -= 2
        self.taille = taille
        L = max([self._larg(l, taille) for l in self.lignes] + [largeur(ref, "moyen", 31) + 1.6 * len(ref) if ref else 0])
        self.bord = 1700 if bande else max(560, x + L - 90)                       # le voile couvre toute la ligne la plus longue

    @staticmethod
    def _larg(l, taille):
        return sum(largeur(m, "titre_it" if a else "titre", taille) + (taille * (.03 if c else .24) if i else 0) for i, (m, a, c) in enumerate(l))

    def dessiner(self, img, t):
        if t < self.t0 - .05 or t > self.t1:
            return
        s = 1 - pas(self.t1 - .30, self.t1, t)
        u = t - self.t0
        T, y = self.taille, self.y
        n = len(self.lignes)
        bas = y + (30 if self.et else -T * .4) + n * T * 1.10 + (56 if self.ref else 0)
        assombrir(img, -300, y - 20, self.bord, bas - 40, self.voile * pas(-.05, .35, u) * s, self.cv)
        if self.et:
            L = 58 * sortie(u / .5)
            if L > 1:
                m = np.zeros((9, 64, 4), np.uint8)
                m[2:6, 1:int(1 + L)] = np.append((np.clip(self.accent, 0, 1) * 255), 255).astype(np.uint8)
                N.poser(img, m, [[1, 0, self.x], [0, 1, y - 14]], s)
            ecrire(img, self.et, self.x + 74, y, "fin", 30, self.accent, sat((u - .10) / .3) * s, 5.0, .75 if self.omb else 0)
        yy = y + (T * 1.02 + 18 if self.et else T * .34)
        k = 0
        for l in self.lignes:
            x = self.x - T * .02
            for i, (mot, acc, colle) in enumerate(l):
                v = sortie((u - self.retard - .12 - .075 * k) / .45)
                nom = "titre_it" if acc else "titre"
                x += T * (.03 if colle else .24) if i else 0
                x += ecrire(img, mot, x, yy + 30 * (1 - v), nom, T, self.c1 if acc else self.c0, min(v * 1.2, 1) * s, 0, self.omb)
                k += 1
            yy += T * 1.08
        if self.ref:
            ecrire(img, self.ref, self.x, yy - T * .34, "moyen", 34, IVOIRE if self.omb else self.c0, sat((u - (.12 if self.retard else .45)) / .35) * .95 * s, 1.6, .9 if self.omb else 0)


def sens_du_mot(img, t, sens, origine, x=GAUCHE, y=1050, clair="6A4526", fort="8A2F0C", ecart=66):
    """Sens d'un mot ancien, côte à côte : (étiquette, texte, instant, principal ?). Un trait d'encre part du mot (origine) vers chacun.
    Le sens principal est plus grand et plus coloré ; aucun n'est barré ni effacé : les deux traductions restent valables."""
    for et, txt, ts, principal in sens:
        nom, T, c = ("titre", 82, fort) if principal else ("titre_it", 60, "3A2010")
        L = max(largeur(txt, nom, T), largeur(et, "moyen", 27) + 1.2 * len(et))
        if t > ts - .32:
            u, a = sortie((t - ts + .32) / .42), pas(ts - .20, ts + .12, t)
            x0, y0 = origine
            x1, y1 = x + min(L * .30, 90), y - 92
            d = Dessin(W, 140)
            P = [(x0 + (x1 - x0) * (q * q * (3 - 2 * q)), y0 + (y1 - y0) * q - (y0 - 20)) for q in np.linspace(0, max(u, .02), 24)]
            d.ligne(P).trait(5.0 if principal else 2.6)
            m = d.alpha()
            tex = np.zeros((*m.shape, 4), np.uint8)
            cc = np.clip(col(fort if principal else clair), 0, 1)
            tex[..., :3], tex[..., 3] = (m[..., None] * cc * 255), m * 255
            N.poser(img, tex, [[1, 0, 0], [0, 1, y0 - 20]], .9)
            if a > .01:
                ecrire(img, et, x, y - 63, "moyen", 27, col(clair), a, 1.2, 0)
                ecrire(img, txt, x, y + (4 if principal else 0) + 14 * (1 - sortie((t - ts + .20) / .35)), nom, T, col(c), a, 0, 0)
        x += L + ecart


class SousTitres:
    """Sous-titres de documentaire : deux lignes au plus, casse normale, le mot prononcé s'éclaire."""

    def __init__(self, chrono, narration, t0=.30, y=1190, taille=52, max_l=650, accent=OR_CLAIR, x=GAUCHE):
        self.y, self.taille, self.accent, self.x = y, taille, col(accent), x
        jetons = []
        for bloc in re.split(r"\n\s*\n", narration.strip()):
            for m in bloc.split():
                if re.search(r"\w", m):
                    jetons.append([m, False])
                elif jetons:
                    jetons[-1][0] += "\u00a0" + m
            jetons[-1][1] = True
        mots = chrono["mots"]
        if len(jetons) != len(mots):
            jetons = [[m["t"], False] for m in mots]
        self.blocs, cour = [], []
        for (txt, fin), m in zip(jetons, mots):
            cour.append(dict(t=txt, s=m["s"] + t0, e=m["e"] + t0))
            long_ = self._lignes([c["t"] for c in cour], max_l)
            suivant_trop = len(long_) > 2
            if suivant_trop:
                d = cour.pop()
                self.blocs.append(cour)
                cour = [d]
            if fin or re.search(r"[.?!:]$", txt.replace("\u00a0", "")) or (txt.endswith(",") and len(cour) >= 4):
                self.blocs.append(cour)
                cour = []
        if cour:
            self.blocs.append(cour)
        self.mep = []
        for i, b in enumerate(self.blocs):
            l = self._lignes([c["t"] for c in b], max_l)
            fin = self.blocs[i + 1][0]["s"] - .02 if i + 1 < len(self.blocs) else b[-1]["e"] + .6
            self.mep.append((b[0]["s"] - .05, min(fin, b[-1]["e"] + .55), b, l))

    def _lignes(self, mots, max_l):
        """Coupe équilibrée ; renvoie la liste des nombres de mots par ligne."""
        esp = largeur(" ", "corps", self.taille)
        w = [largeur(m, "corps", self.taille) for m in mots]
        L = lambda a, b: sum(w[a:b]) + esp * (b - a - 1)
        n = len(mots)
        if L(0, n) <= max_l:
            return [n]
        m = [(max(L(0, k), L(k, n)) + (60 if len(mots[k - 1]) <= 3 else 0), k) for k in range(1, n) if max(L(0, k), L(k, n)) <= max_l]
        if m:
            k = min(m)[1]
            return [k, n - k]
        return [1, 1, 1]

    def dessiner(self, img, t, op=1.0, voile=(.015, .012, .025), force=.60, encre=None):
        for a, b, mots, lignes in self.mep:
            if a <= t < b:
                f = pas(a, a + .10, t) * (1 - pas(b - .08, b, t)) * op
                T = self.taille
                y = self.y - (len(lignes) - 1) * T * 1.20
                if force > 0:
                    i, L = 0, 0
                    for n in lignes:
                        L, i = max(L, largeur(" ".join(m["t"] for m in mots[i:i + n]), "corps", T)), i + n
                    assombrir(img, -200, y - T * .3, max(600, self.x + L + 10), self.y - 6, force * f, voile, doux=230)
                c0, c1, om = ((.97, .97, .95), self.accent, .95) if encre is None else (col(encre[0]), col(encre[1]), 0.0)
                i = 0
                for n in lignes:
                    x = self.x
                    for m in mots[i:i + n]:
                        act = pas(m["s"] - .04, m["s"] + .05, t) * (1 - pas(m["e"] + .02, m["e"] + .22, t))
                        dit = pas(m["s"] - .05, m["s"] + .05, t)
                        ecrire(img, m["t"], x, y, "corps", T, c0, f * mix(.62, 1, dit) * (1 - act), 0, om, note=False)
                        if act > .01:
                            ecrire(img, m["t"], x, y, "corps", T, c1, f * act, 0, om, note=False)
                        _note(m["t"], x, y - T * .74, x + largeur(m["t"], "corps", T), y + T * .22, f)
                        x += largeur(m["t"] + " ", "corps", T)
                    y += T * 1.20
                    i += n
                return


class Repere:
    """Repère discret en haut à gauche : série, épisode, chapitres."""

    def __init__(self, serie, numero, chapitres):
        self.serie, self.num, self.ch = serie, numero, chapitres            # chapitres : [(nom, t0, t1), …]

    def dessiner(self, img, t, op=1.0, encre=None):
        if op <= .004:
            return
        if encre is None:
            assombrir(img, -200, 262, 420, 292, .34 * op, doux=220)
        L = ecrire(img, self.serie, GAUCHE, 271, "fin", 24, (.95, .93, .88) if encre is None else col(encre[0]), .86 * op, 3.2, .9 if encre is None else 0)
        ecrire(img, f"ÉP. {self.num}", GAUCHE + L + 20, 271, "fin", 24, OR if encre is None else col(encre[1]), .95 * op, 3.0, .9 if encre is None else 0)
        x = GAUCHE
        d = _barre()
        for nom, a, b in self.ch:
            u = sat((t - a) / max(b - a, .1))
            N.poser(img, d[0], [[1, 0, x], [0, 1, 288]], .55 * op)
            if u > 0:
                N.poser(img, d[1][:, :max(int(70 * u), 2)], [[1, 0, x], [0, 1, 288]], op)
            x += 78
        for nom, a, b in self.ch:
            v = pas(a, a + .3, t) * (1 - pas(b - .25, b, t))
            if v > .01:
                ecrire(img, nom, x + 12, 301, "fin", 22, OR_CLAIR if encre is None else col(encre[1]), v * op, 3.0, .9 if encre is None else 0)


@functools.lru_cache(maxsize=1)
def _barre():
    out = []
    for c in ((.75, .75, .80), OR):
        m = np.zeros((10, 70, 4), np.uint8)
        m[3:7, 1:-1] = np.append(np.float32(c) * 255, 255).astype(np.uint8)
        out.append(m)
    return out


class Carnet:
    """Carnet de voyage (format « documentaire », décembre 2026) : la série en petit, et dessous le chemin du voyage. Une petite lanterne avance
    le long du chemin ; chaque escale est un chapitre. La lanterne s'éteint et se rallume avec celle du récit."""
    L = 372                                                             # longueur du chemin, en pixels

    def __init__(self, serie, numero, chapitres, duree, eteinte, rallumee):
        self.serie, self.num, self.ch, self.d, self.t0, self.t1 = serie, numero, chapitres, duree, eteinte, rallumee
        u = np.linspace(0, 1, 160)
        self.u = u
        self.px, self.py = GAUCHE + self.L * u, 303 + 5.5 * np.sin(u * 21) * np.sin(math.pi * u) ** .5
        d = Dessin(30, 42)
        c = d.c
        c.move_to(9, 13); c.line_to(21, 13); c.line_to(24, 33); c.line_to(6, 33); c.close_path()
        d.plein()
        c.rectangle(5, 33, 20, 4)
        c.rectangle(10, 9, 10, 4)
        d.plein()
        d.rond(15, 5, 3.6).trait(1.8)
        self.lant = [decoupe(d.alpha(), a, b, ombre=(0, 2, 3, .6), relief=.1, grain=0) for a, b in (("FFE9A8", "F2A83A"), ("7A86A8", "4A5678"))]

    def place(self, t):
        u = sat(t / self.d)
        return float(np.interp(u, self.u, self.px)), float(np.interp(u, self.u, self.py))

    def dessiner(self, img, t, op=1.0, encre=None):
        if op <= .004:
            return
        if encre is None:
            assombrir(img, -200, 262, 520, 300, .36 * op, doux=220)
        om = .9 if encre is None else 0
        L = ecrire(img, self.serie, GAUCHE, 268, "fin", 23, (.95, .93, .88) if encre is None else col(encre[0]), .84 * op, 3.0, om)
        ecrire(img, f"ÉP. {self.num}", GAUCHE + L + 18, 268, "fin", 23, OR if encre is None else col(encre[1]), .95 * op, 2.8, om)
        if A_SEC[0]:
            return
        u = sat(t / self.d)
        pts = []
        for k in range(0, 160, 4):                                      # pointillé : à venir en gris, parcouru en or
            fait = self.u[k] <= u
            c = (OR if encre is None else col(encre[1])) if fait else col("B8B8C4") if encre is None else col("8A6A44")
            pts.append([self.px[k], self.py[k], 2.1 if fait else 1.6, *c, (.95 if fait else .50) * op])
        for _, a, b in self.ch:                                         # escales
            v = sat(a / self.d)
            fait = v <= u + 1e-3
            c = (OR_CLAIR if encre is None else col(encre[1])) if fait else col("C8C8D2") if encre is None else col("8A6A44")
            pts.append([float(np.interp(v, self.u, self.px)), float(np.interp(v, self.u, self.py)), 5.2, *c, (1 if fait else .6) * op])
        N.semer(img, np.float32(pts), 2)
        x, y = self.place(t)
        e = pas(self.t0, self.t0 + .3, t) * (1 - pas(self.t1, self.t1 + .4, t))      # 0 allumée, 1 éteinte
        if e < 1:
            from .base import halo
            halo(img, x, y - 8, 34 * (1 + .08 * math.sin(t * 9)), "FFC85A", .95 * (1 - e) * op)
        for q, a in ((0, 1 - e), (1, e)):
            if a > .01:
                poser_libre(img, self.lant[q], x, y - 13, .92, .07 * math.sin(t * 2.2), a * op, ax=.5, ay=.12)


def legende(img, t, t0, t1, haut, bas="", y=1008, x=GAUCHE, accent=OR, voile=.54, encre=None, taille=36):
    """Légende de documentaire (bandeau de bas d'image) : un filet, un nom, une précision facultative. Entre les titres et les sous-titres (y 960 à 1040) ; dans un
    film sans texte fixe, plus bas (y = 1196) et sous un voile léger. encre = (texte, filet) : sur un fond clair, sans voile ni ombre."""
    a = pas(t0, t0 + .45, t) * (1 - pas(t1 - .35, t1, t))
    if a <= .01:
        return
    u = sortie((t - t0) / .6)
    c, f, omb = (IVOIRE, accent, .9) if encre is None else (col(encre[0]), encre[1], 0)
    L = max(largeur(haut, "corps", taille), largeur(bas, "moyen", min(taille, 33)) if bas else 0)
    if encre is None:
        assombrir(img, -200, y - 60, x + L - 40, y + 20, voile * a, doux=230)
    if not A_SEC[0]:
        m = np.zeros((84, 7, 4), np.uint8)
        h = max(int((78 if bas else 42) * u), 2)
        m[3:3 + h, 1:6] = np.append(np.clip(col(f), 0, 1) * 255, 255).astype(np.uint8)
        N.poser(img, m, [[1, 0, x], [0, 1, y - 46]], a)
    dx = 22 + 16 * (1 - u)
    ecrire(img, haut, x + dx, y - 14, "corps", taille, c, a, .2, omb)
    if bas:
        ecrire(img, bas, x + dx, y + 29, "moyen", min(taille, 33), c, a, .2, omb)


class CompteurJours:
    """Rosace des jours. mode « suite » : les pétales s'allument l'un après l'autre (récit jour par jour) ;
    mode « ensemble » : tous s'allument d'un coup (jours cités en bloc)."""

    def __init__(self, n=7, x=868, y=352, r=70, mode="suite", accent=OR):
        self.n, self.x, self.y, self.r, self.mode, self.accent = n, x, y, r, mode, col(accent)
        w = 2 * r + 40
        self.eteint, self.allume = [], []
        for k in range(n):
            for coul, liste in ((("38405C", "20263C"), self.eteint), ((np.clip(self.accent * 1.12, 0, 1), self.accent * .82), self.allume)):
                d = Dessin(w, w)
                a = -math.pi / 2 + TAU * k / n
                m = math.pi / n * .84
                P = lambda rr, b: (w / 2 + rr * r * math.cos(b), w / 2 + rr * r * math.sin(b))
                d.c.move_to(*P(.56, a - m * .92))
                d.c.curve_to(*P(.76, a - m * 1.10), *P(.90, a - m * .72), *P(1.06, a))
                d.c.curve_to(*P(.90, a + m * .72), *P(.76, a + m * 1.10), *P(.56, a + m * .92))
                d.c.curve_to(*P(.535, a + m * .4), *P(.535, a - m * .4), *P(.56, a - m * .92))
                d.c.close_path()
                d.plein()
                liste.append(decoupe(d.alpha(), coul[0], coul[1], bord=("FFF0C8", .35, 1.5), ombre=(0, 3, 5, .5)))

    def dessiner(self, img, t, jours, op=1.0, texte=None):
        """jours : [(numéro 1..n, instant d'allumage), …]."""
        if op <= .004:
            return
        assombrir(img, self.x - 20, self.y - 20, self.x + 20, self.y + 20, .42 * op, doux=190)
        dernier, td = 0, -9
        for k in range(self.n if not A_SEC[0] else 0):
            poser_libre(img, self.eteint[k], self.x, self.y, 1, 0, .80 * op)
        for j, tj in jours:
            if t >= tj:
                v = t - tj
                if A_SEC[0]:
                    dernier, td = (j, tj) if tj >= td else (dernier, td)
                    continue
                poser_libre(img, self.allume[j - 1], self.x, self.y, mix(1.35, 1, sortie(v / .4)), 0, min(v / .12, 1) * op)
                if v < .5:
                    poser_libre(img, self.allume[j - 1], self.x, self.y, 1 + v * .9, 0, (1 - v / .5) * .5 * op, mode=1)
                if tj >= td:
                    dernier, td = j, tj
        s = texte if texte is not None else (str(dernier) if dernier else "")
        if s:
            v = t - td
            ecrire(img, s, self.x, self.y + 19, "titre", 54, IVOIRE, min(v / .15, 1) * op, 0, .9, 0, ech=1 + .45 * (1 - sortie(v / .35)))


def audit_zones(journal):
    """Problèmes de zones sûres et de chevauchements dans une liste (texte, x0, y0, x1, y1, op)."""
    pb = []
    for (s, x0, y0, x1, y1, a) in journal:
        pq = []
        if y0 < HAUT:
            pq.append("haut")
        if y1 > BAS:
            pq.append("bas")
        if x0 < GAUCHE - 4:
            pq.append("gauche")
        if x1 > DROITE:
            pq.append("droite")
        elif y1 > 840 and x1 > DROITE_BAS + 4:
            pq.append("boutons à droite")
        if pq:
            pb.append((s, "/".join(pq)))
    for i, a in enumerate(journal):
        for b in journal[i + 1:]:
            if a[5] < .45 or b[5] < .45:
                continue
            ix, iy = min(a[3], b[3]) - max(a[1], b[1]), min(a[4], b[4]) - max(a[2], b[2])
            if ix > 6 and iy > 8:
                pb.append((a[0], f"chevauchement avec {b[0]!r}"))
    return pb
