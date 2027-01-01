# -*- coding: utf-8 -*-
"""La ménagerie de « Vrai ou faux ? » : animaux, personnages, décors et accessoires déjà dessinés, prêts à rejouer (depuis le 01/01/2027, épisode du froid).

À importer dans un film.py :  from film.menagerie import *
  Animaux      rouge_gorge(R) -> (corps, tête, pivot…), phoque(L), Goelands(n).poser, Baleine(L).texture(t), Manchot(habille).poser (+ .souffle : buée), Scinque(L).poser (lézard à langue bleue, cœur et vaisseaux en transparence),
               TeteScinque().poser (gros plan, langue), crocodile(L), dinosaure(h) -> (corps, cou, pivot) ; et faune.py (Animal, Vol, oiseau, poisson), vie.py (Nageur, Tortue, Meduses, Papillons)
  Gens         humain(h, lance, …) ancêtre de dos, main_index(w, h) -> (manche, peau), empreinte_main(h) ; et marmiton.py, troupe.py (Savant) pour des personnages de face
  Glace, neige neige_sur(alpha) (neige sur les arêtes d'un objet), glace_facettes(w, h, polygone, haut, bas) (glace ou roche en facettes), floe, iceberg, stalactites, cristaux, ecume
  Décors       Outback(graine, horizon).fond (désert rouge, de l'aube au plein soleil), rocher_plat, banc_de_parc, reverbere, branche_baies, disque (soleil, astre)
  Objets       thermometre() + poser_thermo(img, T, x, y, ech, niveau), cabine_ascenseur, cadran_froid, Volets(texte, arrêts).poser (afficheur de gare), pioche, rondelle_citron, feuille_menthe
  Outils       papier_(w, h, dessin, haut, bas, …) pièce de papier, alpha_(w, h, dessin) masque seul, melange_papier(a, b, u), courbe_lisse(points), teinte_sang(f), coins_sombres(img, force), cairo_rgb, aire(polygone)
Modèle d'emploi : episodes/024-chaudfroid/film.py. Un dessin repris d'un épisode passé se transforme (taille, lumière, couleur, geste) ; un nouvel animal ou objet qui resservira s'ajoute ici, avec une phrase de description."""
import functools
import math

import numpy as np

from . import decors as D
from . import faune as F
from . import nature as V
from . import noyau as N
from . import quiz as Q
from . import vie as K
from .base import *  # noqa: F401,F403
from .plans import bande

SEC = dict(bord=None, ombre=None, relief=0, grain=0)                # accessoire sans épaisseur : un trait, un reflet


def melange_papier(a, b, u):
    """Fondu entre deux textures de même taille."""
    return mix(np.float32(col(a)), np.float32(col(b)), u)


def papier_(w, h, fn, a, b=None, **o):
    """Pièce de papier : fn dessine dans un cadre w x h."""
    d = Dessin(int(w), int(h))
    fn(d)
    return decoupe(d.alpha(), a, b, **{**dict(bord=("FFFFFF", .5, 2.5), ombre=(0, 5, 8, .42), relief=.22), **o})


def alpha_(w, h, fn):
    """Masque (0 à 1) de ce que dessine fn dans un cadre w x h."""
    d = Dessin(int(w), int(h))
    fn(d)
    return d.alpha()


def cairo_rgb(w, h):
    """Surface cairo en couleurs pleines -> (contexte, fonction qui rend le tableau)."""
    d = Dessin(w, h)
    d.c.set_source_rgba(0, 0, 0, 1)
    d.c.paint()
    d.c.set_antialias(1)
    return d


@functools.lru_cache(maxsize=1)
def _coins():
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    r = np.hypot((x - W / 16) / (W / 16) * .82, (y - H / 16) / (H / 16) * .86)
    return np.clip((r - .58) / .62, 0, 1) ** 1.6


def coins_sombres(img, f=.42):
    """Coins assombris : le regard reste au centre."""
    N.voile(img, _coins(), (.02, .03, .08), f)


def neige_sur(alpha, ep=22, graine=1, seuil=.5):
    """Neige posée sur les arêtes hautes d'un masque : une couche bosselée qui suit le bord du dessus."""
    h, w = alpha.shape
    m = np.zeros((h, w), np.float32)
    r = V.bruit1(w, graine, 9.0, 4)
    e = ep * (.62 + .55 * (r - r.min()) / max(np.ptp(r), 1e-6))
    b = alpha > seuil
    haut = np.where(b.any(0), b.argmax(0), -1)
    yy = np.arange(h)[:, None]
    c = (haut >= 0)[None, :]
    m = (np.clip(yy - (haut[None, :] - e[None, :] * .72), 0, 1) * np.clip((haut[None, :] + e[None, :] * .34) - yy, 0, 1) * c).astype(np.float32)
    return flou(m, 1.0)


def thermometre(h=300, l=64, c="E8402E"):
    """Petit thermomètre de jardin : (plaque, colonne pleine, y du haut et du bas de l'échelle). La colonne se coupe au niveau voulu."""
    w = l + 50
    d = Dessin(w, h)
    r = l * .30
    d.ligne([(25 + r, 16), (w - 25 - r, 16), (w - 25, 16 + r), (w - 25, h - 20 - r), (w - 25 - r, h - 20), (25 + r, h - 20), (25, h - 20 - r), (25, 16 + r)], True).plein(True)
    d.trait(8)
    p = decoupe(d.alpha(), "FFFDF4", "DCE6F0", bord=("FFFFFF", .9, 3), ombre=(0, 7, 11, .6), relief=.2)
    d = Dessin(w, h)
    x, y0, y1 = w / 2, 44, h - 62
    for k in range(11):
        y = y0 + (y1 - y0) * k / 10
        d.ligne([(x + 13, y), (x + (28 if k % 5 == 0 else 21), y)]).trait(3 if k % 5 == 0 else 2)
    p = Q.sur(p, decoupe(d.alpha(), "32405C", ombre=None, relief=0, grain=0))
    d = Dessin(w, h)
    d.ligne([(x, y0 - 8), (x, y1 + 10)]).trait(17)
    d.rond(x, y1 + 22, 17).plein()
    p = Q.sur(p, decoupe(d.alpha(), "C9D8E6", "B4C6D8", bord=("FFFFFF", .8, 2), ombre=None, relief=.15, grain=0))
    d = Dessin(w, h)
    d.ligne([(x, y0 - 6), (x, y1 + 14)]).trait(9)
    d.rond(x, y1 + 22, 13).plein()
    return p, decoupe(d.alpha(), c, melange(c, "5A0A10", .35), bord=("FFD0C0", .8, 2), ombre=None, relief=.2, grain=0), y0, y1


def poser_thermo(img, T, x, y, ech, niv, rot=0.0, op=1.0, lueur=0.0, c="FFB08A"):
    """Thermomètre centré en (x, y), colonne au niveau niv (0 à 1) ; renvoie la position du niveau à l'écran."""
    p, q, y0, y1 = T
    h, w = p.shape[:2]
    yn = y1 + (y0 - y1) * niv
    if lueur > .01:
        halo(img, x, y, 230 * ech, c, lueur)
    poser_libre(img, p, x, y, ech, rot, op)
    k = int(round(yn))
    t = q[k:].copy()
    cs, sn = math.cos(rot), math.sin(rot)
    dy = (k - h / 2) * ech
    poser_libre(img, t, x - sn * dy, y + cs * dy, ech, rot, op, ay=0)
    dy = (yn - h / 2) * ech
    return x - sn * dy, y + cs * dy


def volute(d, x, y, r, a0, s):
    """Volute de fonte, au trait."""
    P_ = [(x + s * (r * (1 - q / 26)) * math.cos(a0 + q * .33), y + (r * (1 - q / 26)) * math.sin(a0 + q * .33)) for q in range(22)]
    d.courbe(P_).trait(11)


def banc_de_parc():
    """Banc public vu de face : flancs et bras de fonte, lattes de bois (textures séparées, même cadre 1000 x 640) et neige."""
    w, h = 1000, 640

    def fonte(d):
        for s in (-1, 1):
            x = 500 + s * 372
            d.courbe([(x + s * 8, 92), (x + s * 20, 210), (x + s * 2, 330), (x + s * 26, 430), (x + s * 8, 590)]).trait(30)                       # montant arrière et pied
            d.courbe([(x - s * 40, 590), (x - s * 66, 470), (x - s * 52, 402)]).trait(26)                                                         # pied avant
            d.courbe([(x + s * 6, 262), (x - s * 46, 250), (x - s * 92, 268), (x - s * 104, 312), (x - s * 74, 330)]).trait(24)                     # accoudoir en crosse
            d.courbe([(x - s * 62, 330), (x - s * 70, 372), (x - s * 50, 404)]).trait(18)
            for (cx, cy, r, a) in ((x - s * 24, 490, 40, .4), (x - s * 22, 352, 26, 2.2)):
                volute(d, cx, cy, r, a, s)
            d.rond(x + s * 8, 84, 22).plein()
            d.ligne([(x - s * 74, 594), (x + s * 34, 594)]).trait(20)
        d.ligne([(160, 470), (840, 470)]).trait(13)

    def lattes(d):
        for y, b in ((126, 46), (190, 46), (254, 46)):
            d.ligne([(118, y - b / 2), (882, y - b / 2 - 3), (884, y + b / 2), (116, y + b / 2 + 2)], True).plein()
        for y, b, e in ((380, 40, 0), (424, 44, 16)):
            d.ligne([(112 - e, y - b / 2), (888 + e, y - b / 2), (894 + e, y + b / 2), (106 - e, y + b / 2)], True).plein()

    def une(fn, a, b, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **o), d.alpha()
    bois, ab = une(lattes, "C98450", "8A4E28", bord=("FFE3B4", .8, 4), ombre=(0, 10, 14, .55), relief=.25, grain=.09)
    d = Dessin(w, h)
    r = np.random.default_rng(4)
    for y in (126, 190, 254, 380, 424):
        for k in range(4):
            y_ = y - 14 + 9 * k
            d.courbe([(x, y_ + 2.5 * math.sin(x * .016 + r.uniform(0, 6))) for x in range(110, 900, 60)]).trait(1.6)
        d.rond(r.uniform(250, 750), y + r.uniform(-6, 6), 7, 4).trait(1.8)
    bois = Q.sur(bois, decoupe(d.alpha() * ab, "5E3216", ombre=None, relief=0, grain=0, opaque=.55))
    fer, af = une(fonte, "62718C", "252D40", bord=("DCEBFF", .9, 4), ombre=(0, 8, 12, .55), relief=.35, grain=.06)
    d = Dessin(w, h)
    for s in (-1, 1):
        for y in (126, 190, 254, 402):
            d.rond(500 + s * 366, y, 7).plein()
    fer = Q.sur(fer, decoupe(d.alpha(), "C8D6EC", "7E8CA8", ombre=(0, 2, 3, .5), relief=.2, grain=0))
    am = np.maximum(ab, af)
    return bois, fer, ab, af, decoupe(np.maximum(neige_sur(ab, 26, 3), neige_sur(af, 24, 5)), "FFFFFF", "C9DCF4", bord=("FFFFFF", .6, 3), ombre=(0, 4, 7, .30), relief=.14, grain=.03), am


def rouge_gorge(R=64):
    """Rouge-gorge : corps et tête séparés, pour qu'il regarde autour de lui."""
    w, h = 4 * R, 4 * R
    cx, cy = 2 * R, 2.3 * R
    d = Dessin(w, h)
    d.ligne([(cx - 12, cy + .8 * R), (cx - 18, cy + 1.45 * R)]).trait(5)
    d.ligne([(cx + 12, cy + .8 * R), (cx + 8, cy + 1.45 * R)]).trait(5)
    pat = decoupe(d.alpha(), "6A4630", ombre=None, relief=0, grain=0)
    d = Dessin(w, h)
    d.courbe([(cx - .5 * R, cy - .9 * R), (cx + .55 * R, cy - .75 * R), (cx + 1.0 * R, cy + .15 * R), (cx + .45 * R, cy + .95 * R), (cx - .55 * R, cy + .9 * R), (cx - .95 * R, cy + .1 * R)], True, .9).plein()
    d.courbe([(cx + .7 * R, cy + .2 * R), (cx + 1.85 * R, cy + .55 * R), (cx + 1.8 * R, cy + .85 * R), (cx + .5 * R, cy + .7 * R)], True, .4).plein()
    c = decoupe(d.alpha(), "9A7650", "5E4430", bord=("F2D9B0", .6, 3), ombre=(0, 6, 9, .45), relief=.2)
    d = Dessin(w, h)
    d.courbe([(cx - .9 * R, cy - .1 * R), (cx - .1 * R, cy - .55 * R), (cx + .05 * R, cy + .25 * R), (cx - .35 * R, cy + .55 * R), (cx - .8 * R, cy + .4 * R)], True, .9).plein()
    c = Q.sur(c, decoupe(d.alpha(), "FF8A44", "D8541E", bord=("FFD9A8", .5, 2), ombre=None, relief=.15))
    d = Dessin(w, h)
    d.courbe([(cx - .7 * R, cy + .5 * R), (cx + .05 * R, cy + .35 * R), (cx + .1 * R, cy + .85 * R), (cx - .45 * R, cy + .9 * R)], True, .9).plein()
    c = Q.sur(c, decoupe(d.alpha(), "FFF6E6", "D9CDBE", ombre=None, relief=.1))
    d = Dessin(w, h)
    d.courbe([(cx + .0 * R, cy - .35 * R), (cx + .95 * R, cy + .05 * R), (cx + 1.2 * R, cy + .5 * R), (cx + .25 * R, cy + .45 * R)], True, .8).plein()
    c = Q.sur(c, decoupe(d.alpha(), "86623E", "4C3424", bord=("E8CFA4", .6, 2), ombre=(0, 3, 5, .4), relief=.2))
    t = Dessin(w, h)
    t.rond(2 * R, 2 * R, .66 * R, .60 * R).plein()
    te = decoupe(t.alpha(), "9A7650", "6E5038", bord=("F2D9B0", .6, 3), ombre=(0, 4, 6, .35), relief=.2)
    t = Dessin(w, h)
    t.courbe([(1.38 * R, 1.95 * R), (1.75 * R, 1.62 * R), (2.05 * R, 1.95 * R), (1.95 * R, 2.5 * R), (1.5 * R, 2.45 * R)], True, .9).plein()
    te = Q.sur(te, decoupe(t.alpha(), "FF8A44", "E0602A", ombre=None, relief=.1))
    t = Dessin(w, h)
    t.ligne([(1.42 * R, 1.88 * R), (1.02 * R, 2.02 * R), (1.42 * R, 2.10 * R)], True).plein()
    te = Q.sur(te, decoupe(t.alpha(), "4A3A34", ombre=None, relief=0, grain=0))
    t = Dessin(w, h)
    t.rond(1.78 * R, 1.84 * R, .115 * R).plein()
    te = Q.sur(te, decoupe(t.alpha(), "140C0C", ombre=None, relief=0, grain=0))
    t = Dessin(w, h)
    t.rond(1.745 * R, 1.80 * R, .04 * R).plein()
    te = Q.sur(te, decoupe(t.alpha(), "FFFFFF", ombre=None, relief=0, grain=0))
    return Q.sur(pat, c), te


def _masque_toit(w, h, x):
    d = Dessin(w, h)
    d.ligne([(x - 54, 62), (x + 54, 62), (x + 34, 30), (x - 34, 30)], True).plein()
    return d.alpha()


def reverbere(h=760):
    """Réverbère de parc, enneigé : (texture, lanterne)."""
    w = 220
    d = Dessin(w, h)
    x = w / 2
    d.ligne([(x, 170), (x, h - 16)]).trait(15)
    d.ligne([(x, h - 120), (x, h - 16)]).trait(28)
    d.rond(x, h - 130, 20, 12).plein()
    d.rond(x, 196, 17, 11).plein()
    d.ligne([(x - 52, 60), (x + 52, 60), (x + 34, 30), (x - 34, 30)], True).plein()
    d.ligne([(x - 40, 168), (x + 40, 168), (x + 30, 182), (x - 30, 182)], True).plein()
    d.ligne([(x, 30), (x, 12)]).trait(8)
    for s in (-1, 1):
        d.ligne([(x + s * 46, 60), (x + s * 34, 168)]).trait(6)
    fer = decoupe(d.alpha(), "3E4A66", "161D30", bord=("CFE0FF", .8, 3), ombre=(0, 8, 12, .5), relief=.3)
    d = Dessin(w, h)
    d.ligne([(x - 44, 62), (x + 44, 62), (x + 33, 166), (x - 33, 166)], True).plein()
    v = decoupe(d.alpha(), "FFF1C4", "FFC061", ombre=None, relief=.05)
    return Q.sur(v, fer), neige_sur(d.alpha() * 0 + _masque_toit(w, h, x), 16, 2)


def branche_baies(graine=1, w=1000, h=900):
    """Arbuste à baies rouges, chargé de neige."""
    r = np.random.default_rng(graine)
    d, b = Dessin(w, h), Dessin(w, h)

    def br(x, y, a, L, e):
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        d.courbe([(x, y), ((x + x2) / 2 + r.uniform(-8, 8), (y + y2) / 2 + r.uniform(-8, 8)), (x2, y2)]).trait(e)
        if L > 46:
            for s in (-1, 1):
                br(x2, y2, a + s * r.uniform(.25, .62), L * r.uniform(.60, .80), e * .68)
        for q in range(2):
            u = r.uniform(.3, 1)
            b.rond(x + (x2 - x) * u + r.uniform(-16, 16), y + (y2 - y) * u + r.uniform(-16, 16), r.uniform(7.5, 11)).plein()
    for a in (-2.0, -1.55, -1.15, -.85):
        br(w * .45, h - 14, a, 165, 12)
    t = decoupe(d.alpha(), "6A4A4A", "3A2430", bord=("E8D0D0", .5, 2), ombre=(0, 5, 8, .4))
    n = decoupe(np.clip(neige_sur(d.alpha(), 12, 3) * 1.0, 0, 1), "FFFFFF", "D4E4FA", ombre=None, relief=.1)
    return Q.sur(Q.sur(t, decoupe(b.alpha(), "F2523F", "A81C22", bord=("FFD9D0", .9, 3), ombre=(0, 3, 4, .5), relief=.3)), n)


def pas_oiseau():
    """Trace de patte d'oiseau dans la neige (masque)."""
    d = Dessin(60, 60)
    for a in (-.55, 0, .55):
        d.ligne([(30, 40), (30 + 26 * math.sin(a), 40 - 26 * math.cos(a))]).trait(4)
    d.ligne([(30, 40), (30, 54)]).trait(4)
    return decoupe(d.alpha(), "6E8CC6", ombre=None, relief=0, grain=0, opaque=.8)


def empreinte_main(h=520):
    """Empreinte d'une main ouverte, vue de face (masque doux)."""
    w = int(h * .92)
    d = Dessin(w, h)
    s = h / 520
    d.courbe([(150 * s, 300 * s), (238 * s, 276 * s), (322 * s, 300 * s), (338 * s, 400 * s), (290 * s, 486 * s), (190 * s, 490 * s), (136 * s, 410 * s)], True, .8).plein()
    for x, y, a, L, e in ((168, 300, -.20, 170, 52), (222, 282, -.05, 205, 54), (278, 284, .09, 190, 52), (326, 306, .26, 142, 46)):
        d.ligne([(x * s, y * s), ((x + L * math.sin(a)) * s, (y - L * math.cos(a)) * s)]).trait(e * s)
    d.ligne([(160 * s, 430 * s), (62 * s, 330 * s)]).trait(54 * s)
    return d.alpha()


def main_index(w=560, h=1280):
    """Main gantée d'un pull de laine, l'index tendu vers le bas, ongle visible. Renvoie (manche, peau) : la peau peut bleuir sans la laine. Le bout du doigt est en (190, h - 40)."""
    y0 = h - 40

    def une(fn, a, b=None, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **{**dict(bord=("FFF0DC", .75, 4), ombre=(0, 8, 13, .45), relief=.28), **o})
    sec = dict(bord=None, ombre=None, relief=0, grain=0)
    c0, c1 = "F8C8A2", "E49A72"
    pouce = une(lambda d: d.courbe([(132, y0 - 640), (80, y0 - 590), (48, y0 - 500), (52, y0 - 424), (88, y0 - 404), (122, y0 - 440), (150, y0 - 540)], True, .9).plein(), c0, c1)
    plies = None
    for x, l, bas in ((452, 82, 424), (374, 90, 392), (290, 92, 380)):
        f = une(lambda d: d.courbe([(x - l / 2, y0 - 640), (x - l / 2 - 2, y0 - bas - 40), (x - l * .36, y0 - bas), (x, y0 - bas + 12), (x + l * .36, y0 - bas), (x + l / 2 + 2, y0 - bas - 40), (x + l / 2, y0 - 640)], True, .7).plein(), c0, c1)
        plies = f if plies is None else Q.sur(plies, f)
    plies = Q.sur(plies, une(lambda d: [d.courbe([(x - 24, y0 - b_), (x, y0 - b_ + 9), (x + 24, y0 - b_)]).trait(4.5) for x, b_ in ((452, 486), (374, 462), (290, 450))], "C46E4C", **{**sec, "opaque": .6}))
    paume = une(lambda d: d.courbe([(128, y0 - 560), (112, y0 - 690), (134, y0 - 830), (466, y0 - 830), (498, y0 - 690), (492, y0 - 560), (400, y0 - 500), (250, y0 - 490), (150, y0 - 500)], True, .8).plein(), c0, c1)
    index = une(lambda d: d.courbe([(138, y0 - 620), (138, y0 - 430), (136, y0 - 300), (130, y0 - 180), (138, y0 - 66), (190, y0), (242, y0 - 66), (250, y0 - 180), (244, y0 - 300), (242, y0 - 430), (242, y0 - 620)], True, .75).plein(), c0, c1)
    lignes = une(lambda d: [d.courbe([(150, y0 - y_), (190, y0 - y_ + c_), (230, y0 - y_)]).trait(4.5) for y_, c_ in ((196, 9), (212, 7), (392, 10), (408, 7))], "C46E4C", **{**sec, "opaque": .6})
    ongle = une(lambda d: d.courbe([(156, y0 - 104), (164, y0 - 130), (190, y0 - 138), (216, y0 - 130), (224, y0 - 104), (218, y0 - 48), (190, y0 - 30), (162, y0 - 48)], True, .85).plein(), "FFE6DC", "F4B8A8", bord=("FFFFFF", .9, 3), ombre=(0, 2, 3, .3))
    peau = Q.sur(Q.sur(Q.sur(Q.sur(Q.sur(pouce, plies), paume), index), lignes), ongle)
    manche = une(lambda d: d.ligne([(104, -20), (500, -20), (520, y0 - 850), (86, y0 - 850)], True).plein(), "5A8AC0", "2E4E86", bord=("DCEBFF", .6, 4))
    manche = Q.sur(manche, une(lambda d: [d.ligne([(x, yy), (x + 11, yy + 15), (x + 22, yy)]).trait(4) for yy in range(0, int(y0 - 880), 30) for x in range(100, 500, 26)], "BCD4F4", **{**sec, "opaque": .40}))
    poignet = une(lambda d: d.courbe([(78, y0 - 880), (300, y0 - 868), (528, y0 - 880), (522, y0 - 790), (300, y0 - 776), (84, y0 - 790)], True, .4).plein(), "FFF8EC", "D8CDBE", ombre=(0, 9, 12, .5))
    poignet = Q.sur(poignet, une(lambda d: [d.ligne([(x, y0 - 868), (x, y0 - 792)]).trait(5) for x in range(106, 520, 24)], "B8A894", **{**sec, "opaque": .55}))
    return Q.sur(manche, poignet), peau


def _tri(P_, n_int, graine, marge=.0):
    """Triangles d'un polygone : sommets du bord, points intérieurs au hasard, triangulation de Delaunay filtrée."""
    from matplotlib.path import Path
    from scipy.spatial import Delaunay
    r = np.random.default_rng(graine)
    P_ = np.asarray(P_, float)
    Q_ = []
    for a, b in zip(P_, np.roll(P_, -1, 0)):
        n = max(int(np.hypot(*(b - a)) // 90), 1)
        Q_ += [a + (b - a) * k / n for k in range(n)]
    Q_ = np.array(Q_)
    pa = Path(P_)
    x0, y0, x1, y1 = *P_.min(0), *P_.max(0)
    I = []
    while len(I) < n_int:
        q = np.array([r.uniform(x0, x1), r.uniform(y0, y1)])
        if pa.contains_point(q) and (not I or min(np.hypot(*(q - w)) for w in I) > 52) and np.hypot(*(Q_ - q).T).min() > 34:
            I.append(q)
        elif r.uniform() < .002:
            break
    S = np.vstack([Q_, np.array(I).reshape(-1, 2)])
    T = [t for t in Delaunay(S).simplices if pa.contains_point(S[t].mean(0))]
    return S, T


def glace_facettes(w, h, P_, c_haut, c_bas, graine=1, n=60, lum=(-.6, -.8), contraste=.30, bord=("FFFFFF", .9, 4), ombre=(0, 10, 18, .45), y0=None, y1=None):
    """Bloc de glace en facettes de papier : chaque triangle a sa teinte selon son orientation simulée."""
    S, T = _tri(P_, n, graine)
    r = np.random.default_rng(graine + 50)
    im = np.zeros((h, w, 3), np.float32)
    y0 = min(p[1] for p in P_) if y0 is None else y0
    y1 = max(p[1] for p in P_) if y1 is None else y1
    cx = np.mean([p[0] for p in P_])
    rgb = cairo_rgb(w, h)
    for t in T:
        c = S[t].mean(0)
        u = float(np.clip((c[1] - y0) / max(y1 - y0, 1), 0, 1))
        ex = (c[0] - cx) / max(w / 2, 1)
        k = 1 + contraste * (r.uniform(-.7, .7) + .7 * (lum[0] * ex) + .18 * lum[1] * (u - .5))
        q = np.clip(melange_papier(c_haut, c_bas, u) * k, 0, 1)
        rgb.c.set_source_rgb(*map(float, q))
        rgb.ligne(S[t], True).plein(True)
        rgb.trait(1.4)
    im = rgb.rgba()[..., :3].astype(np.float32) / 255
    d = Dessin(w, h)
    d.ligne(P_, True).plein()
    m = d.alpha()
    a = Dessin(w, h)
    for t in T:
        a.ligne(S[t], True)
    a.trait(1.3)
    im = im + (a.alpha() * m)[..., None] * .10
    g = papier(h, w, 3)
    im *= (1 + .04 * g)[..., None]
    if bord:
        e = np.roll(flou(m, 2), int(bord[2]), 0)
        im += (np.clip(m - e, 0, 1) * bord[1])[..., None] * col(bord[0])
    A = m
    if ombre:
        s = flou(np.roll(m, ombre[1], 0), ombre[2]) * ombre[3]
        A = m + s * (1 - m)
        im = im * (m / np.maximum(A, 1e-4))[..., None]
    return vers8(im, A), m


def phoque(L=420):
    """Phoque couché sur la glace, tête et corps séparés (il regarde vers la droite)."""
    w, h = int(L * 1.25), int(L * .72)
    X, Yy = lambda u: L * .12 + u * L, lambda v: h * .90 - v * L

    def une(fn, a, b=None, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, **{**dict(bord=("FFFFFF", .6, 3), ombre=(0, 7, 11, .45), relief=.25), **o})
    q = une(lambda d: d.courbe([(X(.02), Yy(.10)), (X(-.09), Yy(.24)), (X(-.02), Yy(.22)), (X(.02), Yy(.28)), (X(.10), Yy(.13))], True, .7).plein(), "7C8EA8", "4A5A78")
    c = une(lambda d: d.courbe([(X(.02), Yy(.09)), (X(.14), Yy(.17)), (X(.36), Yy(.29)), (X(.60), Yy(.34)), (X(.76), Yy(.30)), (X(.84), Yy(.16)), (X(.78), Yy(.02)), (X(.50), Yy(-.01)), (X(.20), Yy(.01))], True, .9).plein(), "A9B8CE", "63749A")
    v = une(lambda d: d.courbe([(X(.20), Yy(.02)), (X(.48), Yy(.10)), (X(.72), Yy(.15)), (X(.81), Yy(.10)), (X(.76), Yy(.02)), (X(.50), Yy(.0))], True, .9).plein(), "E9F0F8", "BCCADD", ombre=None)
    n = une(lambda d: d.courbe([(X(.62), Yy(.14)), (X(.70), Yy(.02)), (X(.84), Yy(-.02)), (X(.80), Yy(.05)), (X(.70), Yy(.16))], True, .8).plein(), "7C8EA8", "4A5A78")

    def taches(d):
        r = np.random.default_rng(3)
        for _ in range(26):
            d.rond(X(r.uniform(.18, .72)), Yy(r.uniform(.13, .28)), r.uniform(3, 8), r.uniform(2, 5)).plein()
    t = une(taches, "5A6A8C", "5A6A8C", bord=None, ombre=None, relief=0)
    corps = Q.sur(Q.sur(Q.sur(Q.sur(q, c), t), v), n)
    W_ = int(L * .5)
    d = Dessin(W_, W_)
    d.courbe([(W_ * .22, W_ * .58), (W_ * .28, W_ * .30), (W_ * .50, W_ * .20), (W_ * .74, W_ * .30), (W_ * .86, W_ * .50), (W_ * .74, W_ * .66), (W_ * .46, W_ * .72)], True, .9).plein()
    te = decoupe(d.alpha(), "B4C2D6", "7888A8", bord=("FFFFFF", .7, 3), ombre=(0, 5, 8, .4), relief=.25)
    for (x, y, r, c0) in ((.60, .40, .050, "141824"), (.585, .385, .016, "FFFFFF"), (.865, .485, .036, "1C2030")):
        d = Dessin(W_, W_)
        d.rond(W_ * x, W_ * y, W_ * r, W_ * r * (.8 if c0 == "1C2030" else 1)).plein()
        te = Q.sur(te, decoupe(d.alpha(), c0, ombre=None, relief=0, grain=0))
    d = Dessin(W_, W_)
    for k in (-1, 0, 1):
        d.courbe([(W_ * .80, W_ * (.54 + .03 * k)), (W_ * .92, W_ * (.57 + .06 * k)), (W_ * .99, W_ * (.60 + .09 * k))]).trait(2.2)
    d.courbe([(W_ * .84, W_ * .54), (W_ * .78, W_ * .59), (W_ * .70, W_ * .585)]).trait(2.6)
    return corps, Q.sur(te, decoupe(d.alpha(), "2A3248", ombre=None, relief=0, grain=0)), (X(.76) , Yy(.26))


def disque(R, c0, c1, bord=("FFFFFF", .7, 4)):
    """Disque de papier tout simple (soleil bas, astre lointain)."""
    w = 2 * R + 40
    d = Dessin(w, w)
    d.rond(w / 2, w / 2, R).plein()
    return decoupe(d.alpha(), c0, c1, bord=bord, ombre=None, relief=.12)


class Goelands:
    """Quelques oiseaux de mer qui planent, de loin."""

    def __init__(self, n=6, graine=3, c="FFFFFF"):
        r = np.random.default_rng(graine)
        self.im = []
        for k in range(12):
            d = Dessin(240, 200)
            F.oiseau(d, 120, 100, 92, k / 12, "colombe")
            self.im.append(decoupe(d.alpha(), c, "B8C8E0", bord=("FFFFFF", .5, 2), ombre=None, relief=.2))
        self.q = [(float(r.uniform(0, 1400)), float(r.uniform(-60, 90)), float(r.uniform(.22, .48)), float(r.uniform(40, 80)), float(r.uniform(0, 1))) for _ in range(n)]

    def poser(self, img, t, y, op=1.0):
        for x, dy, e, v, p in self.q:
            X = (x + v * t) % (W + 320) - 160
            f = (t * 1.1 + p) % 3
            i = int(f * 12) % 12 if f < 1.6 else 3                                                   # bat des ailes, puis plane
            poser_libre(img, self.im[i], X, y + dy + 22 * math.sin(.7 * t + 9 * p), e, .05 * math.sin(.9 * t + 7 * p), op)


def floe(L=520, ep=44, graine=1):
    """Plaque de banquise : dessus blanc, tranche bleutée."""
    w, h = int(L * 1.1), int(L * .42)
    r = np.random.default_rng(graine)
    a = np.linspace(0, TAU, 15)[:-1]
    R = 1 + r.uniform(-.13, .10, len(a))
    P_ = [(w / 2 + L * .5 * k * math.cos(t), h * .40 + L * .135 * k * math.sin(t)) for t, k in zip(a, R)]
    d = Dessin(w, h)
    for q in range(ep):
        d.ligne([(x, y + q) for x, y in P_], True).plein()
    t = decoupe(d.alpha(), "9AD4EE", "2E78A8", bord=None, ombre=(0, 8, 12, .4), relief=.15)
    d = Dessin(w, h)
    d.ligne(P_, True).plein()
    return Q.sur(t, decoupe(d.alpha(), "FFFFFF", "DCEBFA", bord=("FFFFFF", .8, 4), ombre=None, relief=.18, grain=.05))


# iceberg : contours de la pointe et de la masse immergée
TIP = [(330, 300), (372, 214), (420, 190), (452, 96), (498, 40), (540, 88), (584, 64), (628, 150), (690, 196), (716, 262), (768, 300)]
SOUS = [(200, 300), (880, 300), (948, 430), (930, 620), (868, 760), (850, 930), (742, 1090), (690, 1260), (560, 1400), (492, 1330), (400, 1180), (318, 1060), (262, 880), (168, 720), (132, 520)]


def aire(P_):
    """Aire d'un polygone."""
    P_ = np.asarray(P_, float)
    x, y = P_.T
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def iceberg():
    """Iceberg entier (1080 x 1500, ligne d'eau à y = 300) : la pointe, réduite pour faire exactement un dixième de la surface dessinée, et la masse immergée."""
    k = math.sqrt(aire(SOUS) / 9 / aire(TIP))
    c = np.array([545, 300])
    T_ = [tuple(c + (np.array(p) - c) * (k, k)) for p in TIP]
    S_ = [(mix(545, x, 1.0), y) for x, y in SOUS]
    return T_, S_, aire(T_) / (aire(T_) + aire(S_))


def ecume(img, x, y, L, t, op):
    """Liseré d'écume sous un objet qui flotte."""
    d = Dessin(W // 2, H // 2)
    for q, (e, a) in enumerate(((1.0, .8), (1.16, .45), (1.34, .22))):
        P_ = [((x + L * e * math.cos(b)) / 2, (y + L * .15 * e * math.sin(b) + 3 * math.sin(6 * b + 2.2 * t + q)) / 2) for b in np.linspace(.05, math.pi - .05, 30)]
        d.c.set_source_rgba(1, 1, 1, a)
        d.courbe(P_).trait(3.0 - .7 * q)
    N.voile(img, d.alpha(), (1, 1, 1), .8 * op)


def rondelle_citron(R=150, c0="FFE45A", c1="F2B01E"):
    """Rondelle de citron."""
    w = 2 * R + 30
    c = w / 2

    def une(fn, a, b, **o):
        d = Dessin(w, w)
        fn(d)
        return decoupe(d.alpha(), a, b, **o)
    t = une(lambda d: d.rond(c, c, R).plein(), c0, c1, bord=("FFFFFF", .7, 4), ombre=(0, 7, 12, .35), relief=.25)
    t = Q.sur(t, une(lambda d: d.rond(c, c, R * .87).plein(), "FFFBE6", "FFF2C0", ombre=None, relief=0))

    def quartiers(d):
        for k in range(9):
            a = TAU * k / 9
            q = [(c + R * .12 * math.cos(a), c + R * .12 * math.sin(a))]
            q += [(c + R * .80 * math.cos(a + e), c + R * .80 * math.sin(a + e)) for e in np.linspace(-.27, .27, 7)]
            d.ligne(q, True).plein()
    t = Q.sur(t, une(quartiers, "FFE873", "FFCB3A", bord=("FFFFFF", .6, 2), ombre=None, relief=.2))
    r = np.random.default_rng(2)

    def pulpe(d):
        for _ in range(90):
            a, q = r.uniform(0, TAU), r.uniform(.25, .74) * R
            d.ligne([(c + q * math.cos(a), c + q * math.sin(a)), (c + (q + 9) * math.cos(a), c + (q + 9) * math.sin(a))]).trait(2)
    return Q.sur(t, une(pulpe, "FFF8C8", None, ombre=None, relief=0, grain=0, opaque=.7))


def feuille_menthe(L=190, c0="8ED67A", c1="2E7E48"):
    """Brin de menthe : trois feuilles."""
    w = int(1.5 * L)

    def feuille(d, x, y, a, l):
        P_ = [(x, y)]
        for s in (-1, 1):
            for q in (.2, .45, .7, .9) if s < 0 else (.9, .7, .45, .2):
                e = l * .34 * math.sin(math.pi * q ** .8) * (1 + .06 * ((int(q * 20) % 2) * 2 - 1))
                P_.append((x + l * q * math.cos(a) - s * e * math.sin(a), y + l * q * math.sin(a) + s * e * math.cos(a)))
            if s < 0:
                P_.append((x + l * math.cos(a), y + l * math.sin(a)))
        d.courbe(P_, True, .8).plein()
    t = None
    for a, l in ((-2.5, .72), (-.6, .74), (-1.55, .86)):
        d = Dessin(w, w)
        feuille(d, w * .5, w * .72, a, L * l)
        f = decoupe(d.alpha(), c0, c1, bord=("E6FFD8", .7, 3), ombre=(0, 5, 8, .35), relief=.3)
        d = Dessin(w, w)
        x1, y1 = w * .5 + L * l * .9 * math.cos(a), w * .72 + L * l * .9 * math.sin(a)
        d.ligne([(w * .5, w * .72), (x1, y1)]).trait(2.6)
        for q in (.3, .5, .7):
            for s in (-1, 1):
                x, y = w * .5 + L * l * q * math.cos(a), w * .72 + L * l * q * math.sin(a)
                d.ligne([(x, y), (x + L * .15 * math.cos(a + s * .8), y + L * .15 * math.sin(a + s * .8))]).trait(1.6)
        f = Q.sur(f, decoupe(d.alpha(), "2A6A3C", ombre=None, relief=0, grain=0, opaque=.55))
        t = f if t is None else Q.sur(t, f)
    return t


class Baleine:
    """Baleine de papier, vue de côté ; la queue monte et descend. Nage vers la droite."""

    def __init__(self, L=900, n=18, c0="5E86B8", c1="1C2F5E"):
        self.im, self.n = [], n
        w, h = int(L * 1.2), int(L * .56)
        u = np.linspace(0, 1, 46)
        ht = .125 * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1) ** .55) ** .9 * (1 - .55 * u) + .008
        bs = .150 * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1) ** .50) ** .9 * (1 - .62 * u) + .008
        for k in range(n):
            ph = TAU * k / n
            yc = .055 * u ** 2.2 * math.sin(ph) * -1 + .012 * u * math.sin(ph + 1)
            X, Y_ = lambda q: w * .93 - q * L * .88, lambda q: h * .46 + q * L

            def une(fn, a, b=None, **o):
                d = Dessin(w, h)
                fn(d)
                return decoupe(d.alpha(), a, b, **{**dict(bord=("CFE6FF", .7, 3), ombre=(0, 9, 16, .40), relief=.25), **o})
            ax = lambda q: float(np.interp(q, u, yc))
            s = math.cos(ph) * .5

            def queue(d):
                x, y = X(1), Y_(ax(1))
                d.courbe([(x + 14, y), (x - .05 * L, y - (.030 + .05 * s) * L), (x - .15 * L, y - (.035 + .10 * s) * L), (x - .11 * L, y - .005 * L), (x - .145 * L, y + (.030 - .08 * s) * L), (x - .05 * L, y + .018 * L)], True, .8).plein()
            t = une(queue, "4E76AA", "22386C")
            t = Q.sur(t, une(lambda d: d.courbe([(X(a), Y_(b - c)) for a, b, c in zip(u, yc, ht)] + [(X(a), Y_(b + c)) for a, b, c in zip(u[::-1], yc[::-1], bs[::-1])], True).plein(), c0, c1))
            i = u < .52
            t = Q.sur(t, une(lambda d: d.courbe([(X(a), Y_(b + c * .30)) for a, b, c in zip(u[i], yc[i], bs[i])] + [(X(a), Y_(b + c * .98)) for a, b, c in zip(u[i][::-1], yc[i][::-1], bs[i][::-1])], True).plein(), "DCEAF6", "9CB8D8", ombre=None))
            t = Q.sur(t, une(lambda d: [d.courbe([(X(a), Y_(b + c * f)) for a, b, c in zip(u[i][3:], yc[i][3:], bs[i][3:])]).trait(2.4) for f in (.44, .57, .70, .83)], "6E8CB4", "5A78A4", bord=None, ombre=None, relief=0))
            p = .05 * math.sin(ph + 1.2)
            t = Q.sur(t, une(lambda d: d.courbe([(X(.27), Y_(ax(.27) + .07)), (X(.36), Y_(ax(.3) + .17 + p)), (X(.45), Y_(ax(.4) + .235 + p)), (X(.43), Y_(ax(.4) + .17 + p)), (X(.36), Y_(ax(.3) + .07))], True, .8).plein(), "5A82B4", "263E74"))
            t = Q.sur(t, une(lambda d: d.courbe([(X(.66), Y_(ax(.66) - .072)), (X(.73), Y_(ax(.73) - .115)), (X(.77), Y_(ax(.77) - .050))], True, .6).plein(), "4E76AA", "2A4680", ombre=None))
            t = Q.sur(t, une(lambda d: d.rond(X(.135), Y_(ax(.13) + .018), L * .0085).plein(), "0C1428", ombre=None, relief=0, bord=None))
            self.im.append(Q.sur(t, une(lambda d: d.rond(X(.132), Y_(ax(.13) + .015), L * .003).plein(), "FFFFFF", ombre=None, relief=0, bord=None)))

    def texture(self, t, vit=.34):
        return self.im[int(t * vit * self.n) % self.n]


class Manchot:
    """Manchot de papier, de face, bonnet et écharpe rouges. Repère : les pieds. Il grelotte, regarde, cligne, bat des ailes, peut tenir une pioche."""

    def __init__(self, k=1.0, habille=True, graine=1):
        self.k, w, h = k, int(300 * k), int(390 * k)
        self.w, self.h = w, h
        P_ = lambda L: [(150 * k + x * k, 30 * k + y * k) for x, y in L]
        R_ = lambda d, x, y, a, b=None: d.rond(150 * k + x * k, 30 * k + y * k, a * k, (b or a) * k)
        u = lambda fn, a, b=None, **o: papier_(w, h, fn, a, b, **o)
        t = u(lambda d: [R_(d, s * 36, 330, 33, 14).plein() for s in (-1, 1)], "FFB04A", "D8741E")
        t = Q.sur(t, u(lambda d: d.courbe(P_([(0, 34), (54, 52), (74, 110), (92, 190), (94, 264), (64, 322), (0, 334), (-64, 322), (-94, 264), (-92, 190), (-74, 110), (-54, 52)]), True, .9).plein(), "3A4C74", "16213E"))
        t = Q.sur(t, u(lambda d: d.courbe(P_([(0, 150), (46, 166), (66, 232), (50, 306), (0, 322), (-50, 306), (-66, 232), (-46, 166)]), True, .9).plein(), "FFFFFF", "D4E2F4", ombre=None))
        t = Q.sur(t, u(lambda d: [R_(d, s * 25, 100, 29, 35).plein() for s in (-1, 1)] + [d.courbe(P_([(-40, 112), (0, 92), (40, 112), (30, 142), (0, 150), (-30, 142)]), True, .9).plein()], "FFFFFF", "E4EEFA", ombre=None, bord=None))
        t = Q.sur(t, u(lambda d: [R_(d, s * 42, 124, 11, 8).plein() for s in (-1, 1)], "FF9AA0", **{**SEC, "opaque": .75}))
        self.corps = t
        self.bec = u(lambda d: d.courbe(P_([(-15, 108), (0, 102), (15, 108), (0, 130)]), True, .5).plein(), "FFB84A", "E07A1E", bord=("FFF0C0", .7, 2))
        self.ouverts = Q.sur(u(lambda d: [R_(d, s * 24, 92, 8.5, 9.5).plein() for s in (-1, 1)], "141A2C", **SEC), u(lambda d: [R_(d, s * 24 + 3, 88.5, 2.8).plein() for s in (-1, 1)], "FFFFFF", **SEC))
        self.fermes = u(lambda d: [d.courbe(P_([(s * 24 - 9, 92), (s * 24, 96), (s * 24 + 9, 92)])).trait(3.2 * k) for s in (-1, 1)], "141A2C", **SEC)
        if habille:
            b = u(lambda d: d.courbe(P_([(-62, 66), (-52, 22), (0, -2), (52, 22), (62, 66), (0, 54)]), True, .8).plein(), "F0523E", "A81E24")
            b = Q.sur(b, u(lambda d: d.courbe(P_([(-66, 70), (0, 54), (66, 70)])).trait(21 * k), "FFF4E6", "E4D2C4"))
            b = Q.sur(b, u(lambda d: [d.ligne(P_([(x, 64 - .0013 * 0 - 10 * (1 - (x / 66) ** 2)), (x + 3, 78 - 10 * (1 - (x / 66) ** 2))])).trait(2 * k) for x in range(-60, 64, 10)], "C8B4A8", **SEC))
            b = Q.sur(b, u(lambda d: [R_(d, 15 * math.cos(a), -8 + 13 * math.sin(a), 9).plein() for a in np.linspace(0, TAU, 9)] + [R_(d, 0, -8, 15).plein()], "FFF9EE", "E8D8CC"))
            self.bonnet = b
            e = u(lambda d: d.courbe(P_([(-66, 146), (-30, 162), (0, 166), (30, 162), (66, 146)])).trait(30 * k), "F0523E", "B4242A")
            self.echarpe = Q.sur(e, u(lambda d: [d.ligne(P_([(x, 146 + 20 * (1 - (x / 70) ** 2) - 13), (x + 2, 146 + 20 * (1 - (x / 70) ** 2) + 13)])).trait(6 * k) for x in (-48, -18, 14, 44)], "FFE9D8", **{**SEC, "opaque": .85}))
            q = papier_(60 * k, 130 * k, lambda d: d.ligne([(12 * k, 8 * k), (46 * k, 8 * k), (50 * k, 104 * k), (10 * k, 104 * k)], True).plein(), "F0523E", "A81E24")
            q = Q.sur(q, papier_(60 * k, 130 * k, lambda d: [d.ligne([(11 * k, y * k), (49 * k, y * k)]).trait(7 * k) for y in (40, 74)] + [d.ligne([((14 + 8 * i) * k, 104 * k), ((13 + 8 * i) * k, 120 * k)]).trait(3 * k) for i in range(5)], "FFE9D8", **{**SEC, "opaque": .9}))
            self.pan = q
        else:
            self.bonnet = self.echarpe = self.pan = None
        aw, ah = int(90 * k), int(190 * k)
        self.aile = papier_(aw, ah, lambda d: d.courbe([(45 * k, 10 * k), (70 * k, 60 * k), (66 * k, 124 * k), (44 * k, 168 * k), (24 * k, 124 * k), (20 * k, 60 * k)], True, .9).plein(), "46598A", "18233F")
        self.p = .7 * graine

    def poser(self, img, x, y, t, ech=1.0, froid=0.0, ailes=(.25, .25), rot=0.0, op=1.0, teinte=(1, 1, 1), penche=0.0, sx=1):
        k = self.k * ech
        x += froid * 3.0 * math.sin(50 * t + self.p)
        kw = dict(ech=ech, rot=rot, op=op, teinte=teinte)
        C, S = math.cos(rot), math.sin(rot)

        def en(dx, dy):                                                                              # point du corps (repère 0 au pied) -> écran
            dx, dy = dx * k, dy * k
            return x + C * dx - S * dy, y + S * dx + C * dy
        for s, a in ((-1, ailes[0]), (1, ailes[1])):
            X, Y_ = en(s * 82, -184)
            poser_libre(img, self.aile, X, Y_, ech, rot - s * a, op, teinte=teinte, ay=.10)
        ax, ay = .5, 360 / 390
        poser_libre(img, self.corps, x, y, ax=ax, ay=ay, **kw)
        cl = ((t * .37 + self.p) % 1) > .955 or ((t * .23 + .4 + self.p) % 1) > .97
        poser_libre(img, self.fermes if cl else self.ouverts, x, y, ax=ax, ay=ay, **kw)
        poser_libre(img, self.bec, x, y, ax=ax, ay=ay, **kw)
        if self.echarpe is not None:
            X, Y_ = en(38, -184)
            poser_libre(img, self.pan, X, Y_, ech, rot + .10 * math.sin(2.1 * t + self.p) - .08, op, teinte=teinte, ay=.06)
            poser_libre(img, self.echarpe, x, y, ax=ax, ay=ay, **kw)
            poser_libre(img, self.bonnet, x, y, ax=ax, ay=ay, **kw)
        return en

    def souffle(self, img, x, y, t, k=1.0):
        """Buée de sa respiration."""
        L = []
        for i in range(3):
            q = (t * .55 + i / 3) % 1
            L.append((x + 26 * q * k + 5 * math.sin(6 * q + i), y - 46 * q * k, (14 + 34 * q) * k, "EAF4FF", .30 * math.sin(math.pi * q)))
        K.lueurs(img, L)


def pioche(L=230):
    """Petite pioche de mineur."""
    w, h = int(L * .95), int(L * 1.12)
    x = w / 2
    t = papier_(w, h, lambda d: d.ligne([(x - 8, L * .16), (x + 8, L * .16), (x + 7, L * 1.06), (x - 7, L * 1.06)], True).plein(), "C98A4E", "7A4A24")
    return Q.sur(t, papier_(w, h, lambda d: d.courbe([(w * .03, L * .30), (w * .24, L * .13), (x, L * .08), (w * .76, L * .13), (w * .97, L * .30), (w * .74, L * .215), (x, L * .185), (w * .26, L * .215)], True, .8).plein(), "C4D2E6", "62708E", bord=("FFFFFF", .9, 3)))


def cabine_ascenseur():
    """Ascenseur à l'ancienne : fond lambrissé, cage de laiton, toit à poulie (textures 400 x 620 ; plancher à y = 560)."""
    w, h = 400, 620
    f = papier_(w, h, lambda d: d.ligne([(46, 130), (354, 130), (354, 556), (46, 556)], True).plein(), "B8623E", "5E2A20", lum=[(200, 210, 210, "FFD08A", .55)])
    f = Q.sur(f, papier_(w, h, lambda d: [d.ligne([(x, 150), (x, 540)]).trait(3) for x in range(76, 350, 31)] + [d.ligne([(50, 372), (350, 372)]).trait(7)], "3E1A16", **{**SEC, "opaque": .55}))

    def cadre(d):
        d.ligne([(38, 118), (38, 566)]).trait(17)
        d.ligne([(362, 118), (362, 566)]).trait(17)
        d.ligne([(24, 564), (376, 564)]).trait(24)
        d.ligne([(24, 122), (376, 122)]).trait(20)
        d.courbe([(38, 200), (70, 150), (120, 128)]).trait(7)
        d.courbe([(362, 200), (330, 150), (280, 128)]).trait(7)
    c = papier_(w, h, cadre, "F2C668", "9A6422", bord=("FFF4CC", .9, 3), ombre=(0, 9, 14, .55))

    def toit(d):
        d.courbe([(16, 116), (60, 76), (200, 48), (340, 76), (384, 116)], True, .5).plein()
        d.rond(200, 36, 25).plein()
    c = Q.sur(c, papier_(w, h, toit, "D89A44", "7E4A1C", bord=("FFF0C0", .9, 4)))
    c = Q.sur(c, papier_(w, h, lambda d: (d.rond(200, 36, 12).plein(), [d.rond(x, 90 + .0011 * (x - 200) ** 2, 5).plein() for x in range(60, 350, 35)]), "5A3212", **SEC))
    d = Dessin(w, h)                                                                                # grille en accordéon, repliée sur la droite
    for i in range(6):
        for j in range(9):
            x, y = 262 + 17 * i, 144 + 46 * j
            d.ligne([(x, y), (x + 17, y + 46)]).trait(3)
            d.ligne([(x + 17, y), (x, y + 46)]).trait(3)
    g = decoupe(d.alpha(), "FFE09A", "B47A2E", ombre=(0, 3, 5, .5), relief=.2)
    return f, Q.sur(g, c)


def cadran_froid(R=104):
    """Demi-cadran au-dessus de la cabine : du rouge (chaud) au bleu profond (froid)."""
    w, h = 2 * R + 40, R + 46
    c = w / 2
    t = papier_(w, h, lambda d: (d.c.arc(c, R + 20, R, math.pi, TAU), d.c.close_path(), d.plein()), "FFF8E6", "E8D2A8", bord=("FFFFFF", .8, 3), ombre=(0, 6, 10, .6))
    for k in range(18):
        a0 = math.pi + math.pi * (k + .12) / 18
        a1 = math.pi + math.pi * (k + .92) / 18
        q = (k + .5) / 18
        co = cles([(0, "F0503A"), (.3, "FFB04A"), (.5, "9AD0E0"), (.75, "3E86D0"), (1, "1E2E7A")], q) if False else melange("F0503A", "FFB84A", q / .35) if q < .35 else melange("FFB84A", "6EC0E8", (q - .35) / .25) if q < .6 else melange("6EC0E8", "1E2E86", (q - .6) / .4)
        t = Q.sur(t, papier_(w, h, lambda d: (d.c.arc(c, R + 20, R * .88, a0, a1), d.c.arc_negative(c, R + 20, R * .62, a1, a0), d.c.close_path(), d.plein()), co, **SEC))
    return t


def stalactites(w=1400, h=150, graine=3, n=46):
    """Frange de glaçons sous une dalle."""
    r = np.random.default_rng(graine)
    d = Dessin(w, h)
    for k in range(n):
        x = w * (k + r.uniform(.1, .9)) / n
        l, e = h * r.uniform(.18, .92), r.uniform(7, 17)
        d.ligne([(x - e, 0), (x + e, 0), (x + .8, l), (x - .8, l)], True).plein()
    return decoupe(d.alpha(), "F4FBFF", "8CC4EC", bord=("FFFFFF", .9, 3), ombre=(0, 5, 8, .35), relief=.3)


def cristaux(w=1500, h=620, graine=4, c0="BFEAFF", c1="1E4E9C", n=34, debout=True):
    """Cristaux de glace dressés sur le sol (ou pendus)."""
    r = np.random.default_rng(graine)
    t = None
    for rang in range(3):
        d, e = Dessin(w, h), Dessin(w, h)
        for k in range(n // 3):
            x = w * (k + r.uniform(0, 1)) / (n // 3)
            l, b, a = h * r.uniform(.30, .92) * (1 - .18 * rang), r.uniform(22, 54), r.uniform(-.34, .34)
            P_ = [(-b, 0), (-b * .92, -l * .74), (-b * .1, -l), (b * .86, -l * .78), (b, 0)]
            P_ = [(x + p * math.cos(a) - q * math.sin(a), h + 6 + p * math.sin(a) + q * math.cos(a)) for p, q in P_]
            d.ligne(P_, True).plein()
            m = (x + b * .16 * math.cos(a) + l * .76 * math.sin(a), h - l * .76 * math.cos(a))
            e.ligne([P_[2], m, (x + b * .16, h)]).trait(3)
            e.ligne([P_[1], m, P_[3]]).trait(2)
        q = decoupe(d.alpha(), melange(c0, c1, .55 - .25 * rang), melange(c0, c1, 1.0 - .18 * rang), bord=("FFFFFF", .55 + .15 * rang, 3), ombre=(0, -4, 12, .45), relief=.3)
        q = Q.sur(q, decoupe(e.alpha() * d.alpha(), "FFFFFF", **{**SEC, "opaque": .45}))
        t = q if t is None else Q.sur(t, q)
    return t if debout else np.ascontiguousarray(t[::-1])


class Volets:
    """Afficheur à volets (comme dans les vieilles gares) : chaque case tourne, puis s'arrête sur son signe."""
    SIGNES = "0123456789"

    def __init__(self, texte, arrets, l=104, h=168, larges={}):
        self.tx, self.ar, self.l, self.h = texte, arrets, l, h
        self.larg = [l if c not in ",°" else int(l * .52) for c in texte]
        self.c = {}

    def case(self, s, l):
        """Carte entière d'un signe."""
        if (s, l) not in self.c:
            h = self.h
            w = l + 16
            t = papier_(w, h + 20, lambda d: (d.ligne([(18, 10), (w - 18, 10), (w - 10, 18), (w - 10, h + 2), (w - 18, h + 10), (18, h + 10), (10, h + 2), (10, 18)], True).plein()), "26365E", "121C38", bord=("A8C4F0", .6, 3), ombre=(0, 7, 10, .55), relief=.12)
            if s.strip():
                x, L, m, b = Q.papier_mot(s, "noir", 128, "FFF6DC", 0, .6)
                t = Q.coller(t.copy(), x, w / 2 - L / 2 - m, h * .5 + 10 + 45 - b)
            self.c[(s, l)] = t
        return self.c[(s, l)]

    def poser(self, img, x, y, t, t0, ech=1.0, tremble=0.0):
        """x, y : centre. Les volets tournent de t0 à leur arrêt."""
        L = sum(self.larg) + 6 * (len(self.tx) - 1)
        X = x - L / 2 * ech
        for i, (c, l) in enumerate(zip(self.tx, self.larg)):
            cx = X + l / 2 * ech
            X += (l + 6) * ech
            a = self.ar[i]
            cy = y + tremble * math.sin(37 * t + 2 * i)
            per = .085 if t < a - .35 else .11
            n = (a - t) / per                                                                        # volets restants
            roule = c.isdigit()
            if t < t0 or (n > 0 and not roule and n > 2):
                s0, s1, f = " ", " ", 0.0
            elif n > 0:
                k = int(math.ceil(n))
                sg = (lambda q: self.SIGNES[(int(c) - q) % 10] if roule else (c if q <= 0 else " "))
                s0, s1, f = sg(k), sg(k - 1), k - n
            else:
                s0, s1, f = c, c, 0.0
            self._volet(img, s0, s1, f, cx, cy, l, ech)

    def _volet(self, img, s0, s1, f, x, y, l, ech):
        A, B_ = self.case(s0, l), self.case(s1, l)
        h2 = A.shape[0] // 2
        if f <= 0 or s0 == s1:
            poser_libre(img, A, x, y, ech)
        else:
            N.poser(img, np.ascontiguousarray(B_[:h2]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, ech, y - h2 * ech]]), 1)
            N.poser(img, np.ascontiguousarray(A[h2:]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, ech, y]]), 1)
            e = math.cos(math.pi * f)
            if e > .03:                                                                              # moitié haute qui bascule
                N.poser(img, np.ascontiguousarray(A[:h2]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, ech * e, y - h2 * ech * e]]), 1, (.55 + .45 * e,) * 3)
            elif e < -.03:
                N.poser(img, np.ascontiguousarray(B_[h2:]), np.float32([[ech, 0, x - A.shape[1] / 2 * ech], [0, -ech * e, y]]), 1, (.55 - .45 * e,) * 3)
        d = Dessin(int(l * ech) + 8, 10)
        d.ligne([(2, 5), (d.w - 2, 5)]).trait(3)
        poser_libre(img, decoupe(d.alpha(), "04081A", **{**SEC, "opaque": .85}), x, y)


def teinte_sang(f):
    """Du bleu glacé (0) à l'orange chaud (1)."""
    C_ = ("5AC8FF", "B48AFF", "FF5A86", "FF4A22")
    q = min(max(f, 0), 1) * 3
    k = min(int(q), 2)
    return melange(C_[k], C_[k + 1], q - k)


def courbe_lisse(pts, n=120):
    """Points régulièrement espacés le long d'une ligne brisée lissée (Catmull-Rom)."""
    P_ = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1:i + 3]
        for u in np.linspace(0, 1, 24, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    out = np.array(out + [P_[-1]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(out, axis=0).T))])
    return np.column_stack([np.interp(np.linspace(0, s[-1], n), s, out[:, k]) for k in (0, 1)])


class Scinque:
    """Lézard à langue bleue, de profil, tourné vers la droite : corps trapu à bandes brunes, tête en coin, pattes courtes. Repère : le sol, sous le milieu du corps.
    Le cœur et les vaisseaux se voient en transparence ; leur couleur suit la température (0 : froid, 1 : chaud)."""
    HAUT = [(0, .022), (.08, .052), (.18, .080), (.28, .108), (.38, .142), (.50, .166), (.62, .166), (.72, .152), (.82, .134)]
    BAS = [(.82, .050), (.72, .032), (.60, .022), (.46, .020), (.34, .030), (.24, .032), (.14, .022), (.06, .010), (0, .012)]

    def __init__(self, L=860, c0="E8B46A", c1="8A5428", bande="5E3620"):
        self.L, w, h = L, int(L * 1.14), int(L * .40)
        self.w, self.h = w, h
        X, Yy = lambda u: L * .05 + u * L, lambda v: h * .88 - v * L
        P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
        u = lambda fn, a, b=None, **o: papier_(w, h, fn, a, b, **o)

        def masque(fn):
            d = Dessin(w, h)
            fn(d)
            return d.alpha()

        def patte(d, x, s, e=1.0):
            d.courbe(P_([(x - .035, .085), (x + .035, .090), (x + .020 + .030 * s, .050), (x + .030 + .012 * s, .016), (x + .066 * e, .004), (x + .060 * e, -.008), (x - .012, -.008), (x - .020 + .024 * s, .040)]), True, .7).plein()
            for k in range(4):
                d.ligne(P_([(x + .030 + .010 * k, .002), (x + .052 + .012 * k, -.010)])).trait(L * .007)
        self.loin = u(lambda d: (patte(d, .735, 1), patte(d, .395, -1)), "9A6A3A", "5A3620", bord=("FFE0A8", .35, 2))
        corps = lambda d: d.courbe(P_(self.HAUT + self.BAS), True, .9).plein()
        m = masque(corps)
        t = u(corps, c0, c1, bord=("FFF0C8", .75, 3), ombre=(0, 9, 14, .5), relief=.34)
        r = np.random.default_rng(3)

        def bandes(d):
            for k in range(10):
                a = .040 + .078 * k
                e = .009 + .0065 * math.sin(math.pi * k / 9)
                d.courbe(P_([(a - e, .20), (a + e, .20), (a + e * .9 + .006, .10), (a + e * .5 + .010, .045), (a - e * .3 + .006, .045), (a - e * 1.1 + .004, .10)]), True, .6).plein()
        t = Q.sur(t, decoupe(masque(bandes) * m, bande, melange(bande, "1A0C08", .5), bord=None, ombre=None, relief=.2, opaque=.88))

        def ecailles(d):
            for j in range(13):
                for i in range(54):
                    a, b = .02 + .0155 * i + (.0078 if j % 2 else 0), .030 + .0115 * j
                    d.c.new_sub_path()
                    d.c.arc(X(a), Yy(b), L * .0078, math.pi * .55, math.pi * 1.45)
            d.trait(1.7)
        t = Q.sur(t, decoupe(masque(ecailles) * m, "FFF0C0", **{**SEC, "opaque": .30}))
        t = Q.sur(t, decoupe(masque(lambda d: d.courbe(P_([(.20, .030), (.34, .036), (.46, .034), (.60, .036), (.72, .046), (.80, .060), (.82, .050), (.72, .030), (.60, .020), (.46, .018), (.34, .028), (.20, .026)]), True, .9).plein()) * m, "FFF0CC", "E8C890", bord=None, ombre=None, relief=.1, opaque=.85))
        self.corps = Q.sur(t, u(lambda d: (patte(d, .700, 1), patte(d, .355, -1)), c0, melange(c1, "3A1E10", .3), bord=("FFF0C8", .75, 3), ombre=(0, 5, 8, .5), relief=.34))
        # tête
        tete = lambda d: d.courbe(P_([(.745, .070), (.755, .140), (.80, .152), (.86, .149), (.915, .128), (.968, .092), (.988, .068), (.972, .050), (.92, .042), (.85, .036), (.785, .040)]), True, .85).plein()
        mt = masque(tete)
        g = u(tete, melange(c0, "FFFFFF", .10), c1, bord=("FFF0C8", .8, 3), ombre=(0, 7, 11, .45), relief=.34)
        g = Q.sur(g, decoupe(masque(lambda d: d.courbe(P_([(.765, .112), (.83, .118), (.895, .112), (.895, .100), (.83, .098), (.765, .088)]), True, .8).plein()) * mt, bande, bord=None, ombre=None, relief=0, opaque=.80))
        g = Q.sur(g, decoupe(masque(lambda d: [d.ligne(P_([(.86 + .026 * k, .150 - .012 * k), (.868 + .026 * k, .124 - .010 * k)])).trait(2) for k in range(4)] + [d.courbe(P_([(.80, .150), (.84, .132), (.90, .124), (.95, .100)])).trait(2)]) * mt, "6A4020", **{**SEC, "opaque": .6}))
        g = Q.sur(g, decoupe(masque(lambda d: d.courbe(P_([(.984, .062), (.93, .064), (.885, .070), (.862, .078)])).trait(L * .0052)), "3A1E12", **SEC))
        g = Q.sur(g, decoupe(masque(lambda d: (d.rond(X(.795), Yy(.092), L * .0095, L * .013).plein(), d.rond(X(.966), Yy(.084), L * .0034).plein())), "3A1E12", **SEC))
        oe = Q.sur(u(lambda d: d.rond(X(.900), Yy(.108), L * .0130).plein(), "FFB84A", "D87A1E", bord=("FFF6D8", .9, 2), ombre=None), u(lambda d: d.rond(X(.902), Yy(.108), L * .0066).plein(), "140C08", **SEC))
        oe = Q.sur(oe, u(lambda d: d.rond(X(.905), Yy(.112), L * .0024).plein(), "FFFFFF", **SEC))
        self.tete, self.oeil = g, oe
        self.pau = u(lambda d: (d.rond(X(.900), Yy(.108), L * .0140).plein()), melange(c0, c1, .35), bord=None, ombre=None)
        self.langue = [u(lambda d: d.courbe(P_([(.968, .060), (.968 + .07 * q, .056 - .004 * q), (.968 + .10 * q, .040), (.968 + .09 * q, .030), (.968 + .055 * q, .044), (.968, .052)]), True, .8).plein(), "4A9AFF", "1E4EC8", bord=("CFE6FF", .7, 2), ombre=None) for q in (.35, .7, 1.0)]
        self.pivot = (X(.79) / w, Yy(.085) / h)
        # vaisseaux
        C0 = np.array([.700, .090])
        ch = [[C0, (.690, .122), (.640, .130), (.52, .128), (.40, .108), (.28, .078), (.16, .052), (.06, .032)], [C0, (.735, .112), (.78, .112), (.84, .112), (.90, .090), (.945, .078)],
              [C0, (.660, .066), (.58, .054), (.46, .050), (.36, .056), (.28, .054)], [C0, (.715, .060), (.712, .030), (.745, .006)], [(.40, .108), (.372, .070), (.366, .030), (.400, .006)]]
        r = np.random.default_rng(6)
        for k in range(16):
            a = .30 + .024 * k
            ch.append([(a, np.interp(a, (.28, .40, .52, .64), (.078, .108, .128, .130))), (a + .008, .092 + r.uniform(-.01, .01)), (a + r.uniform(-.008, .012), np.interp(a, (.28, .36, .46, .66), (.054, .056, .050, .066)))])
        self.ch = [np.array(courbe_lisse([tuple(p) for p in c])) for c in ch[:5]]
        v = Dessin(w, h)
        for k, c in enumerate(ch):
            v.courbe(P_(c)).trait(L * (.0095 if k < 3 else .0065 if k < 5 else .0036))
        self.va = np.clip(v.alpha() * np.maximum(m, mt) + 0, 0, 1)
        q = Dessin(w, h)
        q.courbe(P_([(.700, .066), (.722, .086), (.720, .106), (.706, .108), (.700, .100), (.692, .108), (.678, .104), (.678, .084)]), True, .9).plein()
        self.co = q.alpha()
        bl = np.ones((h, w, 3), np.float32)
        gl = np.clip(flou(self.va, L * .010) * 1.0 + self.va * .85, 0, 1)
        self.tv = vers8(bl, gl)
        self.ts = vers8(bl * np.float32(col("1C0612")), np.clip(flou(self.va, L * .005) * 1.5, 0, .62))
        self.tc = vers8(bl, np.clip(flou(self.co, L * .012) * .9 + self.co, 0, 1))
        self.cc = (X(.700) / w, Yy(.088) / h)
        self.X, self.Y = X, Yy

    def poser(self, img, x, y, t, sang=0.0, montre=1.0, ech=1.0, rot=0.0, teinte=(1, 1, 1), leve=0.0, langue=0.0, sx=1):
        """(x, y) : sol sous le milieu du corps. montre : vaisseaux visibles ; leve : tête relevée (radians) ; langue : 0 à 1."""
        ax, ay = self.X(.5) / self.w, .88
        C, S = math.cos(rot) * ech, math.sin(rot) * ech

        def en(px, py):
            dx, dy = (px - ax) * self.w * sx, (py - ay) * self.h
            return x + C * dx - S * dy, y + S * dx + C * dy
        kw = dict(ech=ech, rot=rot, op=1, teinte=teinte, ax=ax, ay=ay, sx=sx)
        poser_libre(img, self.loin, x, y, **kw)
        poser_libre(img, self.corps, x, y, **kw)
        px, py = self.pivot
        X, Y_ = en(px, py)
        rt = rot - sx * (leve + .025 * math.sin(1.1 * t))
        kt = dict(ech=ech, rot=rt, op=1, teinte=teinte, ax=px, ay=py, sx=sx)
        if langue > .05:
            poser_libre(img, self.langue[min(int(langue * 3), 2)], X, Y_, **kt)
        poser_libre(img, self.tete, X, Y_, **kt)
        cl = ((t * .31) % 1) > .95
        poser_libre(img, self.pau if cl else self.oeil, X, Y_, **kt)
        if montre > .01:
            c = np.clip(np.array(col(teinte_sang(sang))), 0, 1)
            b = (t * (1.1 + 1.1 * sang)) % 1                                                         # le cœur bat plus vite quand il fait chaud
            p = math.exp(-((b - .10) / .07) ** 2) + .6 * math.exp(-((b - .32) / .08) ** 2)
            poser_libre(img, self.ts, x, y, ech=ech, rot=rot, op=montre, ax=ax, ay=ay, sx=sx)
            halo(img, *en(*self.cc), 210 * ech, teinte_sang(sang), .34 * montre * (1 + .6 * p))
            poser_libre(img, self.tv, x, y, ech=ech, rot=rot, op=(.62 + .20 * p) * montre, mode=2, teinte=tuple(c), ax=ax, ay=ay, sx=sx)
            X, Y_ = en(*self.cc)
            poser_libre(img, self.tc, X, Y_, ech * (1 + .14 * p), rot, montre, 2, tuple(np.clip(c * 1.15, 0, 1)), self.cc[0], self.cc[1], sx)
            L = []
            for i, ch in enumerate(self.ch):                                                         # le sang circule : petites perles de lumière
                n = (15, 7, 10, 4, 4)[i]
                for k in range(n):
                    u = (k / n + t * (.16 + .16 * sang)) % 1
                    q = ch[min(int(u * (len(ch) - 1)), len(ch) - 1)]
                    X, Y_ = en(self.X(q[0]) / self.w, self.Y(q[1]) / self.h)
                    L.append([X, Y_, 3.4 * ech * self.L / 860, *(.5 + .5 * c), .9 * montre * math.sin(math.pi * u) ** .5])
            N.semer(img, np.float32(L), 1)
        return en


class TeteScinque:
    """Gros plan de la tête (1240 x 800) : crâne et mâchoire séparés, œil, langue bleue."""

    def __init__(self):
        w, h = 1240, 800
        self.w, self.h = w, h
        u = lambda fn, a, b=None, **o: papier_(w, h, fn, a, b, **o)
        haut = [(-40, 190), (180, 158), (360, 152), (520, 168), (700, 206), (860, 262), (985, 328), (1046, 388), (1060, 428)]
        bouche = [(1052, 448), (980, 462), (860, 470), (740, 480), (630, 500), (566, 520)]
        crane = haut + bouche + [(520, 590), (400, 660), (220, 690), (-40, 700)]
        mach = [(540, 500), (640, 488), (760, 470), (900, 458), (1020, 450), (1038, 478), (966, 540), (830, 588), (660, 622), (500, 634), (400, 620), (430, 540)]
        c0, c1, br = "EDBE78", "9A6232", "5E3620"
        m = alpha_(w, h, lambda d: d.courbe(crane, True, .7).plein())
        t = decoupe(m, c0, c1, bord=("FFF4D0", .85, 5), ombre=(0, 12, 20, .5), relief=.34)
        r = np.random.default_rng(2)
        t = Q.sur(t, decoupe(alpha_(w, h, lambda d: [d.courbe([(x, 120), (x + 74, 130), (x + 92, 330), (x + 60, 560), (x + 86, 720), (x - 6, 720), (x - 26, 540), (x + 6, 330)], True, .7).plein() for x in (-30, 128, 286)]) * m, br, "341C10", bord=None, ombre=None, relief=.2, opaque=.86))
        t = Q.sur(t, decoupe(alpha_(w, h, lambda d: d.courbe([(440, 330), (560, 318), (700, 330), (800, 346), (800, 392), (690, 402), (560, 404), (440, 420)], True, .8).plein()) * m, br, "341C10", bord=None, ombre=None, relief=.1, opaque=.72))

        def ecailles(d):
            for j in range(20):
                for i in range(34):
                    x, y = -20 + 36 * i + (18 if j % 2 else 0), 150 + 29 * j
                    if x < 640 or y > 400:
                        d.c.new_sub_path()
                        d.c.arc(x, y, 17, math.pi * .5, math.pi * 1.5)
            d.trait(2.6)
        t = Q.sur(t, decoupe(alpha_(w, h, ecailles) * m, "FFF2C8", **{**SEC, "opaque": .36}))
        plaques = lambda d: [d.ligne(P_, True).trait(3.4) for P_ in ([(640, 196), (760, 232), (742, 300), (640, 290)], [(760, 232), (868, 268), (862, 320), (742, 300)], [(868, 268), (962, 318), (946, 362), (862, 320)], [(962, 318), (1044, 392), (1000, 408), (946, 362)],
                                                                    [(862, 320), (946, 362), (936, 420), (850, 410)], [(946, 362), (1000, 408), (1000, 440), (936, 440)], [(850, 410), (936, 420), (936, 456), (850, 462)])]
        t = Q.sur(t, decoupe(alpha_(w, h, plaques) * m, "7A4A24", **{**SEC, "opaque": .55}))
        t = Q.sur(t, decoupe(alpha_(w, h, lambda d: d.courbe(bouche).trait(7)) * m, "2A140C", **SEC))
        t = Q.sur(t, u(lambda d: (d.rond(470, 470, 24, 36).plein(), d.rond(1000, 388, 9, 7).plein()), "2A140C", "4A2616", bord=("FFE0A8", .5, 3), ombre=None))
        self.crane = t
        g = u(lambda d: d.courbe(mach, True, .75).plein(), "FFEFC8", "C89A62", bord=("FFFFFF", .8, 4), ombre=(0, 12, 18, .5), relief=.3)
        mm = alpha_(w, h, lambda d: d.courbe(mach, True, .75).plein())
        self.mach = Q.sur(g, decoupe(alpha_(w, h, lambda d: [d.ligne([(x, 440), (x - 18, 640)]).trait(3) for x in range(520, 1030, 52)]) * mm, "A87A48", **{**SEC, "opaque": .5}))
        self.gorge = u(lambda d: d.courbe([(560, 500), (760, 466), (960, 452), (1040, 446), (1000, 520), (820, 560), (640, 560)], True, .7).plein(), "E8788A", "8A2E46", bord=None, ombre=None)
        R = 47
        o = u(lambda d: d.rond(762, 342, R + 9).plein(), "3A1E12", bord=None, ombre=None)
        o = Q.sur(o, u(lambda d: d.rond(762, 342, R).plein(), "FFC65A", "C8661A", bord=("FFF2C8", .9, 3), ombre=None, relief=.4))
        o = Q.sur(o, u(lambda d: [d.ligne([(762 + 24 * math.cos(a), 342 + 24 * math.sin(a)), (762 + 43 * math.cos(a), 342 + 43 * math.sin(a))]).trait(2.5) for a in np.linspace(0, TAU, 26)[:-1]], "8A3E12", **{**SEC, "opaque": .6}))
        o = Q.sur(o, u(lambda d: d.rond(764, 342, 23).plein(), "120A08", **SEC))
        self.oeil = Q.sur(o, u(lambda d: (d.rond(776, 328, 10).plein(), d.rond(752, 356, 4).plein()), "FFFFFF", **SEC))
        self.pau = Q.sur(u(lambda d: d.rond(762, 342, R + 10).plein(), c0, c1, bord=("FFF4D0", .6, 3), ombre=None), u(lambda d: d.courbe([(712, 346), (762, 362), (812, 346)]).trait(6), "3A1E12", **SEC))
        # langue : large, plate, légèrement fendue
        lw, lh = 620, 190
        L = lambda d: d.courbe([(0, 66), (160, 62), (340, 46), (500, 40), (580, 62), (560, 88), (586, 112), (504, 138), (340, 134), (160, 118), (0, 112)], True, .8).plein()
        lg = papier_(lw, lh, L, "5AB0FF", "1A3EC0", bord=("DDF0FF", .9, 5), ombre=(0, 12, 16, .5), relief=.4)
        lm = alpha_(lw, lh, L)
        self.langue = Q.sur(lg, decoupe(alpha_(lw, lh, lambda d: [d.courbe([(0, 89), (260, 88), (556, 88)]).trait(5)] + [d.rond(r.uniform(20, 540), r.uniform(56, 124), r.uniform(2, 4.5)).plein() for _ in range(130)]) * lm, "0E2A8A", **{**SEC, "opaque": .45}))

    def poser(self, img, x, y, t, ouvre, sort, ech=1.0, rot=0.0, teinte=(1, 1, 1)):
        """(x, y) : articulation de la mâchoire. ouvre : 0 à 1 ; sort : langue, 0 à 1."""
        ax, ay = 566 / self.w, 520 / self.h
        kw = dict(teinte=teinte, ax=ax, ay=ay)
        a = .22 * ouvre
        r1, r2 = rot - a * .55, rot + a * .75
        poser_libre(img, self.gorge, x, y, ech, rot + .2 * a, 1, **kw)
        if ouvre > .05:                                                                              # la langue repose sur la mâchoire, le crâne cache sa racine
            C, S = math.cos(rot + .02), math.sin(rot + .02)
            px, py = (150 - 250 * (1 - sort)) * ech, -22 * ech
            X, Y_ = x + C * px - S * py, y + S * px + C * py
            poser_libre(img, self.langue, X, Y_, ech, rot + .03 + .07 * math.sin(6.5 * t) * sort, 1, teinte=teinte, ax=0, ay=.47)
        poser_libre(img, self.mach, x, y, ech, r2, 1, **kw)
        poser_libre(img, self.crane, x, y, ech, r1, 1, **kw)
        cl = ((t * .43 + .3) % 1) > .94
        poser_libre(img, self.pau if cl else self.oeil, x, y, ech, r1, 1, **kw)


class Outback:
    """Désert rouge : ciel qui va de l'aube froide au plein soleil, buttes, acacias, touffes ; la lumière suit « chaud » (0 à 1)."""

    def __init__(self, graine=1, horizon=1010):
        self.yh = horizon
        k = horizon / H
        self.c0 = fond([(0, "0A1438"), (k * .45, "2A3E86"), (k * .78, "7E74B4"), (k * .95, "F0A48A"), (k, "FFC890"), (1, "FFC890")])
        self.c1 = fond([(0, "0F5AB0"), (k * .40, "3E9ADC"), (k * .70, "A8D4E0"), (k * .88, "FFDFA0"), (k, "FFC470"), (1, "FFC470")])
        self.et = Etoiles(420, 7, 0, 760)
        bd = lambda *a, **o: bande(*a, **o)
        self.bu = self._butte(820, 250, 3)
        self.lo = [bd(1900, 60, 500, horizon + 6, 6.5, 10, 3, 2.0, "colline", "B4644A", "7A3A34", bord=("FFD8A8", .6, 3)),
                   bd(1900, 330, 560, horizon + 60, 4.4, 20, 7, 1.8, "colline", "C8683A", "7E3426", bord=("FFDCA0", .7, 4),
                      plantes=lambda d, yc: [V.arbre(d, x, yc[int(x)], h, g, "acacia") for x, h, g in ((240, 210, 3), (610, 150, 8), (1290, 240, 5), (1680, 180, 11))])]
        self.to = K.Touffes(13, 1180, (2.2, 4.0), 5, "E8C06A", "8A5A26", (40, 130), (.7, 1.2), bord=("FFF2C0", .6, 2.5), etage=120)
        self.tv = K.Touffes(7, 1900, (1.0, 1.35), 9, "D8A850", "6A3E1C", (70, 210), (.9, 1.5), bord=("FFEBB0", .6, 3), etage=90)
        self.nu = [Calque(D.banc_nuages(560, 84, "FFFFFF", "F4C8B8", 4), 250, 660, 8), Calque(D.banc_nuages(420, 64, "FFF6EC", "F0C0B0", 9), 880, 780, 9)]

    @staticmethod
    def _butte(w, h, graine):
        """Grande butte rocheuse aux flancs raides, strates."""
        r = np.random.default_rng(graine)
        P_ = [(0, h), (40, h * .62), (74, h * .26), (150, h * .12), (300, h * .05), (470, h * .03), (620, h * .10), (720, h * .22), (764, h * .56), (w, h)]
        t = papier_(w, h + 20, lambda d: d.courbe(P_, True, .45).plein(), "D86A42", "8A3A34", bord=("FFD0A0", .8, 4), ombre=None, relief=.25)
        d = Dessin(w, h + 20)
        d.courbe(P_, True, .45).plein()
        m = d.alpha()
        d = Dessin(w, h + 20)
        for k in range(26):
            x = 60 + 28 * k + r.uniform(-9, 9)
            d.courbe([(x, h * .05), (x + r.uniform(-9, 9), h * .4), (x + r.uniform(-16, 16), h)]).trait(r.uniform(2, 6))
        return Q.sur(t, decoupe(d.alpha() * m, "7A2E2A", **{**SEC, "opaque": .38}))

    def teinte(self, c):
        return tuple(mix(a, b, c) for a, b in zip((.50, .62, .98), (1.06, 1.0, .92)))

    def fond(self, t, c, cam, sx, sy, soleil):
        """c : chaleur de la lumière ; (sx, sy) : soleil."""
        img = mix(self.c0, self.c1, c).astype(np.float32).copy()
        self.et.poser(img, cam, t, .9 * (1 - c) ** 2)
        te = self.teinte(c)
        halo(img, sx, sy, 760, "FFC070", .30 + .45 * c)
        halo(img, sx, sy, 300, "FFE8B8", .35 + .35 * c)
        poser_libre(img, soleil, sx, sy, 1, .10 * t)
        for q in self.nu:
            q.poser(img, cam, dx=10 * t % 60, teinte=te)
        X, Y_, k = cam.point(640, self.yh + 12, 8)
        poser_libre(img, self.bu, X, Y_, k, 0, 1, teinte=te, ay=250 / 270)
        for q in self.lo:
            q.poser(img, cam, teinte=te)
        brume(img, self.yh - 90, self.yh + 130, melange("9AA8E0", "FFE0B0", c), .34, t, graine=5)
        self.to.poser(img, cam, t, 1, te)
        return img, te


def rocher_plat(w=1180, h=620, graine=4):
    """Grande dalle de grès en facettes."""
    P_ = [(20, 130), (120, 52), (300, 30), (520, 20), (760, 26), (960, 44), (1090, 92), (1160, 190), (1172, h), (8, h)]
    P_ = [(x * w / 1180 + 80, y + 40) for x, y in P_]                                               # marge : sinon l'ombre est coupée net
    w, h = w + 160, h + 40
    t, m = glace_facettes(w, h, P_, "F0A868", "5E2A24", graine, 96, contraste=.34, bord=("FFE8C0", .9, 5), ombre=(0, -6, 20, .5))
    return t


def crocodile(L=900, c0="8AA860", c1="38502E"):
    """Crocodile allongé, de profil, tourné vers la gauche, l'œil mi-clos ; mâchoire du bas à part."""
    w, h = int(L * 1.08), int(L * .36)
    X, Yy = lambda u: L * .04 + u * L, lambda v: h * .90 - v * L
    P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
    u = lambda fn, a, b=None, **o: papier_(w, h, fn, a, b, **o)
    dos = [(.0, .068), (.05, .088), (.10, .080), (.17, .092), (.225, .136), (.265, .142), (.30, .118), (.38, .150), (.50, .168), (.62, .150), (.74, .105), (.86, .070), (.96, .050), (1.0, .020)]
    bas = [(.96, .010), (.84, .004), (.70, .004), (.58, .0), (.44, -.002), (.32, .012), (.25, .030), (.14, .050), (.05, .056)]

    def cretes(d):
        q = np.array(dos[7:])
        for k in range(30):
            a = .33 + .62 * k / 29
            v = np.interp(a, q[:, 0], q[:, 1])
            e = .030 * (1 - .45 * k / 29)
            d.ligne(P_([(a - .012, v - .012), (a + .004, v + e), (a + .016, v - .012)]), True).plein()
    m = lambda d: [d.courbe(P_([(.02, .050), (.10, .036), (.20, .020), (.27, .016), (.30, .034), (.22, .046), (.12, .054), (.04, .060)]), True, .7).plein()]
    t = u(m, melange(c0, "FFFFFF", .15), c1, ombre=(0, 6, 9, .45), relief=.3)
    t = Q.sur(t, u(lambda d: [d.ligne(P_([(a, .056 - .02 * a), (a + .007, .074 - .02 * a), (a + .014, .056 - .02 * a)]), True).plein() for a in np.linspace(.03, .20, 10)], "FFFDF0", "E8DCC0", bord=None, ombre=None))
    t = Q.sur(t, u(cretes, melange(c0, c1, .55), c1, bord=("F0FFC8", .5, 2), ombre=None))
    d = Dessin(w, h)
    d.courbe(P_(dos + bas), True, .7).plein()
    ma = d.alpha()
    t = Q.sur(t, decoupe(ma, c0, c1, bord=("F4FFD0", .75, 3), ombre=(0, 10, 16, .5), relief=.34))
    d = Dessin(w, h)
    for j in range(9):
        for i in range(40):
            d.ligne([(X(.30 + .0165 * i + (.008 if j % 2 else 0)), Yy(.022 + .016 * j)), (X(.311 + .0165 * i + (.008 if j % 2 else 0)), Yy(.022 + .016 * j))]).trait(L * .0058)
    t = Q.sur(t, decoupe(d.alpha() * ma, "22341C", **{**SEC, "opaque": .34}))
    t = Q.sur(t, decoupe(alpha_(w, h, lambda d: d.courbe(P_([(.30, .020), (.44, .016), (.60, .016), (.80, .018), (.92, .020), (.84, .0), (.60, -.01), (.40, -.01)]), True, .8).plein()) * ma, "F4F0C0", "C8C888", bord=None, ombre=None, relief=.1, opaque=.8))

    def patte(d, x, s):
        d.courbe(P_([(x - .030 * s, .080), (x + .026 * s, .094), (x + .062 * s, .066), (x + .050 * s, .030), (x + .020 * s, .020), (x - .030, .012), (x - .078, .010), (x - .090, -.004), (x - .060, -.014), (x + .010, -.014), (x + .030, .002),
                     (x + .006, .030), (x - .024 * s, .050)]), True, .8).plein()
        for k in range(4):
            d.ligne(P_([(x - .058 - .010 * k, .004 - .003 * k), (x - .080 - .010 * k, -.014 + .002 * k)])).trait(L * .0075)
    t = Q.sur(t, u(lambda d: (patte(d, .400, 1), patte(d, .700, 1.15)), melange(c0, "FFFFFF", .10), melange(c0, c1, .75), bord=("F4FFD0", .6, 3), ombre=(0, 5, 9, .55), relief=.34))
    t = Q.sur(t, u(lambda d: (d.courbe(P_([(.212, .112), (.228, .140), (.252, .148), (.276, .134), (.282, .112)]), True, .8).plein(), d.courbe(P_([(.006, .070), (.014, .094), (.036, .098), (.050, .082)]), True, .8).plein()), c0, melange(c0, c1, .5), bord=("F4FFD0", .7, 3), ombre=None))
    t = Q.sur(t, u(lambda d: (d.courbe(P_([(.226, .116), (.248, .124), (.270, .116)])).trait(L * .0066), d.rond(X(.022), Yy(.084), L * .0055).plein(), d.courbe(P_([(.02, .060), (.10, .060), (.18, .056), (.25, .060)])).trait(L * .004)), "1E2A14", **SEC))
    return t


def dinosaure(h=900, c0="2A3A4A", c1="0E1620"):
    """Silhouette de grand dinosaure à long cou, de profil, tourné vers la gauche (cou à part, pour qu'il bouge)."""
    w = int(h * 1.35)
    X, Yy = lambda u: u * h, lambda v: h * .97 - v * h
    P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
    b = ("BFD8C8", .35, 3)

    def corps(d):
        d.courbe(P_([(.36, .42), (.50, .50), (.68, .52), (.84, .44), (.98, .30), (1.14, .22), (1.33, .20), (1.16, .17), (1.00, .20), (.88, .24), (.84, .02), (.74, .02), (.74, .22), (.60, .22), (.56, .02), (.46, .02), (.45, .22), (.38, .28)]), True, .75).plein()
        d.courbe(P_([(.70, .30), (.70, .03), (.62, .03), (.60, .30)]), True, .5).plein()
    c = papier_(w, h, corps, c0, c1, bord=b, ombre=None, relief=.2)

    def cou(d):
        d.courbe(P_([(.46, .44), (.36, .58), (.28, .76), (.22, .88), (.14, .93), (.04, .91), (.02, .88), (.06, .865), (.14, .86), (.18, .80), (.20, .66), (.28, .46), (.38, .32), (.50, .34)]), True, .8).plein()
    k = papier_(w, h, cou, c0, c1, bord=b, ombre=None, relief=.2)
    d = Dessin(w, h)
    d.rond(X(.090), Yy(.905), h * .007).plein()
    return c, Q.sur(k, decoupe(d.alpha(), "FFE9A8", **SEC)), (X(.43) / w, Yy(.38) / h)


def humain(h=300, lance=True, graine=1, c0="5A3626", c1="1E100C", peau=("A86A48", "4A2418"), bord="FFB468"):
    """Ancêtre vêtu de fourrure, vu de dos, à contre-jour : cheveux longs, tunique à bord déchiré, lance ou bras levé."""
    w, k = int(h * .95), .92                                                                         # une marge au-dessus de la tête et de la lance
    X, Yy = lambda u: w / 2 + u * h * k, lambda v: h * .97 - v * h * k
    P_ = lambda Q_: [(X(u), Yy(v)) for u, v in Q_]
    u = lambda fn, a, b=None, **o: papier_(w, h, fn, a, b, **{**dict(bord=(bord, .95, 3), ombre=(0, 5, 8, .5), relief=.3), **o})
    r = np.random.default_rng(graine)
    t = None
    if lance:
        t = u(lambda d: (d.ligne([(X(.262), Yy(-.01)), (X(.232), Yy(.95))]).trait(h * .016), d.ligne(P_([(.205, .93), (.230, 1.02), (.258, .93)]), True).plein()), "8A6238", "3A2412")
    jambes = lambda d: [d.courbe(P_([(s * .020, .40), (s * .105, .40), (s * .098, .24), (s * .070, .16), (s * .078, .05), (s * .088, .020), (s * .125, .002), (s * .050, -.004), (s * .036, .05), (s * .030, .16), (s * .024, .26)]), True, .7).plein() for s in (-1, 1)]
    q = u(jambes, *peau)
    t = q if t is None else Q.sur(t, q)
    if lance:
        bras = lambda d: (d.courbe(P_([(.118, .735), (.185, .665), (.215, .575), (.240, .600)])).trait(h * .046), d.courbe(P_([(-.118, .735), (-.165, .62), (-.150, .50), (-.140, .44)])).trait(h * .046))
    else:
        bras = lambda d: (d.courbe(P_([(.116, .735), (.215, .770), (.300, .850), (.330, .875)])).trait(h * .046), d.courbe(P_([(-.118, .735), (-.165, .62), (-.150, .50), (-.140, .44)])).trait(h * .046))
    t = Q.sur(t, u(bras, *peau))

    def tunique(d):
        P2 = [(-.128, .758), (-.05, .790), (.05, .790), (.128, .758), (.132, .62), (.112, .52), (.150, .36)]
        x = np.linspace(.150, -.150, 11)
        P2 += [(a, .30 + (.045 if i % 2 else -.02) + r.uniform(-.01, .01)) for i, a in enumerate(x)]
        P2 += [(-.150, .36), (-.112, .52), (-.132, .62)]
        d.ligne(P_(P2), True).plein()
    t = Q.sur(t, u(tunique, c0, c1))
    m = alpha_(w, h, tunique)
    t = Q.sur(t, decoupe(alpha_(w, h, lambda d: [d.courbe(P_([(a, b), (a + r.uniform(-.008, .008), b - .03), (a + r.uniform(-.014, .014), b - .055)])).trait(2.2) for a, b in zip(r.uniform(-.13, .13, 90), r.uniform(.36, .78, 90))]) * m, "E0A070", **{**SEC, "opaque": .35}))
    t = Q.sur(t, u(lambda d: d.courbe(P_([(-.118, .525), (0, .510), (.118, .525)])).trait(h * .018), "7A4A28", "2E180C", bord=None, ombre=None))

    def cheveux(d):
        d.courbe(P_([(-.072, .90), (-.060, .965), (0, .992), (.060, .965), (.072, .90), (.080, .82), (.066, .742), (.030, .712), (-.010, .722), (-.050, .706), (-.078, .752), (-.082, .82)]), True, .8).plein()
    t = Q.sur(t, u(cheveux, "3A2018", "120806"))
    return Q.sur(t, decoupe(alpha_(w, h, lambda d: [d.courbe(P_([(a, .97), (a * 1.25, .85), (a * 1.1 + .006, .735)])).trait(2) for a in np.linspace(-.055, .055, 9)]) * alpha_(w, h, cheveux), "B0683E", **{**SEC, "opaque": .5}))
