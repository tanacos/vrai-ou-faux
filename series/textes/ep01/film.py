# -*- coding: utf-8 -*-
"""Épisode 1, version documentaire (29 au 31/12/2026) : « Voyage au début du monde ». Un voyage dans les livres, plan par plan, calé sur le récit.

Demande de Nathan : « beaucoup trop rapide et pas assez dans le détail […] une vidéo documentaire, comme un voyage à travers les livres, une
expérience vivante et d'aventure ». Donc : une étape à la fois, des plans de 5 à 11 secondes, de vrais silences, peu de titres.

Fil rouge : une lanterne. On la souffle en entrant dans la Genèse (la lumière n'existe pas encore), on la rallume à la fin.
Rien n'apparaît avant son heure : ni soleil, ni lune, ni étoile avant le quatrième jour ; pas d'arbre avant le troisième ; pas d'animal avant le
cinquième ; dans la sourate 41, aucune étoile avant les sept cieux.
Ni Dieu, ni prophète, ni ange, ni silhouette humaine : le Trône n'est pas représenté (lumière hors champ), l'être humain est raconté par deux
lignes d'empreintes. Bible = or, parchemin et enluminure végétale ; Coran = bleu nuit, turquoise et géométrie ; même soin des deux côtés."""
import math

import cv2
import numpy as np

from film import decors as D
from film import echantillons as E
from film import faune as F
from film import nature as V
from film import noyau as N
from film import objets as B
from film import objets3d as T
from film import ornement as O
from film import plans as P
from film import typo as Y
from film import vie as K
from film import voyage as G
from film.base import *  # noqa: F401,F403
from film.base import _projeter
from film.cuisine import Bulles
from film.montage import Plan

CHAPITRES = [("LE DÉPART", "hook"), ("LA GROTTE", "grotte"), ("JOUR 1", "souffle"), ("JOUR 2", "jour2"), ("JOUR 3", "jour3"), ("JOUR 4", "jour4"), ("JOUR 5", "jour5"), ("JOUR 6", "jour6"),
             ("JOUR 7", "ecoute"), ("LE DÉSERT", "desert"), ("SOURATE 7", "coran7"), ("SOURATE 41", "coran41"), ("SOURATE 21", "coran21"), ("SOURATE 50", "coran50"), ("CÔTE À CÔTE", "compare")]
FIN_SOUS_TITRES = "outro:fin+0.4"
FIN_CHAPITRES = "outro:fin+1.6"
TEXTE_FIXE = False                                                                # ni bandeau, ni plan du voyage, ni sous-titres (demande de Nathan, 30/12/2026)
QUEUE = 2.0                                                                       # on laisse vivre la dernière image
GRAIN = .48                                                                       # moins de grain : le débit va aux détails qui bougent

HEBREU = ("בראשית ברא אלהים", "את השמים ואת הארץ", "והארץ היתה תהו ובהו", "וחשך על פני תהום", "ורוח אלהים מרחפת", "על פני המים")      # Genèse 1, 1-2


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


def reference(img, t, t0, haut, bas="", t1=1e9, duree=3.8, y=1196, **k):
    """Une référence ou un lieu, en petit, en bas à gauche, quelques secondes : le seul texte posé sur le voyage (ni bandeau, ni plan, ni sous-titres, ni grands titres)."""
    Y.legende(img, t, t0, min(t0 + duree, t1), haut, bas, y=y, voile=.30, **k)


class Jour(Plan):
    """Une journée de la Genèse : sa référence s'affiche en petit quelques secondes, puis l'image est libre."""
    etalon = "genese"
    ref, quand, encre_ref = "", None, None                                            # encre_ref : (texte, filet) sombres quand le fond est clair

    def annonce(self):
        self.t_an = self.v(self.quand) if self.quand is not None else self.t0 + .45

    def textes(self, img, t):
        reference(img, t, self.t_an, self.ref, t1=self.t1 - .1, encre=self.encre_ref)


# ================================================================ LE DÉPART
class LivreMonde(Plan):
    """La nuit, deux livres ouverts flottent au-dessus des dunes ; un petit monde de papier se dresse sur chacun. Entre eux, une lanterne."""
    debut = 0.0
    etalon = "neutre"
    force_st = .40                                                                # voile léger : les deux livres restent aussi éclairés l'un que l'autre

    def preparer(self):
        v = self.v
        self.tv = v("hook:entrer")
        self.carton(-.9, self.t1 + .1, ["Voyage au début", "du *monde*"], etiquette="LA BIBLE ET LE CORAN", taille=104, voile=.36)
        self.fd = fond([(0, "050817"), (.34, "101B48"), (.60, "33285A"), (.74, "6A3E52"), (1, "120C16")])
        n = N.bruit(W // 4, H // 4, 2, 5, .010, .010, .3, 5, .55, 0, 1.2)
        gx = np.linspace(-1, 1, W // 4, dtype=np.float32)[None, :]
        n = np.clip(n * 1.3 + .40, 0, 1) ** 2
        neb = (n * np.clip(.5 - gx, 0, 1))[..., None] * col("E08A3A") * .22 + (n * np.clip(.5 + gx, 0, 1))[..., None] * col("2A9AA8") * .22
        N.ajouter(self.fd, neb.astype(np.float32), 1.0, True)
        self.et = Etoiles(760, 21, -200, 1500)
        lu = lambda a, b: [(560, 150, 460, a, .30), (1140, 150, 460, b, .30)]
        self.b = [bande(1700, 160, 520, 1390, 9, 120, 8, 2.2, "dune", "4A3264", "241A3C", bord=("FFC8A0", .55, 3)),
                  bande(1700, 160, 620, 1560, 4, 110, 15, 1.7, "dune", "6A4050", "1E1428", bord=("FFC890", .70, 3), lum=lu("FFB84E", "3FC8D0")),
                  bande(1700, 160, 620, 1760, 1.8, 90, 23, 1.4, "dune", "3A2434", "0E0812", bord=("FFB878", .6, 3), lum=lu("FFA83E", "36B4C4"))]
        self.A, self.B = T.Livre("bible", 1), T.Livre("coran", 2)
        self.ra, self.rb = G.relief_monde("bible"), G.relief_monde("coran")
        self.la = G.Lanterne()
        self.po = Poussieres(130, 3, (1, .88, .66), 2.8, 0, H, (7, -14), (.35, 1.8))
        self.pa, self.pb = K.Ornements("feuille", 3), K.Ornements("etoile", 3)            # feuillages d'or d'un côté, étoiles turquoise de l'autre : même tirage, même vol
        self.fi, self.ru = K.Filantes(4, 1.5, 60, 520), K.Rubans(5, 1130, 1560, 3, .8)

    def camera(self, t):
        a = sortie(t / 4.6, 2.0)
        e = pas(self.tv - .1, self.t1 + .5, t) ** 1.5                                 # « on va entrer dedans » : la caméra avance entre les deux livres
        return T.Cam3D((.03 * math.sin(t * .42), mix(2.05, 1.40, a) - .30 * e, mix(5.70, 4.66, a) - 1.30 * e), (0, mix(.56, .74, a) + .12 * e, 0), 1500, 540, mix(1180, 1130, a) - 60 * e, 0.0)

    def image(self, t):
        img = self.fd.copy()
        e = pas(self.tv - .1, self.t1 + .5, t)
        cam = Camera(x=26 * math.sin(t * .28), y=-10 * t, z=.015 * t + .5 * e ** 2)
        self.et.poser(img, cam, t, .95)
        self.fi.poser(img, t + .6, .9)
        v = G.vacille(t)
        for k, b in enumerate(self.b[:2]):
            b.poser(img, cam)
            brume(img, b.y - 20, b.y + 170, ("8A5A78", "7A4A50")[k], .34, t, .008, .05, 3 + k)
        self.ru.poser(img, t + 2, "FFD8B8", .30)                                       # le vent court sur les dunes
        c3 = self.camera(t)
        ec = .93
        b = c3.proj(np.array([[-ec, .1, 0], [ec, .1, 0], [-ec, .9, 0], [ec, .9, 0]]))
        f = 1 + .07 * math.sin(t * 2.1)
        for k, c in ((0, "FFB648"), (1, "3FD6D2")):                                   # même lumière, même taille
            halo(img, b[k, 0], b[k, 1] - 190, 430, c, .46 * f)
            D.faisceau(img, b[k, 0], b[k, 1], b[k, 0] + (-1, 1)[k] * 60, -200, 110, 330, c, .30 * f, t, k)
        lx, ly = 540 + 12 * math.sin(t * .9), 770 - 40 * e
        zb = np.full((H, W), 1e9, np.float32)
        pg = lambda d: [((t * .10 + d) % 1.0)]
        up = .50 + .50 * sat(t / 1.7)
        chaud = np.float32((1.12, 1.0, .84)) * v
        for liv, rel, s, d in ((self.A, self.ra, -1, .05), (self.B, self.rb, 1, .55)):
            y = .05 * math.sin(t * .9)                                                 # même hauteur, même mouvement : aucun livre au-dessus de l'autre
            liv.rendre(img, c3, (s * ec, y, 0), .80, -s * .10, .11, [], 1.0 * f, .52, zb, .13)
            rel.poser(img, c3, (s * ec, y, 0), .80, -s * .10, .13, up, t, chaud)
        for k, (pg_, c) in enumerate(((self.pa, "FFCB78"), (self.pb, "7CE8E2"))):        # des découpes et des grains de lumière montent des deux livres
            x, y = b[k + 2, 0], b[k + 2, 1]
            K.envol(img, t, x - 170, x + 170, y + 210, 640, 54, 3.4, (c, "FFF4D8"), 2.6, 46, .95, 5, vers=(lx, ly + 10))
            pg_.poser(img, t, x + (-1, 1)[k] * 30, y + 150, haut=1180, larg=190, pas_s=.62, vie=4.4, ech=.40, op=.96, sens=(-1, 1)[k])
        self.la.poser(img, lx, ly - 90, .58 + .16 * e, .05 * math.sin(t * 1.15), t, 1, .75)
        self.b[2].poser(img, cam)
        eclat(img, .72, .50)
        self.po.poser(img, cam, t, .8)
        return img

    def moments(self):
        return [0.0, 1.0, self.tv + .3, self.t1 - .3]

    def sons(self):
        return [(0, "ouverture", {}), (0, "nuit", dict(d=self.t1 + 1)), (.1, "pages", dict(d=1.2)), (self.tv + .1, "souffle_doux", {})]


class Envol(Plan):
    """On quitte les livres et on vole : la lanterne ouvre la route au-dessus des nuages du soir, la mer Morte s'étend dessous, les falaises de l'autre rive grandissent."""
    debut = "question:debut-0.40"
    transition = ("fondu", 1.2)
    etalon = "neutre"

    def preparer(self):
        self.yh = 985
        self.fd = fond([(0, "080E2C"), (.20, "232A66"), (.36, "7A5488"), (.455, "F0946A"), (.515, "FFDDA0"), (1, "2A2048")])
        self.ciel = degrade([(0, "FFDDA0"), (.16, "F09A70"), (.45, "84568A"), (1, "1C2458")], 40)
        self.et = Etoiles(760, 21, -200, 820)
        self.fa = [bande(2500, 60, 900, 985, 11.0, 90, 44, 2.8, "montagne", "D8987A", "A86A5C", x=560, bord=("FFE6B8", .5, 3)),
                   bande(2700, 60, 1000, 990, 8.2, 130, 49, 2.4, "montagne", "B87450", "7A4632", x=520, bord=("FFE0AE", .55, 3))]
        r = np.random.default_rng(9)
        self.nu = []
        for k in range(30):                                                           # deux files de nuages, de part et d'autre de la route
            z = 1.1 + .30 * k + r.uniform(-.08, .08)
            c = 1 if k % 2 else -1
            x = 540 + c * r.uniform(330, 900) + (r.uniform(-240, 240) if k % 5 == 0 else 0)
            q = sat(z / 9)
            self.nu.append(Calque(D.banc_nuages(r.uniform(700, 1050), r.uniform(150, 240), melange("8E86C8", "FFD8B8", q), melange("33346E", "B87A8A", q), 70 + k, bord=("FFE8C8", .75, 4), ombre=(0, 12, 22, .30)),
                                  x, self.yh + r.uniform(250, 620), z))
        self.nu.sort(key=lambda c: -c.z)
        n = self.n = 420
        self.a, self.r, self.z, self.s = r.uniform(0, TAU, n), r.uniform(.25, 1.6, n), r.uniform(0, 8, n), r.uniform(.5, 1.5, n)
        self.la = G.Lanterne()
        self.fi, self.ru = K.Filantes(8, 1.1, 60, 560), K.Rubans(9, 300, 1500, 5, 1.9)
        self.pa = K.Ornements("feuille", 7).im + K.Ornements("etoile", 7).im
        self.pf = [(r.uniform(0, 1), r.uniform(-1, 1), r.uniform(-.8, 1.0), r.uniform(0, TAU)) for _ in range(12)]          # les découpes sorties des deux livres, emportées avec nous

    def lanterne(self, t):
        w = t - self.t0 + .6
        return 540 + 60 * math.sin(w * .9), 560 + 26 * math.sin(w * 1.5)

    def image(self, t):
        d = self.t1 - self.t0 + 1.2
        w = t - self.t0 + .6
        cz = 7.0 * (w / d) ** 1.18                                                       # le vol prend de la vitesse
        img = self.fd.copy()
        cam = Camera(x=70 * math.sin(w * .75), y=34 * math.sin(w * 1.1), z=cz, cy=self.yh)
        self.et.poser(img, Camera(x=cam.x * .5, z=.02 * cz), t, .85)
        self.fi.poser(img, t, .9)
        halo(img, 540, self.yh - 20, 760, "FFB870", .50)
        N.eau(img, self.yh, self.ciel, t * 1.5, 540, reflet=1.05, agitation=.55, lumiere=(1, .82, .56), fond=(.13, .09, .20), echelle=1.25, largeur=210)
        for c in self.fa:
            c.poser(img, cam)
        brume(img, self.yh - 90, self.yh + 60, "FFC896", .36, t, .008, .10, 3)
        for c in self.nu:
            e = c.z - cz
            if .16 < e < 7.5:
                c.poser(img, cam, op=pas(7.5, 5.6, e) * pas(.16, .55, e))
        zz = (self.z - cz * 1.15) % 8 + .10                                              # poussières d'or qui filent vers nous
        X, Y_ = 540 + np.cos(self.a) * self.r * 430 / zz, self.yh - 60 + np.sin(self.a) * self.r * 430 / zz
        al = np.clip(zz / .5, 0, 1) * np.clip((8 - zz) / 3, 0, 1)
        N.semer(img, np.column_stack([X, Y_, np.clip(self.s * 1.7 / zz, .6, 5), np.repeat(col("FFE0A8")[None], self.n, 0), al * .7]).astype(np.float32), 0)
        rayons_dieu(img, 540, self.yh - 40, .30, (1, .80, .56), .80, .85, 40, .965)          # la dernière lumière passe entre les nuages
        self.ru.poser(img, t, "FFF0DC", .50)
        for k, (p, x, y, q) in enumerate(self.pf):                                       # elles nous dépassent
            u = (w * .30 + p) % 1.0
            e = .12 + .95 * u ** 2.2
            X, Y_ = 540 + (x * 620 + 60 * math.sin(2 * w + q)) * (.16 + 1.5 * u ** 1.7), self.yh - 260 + (y * 620 + 40 * math.sin(2.6 * w + q)) * (.10 + 1.4 * u ** 1.7)
            poser_libre(img, self.pa[(k * 5) % 8], X, Y_, e, q + 1.3 * w * (1 if k % 2 else -1), min(u * 5, 1) * min((1 - u) * 5, 1), sx=.25 + .75 * abs(math.cos(2.2 * w + q)))
        lx, ly = self.lanterne(t)
        K.trainee(img, lambda q: (self.lanterne(q)[0], self.lanterne(q)[1] + 230), t, 60, 1.3, ("FFD890", "FFB45A", "FFF2C8"), 2.8, (0, 190), 130, 1.0, 3)
        self.la.poser(img, lx, ly, .74, .16 * math.sin(w * 1.7), t, 1, .95)
        a = .030 * math.sin(w * .75 + .5)                                                # l'horizon penche un peu, comme en vol
        z = 1.07
        M = np.float32([[z * math.cos(a), -z * math.sin(a), 540 - z * (540 * math.cos(a) - 960 * math.sin(a))], [z * math.sin(a), z * math.cos(a), 960 - z * (540 * math.sin(a) + 960 * math.cos(a))]])
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        eclat(img, .76, .48)
        return img

    def moments(self):
        return [self.t0 + .8, self.t0 + 2.4, self.t1 - .6]

    def sons(self):
        return [(self.t0 - .3, "elevation", dict(d=2.4)), (self.t0, "vent", dict(d=self.t1 - self.t0 + .6)), (self.t0 + 1.4, "passage", dict(k=1)), (self.t0 + 2.9, "passage", dict(k=2)), (self.t1 - .5, "souffle", {})]


# ================================================================ LA GROTTE
class Grotte(Plan):
    """Les falaises de la mer Morte au soir ; une bouche d'ombre ; on y entre, la lanterne trouve des jarres et des rouleaux."""
    debut = "grotte:debut-0.55"
    transition = ("traversee", 1.1, dict(cx=540, cy=985, fort=1.1))                   # le vol se pose devant les falaises
    etalon = "neutre"
    voile_st = "140A08"

    def preparer(self):
        v = self.v
        self.tr = v("grotte:rouleaux")
        self.fd = fond([(0, "3A3E78"), (.14, "8A5A84"), (.26, "F09A6A"), (.36, "FFD79A"), (1, "C88A5A")])
        # falaise vue du dehors : ciel du soir au-dessus de la crête
        f = G.anneau_roche(750, 1130, 150, 205, 11, "D8A070", "8A5638", lisere=("FFE0AE", .5, 4), clair="FFD08A")
        cr = V.crete(f.shape[1], 560, 90, 31, 2.4, "montagne")
        m = np.clip(np.arange(f.shape[0], dtype=np.float32)[:, None] - cr[None] + .5, 0, 1)
        self.fal = Calque(np.clip(f * m[..., None], 0, 255).astype(np.uint8), 540, 960, 1.55, ax=.5, ay=1130 / 2400)
        self.loin = bande(1700, 60, 900, 640, 9, 70, 44, 2.6, "montagne", "C88468", "8A5648", x=560, bord=("FFE6B8", .5, 3))
        self.an = [Calque(G.anneau_roche(750, 1150, a, b, g, c0, c1, lisere=("FFC07A", .9, 6)), 540 + dx, 985, z, ax=.5, ay=1150 / 2400)
                   for a, b, g, c0, c1, dx, z in ((330, 420, 3, "8A5638", "3A2016", -24, 2.35), (380, 440, 7, "7A4A30", "2E1810", 30, 3.3))]
        self.mur = Calque(G.anneau_roche(-900, -900, 4, 4, 5, "9A6442", "4A2A1C", lisere=None), 540, 960, 6.0, ech=1.2)
        self.pied = bande(2300, 60, 1300, 1560, 1.50, 60, 27, 2.0, "dune", "C88E5E", "5A3626", x=560, bord=("FFE0AE", .6, 4))
        self.sol = bande(1700, 40, 900, 1330, 4.6, 16, 9, 2.0, "colline", "8A5A3C", "2A1610", x=540, bord=("FFC88A", .5, 3))
        J = [G.jarre(520), G.jarre(440, "B87A4A", "5A321E"), G.jarre(480, "D29A66", "70422A", False)]
        self.ob = [(J[1], 290, 1300, 5.2, .74, 0), (J[0], 420, 1318, 4.8, .78, 0), (J[2], 715, 1300, 5.1, .72, 0), (J[0], 812, 1326, 4.6, .82, 0),
                   (G.rouleau(430), 585, 1352, 4.5, .74, -.03), (G.rouleau(400, "DDBE88", "8E6236"), 372, 1384, 4.2, .74, .06), (G.rouleau(380), 660, 1408, 4.1, .78, .02)]
        self.la = G.Lanterne()
        self.po = Poussieres(260, 12, (1, .80, .52), 2.4, 200, 1800, (5, -9), (.4, 2.6))
        r = np.random.default_rng(14)
        self.pr = [Calque(K.roche(a, int(r.integers(1, 99)), "7A4A30", "20110A"), x, y, z, ax=.5, ay=.94)
                   for x, y, z, a in ((40, 1500, 3.35, 420), (1060, 1520, 3.15, 460), (250, 1560, 2.75, 300), (880, 1600, 2.65, 280))]
        self.ru = K.Rubans(6, 420, 1500, 9, 1.5)

    def image(self, t):
        u = sat((t - self.t0 + .45) / (self.t1 - self.t0 + .45))
        w = t - self.t0 + .45
        cz = -.45 + 1.88 * doux(w / 2.9) + .34 * doux((w - 1.6) / (self.t1 - self.t0 - .9))
        img = self.fd.copy()
        cam = Camera(x=22 * math.sin(t * 1.3) * (1 - u), y=10 * abs(math.sin(t * 2.6)) * pas(.1, .3, u) * (1 - pas(.75, .95, u)), z=cz, cy=985)
        dedans = pas(.95, 1.42, cz)
        if dedans < .98:
            halo(img, 760, 560, 620, "FFC88A", .55 * (1 - dedans))
            self.loin.poser(img, cam)
        else:
            img[:] = .01
        e = pas(self.tr - .9, self.tr + .5, t)
        lx, ly, el = mix(1060, 770, pas(.25, .75, u)), mix(260, 430, pas(.25, .75, u)) - 40 * e, .74
        ang = .10 * math.sin(t * 2.3) * (1 - .6 * pas(.7, 1, u))
        # la salle, vue par la bouche de la grotte
        if True:
            m = np.empty((H, W, 3), np.float32)
            m[:] = col("2A160E")
            self.mur.poser(m, cam)
            self.sol.poser(m, cam)
            for o, x, y, z, k, r in sorted(self.ob, key=lambda q: -q[3]):
                X, Y_, s = cam.point(x, y, z)
                o.poser(m, X, Y_, s * k, r)
            for c in self.pr:                                                          # rochers au premier plan
                if c.z - cam.z > .3:
                    c.poser(m, cam)
            for c in self.an[::-1]:
                if c.z - cam.z > .06:
                    c.poser(m, cam)
            fx, fy = self.la.flamme(lx, ly, el, ang)
            f = G.vacille(t)
            pr = mix(.55, 1.0, dedans)
            K.ombres_lanterne(m, fx, fy, ang, t, .34 * dedans)                          # les montants de la lanterne balaient les parois
            G.eclairer(m, [(fx, fy + 120, 640, "FFD49C", 1.45 * pr * f), (540, 1290, 520, "FFB878", .75 * pr * f), (585, 1380, 330, "FFE6B4", .75 * e), (120, 500, 700, "5A78C8", .34)], (.085, .095, .150))
            if dedans > .1:                                                           # du sable coule encore de la voûte
                K.filets(m, [(118, -140, 1.0), (992, -90, .8)], t, 1330, "FFD39A", .85 * dedans, 30, 22, 900, 2.3, 3)
                for i, (o, x, y, z, k, r) in enumerate(self.ob[4:]):                       # l'un après l'autre, les rouleaux prennent la lumière
                    q = t - self.tr - .38 * i
                    if 0 < q < 1.6:
                        X, Y_, s = cam.point(x, y - 34, z)
                        w_ = q / 1.6
                        K.lueurs(m, [(X + (w_ - .5) * 420 * s * k, Y_, 120, "FFF0C0", 1.0 * math.sin(math.pi * w_))])
                        K.trainee(m, lambda b, X=X, Y_=Y_, s=s * k: (X + ((b - self.tr - .38 * i) / 1.6 - .5) * 420 * s, Y_), t, 34, .9, "FFE6A8", 2.6, (0, -60), 60, .9, 20 + i, self.tr + .38 * i, self.tr + .38 * i + 1.6)
            if cz < 1.54:
                mk = np.zeros((H, W, 4), np.uint8)
                x, y, s = cam.point(540, 960, 1.55)
                self.fal.poser(img, cam)
                # l'intérieur n'est visible que dans l'ouverture : on le compose sous la falaise
                a = self._trou(cam)
                img = img * a[..., None] + m * (1 - a[..., None])
                if cz < 1.38:
                    self.pied.poser(img, cam)
                del mk, x, y, s
            else:
                img = m
        if u > .22:
            self.la.poser(img, lx, ly, el, ang, t, 1, .8, op=pas(.22, .34, u))
        if dedans < .9:                                                                  # le vent du soir devant la falaise
            self.ru.poser(img, t, "FFE4C0", .42 * (1 - dedans))
            K.trainee(img, lambda q: (540 + 520 * math.sin(3.1 * q), 1560 + 60 * math.sin(5 * q)), t, 46, 1.5, "FFDCA8", 3.2, (190, -70), 220, .7 * (1 - dedans), 8)
        eclat(img, .74, .45)
        self.po.poser(img, cam, t, .35 + .6 * dedans)
        return img

    def _trou(self, cam):
        """1 là où la falaise ou le ciel cachent la salle, 0 dans l'ouverture."""
        if not hasattr(self, "_m"):
            d = G._bord_bruite(375, 600, 750 / 4, 1130 / 4, 150 / 4, 205 / 4, 11)
            q = np.clip((1 - d) * 150 / 4 + .5, 0, 1)
            z = np.zeros((600, 375, 4), np.uint8)
            z[..., 3] = 255 * q
            z[..., :3] = (255 * q)[..., None]
            self._m = Calque(z, 540, 960, 1.55, ech=4, ax=.5, ay=1130 / 2400)
        g = np.zeros((H, W, 3), np.float32)
        self._m.poser(g, cam)
        return 1 - np.clip(g[..., 0], 0, 1)

    def textes(self, img, t):
        reference(img, t, self.t0 + .9, "Grottes de Qumrân", "Mer Morte", self.t1 - .2)

    def moments(self):
        return [self.t0 + .5, self.t0 + 1.9, self.t0 + 3.4, self.t1 - .6]

    def sons(self):
        return [(self.t0 - .3, "vent", dict(d=3.0)), (self.t0 + 1.2, "pas_sable", dict(k=1)), (self.t0 + 1.9, "pas_sable", dict(k=2)), (self.t0 + 2.6, "pas_sable", dict(k=3)), (self.t0 + 3.2, "pas_sable", dict(k=4)), (self.t0 + 1.4, "feu", dict(d=self.t1 - self.t0))]


class Fragment(Plan):
    """La lanterne passe sur un morceau de parchemin : les mots de Genèse 1, 1-2, en hébreu, sortent de l'ombre. Puis on entre dans l'encre."""
    debut = "fragment:debut-0.45"
    transition = ("fondu", .70)
    etalon = "neutre"
    voile_st = "140A08"

    def preparer(self):
        v = self.v
        self.th, self.tl, self.te = v("fragment:hebreu"), v("fragment:leve"), v("fragment:entre")
        self.par, tx, self.bo = G.fragment(HEBREU, 1180, 1300, 96, 128)
        self.enc = decoupe(tx, "2A170C", "1E100A", ombre=None, relief=0, grain=0)
        self.or_ = tx
        self.fd = G.anneau_roche(-900, -900, 4, 4, 9, "6A4430", "2E1A12", lisere=None, w=1300, h=2200)
        self.la = G.Lanterne()
        self.po = Poussieres(200, 31, (1, .82, .54), 2.3, 100, 1800, (4, -8), (.4, 2.2))
        self.sol = bande(1500, 40, 460, 1650, 2.0, 18, 9, 2.0, "colline", "9A6844", "2E1A10", x=540, bord=("FFC88A", .5, 3))          # au pied du fragment, ce qui l'entourait dans la grotte
        self.ob = [(G.jarre(440, "B87A4A", "5A321E"), 214, 1760, .74, 0), (G.jarre(520), 60, 1850, .94, 0), (G.jarre(480, "D29A66", "70422A", False), 1004, 1838, .98, 0),
                   (G.rouleau(430), 500, 1780, .80, -.03), (G.rouleau(380, "DDBE88", "8E6236"), 716, 1826, .86, .04)]
        q, m = 3, [b for b in self.bo if b[0] == 3][0]                               # le mot « ténèbres » : c'est par là qu'on entre
        self.cx, self.cy = (m[2] + m[4]) / 2, (m[3] + m[5]) / 2
        del q

    def lecture(self, t):
        """Où tombe la lumière de la lanterne à l'instant t."""
        lu = pas(self.t0 + .3, self.th + 1.6, t)
        mt = pas(self.tl - .1, self.te, t)
        lx, ly = mix(960, 480, doux(sat(lu * 1.15))), mix(430, 520, lu)
        lx, ly = mix(lx, 640, mt), mix(ly, 330, mt)
        return lx + 70 * math.sin(t * 1.9 - .5) - 170 * lu * (1 - mt), ly + 260 + 120 * lu + 260 * mt

    def image(self, t):
        d = self.t1 - self.t0
        v = t - self.t0
        e = pas(self.te - .10, self.t1 + .5, t) ** 1.8
        z = mix(.90, 1.0, doux(v / d)) * (1 + 7.5 * e)
        # du centre du fragment vers le mot où l'on entre
        ex = sat(e * 2.2)
        cx, cy = mix(590, self.cx, ex), mix(600, self.cy, ex)
        rot = mix(-.055, -.02, doux(v / d)) * (1 - ex)
        x, y = 540 - 8 * math.sin(t * .5), 905
        img = np.empty((H, W, 3), np.float32)
        img[:] = 0
        poser_libre(img, self.fd, 540, 960, 1 + .06 * v / d + .9 * e, .03)
        h, w = self.par.shape[:2]
        poser_libre(img, self.par, x, y, z, rot, ax=cx / w, ay=cy / h)
        poser_libre(img, self.enc, x, y, z, rot, ax=cx / w, ay=cy / h)
        if e < .45:                                                                      # les jarres et les rouleaux quittent le champ quand on entre dans l'encre
            self.sol.poser(img, Camera(z=.05 * v / d), dy=2200 * e)
            for o_, ox, oy, k_, r_ in self.ob:
                o_.poser(img, 540 + (ox - 540) * (1 + 3 * e), oy + 2200 * e, k_ * (1 + .05 * v / d + 2 * e), r_)
        lu = pas(self.t0 + .3, self.th + 1.6, t)                                      # la lumière lit de droite à gauche, puis descend
        lx, ly = mix(960, 480, doux(sat(lu * 1.15))), mix(430, 520, lu)
        mt = pas(self.tl - .1, self.te, t)
        lx, ly = mix(lx, 640, mt), mix(ly, 330, mt)
        ang = .11 * math.sin(t * 1.9)
        sw = 70 * math.sin(t * 1.9 - .5)                                              # la tache de lumière se balance avec la lanterne
        f = G.vacille(t)
        K.ombres_lanterne(img, lx, ly - 60, ang, t, .22 * (1 - ex))
        G.eclairer(img, [(lx + sw - 170 * lu * (1 - mt), ly + 260 + 120 * lu, mix(430, 860, mt), "FFD29A", (1.22 + .05 * mt) * f), (540, 960, 900, "FFBC80", .24 + .42 * mt), (80, 1500, 700, "5470C0", .22),
                         (540 + .62 * (lx + sw - 540), 1740, 540, "FFB070", .62 * f)], (.075, .080, .120))                       # la lumière descend jusqu'aux jarres et les balaie
        if e < .3:                                                                       # chaque mot éclairé garde un instant sa poussière d'or
            K.trainee(img, lambda q: (self.lecture(q)[0], self.lecture(q)[1]), t, 46, 1.3, ("FFD070", "FFF0C0", "FF9A40"), 2.6, (0, 46), 190, .95 * (1 - ex), 5, self.t0 + .4, self.te)
        # l'encre s'illumine au passage
        g = np.zeros((h, w, 4), np.uint8) if not hasattr(self, "_g") else self._g
        if not hasattr(self, "_g"):
            g[..., 3] = 255 * cv2.GaussianBlur(self.or_, (0, 0), 1.2)
            g[..., :3] = (self.or_[..., None] * col("FFC860") * 255).astype(np.uint8)
            self._g = g
        if lu < 1 or mt < 1:
            k = Dessin(W // 4, H // 4)
            del k
            c = np.zeros((H, W, 3), np.float32)
            poser_libre(c, g, x, y, z, rot, 1, 1, ax=cx / w, ay=cy / h)
            gx, gy = G._g8()
            m = cv2.resize(np.exp(-(((gx - lx + 170 * lu) / 210) ** 2 + ((gy - ly - 300) / 300) ** 2)).astype(np.float32), (W, H))
            img += c * (m * .13 * (1 - mt))[..., None]                                      # à peine : une encre dorée sur une peau dorée ne se lit plus
        self.la.poser(img, lx, ly - 300 + 20 * mt - 700 * e, .64 + .1 * mt, ang, t, 1, .7)
        eclat(img, .76, .42)
        self.po.poser(img, Camera(z=.1 * v / d), t, .9)
        if e > 0:
            img *= 1 - .96 * pas(.25, 1, e)
        return img

    def textes(self, img, t):
        reference(img, t, self.t0 + 1.0, "Fragment 4Q7 (évocation)", "Copié entre 100 et 1 av. J.-C.", self.tl + .2, 5.0)

    def moments(self):
        return [self.t0 + 1.0, self.th + .9, self.tl + .7, self.t1 - .5]

    def sons(self):
        return [(self.t0 - .1, "parchemin", {}), (self.t0, "feu", dict(d=self.t1 - self.t0 + 1)), (self.te - .05, "souffle", {})]


class Souffle(Plan):
    """Nous sommes entre les lettres ; un souffle, la flamme se couche et s'éteint. Il ne reste qu'un filet de fumée."""
    debut = "souffle:debut-0.40"
    transition = ("fondu", .80)
    etalon = "braise"
    voile_st = "060608"

    def preparer(self):
        self.ts, self.tc = self.v("souffle:soufflela"), self.v("souffle:ici") - .28      # la flamme s'éteint dans le silence, juste avant « ici »
        self.tb = max(self.tc - .62, self.ts + .10)                                  # le souffle part un peu avant
        d = Dessin(1400, 2300)                                                       # les lettres du fragment, géantes, comme des murs d'encre
        del d
        from PIL import Image, ImageDraw
        im = Image.new("L", (1500, 2300), 0)
        dr = ImageDraw.Draw(im)
        f = Y.police("hebreu", 620)
        for k, m in enumerate(("וחשך", "על פני", "תהום")):
            dr.text((1460 - (0, 40, 90)[k], 640 + 700 * k), m, font=f, fill=255, anchor="rs", direction="rtl")
        self.let = decoupe(np.asarray(im, np.float32) / 255, "2A1A12", "140C0A", ombre=(10, 24, 30, .7), bord=("FFB468", .85, 6), relief=.4)
        N.graine(12)
        a = N.bruit(W, H, 1, 2, .0030, .0030, .5, 5, .55, 0, 1.0)
        N.graine(7)
        self.fd = np.empty((H, W, 3), np.float32)
        self.fd[:] = col("B07A48")
        self.fd *= (1 + .24 * a)[..., None] * (1 + .06 * papier(H, W, 3))[..., None]
        self.la = G.Lanterne()
        r = np.random.default_rng(4)
        n = self.n = 90
        self.r = r.uniform(0, 1, (n, 4))
        self.po = Poussieres(140, 33, (1, .82, .54), 2.4, 0, H, (4, -8), (.4, 2.2))
        self.vt = K.Rubans(9, 240, 1100, 14, 2.6)

    def image(self, t):
        v = t - self.t0
        g = pas(self.tb - .05, self.tb + .35, t)                                      # le souffle arrive
        x_ = self.tc + .02
        a = 1 - pas(x_ - .10, x_ + .16, t)                                            # la flamme s'éteint
        z = 1.02 + .045 * v
        img = self.fd.copy()
        poser_libre(img, self.let, 560, 1010, .92 * z, -.03)
        x, y = 540 + 5 * math.sin(t * .8), 470
        ang = .035 * math.sin(t * 1.4) + .13 * g * math.exp(-max(t - self.tb, 0) * 1.3) * math.cos(max(t - self.tb, 0) * 4)
        fx, fy = self.la.flamme(x, y, 1.02, ang)
        f = G.vacille(t) * (1 - .35 * g * a)
        rf = 1 - math.exp(-max(t - self.tb, 0) * 1.6)                                    # des grains d'or flottent autour de la lanterne ; le souffle les emporte
        K.envol(img, t, 120 + 900 * rf, 960 + 1500 * rf, 1500, 1200, 90, 4.6, ("FFD890", "FFB060", "FFF2C8"), 2.8, 80, .95 * a * (1 - .6 * rf), 12)
        K.ombres_lanterne(img, fx, fy, ang + .06 * math.sin(2.1 * t), t, .30 * a)
        G.eclairer(img, [(fx, fy, 640, "FFC078", 1.35 * a * f), (fx, fy, 1300, "FF8A40", .30 * a * f)], (.030 * a + .066 * (1 - a), .028 * a + .088 * (1 - a), .038 * a + .195 * (1 - a)))      # flamme éteinte : l'œil devine encore les lettres
        nuit = (1 - a) * pas(x_, x_ + .9, t)
        if nuit > .01:                                                                  # la nuit n'est pas vide : de grandes nappes sombres roulent sur les lettres, avant la première image du commencement
            N.graine(41)
            b = N.bruit(W // 4, H // 4, 1.2 + t * .34, 2.1 - t * .12, .0055, .0120, t * .16, 4, .54, 0, 1.1)
            N.graine(7)
            N.ajouter(img, (np.exp(-(b / .085) ** 2) + .30 * np.exp(-((b - .30) / .06) ** 2) + .10 * np.clip(b + .2, 0, 1))[..., None].astype(np.float32) * col("3C58C0"), .30 * nuit, True)
        self.po.poser(img, Camera(z=.05 * v), t, .8 * a)
        self.la.poser(img, x, y, 1.02, ang, t, a, .8, penche=1.5 * g, op=mix(.36, 1, a) * (1 - .75 * pas(x_ + 1.2, self.t1 + .2, t)))
        if t > x_ - .02:
            q = t - x_
            halo(img, fx, fy + 78, 26, "FF6A2A", 1.3 * math.exp(-q * .85) * (1 + .18 * math.sin(t * 7)))      # la mèche rougeoie encore un instant
            halo(img, fx, fy + 60, 210, "8A3A1A", .20 * math.exp(-q * .85))
            fu = pas(0, .25, q) * (1 - .6 * pas(2.4, 3.6, q))
            G.fumee_filet(img, fx, fy + 62, t * 1.6, 1.9 * fu, 760, "C4D0F6")
            G.fumee_filet(img, fx + 6, fy + 60, t * 1.25 + 2.1, .9 * fu, 560, "9FB0E0")
            for i, k in enumerate(self.r[34:52]):                                       # quelques étincelles montent de la mèche et s'éteignent
                w = (q - .9 * k[0]) / (.7 + .9 * k[1])
                if 0 < w < 1:
                    X = fx + (k[2] - .5) * 260 * w + 26 * math.sin(6 * w + 9 * k[3])
                    halo(img, X, fy + 50 - (180 + 420 * k[3]) * w, 13, "FFB060", 1.5 * (1 - w) ** 1.4)
        if g > 0 and a > 0 or 0 < t - self.tb < .8:                                     # filets d'air
            w = sat((t - self.tb + .1) / .75)
            d = Dessin(W // 2, H // 2)
            for q in self.r[:34]:
                X = -300 + (w * 1.7 + q[0] * .5 - .25) * 1500
                Y_ = fy + (q[1] - .5) * 520 + 30 * math.sin(X / 150 + 9 * q[2])
                L = 70 + 200 * q[3]
                d.c.set_source_rgba(1, 1, 1, .5 * math.sin(math.pi * w))
                d.courbe([(X / 2, Y_ / 2), ((X - L / 2) / 2, (Y_ + 7) / 2), ((X - L) / 2, Y_ / 2)]).trait(1.1)
            N.ajouter(img, d.alpha()[..., None] * col("FFE8C8"), .5 * (.3 + .7 * a), True)
        if g > .02:
            self.vt.poser(img, t, "FFE8C8", .75 * g * math.exp(-max(t - self.tb - .5, 0) * 1.6))
        eclat(img, .74, .40)
        # au loin, sous la nuit, une première lueur d'eau
        return img

    def moments(self):
        return [self.t0 + .8, self.tb + .30, self.tc + .7, self.t1 - .4]

    def sons(self):
        return [(self.t0 - .2, "feu", dict(d=self.tc - self.t0 + .2)), (self.tb - .10, "souffle", {})]


# ================================================================ LA GENÈSE, JOUR 1
class Commencement(Plan):
    """« Dieu crée les cieux et la terre » : une étendue sombre en haut, une masse sombre en bas, à peine visibles. Sur « informe et vide », leurs contours se
    défont et tout se mêle. Ni étoile, ni astre, ni lueur."""
    debut = "abime:debut-0.80"
    transition = ("fondu", 1.30)
    etalon = "genese"
    voile_st = "04060E"

    def preparer(self):
        v = self.v
        self.tc, self.tt, self.ti = v("abime:cree"), v("abime:terre") - .15, v("abime:informe")
        w, h = W // 4, H // 4
        self.x, self.y = np.meshgrid(np.arange(w, dtype=np.float32) * 4 + 2, np.arange(h, dtype=np.float32) * 4 + 2)
        self.pc = [(0, "120D30"), (.40, "1F1748"), (.75, "2A1F5E"), (1, "33256E")]      # les cieux : indigo
        self.pt = [(0, "1E130F"), (.40, "33201A"), (.75, "442820"), (1, "523026")]      # la terre : brun
        self.po = Poussieres(150, 5, (.70, .64, .95), 2.2, 0, H, (10, -5), (.4, 3))
        self.lc = K.Lambeaux(30, (("3A2C86", "1A1346"), ("281E62", "120D34")), 31, (60, 190), ("9A8CF4", .75, 3), -60, 980, (1.1, 3.6))         # des morceaux de ciel et de terre, sans forme
        self.lt = K.Lambeaux(30, (("6A4030", "2C1A13"), ("4C2C22", "1E130F")), 32, (60, 200), ("EAB088", .75, 3), 1130, H + 60, (1.1, 3.6))

    def image(self, t):
        v, w, h = t - self.t0, W // 4, H // 4
        a = 34 + 40 * pas(self.ti - .9, self.ti, t) + 620 * doux((t - self.ti + .25) / 2.1)           # les contours respirent, puis se défont
        N.graine(52)
        n1 = N.bruit(w, h, 1 + t * .05, 2, .0100, .0100, t * .34, 3, .5)
        n2 = N.bruit(w, h, 7, 5 - t * .05, .0100, .0100, 4 + t * .34, 3, .5)
        N.graine(7)
        z = 1 + .055 * v
        X = (self.x - 540) / z + 540 + a * n1
        Y_ = (self.y - 1060) / z + 1060 + a * 1.15 * n2
        ye = 1070 + 40 * np.sin(X / 205 + 1.1) + 22 * np.sin(X / 83 + .4) + 9 * np.sin(X / 31)
        d = Y_ - ye
        ciel = np.clip(.98 - (-d + 70 * np.sin(X / 300 + Y_ / 420)) / 1230, 0, .999)
        sol = np.clip(.98 - (d + 26 * np.sin(X / 120 + d / 90)) / 900, 0, .999)
        A = G.strates(ciel, 9, self.pc, "9486E8", lum=.80) * (.80 + .30 * pas(self.tc - .45, self.tc + .9, t))
        B_ = G.strates(sol, 7, self.pt, "E0A880", lum=.70) * (.62 + .48 * pas(self.tt - .45, self.tt + .9, t))
        m = cv2.resize(np.clip(d / (5 + .10 * a) + .5, 0, 1).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        img = A * (1 - m) + B_ * m
        img *= 1.16 - .40 * pas(self.ti, self.ti + 1.6, t)
        df = doux((t - self.ti + .35) / 2.6)                                              # sur « informe et vide », ils se mélangent en tournant
        cam = Camera(z=.10 * v)
        o1, o2 = pas(self.tc - .5, self.tc + .8, t), pas(self.tt - .5, self.tt + .8, t)
        self.lc.poser(img, cam, v, .95 * o1, (9, -5 + 40 * df), 1.15 * df, (540, 1050), -.25 * df, (1 - .15 * df,) * 3)
        self.lt.poser(img, cam, v, .95 * o2, (-9, 4 - 40 * df), 1.15 * df, (540, 1050), -.25 * df, (1 - .15 * df,) * 3)
        brume(img, 880, 1290, "2A2060", .26, t, .006, .06, 3)
        eclat(img, .66, .30)
        self.po.poser(img, Camera(z=.10 * v), t, .20)
        return img

    def textes(self, img, t):
        reference(img, t, self.t0 + 1.0, "Genèse 1, 1-2")

    def moments(self):
        return [self.tc + .6, self.tt + .7, self.t1 - .5]

    def sons(self):
        return [(self.t0 - .2, "vide", dict(d=self.t1 - self.t0 + 1.0)), (self.t0, "mer_nuit", dict(d=self.t1 - self.t0 + 1.0))]


class Abime(Plan):
    """Des eaux noires sans rivage, des ténèbres qui roulent dessus en nappes ; un souffle court sur l'eau et la fait frémir."""
    debut = "abime:des-0.40"
    transition = ("fondu", 1.10)
    etalon = "genese"
    voile_st = "04060E"

    def preparer(self):
        v = self.v
        self.te = v("abime:lesprit")
        self.yh = 860
        self.ciel = degrade([(0, "4A64B0"), (.25, "24357A"), (.6, "10193E"), (1, "060A1A")], 40)
        self.pal = [(0, "060913"), (.35, "0F1940"), (.60, "1F3068"), (.82, "304890"), (1, "4C68B8")]
        self.po = Poussieres(140, 5, (.55, .68, 1), 2.2, 500, 1800, (24, -5))
        self.va = B.Vagues(4, "24408A", "070C22", 6, 62, "8FB0FF")                       # des lames de papier au premier plan, sans rivage
        self.ru = K.Rubans(10, 560, 1420, 17, 1.35)
        self.em = K.Jaillissement(70, 5, "A8C0FF")

    def nappes(self, t, s):
        """Les ténèbres : des nappes de papier sombre qui roulent au-dessus de l'eau, soulevées par le souffle."""
        w, h = W // 4, H // 4
        N.graine(41)
        a = N.bruit(w, h, 1.2 + t * (.10 + .10 * s), 2.1 - .02 * t, .0060, .0150, t * .055, 5, .54, 0, 1.1)
        N.graine(7)
        y = (np.arange(h, dtype=np.float32) * 4)[:, None]
        g = np.clip(.46 + .52 * a, 0, 1)
        g = g * np.clip((y + 260) / 700, .35, 1)
        return G.strates(np.clip(g, 0, .999), 7, self.pal)

    def image(self, t):
        v = t - self.t0
        u = self.u(t)
        cam = Camera(x=-40 + 80 * u, y=20 * math.sin(t * .5), z=.22 * u)
        yh = self.yh + 12 * math.sin(t * .5) + 60 * u
        s = pas(self.te - .15, self.te + .8, t)
        img = self.nappes(t, s)
        halo(img, 560, yh, 640, "2E4690", .40)
        N.eau(img, yh, self.ciel, t * 1.05, 560, reflet=.13 + .07 * s, agitation=1.18, lumiere=col("6A86C8"), fond=(.018, .028, .070), echelle=.95, largeur=900, derive=18 * v)
        w = (t - self.te + .1) / 2.8                                                      # le souffle : un frisson qui vient de l'horizon et passe sous nous
        if 0 < w < 1:
            y = np.arange(H, dtype=np.float32)
            q = np.clip((y - yh) / (H - yh), 0, 1)
            c = .03 + 1.05 * w ** 1.6
            b = np.exp(-((q - c) / (.035 + .16 * w)) ** 2) * (q > 0) * math.sin(math.pi * min(w * 1.1, 1)) ** .6
            x = np.arange(W, dtype=np.float32)
            rid = .5 + .5 * np.sin(y[:, None] / (3 + 26 * q[:, None]) + 1.7 * np.sin(x[None] / 90 + t * 2) + .8 * np.sin(x[None] / 37 - 3 * t))
            img += (b[:, None] * rid ** 3)[..., None].astype(np.float32) * np.float32((.34, .48, .82)) * .42
        brume(img, yh - 130, yh + 110, "2C3E80", .55, t, .008, .07 + .10 * s, 3)
        self.va.poser(img, Camera(x=26 * math.sin(t * .4), z=.05 * v), t * 1.1, 1330, 104, 1.5 + 1.3 * s)
        if s > .02:                                                                       # le souffle se voit : des filets d'air rasent l'eau et arrachent des embruns
            self.ru.poser(img, t, "B8CCFF", .72 * s)
            for k in range(4):
                self.em.poser(img, t, self.te + .5 + .62 * k, (120, 620, 300, 800)[k], (420, 960, 640, 1060)[k], (1330, 1420, 1500, 1390)[k], .55, 620, .8)
        eclat(img, .62, .40)
        self.po.poser(img, cam, t, .30 + .55 * s)
        return img

    def moments(self):
        return [self.t0 + 1.0, self.te + .3, self.te + 1.4, self.t1 - .6]

    def sons(self):
        return [(self.t0 - .2, "mer_nuit", dict(d=self.t1 - self.t0 + 1.5)), (self.te - .1, "vent", dict(d=3.2))]


class JourUn(Jour):
    """Des voiles de ténèbres sur les eaux ; une parole ; un temps de silence, et les voiles s'écartent sur la lumière. Elle emplit toute l'ouverture d'un coup :
    ni foyer, ni disque, ni traînée sur l'eau, car il n'y a pas encore de soleil."""
    debut = "parole:debut-0.45"
    transition = ("fondu", .90)
    ref, encre_ref = "Genèse 1, 3-5", ("4A2A18", "A8641E")                             # à l'encre : aucun voile sombre sur la lumière

    def preparer(self):
        self.tp = self.v("parole:parole")
        self.tl = self.v("parole:soit") + .62                                       # l'éclat vient dans le silence, après le mot
        self.quand = self.tl + .60
        self.annonce()
        self.yh = 1010
        self.cs = degrade([(0, "4A5A96"), (.5, "26326A"), (1, "121A40")], 40)
        self.cj_ = degrade([(0, "FFF8E6"), (.35, "FBE7C0"), (.7, "E6CBA4"), (1, "B09A94")], 40)
        self.fn = fond([(0, "0A0E26"), (.30, "161E42"), (.525, "26315E"), (1, "0A0E22")])
        self.fj = fond([(0, "FFEFD0"), (.30, "FFF6E2"), (.525, "FFF3D8"), (1, "FFE8C0")])
        self.po = Poussieres(130, 5, (1, .9, .7), 2.4, 300, 1700, (4, -22))
        self.vo = []
        for k, (n, j) in enumerate((("0B0F2C", "FFE6BC"), ("151C48", "E6CBB4"), ("212A62", "AE9CC0"), ("2C3774", "5C6098"))):
            for c in (-1, 1):
                self.vo.append((c, -46 + 116 * k, 116 + 116 * k, 1.3 * k + (2.1 if c > 0 else 0), col(n), col(j), k))
        self.gr = (1 + .055 * papier(self.yh + 14, W, 3))[..., None].astype(np.float32)
        self.va = B.Vagues(3, "E2F0F4", "7FA6C0", 9, 40, "FFFFFF")                       # mêmes lames qu'avant : sombres, puis pleines de clarté

    def tenebres(self, img, t, l):
        """Voiles de papier sombre ; chacun a un bord ondulé qui se retire vers le côté, l'intérieur s'éclaire près de l'ouverture."""
        h = self.yh + 14
        y = np.arange(h, dtype=np.float32)[:, None]
        x = np.arange(W, dtype=np.float32)[None, :]
        ciel = img[:h]
        for c, ferme, ouvert, ph, nuit, jour, k in self.vo:
            u = sortie((t - self.tl + .16 - .07 * (3 - k)) / 1.35)
            u += .10 * sat((t - self.tl - 1) / 4)
            pli = (22 + 8 * u) * np.sin(y / (150 + 16 * k) + ph + t * .9) + 6 * np.sin(y / 58 + 2 * ph - t * 1.3)
            X = 560 + c * (mix(ferme, ouvert, u) + 120 * u * (y / h) ** 2.2 + pli)
            d = (x - X) * c
            a = np.clip(d + .5, 0, 1)
            ciel *= (1 - .42 * np.exp(np.minimum(d, 0) / 20) * (1 - a))[..., None]
            dr = .5 + .5 * np.sin(d / 40 + .9 * np.sin(y / 190 + ph) + ph)
            dr = mix(dr ** 1.7, dr, l)
            v = (mix(.62, .84, l) + mix(.62, .26, l) * dr) * (.80 + .30 * y / h)
            c_ = (nuit * (1 - l) + jour * l) * v[..., None] * self.gr
            pres = np.exp(-np.maximum(d, 0) / 105) * l
            c_ = c_ + pres[..., None] * np.float32((.42, .27, .12)) + (np.exp(-((d - 2.2) / mix(3.4, 1.9, l)) ** 2) * (.13 + .68 * l))[..., None] * np.float32((1.0, .93, .74))
            ciel *= (1 - a)[..., None]
            ciel += c_ * a[..., None]

    def image(self, t):
        l = pas(self.tl - .06, self.tl + .75, t)
        fl = math.exp(-max(t - self.tl, 0) * 2.2) * pas(self.tl - .06, self.tl + .08, t)
        cam = Camera(z=.10 + .10 * self.u(t), y=-12 * self.u(t))
        img = cv2.addWeighted(self.fn, 1 - l, self.fj, l, 0) if l > .001 else self.fn.copy()
        x, yh = 560, self.yh
        self.tenebres(img, t, l)
        ciel = self.cs * (1 - l) + self.cj_ * l
        N.eau(img, yh, ciel, t * 1.25, x, reflet=.03 + .20 * l + .25 * fl, agitation=.70, lumiere=mix(col("8AA0E0"), col("FFF0CC"), l),
              fond=mix(col("0B1024"), col("9A8880"), l), echelle=1.15, largeur=120 + 1400 * l)
        for q in range(4):                                                              # la parole : des cercles s'élargissent sur l'eau, avant toute lumière
            w = (t - self.tp - .46 * q) / 2.3
            if 0 < w < 1 and l < .9:
                R = 60 + 980 * sortie(w, 2.0)
                d = Dessin(W // 2, H // 2)
                d.c.rectangle(0, yh / 2 + 1, W // 2, H // 2)
                d.c.clip()
                d.rond(x / 2, (yh + 40 + .16 * R) / 2, R / 2, .20 * R / 2).trait(1.4 + 3.2 * w)
                m = cv2.GaussianBlur(d.alpha(), (0, 0), 1.4)
                N.ajouter(img, m[..., None] * col("AFC2FF"), .95 * (1 - w) ** 1.3 * min(w * 9, 1) * (1 - l), True)
        gx = np.abs(np.arange(H) - yh)
        ln = np.exp(-(gx / 5.0) ** 2) * (.05 + .40 * l)
        img += (ln[:, None] * np.exp(-((np.arange(W) - x) / (260 + 420 * l)) ** 2))[..., None].astype(np.float32) * np.float32((1, .92, .74))
        brume(img, yh - 170, yh + 130, mix(col("4A5A98"), col("FFF0D4"), l), .55 - .20 * l, t, .010, .10, 2)
        if l > .02:                                                                 # l'éclat vient de toute la hauteur de l'ouverture
            g = np.exp(-((np.arange(W, dtype=np.float32) - x) / (170 + 330 * l)) ** 2)[None, :, None] * np.float32((1, .95, .82))
            img[:yh] += g * (.26 * l + .85 * fl)
            img[yh:] += g * (.05 * l + .40 * fl) * np.linspace(1, .2, H - yh, dtype=np.float32)[:, None, None]
            rayons_dieu(img, x, 480, .22 * l + .6 * fl, (1, .93, .78), .88, .9, 48, .970)
        nu = np.float32((.10, .15, .40))
        self.va.poser(img, cam, t * 1.05, 1560 + 40 * (1 - l), 104, 1.1 + .8 * fl, teinte=tuple(nu * (1 - l) + np.float32((1.0, .99, .97)) * l))
        if l > .02:                                                                       # la clarté se dépose partout en même temps : une pluie de grains d'or, sans source
            q = sat((t - self.tl) / .8)
            K.envol(img, t, -60, W + 60, 1900, 1900, 150, 5.5, ("F6C868", "FFDC96", "E8AE48"), 3.6, 90, .95 * q, 8, plein=True)          # paillettes pleines : sur la clarté, un point lumineux ne se verrait pas
            for k in range(6):
                K.ronds_eau(img, (180, 860, 470, 700, 290, 960)[k], (1180, 1240, 1390, 1120, 1480, 1450)[k], t, self.tl + .25 + .42 * k, (190, 230, 280, 150, 300, 260)[k], .22, "FFFFFF", .75, 3, 2.0, yh)
        eclat(img, .80, .35 + .5 * fl)
        self.po.poser(img, cam, t, .95 * l)
        return img

    def moments(self):
        return [self.t0 + 1.2, self.tl + .10, self.tl + 1.4, self.t1 - .5]

    def sons(self):
        return [(self.t0, "mer_nuit", dict(d=self.t1 - self.t0 + 1.0)), (self.tp, "goutte", {}), (self.tp + .46, "goutte", {}), (self.tl - 1.0, "montee", dict(d=1.0)), (self.tl, "lumiere", {})]


class RoueDesJours:
    """Un grand anneau, moitié clarté, moitié ténèbres : il tourne d'un soir à un matin. En bas, sept lampes, une par jour."""
    R, X, Y = 470, 540, 872

    def __init__(self):
        n = 2 * self.R + 60
        c = n / 2
        demi = lambda a0: (lambda d: (d.c.arc(c, c, self.R, a0, a0 + math.pi), d.c.arc_negative(c, c, self.R - 128, a0 + math.pi, a0), d.c.close_path(), d.plein()))

        def tex(fn, a, b, **k):
            d = Dessin(n, n)
            fn(d)
            return decoupe(d.alpha(), a, b, y0=0, y1=n, **k)
        g = dict(bord=("FFF6DC", .75, 4), ombre=(0, 10, 18, .5), relief=.26, grain=.06)
        t = tex(demi(math.pi), "FFE9B4", "E9A84C", **g)                               # moitié claire (en haut au repos)
        t = O._sur(t, tex(demi(0), "2C3E86", "121A48", **g))

        def rinceaux(s):
            def f(d):
                for k in range(9):
                    a = (math.pi if s < 0 else 0) + math.pi * (k + .5) / 9
                    if abs(k - 4) < 1.6:
                        continue
                    O.volute(d, c + (self.R - 64) * math.cos(a), c + (self.R - 64) * math.sin(a), 30, a + 1.2, 1 if k % 2 else -1, 1.25, 4.4)
            return f
        q = dict(ombre=None, relief=.2, grain=0)
        t = O._sur(t, tex(rinceaux(-1), "B0702A", "8A4E1C", **q))
        t = O._sur(t, tex(rinceaux(1), "8AA4F0", "5A74C8", **q))

        def cercles(d):
            for r, e in ((self.R - 7, 5), (self.R - 16, 1.8), (self.R - 121, 5), (self.R - 112, 1.8)):
                d.rond(c, c, r).trait(e)
        t = O._sur(t, tex(cercles, "FFF0C4", "C98A34", **dict(q, ombre=(0, 2, 4, .4))))
        im = t[..., :3].astype(np.float32) / 255
        im = np.ascontiguousarray(im)
        self.tex = t
        self.mots = []
        for m, a, cl in (("MATIN", 0.0, "6A3A12"), ("SOIR", math.pi, "E4EAFF")):
            z = np.zeros((130, 380, 3), np.float32)
            w = Y.largeur(m, "corps", 58, 7)
            d = Dessin(380, 130)
            del d, z
            a_, dx, dy = Y._tex(m, "corps", 58, tuple(col(cl)), 7, 0)
            self.mots.append((a_, a, w))
        d = Dessin(120, 120)
        O.etoile(d, 60, 60, 27, 8, .60).plein()
        self.lampe = decoupe(d.alpha(), "FFFDF0", "FFD488", ombre=(0, 3, 6, .4), relief=.1, grain=0)
        d = Dessin(80, 90)
        d.courbe([(40, 86), (8, 14), (40, 26), (72, 14)], True, .1).plein()
        self.aig = decoupe(d.alpha(), "FFF0C4", "D8963A", ombre=(0, 4, 6, .5), bord=("FFFFFF", .6, 3), relief=.3)

    def poser(self, img, ang, t, allumees, ech=1.0, op=1.0, lueur=0.0, mots=1.0, anneau=1.0):
        """ang : 0 = matin en haut, π = soir en haut. allumees : instants d'allumage des lampes déjà allumées (liste). mots, anneau : opacités à part."""
        x, y = self.X, self.Y
        poser_libre(img, self.tex, x, y, ech, ang, op * anneau, teinte=(1 + .12 * lueur,) * 3)
        for a_, a, w in self.mots:
            q = ang + a
            r = (self.R - 64) * ech
            poser_libre(img, a_, x + r * math.sin(q), y - r * math.cos(q), ech, q, op * mots * (.35 + .65 * max(math.cos(q), 0) ** 2))
        poser_libre(img, self.aig, x, y - (self.R + 14) * ech, ech, 0, op * anneau * mots)
        for k in range(7):
            a = math.pi * (1.5 - (k + 1) / 8 * 1.0) - math.pi / 2                       # arc du bas, de gauche à droite
            X, Y_ = x + (self.R + 62) * ech * math.cos(a), y + (self.R + 62) * ech * math.sin(a)
            v = t - allumees[k] if k < len(allumees) else -1
            if v >= 0:
                e = ressort(v / .6) if v < 1.3 else 1
                halo(img, X, Y_, 88 * e, "FFD88A", .95 * op)
                poser_libre(img, self.lampe, X, Y_, .95 * e, .35 * t + k, op)
            else:
                poser_libre(img, self.lampe, X, Y_, .50, k, .45 * op, teinte=(.45, .52, .75))


class SoirMatin(Plan):
    """La lumière et les ténèbres se séparent sur un grand anneau ; il tourne : un soir, puis un matin."""
    debut = "jour1:separe-0.35"
    transition = ("fondu", .80)
    etalon = "genese"
    voile_st = "101430"
    LUMIERE = JourUn

    def preparer(self):
        v = self.v
        self.ts, self.tm, self.td = v("jour1:soir"), v("jour1:matin"), v("jour1:separe")
        self.r = RoueDesJours()
        self.yh = 1010
        j = self.LUMIERE(self.v, self.v(self.LUMIERE.debut), self.t0)                    # même lieu que le plan précédent : les voiles restent ouverts sur la clarté
        j.preparer()
        self.j = j
        self.va = B.Vagues(3, "E2F0F4", "7FA6C0", 9, 40, "FFFFFF")
        self.po = Poussieres(130, 5, (1, .9, .72), 2.4, 200, 1700, (6, -12))

    def angle(self, t):
        """0 au départ (clarté en haut), le soir en haut à ts, le matin en haut à tm."""
        berce = .13 * math.sin(1.9 * max(t - self.t0 - .4, 0)) * (1 - pas(self.ts - 1.2, self.ts - .7, t))      # avant de tourner, l'anneau se balance
        return math.pi * (doux((t - self.ts + .75) / .95) + doux((t - self.tm + .60) / .95)) + berce

    def image(self, t):
        a = self.angle(t)
        n = .5 - .5 * math.cos(a)                                                     # 0 jour, 1 nuit
        c = math.sin(a) ** 2
        cam = Camera(x=14 * math.sin(t * .5), z=.05 * self.u(t))
        yh = 1010
        g = (mix(np.float32((.80, .78, .78)), np.float32((.13, .19, .46)), n) * (1 - .8 * c) + np.float32((.62, .46, .56)) * .8 * c).astype(np.float32)
        z = 1.0 + .03 * self.u(t)                                                       # le lieu, teinté par l'heure
        j, h = self.j, self.yh + 14                                                       # les voiles continuent d'onduler
        lieu = j.fj.copy()
        j.tenebres(lieu, t, 1.0)
        gl = np.exp(-((np.arange(W, dtype=np.float32) - 560) / 500) ** 2)[None, :, None] * np.float32((1, .95, .82))
        lieu[:h] += gl * .26
        img = cv2.warpAffine(np.clip(lieu, 0, 1.15), np.float32([[z, 0, 560 * (1 - z)], [0, z, yh * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE) * g
        ciel = degrade([(0, mix(col("FFF4DC"), col("3A4A90"), n)), (.5, mix(col("E4CDB4"), col("1C2658"), n)), (1, mix(col("A8948E"), col("0C1230"), n))], 40)
        N.eau(img, yh, ciel, t * 1.1, 560, reflet=.16 * (1 - n) + .10, agitation=.70, lumiere=mix(col("FFF0CC"), col("8AA0F0"), n), fond=mix(col("8E7E7A"), col("060A1C"), n), echelle=1.12, largeur=1400)
        brume(img, yh - 110, yh + 90, mix(col("FFE0B0"), col("4A5CA8"), n), .34, t, .010, .08, 2)
        self.va.poser(img, cam, t * 1.05, 1580, 104, 1.1, teinte=tuple(mix(np.float32((1.0, .98, .95)), np.float32((.16, .22, .52)), n)))
        s = rebond(sat((t - self.t0 + .25) / .9), .9)
        for k, c in ((0, ("FFE09A", "FFFFFF", "FFC060")), (1, ("7C98F0", "B8C8FF", "4A62C0"))):          # la moitié claire sème des grains d'or, la moitié sombre des grains bleus
            def bord(q, k=k):
                b = self.angle(q) - math.pi / 2 + math.pi * k + (float(K._h(round(q * 1000), 3 + k)) - .5) * 2.7
                return 540 + 470 * math.cos(b), self.r.Y + 470 * math.sin(b)
            K.trainee(img, bord, t, 46, 1.9, c, 3.0, (0, -46), 170, .95 * min(s * 1.4, 1), 40 + k, self.t0 - .2)
        self.r.poser(img, a, t, [self.tm + .15], .90 + .10 * s, min(s * 1.4, 1), lueur=1 - n, mots=0)
        for k in range(2):                                                              # deux éclats font le tour de l'anneau
            q = 1.15 * (t - self.t0) + math.pi * k
            halo(img, 540 + 406 * math.cos(q), self.r.Y + 406 * math.sin(q), 74, "FFF4D0", .85 * min(s * 1.4, 1))
        # la lumière et les ténèbres se séparent : un trait clair court entre les deux moitiés
        w = (t - self.td + .1) / 1.1
        if 0 < w < 1:
            D.faisceau(img, 540 - 480 * sortie(w), self.r.Y, 540 + 480 * sortie(w), self.r.Y, 10, 10, "FFF6DC", 1.2 * math.sin(math.pi * w), t, 3)
        eclat(img, .80, .40)
        self.po.poser(img, cam, t, .7)
        return img

    def moments(self):
        return [self.t0 + 1.2, self.ts + .35, self.tm + .55]

    def sons(self):
        return [(self.ts - .75, "roue", dict(d=1.0)), (self.tm - .60, "roue", dict(d=1.0)), (self.tm + .15, "lampes", dict(n=1, pas=.1)), (self.tm + .3, "souffle_doux", {})]


# ================================================================ JOUR 2
class JourDeux(Jour):
    """Il n'y a que de l'eau. Une fente de clarté s'ouvre au milieu : une mer descend sous nos pieds, une autre monte au-dessus de nos têtes. La clarté est
    étale : ni foyer, ni rayon, ni traînée sur l'eau, car il n'y a pas encore de soleil."""
    debut = "jour2:debut-0.50"
    transition = ("fondu", .90)
    ref, quand = "Genèse 1, 6-8", "jour2:debut+0.35"
    voile_st = "0A2444"

    def preparer(self):
        v = self.v
        self.ts, self.tu, self.tb, self.tc = v("jour2:separent"), v("jour2:unes"), v("jour2:autres"), v("jour2:souvre")
        self.annonce()
        self.fd = fond([(0, "58B0D8"), (.30, "A6E0F0"), (.42, "FFF4DC"), (.52, "FFE9C0"), (1, "6A9AB8")])
        self.sombre = fond([(0, "0E2E58"), (.42, "2A6E94"), (.52, "2A6E94"), (1, "0A2348")])
        self.bas = B.Vagues(3, "3E9CC4", "0C2A5A", 3, 62, "F6FEFF")
        self.haut = G.MerPlafond(3, "6CCBDA", "0F4676", 6, 58)
        self.cb = degrade([(0, "FFF6DE"), (.22, "A8E0EC"), (.6, "4A9CC4"), (1, "1A5C94")], 40)
        self.ch = degrade([(0, "FFF4D8"), (.25, "9CDCE8"), (.6, "3E94B8"), (1, "12507E")], 40)
        self.po = Poussieres(150, 5, (1, .96, .84), 2.4, 200, 1700, (6, -10))
        self.em = [K.Jaillissement(80, 9 + k, "F4FFFF") for k in range(3)]
        self.bu = Bulles(54, 8, (-60, W + 60), (1180, H + 140), (.8, 3.5), (9, 26), 230)
        self.ru = K.Rubans(5, 700, 1060, 21, .9)

    def image(self, t):
        e = doux((t - self.ts + .35) / 2.7)                                            # ouverture
        f = pas(self.tc - .3, self.tc + 1.2, t)
        u = self.u(t)
        lev = pas(self.tb - .4, self.tb + 1.0, t) * (1 - pas(self.tc - .6, self.tc + .6, t))    # on lève les yeux vers la mer d'en haut, puis on revient
        cam = Camera(x=30 * math.sin(t * .4), y=-90 * lev, z=.10 + .20 * u)
        yh = 880 + 150 * lev
        g_ = mix(6, 250, e) + 70 * f                                                     # demi-hauteur du ciel entre les deux mers, à l'horizon
        img = cv2.addWeighted(self.sombre, 1 - e, self.fd, e, 0)
        y0, y1 = yh - g_ * .92, yh + g_ * .55                                             # le ciel entre les deux mers : bleu en haut, doré à l'horizon
        i0, i1 = max(int(y0) - 2, 0), min(int(y1) + 2, H)
        if i1 - i0 > 4:
            q = degrade([(0, "5FB4DC"), (.42, "B4E0EE"), (.78, "FFF0D0"), (1, "FFDCA0")], i1 - i0) * mix(.45, .96, e)
            img[i0:i1] = q[:, None, :]
        g = mix(.50, 1.0, e)
        kw = dict(agitation=.95, lumiere=np.float32((1, .95, .78)) * g, fond=(.03 * g, .20 * g, .38 * g), echelle=1.05, largeur=1500)
        h0 = yh - g_ * .92                                                               # la mer d'en haut : une vraie étendue d'eau, vue par-dessous
        if h0 > 4:
            hh = int(math.ceil(h0))
            m = np.zeros((hh + 2, W, 3), np.float32)
            N.eau(m, 0.0, self.ch * g, t * .95 + 7, 540, reflet=.22 * e + .06, **kw)
            img[:hh] = m[:hh][::-1]
        N.eau(img, yh + g_ * .55, self.cb * g, t * 1.1, 540, reflet=.22 * e + .06, **kw)
        K.lueur_mouvante(img, t, "E8FFFF", .15 * g, .0045, .40, yh + g_ * .55, H)
        if h0 > 60:
            K.lueur_mouvante(img, t + 5, "E8FFFF", .15 * g, .0045, .40, 0, h0, 72)
        yt, yb = yh - g_ * .92, yh + g_ * .55                                             # les deux mers se quittent : l'eau s'étire en rideaux, puis en filets, et lâche. Rien ne tombe ensuite : il n'a pas encore plu (Genèse 2, 5)
        for k, (xm, larg) in enumerate(((170, 210), (520, 300), (905, 230), (350, 90), (735, 80))):
            f_ = pas(.03, .16, e) * (1 - pas(self.ts + 1.1 + .25 * k, self.ts + 2.2 + .25 * k, t))
            if f_ > .01:
                q = larg * mix(1.0, .16, pas(.10, .95, e))
                K.cascade(img, xm - q / 2, xm + q / 2, yt, yb, t, .80 * f_, 1.25, "F0FFFF", 5 + k)
                K.lueurs(img, [(xm + (j - 1) * q * .4, yb + 6, 60 + 26 * math.sin(5 * t + j + k), "F4FFFF", .42 * f_) for j in range(3)])
            K.ronds_eau(img, xm, yb + 34, t, self.ts + .9 + .5 * k, 210, .17, "F4FFFF", .8, 4, 2.4, yb)
            if k < 3:
                self.em[k].poser(img, t, self.ts + .55 + .4 * k, xm - 70, xm + 70, yb + 8, .55, 560, .9)
        self.ru.poser(img, t, "8CC0D8", .60 * e, plein=True)
        for y in (yh - g_ * .92, yh + g_ * .55):                                          # lisière lumineuse des deux mers
            img += (np.exp(-((np.arange(H) - y) / 5.0) ** 2) * .55 * pas(.02, .3, e))[:, None, None].astype(np.float32) * np.float32((1, .97, .86))
        brume(img, y0 - 40, y1 - 120, "FFFFFF", .34 * e, t, .005, .05, 8)
        brume(img, y1 - 110, y1 + 90, "FFF6E4", .44 * e, t, .006, .05, 6)
        te = tuple(np.float32((1, 1, 1)) * mix(.55, 1.0, e))
        self.haut.poser(img, cam, t, mix(900, 330, e) - 30 * f, 120, 1.0 + .6 * math.sin(math.pi * e), te)
        self.bas.poser(img, cam, t, mix(960, 1420, e) + 30 * f, 150, 1.0 + .7 * math.sin(math.pi * e), None, te)
        self.bu.poser(img, cam, t, .85)
        eclat(img, .86, .38)
        self.po.poser(img, cam, t, .8 * e)
        return img

    def moments(self):
        return [self.t0 + 1.0, self.ts + .8, self.tb + .5, self.tc + .9]

    def sons(self):
        return [(self.t0 - .2, "lac", dict(d=self.t1 - self.t0 + 1)), (self.ts - .5, "montee", dict(d=1.0)), (self.ts + .3, "elevation", dict(d=3.2)), (self.tc, "accord_doux", {})]


# ================================================================ JOUR 3
class JourTrois(Jour):
    """Les eaux se retirent, la terre nue émerge ; une vague de vert la parcourt, l'herbe monte, puis des arbres poussent et donnent leurs fruits."""
    debut = "jour3:debut-0.50"
    transition = ("fondu", .90)
    ref, quand = "Genèse 1, 9-13", "jour3:debut+0.30"
    voile_st = "0E2A24"

    def preparer(self):
        v = self.v
        self.te, self.tv, self.th, self.tse, self.ta, self.tf = v("jour3:terre"), v("jour3:verdure"), v("jour3:dherbe"), v("jour3:semence"), v("jour3:darbres"), v("jour3:fruits")
        self.annonce()
        self.fd = fond([(0, "5AB4D8"), (.24, "A8E0EE"), (.44, "FFF6DE"), (.53, "FFECC0"), (1, "8AB8C8")])
        self.haut = G.MerPlafond(3, "A6E8EE", "5AAED0", 6, 40)
        self.yh = 1015
        # trois terres : la même crête, nue puis verte
        self.sols = []
        for (a, k), (c0, c1), (g0, g1) in ((((1900, 60, 520, 800, 9, 170, 14, 2.6, "montagne"), dict(x=560)), ("D8A878", "9A6A48"), ("A6C49A", "5E9480")),
                                           (((1900, 60, 900, 1128, 3.4, 52, 6, 2.0, "colline"), dict(x=560)), ("C08A58", "7A4C30"), ("7FB070", "3C7450")),
                                           (((1900, 70, 760, 1420, 1.5, 44, 12, 1.7, "colline"), dict(x=560)), ("A06A40", "4A2A1A"), ("5C9458", "1C4634"))):
            w, te_, co, y, z, *q = a
            nu_ = bande(w, te_, co, y, z, *q, c0, c1, None, None, bord=("FFE8C4", .7, 3), **k)
            ve = bande(w, te_, co, y, z, *q, g0, g1, None, (900, (6, 20), 4), bord=("F6FFD0", .7, 3), **k)
            self.sols.append((nu_, ve))
        self.br = []
        for k, (nu_, _) in enumerate(self.sols):                                         # front irrégulier de la verdure
            th, tw = nu_.tex.shape[:2]
            N.graine(70 + k)
            b = N.bruit(tw // 4, th // 4, 1, 2, .020, .026, .3, 4, .55)
            N.graine(7)
            self.br.append(cv2.resize(b, (tw, th), interpolation=cv2.INTER_LINEAR))
        # herbe du premier plan, en gerbes qui montent l'une après l'autre ; quelques épis portent leur semence
        self.he = []
        r = np.random.default_rng(5)
        cr = self.sols[2][0]
        for i in range(17):
            d = Dessin(300, 330)
            V.herbe(d, np.full(300, 318.0), 46, (60, 215), 30 + i, .15, 0, True)
            a = decoupe(d.alpha(), "9CC468", "2E6E44", y0=60, y1=330, bord=("F6FFD0", .5, 2.5), ombre=(0, 4, 8, .35))
            d = Dessin(300, 330)
            for q in range(4):
                V.ble(d, 50 + 66 * q + r.uniform(-18, 18), 322, r.uniform(180, 285), r.uniform(-.10, .14), 60 + 4 * i + q)
            a = O._sur(a, decoupe(d.alpha(), "FFE08A", "A8903A", y0=60, y1=330, bord=("FFFBE0", .5, 2.5), ombre=(0, 4, 8, .35)))
            x = 40 + 110 * i + r.uniform(-20, 20)
            X = int(np.clip(x, 0, cr.crete.shape[0] - 1))
            self.he.append((a, x - 950 + 560, 1420 + cr.crete[X] - cr.tete + r.uniform(14, 60), 1.52, r.uniform(.72, 1.0), x / 1900))
        self.he2 = [(floutex(self.he[i][0], 1.6), x, 1990 + r.uniform(-20, 40), .98, r.uniform(1.7, 2.2), .1 + .8 * k / 8) for k, (i, x) in enumerate(zip((2, 6, 9, 13, 4, 11, 1, 8), (-20, 130, 290, 450, 610, 780, 940, 1090)))]
        # arbres fruitiers
        self.ar = []
        for i, (x, z, h, gen, sol, c0, c1, fr) in enumerate(((330, 3.4, 430, "olivier", 1, "6E9A6A", "2C5842", "8A4AA8"), (820, 3.4, 520, "chene", 1, "7CA85C", "2E5E3E", "E84A2E"), (590, 3.4, 330, "chene", 1, "9CB868", "4A7048", "F2A23A"),
                                                            (150, 1.5, 760, "chene", 2, "4E8452", "14382C", "FF6A3A"), (950, 1.5, 660, "palmier", 2, "548E5A", "184032", "C8742E"))):
            wd, hd = int(h * 1.35), int(h * 1.25)
            d = Dessin(wd, hd)
            bts = []
            if gen == "palmier":
                V.palmier(d, wd / 2, hd - 10, h, 7, tete=bts)
                x0, y0 = bts[0][:2] if bts else (wd / 2, hd - h)
                bts = [(x0 + a, y0 + b) for a, b in ((-34, 44), (0, 60), (36, 42), (-14, 74), (20, 78))]
            else:
                V.arbre(d, wd / 2, hd - 10, h, 21 + i, gen, 1.1, bouts_out=bts)
            tex = decoupe(d.alpha(), c0, c1, lum=[(wd * .4, hd * .3, h * .5, "FFF0A0", .22)], bord=("FFF8D0", .55, 3), ombre=(0, 8, 14, .4), y0=0, y1=hd)
            P = np.array([b[:2] for b in bts])
            r2 = np.random.default_rng(40 + i)
            P = P[r2.permutation(len(P))[:14]] if gen != "palmier" else P
            c = self.sols[sol][0]
            X = int(np.clip(x - 560 + 950, 0, 1899))
            self.ar.append((tex, x, c.y + c.crete[X] - c.tete + (26 if sol == 2 else 12), z, P - np.array([wd / 2, hd - 10]), fr, self.ta - .25 + .20 * i))
        self.fruit = {}
        for c in {a[5] for a in self.ar}:
            d = Dessin(60, 60)
            d.rond(30, 32, 16).plein()
            a = decoupe(d.alpha(), melange(c, "FFFFFF", .35), c, bord=("FFFFFF", .7, 3), ombre=(0, 3, 5, .4), relief=.3)
            self.fruit[c] = a
        self.gr = r.uniform(0, 1, (110, 5))
        self.po = Poussieres(140, 14, (1, .96, .78), 2.4, 400, 1800, (10, -10))
        self.fl = K.Fleurs(8)
        self.pa = [K.Parterre(self.fl, 22, 1395, (1.75, 2.6), 5, (.46, .70), pente_y=150), K.Parterre(self.fl, 30, 1540, (1.02, 1.50), 6, (.34, .56), pente_y=360)]
        self.ro = [(K.roche(a, g, "B07A4E", "5A3622", ("FFE8C4", .7, 3)), x, y, k, e) for a, g, x, y, k, e in ((74, 3, 210, 1168, 1, 0), (52, 5, 300, 1176, 1, 0), (96, 8, 760, 1190, 1, 0), (60, 11, 905, 1172, 1, 0),
                   (150, 14, 860, 1500, 2, 0), (100, 17, 1010, 1535, 2, 0), (120, 21, 70, 1640, 2, 0), (84, 25, 470, 1470, 2, 0), (66, 27, 560, 1700, 2, 0))]
        self.gn, self.pt = K.Graines(26, 5), B.Meteo("petales", 34, 7)
        self.em = [K.Jaillissement(70, 30 + k, "F6FFFF") for k in range(4)]
        self.ru = K.Rubans(6, 420, 1150, 31, 1.0)

    def image(self, t):
        u = self.u(t)
        v = t - self.t0
        cam = Camera(x=-46 + 92 * u, y=18 - 30 * u, z=.05 + .24 * doux(u))
        img = self.fd.copy()
        img *= 1.06                                                                      # clarté étale : aucun astre avant le quatrième jour
        self.haut.poser(img, cam, t, 250, 60, .6, (1.05, 1.05, 1.05), .55)
        brume(img, 150, 640, "FFFFFF", .55, t, .006, .04, 3)
        em = lambda d, f: 1 - rebond(sat((t - self.te + .75 - d) / f), .8)
        fr = (t - self.tv + .35) / 1.9                                                  # front de verdure, de gauche à droite
        fr2 = (t - self.tv + .10) / 1.9

        def terre(k, dy):
            nu_, ve = self.sols[k]
            w = nu_.tex.shape[1]
            q = fr * 1.35 - .12 * k
            if q <= 0:
                nu_.poser(img, cam, dy=dy)
                return
            if q >= 1.25:
                ve.poser(img, cam, dy=dy)
                return
            x = np.arange(w, dtype=np.float32) / w
            e = q - x[None] - .16 * self.br[k]
            m = np.clip(e * 26 + .5, 0, 1)[..., None]
            a = nu_.tex.astype(np.float32) * (1 - m) + ve.tex.astype(np.float32) * m
            lis = np.exp(-(e * 34) ** 2)[..., None] * a[..., 3:4] / 255 * 34
            a[..., :3] = np.minimum(a[..., :3] + lis * np.float32((.8, 1, .5)), a[..., 3:4])
            c = Calque(a.astype(np.uint8), nu_.x, nu_.y, nu_.z, ax=.5, ay=nu_.ay)
            c.poser(img, cam, dy=dy)
        def cailloux(k, dy, z):                                                          # la terre nue a ses pierres, et l'eau y ruisselle encore un instant
            for tex, x, y, q, _ in self.ro:
                if q == k:
                    X, Y_, s = cam.point(x, y + dy, z)
                    if Y_ < H + 200:
                        poser_libre(img, tex, X, Y_, s, 0, 1, ax=.5, ay=.88)
            c = self.sols[k][0]
            f_ = pas(self.te - .5, self.te + .1, t) * (1 - pas(self.te + 1.1, self.te + 2.4, t))
            if f_ > .02:
                for i, (x, l) in enumerate(((130, 60), (390, 34), (640, 80), (930, 46)) if k == 1 else ((250, 90), (700, 60), (980, 110))):
                    X, Y_, s = cam.point(x, c.y + dy + 26, z)
                    if Y_ < H:
                        K.cascade(img, X - l / 2, X + l / 2, Y_, min(Y_ + (300, 520)[k - 1], H), t, .34 * f_, .40, "E8FBFF", 70 + 10 * k + i)
        terre(0, 330 * em(0, 1.6))
        ciel = degrade([(0, "FFF8E4"), (.3, "BFE8F0"), (.7, "6AB8D4"), (1, "2E7CA4")], 40)
        N.eau(img, self.yh + 6, ciel, t * 1.15, 540, reflet=.22, agitation=.80, lumiere=(1, .96, .80), fond=(.07, .31, .43), echelle=1.1, largeur=1500)
        c0 = self.sols[0][0]                                                             # l'eau ruisselle encore des hauteurs qui viennent de sortir
        f_ = pas(self.te - .1, self.te + .9, t)
        if f_ > 0:
            for k, X0 in enumerate((560, 742, 905)):
                xi = int(np.clip(X0 - 560 + 950, 0, 1899))
                X, Y0, s = cam.point(X0, c0.y + c0.crete[xi] - c0.tete + 330 * em(0, 1.6) + 26, c0.z)
                if Y0 < self.yh - 8:
                    K.cascade(img, X - 11, X + 11, Y0, self.yh + 8, t, .85 * f_, .62, "FFFFFF", 40 + k)
                    K.lueurs(img, [(X, self.yh + 6, 46 + 10 * math.sin(6 * t + k), "FFFFFF", .55 * f_)])
                    K.ronds_eau(img, X, self.yh + 30, t, self.te + .8 + .3 * k, 150, .15, "FFFFFF", .8, 4, 2.6, self.yh)
        for k in range(4):                                                               # la mer s'ouvre sur la terre qui monte
            self.em[k].poser(img, t, self.te - .55 + .28 * k, (60, 420, 700, 900)[k], (330, 700, 960, 1080)[k], self.yh + 70, .62, 640, .95)
            K.ronds_eau(img, (200, 560, 830, 420)[k], self.yh + 110 + 30 * k, t, self.te - .6 + .3 * k, 330, .16, "FFFFFF", .8, 4, 2.2, self.yh + 10)
        K.lueur_mouvante(img, t, "F4FFFF", .13, .0048, .45, self.yh + 20, H)
        for k in range(5):                                                               # avant que la terre ne sorte, l'eau frémit déjà
            K.ronds_eau(img, (260, 760, 480, 900, 620)[k], self.yh + (260, 330, 470, 180, 150)[k], t, self.t0 + .15 + .28 * k, (260, 300, 340, 200, 220)[k], .19, "FFFFFF", .75, 4, 2.4, self.yh + 10)
        brume(img, 900, 1120, "FFFFFF", .38, t, .010, .06, 4)
        self.ru.poser(img, t, "86BCD4", .62, plein=True)

        def arbres(z):
            for tex, x, y, z_, P, cf, ta in self.ar:
                if z_ != z:
                    continue
                g = rebond(sat((t - ta) / 1.15), 1.0)
                if g <= .01:
                    continue
                X, Y_, k = cam.point(x, y, z_)
                rot = .012 * math.sin(t * 1.3 + x)
                poser_libre(img, tex, X, Y_, k * g, rot, ax=.5, ay=(tex.shape[0] - 10) / tex.shape[0])
                for i, (fx, fy) in enumerate(P):
                    q = rebond(sat((t - self.tf + .30 - .05 * i) / .5), 1.8)
                    if q > 0:
                        c, s = math.cos(rot), math.sin(rot)
                        FX, FY = X + (fx * c - fy * s) * k * g, Y_ + (fx * s + fy * c) * k * g
                        halo(img, FX, FY, 40 * k, cf, .35 * q)
                        poser_libre(img, self.fruit[cf], FX, FY, k * q * (.62 if z > 2 else 1.0), .1 * math.sin(t + i))
        terre(1, 560 * em(.12, 1.6))
        cailloux(1, 560 * em(.12, 1.6), 3.4)
        arbres(3.4)
        def herbes(L):
            for a, x, y, z, e, q in L:
                g = rebond(sat((t - self.th + .50 - .85 * q) / .9), 1.2)
                if g > .01:
                    X, Y_, k = cam.point(x, y, z)
                    vent = .05 * math.sin(t * 1.7 + x / 130) + .02 * math.sin(t * 4 + x)
                    poser_libre(img, a, X, Y_, k * e * g, vent, ax=.5, ay=.975)
        self.pa[0].poser(img, cam, t, self.th + .15, 1.1, depuis=0, vague=.0011)        # les fleurs s'ouvrent comme une vague, de gauche à droite
        herbes(self.he)                                                                 # derrière la crête : leur pied ne se voit pas
        terre(2, 900 * em(.26, 1.7))
        cailloux(2, 900 * em(.26, 1.7), 1.5)
        K.ombres_nuages(img, t, 1120, H, .16 * pas(self.tv, self.tv + 1.5, t))
        arbres(1.5)
        self.pa[1].poser(img, cam, t, self.tse - .35, 1.0, depuis=0, vague=.0010)
        herbes(self.he2)
        self.gn.poser(img, cam, t, self.tse - .1, 1.0)
        self.pt.poser(img, t, pas(self.ta + .5, self.ta + 1.6, t))
        # la semence : des graines d'or qui s'envolent
        w = t - self.tse + .2
        if w > 0:
            G_ = self.gr
            q = (w / (2.2 + 1.6 * G_[:, 0]) + 0) % 10
            a = np.clip(q * 6, 0, 1) * np.clip((1 - q) * 3, 0, 1)
            x = G_[:, 1] * 1180 - 60 + 260 * q * (.4 + G_[:, 2]) + 30 * np.sin(t * 2 + 9 * G_[:, 3])
            y = 1420 - 60 * G_[:, 4] - 620 * q * (.5 + .7 * G_[:, 3]) + 22 * np.sin(t * 2.6 + 7 * G_[:, 1])
            N.semer(img, np.column_stack([x, y, 2.2 + 2.2 * G_[:, 4], np.tile(col("FFE896"), (110, 1)), a]), 0)
        eclat(img, .86, .38)
        self.po.poser(img, cam, t, .7)
        return img

    def moments(self):
        return [self.t0 + .9, self.te + .9, self.tv + .7, self.ta + .2, self.tf + .7]

    def sons(self):
        return [(self.te - .7, "terre", {}), (self.t0, "lac", dict(d=3.5)), (self.tv - .2, "pousse", {}), (self.th - .1, "pousse", {}), (self.ta - .1, "pousse", {}), (self.tf - .1, "carillon", dict(n=4)), (self.tv, "jardin", dict(d=self.t1 - self.tv + .5))]


# ================================================================ JOUR 4
class JourQuatre(Jour):
    """Au quatrième jour seulement : le soleil se lève et passe, puis la lune, et les étoiles s'allument une à une."""
    debut = "jour4:debut-0.50"
    transition = ("fondu", .90)
    ref, quand = "Genèse 1, 14-19", "jour4:debut+0.30"
    voile_st = "101C40"

    def preparer(self):
        v = self.v
        self.ts, self.tn, self.te = v("jour4:luminaires") - .35, v("jour4:nuit") - .25, v("jour4:etoiles")
        self.yh = 1080
        self.annonce()
        self.so, self.lu = D.soleil(128), D.lune(92, .0)
        self.et = Etoiles(900, 9, -120, 1080, taille=1.15)
        self.et.ordre = np.clip(self.et.ordre * .7 + .3 * self.et.y / 1080, 0, 1)
        pl = lambda d, y: (V.palmier(d, 420, y[420], 330, 3), V.palmier(d, 545, y[545], 250, 8), V.arbre(d, 860, y[860], 280, 5), V.arbre(d, 1130, y[1130], 210, 11, "cypres"),
                           V.arbre(d, 1200, y[1200], 260, 14, "cypres"), V.arbre(d, 1010, y[1010], 190, 21, "olivier"))
        ti, yi, ri = D.ile(1420, 420, 170, 24, 6, "3F6A5C", "1C3B3C", pl)
        self.ile = Calque(ti, 590, 1262, 3.2, ax=.5, ay=ri / ti.shape[0])
        self.b = [bande(1700, 60, 420, 1050, 9, 60, 14, 2.4, "montagne", "8CA8A8", "5A7A82", x=600),
                  bande(1500, 330, 700, 1610, 1.15, 34, 12, 1.9, "colline", "2F5A4C", "12302E",
                        lambda d, y: (V.fougere(d, 190, y[190] + 20, 300, .1, 2), V.fougere(d, 1330, y[1330] + 20, 340, -.1, 5), V.fougere(d, 820, y[820] + 30, 190, 0, 8)),
                        (1100, (30, 110), 9), x=540, bord=("FFE0A8", .6, 3))]
        self.ck = [(0, [(0, "7AC0DC"), (.30, "C4E8EE"), (.565, "FFF4DC"), (1, "9AC0CC")]), (.10, [(0, "8496D8"), (.30, "FFCBA4"), (.565, "FFF2CE"), (1, "9AB8D0")]),
                   (.34, [(0, "4C9CD8"), (.30, "9AD0F0"), (.565, "FFF8E4"), (1, "A0C4DC")]), (.62, [(0, "4A8ED0"), (.30, "A8D2EE"), (.565, "FFF2D4"), (1, "98BCD8")]),
                   (.82, [(0, "5A4AA0"), (.30, "E87A62"), (.565, "FFCB80"), (1, "7A6A98")]), (1, [(0, "070B26"), (.30, "121A4C"), (.565, "46549C"), (1, "182044")])]
        self.nu = [Calque(D.banc_nuages(760, 120, "FFFFFF", "B8C6E0", 3), 180, 560, 9), Calque(D.banc_nuages(900, 140, "FFFFFF", "AEBBD8", 7), 960, 600, 7),
                   Calque(D.banc_nuages(680, 100, "FFFFFF", "C0CBE4", 9), 520, 420, 12)]
        self.gn, self.fi = K.Graines(16, 9), K.Filantes(12, .95, 80, 620)
        self.cs = K.Constellations(11, 3, 120, 960, 190, 640)
        self.to = K.Touffes(26, 1960, (.96, 1.3), 5, "3E7058", "16382E", (90, 300), (.62, 1.0), bord=("FFF0C0", .45, 2.5), etage=130)
        self.fl = K.Parterre(K.Fleurs(6), 15, 1700, (1.0, 1.25), 9, (.34, .52), pente_y=230)

    def etat(self, t):
        a = pas(self.ts, self.tn + .35, t)                                              # 0 : sous l'horizon ; 1 : couché
        ang = math.pi * mix(-.13, 1.06, a)
        sx, sy = 590 - 470 * math.cos(ang), self.yh - (330 if math.sin(ang) > 0 else 600) * math.sin(ang) + 10 + 190 * pas(.86, 1, a)
        m = pas(self.tn, self.te + 1.2, t)
        lx, ly = 1000 - 320 * m, self.yh + 110 - 500 * m
        return sx, sy, lx, ly, pas(self.tn - .10, self.tn + .75, t), a

    def image(self, t):
        sx, sy, lx, ly, nuit, av = self.etat(t)
        haut = sat((self.yh - sy) / 220)
        j = melange
        A = cles(self.ck, min(av, .86) if nuit <= 0 else mix(min(av, .86), 1, nuit))
        img = fond(A)
        cam = Camera(x=-26 + 60 * self.u(t), y=26 - 40 * self.u(t), z=.16 * self.u(t))
        self.et.poser(img, cam, t, nuit, allumage=1.2 * pas(self.te - .30, self.t1 - .2, t))
        leve = pas(self.yh + 150, self.yh - 60, sy)
        if av > 0 and sy < self.yh + 160:
            f = (1 - nuit) * (.15 + .85 * leve)
            halo(img, sx, sy, 560, "FFCB70", .85 * f)
            halo(img, sx, sy, 200, "FFF4D0", 1.0 * f)
            K.trainee(img, lambda q: self.etat(q)[:2], t, 44, 1.7, ("FFD070", "FFF6D0", "FFA040"), 3.2, (-60, 70), 210, f, 4, self.ts, self.tn + .2)          # il sème de l'or derrière lui
            poser_libre(img, self.so, sx, sy, 1, .25 * t, 1)
        self.fi.poser(img, t, nuit * pas(self.te + .6, self.te + 1.2, t))
        self.cs.poser(img, t, self.te - .10, .085, nuit)
        if ly < self.yh + 80:
            halo(img, lx, ly, 420, "A8C0FF", .55 * nuit)
            K.trainee(img, lambda q: self.etat(q)[2:4], t, 34, 1.6, ("DCE6FF", "FFFFFF"), 2.8, (20, 60), 170, .9 * nuit, 6, self.tn)
            poser_libre(img, self.lu, lx, ly, 1.0, -.2, 1)
        for k, n in enumerate(self.nu):
            tn = j(j("FFE6C8", "FFFFFF", haut), "4A5488", nuit)
            n.poser(img, cam, dx=(t - self.t0) * (60 + 20 * k) - 160, teinte=tuple(tn), op=.95)
        teinte = lambda k: tuple(j(j(("FFE4C4", "FFFFFF")[0], "FFFFFF", haut), ("7A88C8", "6474B0", "8090C8")[k], nuit))
        self.b[0].poser(img, cam, teinte=teinte(0))
        ciel = degrade([(0, A[2][1]), (.5, A[1][1]), (1, A[0][1])], 40)
        N.eau(img, self.yh, ciel, t * 1.2, sx if nuit < .5 else lx, reflet=1.1 * (1 - nuit) * pas(self.yh + 60, self.yh - 60, sy) + .55 * nuit,
              agitation=.75, lumiere=j("FFD890", "C8D8FF", nuit), fond=tuple(j("1E5A78", "080C22", nuit)), echelle=1.2, largeur=130)
        x, y, k = cam.point(self.ile.x, self.ile.y, self.ile.z)
        self.ile.poser(img, cam, dy=-4, teinte=tuple(teinte(1) * np.float32((.55, .75, .85))), op=.40, sy=-.42, ymin=y)
        self.ile.poser(img, cam, teinte=teinte(1), ymax=y + 6)
        brume(img, 940, 1230, j("FFF4DC", "5A68A8", nuit), .34, t, .010, .07, 4)
        if nuit < .9 and av > 0:
            rayons_dieu(img, sx, sy, .50 * (1 - nuit) * leve, (1, .86, .60), .82, .9)
        self.b[1].poser(img, cam, teinte=teinte(2))
        K.ombres_nuages(img, t, 1180, H, .22 * (1 - nuit))
        self.to.poser(img, cam, t, 1, teinte(2), ordre=(1.12, 9))
        fe = pas(self.tn + .3, self.tn + 1.6, t)                                         # les fleurs se referment à la nuit
        for x, y, z, e, s, p in self.fl.q:
            X, Y_, k = cam.point(x, y, z)
            self.fl.f.poser(img, X, Y_, e, mix(1, .45, fe), s * k * 2.1 / z ** .8, .06 * math.sin(1.4 * t + p + x / 260), 1, teinte(2))
        self.to.poser(img, cam, t, 1, teinte(2), ordre=(0, 1.12))
        self.gn.poser(img, cam, t, self.t0 - 2, .9 * (1 - nuit))
        eclat(img, .82, .40)
        return img

    def moments(self):
        return [self.t0 + 1.0, self.ts + .9, self.ts + 2.2, self.tn + .8, self.te + 1.0]

    def sons(self):
        return [(self.ts + .1, "carillon", dict(n=2)), (self.tn, "carillon", dict(n=2)), (self.te, "etoiles", dict(d=1.8)), (self.t0, "vent", dict(d=3.0)), (self.tn, "nuit", dict(d=self.t1 - self.tn + 1))]


# ================================================================ PREMIÈRE ÉNIGME
class Enigme1(Plan):
    """Une galerie d'arches dans la nuit : le quatrième jour, avec son soleil ; puis on remonte jusqu'au premier, éclairé sans soleil."""
    debut = "enigme1:debut-0.45"
    transition = ("etoile", .90, dict(cy=900))
    etalon = "neutre"
    voile_st = "080A1E"
    PASX = 820

    def preparer(self):
        v = self.v
        self.tt, self.ts, self.td, self.tl = v("enigme1:talmud"), v("enigme1:soleil"), v("enigme1:dou"), v("enigme1:lumiere")
        self.ta = [G.tableau(k) for k in (1, 2, 3, 4)]
        self.fd = fond([(0, "0A0C26"), (.40, "1E2258"), (.62, "3A2E5E"), (1, "0A0814")])
        self.so = D.soleil(66)
        self.et = Etoiles(700, 12, -200, 1500, -600, W + 900)
        self.dal = fond([(0, "1A1A44"), (1, "05050F")])
        self.po = Poussieres(170, 18, (1, .88, .62), 2.4, 0, H, (5, -10))
        self.lp, self.fi = K.Lampions(24, 5, (1.25, 4.6), (-300, 3 * self.PASX + W + 700)), K.Filantes(15, 1.3, 60, 520)

    def camx(self, t):
        return self.PASX * (3 + .62 * (1 - sortie((t - self.t0 + .4) / 2.6, 2.4)) - 3 * doux((t - self.td + .35) / max(self.tl + .75 - self.td, .8)))

    def image(self, t):
        cx = self.camx(t)
        img = self.fd.copy()
        cam = Camera(x=cx, y=0, z=.05 * self.u(t))
        self.et.poser(img, Camera(x=cx * 4, z=.05), t, .9)
        self.fi.poser(img, t, .9)
        zo = 1 + .20 * pas(self.t0 + 1.2, self.td - .2, t) * (1 - pas(self.td - .2, self.td + .5, t)) + .14 * pas(self.tl + .2, self.t1 + .4, t)
        ys = 1330
        img[ys:] = self.dal[ys:]
        for k in range(4):                                                              # reflets, puis tableaux
            X, Y_, s = cam.point(540 + self.PASX * k, ys, 1.0)
            if -500 < X < W + 500:
                e = 1.02
                h = self.ta[k].shape[0]
                act = math.exp(-((X - 540) / 330) ** 2)
                for sy, op in ((-1, .40), (1, 1)):
                    M = [[e, 0, X - e * self.ta[k].shape[1] / 2], [0, sy * e, ys - 34 - sy * e * (h - 60) if sy > 0 else ys + 30 + e * (h - 60)]]
                    g = mix(.46, 1.08, act)
                    N.poser(img, self.ta[k], M, op, (g, g, g), 0, False, None if sy > 0 else ys, None)
                halo(img, X, 900, 560, ("FFE4A8", "8AD8F0", "A8E08A", "FFCB70")[k], .34 * act)
        N.voile(img, np.exp(-np.abs(np.arange(240) * 8 - ys) / 60.0).astype(np.float32)[:, None] * np.ones((1, 135), np.float32), col("FFD9A0"), .16)
        # le premier jour : la lumière déborde du tableau ; au quatrième, c'est le soleil
        X1, X4 = 540 - cx, 540 + 3 * self.PASX - cx
        p = pas(self.tl - .2, self.tl + .6, t)
        if -300 < X1 < W + 300 and p > 0:
            halo(img, X1, 1010, 560, "FFE2A0", .42 * p * (1 + .06 * math.sin(t * 3)))
            rayons_dieu(img, X1, 1010, .32 * p, (1, .88, .62), .84, .9)
        q = pas(self.ts - .2, self.ts + .3, t) * (1 - pas(self.td, self.td + .6, t))
        if -200 < X4 < W + 300:                                                         # le soleil tourne dans sa fenêtre
            poser_libre(img, self.so, X4 - 103, 699, 1 + .05 * q, .42 * t, 1, teinte=(mix(.5, 1.05, math.exp(-((X4 - 540) / 330) ** 2)),) * 3)
        if q > 0:
            halo(img, X4 - 103, 699, 330, "FFC860", .60 * q * (1 + .10 * math.sin(t * 2.6)))
        b = img[ys:]                                                                    # le sol est une eau calme : les reflets y ondulent
        y = np.arange(b.shape[0], dtype=np.float32)
        dx = (2 + .030 * y) * np.sin(y / (7 + .030 * y) - t * 3.4) + (1 + .010 * y) * np.sin(y / 31 + t * 1.7)
        img[ys:] = cv2.remap(b, np.arange(W, dtype=np.float32)[None] + dx[:, None], np.repeat(y[:, None], W, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        self.lp.poser(img, Camera(x=cx * 1.15), t, ys, 720)                              # des lampes dérivent sur l'eau calme, et passent quand on remonte la galerie
        if p > 0 and -300 < X1 < W + 300:                                                # la lumière du premier jour déborde en grains
            K.envol(img, t, X1 - 230, X1 + 230, 1290, 1000, 90, 3.0, ("FFE2A0", "FFFFFF"), 3.0, 120, .95 * p, 9)
        if q > 0:
            K.trainee(img, lambda b: (X4 - 103 + 86 * math.cos(3.2 * b), 699 + 86 * math.sin(3.2 * b)), t, 50, 1.0, ("FFD070", "FFF2C0"), 2.8, (0, 30), 70, .95 * q, 11)
        img = G.recadrer(img, zo, 540, 1000)
        eclat(img, .76, .45)
        self.po.poser(img, Camera(x=cx * .6), t, .8)
        return img

    def textes(self, img, t):
        reference(img, t, self.tt - .10, "Talmud de Babylone", "Haguiga 12a", self.t1 - .1, y=284)

    def moments(self):
        return [self.t0 + 1.0, self.ts + .4, self.td + .75, self.t1 - .5]

    def sons(self):
        return [(self.t0, "cloche", {}), (self.t0, "nuit", dict(d=self.t1 - self.t0 + .5)), (self.ts, "accord_doux", {}), (self.td - .2, "elevation", dict(d=1.8)), (self.tl, "souffle_doux", {})]


class LampeBasile(Plan):
    """Une table de travail, la nuit, à Césarée : une lampe à huile. La flamme se détache de la lampe : la lampe la porte, elle n'est pas la flamme."""
    debut = "lampe:debut-0.45"
    transition = ("fondu", .80)
    etalon = "neutre"
    voile_st = "120A10"

    def preparer(self):
        v = self.v
        self.tl, self.tp, self.tn = v("lampe:lampe"), v("lampe:porte"), v("lampe:nest")
        self.fd = G.mur_etude()
        self.nuit = fond([(0, "1E2A70"), (.34, "4456A4"), (.52, "A488B4"), (1, "4A3E74")])
        self.et = Etoiles(320, 9, 100, 1100)
        self.vi = B.ville(1200, 330, 4, "5A4A78", "241C3E", "FFCE7A", .55)
        self.lampe = B.lampe(560)
        # table et codex
        d = Dessin(1500, 640)
        d.c.rectangle(0, 60, 1500, 580)
        d.plein()
        self.table = decoupe(d.alpha(), "8A5230", "2E160C", bord=("FFD9A0", .7, 5), ombre=(0, -10, 20, .5), relief=.2, y0=60, y1=640)
        self.livres = []
        for k, (L, h, c0, c1) in enumerate(((430, 84, "8A2E2A", "4A1414"), (390, 70, "2E5A7A", "14304A"), (350, 62, "B8863E", "6A4418"))):
            d = Dessin(L + 60, h + 60)
            d.c.rectangle(30, 30, L, h)
            d.plein()
            a = decoupe(d.alpha(), c0, c1, bord=("FFE8C0", .6, 3), ombre=(0, 6, 10, .5), relief=.3)
            d = Dessin(L + 60, h + 60)
            d.c.rectangle(30, 30 + h * .20, L - 26, h * .60)
            d.plein()
            self.livres.append((O._sur(a, decoupe(d.alpha(), "F4E4BE", "C8AC78", ombre=None, relief=.2)), h))
        self.rl = [G.rouleau(330), G.rouleau(300, "DDBE88", "8E6236")]
        self.po = Poussieres(160, 21, (1, .84, .56), 2.3, 100, 1700, (4, -8), (.4, 2.2))
        self.te = K.Tenture(250, 1010, "9A4A52", "4A1E34", motif=lambda d, x, y: d.ligne([(x, y - 17), (x + 11, y), (x, y + 17), (x - 11, y)], True).plein())
        self.fi = K.Filantes(17, 1.25, 260, 700)
        r = np.random.default_rng(6)
        self.fen = [(x, y, r.uniform(0, TAU), r.uniform(.5, 1)) for x, y in zip(r.uniform(255, 865, 26), r.uniform(985, 1042, 26))]           # fenêtres qui s'allument une à une

    def flamme(self, t):
        """(x, y, avancée) de la flamme ; elle quitte la lampe au mot « n'est »."""
        m = doux((t - self.tn + .10) / 1.1)
        return 847 - 150 * m, 1297 - 400 * m, m                                          # posée sur le bec tant que la voix dit « elle porte le feu »

    def image(self, t):
        u = self.u(t)
        f = pas(self.tl - .10, self.tl + .35, t)
        fx, fy, m = self.flamme(t)
        cam = Camera(x=-16 + 30 * u, y=8 - 14 * u, z=.07 * u)
        img = self.nuit.copy()
        self.et.poser(img, cam, t, .9)
        X, Y_, k = cam.point(560, 1030, 8)
        self.vi.poser(img, X, Y_, .66 * k)
        self.fi.poser(img, t, .95)
        for i, (x, y, p, s) in enumerate(self.fen):
            q = pas(self.t0 - .3 + .12 * i, self.t0 + .1 + .12 * i, t)
            X, Y_, k = cam.point(x, y, 8)
            N.semer(img, np.float32([[X, Y_, 3.4 * s, *col("FFD88A"), q * (.75 + .25 * math.sin(5 * t + p))], [X, Y_, 13 * s, *col("FFB85A"), .35 * q]]), 0)
        X, Y_, k = cam.point(560, 960, 3.0)
        poser_libre(img, self.fd, X, Y_, k * .98, 0, ax=.5, ay=1130 / 2300)
        X, Y_, k = cam.point(74, 330, 2.7)                                              # deux tentures, soulevées par l'air du soir
        self.te.poser(img, X, Y_, t, .88 * k, 1, .9)
        X, Y_, k = cam.point(1046, 330, 2.7)
        self.te.poser(img, X, Y_, t + 1.3, .88 * k, -1, .9)
        for i, (r, x, y, z) in enumerate(((self.rl[0], 190, 1296, 2.2), (self.rl[1], 236, 1236, 2.3))):
            X, Y_, k = cam.point(x, y, z)
            r.poser(img, X, Y_, k * .92, (.03, -.05)[i])
        X, Y_, k = cam.point(540, 1290, 1.8)
        poser_libre(img, self.table, X, Y_, k, 0, ax=.5, ay=60 / 640)
        y = 1330
        for a, h in self.livres:
            X, Y_, k = cam.point(330, y, 1.6)
            poser_libre(img, a, X, Y_, k * .95, 0, ax=.5, ay=.5)
            y -= h * .93
        v = 1 + 1.7 * (G.vacille(t) - 1)
        G.eclairer(img, [(fx, fy - 40, 560 + 200 * m, "FFD094", 1.05 * f * v), (560, 720, 800, "A4B6F6", 1.15), (540, 1480, 760, "FFA868", .42 + .10 * f * v)], (.42, .42, .56))
        X, Y_, k = cam.point(560, 1412, 1.45)
        g = mix(np.float32((.78, .74, .82)), np.float32((1.0, .90, .74)), f) * (1 - .38 * m)
        self.lampe.poser(img, X, Y_, k * 1.0, 0, teinte=tuple(g))
        if f > 0:
            e = 1 + .35 * m
            halo(img, fx, fy - 90, 400 + 120 * m, "FF9A3E", .38 * f * v)
            B.feu(img, fx, fy, 112 * e, 300 * e * v * f, t, f, 7)
            halo(img, fx, fy - 70 * e, 105 * e, "FFE9B0", .36 * f * v)
            K.trainee(img, lambda q: (self.flamme(q)[0] + 14 * math.sin(9 * q), self.flamme(q)[1] - 60), t, 30, 1.5, ("FFB050", "FFE0A0", "FF7A2A"), 2.6, (14, -330), 90, .95 * f, 13, self.tl)
        if 0 < m:                                                                       # l'écart entre la lampe et la flamme
            w = pas(.35, 1, m)
            P = [[mix(847, fx, a), mix(1290, fy + 14, a), 4.0, *col("FFE9B0"), .85 * w * (.55 + .45 * math.sin(t * 4 - 9 * a))] for a in np.linspace(.08, .90, 13)]
            N.semer(img, np.float32(P), 0)
        r = doux((t - self.t0 + .1) / (self.tl - self.t0 + .1))                            # on part de la fenêtre et de la ville, puis on recule jusqu'à la table
        img = G.recadrer(img, mix(1.62, 1.0, r) + .10 * doux((t - self.tl - .1) / (self.t1 - self.tl + .4)), 560, mix(760, 960, r))
        eclat(img, .76, .45)
        self.po.poser(img, cam, t, .3 + .6 * f)
        return img

    def textes(self, img, t):
        reference(img, t, self.v("lampe:basile") - .1, "Basile de Césarée, IVe siècle", "Hexaéméron, homélie 6", self.t1 - .1, 4.6, y=1084)

    def moments(self):
        return [self.t0 + 1.2, self.tl + .5, self.tn - .2, self.t1 - .4]

    def sons(self):
        return [(self.t0, "nuit", dict(d=3.0)), (self.tl - .05, "embrase", {}), (self.tl, "feu", dict(d=self.t1 - self.tl + .5)), (self.tn - .05, "souffle_doux", {})]


class SoleilPorte(Plan):
    """La lumière est là, seule ; un disque éteint vient la porter : c'est le soleil du quatrième jour."""
    debut = "lampe:pour-0.35"
    transition = ("fondu", .70)
    etalon = "neutre"
    voile_st = "140E20"

    def preparer(self):
        v = self.v
        self.ts, self.tp, self.ta = v("lampe:soleil"), v("lampe:porte#2"), v("lampe:avant")
        self.nuit = fond([(0, "141A48"), (.42, "3A3A80"), (.62, "8A5A80"), (1, "1E1838")])
        self.jour_ = fond([(0, "4C8CD0"), (.34, "9CCCEC"), (.60, "FFE8BC"), (1, "E8A860")])
        self.so = D.soleil(210)
        d = Dessin(560, 560)
        d.rond(280, 280, 214).plein()
        a = decoupe(d.alpha(), "8A7088", "3E3048", bord=("FFE2B0", .6, 5), ombre=(0, 12, 24, .5), relief=.3)
        d = Dessin(560, 560)
        for r, e in ((196, 3), (150, 2), (104, 2)):
            d.rond(280, 280, r).trait(e)
        O.petales(d, 280, 280, 108, 190, 16, .55).trait(2.4)
        self.eteint = O._sur(a, decoupe(d.alpha(), "D8B890", "9A7A6A", ombre=None, relief=.2, grain=0))
        self.nu = [Calque(D.banc_nuages(1100, 200, "FFFFFF", "C0B8D8", 5), 150, 1420, 5), Calque(D.banc_nuages(1200, 220, "FFFFFF", "B0A8D0", 8), 960, 1530, 3), Calque(D.banc_nuages(1500, 300, "FFFFFF", "9A94C4", 11), 420, 1750, 1.6)]
        self.po = Poussieres(200, 27, (1, .92, .70), 2.6, 200, 1700, (3, -8))
        r = np.random.default_rng(8)
        self.nl = [Calque(D.banc_nuages(r.uniform(560, 900), r.uniform(90, 150), "FFFFFF", "C8C0E0", 20 + k), x, y, z) for k, (x, y, z) in enumerate(((60, 420, 9), (930, 330, 11), (1020, 700, 7), (20, 760, 6), (560, 180, 13), (1010, 1190, 4.4), (60, 1180, 4.0)))]
        self.pr = [Calque(floutex(D.banc_nuages(1300, 300, "FFFFFF", "8A84BC", 40 + k), 3), x, y, z) for k, (x, y, z) in enumerate(((-160, 1880, 1.05), (1230, 1900, .95)))]

    def image(self, t):
        m = doux((t - self.tp + .35) / 1.15)                                              # le disque rejoint la lumière
        l = pas(.72, 1.0, m)
        img = cv2.addWeighted(self.nuit, 1 - .85 * l, self.jour_, .85 * l, 0)
        cam = Camera(x=14 * math.sin(t * .6), z=.05 * self.u(t))
        x, y = 540, 880
        v_ = t - self.t0
        for k, c in enumerate(self.nl):                                                  # le ciel est plein de nuages qui passent, à des vitesses différentes
            c.poser(img, cam, dx=(-1 if k % 2 else 1) * (26 + 11 * k) * v_, op=.92, teinte=tuple(mix(np.float32((.46, .44, .74)), np.float32((1, .97, .93)), l)))
        for k, c in enumerate(self.nu[:2]):
            c.poser(img, cam, dx=(56, -44)[k] * (t - self.t0), teinte=tuple(mix(np.float32((.52, .48, .74)), np.float32((1, .95, .90)), l)))
        rayons_dieu(img, x, y, .26 * (1 - l), (1, .90, .70), .86, .95, 40, .970)
        for k in range(3):                                                               # des grains de lumière tournent autour de la clarté, comme s'ils attendaient quelqu'un pour la porter
            K.trainee(img, lambda q, k=k: (x + (300 + 60 * k - 200 * pas(self.tp - .2, self.tp + .8, q)) * math.cos((1.5 - .25 * k) * q + TAU * k / 3),
                                           y + (300 + 60 * k - 200 * pas(self.tp - .2, self.tp + .8, q)) * .92 * math.sin((1.5 - .25 * k) * q + TAU * k / 3)), t, 46, 1.5, ("FFE6A8", "FFFFFF", "FFC870"), 3.0, (0, 0), 60, .95, 50 + k)
        v = 1 + .05 * math.sin(t * 2.4)
        halo(img, x, y, 620, "FFD890", .75 * v)
        halo(img, x, y, 230, "FFF6DC", 1.25 * v)
        halo(img, x, y, 90, "FFFFFF", 1.3)
        r = np.linspace(0, TAU, 7)[:-1] + .12 * t                                       # la lumière seule : une clarté sans bord, quelques cercles qui s'en vont
        for q in range(3):
            w = ((t * .55 + q / 3) % 1)
            d = Dessin(W // 4, H // 4)
            d.rond(x / 4, y / 4, (60 + 520 * w) / 4).trait(3.6)
            N.ajouter(img, cv2.GaussianBlur(d.alpha(), (0, 0), 1.6)[..., None] * col("FFE8B0"), .62 * (1 - w) * (1 - l) * min(w * 6, 1), True)
        del r
        X = x + 1050 * (1 - m)
        Y_ = y + 180 * (1 - m) ** 2
        if m < 1 or True:
            a = 1 - pas(.80, 1.0, m)
            if a > 0:
                poser_libre(img, self.eteint, X, Y_, .98, -.5 * (1 - m), a if m > .8 else 1, teinte=tuple(np.float32((1, 1, 1)) * (.9 + .5 * m)))
        if l > 0:
            halo(img, x, y, 760, "FFC860", .80 * l)
            poser_libre(img, self.so, x, y, .92 + .08 * ressort(l), .55 * t, l)
            halo(img, x, y, 250, "FFF4D0", .45 * l)
            rayons_dieu(img, x, y, .55 * l, (1, .86, .58), .82, .95, 48, .972)
        self.nu[2].poser(img, cam, dx=-48 * (t - self.t0), teinte=tuple(mix(np.float32((.50, .46, .72)), np.float32((1, .93, .86)), l)))
        for k, c in enumerate(self.pr):
            c.poser(img, cam, dx=(80, -90)[k] * v_, teinte=tuple(mix(np.float32((.42, .38, .66)), np.float32((1, .90, .80)), l)))
        eclat(img, .80, .42)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.t0 + .8, self.tp + .1, self.t1 - .5]

    def sons(self):
        return [(self.t0, "accord_doux", {}), (self.tp - .4, "roue", dict(d=1.0)), (self.tp + .55, "lumiere", {})]


# ================================================================ JOUR 5
class Plongee(Jour):
    """On passe sous la surface : bulles, bancs de poissons, jardins de corail ; un très grand poisson passe tout près."""
    debut = "jour5:debut-0.50"
    transition = ("lumiere", .90, dict(cx=540, cy=880, c=(1, .95, .80)))              # la clarté emplit l'écran : jamais deux soleils superposés
    ref, quand = "Genèse 1, 20-23", "jour5:plonge>+0.90"
    voile_st = "06304E"

    def preparer(self):
        v = self.v
        self.tp, self.te, self.tg = v("jour5:plonge>"), v("jour5:remplissent"), v("jour5:grands")      # on passe sous la surface juste après le mot, dans le silence
        self.annonce()
        self.air = fond([(0, "3E90CC"), (.35, "A8DCEE"), (.52, "FFF2CC"), (1, "8AC4D4")])
        self.eau_ = fond([(0, "C4F6F2"), (.10, "7ADAE0"), (.34, "2C9CB8"), (.66, "14608C"), (1, "082C5A")])
        self.so = D.soleil(90)
        self.bu = Bulles(90, 4, (-60, W + 60), (100, H + 120), (.7, 4.5), (14, 44), 420)
        self.gp = G.GrandPoisson(1180, "F2B860", "7A3228", 18, 2)
        self.gp2 = G.GrandPoisson(620, "7AD0D8", "1E5A8A", 14, 5, ecaille="DFFBFF")
        self.b1, self.b2, self.b3 = G.Banc(60, (16, 34), 1), G.Banc(46, (24, 48), 4, (("FFE9A8", "E89A3A"), ("FFD0C0", "D8604A"))), G.Banc(40, (14, 28), 7, (("D8FBFF", "4AA8C8"),))
        cor = lambda g, q: (lambda d, y: [self.corail(d, x, y[x], h, g + i) for i, (x, h) in enumerate(q)])
        self.f = [bande(1900, 260, 420, 1560, 5, 30, 81, 2.2, "colline", "2E7C9C", "124A72", cor(3, ((150, 170), (420, 120), (760, 200), (1120, 150), (1500, 190), (1740, 130))), None, x=560, bord=("BFF6F4", .5, 3)),
                  bande(1900, 420, 460, 1690, 2.6, 34, 85, 2.0, "colline", "1C5C80", "0A3058", cor(11, ((260, 330), (640, 210), (1010, 300), (1420, 360), (1700, 220))), (500, (20, 90), 3), x=560, bord=("9AEAF0", .5, 3)),
                  bande(1700, 620, 420, 1850, 1.2, 26, 89, 1.7, "colline", "0C3458", "041428", cor(21, ((120, 520), (1560, 560), (420, 260))), (600, (60, 190), 7), x=540, bord=("7AD8E8", .45, 3))]

        P = (("FF9A7A", "A8344A"), ("FFC46A", "C8602A"), ("D8A0F0", "6A3A9A"), ("FFE48A", "D88A2A"), ("FF8AA8", "9A2A5A"))
        self.co = [(G.corail(h, g, *P[c]), x, y, z) for h, g, c, x, y, z in ((250, 1, 0, 130, 1700, 2.6), (190, 2, 2, 330, 1722, 2.6), (300, 4, 1, 900, 1706, 2.6), (210, 6, 4, 720, 1724, 2.6), (170, 5, 3, 540, 1730, 2.6),
                                                                       (470, 7, 4, 40, 1930, 1.2), (430, 3, 1, 1030, 1925, 1.2), (330, 8, 2, 820, 1950, 1.2))]

        self.al = K.Algues(12, 1830, 5, (420, 900), z=(1.8, 3.4))
        self.al.q = [(x, y + 60 * (3.4 - z), z, k, s, p) for x, (_, y, z, k, s, p) in zip((60, 980, 240, 1130, -40, 860, 1290, 140, 1210, 30, 1420, 1080), self.al.q)]          # le milieu reste ouvert
        self.me = K.Meduses(4, 9)
        self.me.q = [(x, y, z, p, c, a) for (x, y), (_, _, z, p, c, a) in zip(((230, .16), (900, .40), (520, .0), (1120, .78)), self.me.q)]
        self.tt, self.ra = K.Nageur("tortue", 330), K.Nageur("raie", 360)
        self.nu = [Calque(D.banc_nuages(760, 130, "FFFFFF", "C8DCF0", 61 + k), x, y, z) for k, (x, y, z) in enumerate(((180, 400, 6), (1010, 760, 5), (420, 830, 8)))]
        self.ru = K.Rubans(5, 260, 900, 61, 1.2)
        self.ec = [K.Jaillissement(120, 50 + k, "FFFFFF") for k in range(2)]

    @staticmethod
    def corail(d, x, y, h, g):
        """Corail ou algue de papier, selon la graine."""
        r = np.random.default_rng(g)
        if g % 3 == 0:
            for k in range(5):
                a = (k - 2) * .16 + r.normal(0, .04)
                P = [(x + math.sin(a) * h * u * 1.1 + 16 * math.sin(5 * u + k), y - h * u * (1 - .10 * abs(k - 2))) for u in np.linspace(0, 1, 8)]
                for i in range(7):
                    d.ligne([P[i], P[i + 1]]).trait(h * .055 * (1.15 - .85 * i / 7))
        elif g % 3 == 1:
            V.fougere(d, x, y + 6, h * .95, .05, g)
        else:
            V.arbre(d, x, y + 4, h * .85, g, "mort")
            for _ in range(26):
                a, q = r.uniform(-1.2, 1.2), r.uniform(.45, .95) * h
                d.rond(x + math.sin(a) * q * .62, y - math.cos(a) * q * .86, h * r.uniform(.016, .034)).plein()

    def coraux(self, img, cam, t, z, op):
        for a, x, y, z_ in self.co:
            if z_ == z:
                X, Y_, k = cam.point(x, y, z)
                poser_libre(img, a, X, Y_, k, .035 * math.sin(t * 1.2 + x), op, teinte=(.80, .92, 1.0) if z > 2 else (.92, .96, 1.0), ax=.5, ay=.98)

    def image(self, t):
        v = t - self.t0
        s = doux((t - self.tp + .30) / 1.15)                                              # 0 : au-dessus ; 1 : dessous
        ys = mix(1010, -420, s)                                                           # hauteur de la surface à l'écran
        cam = Camera(x=30 * math.sin(t * .5) + 26 * v, y=mix(-240, 0, s) - 10 * v, z=.10 * s + .05 * v)
        img = self.eau_.copy()
        if ys > -200:
            y = np.clip((np.arange(H) - ys) / (H - 0) + 0, 0, 1)
            i = np.clip(y * (H - 1), 0, H - 1).astype(int)
            img[:] = self.eau_[i, np.arange(W)[None]] if False else self.eau_[i]
        # sous l'eau
        fl = pas(.35, 1, s)
        if s > .05:
            for i in range(6):
                a = math.pi / 2 + (i - 2.5) * .16 + .05 * math.sin(t * .6 + i)
                D.faisceau(img, 620 + 40 * i, ys - 260, 620 + 40 * i + math.cos(a) * 2100, ys - 260 + math.sin(a) * 2100, 24, 150, "E4FFF8", .30 * fl, t, i)
            self.f[0].poser(img, cam)
            self.me.poser(img, cam, t - self.tp, 640, 1300, fl, (.86, .95, 1.05))
            self.b3.poser(img, cam, t, 300 + 46 * v, 900, 300, 150, 1, fl, (.75, .95, 1.05))
            q = (t - self.te + .5) / 6.5                                                  # une raie plane au fond
            if 0 < q < 1:
                self.ra.poser(img, mix(1240, -220, q), 1170 - 210 * q + 36 * math.sin(1.3 * t), t, .66, math.pi + .30 + .10 * math.sin(.9 * t), fl, .50, (.80, .95, 1.1))
            brume(img, 1100, 1700, "3AA0C0", .35 * fl, t, .007, .04, 3)
            self.f[1].poser(img, cam)
            self.al.poser(img, cam, t, fl, (.86, .96, 1.0), 1.0, (2.2, 9))
            self.coraux(img, cam, t, 2.6, fl)
            K.lueur_mouvante(img, t, "D8FFF4", .22 * fl, .0050, .55, 1180, H)
            self.b1.poser(img, cam, t, 980 - 74 * (t - self.te), 1330, 330, 110, -1, pas(self.te - .8, self.te, t))
            g2 = (t - self.te - .1) / 5.0
            if 0 < g2 < 1:
                poser_libre(img, self.gp2.texture(t, .7), mix(-420, 1500, g2), 720 + 30 * math.sin(t), .80, .05 * math.sin(t * .8), 1, teinte=(.80, .95, 1.0))
            self.bu.poser(img, cam, t, fl, 1.4)
            # le très grand poisson : il vient de la droite et passe tout près
            q = (t - self.tg + .95) / 4.3
            if 0 < q < 1:
                X = mix(2150, -1150, q)
                e = 1.18 + .28 * math.sin(math.pi * q)
                yy = 960 - 90 * math.sin(math.pi * q) + 26 * math.sin(t * 1.6)
                halo(img, X, yy, 620, "FFD890", .18)
                poser_libre(img, self.gp.texture(t, .55), X, yy, e, -.05 * math.cos(math.pi * q), 1, sx=-1)
            q = (t - self.te + .15) / 5.2                                                 # une tortue remonte vers la lumière
            if 0 < q < 1:
                self.tt.poser(img, mix(-240, 1010, q), 1420 - 860 * q ** 1.15 + 20 * math.sin(1.5 * t), t, .95 - .25 * q, -.62 + .10 * math.sin(1.1 * t), fl, .62, (.92, 1.0, 1.0))
                K.trainee(img, lambda b: (mix(-240, 1010, (b - self.te + .15) / 5.2) - 60, 1420 - 860 * max((b - self.te + .15) / 5.2, 0) ** 1.15), t, 14, 1.6, "E8FFFF", 4.0, (0, -120), 60, .8 * fl, 15, self.te)
            self.b2.poser(img, cam, t, 250 + 70 * (t - self.te), 1480, 330, 90, 1, pas(self.te - .2, self.te + .8, t))
            self.al.poser(img, cam, t, fl, (.72, .86, .96), 1.1, (0, 2.2))
            self.coraux(img, cam, t, 1.2, fl)
            self.f[2].poser(img, cam, dx=8 * math.sin(t * 1.1))
            self.bu.poser(img, cam, t, fl, 0, 1.4)
            rayons_dieu(img, 620, max(ys, -200) - 60, .30 * fl, (.80, 1, .96), .80, .95)
        # au-dessus : le ciel, puis la surface qui monte dans l'image
        if s < .9:                                                                       # sous la ligne d'eau, on devine déjà la lumière et les bulles
            K.lueur_mouvante(img, t, "D8FFF8", .20 * (1 - s), .0046, .55, max(ys, 0) + 20, H)
            self.bu.poser(img, Camera(), t, .55 * (1 - fl), 1.4)
        if ys > -120:
            m = np.clip((ys + 26 * np.sin(np.arange(W) / 150 + t * 2.0) + 12 * np.sin(np.arange(W) / 61 - t * 2.7))[None] - np.arange(H)[:, None] + .5, 0, 1).astype(np.float32)
            a = self.air.copy()
            halo(a, 700, 560, 520, "FFE0A0", .8)
            poser_libre(a, self.so, 700, 560, 1, .2 * t)
            yh = 860 + (ys - 1010) * .5
            if yh < H - 40:
                N.eau(a, yh, degrade([(0, "FFF4D0"), (.4, "9AD8E8"), (1, "3E8CB8")], 40), t * 1.2, 700, reflet=1.0, agitation=.9, lumiere=(1, .92, .70), fond=(.05, .26, .40), echelle=1.1, largeur=150)
            for k, c in enumerate(self.nu):
                c.poser(a, Camera(y=(1010 - ys) * .9), dx=(40, -30, 22)[k] * v)
            self.ru.poser(a, t, "84BCDA", .55, plein=True)
            N.fondre(img, a, m)
            li = np.exp(-(((ys + 26 * np.sin(np.arange(W) / 150 + t * 2.0) + 12 * np.sin(np.arange(W) / 61 - t * 2.7))[None] - np.arange(H)[:, None]) / 9.0) ** 2)
            img += (li * .85)[..., None].astype(np.float32) * np.float32((.92, 1, 1))
        for k in range(2):
            self.ec[k].poser(img, t, self.tp - .02 + .10 * k, 240, 840, 1010, 1.05, 1050, .95, 1500)
        w = (t - self.tp - .10) / .9
        if 0 < w < 1:                                                                   # l'éclaboussure du plongeon
            halo(img, 540, 900, 900, "F4FFFF", .75 * (1 - w) ** 1.5 * min(w * 7, 1))          # elle monte en quelques images : pas d'éclair
        eclat(img, .84, .36)
        return img

    def moments(self):
        return [self.t0 + .7, self.tp + .45, self.te + 1.0, self.tg + .75, self.t1 - .5]

    def sons(self):
        return [(self.t0, "lac", dict(d=2.0)), (self.tp + .05, "plouf", {}), (self.tp + .3, "sous_eau", dict(d=self.t1 - self.tp)), (self.tg - .2, "elevation", dict(d=2.6))]


class Oiseaux(Plan):
    """On remonte vers la lumière : les oiseaux quittent l'eau et montent autour de nous."""
    debut = "jour5:lahaut-0.40"
    transition = ("lumiere", .80, dict(cx=540, cy=300, c=(.90, 1.0, 1.0)))
    etalon = "genese"
    voile_st = "1A3A60"

    def preparer(self):
        self.tc = self.v("jour5:ciel")
        self.fd = fond([(0, "2E7CC8"), (.30, "7CC0EA"), (.55, "FFE8C4"), (.66, "FFD090"), (1, "C89A70")])
        self.nu = [Calque(D.banc_nuages(1100, 170, "FFFFFF", "D8E0F0", 5), 120, 1040, 9), Calque(D.banc_nuages(1200, 200, "FFFFFF", "C8D4EC", 8), 990, 1120, 7), Calque(D.banc_nuages(1300, 240, "FFFFFF", "BCCAE8", 11), 380, 1230, 5)]
        H_ = G.OiseauHaut
        self.vo = [H_(40, ("3A5A9A", "1C3468"), ("4A6AAA", "24407A"), None, 14, "F2B24A", ("D8E8FF", .6, 2), 2.0), H_(40, ("C05A34", "7A2A1A"), ("D87244", "8A341E"), None, 14, "FFD98A", ("FFE8C8", .6, 2), 1.9),
                   H_(120, n=16, vitesse=1.35), H_(230, n=16, vitesse=1.0)]
        r = np.random.default_rng(4)
        self.o = []
        for i in range(34):                                                              # petits et moyens, par vagues
            z = r.uniform(2.0, 7)
            self.o.append((0 if i % 3 else 1, r.uniform(-500, 900), r.uniform(900, 1650), z, r.uniform(0, 1), r.uniform(120, 230), r.uniform(-330, -170)))
        for i, (x, y) in enumerate(((-300, 1500), (120, 1650), (-520, 1250), (420, 1420), (-60, 1180), (640, 1700))):
            self.o.append((2, x, y, 1.3 + .1 * i, r.uniform(0, 1), r.uniform(210, 300), r.uniform(-380, -260)))
        self.o += [(3, -620, 1560, .95, .2, 480, -400), (3, 1380, 1900, .90, .7, -430, -470)]
        for q in range(9):                                                                # un grand vol en V, très haut
            c = (q + 1) // 2 * (1 if q % 2 else -1)
            self.o.append((1, -120 + 40 * abs(c), 420 + 46 * c + 30 * abs(c), 8.5, .07 * abs(c), 0.1, 0.1))
        self.o.sort(key=lambda q: -q[3])
        self.pl, self.ru = K.Plumes(11, 6), K.Rubans(7, 260, 1500, 41, 1.6)
        self.nl = [Calque(floutex(D.banc_nuages(900, 200, "FFFFFF", "C8D8F0", 50 + k), 2), x, y, z) for k, (x, y, z) in enumerate(((-120, 1500, 1.7), (1200, 1260, 1.5), (60, 700, 2.4), (1130, 520, 2.8)))]
        self.po = Poussieres(120, 9, (1, .96, .86), 2.6, 0, H, (30, -40))

    def image(self, t):
        v = t - self.t0
        u = self.u(t)
        img = self.fd.copy()
        cam = Camera(x=30 * v, y=mix(330, -210, doux(u * 1.1)), z=.18 * u)
        sx, sy, k = cam.point(700, 980, 30)
        halo(img, sx, sy, 640, "FFE2A0", .85)
        halo(img, sx, sy, 170, "FFFFF0", 1.2)
        for q, c in enumerate(self.nu):
            c.poser(img, cam, dx=-(10 + 4 * q) * v)
        yh = cam.point(0, 1330, 7)[1]
        if yh < H - 20:
            N.eau(img, yh, degrade([(0, "FFF0C8"), (.4, "A8D8E8"), (1, "4A94C4")], 40), t * 1.2, sx, reflet=1.2, agitation=.85, lumiere=(1, .90, .66), fond=(.08, .28, .42), echelle=1.1, largeur=140)
        rayons_dieu(img, sx, sy, .42, (1, .90, .66), .86, .95)
        for k in range(5):                                                                # ils quittent l'eau : des ronds restent derrière eux
            K.ronds_eau(img, (190, 460, 800, 620, 330)[k], yh + (70, 130, 90, 210, 260)[k], t, self.t0 - .1 + .22 * k, 220, .18, "FFFFFF", .8, 3, 2.0, yh)
        self.ru.poser(img, t, "7CB4D8", .60, plein=True)
        for q, c in enumerate(self.nl[2:]):
            c.poser(img, cam, dx=(-60, 50)[q] * v, op=.8)
        self.pl.poser(img, t, pas(self.t0 + .4, self.t0 + 1.2, t), .20)
        for i, x, y, z, p, vx, vy in self.o:
            if abs(vx) < 1:                                                               # le vol en V traverse le ciel à l'horizontale
                X, Y_, k = cam.point(x + 330 * (v + .4), y - 46 * v, z)
                poser_libre(img, self.vo[i].texture(t * .8, p), X, Y_, .80, -.14, 1, teinte=(.62, .60, .72))
                continue
            w = v + .8
            X, Y_, k = cam.point(x + vx * w, y + vy * w + 18 * math.sin(t * 1.5 + 9 * p), z)
            if -260 < X < W + 260 and -260 < Y_ < H + 260:
                poser_libre(img, self.vo[i].texture(t, p), X, Y_, k * .92, math.atan2(vy, vx) + .06 * math.sin(t * 1.1 + 7 * p), 1, teinte=tuple(mix(np.float32((1, .94, .86)), np.float32((1, 1, 1)), sat(2 / z))))
        for q, c in enumerate(self.nl[:2]):                                               # on traverse deux nuages tout proches
            c.poser(img, cam, dx=(-110, 90)[q] * v, op=.92)
        eclat(img, .84, .40)
        self.po.poser(img, cam, t, .8)
        return img

    def moments(self):
        return [self.t0 + .8, self.tc, self.t1 - .5]

    def sons(self):
        return [(self.t0 - .1, "souffle", {}), (self.t0, "vent", dict(d=self.t1 - self.t0 + .5)), (self.t0 + .2, "jardin", dict(d=self.t1 - self.t0))]


# ================================================================ JOUR 6
class JourSix(Jour):
    """Au petit matin, la terre s'anime : un troupeau, un lézard sur une pierre tout près de nous, puis les grands animaux."""
    debut = "jour6:debut-0.50"
    transition = ("fondu", .80)
    ref, quand = "Genèse 1, 24-25", "jour6:debut+0.25"
    voile_st = "3A1408"

    def preparer(self):
        v = self.v
        self.tb, self.tr, self.ta_ = v("jour6:betail"), v("jour6:reptiles"), v("jour6:animaux")
        self.annonce()
        self.ciel = fond([(0, "C8643C"), (.20, "F0904E"), (.40, "FFC878"), (.53, "FFF0C4"), (1, "FFD890")])
        ac = lambda *P: (lambda d, y: [V.arbre(d, x, y[x], h, g, k) for x, h, g, k in P])
        self.b = [
            bande(2100, 60, 500, 985, 12, 74, 21, 3.0, "montagne", "E8A468", "C87A50", x=640),
            bande(2300, 330, 560, 1050, 6, 26, 5, 2.2, "colline", "CE8450", "9C5A3C", ac((300, 250, 4, "acacia"), (760, 190, 9, "acacia"), (1240, 270, 13, "acacia"), (1650, 200, 17, "acacia")), (500, (6, 16), 3), x=700),
            bande(2700, 520, 620, 1165, 3.2, 22, 8, 2.4, "colline", "A05E3A", "6A3626", ac((330, 470, 24, "acacia"), (1560, 430, 31, "acacia"), (2350, 460, 26, "acacia")), (900, (10, 28), 4), x=800),
            bande(3000, 160, 720, 1330, 1.9, 16, 11, 2.6, "colline", "7A402A", "3E1E1A", None, (1500, (14, 46), 6), x=900)]
        self.av = bande(5400, 260, 600, 1720, .86, 20, 15, 4.4, "colline", "3A1C18", "160A0C",
                        lambda d, y: [V.fougere(d, x, y[x] + 20, h, .1, g) for x, h, g in ((420, 330, 2), (3300, 340, 7), (4300, 360, 9))], (3200, (50, 170), 8), x=2000, bord=("FFC080", .5, 3))
        self.av.tex = floutex(self.av.tex, 2.2)
        q = lambda c0, c1, bd=.6: dict(c_haut=c0, c_bas=c1, bord=("FFE0A8", bd, 3), fond="E8A468")
        A = F.Animal
        be, el, gi, li, ce, ch = A("belier", 150, **q("F2DCC0", "B88A68", .8)), A("elephant", 360, **q("5E3630", "2E181A", .75)), A("girafe", 168, **q("8E4E34", "5E2E24")), A("lion", 200, **q("74402A", "3E1E1A")), A("cerf", 170, **q("6A3828", "381A18")), A("chameau", 230, **q("C08A5A", "7A4A30"))
        # (animal, x au départ, y du sol, z, phase, instant d'entrée)
        self.an = [(be, 470, 1384, 1.75, .0), (be, 640, 1404, 1.62, .35), (be, 300, 1372, 1.84, .6), (be, 800, 1380, 1.80, .8), (ch, 80, 1366, 1.92, .2)]
        # grands animaux : (animal, x à l'écran quand on s'arrête sur eux, y du sol, z, phase)
        self.sau = [(gi, 120, 1172, 3.2, .0), (gi, 10, 1166, 3.4, .4), (el, 560, 1318, 2.25, .15), (el, 300, 1250, 2.9, .5), (li, 860, 1366, 1.9, .6), (ce, 760, 1228, 2.7, .3), (ce, 880, 1236, 2.65, .75)]
        # la pierre et le lézard, tout près
        d = Dessin(1300, 900)
        d.courbe([(60, 890), (110, 610), (250, 420), (470, 300), (640, 190), (860, 170), (1010, 290), (1160, 430), (1240, 680), (1260, 890)], True, .18).plein()
        a = decoupe(d.alpha(), "C08A5E", "5A3222", bord=("FFE6B8", .85, 6), ombre=(0, 14, 30, .6), relief=.42, grain=.12, y0=170, y1=900, lum=[(720, 260, 420, "FFD08A", .22)])
        f = a.astype(np.float32)
        n = N.bruit(1300, 900, 3.1, 5.2, .0065, .0065, .4, 5, .55)
        q = N.bruit(1300, 900, 9.1, 1.2, .020, .020, .9, 4, .5)
        f[..., :3] = np.minimum(f[..., :3] * (1 + .26 * n + .14 * q - .34 * np.exp(-(n / .035) ** 2))[..., None], f[..., 3:4])
        self.roc = np.clip(f, 0, 255).astype(np.uint8)
        self.lez = G.Lezard(520, "D8C85A", "4E6A2E", 20)
        self.po = Poussieres(150, 7, (1, .86, .58), 2.4, 500, 1750, (-16, -8))
        ag = A("belier", 92, c_haut="FFF0DC", c_bas="C8A080", bord=("FFE0A8", .85, 3), fond="E8A468")                               # des agneaux qui trottent à côté du troupeau
        self.an += [(ag, 560, 1402, 1.60, .1), (ag, 395, 1396, 1.66, .55), (ag, 720, 1412, 1.56, .75)]
        self.to = K.Touffes(30, 1930, (.95, 1.35), 9, "5A2C1E", "1E0E0C", (110, 330), (.8, 1.3), bord=("FFC080", .55, 3), etage=130, x=(-280, W + 280))
        self.pp, self.tu = K.Papillons(7, 5), K.Tortue(250, c=("B8903E", "4E3418", "9A8A4A", "3E3A22"))
        self.vl = G.OiseauHaut(30, ("5A2A20", "3A1A18"), ("6A3426", "42201C"), None, 12, "7A4A30", ("FFD8A0", .5, 2), 1.3)

    def image(self, t):
        v = t - self.t0
        pan = doux((t - self.ta_ + 1.0) / 1.7)                                            # on tourne la tête vers les grands animaux
        cam = Camera(x=-60 + 140 * v + 1500 * pan, y=0, z=.05 + .025 * v)
        img = self.ciel.copy()
        sx, sy = 660 - 90 * pan, 905
        halo(img, sx, sy, 620, "FFD27E", .75)
        halo(img, sx, sy, 190, "FFFBE6", 1.25)
        self.b[0].poser(img, cam)
        brume(img, 860, 1080, "FFE2A8", .55, t, .008, .05, 1)
        self.b[1].poser(img, cam)
        brume(img, 960, 1190, "FFD090", .42, t, .009, .06, 3)

        def betes(zmin, zmax):
            for q, (a, x, y, z, p) in sorted([(0, b) for b in self.an] + [(1, b) for b in self.sau], key=lambda q: -q[1][3]):
                if zmin <= z < zmax:
                    X, Y_, k = cam.point(x + a.vitesse * v * z * .55 + 40 * v * (z - 1), y, z)
                    if q:
                        X = x + 1500 / z * 1.7 * (1 - pan) + 58 * (t - self.ta_)
                    if -500 < X < W + 500:
                        poser_libre(img, a.texture(t, p), X, Y_, k, ax=a.ax, ay=a.ay)
        for k in range(11):                                                              # un vol d'oiseaux passe devant le soleil
            c = (k + 1) // 2 * (1 if k % 2 else -1)
            X = 1180 - 118 * v + 46 * abs(c) + 500 * pan
            poser_libre(img, self.vl.texture(t, .11 * abs(c)), X, 560 + 30 * c + 12 * math.sin(1.3 * t + c) - 9 * v, .95, math.pi + .06, 1, sx=1)
        self.b[2].poser(img, cam)
        betes(3.0, 9)
        rayons_dieu(img, sx, sy, .55, (1, .84, .54), .86, .95, 48, .972)
        betes(2.3, 3.0)
        self.b[3].poser(img, cam)
        for k in range(3):                                                               # la poussière se lève sous les pattes
            K.trainee(img, lambda b, k=k: (540 + 520 * math.sin(2.3 * b + 2 * k), 1386 + 10 * k), t, 40, 1.6, ("C87A44", "E8A468"), 3.4, (-60, -46), 170, .50, 60 + k)
        betes(0, 2.3)
        brume(img, 1180, 1480, "E89A58", .24, t, .010, .09, 5)
        self.av.poser(img, cam)
        # au premier plan : une pierre chaude, et un lézard qui y grimpe
        w = t - self.tr + 1.0
        if w > 0 and pan < .98:
            X = 1640 - 760 * doux(w / 1.25) - 2100 * pan
            poser_libre(img, self.roc, X, 1960, 1.0, 0, ax=.5, ay=1.0)
            m = doux((w - .25) / 1.7)
            self.lez.poser(img, X - 130 + 120 * m, 1790 - 330 * m, t, 1.0, .42 + .08 * math.sin(t * 2.2), vit=1.4 if m < .97 else .25)
            self.tu.poser(img, 40 + 150 * w - 1300 * pan, 1700, t, 1.25, 1, .72)         # et une tortue passe dans l'herbe
        self.to.poser(img, cam, t, 1, dy=40, boucle=True)
        self.pp.poser(img, t, 1080, 1660, 1.0, self.tb - .3, .95)
        eclat(img, .84, .42)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.t0 + .8, self.tb + .3, self.tr + .5, self.ta_ + .6]

    def sons(self):
        return [(self.t0, "savane", dict(d=self.t1 - self.t0 + .6)), (self.tb - .1, "pas_sable", dict(k=2)), (self.tb + .2, "pas_sable", dict(k=5)), (self.ta_ - .1, "pas_lourds", dict(d=1.7))]


class Empreintes(Plan):
    """« Puis vient l'être humain, homme et femme » : deux lignes d'empreintes naissent côte à côte dans le sable."""
    debut = "humain:debut-0.40"
    transition = ("fondu", .70)
    etalon = "genese"
    voile_st = "3A1408"

    def preparer(self):
        v = self.v
        self.th = v("humain:humain")
        self.fd = fond([(0, "6A3A5A"), (.16, "C8604A"), (.32, "FFA85A"), (.415, "FFE6A8"), (1, "D8924A")])
        self.sable = D.sable()
        f = self.sable.astype(np.float32)                                              # au loin, les rides s'effacent : du sable mat, pas une mer
        self.sables = [self.sable, np.clip(.35 * f + .65 * cv2.GaussianBlur(f, (0, 0), 14), 0, 255).astype(np.uint8), np.clip(cv2.GaussianBlur(f, (0, 0), 34), 0, 255).astype(np.uint8)]
        self.pied = [D.empreinte(210, True), D.empreinte(210, False)]
        self.b = [bande(1700, 40, 360, 800, 14, 46, 8, 2.2, "dune", "C8744A", "A85A3A", x=600),
                  bande(1700, 260, 330, 818, 8, 22, 15, 2.0, "dune", "9A4E38", "7A3A2C",
                        lambda d, y: (V.palmier(d, 330, y[330], 190, 3), V.palmier(d, 405, y[405], 150, 5), V.palmier(d, 1240, y[1240], 210, 9), V.palmier(d, 1330, y[1330], 160, 2)), x=560)]
        self.pas_ = []
        for k in range(17):
            z = 1.75 - .50 * k
            tk = self.th - .10 + .40 * k                                              # un pas de marche ; les deux personnes n'avancent pas du même pied
            for c, x in ((0, -.46), (1, .46)):
                g = (k + c) % 2
                self.pas_.append((tk + .15 * c, x + (-.13 if g == 0 else .13) + .03 * math.sin(k * 1.7 + c), z + .05 * c, g, c))
        self.po = Poussieres(140, 14, (1, .85, .6), 2.2, 700, 1800, (22, -5))
        r = np.random.default_rng(3)
        self.gr = r.normal(0, 1, (len(self.pas_), 14, 3))
        self.pm = K.Palmes("5A2A22", "2A1210", 5, ("FFC890", .55, 3), 3, 700)
        self.ru, self.sb = K.Rubans(8, 800, 1800, 51, 1.3), B.Meteo("sable", 300, 6)
        self.pp = K.Papillons(2, 9, (("FFF0C8", "F2A24A"), ("C8E8FF", "5A8AD0")))
        self.to = K.Touffes(22, 1975, (.98, 1.4), 61, "9A6A34", "3E2212", (90, 280), (.62, 1.0), bord=("FFE0A0", .6, 2.5), etage=170)          # des oyats de chaque côté, le milieu reste aux pas
        self.to.q = [((x * .17 - 90) if i % 2 else (W + 90 - x * .17), y, z, k, e, p) for i, (x, y, z, k, e, p) in enumerate(self.to.q)]
        self.ro = [(K.roche(a, g, "B8804E", "5A3420", ("FFE6B8", .7, 3)), x, y) for a, g, x, y in ((120, 3, 10, 1660), (70, 8, 92, 1742), (110, 12, 1076, 1690), (62, 17, 1000, 1768))]
        self.vl = G.OiseauHaut(30, ("7A3A30", "52262A"), ("8A4636", "5E2C2C"), None, 12, "8A4A38", ("FFE0B0", .5, 2), .9)

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        cam = T.Cam3D((mix(-.10, .06, u), mix(1.95, 2.25, u), mix(3.55, 2.75, u)), (0, mix(.55, .35, u), -1.6 - .5 * u), 1500, 540, 1120, .01 * math.sin(t))
        yh = cam.proj(np.array([[0, 0, -400.0]]))[0, 1]
        sx = 640
        c2 = Camera(x=40 * u, z=.1 * u)
        halo(img, sx, yh - 20, 560, "FFD084", .9)
        halo(img, sx, yh - 26, 150, "FFFBE4", 1.5)
        for b in self.b:
            b.poser(img, c2, dy=yh - 806)
        zz = np.concatenate([np.linspace(3.0, -4, 16), np.geomspace(5, 60, 7) * -1])
        for j in range(len(zz) - 1):                                                    # sable : répété en miroir pour ne montrer ni couture ni bord
            za, zb_ = zz[j], zz[j + 1]
            La, Lb = min(2.2 + 1.35 * (3 - za), 60), min(2.2 + 1.35 * (3 - zb_), 90)
            xs = np.linspace(-1, 1, 9)
            Q = np.stack([np.stack([xs * La, 0 * xs, 0 * xs + za], -1), np.stack([xs * Lb, 0 * xs, 0 * xs + zb_], -1)], 0)
            va, vb = (3 - za) / 7.4, (3 - zb_) / 7.4
            m = lambda q: abs((q + 1) % 2 - 1)
            uu = np.stack([np.abs((xs * La / 5.2 + .5 + 1) % 2 - 1), np.abs((xs * Lb / 5.2 + .5 + 1) % 2 - 1)], 0)
            vv = np.stack([0 * xs + m(va), 0 * xs + m(vb)], 0)
            d0 = np.exp(-(3 - np.array([za, zb_])) / 9)[:, None]
            l = .70 + .10 * (1 - d0) + .16 * np.exp(-((Q[..., 0] - .25 * (3 - Q[..., 2])) / (2.4 + .55 * (3 - Q[..., 2]))) ** 2)
            T.nappe(img, None, cam, Q, self.sables[0 if j < 6 else 1 if j < 11 else 2], l[..., None] * np.float32((1.05, .96, .88)), uv=np.stack([uu, vv], -1))
        N.voile(img, np.exp(-np.abs(np.arange(240) * 8 - yh - 10) / 95.0).astype(np.float32)[:, None] * np.ones((1, 135), np.float32), col("FFDCA0"), .75)
        for i, (tk, x, z, g, c) in enumerate(self.pas_):
            v = t - tk
            if v < 0:
                continue
            a = pas(0, .16, v)
            q = .50 * (1 + .10 * (1 - a))
            lx, lz = q * .8 / 1.45, q
            Q = np.array([[[x - lx / 2, .003, z - lz / 2], [x + lx / 2, .003, z - lz / 2]], [[x - lx / 2, .003, z + lz / 2], [x + lx / 2, .003, z + lz / 2]]])
            T.nappe(img, None, cam, Q, self.pied[g], (1, 1, 1), op=a * min(1, .35 + (z + 4) * .25) if z > -5.2 else 0)
            if v < .5:
                p = cam.proj(np.array([[x, .02, z]]))[0]
                k = 300 / p[2]
                gx = p[0] + self.gr[i, :, 0] * k * (.10 + v * .5)
                gy = p[1] - np.abs(self.gr[i, :, 1]) * k * v * .8 + 260 * v * v
                N.semer(img, np.column_stack([gx, gy, 1.2 + .8 * np.abs(self.gr[i, :, 2]), np.tile(col("FFDFA8"), (14, 1)), np.full(14, .8 * (1 - v / .5))]), 0)
        for k in range(5):
            c = (k + 1) // 2 * (1 if k % 2 else -1)
            poser_libre(img, self.vl.texture(t, .13 * abs(c)), 250 + 62 * (t - self.t0) - 40 * abs(c), yh - 330 + 24 * c - 10 * (t - self.t0), .95, -.10, 1)
        rayons_dieu(img, sx, yh - 24, .55, (1, .82, .52), .86, .95)
        self.sb.poser(img, t * .55, .45)                                                 # le vent court sur le sable
        self.ru.poser(img, t, "FFE8C0", .50)
        for k, (p, a) in enumerate(((0, -.46), (1, .46))):                                # un papillon accompagne chacune des deux lignes de pas
            z = mix(1.6, -2.4, sat((t - self.th - .3) / 3.4))
            q = cam.proj(np.array([[a, .55 + .10 * math.sin(2.2 * t + 2 * k), z]]))[0]
            if t > self.th - .2 and q[2] > .3:
                im, s = self.pp.im[k], min(620 / q[2] / 330, 1.1) * .62
                b = abs(math.sin(9 * t + 1.7 * k))
                X, Y_ = q[0] + 46 * math.sin(1.9 * t + 3 * k), q[1]
                for sx_ in (1, -1):
                    poser_libre(img, im, X, Y_, s, .22 * math.sin(1.9 * t), sat((t - self.th + .2) * 3), ax=.05, ay=.52, sx=sx_ * (.18 + .82 * b))
                poser_libre(img, self.pp.corps, X, Y_, s * .8, .22 * math.sin(1.9 * t), sat((t - self.th + .2) * 3))
        for tex, x, y in self.ro:
            poser_libre(img, tex, x + 16 * u * (1 if x > 540 else -1), y + 30 * u, 1.0 + .10 * u, 0, 1, ax=.5, ay=.88)
        self.to.poser(img, Camera(x=0, z=.06 * u), t, 1)
        self.pm.poser(img, t, -40, 90, 1, .84, base=.42)
        self.pm.poser(img, t + 2, W + 40, 40, -1, .70, base=.40)
        eclat(img, .82, .42)
        self.po.poser(img, c2, t, .9)
        return img

    def textes(self, img, t):
        reference(img, t, self.t0 + .60, "Genèse 1, 27", t1=self.t1 - .1, encre=("3A1408", "8A3A1A"))

    def moments(self):
        return [self.t0 + .8, self.th + 1.4, self.t1 - .5]

    def sons(self):
        return [(self.t0, "vent", dict(d=self.t1 - self.t0))] + [(q[0], "pas_sable", dict(k=i)) for i, q in enumerate(self.pas_[::2]) if q[0] < self.t1 - .2]


# ================================================================ JOUR 7
class JourSept(Jour):
    """Tout ralentit : un lac d'or qui scintille, des roseaux dans le vent, trois grues qui planent au loin. Un cerf broute sur la rive ; au mot « écoute », il relève la
    tête et ne bouge plus. Le silence, d'abord."""
    debut = "ecoute:debut-0.50"
    transition = ("fondu", 1.10)
    ref, quand = "Genèse 2, 1-3", "repos:dieu-0.10"
    voile_st = "4A2008"

    def preparer(self):
        v = self.v
        self.tb, self.ts = v("repos:benit"), v("repos:sanctifie")
        self.annonce()
        self.yh = 1010
        self.fd = fond([(0, "A8603E"), (.14, "E89A54"), (.30, "FFC67A"), (.45, "FFE8AE"), (.527, "FFF6DA"), (1, "FFE0A0")])
        self.b = [bande(1700, 40, 330, 985, 14, 58, 31, 2.6, "montagne", "E8B47A", "D89A62", x=600, bord=("FFF4D8", .5, 2)),
                  bande(1700, 60, 260, 1000, 9, 34, 33, 2.4, "colline", "CE8E58", "B87848", lambda d, y: [V.arbre(d, x, y[x], h, g, k) for x, h, g, k in
                        ((180, 74, 3, "cypres"), (215, 60, 4, "cypres"), (1190, 70, 6, "chene"), (1260, 88, 8, "cypres"), (1420, 74, 9, "chene"))], x=600, bord=("FFF0CC", .5, 2))]
        ti, yi, ri = D.ile(1250, 640, 150, 18, 19, "7A4A2C", "3E2216", lambda d, y: (V.arbre(d, 860, y[860], 560, 12, "olivier"), V.arbre(d, 1010, y[1010], 300, 7, "cypres"), V.buisson(d, 700, y[700] + 6, 46, 4)),
                             (420, (8, 26), 4), ("FFE6B0", .7, 3), .84)
        self.rive = Calque(ti, 905, 1236, 3.0, ax=.5, ay=ri / ti.shape[0])
        self.tec = v("ecoute:ecoute")
        self.cerfs = [F.Animal("cerf", 168, "5A3222", "2E1812", bord=("FFE0A8", .8, 3), marche=0, fond="FFE0A0", tete=q) for q in np.linspace(-.06, .50, 15)]      # de la tête levée à la tête baissée
        self.cerf = self.cerfs[0]
        self.ro = []                                                                     # roseaux du premier plan : chaque touffe plie dans le vent
        r = np.random.default_rng(23)
        for k in range(6):
            d = Dessin(240, 520)
            V.herbe(d, np.full(240, 516.0), 8, (200, 400), 60 + k, .06, 0, False)
            for q in range(2):
                x, h = 74 + 86 * q + r.uniform(-20, 20), r.uniform(380, 490)
                d.ligne([(x, 516), (x + 10, 516 - h)]).trait(3.2)
                d.ligne([(x + 8.4, 516 - h * .86), (x + 9.8, 516 - h * .97)]).trait(12)                # massette
            self.ro.append(decoupe(d.alpha(), "3A1C10", "140806", y0=20, y1=510, bord=("FFD08A", .55, 2.5), ombre=(0, 4, 8, .3), grain=.03))
        self.rx = [(k % 6, x, e, r.uniform(1965, 2010)) for k, (x, e) in enumerate(((330, .90), (470, 1.06), (600, .96), (742, 1.16), (868, 1.28), (985, 1.12), (1100, 1.34), (-30, 1.10)))]      # leur pied est hors de l'image
        self.av = bande(1500, 860, 560, 1560, 1.2, 26, 41, 1.8, "colline", "3E2014", "160A07",
                        lambda d, y: (V.palmier(d, 236, y[236] + 30, 800, 6, .12), V.fougere(d, 330, y[330] + 20, 230, .1, 3), V.fougere(d, 1290, y[1290] + 24, 260, -.1, 5)), (900, (26, 100), 12), x=560,
                        bord=("FFCE8A", .5, 3))
        self.av2 = [(G.OiseauHaut(q, ("8A4A30", "5A2C20"), ("9A5638", "6A3626"), None, 12, "FFD98A", ("FFE8C0", .5, 2), .55), x, y, p) for q, x, y, p in ((36, 640, 640, 0.0), (31, 560, 684, .4), (29, 574, 600, .7))]
        self.po = Poussieres(210, 16, (1, .92, .66), 2.7, 200, 1700, (3, -13), (.5, 2.2))
        self.ne = K.Nenuphars(11, 7, ("9A8A44", "4E3A1E"), ("FFF2DC", "F2A884"), (1.5, 4.6), bord=("FFE8A8", .7, 3), x=(-120, 860))
        self.pp = K.Papillons(4, 15, (("FFE0A0", "D8803A"), ("FFF6E0", "E8B060")))
        self.pl = B.Meteo("petales", 15, 11)

    def image(self, t):
        u = sat((t - self.t0) / 14)
        v = t - self.t0
        img = self.fd.copy()
        cam = Camera(x=-70 + 150 * u, y=-8 * u, z=.02 + .34 * u)
        yh = self.yh
        sx, sy = 470, 850
        ben, san = pas(self.tb - .1, self.tb + .8, t), pas(self.ts - .1, self.ts + .7, t)
        halo(img, sx, sy, 620 + 160 * ben, "FFD486", .85 + .25 * ben)
        halo(img, sx, sy, 170, "FFFFF0", 1.45 + .35 * ben)
        for vo, x, y, p in self.av2:
            X, Y_, k = cam.point(x - 60 + 34 * v, y + 20 - 9 * v, 9)
            poser_libre(img, vo.texture(t, p), X, Y_, k, -.32)
        self.b[0].poser(img, cam)
        brume(img, 900, 1030, "FFF0C8", .6, t, .008, .03, 2)
        self.b[1].poser(img, cam)
        ciel = degrade([(0, "FFF4D4"), (.25, "FFDA92"), (.6, "F0A85E"), (1, "B4683E")], 40)
        N.eau(img, yh, ciel, t * 1.05, sx, reflet=1.35 + .3 * ben, agitation=.56, lumiere=(1, .90, .62), fond=(.42, .22, .12), echelle=1.05, largeur=150)
        self.b[1].poser(img, cam, dy=22, sy=-.7, op=.30, ymin=yh, teinte=(.9, .8, .7))
        brume(img, 960, 1110, "FFF0C4", .50, t * .5, .008, .03, 4)
        X, Yr, k = cam.point(self.rive.x, self.rive.y, self.rive.z)
        self.rive.poser(img, cam, sy=-.55, op=.42, ymin=Yr, teinte=(.85, .7, .6))
        self.rive.poser(img, cam, ymax=Yr + 5)
        X, Y_, k = cam.point(690, 1196, self.rive.z)
        b = (1 - doux((t - self.tec + .12) / .75)) * (.80 + .20 * math.sin(t * 2.1))       # il broute, puis relève la tête au mot « écoute »
        i = b * (len(self.cerfs) - 1)
        poser_libre(img, self.cerfs[int(i + .5)].im[0], X, Y_, k * (1 + .003 * math.sin(t * 1.6)), .004 * math.sin(t * .9), ax=self.cerf.ax, ay=self.cerf.ay)
        for k in range(9):                                                                # le lac respire : des ronds naissent çà et là
            K.ronds_eau(img, (150, 420, 640, 260, 520, 90, 360, 700, 480)[k], yh + (150, 260, 180, 330, 120, 250, 200, 300, 380)[k], t, self.t0 + .3 + 1.35 * k, (150, 210, 130, 240, 110, 180, 160, 190, 250)[k], .20, "FFF6D8", .75, 3, 2.4, yh)
        self.ne.poser(img, cam, t, yh, 900, mix(.35, 1, pas(self.tb - .2, self.tb + 1.8, t)))          # les fleurs d'eau s'ouvrent au mot « bénit »
        rayons_dieu(img, sx, sy, .42 + .22 * ben, (1, .88, .58), .90, .92, 46, .972)
        if ben > 0:
            K.envol(img, t, -40, W + 40, 1640, 1350, 110, 5.0, ("FFE8A8", "FFFFFF", "FFC860"), 3.0, 80, .85 * ben, 21)
        for tt, f in ((self.tb, 1.0), (self.ts, .8)):                                # onde de lumière douce
            w = t - tt
            if 0 < w < 2.0:
                d = Dessin(W // 4, H // 4)
                d.rond(sx / 4, sy / 4, (110 + 900 * sortie(w / 2.0)) / 4).trait(14)
                N.ajouter(img, cv2.GaussianBlur(d.alpha(), (0, 0), 7)[..., None] * col("FFF0C0"), .75 * f * (1 - w / 2.0), True)
        self.av.poser(img, cam)
        for q, (g, x, e, y) in enumerate(self.rx):
            X, Y_, k = cam.point(x, y, 1.1)
            vent = .050 * math.sin(t * 1.55 - x / 190) + .022 * math.sin(t * 3.7 + q * 1.9) + .035
            poser_libre(img, self.ro[g], X, Y_, e * k, vent, ax=.5, ay=.97)
        self.pp.poser(img, t * .7, 1060, 1500, .95 * pas(self.t0 + .3, self.t0 + 1.2, t), -9, .62)
        self.pl.poser(img, t * .6, .9)
        eclat(img, .84, .42)
        self.po.poser(img, cam, t, .55 + .5 * san)
        return img

    def moments(self):
        return [self.t0 + 1.8, self.tb - .3, self.ts + .5]

    def sons(self):
        return [(self.t0 + .2, "lac", dict(d=self.t1 - self.t0 + 1)), (self.v("repos:dieu") - .1, "cloche", {}), (self.tb, "souffle_doux", {}), (self.ts, "souffle_doux", {})]


class RefrainAbsent(Plan):
    """L'anneau du premier jour revient, puis il pâlit : ses deux mots s'effacent, l'anneau aussi, sans position finale (le texte ne dit ni « soir » ni
    « matin »). Restent les sept lampes et le lac."""
    debut = "repos:cette-0.45"
    transition = ("fondu", .90)
    etalon = "genese"
    voile_st = "4A2008"
    LAC = JourSept

    def preparer(self):
        v = self.v
        self.te, self.ts, self.tr = v("repos:refrain"), v("repos:soir"), v("repos:revient")
        self.lac = self.LAC(self.v, self.v(self.LAC.debut), self.t0)
        self.lac.preparer()
        self.r = RoueDesJours()

    def image(self, t):
        img = self.lac.image(t)
        s = doux((t - self.t0 + .35) / 1.0)
        img *= 1 - .16 * s
        l = pas(self.tr - .2, self.tr + .9, t)
        halo(img, 540, self.r.Y, 520, "FFE6A8", .10 * s + .16 * l)
        al = [self.t0 - 9 + .1 * k for k in range(6)] + [self.t0 + .75]
        ann = 1 - .97 * pas(self.ts + .30, self.tr + 1.3, t)
        self.r.poser(img, math.pi / 2 + .30 * (t - self.t0), t, al, .92 + .08 * s + .10 * (1 - ann), s, lueur=.4 * l, mots=0, anneau=ann)
        def bord(q):                                                                      # l'anneau s'en va en poussière d'or
            b = TAU * float(K._h(round(q * 1000), 5.2))
            return 540 + 410 * math.cos(b), self.r.Y + 410 * math.sin(b)
        K.trainee(img, bord, t, 130, 2.1, ("FFE09A", "FFFFFF", "9AB0FF"), 3.2, (26, -130), 120, .95, 33, self.ts + .1, self.tr + 1.2)
        eclat(img, .82, .30)
        return img

    def moments(self):
        return [self.t0 + .9, self.ts + .6, self.tr + .8]

    def sons(self):
        return [(self.t0 - .1, "lac", dict(d=self.t1 - self.t0 + 1)), (self.t0 + .75, "lampes", dict(n=1, pas=.1)), (self.ts - .3, "souffle_doux", {}), (self.tr + .1, "cloche", {})]


# ================================================================ LA TRAVERSÉE
class Desert(Plan):
    """Une caravane sans cavalier passe la crête d'une dune ; les jours et les nuits défilent au-dessus d'elle. L'or du premier livre tourne au bleu du second."""
    debut = "desert:debut-0.45"
    transition = ("lumiere", 1.0, dict(cx=540, cy=700, c=(1, .90, .66)))
    etalon = "neutre"
    voile_st = "1A1024"

    def preparer(self):
        self.et = Etoiles(900, 31, -300, 1300, taille=1.1)
        self.so, self.lu = D.soleil(84), D.lune(66)
        self.b = [bande(2600, 160, 520, 1010, 9, 90, 8, 3.0, "dune", "D89A68", "A06848", x=700, bord=("FFF0D0", .6, 3)),
                  bande(2600, 180, 620, 1160, 5, 120, 15, 2.6, "dune", "C8824E", "80482E", x=700, bord=("FFE8C0", .7, 3)),
                  bande(2600, 200, 760, 1330, 2.6, 110, 23, 2.0, "dune", "AC6238", "5A2C1C", x=700, bord=("FFE0B0", .8, 4)),
                  bande(2600, 260, 900, 1640, 1.25, 150, 35, 1.6, "dune", "6E3A24", "24100C", x=700, bord=("FFD8A0", .7, 4))]
        self.ch = F.Animal("chameau", 168, "4A2A20", "1E100E", bord=("FFE8C0", .85, 3), fond="C8824E", n=22)
        self.me = B.Meteo("sable", 220, 5)
        self.fi, self.ru = K.Filantes(21, .8, 60, 640), K.Rubans(9, 900, 1750, 23, 1.6)
        self.pal = []                                                                    # une palmeraie passe au premier plan
        for x, h, g, z in ((60, 760, 4, 1.34), (190, 560, 7, 1.42), (1210, 860, 9, 1.30), (1330, 640, 12, 1.38), (1460, 760, 5, 1.34)):
            w_, h_ = int(h * 1.3), int(h * 1.12)
            d = Dessin(w_, h_)
            V.palmier(d, w_ / 2, h_ - 10, h, g)
            self.pal.append((decoupe(d.alpha(), "7A4630", "2A1410", bord=("FFE0A8", .65, 3), ombre=(0, 8, 14, .4), y0=0, y1=h_), x, 1890, z, g))
        self.vl = G.OiseauHaut(34, ("5A3A34", "38221E"), ("6A4640", "432A26"), None, 12, "7A5040", ("FFF0D0", .5, 2), 1.1)
        self.ck = [(0, [(0, "3A62A8"), (.34, "F0B878"), (.54, "FFF0C8"), (1, "E0A868")]), (.22, [(0, "4A9AD8"), (.34, "BCE0EE"), (.54, "FFF4DC"), (1, "E8C088")]),
                   (.44, [(0, "4A3A86"), (.34, "E07858"), (.54, "FFC880"), (1, "A86A5A")]), (.56, [(0, "0A1036"), (.34, "1C2C6A"), (.54, "3A5A9A"), (1, "18204A")]),
                   (.86, [(0, "0A1036"), (.34, "1C2C6A"), (.54, "3A5A9A"), (1, "18204A")]), (1, [(0, "3A62A8"), (.34, "F0B878"), (.54, "FFF0C8"), (1, "E0A868")])]

    def phase(self, t):
        """Le jour part doucement, le temps s'emballe, puis s'arrête sur une nuit bleue."""
        w = sat((t - self.t0 + .3) / (self.t1 - self.t0 + .3))
        return .10 + 2.62 * doux(w)                                                     # plus vite, le ciel clignoterait

    def image(self, t):
        p = self.phase(t)
        q = p % 1.0
        v = t - self.t0
        img = fond(cles(self.ck, q))
        nuit = pas(.46, .62, q) * (1 - pas(.82, .98, q))
        jour = 1 - nuit
        cam = Camera(x=70 * v, y=10 * math.sin(t * .7), z=.05 * self.u(t))
        self.et.poser(img, Camera(rot=-.5 * p, cy=1200), t, nuit)
        self.fi.poser(img, t, nuit)
        for k in range(7):                                                               # un vol d'oiseaux, le jour
            c = (k + 1) // 2 * (1 if k % 2 else -1)
            poser_libre(img, self.vl.texture(t, .12 * abs(c)), 60 + 190 * v - 46 * abs(c), 470 + 30 * c - 16 * v, .9, -.10, .9 * jour)
        yh = 1000
        for tex, c, d0, f in ((self.so, "FFD890", 0.0, jour), (self.lu, "B8D0FF", .5, nuit)):
            a = ((q - d0) % 1.0) / .5                                                   # 0 lever, 1 coucher
            e = pas(0, .16, a) * pas(1.02, .86, a)                                      # ils montent et descendent derrière la dune : ni disque ni clarté qui surgit
            if a < 1.02 and f > .02:
                x, y = 60 + 960 * a, yh + 60 - 640 * math.sin(math.pi * a) + 130 * (1 - e)
                halo(img, x, y, 420, c, .75 * f * e)
                poser_libre(img, tex, x, y, 1, .3 * t if d0 == 0 else -.2, f)
        bleu = pas(1.6, 2.6, p)                                                          # l'or tourne au bleu
        g = mix(mix(np.float32((1.0, .94, .86)), np.float32((.34, .44, .86)), nuit), np.float32((.36, .56, .98)), bleu * nuit)
        for k, b in enumerate(self.b[:3]):
            b.poser(img, cam, dy=0, teinte=tuple(g * (1.04 - .02 * k)))
            brume(img, b.y - 60, b.y + 200, tuple(np.float32(col("FFE4B8")) * jour + np.float32(col("5A78C8")) * nuit), .26, t, .008, .10, k)
            if k == 1:                                                                  # la caravane, sur la troisième crête
                for i in range(6):
                    x = 1010 - 196 * i + 34 * v
                    X, _, s = cam.point(x + 70 * v / 2.6 * 0, 1330, 2.6)
                    c = self.b[2]
                    xt = (X - cam.point(c.x, c.y, c.z)[0]) / s + c.tex.shape[1] / 2
                    y = c.y + c.crete[int(np.clip(xt, 0, c.tex.shape[1] - 1))] - c.tete
                    _, Y_, _ = cam.point(0, y, 2.6)
                    poser_libre(img, self.ch.texture(t * 1.0, .17 * i), X, Y_ + 16, s * (1.02 - .03 * i), 0, 1, teinte=tuple(g * 1.05), ax=self.ch.ax, ay=self.ch.ay)
                    for j in range(3):                                                    # chaque pas soulève un peu de sable
                        w_ = (t * 1.5 + .33 * j + .21 * i) % 1.0
                        K.lueurs(img, [(X - 60 * s - 70 * w_, Y_ + 12 - 34 * w_, (16 + 46 * w_) * s, tuple(np.float32(col("FFDDAA")) * jour + np.float32(col("7C96DC")) * nuit), .16 * (1 - w_))])
        self.ru.poser(img, t, "FFF0D8", .50 * (1 - .4 * nuit))
        self.b[3].poser(img, cam, teinte=tuple(g * .92))
        for tex, x, y, z, q_ in self.pal:
            X, Y_, k = cam.point(x, y, z)
            K.pencher(img, tex, X, Y_, k, .030 * math.sin(1.2 * t + q_) + .012 * math.sin(2.9 * t + 2 * q_) - .02, 1, ay=(tex.shape[0] - 10) / tex.shape[0], teinte=tuple(g * .98))
        self.me.poser(img, t, .75, -340)
        eclat(img, .82, .40)
        return img

    def moments(self):
        return [self.t0 + .8, self.t0 + 2.2, self.t0 + 3.4, self.t1 - .5]

    def sons(self):
        return [(self.t0 - .2, "vent", dict(d=self.t1 - self.t0 + .8))] + [(self.t0 + .3 + .62 * k, "pas_sable", dict(k=k)) for k in range(6)]


def feuillet(w=760, h=1020, graine=1, c0="E4C48E", c1="B0824C", separe=False):
    """Feuillet de parchemin ancien, bords usés ; écriture évoquée par des traits (jamais de faux arabe), points rouges entre les passages.
    separe : renvoie (parchemin nu, encre) pour l'écrire peu à peu."""
    N.graine(graine + 60)
    n1, n2, ta = N.bruit(w, h, 1, 2, .006, .006, .3, 5, .55), N.bruit(w, h, 5, 1, .024, .024, .8, 5, .55), N.bruit(w, h, 9, 4, .0046, .0046, .1, 5, .55, 0, 1.2)
    N.graine(7)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    b = np.minimum(np.minimum(x - 86, w - 86 - x), np.minimum(y - 86, h - 86 - y))
    m = np.clip((b + 15 * n1 + 9 * n2) / 1.8 + .5, 0, 1)
    t = decoupe(m, c0, c1, y0=0, y1=h, bord=("FFF0CC", .7, 4), ombre=(0, 18, 34, .6), relief=.22, grain=.08)
    f = t.astype(np.float32)
    f[..., :3] = np.minimum(f[..., :3] * (1 + .15 * ta + .06 * n2 - .28 * np.exp(-np.maximum(b + 15 * n1, 0) / 26))[..., None], f[..., 3:4])
    t = np.clip(f, 0, 255).astype(np.uint8)
    r = np.random.default_rng(graine)
    d, p = Dessin(w, h), Dessin(w, h)
    Y0, pas_ = 168, 47
    for k in range(int((h - 290) / pas_)):
        X, Y_ = w - 138, Y0 + pas_ * k
        while X > 152:
            l = r.uniform(26, 92)
            X1 = max(X - l, 138)
            d.courbe([(X, Y_ + r.uniform(-1.5, 1.5)), ((X + X1) / 2, Y_ + r.uniform(-4, 4)), (X1, Y_ + r.uniform(-1.5, 1.5))]).trait(r.uniform(5.0, 7.2))
            X = X1 - r.uniform(12, 20)
            if r.uniform() < .055 and X > 180:
                for q in range(3):
                    p.rond(X - 5, Y_ - 10 + 9 * q, 2.7).plein()
                X -= 24
    enc = d.alpha() * m * np.clip(.86 + .30 * n2 + .22 * ta, .35, 1)
    if separe:
        return t, O._sur(decoupe(enc.astype(np.float32), "3A2414", "2A180E", ombre=None, relief=0, grain=0), decoupe(p.alpha() * m * .9, "B03A24", "9A2A1A", ombre=None, relief=0, grain=0))
    t = O._sur(t, decoupe(enc.astype(np.float32), "3A2414", "2A180E", ombre=None, relief=0, grain=0))
    return O._sur(t, decoupe(p.alpha() * m * .9, "B03A24", "9A2A1A", ombre=None, relief=0, grain=0))


class Feuillets(Plan):
    """Au bout de la route : deux feuillets de parchemin tournent lentement dans une lumière turquoise."""
    debut = "feuillets:debut-0.45"
    transition = ("fondu", .90)
    etalon = "coran"
    voile_st = "040A24"

    def preparer(self):
        v = self.v
        self.td, self.tp = v("feuillets:deux"), v("feuillets:parmi")
        self.f = [feuillet(graine=1), feuillet(graine=5, c0="DCBA82", c1="A67A46")]
        self.fd = fond([(0, "04091F"), (.45, "0F3468"), (.62, "124A7A"), (1, "040A1E")])
        self.seg = O.etoiles8(190, 6, 11)
        d = Dessin(W, H)
        O.tracer_segments(d, self.seg, 1, 3.0, 540, 900)
        self.res = decoupe(d.alpha(), "5AB4DC", "1E5A90", ombre=(0, 4, 8, .5), relief=.3, grain=0)
        self.po = Poussieres(210, 22, (.80, .95, 1), 2.4, 0, H, (4, -9), (.4, 2.4))
        self.rq = cv2.resize(d.alpha(), (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 1.6
        self.oe = K.Ornements("etoile", 9)
        self.b = [bande(1700, 120, 700, 1560, 2.4, 60, 41, 1.8, "dune", "164A78", "071430", x=560, bord=("9CE8F4", .6, 3)), bande(1700, 160, 700, 1740, 1.3, 90, 45, 1.5, "dune", "0C2A50", "040A1C", x=560, bord=("7AD0E8", .6, 4))]

    def image(self, t):
        u = self.u(t)
        v = t - self.t0
        img = self.fd.copy()
        cam = Camera(x=-18 + 36 * u, y=14 - 28 * u, z=.12 * u)
        poser_libre(img, self.res, 540, 900, 1.14 + .06 * u, .05 * math.sin(t * .2), .50)
        K.onde_reseau(img, self.rq, t - self.t0, 540, 760, 430, 3.2, 130, "8AF0F4", .90)     # une onde de lumière court dans le treillis
        halo(img, 540, 800, 640, "3FC8DC", .50)
        for i in range(7):
            a = math.pi / 2 + (i - 3) * .15 + .04 * math.sin(t * .5 + i)
            D.faisceau(img, 540, -240, 540 + math.cos(a) * 2300, -240 + math.sin(a) * 2300, 20, 130, ("BFF4FF", "FFE8C0")[i % 2], .22, t, i)
        for c_ in (-1, 1):                                                                # derrière eux, des étoiles de papier et des grains d'or montent de chaque côté
            self.oe.poser(img, t + (0 if c_ > 0 else .4), 540 + 390 * c_, 1660, haut=1500, larg=120, pas_s=.80, vie=5.6, ech=.36, op=.95, sens=c_)
        K.envol(img, t, 40, W - 40, 1700, 1500, 120, 5.2, ("FFE2A0", "9CF2F0", "FFFFFF"), 2.8, 90, .85, 23)
        self.b[0].poser(img, cam)
        s = pas(self.td - .5, self.tp + .6, t)                                           # d'abord l'un sur l'autre, puis côte à côte
        for k, (f, dx, r0) in enumerate(((self.f[1], 236, .10), (self.f[0], -236, -.09))):
            y = 742 + 14 * math.sin(t * .9 + 2 * k)
            x = 540 + dx * mix(.16, 1.0, s)
            e = (.72 + .07 * u)
            r = r0 * mix(.35, 1, s) + .012 * math.sin(t * .8 + k)
            c = .93 + .07 * math.cos(t * .55 + 1.4 * k)                                  # ils respirent dans la lumière
            halo(img, x, y, 420, "FFE0A0", .16)
            poser_libre(img, f, x, y, e, r, 1, teinte=(1.02, 1.0, .98), sx=c)
        # un trait de lumière parcourt les pages
        w = (t - self.tp + .3) / 2.4
        if 0 < w < 1:
            q = np.zeros((H // 4, W // 4), np.float32)
            gx = np.arange(W // 4)[None] * 4 - (1300 - 1600 * w) + (np.arange(H // 4)[:, None] * 4 - 800) * .28
            q[:] = np.exp(-(gx / 74.0) ** 2) * np.exp(-((np.arange(H // 4)[:, None] * 4 - 760) / 330.0) ** 4)
            N.ajouter(img, q[..., None] * col("FFF0CC"), .30 * math.sin(math.pi * w), True)
        rayons_dieu(img, 540, 120, .20, (.80, .96, 1.0), .80, .9)
        self.b[1].poser(img, cam)
        eclat(img, .82, .38)
        self.po.poser(img, cam, t, .9)
        return img

    def textes(self, img, t):
        reference(img, t, self.td + .1, "Feuillets de Birmingham (évocation)", "Parchemin daté de 568 à 645", self.t1 - .25, 5.0, accent=TURQUOISE)
    def moments(self):
        return [self.t0 + 1.0, self.td + .8, self.tp + 1.0, self.t1 - .6]

    def sons(self):
        return [(self.t0, "nuit", dict(d=self.t1 - self.t0 + .5)), (self.td - .2, "parchemin", {}), (self.tp, "parchemin", {}), (self.t0 + .3, "accord_doux", {})]


# ================================================================ LES PORTES
class Couloir(Plan):
    """Quatre portes étoilées côte à côte sur l'eau, dans la nuit ; sur chacune, un numéro de sourate. Elles s'éclairent l'une après l'autre, puis on avance vers la première."""
    debut = "portes:debut-0.45"
    transition = ("fondu", 1.0)
    etalon = "coran"
    voile_st = "040A24"
    PORTES = ((-3.12, 0.0, 7), (-1.04, -.7, 41), (1.04, -.7, 21), (3.12, 0.0, 50))             # en rang : les quatre numéros se lisent
    E = .72                                                                             # taille des portes

    def preparer(self):
        v = self.v
        self.tr = [v("portes:creation"), v("portes:scenes"), v("portes:dune"), v("portes:lautre")]
        self.ta = v("portes:avance")
        self.affiche = ["numéros de sourate sur les portes : 7, 41, 21, 50"]
        self.p = T.Portes(620, 1700, "23509E", "0C2150", 206)
        self.ros = O.rosace(200)
        self.fd = fond([(0, "030720"), (.40, "0A1C50"), (.55, "1C5A90"), (.60, "2A7AA8"), (1, "061230")])
        self.et = Etoiles(1000, 41, -200, 1200, taille=1.15)
        self.ciel = degrade([(0, "9CE4F0"), (.25, "3E9AC4"), (.6, "1A4A8A"), (1, "081A44")], 40)
        self.po = Poussieres(200, 18, (.75, .95, 1), 2.5, 0, H, (4, -12), (.4, 2.4))
        self.nu = [Calque(D.banc_nuages(1200, 150, "4A9CC8", "164A80", 5, bord=("D8FBFF", .6, 3)), 120, 1090, 12), Calque(D.banc_nuages(1300, 170, "3A86B8", "123C70", 9, bord=("D8FBFF", .6, 3)), 980, 1105, 9)]
        self.lp, self.fi = K.Lampions(17, 12, (1.2, 5.2), (-700, W + 700)), K.Filantes(27, 1.1, 60, 560)

    def camera(self, t):
        a = doux((t - self.t0 + .3) / max(self.ta - self.t0, 1))
        e = doux((t - self.ta + .45) / (self.t1 - self.ta + .60))                         # on s'approche de la première porte
        pos = np.array([mix(.34, .0, a), mix(1.5, .8, a), mix(16.4, 13.4, a)]) * (1 - e) + np.array([self.PORTES[0][0], 0.0, 3.7 * self.E]) * e
        cib = np.array([.05, mix(.10, .0, a), -2.0]) * (1 - e) + np.array([self.PORTES[0][0], 0.0, 0.0]) * e
        self.pr = e                                                                       # 0 : les quatre portes en rang ; 1 : devant la première
        return pos, cib, .012 * math.sin(t * .6) * e

    def image(self, t):
        img = self.fd.copy()
        pos, cib, rl = self.camera(t)
        cam2 = Camera(x=70 * pos[0], z=.02 * (7.4 - pos[2]))
        self.et.poser(img, cam2, t, .95)
        self.fi.poser(img, t, .9)
        f = 1650
        cy = mix(930, 960, self.pr)
        proj = lambda P, dx=0.0: T.Cam3D(tuple(pos), tuple(cib), f, 540, cy, rl).proj(np.array(P, float))
        yh = proj([[0, -1.72 * self.E, -400.0]])[0, 1]
        halo(img, 540, yh, 520, "7CE0F0", .55)
        for c in self.nu:
            c.poser(img, cam2, dy=yh - 1130, dx=8 * (t - self.t0))
        N.eau(img, yh, self.ciel, t * .8, 540, reflet=.9, agitation=.45, lumiere=(.72, .96, 1.0), fond=(.02, .09, .22), echelle=1.1, largeur=190)
        E = self.E
        haut, larg = 1700 / 500.0 * E, 620 / 500.0 * E
        for i, (x, z, n) in sorted(enumerate(self.PORTES), key=lambda q: q[1][1]):
            d = pos[2] - z
            if d < .5:
                continue
            on = pas(self.tr[i] - .15, self.tr[i] + .35, t)
            c = T.Cam3D((pos[0] - x, pos[1], pos[2]), (cib[0] - x, cib[1], cib[2]), f, 540, cy, rl)
            a, b = proj([[x, 0, z]])[0], proj([[x, -1.70 * E, z]])[0]
            k = f / a[2] * E
            halo(img, a[0], a[1], 1.35 * k, "FFE0A0", (.16 + .42 * on))
            # reflet sur l'eau
            reflet_astre(img, b[0], b[1] - 4, .34 * k, ("7FE4F4", "FFE0A0")[i % 2], .34 * (.3 + .7 * on), t, i, min(H, b[1] + 1.1 * k))
            fog = math.exp(-max(d - 4, 0) * .085)
            self.p.rendre(img, c, .055 * on + .02, larg, haut, z=z, lum=np.float32((.66, .78, 1.10)) * (.56 + .55 * on) * mix(.80, 1, fog), lueur=tuple(np.float32((1.0, .78, .46)) * (.06 + .42 * on)))
            e = k / 500 * mix(2.05, 1.0, self.pr)                                         # de loin, le médaillon grandit pour que le numéro se lise
            halo(img, a[0], a[1], 190 * e, "FFE6B0", .55 * on)
            poser_libre(img, self.ros, a[0], a[1], e * (.98 + .05 * rebond(on)), .10 * (t - self.t0) * (1 if i % 2 else -1), 1, teinte=(mix(.45, 1.05, on),) * 3)
            if on > .02:
                T_ = 124 if n < 10 else 98
                Y.ecrire(img, str(n), a[0], a[1] + .34 * T_, "titre", T_, IVOIRE, on, 0, .7, 0, ech=e, note=False)
        rayons_dieu(img, 540, yh - 60, .28, (.72, .95, 1.0), .74, .9)
        self.lp.poser(img, Camera(x=300 * pos[0] - 60, z=.10 * (16.4 - pos[2])), t, max(yh, 960), 760, 1 - pas(.55, .95, self.pr))      # des lampes dérivent vers les portes
        eclat(img, .74, .45)
        self.po.poser(img, cam2, t, .8)
        return img

    def moments(self):
        return [self.t0 + 1.2, self.tr[1] + .4, self.tr[3] + .4, self.t1 - .6]

    def sons(self):
        return [(self.t0, "nuit", dict(d=self.t1 - self.t0 + 1))] + [(x - .1, "medaillon", dict(k=i)) for i, x in enumerate(self.tr)] + [(self.ta - .1, "elevation", dict(d=1.8))]


class MondeBleu:
    """Voûte d'arcs sans nombre au-dessus d'une terre montagneuse, sous la nuit (sourate 7, 54)."""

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
        self.to = K.Touffes(24, 1960, (.96, 1.3), 15, "2C5A5E", "0C2230", (90, 300), (.7, 1.1), bord=("FFE0A0", .5, 2.5), etage=140)
        self.fi = K.Filantes(31, 1.2, 60, 460)

    def image(self, t, cam, cieux, terre, lampes, tl, bas=0.0):
        img = self.fd.copy()
        self.et.poser(img, cam, t, 1.0)
        self.fi.poser(img, t, .8)
        x, y, k0 = cam.point(540, 1190, 7)
        halo(img, x, y - 40, 420, "9CEBFF", .70)
        for k, tex in enumerate((self.dome, *self.voute)):                          # la voûte se déploie ; les deux trames d'arcs glissent l'une sur l'autre
            u = (cieux - .10 * k) / .80
            if u <= 0:
                continue
            X, Y_, z = cam.point(540, 1190, 6.4 - .8 * k)
            e = max(rebond(sat(u), 1.0), .001) * (1 + (0, .016, -.016)[k] * math.sin(t * 1.3))
            poser_libre(img, tex, X, Y_, z * e, (0, .014, -.014)[k] * math.sin(t * .8), min(u * 3, 1), ax=.5, ay=(self.R + 10) / tex.shape[0])
        if cieux > .5:                                                                    # des lueurs courent le long des arcs
            for k in range(5):
                Xc, Yc, zc = cam.point(540, 1190, 5.6)
                r_ = (212 + 28.5 * (3 + 5 * k)) * zc
                f_ = lambda q, k=k, r_=r_: (Xc + r_ * math.cos(math.pi + math.pi * ((.24 * q * (1 if k % 2 else -1) + .37 * k) % 1.0)), Yc + r_ * math.sin(math.pi + math.pi * ((.24 * q * (1 if k % 2 else -1) + .37 * k) % 1.0)))
                K.trainee(img, f_, t, 60, .9, ("FFF4CC", "FFD88A", "BFF4FA"), 2.8, (0, 0), 14, .95 * sat(cieux - .5), 90 + k)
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
            if i == 1 and terre > .6:                                                      # l'eau descend des hauteurs
                for k, X0 in enumerate((330, 700, 822)):
                    xi = int(np.clip(X0 - b.x + b.tex.shape[1] / 2, 0, b.tex.shape[1] - 1))
                    X, Y0, s_ = cam.point(X0, b.y + b.crete[xi] - b.tete + bas * 1.4 + 30, b.z)
                    K.cascade(img, X - 9, X + 9, Y0, Y0 + 130, t, .80 * pas(.6, .95, terre), .6, "F4FFFF", 96 + k)
                    K.lueurs(img, [(X, Y0 + 132, 40 + 8 * math.sin(6 * t + k), "F4FFFF", .45 * pas(.6, .95, terre))])
        self.to.poser(img, cam, t, 1, (1, 1, 1), 1, bas * 2.2, sat(terre * 1.2))
        eclat(img, .72, .45)
        self.po.poser(img, cam, t, .8)
        return img


class PorteSept(G.PorteMonde):
    """La porte 7 s'ouvre sur un monde : une voûte de cieux se déploie, la terre se lève, six lampes s'allument ensemble."""
    debut = "coran7:debut-0.40"
    transition = ("traversee", .90, dict(cx=540, cy=905, fort=.8))
    numero, quand_numero, quand_ouvre, duree_ouverture = 7, "coran7:7-0.05", "coran7:7>+0.05", 1.25

    def decor(self):
        self.t6 = self.v("coran7:6")
        self.tm = self.v("coran7:cieux")
        self.m = MondeBleu()

    def monde(self, t):
        u = self.u(t)
        cam = Camera(x=-20 + 40 * u, y=60 - 70 * u, z=.16 * u)
        img = self.m.image(t, cam, (t - self.to + .10) / 1.6, sat((t - self.to - .10) / 1.5), 0, self.t6)
        a, v = pas(self.t6 - .05, self.t6 + .22, t), max(t - self.t6, 0)
        if a > 0:                                                                          # six lampes s'allument ensemble : des étoiles d'or nettes dans une clarté douce, pour qu'on les compte
            e = ressort(v / .55) if v < 1.2 else 1
            for k in range(6):
                q = math.pi + math.pi * (k + .5) / 6
                X, Y_, _ = cam.point(540 + 452 * math.cos(q), 1130 + 470 * math.sin(q), 5)
                b = 1 + .08 * math.sin(5 * t + 1.9 * k)
                halo(img, X, Y_, 118 * e, "FFB850", .46 * a * b)
                poser_libre(img, self.m.lampe, X, Y_, 1.70 * e, .5 * t + k, a, teinte=(1.0, .84, .50))
                poser_libre(img, self.m.lampe, X, Y_, .95 * e, .5 * t + k + .39, a)
                K.trainee(img, lambda p, X=X, Y_=Y_: (X, Y_), t, 90, .9, ("FFE6A8", "FFFFFF", "FFC060"), 2.6, (0, 40), 150, .95 * a, 170 + k, self.t6 - .02, self.t6 + .16)      # une gerbe à l'allumage
        return img

    def textes(self, img, t):
        reference(img, t, self.to + .55 * self.duree_ouverture, "Sourate 7, verset 54", t1=self.t1 + .1, accent=TURQUOISE)
    def moments(self):
        return [self.t0 + .8, self.tn + .4, self.to + .8, self.t6 + .5]

    def sons(self):
        return self.sons_porte() + [(self.to + .3, "arcs", dict(n=7, pas=.12)), (self.to + .5, "terre", {}), (self.t6, "accord", {})]


class Trone(Plan):
    """Le Trône n'est pas représenté : on traverse des nuées dans une clarté égale, sans foyer ni « là-haut » : l'image ne dit pas où il est."""
    debut = "coran7:setablit-0.25"
    transition = ("fondu", .70)
    etalon = "coran"
    voile_st = "0A2A5C"

    def preparer(self):
        self.t6 = self.v("coran7:6")
        self.fd = fond([(0, "9AD4EC"), (.5, "A8DCF0"), (1, "90CCE8")])
        r = np.random.default_rng(8)
        self.nu = []
        for k in range(11):
            y = 1750 - 260 * k + r.uniform(-50, 50)
            z = r.uniform(1.4, 4.0)
            q = sat(k / 10)
            self.nu.append(Calque(D.banc_nuages(r.uniform(700, 1100), r.uniform(110, 170), melange("DCF2FA", "F0FAFE", q), melange("7ABCDC", "8CC8E4", q), 50 + k, bord=("FFFFFF", .8, 4), ombre=(0, 10, 18, .26)), r.uniform(100, 980), y, z))
        for k in range(9):                                                               # d'autres nuées, plus loin et plus petites
            self.nu.append(Calque(D.banc_nuages(r.uniform(420, 640), r.uniform(70, 110), "E4F4FC", "A8D4EA", 70 + k, bord=("FFFFFF", .7, 3), ombre=(0, 7, 12, .20)), r.uniform(60, 1020), 1680 - 330 * k, r.uniform(4.6, 8.0)))
        self.nu.sort(key=lambda c: -c.z)
        self.pr = [Calque(floutex(D.banc_nuages(1300, 330, "FFFFFF", "A8D4EA", 90 + k), 4), x, y, z) for k, (x, y, z) in enumerate(((60, 1500, 1.02), (1050, 700, .96), (240, -80, 1.0)))]      # et celles qu'on frôle
        self.ru = K.Rubans(9, 100, 1800, 33, 1.3)
        self.po = Poussieres(190, 24, (1, .96, .82), 2.6, 0, H, (0, 60))

    def image(self, t):
        u = doux((t - self.t0 + .15) / (self.t1 - self.t0 + .5))
        img = self.fd * (.82 + .16 * u)                                                    # la même clarté partout, qui monte doucement
        cam = Camera(x=-60 + 120 * u, y=-820 * u, z=.45 * u)
        for c in self.nu:
            c.poser(img, cam, dx=14 * math.sin(t * .6 + c.y) + (18 if int(c.y) % 2 else -18) * (t - self.t0))
        self.ru.poser(img, t, "5EA4C6", .70, plein=True)
        for k, c in enumerate(self.pr):
            c.poser(img, cam, dx=(60, -70, 50)[k] * (t - self.t0), op=.90)
        brume(img, -200, 2100, "FFFFFF", .16 + .20 * u, t, .004, .06, 9, .1)
        eclat(img, .90, .30)
        self.po.poser(img, cam, t, .9)
        return img

    def textes(self, img, t):
        reference(img, t, self.t0 + .3, "Sourate 7, verset 54", "Le Trône n'est pas représenté", self.t1 + .1, encre=("10304E", "1E7A8A"))
    def moments(self):
        return [self.t0 + .6, self.t1 - .4]

    def sons(self):
        return [(self.t0, "elevation", dict(d=self.t1 - self.t0))]


class NuitPoursuit(Plan):
    """La nuit, lourde d'étoiles, court derrière le jour, qui court devant elle, sans jamais s'arrêter."""
    debut = "astres:debut-0.95"
    transition = ("fondu", .70)
    etalon = "coran"
    voile_st = "0A1838"

    def preparer(self):
        self.jour_ = fond([(0, "3E9AD8"), (.34, "A8E0F0"), (.56, "FFF2CC"), (1, "E8C88A")])
        self.nuit_ = fond([(0, "040820"), (.34, "10245E"), (.56, "2A4E94"), (1, "0A1434")])
        self.et = Etoiles(900, 47, -100, 1250, taille=1.2)
        P = lambda *q: (lambda d, y: [V.palmier(d, x, y[x], h, g) if k == "palmier" else V.arbre(d, x, y[x], h, g, k) for x, h, g, k in q])
        self.b = [bande(1900, 80, 520, 1130, 7, 110, 52, 2.8, "montagne", "8AC4CC", "4A8AA0", x=580, bord=("F4FFFC", .7, 3)),
                  bande(1900, 460, 520, 1290, 3.0, 60, 57, 2.0, "dune", "D8B070", "8A6A4A", P((420, 330, 3, "palmier"), (520, 270, 5, "palmier"), (1330, 360, 7, "palmier")), None, x=560, bord=("FFF4D0", .75, 3)),
                  bande(1700, 160, 760, 1560, 1.3, 90, 66, 1.6, "dune", "8A7050", "2E2A30", x=560, bord=("FFE8B8", .7, 4))]
        self.po = Poussieres(150, 27, (.9, .96, 1), 2.3, 0, H, (60, -6))
        self.nj = [Calque(D.banc_nuages(620 + 90 * k, 110, "FFFFFF", "C4DCF0", 75 + k), x, y, z) for k, (x, y, z) in enumerate(((160, 380, 6), (700, 620, 5), (1240, 300, 7), (1500, 700, 5)))]
        self.fi, self.me, self.ru = K.Filantes(35, .7, 60, 760), B.Meteo("sable", 160, 9), K.Rubans(7, 700, 1700, 37, 2.0)
        self.vl = G.OiseauHaut(36, n=12, vitesse=1.6)

    def lisiere(self, q):
        """Un point de la lisière entre la nuit et le jour, à l'instant q (tiré au sort selon l'instant)."""
        k = round(q * 1000)
        y = H * float(K._h(k, 3.3))
        n = int(K._h(k, 7.1) * 4) - 1
        return ((n / 2 - .30 + (q - self.t0) * .52) * 1500 - .16 * (y - 960) - 24 * math.sin(y / 120 + q * 2.2)), y

    def front(self, t):
        """Part de nuit par colonne : des bandes de nuit chassent des bandes de jour, vers la droite."""
        x = np.arange(W, dtype=np.float32)
        y = np.arange(H, dtype=np.float32)[:, None]
        p = (x[None] + .16 * (y - 960) + 24 * np.sin(y / 120 + t * 2.2)) / 1500 - (t - self.t0) * .52 + .30
        s = np.sin(TAU * p)
        return np.clip(s * 4.2 + .5, 0, 1).astype(np.float32), s

    def image(self, t):
        v = t - self.t0
        m, s = self.front(t)
        cam = Camera(x=46 * v, z=.04 * v)
        a, b = self.jour_.copy(), self.nuit_.copy()
        self.et.poser(b, cam, t, 1.0)
        self.fi.poser(b, t, 1)
        for k, c in enumerate(self.nj):
            c.poser(a, cam, dx=(70 + 12 * k) * v)
            c.poser(b, cam, dx=(70 + 12 * k) * v, teinte=(.22, .30, .62), op=.8)
        for k in range(5):                                                               # des oiseaux filent avec le jour
            poser_libre(a, self.vl.texture(t, .17 * k), 250 + 300 * v + 74 * (k % 3), 480 + 66 * k + 10 * math.sin(3 * t + k), .9, -.05, 1)
        for i, c in enumerate(self.b):
            c.poser(a, cam)
            c.poser(b, cam, teinte=((.34, .46, .90), (.26, .36, .78), (.24, .32, .70))[i])
        N.fondre(a, b, m)
        img = a
        li = np.exp(-(s / .085) ** 2) * .70                                                # la lisière : un trait d'aube
        img += li[..., None].astype(np.float32) * np.float32((1.0, .82, .58)) * .62
        K.trainee(img, self.lisiere, t, 260, 1.0, ("FFE2A8", "FFFFFF", "FFB870"), 4.6, (300, 10), 110, 1.0, 41)      # l'aube s'effrite en poussière d'or
        self.ru.poser(img, t, "FFF4E0", .45)
        self.me.poser(img, t, .6)
        eclat(img, .80, .42)
        self.po.poser(img, cam, t, .7)
        return img

    def moments(self):
        return [self.t0 + .5, self.t0 + 1.4, self.t1 - .2]

    def sons(self):
        return [(self.t0, "vent", dict(d=self.t1 - self.t0 + .4)), (self.t0 + .1, "passage", dict(k=1)), (self.t0 + 1.05, "passage", dict(k=2))]


class AstresSoumis(Plan):
    """Un astrolabe : la lune sur un anneau, le soleil sur un autre, les étoiles sur un troisième ; au mot « soumis », tout prend la même allure."""
    debut = "astres:et-0.25"
    transition = ("etoile", .80, dict(cy=1010))
    etalon = "coran"
    voile_st = "040A24"
    RL, RS, RE = 250, 440, 600                                                # anneaux de la lune, du soleil, des étoiles

    def preparer(self):
        v = self.v
        self.ts, self.tl, self.te, self.tm, self.tc = v("astres:soleil"), v("astres:lune"), v("astres:etoiles"), v("astres:soumis"), v("astres:commandement")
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
        self.fi, self.cs = K.Filantes(39, 1.0, 60, 520), K.Constellations(43, 3, 90, 990, 130, 330)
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
        self.fi.poser(img, t, .8)
        self.cs.poser(img, t, self.te - .1, .05, .9)
        x, y = 540, 1010
        ang = [np.interp(t, self.gt, self.ga[:, i]) for i in range(4)]
        for k, (X, Y_, s_, m_) in enumerate(((96, 330, .46, 1), (990, 420, .38, 0), (70, 1700, .40, 0), (1000, 1650, .52, 1))):      # de petits cadrans tournent avec le grand
            tex, _ = self.an[m_]
            halo(img, X, Y_, 190 * s_ / .4, "2E8CC0", .35)
            poser_libre(img, tex, X, Y_, s_ * (1 if m_ == 0 else .62), (-1.6 if k % 2 else 1.6) * ang[0], .85, teinte=(.70, .76, .92))
            poser_libre(img, self.bras, X, Y_, s_ * (.62 if m_ == 0 else .66), (1.6 if k % 2 else -1.6) * ang[1], .85, teinte=(.70, .76, .92))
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
        def orbite(i, R_, a0):
            return lambda q: (x + (R_ - 17) * e * math.cos(a0 + float(np.interp(q, self.gt, self.ga[:, i]))), y + (R_ - 17) * e * incl * math.sin(a0 + float(np.interp(q, self.gt, self.ga[:, i]))))
        K.trainee(img, orbite(1, self.RS, .72), t, 64, 3.4, ("FFD070", "FFF2C0", "FFA040"), 3.2, (0, 0), 46, 1.0, 45, self.ts - .2)
        K.trainee(img, orbite(0, self.RL, -2.18), t, 50, 3.6, ("DCE6FF", "FFFFFF"), 3.0, (0, 0), 40, 1.0, 47, self.tl - .2)
        K.trainee(img, lambda q: (x, y), t, 900, 1.5, ("FFE6A8", "FFFFFF", "8AE4F0"), 3.2, (0, 0), 1250, 1.0, 49, self.tc - .06, self.tc + .20)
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
        eclat(img, .72, .48)
        self.po.poser(img, cam2, t, .7)
        return img

    def moments(self):
        return [self.ts + .3, self.te + .35, self.tc + .15]

    def sons(self):
        return [(self.t0, "mecanique", dict(d=self.t1 - self.t0)), (self.ts, "medaillon", dict(k=1)), (self.tl, "medaillon", dict(k=5)), (self.te, "etoiles", dict(d=1.0)), (self.tc, "accord", {})]


# ================================================================ SOURATE 41
def profil_mont(w, graine=1):
    """Silhouette d'un massif (hauteur 0 à 1 par colonne) : plusieurs sommets inégaux, des cols. Jamais un triangle seul : on lirait une pyramide."""
    r = np.random.default_rng(graine)
    x = np.linspace(-1, 1, w)
    g = 1 if graine % 2 else -1
    S = [(-.08, 1.0, .70, .56), (.18, .86, .30, .36), (.44, .74, .40, .50), (-.38, .78, .38, .36), (-.64, .58, .34, .36), (.72, .50, .30, .28)]
    prof = []
    for c, ht, a, b in S:                                                               # (centre, hauteur, largeur à gauche, largeur à droite)
        c, ht = g * c + r.uniform(-.05, .05), ht * (1 if ht == 1.0 else r.uniform(.88, 1.10))
        a, b = (a, b) if g > 0 else (b, a)
        d = np.where(x < c, (c - x) / a, (x - c) / b)
        prof.append(ht * np.clip(1 - d, 0, 1) ** 1.22)
    y = np.maximum(np.maximum.reduce(prof), .56 * np.clip(1 - np.abs(x) ** 2.6, 0, 1) + .05 * np.sin(5 * x + graine))      # un socle commun : des cols, pas des aiguilles
    n = V.bruit1(w, graine, 9, 6) * .085 + V.bruit1(w, graine + 40, 30, 4) * .030
    return np.clip(y + n * np.clip(y * 1.8, 0, 1) * np.clip((1 - np.abs(x)) * 5, 0, 1), 0, 1.02)


def pic(w=560, h=520, graine=1, c0="E0B878", c1="6A4A44"):
    """Un massif de papier : plusieurs sommets inégaux, flancs creusés, arêtes brisées, chaque arête a son versant à l'ombre. Pied large, noyé dans le sol.
    Marges de 70 px autour."""
    from scipy.signal import find_peaks
    r = np.random.default_rng(graine + 500)
    M = 70
    W_, H_ = w + 2 * M, h + M
    y = profil_mont(w, graine) * h * .95
    Y_ = H_ - np.maximum(y, 0)
    X = np.arange(w) + M
    d = Dessin(W_, H_)
    d.ligne(np.vstack([np.column_stack([X, Y_]), [(w + M, H_), (M, H_)]]), True).plein()
    a = d.alpha()
    t = decoupe(a, c0, c1, y0=M, y1=H_, bord=("FFF6DC", .85, 4), ombre=(0, 10, 20, .5), relief=.30, grain=.10)
    ys = flou(y[None].astype(np.float32), 5)[0]
    P, _ = find_peaks(ys, prominence=h * .035, distance=int(w * .06))
    cr = [0] + [int(p + np.argmin(ys[p:q])) for p, q in zip(P, list(P[1:]) + [w - 1])]        # creux entre deux sommets
    for ton, force in ((0, .52), (1, .34)):
        d = Dessin(W_, H_)
        for k, p in enumerate(P):
            p1 = cr[k + 1]
            z = r.uniform(-1, 1, (2, 12))
            pied = lambda x0, j, dec: [(X[0] + x0 + dec * q / 11 * (H_ - Y_[x0]) + 15 * z[j][q] * (q > 0), Y_[x0] + (H_ - Y_[x0]) * q / 11) for q in range(12)]
            if ton == 0:                                                                # versant à l'ombre : de l'arête au creux
                A = pied(p, 0, .10 * r.uniform(-1, 1.6))
                B_ = pied(p1, 1, .16)
                d.ligne(A + B_[::-1] + [(X[q], Y_[q]) for q in range(p1, p, -1)], True).plein()
            else:                                                                       # une arête secondaire, à mi-pente, du côté éclairé
                q0 = int(mix(cr[k], p, r.uniform(.45, .70)))
                y0 = Y_[q0] + 14
                L = (H_ - y0) * r.uniform(.45, .75)
                d.ligne([(X[q0], y0), (X[q0] + .10 * L + 8 * z[0][1], y0 + .35 * L), (X[q0] - .02 * L, y0 + .7 * L), (X[q0] + .16 * L, y0 + L), (X[q0] + .30 * L, y0 + L * .8), (X[q0] + .22 * L, y0 + .4 * L)], True).plein()
        t = O._sur(t, decoupe((flou(d.alpha(), .8) * a * force).astype(np.float32), melange(c1, "101830", .40), melange(c1, "101830", .62), ombre=None, relief=.1, grain=.05))
    d = Dessin(W_, H_)
    for q in range(1, 8):
        yy = H_ - h * q / 9.0
        Z = np.arange(0, W_, 5)
        d.ligne(np.column_stack([Z, yy + 16 * np.sin(Z / 61 + q * 1.7) + 10 * np.sin(Z / 23 + q) + 6 * np.sin(Z / 9.5 + 3 * q)])).trait(1.8)
    return O._sur(t, decoupe((d.alpha() * a * .22).astype(np.float32), "FFF0D0", "FFE0B0", ombre=None, relief=0, grain=0))


class MondeFumee:
    """Sourate 41, 9-12 : une terre qui se fait par couches, des montagnes qu'on pose, des ressources ; au-dessus, un ciel qui n'est que fumée.
    Aucun astre, aucune étoile."""

    def __init__(self):
        self.fd = fond([(0, "101A2A"), (.30, "24364C"), (.52, "4E6C80"), (.64, "86A0A6"), (1, "16222E")])
        self.vo = []
        r = np.random.default_rng(5)
        self.nf = [Calque(D.banc_nuages(1100 + 90 * k, 210 + 26 * k, melange("5E7688", "A8BCC2", k / 6), melange("223448", "4E6A7C", k / 6), 21 + k, bord=("DCEEF2", .40, 4), ombre=(0, 14, 30, .5)), (120, 900, 380, 1010, 60, 640)[k], (330, 470, 640, 190, 800, 60)[k], 8 - .9 * k) for k in range(6)]
        for c in self.nf:                                                               # dessous des nuées fondu : de la fumée, pas des nuages à base plate
            h = c.tex.shape[0]
            f = np.clip((h * .86 - np.arange(h, dtype=np.float32)) / (h * .52), 0, 1)
            f = f * f * (3 - 2 * f) * np.clip(np.arange(h, dtype=np.float32) / 46, 0, 1)       # et pas de bord droit en haut ni sur les côtés (ombre coupée)
            x = np.arange(c.tex.shape[1], dtype=np.float32)
            g = np.clip(np.minimum(x, x[::-1]) / 60, 0, 1)
            c.tex = (c.tex.astype(np.float32) * f[:, None, None] * g[None, :, None]).astype(np.uint8)
        for k in range(6):                                                              # volutes de papier, en profondeur
            d = Dessin(760, 760)
            P = []                                                                      # une seule bande qui s'enroule, épaisse au bord, fine au cœur
            for q in range(90):
                u = q / 89
                a_ = k + 3.6 * math.pi * u * (1 if k % 2 else -1)
                R_ = 330 * (1 - u) ** .82 + 10
                P.append((380 + R_ * math.cos(a_), 380 + R_ * math.sin(a_), 50 * (1 - u) ** .7 * min(u * 9, 1) + 5))
            for q in range(89):
                d.ligne([P[q][:2], P[q + 1][:2]]).trait((P[q][2] + P[q + 1][2]) / 2)
            z = 8.4 - .95 * k
            self.vo.append((decoupe(d.alpha(), melange("6E8A9C", "B8CCD2", k / 5), melange("2E4258", "5A7688", k / 5), bord=("E8F6FA", .45, 4), ombre=(0, 14, 28, .45), relief=.25), r.uniform(0, W), r.uniform(120, 860), z, r.uniform(0, TAU), 1 if k % 2 else -1))
        self.co = [bande(1900, 60, 700, 1150, 5, 34, 71, 2.0, "colline", "B8A088", "6E5A54", x=560, bord=("FFF4DC", .7, 4)), bande(1900, 60, 700, 1290, 3.0, 40, 75, 1.8, "colline", "9A7C62", "4A3A38", None, (900, (8, 26), 6), x=560, bord=("FFECCC", .7, 4)),
                   bande(1900, 130, 800, 1490, 1.6, 44, 79, 1.6, "colline", "6E5442", "241A20", None, (1300, (12, 60), 9), x=560, bord=("FFE4BC", .7, 4))]
        self.pi = [(pic(820, 640, 3, "D8BC94", "5E5058"), 170, 1330, 4.4), (pic(980, 800, 8, "EAD0A4", "6E5C60"), 620, 1340, 4.0), (pic(760, 560, 12, "CDB08A", "54484E"), 1010, 1330, 4.2)]
        self.re = []                                                                    # ressources : palmiers, blé, arbres à fruits
        for i, (g, x, y, z, h) in enumerate((("chene", 170, 1330, 2.9, 380), ("olivier", 290, 1340, 2.8, 270), ("olivier", 850, 1330, 2.9, 340), ("chene", 990, 1350, 2.7, 300), ("chene", 960, 1530, 1.55, 560))):
            w = int(h * 1.35)
            d = Dessin(w, int(h * 1.2))
            if g == "palmier":
                V.palmier(d, w / 2, h * 1.2 - 8, h, 3 + i)
            else:
                V.arbre(d, w / 2, h * 1.2 - 8, h, 13 + i, g, 1.1)
            self.re.append((decoupe(d.alpha(), "8CB082", "2A5450", bord=("FFFAD8", .6, 3), ombre=(0, 7, 12, .4)), x, y, z, .16 * i))
        self.bl = []
        for i in range(12):
            d = Dessin(230, 270)
            for q in range(6):
                V.ble(d, 26 + 36 * q, 264, 150 + 80 * ((q * 7 + i) % 5) / 5, .06 * math.sin(q + i), 90 + 6 * i + q)
            self.bl.append((decoupe(d.alpha(), "FFDE88", "B07A34", bord=("FFFBE0", .6, 2.5), ombre=(0, 5, 8, .35)), 10 + 96 * i, 1512 + 10 * math.sin(i * 2.1), .05 * i))
        self.po = Poussieres(180, 33, (.86, .94, 1), 2.4, 0, H, (10, -14), (.4, 2.4))
        self.to = K.Touffes(26, 1965, (.96, 1.3), 19, "7E8A58", "2E3226", (80, 280), (.6, 1.0), bord=("FFECC4", .5, 2.5), etage=130)
        self.pa = K.Parterre(K.Fleurs(7), 15, 1590, (1.05, 1.5), 23, (.28, .42), pente_y=300)
        self.ec = [K.Jaillissement(70, 60 + i, "D8B48A", plein=True) for i in range(3)]
        self.ro = [(K.roche(a, g, "B89878", "5A443C", ("FFF0D4", .7, 3)), x, y, n) for a, g, x, y, n in ((70, 3, 130, 1290, 1), (54, 7, 205, 1296, 1), (92, 9, 880, 1292, 1), (62, 12, 1010, 1300, 1), (130, 15, 930, 1570, 2), (88, 19, 1030, 1610, 2),
                   (104, 22, 60, 1660, 2), (70, 26, 330, 1545, 2))]
        self.fru = []                                                                    # des fruits dans les arbres : « ses ressources alimentaires »
        for i, (tex, *_ ) in enumerate(self.re):
            a_ = tex[..., 3]
            ys, xs = np.where(a_[: int(a_.shape[0] * .55)] > 210)
            j = r.permutation(len(xs))[:13]
            self.fru.append([(float(xs[q]), float(ys[q])) for q in j])
        self.fr = []
        for c_ in ("E8502E", "F2A23A", "B84A8A"):
            d = Dessin(60, 60)
            d.rond(30, 32, 15).plein()
            self.fr.append(decoupe(d.alpha(), melange(c_, "FFFFFF", .35), c_, bord=("FFFFFF", .7, 3), ombre=(0, 3, 5, .4), relief=.3))
        # source : un ruisseau qui descend de la montagne
        P = np.array([(604, 1262), (628, 1300), (606, 1340), (560, 1385), (566, 1440), (640, 1510), (690, 1600), (640, 1720), (560, 1850), (540, 2000)], float)
        k = np.linspace(0, len(P) - 1, 60)
        q = np.stack([np.interp(k, np.arange(len(P)), P[:, j]) for j in (0, 1)], 1)
        for _ in range(3):                                                              # courbe adoucie
            q[1:-1] = .25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:]
        self.ri = q

    def fumee(self, img, t, dens=1.0, spirale=0.0, y=0.0, clair=0.0):
        """Ciel de fumée : un bruit qui s'enroule, et des volutes de papier. spirale 0..1 : la fumée s'enroule vers l'horizon ; clair : éclaircissement."""
        w, h = W // 8, H // 8
        N.graine(77)
        a = N.bruit(w, h, 1.7 + t * .05, 2.4 - t * .09, .022, .030, t * .11, 5, .56, 0, 1.6)
        b = N.bruit(w, h, 6.3 - t * .06, 1.1 - t * .05, .050, .058, 3 + t * .16, 4, .5, 0, 1.0)
        N.graine(7)
        m = np.clip(.52 + .62 * a + .22 * b, 0, 1)
        gy = (np.arange(h, dtype=np.float32) * 8 - y)[:, None]
        v = np.clip(1.16 - gy / 1180.0, 0, 1) ** .7
        c = col("0E1826")[None, None] * (1 - m[..., None]) + mix(col("A8C0C8"), col("FFE6B8"), clair)[None, None] * m[..., None]
        al = np.broadcast_to(np.clip(dens * v, 0, 1), m.shape)
        g = cv2.resize(np.concatenate([c, al[..., None]], -1).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        q = np.clip(g[..., 3:4], 0, 1)
        img *= 1 - q
        img += np.clip(g[..., :3], 0, 1.2) * q

    def volutes(self, img, cam, t, op=1.0, spirale=0.0, dy=0.0, teinte=(1, 1, 1)):
        for k, c in enumerate(self.nf):
            c.poser(img, cam, dx=(26, -20)[k % 2] * math.sin(t * .35 + k) + (14, -11)[k % 2] * t % 160 - 80, dy=dy + 90 * spirale, op=op * .72 * (1 - .75 * spirale), teinte=teinte)
        for tex, x, y, z, p, s in self.vo:
            X, Y_, k = cam.point(x + 40 * math.sin(t * .4 + p), y + dy + 24 * math.sin(t * .5 + 2 * p), z)
            if spirale > 0:
                X, Y_ = mix(X, 540 + (X - 540) * .35, spirale), mix(Y_, 1010 - 60 * math.sin(p), spirale)
            poser_libre(img, tex, X, Y_, k * (.62 + .05 * z / 4) * (1 - .45 * spirale), s * (.20 * t + 2.2 * spirale) + p, op * .80, teinte=teinte)

    def pierres(self, img, cam, n, dy, z, te):
        for tex, x, y, m in self.ro:
            if m == n:
                X, Y_, k = cam.point(x, y + dy, z)
                if Y_ < H + 160:
                    poser_libre(img, tex, X, Y_, k, 0, 1, teinte=te, ax=.5, ay=.88)

    def fruits(self, img, i, X, Y_, k, t, tr, te):
        tex = self.re[i][0]
        for j, (fx, fy) in enumerate(self.fru[i]):
            q = rebond(sat((t - tr - .75 - .05 * j) / .5), 1.7)
            if q > .01:
                poser_libre(img, self.fr[(i + j // 5) % 3], X + (fx - .5 * tex.shape[1]) * k, Y_ + (fy - .985 * tex.shape[0]) * k + 3 * math.sin(1.6 * t + j), k * q * .82, .1 * math.sin(t + j), 1, teinte=te)

    def terre(self, img, cam, t, tc, tm, tr, or_=0.0, dy=0.0):
        """tc, tm, tr : instants où la terre se fait, où les montagnes se posent, où les ressources arrivent. or_ : lueur dorée ; dy : la terre descend
        dans l'image quand on lève les yeux."""
        if dy:
            cam = Camera(cam.x, cam.y, cam.z, cam.zoom, cam.rot, cam.cx, cam.cy)
            point = cam.point
            cam.point = lambda x, y, z=1.0: (lambda q: (q[0], q[1] + dy * (1 + .5 / z), q[2]))(point(x, y, z))
        g = 1 + .35 * or_
        te = (g * 1.04, g, g * .94)
        em = lambda k: 1 - rebond(sat((t - tc - .16 * k) / .95), 1.0)
        self.co[0].poser(img, cam, dy=560 * em(0), teinte=te)
        brume(img, 1090 + dy, 1260 + dy, "C8D4D0", .30, t, .009, .06, 3)

        def monts(zmin, zmax):
            for i, (tex, x, y, z) in enumerate(self.pi):
                if not zmin <= z < zmax:
                    continue
                v = t - (tm + .24 * i)
                if v < -.42:
                    continue
                q = sat((v + .42) / .42)                                              # chute, puis elle s'enfonce et ne bouge plus
                X, Y_, k = cam.point(x, y - 1500 * (1 - q ** 2) + 26 * math.exp(-max(v, 0) * 9) * math.sin(max(v, 0) * 34) * (v > 0), z)
                poser_libre(img, tex, X, Y_ + 24 * k, k, 0, 1, teinte=te, ax=.5, ay=1.0)
                if 0 < v < .9:
                    r = np.random.default_rng(i)
                    n = 40
                    a, s_ = r.uniform(-1, 1, n), r.uniform(.3, 1, n)
                    px = X + a * 250 * k * (.7 + .9 * v)
                    py = Y_ + 6 - s_ * 150 * v * (1 - .7 * v)
                    N.semer(img, np.column_stack([px, py, 7 + 20 * v * s_, np.tile(col("E8CFA8"), (n, 1)), .34 * (1 - v / .9) * s_]), 0)
                if 0 < v < 2:                                                         # la montagne s'ancre : des pierres sautent
                    self.ec[i % 3].poser(img, t, tm + .24 * i, X - 260 * k, X + 260 * k, Y_ - 6, .75, 640, 1.0)
        monts(3.5, 9)
        self.co[1].poser(img, cam, dy=760 * em(1), teinte=te)
        self.pierres(img, cam, 1, 760 * em(1), 3.0, te)
        monts(0, 3.5)
        # le ruisseau
        w = sat((t - tr + .1) / 1.4)
        for (tex, x, y, z, d0) in self.re[:4]:
            e = rebond(sat((t - tr - d0) / .8), 1.2)
            if e > .01:
                X, Y_, k = cam.point(x, y, z)
                poser_libre(img, tex, X, Y_, k * e, .012 * math.sin(t * 1.4 + x), 1, teinte=te, ax=.5, ay=.985)
                self.fruits(img, [q[0] is tex for q in self.re].index(True), X, Y_, k * e, t, tr, te)
        if w > 0:                                                                        # une cascade nourrit le ruisseau
            X, Y_, k = cam.point(604, 1262, 3.0)
            K.cascade(img, X - 13, X + 13, Y_ - 210 * k, Y_ + 6, t, .85 * w, .62, "F0FDFF", 88)
            K.lueurs(img, [(X + 16 * (j - 1), Y_ + 2, 44 + 9 * math.sin(6 * t + 2 * j), "F0FDFF", .36 * w) for j in range(3)])
        self.co[2].poser(img, cam, dy=960 * em(2), teinte=te)
        self.pierres(img, cam, 2, 960 * em(2), 1.6, te)
        if w > 0:
            n = max(int(len(self.ri) * w), 3)
            L, R, C = [], [], []
            for i in range(n):
                u = i / (len(self.ri) - 1)
                x_, y_, k = cam.point(self.ri[i][0], self.ri[i][1], mix(3.0, 1.6, sat(u * 1.6)))
                e = (4 + 62 * u ** 1.5) * (1 + .10 * math.sin(9 * u + t * 1.8)) * k * min((n - i) / 4, 1)
                L.append((x_ - e, y_))
                R.append((x_ + e, y_))
                C.append((x_, y_, e))
            d = Dessin(W, H)
            d.courbe(L + R[::-1], True, .5).plein()
            m = flou(d.alpha(), .7)
            yy = np.arange(H, dtype=np.float32) - dy
            c = np.stack([np.interp(yy / H, (.62, .70, .84, 1.0), [col(q)[j] for q in ("E4FCFF", "9AE4F0", "4AA8CC", "1C5E90")]) for j in range(3)], 1).astype(np.float32)
            img *= (1 - .94 * m)[..., None]
            img += .94 * m[..., None] * c[:, None, :]
            d = Dessin(W, H)                                                              # filets de lumière qui suivent le courant
            for q in (-.62, -.22, .20, .60):
                for i in range(n - 1):
                    f = .5 + .5 * math.sin(i * .9 - t * 7 + 5 * q)
                    if f > .45:
                        d.c.set_source_rgba(1, 1, 1, f * .8)
                        d.ligne([(C[i][0] + q * C[i][2], C[i][1]), (C[i + 1][0] + q * C[i + 1][2], C[i + 1][1])]).trait(1.2 + C[i][2] * .05)
            N.ajouter(img, d.alpha()[..., None] * col("F4FFFF"), .55, True)
        for tex, x, y, d0 in self.bl:
            e = rebond(sat((t - tr - .25 - d0) / .8), 1.2)
            if e > .01 and not 480 < x < 620:
                X, Y_, k = cam.point(x, y, 1.62)
                poser_libre(img, tex, X, Y_ + 40, k * e * .8, .045 * math.sin(t * 1.7 + x / 120), 1, teinte=te, ax=.5, ay=.97)
        tex, x, y, z, d0 = self.re[4]
        e = rebond(sat((t - tr - .5) / .9), 1.1)
        if e > .01:
            X, Y_, k = cam.point(x + 60, y + 60, z)
            poser_libre(img, tex, X, Y_, k * e, .012 * math.sin(t * 1.2), 1, teinte=te, ax=.5, ay=.985)
            self.fruits(img, 4, X, Y_, k * e, t, tr, te)
        self.pa.poser(img, cam, t, tr + .3, 1.0, depuis=600, vague=.0014, teinte=te)
        self.to.poser(img, cam, t, 1, te, 1, 0, rebond(sat((t - tr + .1) / 1.1), .8)) if t > tr - .1 else None


class PorteQuaranteEtUn(G.PorteMonde):
    """La porte 41 s'ouvre : la terre se fait couche par couche, les montagnes s'ancrent d'un coup sourd, l'eau, le blé et les palmiers prennent place."""
    debut = "coran41:debut-0.45"
    transition = ("etoile", .90, dict(cy=905))
    numero, quand_numero, quand_ouvre, duree_ouverture = 41, "coran41:41-0.05", "coran41:41>+0.10", 1.35
    lueur_porte = "FFD9A0"
    gerbe = False                                                                    # aucun point brillant avant les sept cieux

    def decor(self):
        v = self.v
        self.m = MondeFumee()
        self.tt, self.tm, self.tr = v("coran41:terre") - .35, v("coran41:montagnes") + .10, v("coran41:ressources")

    def monde(self, t):
        u = self.u(t)
        ch = sum(math.exp(-max(t - self.tm - .24 * i, 0) * 8) * (t > self.tm + .24 * i) * math.sin((t - self.tm) * 70 + i) for i in range(4))
        cam = Camera(x=-24 + 48 * u, y=20 - 40 * u + 7 * ch, z=.03 + .14 * u)
        img = self.m.fd.copy()
        self.m.fumee(img, t, .92)
        halo(img, 540, 1120, 620, "F0D8B0", .42)
        self.m.volutes(img, cam, t, .75, 0, -120)
        self.m.terre(img, cam, t, self.tt, self.tm, self.tr)
        rayons_dieu(img, 540, 900, .22, (1, .92, .78), .86, .9)
        eclat(img, .84, .38)
        self.m.po.poser(img, cam, t, .7)
        return img

    def textes(self, img, t):
        reference(img, t, self.to + .62 * self.duree_ouverture, "Sourate 41, versets 9 et 10", t1=self.t1 - .2, accent=TURQUOISE)
    def moments(self):
        return [self.t0 + .9, self.to + .9, self.tm + .5, self.tr + .7]

    def sons(self):
        return self.sons_porte() + [(self.tt, "terre", {})] + [(self.tm + .24 * i, "pierre", {}) for i in range(4)] + [(self.tr + .1, "pousse", {}), (self.tr, "lac", dict(d=2.0))]


class Fumee(Plan):
    """On lève les yeux : au-dessus de cette terre, le ciel n'est que fumée. Puis un appel traverse l'un et l'autre."""
    debut = "fumee:debut-0.40"
    transition = ("fondu", .80)
    etalon = "coran"
    voile_st = "0A1626"
    TERRE = -30.0

    def preparer(self):
        v = self.v
        self.tf, self.ta, self.tv = v("fumee:fumee"), v("appel:appelle"), v("appel:venez")
        self.m = MondeFumee()
        self.lb = K.Lambeaux(34, (("A8BCC6", "5A7284"), ("8CA4B2", "46607A"), ("C4D4DA", "7890A0")), 71, (40, 120), ("F0F8FA", .55, 3), -200, 1500, (1.3, 4.0))
        self.lb.im = K.volutes_papier()
        self.ru = K.Rubans(11, 60, 1300, 71, 1.5)

    def image(self, t):
        haut = doux((t - self.t0 + .2) / 1.5) * (1 - doux((t - self.ta + .7) / 1.6))       # la caméra monte dans la fumée, puis revient sur les deux
        v = t - self.t0
        cam = Camera(x=20 * math.sin(t * .4), z=.17 + .05 * self.u(t))
        img = self.m.fd.copy()
        p = max(t - self.tv, 0)
        on = pas(self.tv - .05, self.tv + .25, t) * math.exp(-max(p - .9, 0) * .8)
        self.m.fumee(img, t * 2.3, .96, 0, 420 * haut, .22 * on)
        self.m.volutes(img, Camera(x=cam.x, y=0, z=cam.z + .5 * haut), t * 1.8, .95, 0, 40 + 330 * haut, tuple(np.float32((1, 1, 1)) * (1 + .25 * on)))
        # des lambeaux de fumée tournent avec les volutes, et le vent s'y dessine (aucun point brillant : pas d'étoile avant les sept cieux)
        self.lb.poser(img, Camera(x=cam.x, y=-330 * haut, z=cam.z), v * 1.4, .95, (26, -12), .16 * v, (540, 760), 0, tuple(np.float32((1, 1, 1)) * (1 + .25 * on)))
        self.ru.poser(img, t, "D8E8EE", .62)
        self.m.terre(img, cam, t, self.TERRE, self.TERRE, self.TERRE, .55 * on, 760 * haut + 60)
        # l'appel : une onde de lumière venue du haut, hors champ, qui traverse le ciel puis la terre
        for q in range(3):
            w = (t - self.tv - .34 * q) / 1.7
            if 0 < w < 1:
                y = -160 + 2300 * w ** 1.15
                g = np.exp(-((np.arange(H) - y) / (36 + 80 * w)) ** 2) * (1 - w) ** .7 * (.85 - .22 * q)
                b = 1 - .30 * ((np.arange(W) - 540) / 540.0) ** 2
                img += (g[:, None] * b[None])[..., None].astype(np.float32) * np.float32((1.0, .90, .66)) * .62
        if on > 0:
            for i in range(5):
                a = math.pi / 2 + (i - 2) * .20
                D.faisceau(img, 540, -200, 540 + math.cos(a) * 2300, -200 + math.sin(a) * 2300, 20, 150, "FFF0CC", .34 * on, t, i)
        eclat(img, .82, .40)
        self.m.po.poser(img, cam, t, .8)
        return img

    def textes(self, img, t):
        reference(img, t, self.t0 + .8, "Sourate 41, verset 11", t1=self.ta - .1, accent=TURQUOISE)
    def moments(self):
        return [self.t0 + .6, self.tf + .3, self.ta + .3, self.tv + .6, self.t1 - .5]

    def sons(self):
        return [(self.t0, "fumee", {}), (self.t0, "vent", dict(d=self.t1 - self.t0)), (self.tv - .1, "accord", {}), (self.tv + .1, "souffle", {})]


class Reponse(Plan):
    """« Nous venons, obéissants » : la terre s'éclaire, la fumée s'enroule et descend ; ils vont l'un vers l'autre."""
    debut = "reponse:debut-0.45"
    transition = ("fondu", .70)
    etalon = "coran"
    voile_st = "0A1626"
    M = Fumee

    def preparer(self):
        self.tn = self.v("reponse:nous")
        self.m = MondeFumee()
        self.pt = B.Meteo("petales", 30, 23)
        self.lb = K.Lambeaux(46, (("A8BCC6", "5A7284"), ("8CA4B2", "46607A"), ("C4D4DA", "7890A0")), 73, (40, 110), ("F0F8FA", .55, 3), -260, 860, (1.3, 4.0))
        self.lb.im = K.volutes_papier((("E4E0D0", "A8A498"), ("C8D4D4", "8498A0"), ("F0E4C4", "B8A680")))
        self.lo = K.Lambeaux(40, (("F6D27A", "C8883A"), ("8CB072", "3E6A44"), ("E8A05A", "A8602E")), 74, (26, 64), ("FFF6D8", .7, 3), 1000, 1900, (1.3, 3.4))
        self.lo.im = K.Ornements("feuille", 27).im * 2                                      # de vraies feuilles, pas des éclats

    def image(self, t):
        u = self.u(t)
        s = doux((t - self.tn + .3) / 1.9)
        cam = Camera(x=20 * math.sin(t * .4), y=70 * s, z=.22 + .10 * u)
        img = self.m.fd.copy()
        self.m.fumee(img, t * 1.2, .96 - .25 * s, s, -120 * s, .30 + .35 * s)
        x, y = 540, 900
        halo(img, x, y, 620, "FFE0A0", .30 + .60 * s)
        self.m.volutes(img, cam, t, .95, s, 60 + 150 * s, tuple(np.float32((1.05, 1.02, .96)) * (1 + .25 * s)))
        for i in range(12):                                                             # la fumée et la terre se rejoignent
            a = TAU * i / 12 + .5 * t
            D.faisceau(img, x, y, x + math.cos(a) * 900, y + math.sin(a) * 420, 6, 60, ("FFE6B0", "9CE8F4")[i % 2], .36 * s, t, i)
        self.m.terre(img, cam, t, Fumee.TERRE, Fumee.TERRE, Fumee.TERRE, .25 + .45 * s, 60 + 40 * s)
        # la terre envoie ses feuilles et son or, le ciel ses lambeaux de fumée : ils tournent et se rejoignent au même endroit (aucun point brillant avant les sept cieux)
        c_ = Camera(x=cam.x, z=cam.z)
        self.lb.poser(img, c_, (t - self.t0) * 1.3, .30 + .65 * s, (22, 10), .9 * s, (x, y), -.62 * s, (1.08, 1.05, 1.0))
        self.lo.poser(img, c_, (t - self.t0) * 1.3, .95 * s, (-16, -14), -.9 * s, (x, y), -.62 * s)
        self.pt.poser(img, t, s)
        rayons_dieu(img, x, y - 30, .55 * s, (1, .90, .66), .80, .9)
        img = G.recadrer(img, mix(1.16, 1.52, doux(u * 1.05)), 560, 860, 540, 800)          # on s'approche de l'endroit où ils se rejoignent
        eclat(img, .80, .42)
        self.m.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.t0 + .9, self.tn + .7, self.t1 - .5]

    def sons(self):
        return [(self.t0, "fumee", {}), (self.tn - .1, "elevation", dict(d=2.2)), (self.tn + .5, "accord_doux", {})]


class SeptCieux(Plan):
    """La fumée se range en sept voûtes emboîtées ; chacune reçoit son motif ; la plus proche se couvre de lampes."""
    debut = "cieux:debut-0.40"
    transition = ("lumiere", .90, dict(cx=540, cy=1000, c=(1, .92, .72)))
    etalon = "coran"
    voile_st = "040A24"

    def preparer(self):
        v = self.v
        self.t7, self.tf, self.tl = v("cieux:7"), v("cieux:recoit"), v("cieux:sillumine")
        self.fd = fond([(0, "050A26"), (.45, "102A62"), (.62, "2A6A94"), (1, "081430")])
        S = self.S = .60                                                                  # textures dessinées à l'échelle .6
        C = (("CFFBF6", "58C4CC"), ("9CE4EE", "2E92B8"), ("74C4E4", "22689E"), ("5AA2DC", "1E4E8E"), ("4C84D0", "1C3E80"), ("4468BC", "1A306E"), ("3E52A4", "18255A"))
        DB = .55
        self.ar, self.mo, self.R, self.ay = [], [], [], []
        for i in range(7):
            r0, r1 = 262 + 150 * i, 262 + 150 * i + 140
            self.R.append((r0, r1))
            cy = (r1 + 30) * S                                                            # la voûte descend un peu sous l'horizon : ses pieds sont derrière les montagnes
            w, h = int((2 * r1 + 60) * S), int(cy + r1 * S * math.sin(DB) + 10)
            cx = w / 2
            self.ay.append(cy / h)
            d = Dessin(w, h)
            d.c.arc(cx, cy, r1 * S, math.pi - DB, TAU + DB)
            d.c.arc_negative(cx, cy, r0 * S, TAU + DB, math.pi - DB)
            d.c.close_path()
            d.plein()
            a = decoupe(d.alpha(), *C[i], y0=0, y1=h, bord=("FFF6DC", .85, 3), ombre=(0, 8, 14, .55), relief=.24, grain=.06)
            d = Dessin(w, h)
            for q, e in ((r0 + 12, 2.2), (r1 - 12, 2.2)):
                d.c.new_sub_path()
                d.c.arc(cx, cy, q * S, math.pi - DB, TAU + DB)
                d.trait(e)
            self.ar.append(O._sur(a, decoupe(d.alpha(), "FFE6A8", "E0A850", ombre=None, relief=.2, grain=0)))
            d = Dessin(w, h)
            rm, n = (r0 + r1) / 2 * S, 9 + 3 * i
            for k in range(n):
                an = math.pi + math.pi * (k + .5) / n
                x, y = cx + rm * math.cos(an), cy + rm * math.sin(an)
                q = 38 * S
                if i == 0:                                                              # perles : les lampes viendront ensuite
                    for z, g in ((0, .30), (-.22, .12), (.22, .12)):
                        d.rond(cx + rm * math.cos(an + z * math.pi / n * 2), cy + rm * math.sin(an + z * math.pi / n * 2), q * g).trait(2.4)
                elif i == 1:                                                            # vagues
                    d.courbe([(cx + (rm + q * .5 * math.sin(6 * z)) * math.cos(an + (z - .5) * math.pi / n * .92), cy + (rm + q * .5 * math.sin(6 * z)) * math.sin(an + (z - .5) * math.pi / n * .92)) for z in np.linspace(0, 1, 9)]).trait(4)
                elif i == 2:                                                            # anneaux entrelacés
                    d.rond(x, y, rm * math.pi / n * .72).trait(4)
                elif i == 3:
                    d.ligne([(x + q * .9 * math.cos(an + z), y + q * .9 * math.sin(an + z)) for z in (0, math.pi / 2, math.pi, -math.pi / 2)], True).trait(4)
                    d.rond(x, y, q * .26).plein()
                elif i == 4:
                    O.volute(d, x, y, q * .95, an, 1 if k % 2 else -1, 1.4, 4.2, feuilles=False)
                elif i == 5:                                                            # chevrons
                    e = math.pi / n / 2
                    for z in (-.34, .34):
                        d.ligne([(cx + (rm + q * (z + w_)) * math.cos(an + g), cy + (rm + q * (z + w_)) * math.sin(an + g)) for g, w_ in ((-e, .42), (0, -.42), (e, .42))]).trait(4)
                else:
                    for z in (-.5, 0, .5):
                        d.ligne([(cx + (rm - q) * math.cos(an + z * .05), cy + (rm - q) * math.sin(an + z * .05)), (cx + (rm + q) * math.cos(an + z * .05), cy + (rm + q) * math.sin(an + z * .05))]).trait(3.4)
            self.mo.append(decoupe(d.alpha(), "FFF4CC", "F0B858", ombre=(0, 2, 4, .4), relief=.22, grain=0))
        r = np.random.default_rng(6)
        self.la = [(math.pi + math.pi * (k + .5) / 26, 262 + 24 + 92 * ((k * 5) % 4) / 3 + r.uniform(-4, 4), r.uniform(0, 1)) for k in range(26)]
        d = Dessin(90, 90)
        O.etoile(d, 45, 45, 20, 8, .56).plein()
        self.lampe = decoupe(d.alpha(), "FFFDF0", "FFD88A", ombre=None, relief=0, grain=0)
        self.m = MondeFumee()
        self.po = Poussieres(170, 22, (.85, .96, 1), 2.4, 0, H, (4, -10))

    def image(self, t):
        u = self.u(t)
        cam = Camera(x=-14 + 28 * u, y=10 - 30 * u, z=.10 + .10 * u)
        img = self.fd.copy()
        fu = 1 - pas(self.t7 - .4, self.t7 + 1.3, t)
        if fu > 0:
            self.m.fumee(img, t * 1.2, .90 * fu, 1, 0, .4)
        BASE = 1360
        x, y, k0 = cam.point(540, BASE, 6)
        halo(img, x, y - 100, 620, "7CE0F0", .55)
        nuit = pas(self.tl - .35, self.tl + .35, t)                                        # le ciel le plus proche s'assombrit pour ses lampes
        for i in range(6, -1, -1):                                                         # sept voûtes, de la plus haute à la plus proche
            v = (t - self.t7 + .15 - .13 * i) / .85
            if v <= 0:
                continue
            e = max(rebond(sat(v), .9), .001)
            X, Y_, k = cam.point(540, BASE, 6 - .35 * i)
            s = k * e * (1 + .006 * math.sin(t * 1.1 + i)) / self.S
            h, w = self.ar[i].shape[:2]
            on = pas(self.tf - .30 + .13 * i, self.tf + .05 + .13 * i, t)
            g = mix(.62, 1.02, on)
            te = np.float32((g, g, g)) if i else mix(np.float32((g, g, g)), np.float32((.20, .34, .66)), nuit)
            poser_libre(img, self.ar[i], X, Y_, s, 0, min(v * 3, 1), teinte=tuple(te), ax=.5, ay=self.ay[i])
            if on > 0:
                tour = (.055 if i % 2 else -.055) * (t - self.tf)                          # les motifs tournent lentement, une voûte sur deux dans l'autre sens
                poser_libre(img, self.mo[i], X, Y_, s, tour, on * (1 if i else 1 - nuit), teinte=(1 + .5 * math.exp(-max(t - self.tf - .13 * i, 0) * 2),) * 3, ax=.5, ay=self.ay[i])
            t_i, r_i = self.tf - .30 + .13 * i, sum(self.R[i]) / 2 * k * e                       # une comète d'or porte à chaque ciel son ordre, d'un pied à l'autre
            sg = 1 if i % 2 else -1
            K.trainee(img, lambda q, X=X, Y_=Y_, r_i=r_i, t_i=t_i, sg=sg: (X + sg * r_i * math.cos(math.pi - math.pi * sat((q - t_i) / 1.5)), Y_ - r_i * math.sin(math.pi * sat((q - t_i) / 1.5))),
                      t, 110, .9, ("FFF4CC", "FFD88A", "FFFFFF"), 3.4, (0, 0), 30, 1.0, 120 + i, t_i, t_i + 1.5)
            u_ = (t - t_i) / 1.5
            if 0 < u_ < 1:
                K.lueurs(img, [(X + sg * r_i * math.cos(math.pi - math.pi * u_), Y_ - r_i * math.sin(math.pi * u_), 70, "FFE6A8", 1.0)])
        X, Y_, k = cam.point(540, BASE, 6)
        for a, r, p in self.la:                                                            # les lampes du ciel le plus proche
            on = pas(self.tl - .15 + .5 * p, self.tl + .10 + .5 * p, t)
            if on > 0:
                xx, yy = X + r * k * math.cos(a), Y_ + r * k * math.sin(a)
                f = .85 + .15 * math.sin(t * 5 + 9 * p)
                halo(img, xx, yy, 40, "FFC860", .62 * on * f)
                poser_libre(img, self.lampe, xx, yy, 1.05 * rebond(on), .4 * t + 6 * p, on)
        lu = pas(self.tl, self.tl + .8, t)
        def sous_lampe(q):                                                                # les lampes laissent tomber des grains de lumière
            a, r, p = self.la[int(K._h(round(q * 1000), 6.6) * 26) % 26]
            return X + r * k * math.cos(a), Y_ + r * k * math.sin(a)
        K.trainee(img, sous_lampe, t, 90, 1.7, ("FFE6A8", "FFFFFF", "FFC860"), 2.8, (0, 70), 30, .95, 131, self.tl + .3)
        halo(img, X, Y_ - 90, 300, "FFD890", .20 * lu)
        self.m.terre(img, Camera(x=cam.x, z=.05 + .06 * u), t, -30, -30, -30, .10 + .35 * lu, 100 + 360 * doux((t - self.t0 + .5) / 1.6))
        rayons_dieu(img, X, Y_ - 160, .26 + .10 * lu, (.90, .96, .96), .84, .9)
        eclat(img, .78, .45)
        self.po.poser(img, cam, t, .8 * lu)                                                 # aucun point brillant dans le ciel avant les lampes
        return img

    def textes(self, img, t):
        reference(img, t, self.t7 + .2, "Sourate 41, verset 12", t1=self.t1 - .1, accent=TURQUOISE)

    def moments(self):
        return [self.t7 + .5, self.tf + .5, self.tl + .7, self.t1 - .5]

    def sons(self):
        return [(self.t7 - .1, "arcs", dict(n=7, pas=.13)), (self.tf - .2, "medaillon", dict(k=2)), (self.tl, "lampes", dict(n=8, pas=.07)), (self.t0, "nuit", dict(d=self.t1 - self.t0 + 1))]


# ================================================================ DEUXIÈME ÉNIGME
class Lampes:
    """Huit lampes de verre suspendues, en trois groupes (2, 4 et 2 jours de la sourate 41) ; à la réponse, les deux premières rejoignent les quatre."""

    def __init__(self):
        w, h = 200, 300
        x = w / 2

        def verre(d):
            d.courbe([(x - 34, 92), (x - 62, 130), (x - 70, 176), (x - 46, 226), (x, 248), (x + 46, 226), (x + 70, 176), (x + 62, 130), (x + 34, 92)], True).plein()

        def col_(d):
            d.courbe([(x - 48, 52), (x - 34, 92), (x + 34, 92), (x + 48, 52)], True, .2).plein()

        def ors(d):
            d.c.rectangle(x - 50, 46, 100, 10)
            d.c.rectangle(x - 36, 88, 72, 8)
            d.plein()
            d.courbe([(x - 18, 246), (x, 262), (x + 18, 246)], True).plein()
            d.rond(x, 270, 8).plein()
            for s in (-1, 1):
                d.ligne([(x + s * 44, 48), (x, 4)]).trait(3)
            for k in range(7):
                a = (k - 3) / 3.6
                O.etoile(d, x + 58 * math.sin(a), 168 + 14 * (1 - math.cos(a)), 9, 8, .55).plein()
        q = lambda fn, a, b, **o: self._d(w, h, fn, a, b, **o)
        v = O._sur(q(verre, "7FD6E4", "2A7CA6", bord=("F0FFFF", .8, 3), ombre=(0, 6, 12, .45), relief=.25), q(col_, "A8E8F0", "4A9CBC", bord=("F0FFFF", .8, 3), ombre=None, relief=.2))
        self.v = O._sur(v, q(ors, "FFE6A8", "C98A34", ombre=(0, 2, 4, .4), relief=.25, grain=0))
        g = v.astype(np.float32)
        g[..., 3] *= .72
        g[..., :3] *= .72
        self.eteinte = self.v

    @staticmethod
    def _d(w, h, fn, a, b, **o):
        d = Dessin(w, h)
        fn(d)
        return decoupe(d.alpha(), a, b, y0=0, y1=h, **o)

    @staticmethod
    def chaines_et_reflets(img, L, t, y0=1404, y1=1840):
        """Toutes les chaînes, puis tous les reflets sur l'eau, en deux passes : L = [(x, y, opacité de la chaîne, force du reflet, graine), …]."""
        d = Dessin(W // 2, H // 2)
        d.c.set_dash([2, 4])
        for x, y, op, f, g in L:
            if op > .01:
                d.c.set_source_rgba(1, 1, 1, op)
                d.ligne([(x / 2, 0), (x / 2, y / 2)]).trait(1.3)
        N.ajouter(img, d.alpha()[..., None] * col("FFE0A0"), .55, True)
        d = Dessin(W // 2, H // 2)
        n = 34
        for x, y, op, f, g in L:
            if f <= .01:
                continue
            r = np.random.default_rng(g)
            u = np.linspace(.02, 1, n) ** 1.5
            b = .5 + .5 * np.sin(t * (1.6 + r.uniform(0, 1.4, n)) + r.uniform(0, 9, n))
            Yy, X = y0 + 6 + u * (y1 - y0), x + r.uniform(-1, 1, n) * 20 * (.2 + 1.1 * u) + 6 * np.sin(t * 1.3 + u * 20)
            Lr = 20 * (.35 + 1.6 * u) * (.35 + .65 * b)
            for k in range(n):
                d.c.set_source_rgba(1, 1, 1, float(f * (.25 + .75 * b[k]) * (1 - .55 * u[k])))
                d.rond(X[k] / 2, Yy[k] / 2, max(Lr[k] / 2, 1), max((2 + 7 * u[k]) / 2, .8)).plein()
        N.ajouter(img, d.alpha()[..., None] * col("FFD080"), 1.0, True)

    def poser(self, img, x, y, t, on, ech=1.0, op=1.0, k=0):
        r = .035 * math.sin(t * 1.3 + 1.7 * k)
        f = 1 + .06 * math.sin(t * 7 + 3 * k)
        fx, fy = x - 170 * ech * math.sin(r), y + 170 * ech
        if on > 0:
            halo(img, fx, fy, 170 * ech, "FFC860", .62 * on * f * op)
        g = mix(np.float32((.44, .56, .82)), np.float32((1.10, 1.02, .90)), on)
        poser_libre(img, self.v, x, y, ech, r, op, teinte=tuple(g), ax=.5, ay=4 / 300)
        if on > 0:
            halo(img, fx, fy, 56 * ech, "FFF4D0", 1.0 * on * f * op)


class Enigme2(Plan):
    """Des lampes s'allument dans la nuit : 2, puis 4, puis 2. « 6, et non 8 ? » : deux lampes baissent, six restent vives ; puis les huit."""
    debut = "enigme2:debut-0.45"
    transition = ("etoile", .90, dict(cy=760))
    etalon = "coran"
    voile_st = "040A24"
    X = (128, 236, 392, 500, 608, 716, 872, 980)                                         # abscisses des huit lampes
    G_ = ((0, 1), (2, 3, 4, 5), (6, 7))

    def preparer(self):
        v = self.v
        self.tk = [v("enigme2:2") - .05, v("enigme2:4") - .05, v("enigme2:2#2") - .05]
        self.tq, self.t6, self.t8 = v("enigme2:pourquoi"), v("enigme2:6"), v("enigme2:8")
        self.fond_()

    def fond_(self):
        self.la = Lampes()
        self.fd = fond([(0, "040820"), (.45, "0E2860"), (.66, "1C5C8C"), (1, "06102E")])
        d = Dessin(W, H)
        O.tracer_segments(d, O.etoiles8(206, 6, 10), 1, 4.0, 540, 800)
        self.res = decoupe(d.alpha(), "2E6AA8", "123A70", ombre=(0, 6, 12, .5), relief=.3, grain=0)
        self.rq = cv2.resize(d.alpha(), (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 1.6
        self.ne = K.Nenuphars(11, 17, ("3E90A0", "123E5C"), ("F0FCFF", "8AB8F0"), (1.35, 4.4), bord=("BFF6F4", .7, 3))
        self.fi = K.Filantes(51, 1.3, 60, 520)
        self.et = Etoiles(500, 61, -100, H)
        self.ciel = degrade([(0, "7CCBE4"), (.3, "2E84B4"), (.7, "144A82"), (1, "061A40")], 40)
        self.po = Poussieres(170, 18, (1, .92, .74), 2.4, 0, H, (4, -10))
        d = Dessin(620, 300)
        d.c.rectangle(0, 0, 620, 300)
        d.plein()

    def decor(self, img, t):
        cam = Camera(x=16 * math.sin(t * .3), z=.04 * self.u(t))
        self.et.poser(img, cam, t, .6)
        self.fi.poser(img, t, .7)
        poser_libre(img, self.res, 540, 800, 1.10 + .010 * (t - self.t0), .012 * (t - self.t0), .55)
        K.onde_reseau(img, self.rq, t - self.t0, 540, 800, 380, 3.4, 130, "7CD4F4", .85)
        N.eau(img, 1400, self.ciel, t * 1.4, 540, reflet=.95, agitation=.55, lumiere=(1, .88, .62), fond=(.02, .07, .18), echelle=1.1, largeur=380)
        for k in range(7):                                                                # des gouttes tombent des lampes dans l'eau
            K.ronds_eau(img, (182, 554, 926, 300, 760, 90, 640)[k], (1520, 1590, 1500, 1690, 1640, 1600, 1770)[k], t, self.t0 + .4 + 1.05 * k, (220, 280, 200, 240, 260, 180, 300)[k], .17, "FFE6B8", .8, 4, 2.4, 1404)
        self.ne.poser(img, cam, t, 1400, 640, pas(self.t0 + .8, self.t0 + 4.5, t))        # les fleurs d'eau s'ouvrent à la lumière des lampes
        return cam

    def image(self, t):
        img = self.fd.copy()
        cam = self.decor(img, t)
        halo(img, 540, 900, 560, "2E9CC4", .40)
        L = []
        for g, tk in zip(self.G_, self.tk):
            for j, i in enumerate(g):
                on = pas(tk + .09 * j, tk + .09 * j + .28, t)
                if i > 5:                                                               # « 6 » : les deux dernières baissent ; « 8 » : elles se rallument
                    on *= 1 - .82 * pas(self.t6 - .25, self.t6 + .10, t) * (1 - pas(self.t8 - .10 + .10 * (i - 6), self.t8 + .20 + .10 * (i - 6), t))
                des = doux((t - self.t0 - .05 * i + .2) / 1.1)                            # elles descendent d'abord, éteintes
                L.append((self.X[i] + self.balance(i, t), mix(-330, (672, 632, 672)[self.G_.index(g)] + 16 * (j % 2), des), on, i))
        A = self.compte(8, t, self.tk[2] + .5, self.t6 - .2) + self.compte(6, t, self.t6 - .2, self.t8 + .3) + self.compte(8, t, self.t8 + .5, self.t1 + 2)
        self.la.chaines_et_reflets(img, [(x, y - 24 * A[i], 1, .30 * on, i) for x, y, on, i in L], t)
        for x, y, on, i in L:
            self.lampe(img, x, y, t, on, i, A[i])
        for g, tk in zip(self.G_, self.tk):                                               # chaque groupe qui s'allume jette une gerbe
            for i in g:
                K.trainee(img, lambda q, i=i: (self.X[i], 790), t, 150, 1.2, ("FFE6A8", "FFFFFF", "FFC060"), 2.8, (0, 60), 130, .95, 140 + i, tk + .09 * (i - g[0]), tk + .09 * (i - g[0]) + .22)
        self.comptes(img, t)
        eclat(img, .78, .42)
        self.po.poser(img, cam, t, .8)
        return img

    @staticmethod
    def balance(i, t):
        """Les lampes se balancent à peine, chacune à son rythme."""
        return 6 * math.sin(t * (1.15 + .06 * i) + 1.7 * i)

    @staticmethod
    def compte(n, t, t0, t1):
        """Une vague passe de lampe en lampe, de la première à la n-ième : l'œil les compte. Part de chacune des huit lampes, 0 à 1."""
        i = np.arange(8)
        if not t0 < t < t1:
            return np.zeros(8)
        c = ((t - t0) / 2.6 % 1) * (n + 3.6) - 1.6
        return np.exp(-((c - i) / .70) ** 2) * (i < n) * (1 - pas(t1 - .25, t1, t))

    def lampe(self, img, x, y, t, on, i, a=0.0, ech=.76, op=1.0):
        """Une lampe allumée sans noyer ses voisines : clarté douce, cœur net. a : la vague qui compte passe par elle, elle se soulève et brille un peu plus."""
        r, f, e = .035 * math.sin(t * 1.3 + 1.7 * i), 1 + .06 * math.sin(t * 7 + 3 * i), ech * (1 + .09 * a)
        y = y - 24 * a
        fx, fy = x - 170 * e * math.sin(r), y + 170 * e
        if on > 0:
            halo(img, fx, fy, (165 + 30 * a) * e, "FFC860", (.34 + .16 * a) * on * f * op)
        g = mix(np.float32((.44, .56, .82)), np.float32((1.06, 1.0, .88)) * (1 + .12 * a), on)
        poser_libre(img, self.la.v, x, y, e, r, op, teinte=tuple(g), ax=.5, ay=4 / 300)
        if on > 0:
            halo(img, fx, fy, 60 * e, "FFF0C4", (.68 + .22 * a) * on * f * op)

    def comptes(self, img, t):
        """Le nombre de lampes de chaque groupe."""
        for g, tk, n in zip(self.G_, self.tk, "242"):
            a = pas(tk - .02, tk + .22, t)
            if a > .01:
                x = (self.X[g[0]] + self.X[g[-1]]) / 2
                e = 1 + .5 * (1 - sortie((t - tk) / .4))
                Y.ecrire(img, n, x, 1000, "titre", 112, OR_CLAIR, a, 0, .8, 0, ech=e)

    def moments(self):
        return [self.t0 + 1.0, self.tk[0] + .5, self.tk[1] + .7, self.tk[2] + .6, self.t8 + .3]

    def sons(self):
        return [(self.t0, "nuit", dict(d=self.t1 - self.t0 + .5)), (self.t0 + .05, "cloche", {})] + [(tk, "lampes", dict(n=len(g), pas=.09)) for g, tk in zip(self.G_, self.tk)] + [(self.t6, "medaillon", dict(k=2)), (self.t8, "medaillon", dict(k=5))]


class EtudeDamas(Plan):
    """Une salle d'étude, la nuit, à Damas : une lampe de verre, une fenêtre à treillis étoilé, un calame qui avance sur la page. Pendant exact de la table de
    Basile : même taille, même lumière, aucun personnage."""
    debut = "calcul:debut-0.45"
    transition = ("fondu", .80)
    etalon = "coran"
    voile_st = "060C22"
    COINS = ((338, 1366), (752, 1366), (872, 1800), (208, 1800))                           # la feuille, posée à plat sur la table

    def preparer(self):
        self.nuit = fond([(0, "081236"), (.36, "17356E"), (.52, "3C7CA6"), (1, "10224A")])
        self.et = Etoiles(320, 19, 100, 1000)
        self.vi = B.ville(1200, 330, 12, "3C6494", "14294E", "FFD890", .55)
        d = Dessin(200, 620)                                                            # un minaret, au loin
        d.c.rectangle(74, 150, 52, 470)
        d.c.rectangle(62, 236, 76, 14)
        d.c.rectangle(84, 96, 32, 60)
        d.plein()
        d.courbe([(80, 98), (84, 66), (100, 40), (116, 66), (120, 98)], True, .4).plein()
        d.ligne([(100, 44), (100, 14)]).trait(4)
        self.mi = decoupe(d.alpha(), "4A76A8", "14294E", bord=("CFEAFF", .5, 2.5), ombre=None, relief=.2)
        self.mur = G.mur_etude("40629E", "14244E", larg=520, haut=760, brise=True)
        d = Dessin(1500, 640)
        d.c.rectangle(0, 60, 1500, 580)
        d.plein()
        self.table = decoupe(d.alpha(), "7A4E34", "28160E", bord=("FFD9A0", .7, 5), ombre=(0, -10, 20, .5), relief=.2, y0=60, y1=640)
        self.livres = []
        for L, h, c0, c1 in ((400, 84, "1C6A86", "0A2C48"), (360, 70, "B8863E", "6A4418"), (330, 62, "2A4A9A", "101E50")):
            d = Dessin(L + 60, h + 60)
            d.c.rectangle(30, 30, L, h)
            d.plein()
            a = decoupe(d.alpha(), c0, c1, bord=("D8F4FF", .6, 3), ombre=(0, 6, 10, .5), relief=.3)
            d = Dessin(L + 60, h + 60)
            d.c.rectangle(56, 30 + h * .20, L - 26, h * .60)
            d.plein()
            self.livres.append((O._sur(a, decoupe(d.alpha(), "F4E4BE", "C8AC78", ombre=None, relief=.2)), h))
        self.fe, self.enc = feuillet(graine=21, c0="F4DFB2", c1="D2AC74", separe=True)
        self.cal, self.ecr = P.calame(), P.encrier(100)
        self.la = Lampes()
        self.po = Poussieres(160, 23, (1, .88, .62), 2.3, 100, 1700, (4, -8), (.4, 2.2))
        self.te = K.Tenture(250, 1010, "3A6AAE", "14265C", ("FFE6A8", .7, 4), motif=lambda d, x, y: O.etoile(d, x, y, 17, 8, .56).plein())      # même étoffe que chez Basile, étoilée
        self.fi = K.Filantes(57, 1.2, 260, 700)
        r = np.random.default_rng(8)
        self.fen = [(x, y, r.uniform(0, TAU), r.uniform(.5, 1)) for x, y in zip(r.uniform(270, 820, 24), r.uniform(985, 1042, 24))]

    def pointe(self, t):
        """Où est la pointe du calame à l'instant t."""
        u = self.u(t)
        cam = Camera(x=mix(26, -6, u), y=mix(300, 20, doux(u)), z=.04 * u, zoom=mix(1.46, 1.04, doux(u * 1.02)))
        h, w = self.fe.shape[:2]
        M = cv2.getPerspectiveTransform(np.float32([(80, 80), (w - 80, 80), (w - 80, h - 80), (80, h - 80)]), np.float32([cam.point(x, y_, 1.45)[:2] for x, y_ in self.COINS]))
        n = (t - self.t0 + .5) / 1.55 + .55
        p = M @ np.array([mix(w - 138, 150, sat((n - int(n)) / .86)), 168 + 47 * int(n), 1.0])
        return p[0] / p[2], p[1] / p[2]

    def image(self, t):
        u = self.u(t)
        z = mix(1.46, 1.04, doux(u * 1.02))
        cam = Camera(x=mix(26, -6, u), y=mix(300, 20, doux(u)), z=.04 * u, zoom=z)
        img = self.nuit.copy()
        self.et.poser(img, cam, t, .9)
        X, Y_, k = cam.point(700, 1000, 9)
        poser_libre(img, self.mi, X, Y_, .62 * k, ax=.5, ay=.985)
        X, Y_, k = cam.point(540, 1030, 8)
        self.vi.poser(img, X, Y_, .60 * k)
        self.fi.poser(img, t, .95)
        for i, (x, y, p, s) in enumerate(self.fen):
            q = pas(self.t0 - .5 + .10 * i, self.t0 - .1 + .10 * i, t)
            X, Y_, k = cam.point(x, y, 8)
            N.semer(img, np.float32([[X, Y_, 3.4 * s, *col("FFD88A"), q * (.75 + .25 * math.sin(5 * t + p))], [X, Y_, 13 * s, *col("FFB85A"), .35 * q]]), 0)
        X, Y_, k = cam.point(540, 990, 3.0)
        poser_libre(img, self.mur, X, Y_, k * .98, 0, ax=.5, ay=1130 / 2300)
        X, Y_, k = cam.point(66, 330, 2.7)
        self.te.poser(img, X, Y_, t, .88 * k, 1, .9)
        X, Y_, k = cam.point(1014, 330, 2.7)
        self.te.poser(img, X, Y_, t + 1.3, .88 * k, -1, .9)
        X, Y_, k = cam.point(540, 1290, 1.8)
        poser_libre(img, self.table, X, Y_, k, 0, ax=.5, ay=60 / 640)
        y = 1332
        for a, h in self.livres:
            X, Y_, k = cam.point(812, y, 1.6)
            poser_libre(img, a, X, Y_, k * .92, 0)
            y -= h * .90
        # la feuille en perspective ; les lignes s'écrivent de droite à gauche
        h, w = self.fe.shape[:2]
        q = np.float32([cam.point(x, y_, 1.45)[:2] for x, y_ in self.COINS])
        M = cv2.getPerspectiveTransform(np.float32([(80, 80), (w - 80, 80), (w - 80, h - 80), (80, h - 80)]), q)
        n = (t - self.t0 + .5) / 1.55 + .55                                                # une ligne en une seconde et demie
        l, r = int(n), n - int(n)
        yl = 168 + 47 * l
        xl = mix(w - 138, 150, sat(r / .86))
        gy, gx = np.arange(h, dtype=np.float32)[:, None], np.arange(w, dtype=np.float32)[None]
        m = np.where(gy < yl - 24, 1.0, np.where(gy < yl + 23, np.clip((gx - xl) / 3 + .5, 0, 1), 0)).astype(np.float32)
        tx = O._sur(self.fe, (self.enc * m[..., None]).astype(np.uint8))
        a = cv2.warpPerspective(tx, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
        img *= 1 - a[..., 3:4]
        img += a[..., :3]
        v = G.vacille(t)
        lx, ly, lk = cam.point(540, 640, 2.4)
        g = .05 * math.sin(t * 1.15)
        G.eclairer(img, [(lx, ly + 60, 620 * z, "FFD79A", 1.02 * v), (lx, ly + 700 * z, 560 * z, "FFD9A0", .62 * v), (540, 1500, 700, "FF9A50", .16 * v), (500, 700, 700, "7AB0F0", .34)], (.13, .16, .28))
        X, Y_, k = cam.point(214, 1452, 1.4)                                                 # l'encrier, vu de trois quarts
        s = .62 * k
        ho = self.ecr.shape[0] / 2
        N.poser(img, self.ecr, [[s, 0, X - s * ho], [0, s * .52, Y_ - s * .52 * ho]], 1.0, (.92, .86, .80))
        p = M @ np.array([xl, yl, 1.0])                                                     # la pointe du calame suit la ligne ; entre deux lignes elle revient à droite
        rx, ry = p[:2] / p[2]
        b = sat((r - .86) / .14)
        p2 = M @ np.array([w - 138, yl + 47, 1.0])
        rx, ry = mix(rx, p2[0] / p2[2], doux(b)), mix(ry, p2[1] / p2[2], doux(b)) - 46 * math.sin(math.pi * b)
        poser_libre(img, self.cal, rx, ry + 2 * math.sin(t * 17) * (b == 0), .74 * z, .42 + .03 * math.sin(t * 6), 1, teinte=(1.0, .94, .84), ax=.5, ay=.992)
        K.trainee(img, self.pointe, t, 44, 1.3, ("FFE6A8", "FFC860", "FFFFFF"), 2.6, (0, -70), 60, .90, 161, self.t0 - .5)          # l'encre fraîche luit derrière la pointe
        # la lampe de verre
        d = Dessin(W // 2, H // 2)
        d.c.set_dash([3, 5])
        d.ligne([(lx / 2, -10), (lx / 2, (ly - 150 * lk) / 2)]).trait(2.0)
        N.ajouter(img, d.alpha()[..., None] * col("FFE0A0"), .7, True)
        self.la.poser(img, lx, ly - 170 * lk, t, 1, 1.12 * lk, 1, 1)
        halo(img, lx, ly + 20, 420 * z, "FFC870", .34 * v)
        eclat(img, .76, .45)
        self.po.poser(img, cam, t, .85)
        return img

    def textes(self, img, t):
        reference(img, t, self.v("calcul:ibn") - .15, "Ibn Kathir, Damas, XIVe siècle", "Commentaire du Coran", self.t1 - .05, 4.6, y=1084, accent=TURQUOISE)

    def moments(self):
        return [self.t0 + .8, self.t0 + 2.0, self.t1 - .5]

    def sons(self):
        return [(self.t0, "nuit", dict(d=self.t1 - self.t0 + .5)), (self.t0 + .1, "parchemin", {}), (self.t0 + .3, "calame", dict(d=self.t1 - self.t0 - .4)), (self.t0, "feu", dict(d=self.t1 - self.t0))]


class Calcul(Enigme2):
    """La réponse d'Ibn Kathir, en gestes : les deux premières lampes glissent dans le groupe de quatre. Il en reste six."""
    debut = "calcul:repond-0.30"
    transition = ("fondu", .80)

    def preparer(self):
        v = self.v
        self.tc, self.tp, self.t6 = v("calcul:comprennent"), v("calcul:premiers"), v("calcul:6")
        self.fond_()
        d = Dessin(560, 420)                                                            # cadre fin autour du groupe de quatre
        d.c.new_sub_path()
        for (cx, cy, a0) in ((520, 40, -math.pi / 2), (520, 380, 0), (40, 380, math.pi / 2), (40, 40, math.pi)):
            d.c.arc(cx, cy, 30, a0, a0 + math.pi / 2)
        d.c.close_path()
        d.trait(5)
        self.cadre = decoupe(d.alpha(), "FFE6A8", "D89A40", ombre=(0, 4, 8, .5), relief=.3, grain=0)

    def image(self, t):
        img = self.fd.copy()
        cam = self.decor(img, t)
        halo(img, 540, 820, 560, "2E9CC4", .40)
        m = doux((t - self.tc + .15) / max(self.tp - self.tc + .35, .8))                    # les deux premières rejoignent les deux premières du groupe de quatre
        r = doux((t - self.tp - .35) / 1.0)                                               # puis les six s'espacent régulièrement
        X6 = [140 + 160 * k for k in range(6)]
        cad = pas(self.tc - .9, self.tc - .4, t) * (1 - r)
        if cad > .01:
            poser_libre(img, self.cadre, 554, 756, .86, 0, cad)
        L = [(mix(self.X[i], X6[i - 2], r) + self.balance(i, t), mix((632 if i < 6 else 672) + 16 * (i % 2), 672, r), i) for i in (2, 3, 4, 5, 6, 7)]
        A = np.roll(self.compte(6, t, self.tp + 1.5, self.t1 + 2), 2)                      # les six qui restent portent les numéros 2 à 7
        A[2:4] = np.maximum(A[2:4], math.exp(-max(t - self.tp, 0) * 2.4) * pas(self.tp - .12, self.tp + .05, t))      # les deux qui accueillent se soulèvent
        self.la.chaines_et_reflets(img, [(x, y - 24 * A[i], 1, .30, i) for x, y, i in L] + [(self.X[i], 672 + 16 * (i % 2), 1 - pas(0, .12, m), 0, i) for i in (0, 1)], t)
        for x, y, i in L:
            self.lampe(img, x, y, t, 1, i, A[i], .76 + .10 * r)
        for i in (0, 1):                                                                # les deux premières : elles se posent dans les lampes qui les comptent déjà
            a = 1 - pas(.86, 1.0, m)
            if a > 0:
                x = mix(self.X[i], self.X[i + 2], m) + self.balance(i, t)
                y = mix(672 + 16 * (i % 2), 632 + 16 * (i % 2), m) + 70 * math.sin(math.pi * m)
                self.lampe(img, x, y, t, 1, i, 0, .76, a)
        for i in (0, 1):                                                                 # les deux premières laissent un sillage en rejoignant les autres
            f_ = lambda q, i=i: (lambda m_: (mix(self.X[i], self.X[i + 2], m_), mix(672 + 16 * (i % 2), 632 + 16 * (i % 2), m_) + 70 * math.sin(math.pi * m_) + 126))(doux((q - self.tc + .15) / max(self.tp - self.tc + .35, .8)))
            K.trainee(img, f_, t, 80, 1.1, ("FFE6A8", "FFFFFF", "FFC060"), 3.0, (0, 50), 60, .95, 150 + i, self.tc - .1, self.tp + .25)
        # chiffres
        b = 1 - r
        if b > .01:
            for x, n, op in ((182, "2", 1 - pas(.05, .6, m)), (554, "4", 1), (926, "2", 1)):
                Y.ecrire(img, n, x, 1000, "titre", 112, OR_CLAIR, op * b, 0, .8, 0)
        if r > .01:
            for k, x in enumerate(X6):
                a = pas(.25 + .10 * k, .55 + .08 * k, r)
                Y.ecrire(img, str(k + 1), x, 1020, "titre", 84, OR_CLAIR, a, 0, .8, 0)
        eclat(img, .78, .42)
        self.po.poser(img, cam, t, .8)
        return img

    def moments(self):
        return [self.t0 + .9, self.tc + .6, self.tp + .2, self.t6 + .4]

    def sons(self):
        return [(self.t0, "nuit", dict(d=self.t1 - self.t0 + .5)), (self.tc, "elevation", dict(d=1.3)), (self.tp, "medaillon", dict(k=3)), (self.t6 - .05, "accord", {})]


# ================================================================ SOURATE 21
class PorteVingtEtUn(G.PorteMonde):
    """La porte 21 s'ouvre sur une masse compacte ; elle se fend : le ciel monte, la terre descend. Puis vient l'eau, et de l'eau la vie."""
    debut = "coran21:debut-0.45"
    transition = ("etoile", .90, dict(cy=905))
    numero, quand_numero, quand_ouvre, duree_ouverture = 21, "coran21:21-0.05", "coran21:21>+0.10", 1.35
    gerbe = False                                                                    # cieux et terre ne font encore qu'un : aucun point qui ressemble à une étoile

    def decor(self):
        v = self.v
        self.tm, self.ts, self.te, self.tv = v("coran21:masse"), v("coran21:separe"), v("coran21:leau"), v("coran21:chose")
        self.fd = fond([(0, "050A22"), (.5, "123058"), (1, "060A1C")])
        self.clair = fond([(0, "2A86C8"), (.32, "8AD4EC"), (.52, "FFF4DA"), (.60, "E8F4E8"), (1, "2E7A9A")])
        self.po_m = Poussieres(170, 71, (.70, .82, 1), 2.4, 0, H, (4, -8))              # de la poussière, pas d'étoiles : cieux et terre ne font encore qu'un
        # la masse : un bloc irrégulier, feuilles bleues (le ciel) et ocre (la terre) prises ensemble, comme les bandes d'une agate
        R = 400
        n = 2 * R + 200
        N.graine(33)
        a = N.bruit(n, n, 1, 2, .0030, .0040, .5, 4, .50, 0, 1.5)
        b = N.bruit(n, n, 5, 3, .013, .013, .9, 5, .55, 1, .8)
        c = N.bruit(n, n, 8, 1, .0042, .0042, .2, 4, .5)
        N.graine(7)
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        d = np.hypot((x - n / 2) * 1.04, (y - n / 2) * .96) / R + .24 * c + .03 * b
        m = np.clip((1 - d) * R / 1.8 + .5, 0, 1).astype(np.float32)
        t = decoupe(m, "FFFFFF", "B8B8C8", y0=0, y1=n, bord=("FFF0CC", .7, 5), ombre=(0, 16, 36, .6), relief=.45, grain=.10)
        g = (a - a.min()) / (a.max() - a.min()) * 15
        q = np.floor(g)
        f = g - q
        P = np.stack([col(z) for z in ("2E6E9E", "C88A50", "5AAAD0", "8A5A3A", "9AD4E8", "E8B878", "3A86B4", "A86E42")])
        c_ = P[(q.astype(int)) % 8]
        lum = (.74 + .30 * f - .50 * np.exp(-f / .13) + .55 * np.exp(-((1 - f) / .06) ** 2))[..., None]
        vol = (1.18 - .72 * np.clip(((x - n * .38) ** 2 + (y - n * .32) ** 2) / (R * 1.35) ** 2, 0, 1))[..., None]
        z = t.astype(np.float32)
        z[..., :3] = np.minimum(z[..., :3] * c_ * lum * vol * 1.12, z[..., 3:4])
        self.masse = np.clip(z, 0, 255).astype(np.uint8)
        fente = n / 2 + 26 * np.sin(np.arange(n) / 47.0) + 16 * np.sin(np.arange(n) / 19.0 + 1)
        haut = np.clip(fente[None] - y + .5, 0, 1)[..., None]
        self.haut, self.bas = (self.masse * haut).astype(np.uint8), (self.masse * (1 - haut)).astype(np.uint8)
        P = lambda *q: (lambda d, y: [V.palmier(d, x, y[x], h, g) if k == "palmier" else V.fougere(d, x, y[x] + 10, h, .05, g) if k == "fougere" else V.arbre(d, x, y[x], h, g, k) for x, h, g, k in q])
        self.mo = [bande(1900, 60, 700, 1010, 7, 120, 91, 2.6, "montagne", "7EB0B4", "3E6E7E", x=560, bord=("F4FFFA", .7, 3))]
        self.nue = bande(1900, 70, 900, 1500, 1.7, 60, 95, 1.7, "colline", "A88A68", "4A3A38", x=560, bord=("FFF0CC", .7, 4))
        self.verte = bande(1900, 70, 900, 1500, 1.7, 60, 95, 1.7, "colline", "5E9A70", "1E4A48", None, (1200, (14, 56), 9), x=560, bord=("F4FFD8", .6, 3))
        self.pl = []
        for i, (g, h, x) in enumerate((("palmier", 520, 130), ("fougere", 240, 330), ("palmier", 400, 960), ("fougere", 280, 780), ("olivier", 330, 1040), ("fougere", 200, 560))):
            w = int(h * 1.5)
            d = Dessin(w, int(h * 1.15))
            P((w // 2, h, 5 + i, g))(d, np.full(w, h * 1.15 - 8))
            self.pl.append((decoupe(d.alpha(), "8AC48A", "2A6250", bord=("FAFFE0", .6, 3), ombre=(0, 7, 12, .4)), x, .14 * i))
        self.oi = G.OiseauHaut(70, n=14, vitesse=1.5)
        self.pluie = B.Meteo("pluie", 170, 3)
        r = np.random.default_rng(44)
        self.lc = K.Lambeaux(18, (("7CC4E4", "2E6E9E"), ("B4E4F2", "3A86B4")), 61, (46, 120), ("F0FCFF", .75, 3), 500, 900, (1.2, 2.4))
        self.lt = K.Lambeaux(18, (("D89A5E", "8A5A3A"), ("F0C48A", "A86E42")), 62, (46, 120), ("FFF0CC", .75, 3), 900, 1300, (1.2, 2.4))
        for L, a0 in ((self.lc, math.pi), (self.lt, 0)):                                  # les éclats bleus et ocre que la séparation projette
            a = a0 + math.pi * (np.arange(18) + .5) / 18
            q = r.uniform(450, 640, 18)
            L.x, L.y = 540 + q * np.cos(a), 900 + q * np.sin(a)
        self.pa = K.Parterre(K.Fleurs(7), 20, 1560, (1.05, 1.62), 27, (.32, .48), pente_y=330)
        self.her = K.Touffes(26, 1965, (.96, 1.3), 25, "7AB07A", "245A4A", (80, 280), (.6, 1.0), bord=("FAFFE0", .5, 2.5), etage=130)
        self.pp, self.tu = K.Papillons(7, 29), K.Tortue(230)
        self.ce = F.Animal("cerf", 150, "B87A4A", "6A4028", bord=("FFF4D8", .8, 3), fond="E8F4E8")
        self.gt_ = [K.Jaillissement(90, 160 + k, "F4FFFF") for k in range(3)]
        self.ciel = degrade([(0, "FFF6E0"), (.25, "A8E4EC"), (.6, "4AA6C4"), (1, "1A628E")], 40)
        self.poi = []
        for q in range(14):
            d = Dessin(170, 110)
            F.poisson(d, 86, 55, 54, 0, TAU * q / 14)
            self.poi.append(decoupe(d.alpha(), "FFD98A", "D8783A", bord=("FFFFFF", .7, 3), ombre=(0, 4, 8, .35)))

    def monde(self, t):
        u = self.u(t)
        v = t - self.ts
        s = doux((v + .20) / 1.9)                                                          # séparation
        e = pas(.10, .75, s)
        img = cv2.addWeighted(self.fd, 1 - e, self.clair, e, 0)
        cam = Camera(x=-20 + 40 * u, y=10 - 20 * u, z=.03 + .12 * u)
        yh = 1080
        if s > .22:                                                                       # entre les deux : un horizon, une mer
            q = pas(.22, .7, s)
            dy = 520 * (1 - q)
            self.mo[0].poser(img, cam, dy=dy)
            N.eau(img, yh + 460 * (1 - q), self.ciel * (.5 + .5 * q), t * 1.1, 540, reflet=1.0 * q, agitation=.8, lumiere=(1, .94, .76), fond=(.05, .22, .34), echelle=1.1, largeur=200)
            f_ = pas(.75, 1.0, s) * pas(self.te - .6, self.te + .4, t)
            if f_ > 0:                                                                    # l'eau arrive : des cascades, des ronds de pluie
                c = self.mo[0]
                for k, X0 in enumerate((250, 420, 806)):
                    xi = int(np.clip(X0 - c.x + c.tex.shape[1] / 2, 0, c.tex.shape[1] - 1))
                    X, Y0, s_ = cam.point(X0, c.y + c.crete[xi] - c.tete + 24, c.z)
                    if Y0 < yh - 10:
                        K.cascade(img, X - 10, X + 10, Y0, yh + 6, t, .85 * f_, .62, "FFFFFF", 170 + k)
                        K.lueurs(img, [(X, yh + 6, 44 + 9 * math.sin(6 * t + k), "FFFFFF", .5 * f_)])
                for k in range(14):
                    K.ronds_eau(img, 60 + 960 * float(K._h(k, 8.8)), yh + 40 + 360 * float(K._h(k, 9.9)), t, self.te - .1 + .17 * k, 90, .18, "FFFFFF", .8, 2, 1.1, yh)
            brume(img, yh - 130 + dy, yh + 90 + dy, "FFFFFF", .40 * q, t, .008, .05, 4)
            halo(img, 540, yh - 60, 560, "FFF2CC", .45 * q)
        w = (t - self.te + .30)
        if w > 0 and s > .5:                                                              # l'eau
            self.pluie.poser(img, t, .75 * pas(0, .5, w) * (1 - pas(1.6, 2.8, w)), 60)
        if s > .30:
            q = rebond(sat((s - .30) / .65), .8)
            vert = pas(.25, 1.35, w)
            self.nue.poser(img, cam, dy=720 * (1 - q))
            if vert > 0:
                self.verte.poser(img, cam, dy=720 * (1 - q), op=vert)
            for tex, x, d0 in self.pl:
                g = rebond(sat((t - self.te - .15 - d0) / .9), 1.2)
                if g > .01:
                    X, Y_, k = cam.point(x, 1500 + 30, 1.7)
                    poser_libre(img, tex, X, Y_, k * g, .02 * math.sin(t * 1.4 + x), 1, ax=.5, ay=.985)
            self.pa.poser(img, cam, t, self.te + .35, 1.0, depuis=540, vague=.0012)
            if t > self.te:
                self.her.poser(img, cam, t, 1, haut=rebond(sat((t - self.te) / 1.1), .8))
        z = t - self.tv + .45
        if z > -.2:                                                                       # toute chose vivante : des biches, une tortue, des papillons
            for k, (x_, p_) in enumerate(((250, 0), (90, .4))):
                X, Y_, k_ = cam.point(x_ + 46 * z, 1512 + 8 * k, 1.7)
                poser_libre(img, self.ce.texture(t * .8, p_), X, Y_, k_ * (1 - .1 * k), 0, sat((z + .2) * 2.5), ax=self.ce.ax, ay=self.ce.ay)
            self.tu.poser(img, 520 + 60 * z, 1740, t, 1.05, sat((z + .2) * 2.5), .7)
            self.pp.poser(img, t, 1080, 1620, 1.0, self.tv - .5, .9)
        if z > 0:                                                                         # poissons qui sautent, oiseaux qui s'envolent
            for i, (x, d0, vx) in enumerate(((330, 0, 210), (650, .35, 230), (470, .8, 200), (760, 1.15, 220))):
                p = (z - d0) / 1.05
                for q0 in (.04, .94):                                                      # gerbe d'eau à la sortie et à la retombée
                    w_ = (p - q0) / .55
                    if 0 < w_ < 1:
                        r_ = np.random.default_rng(i + int(q0 * 100))
                        an, vi = r_.uniform(-2.5, -.65, 26), r_.uniform(60, 190, 26)
                        gx, gy = x + vx * (q0 - .5) + np.cos(an) * vi * w_, 1262 + np.sin(an) * vi * w_ + 210 * w_ * w_
                        N.semer(img, np.column_stack([gx, gy, r_.uniform(2.2, 5.0, 26), np.tile(col("F4FFFF"), (26, 1)), np.full(26, .85 * (1 - w_))]), 0)
                if 0 < p < 1:
                    X, Y_ = x + vx * (p - .5), 1262 - 150 * 4 * p * (1 - p)
                    poser_libre(img, self.poi[int(t * 26 + i) % 14], X, Y_, .92, math.atan2(-(1 - 2 * p) * 4.2, 1.6) * .62, min(p * 8, (1 - p) * 8, 1))
            for i in range(7):
                X, Y_ = 120 + 150 * i + 190 * z, 1010 - 60 * (i % 3) - 270 * z * (1 + .12 * i)
                poser_libre(img, self.oi.texture(t, .14 * i), X, Y_, .55 + .07 * (i % 4), -.95, min(z * 2.5, 1))
        # la masse, puis ses deux moitiés
        self.po_m.poser(img, cam, t, .45 * (1 - e))
        x, y = 540, 900
        if s < .95:                                                                       # le bleu part vers le haut, l'ocre vers le bas
            o_ = pas(self.ts - .12, self.ts + .12, t) * (1 - pas(.60, .97, s))               # rien ne s'en détache avant la séparation : le texte dit « compacte »
            for L, c_ in ((self.lc, 1), (self.lt, -1)):
                L.poser(img, Camera(y=c_ * 1500 * s ** 1.3), t - self.t0, o_, (0, 0), .22 * (t - self.t0) * (1 - s), (x, y), 1.3 * s, serre=mix(.42, 1.1, pas(0, .30, s)))
        K.trainee(img, lambda q: (x + 560 * math.sin(83.7 * q), y + 20 * math.sin(51 * q)), t, 520, 1.6, ("FFF4D4", "BFEFFF", "FFD8A0"), 3.4, (0, 0), 620, 1.0, 173, self.ts - .15, self.ts + .30)      # la fente s'ouvre : gerbe de lumière
        if s < .985:
            n = self.masse.shape[0]
            r = .10 * math.sin(t * .5) + .05 * (t - self.t0) * (1 - s)
            a = 1 - pas(.45, .95, s)
            pu = 1 + .012 * math.sin(t * 2.6)
            tr = max(0, 1 - abs(v + .15) / .5) * .5
            halo(img, x, y, 560, "7CC8E8", .34 * (1 - s))
            if s <= .001:
                poser_libre(img, self.masse, x + 5 * tr * math.sin(t * 60), y, .98 * pu, r)
                z = np.zeros((H, W, 3), np.float32)                                     # une lumière glisse sur la masse et fait vivre ses veines
                poser_libre(z, self.masse, x + 5 * tr * math.sin(t * 60), y, .98 * pu, r)
                gx, gy = np.arange(W, dtype=np.float32)[None], np.arange(H, dtype=np.float32)[:, None]
                w_ = 1.05 * (t - self.t0)
                m_ = np.exp(-(((gx - x - 300 * math.cos(w_)) / 190) ** 2 + ((gy - y - 250 * math.sin(w_)) / 170) ** 2)) + .55 * np.exp(-((((gx - x) * .8 + (gy - y) * .6 + 520 - (t * 380) % 1500) / 60) ** 2))
                img += z * (m_ * (.42 + .5 * tr))[..., None]
            else:
                d = 1150 * s ** 1.4 + 30 * pas(0, .1, s)
                ech = .98 + 1.7 * s ** 1.5
                halo(img, x, y, 200 + 700 * s, "FFF4D4", 1.1 * math.sin(math.pi * min(s * 1.25, 1)))
                D.faisceau(img, x - 700, y, x + 700, y, 8 + 260 * s, 8 + 260 * s, "FFF0C8", .8 * math.sin(math.pi * min(s * 1.3, 1)), t, 3)
                poser_libre(img, self.haut, x, y - d, ech, r, a, teinte=(.92, 1.0, 1.12))
                poser_libre(img, self.bas, x, y + d, ech, r, a, teinte=(1.12, 1.0, .88))
        rayons_dieu(img, x, y + 60, .22 + .40 * math.sin(math.pi * s), (1, .94, .78), .82, .9)
        eclat(img, .82, .40)
        return img

    def textes(self, img, t):
        reference(img, t, self.to + .62 * self.duree_ouverture, "Sourate 21, verset 30", t1=self.te - .1, accent=TURQUOISE)
    def moments(self):
        return [self.t0 + .8, self.tm, self.ts + .6, self.te + .6, self.t1 - .6]

    def sons(self):
        return self.sons_porte() + [(self.ts - .2, "fracture", {}), (self.ts, "elevation", dict(d=2.0)), (self.te - .3, "pluie", dict(d=2.6)), (self.te + .3, "pousse", {}), (self.tv, "jardin", dict(d=self.t1 - self.tv + .5))]



# ================================================================ SOURATE 50
class PorteCinquante(G.PorteMonde):
    """« Aucune lassitude » : derrière la porte 50, une porte après l'autre, toujours à la même vitesse, sans jamais ralentir."""
    debut = "coran50:debut-0.45"
    transition = ("etoile", .90, dict(cy=905))
    numero, quand_numero, quand_ouvre, duree_ouverture = 50, "coran50:50-0.05", "coran50:50>+0.10", 1.30
    lueur_porte = "C8F4FF"
    DZ, VIT = .30, .40                                                        # une porte toutes les 0,75 s ; vitesse constante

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

    def decor(self):
        v = self.v
        self.t6, self.tl = v("coran50:6"), v("coran50:lassitude")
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
        self.oe = K.Ornements("etoile", 13).im
        self.pf = [(r.uniform(0, 1), r.uniform(0, TAU), r.uniform(.55, 1.05), r.uniform(0, TAU)) for _ in range(22)]

    def monde(self, t):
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
        for k, (p, an, r_, q_) in enumerate(self.pf):                                      # des étoiles de papier filent avec nous, à vitesse constante
            zp = 3.2 * ((p - d * .55) % 1.0) + .22
            an_ = an + .25 * t * (1 if k % 2 else -1)
            f = pas(.22, .45, zp) * pas(3.4, 2.4, zp)
            poser_libre(img, self.oe[k % 4], x + r_ * 460 / zp * math.cos(an_), y + r_ * 460 / zp * math.sin(an_), .34 / zp, q_ + 1.1 * t * (1 if k % 3 else -1), f)
        for k in range(3):                                                                # trois rubans de lumière tournent autour du chemin
            K.trainee(img, lambda q, k=k: (x + 330 * math.cos(1.9 * q + TAU * k / 3), y + 330 * math.sin(1.9 * q + TAU * k / 3)), t, 60, 1.2, ("FFF0C0", "9CF2F0", "FFFFFF"), 3.2, (0, 0), 40, .95, 180 + k)
        halo(img, x, y, 130, "FFFFFF", .55)
        rayons_dieu(img, x, y, .55, (.80, .96, 1.0), .72, .95, 46, .972)
        eclat(img, .80, .40)
        return img

    def textes(self, img, t):
        reference(img, t, self.to + .62 * self.duree_ouverture, "Sourate 50, verset 38", t1=self.t1 - .1, accent=TURQUOISE)
    def moments(self):
        return [self.t0 + .8, self.to + .8, self.t6 + .3, self.tl + .5, self.t1 - .5]

    def sons(self):
        q = []
        k = 1
        while self.t0 + k * self.DZ / self.VIT < self.t1:
            if self.t0 + k * self.DZ / self.VIT > self.to + .7:
                q.append((self.t0 + (k * self.DZ + .02) / self.VIT, "passage", dict(k=k)))
            k += 1
        return self.sons_porte() + q + [(self.t6, "accord_doux", {})]


# ================================================================ CÔTE À CÔTE
class CoteACote(Plan):
    """Les deux livres, à la même hauteur et dans la même lumière. Trois points communs : trois fils de lumière se tendent de l'un à l'autre."""
    debut = "compare:debut-0.45"
    transition = ("lumiere", 1.0, dict(cx=540, cy=960, c=(1, .94, .80)))
    etalon = "neutre"
    voile_st = "0C1024"
    force_st = .40

    def preparer(self):
        v = self.v
        self.tk = [v("compare:un") - .05, v("compare:6") - .05, v("compare:une") - .05]
        self.fd = fond([(0, "0A1030"), (.40, "26285E"), (.62, "5A3E66"), (1, "120E1E")])
        self.et = Etoiles(600, 21, -200, 1500)
        self.A, self.B = T.Livre("bible", 1), T.Livre("coran", 2)
        self.ra, self.rb = G.relief_monde("bible"), G.relief_monde("coran")
        self.po = Poussieres(170, 3, (1, .92, .78), 2.8, 0, H, (5, -14), (.35, 1.8))
        self.b = [bande(1700, 160, 520, 1500, 5, 90, 8, 2.0, "dune", "3A3264", "1C1A3C", bord=("FFD8B0", .5, 3)), bande(1700, 160, 620, 1800, 1.8, 90, 23, 1.4, "dune", "241E3C", "0A0814", bord=("FFC890", .5, 3))]
        d = Dessin(110, 110)
        O.etoile(d, 55, 55, 30, 8, .60).plein()
        self.perle = decoupe(d.alpha(), "FFFDF0", "FFD88A", ombre=(0, 3, 6, .4), relief=.1, grain=0)
        self.oa, self.ob = K.Ornements("feuille", 11), K.Ornements("etoile", 11)          # même nombre de découpes, même vol des deux côtés
        self.fi, self.ru = K.Filantes(61, 1.3, 60, 420), K.Rubans(5, 1330, 1700, 63, .9)

    def image(self, t):
        u = doux(self.u(t))
        img = self.fd.copy()
        cam = Camera(x=20 * math.sin(t * .3), z=.04 * u)
        self.et.poser(img, cam, t, .9)
        self.fi.poser(img, t, .8)
        for b in self.b[:1]:
            b.poser(img, cam)
        self.ru.poser(img, t, "FFE0C8", .30)
        c3 = T.Cam3D((.06 * math.sin(t * .35), mix(2.55, 2.20, u), mix(5.35, 5.05, u)), (0, .22, 0), 1500, 540, 1270, .008 * math.sin(t * .5))
        ec = .93
        b = c3.proj(np.array([[-ec, .1, 0], [ec, .1, 0]]))
        f = 1 + .06 * math.sin(t * 2.1)
        for k, c in ((0, "FFB648"), (1, "3FD6D2")):
            halo(img, b[k, 0], b[k, 1] - 100, 430, c, .48 * f)
            D.faisceau(img, b[k, 0], b[k, 1], 540 + (-1, 1)[k] * 120, 380, 120, 90, c, .42 * f, t, k)
        zb = np.full((H, W), 1e9, np.float32)
        up = 1 - .999 * doux((t - self.t0 + .1) / 1.6)                                      # les petits mondes se replient : on revient aux textes
        for liv, rel, s, d in ((self.A, self.ra, -1, .05), (self.B, self.rb, 1, .55)):
            y = .04 * math.sin(t * .9)
            liv.rendre(img, c3, (s * ec, y, 0), .80, -s * .08, .11, [((t * .13 + d) % 1.0)] if up < .1 else [], 1.0 * f, .60, zb, .20)
            if up > .02:
                rel.poser(img, c3, (s * ec, y, 0), .80, -s * .08, .20, up, t, (1, 1, 1))
        for k, (orn, c) in enumerate(((self.oa, "FFCB78"), (self.ob, "7CE8E2"))):
            K.envol(img, t, b[k, 0] - 180, b[k, 0] + 180, b[k, 1] - 10, 900, 64, 3.8, (c, "FFF6E0"), 2.7, 50, .95, 25)
            orn.poser(img, t, b[k, 0] + (-1, 1)[k] * 26, b[k, 1] - 40, haut=1150, larg=180, pas_s=.70, vie=4.8, ech=.36, op=.95, sens=(-1, 1)[k])
        self.b[1].poser(img, cam)
        # trois points communs : une perle de lumière chacun, au milieu, à égale distance des deux livres
        for k, tk in enumerate(self.tk):
            a = pas(tk, tk + .3, t)
            if a > 0:
                y = 500 + 160 * k
                e = rebond(sat((t - tk) / .5), 1.6)
                q = sortie((t - tk - .30) / .8)                                           # le fil se tend entre les deux perles, depuis ses deux bouts
                if q > .02:
                    d = Dessin(W // 2, H // 2)
                    for s in (-1, 1):
                        d.courbe([((540 + s * 330 * (1 - z * q)) / 2, (y - 14 + 44 * (1 - (1 - z * q) ** 2) + 3 * math.sin(t * 2.2 + 6 * z)) / 2) for z in np.linspace(0, 1, 14)]).trait(1.9)
                    m = d.alpha()
                    N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("FFE0A0"), 1.5 * a, True)
                    N.ajouter(img, m[..., None] * col("FFF6DC"), .9 * a, True)
                    if q > .97:                                                           # au milieu, là où les deux moitiés se rejoignent
                        halo(img, 540, y + 30, 90, "FFF0CC", .50 * pas(.97, 1.0, q) * (1 + .2 * math.sin(t * 3 + k)))
                for s, c in ((-1, "FFC45E"), (1, "4FE0DC")):                              # un fil de chaque livre vers la perle
                    x0, y0 = b[0 if s < 0 else 1, 0], b[0, 1] - 60
                    q = sortie((t - tk) / .7)
                    P = [(mix(x0, 540 + s * 330, z) + s * 60 * math.sin(math.pi * z), mix(y0, y - 14, z)) for z in np.linspace(0, q, 16)]
                    d = Dessin(W // 2, H // 2)
                    d.courbe([(px / 2, py / 2) for px, py in P]).trait(1.6)
                    m = d.alpha()
                    N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 3)[..., None] * col(c), .9 * a, True)
                    N.ajouter(img, m[..., None] * col(c), .7 * a, True)
                    halo(img, 540 + s * 330, y - 14, 46 * e, c, .7 * a)
                    K.trainee(img, lambda q, s=s, y=y, tk=tk: ((lambda z: (540 + s * 330 * (1 - z), y - 14 + 44 * (1 - (1 - z) ** 2)))(sat((q - tk - .30) / 1.1))), t, 80, 1.1, (c, "FFFFFF", "FFF0C0"), 2.9, (0, 46), 60, .95, 190 + k, tk + .25, tk + 1.45)
                    poser_libre(img, self.perle, 540 + s * 330, y - 14, .62 * e, .5 * t * s, a)
        eclat(img, .74, .46)
        self.po.poser(img, cam, t, .8)
        return img

    def moments(self):
        return [self.t0 + 1.0, self.tk[0] + .6, self.tk[2] + .8]

    def sons(self):
        return [(self.t0, "pages", dict(d=1.4)), (self.t0, "nuit", dict(d=self.t1 - self.t0 + .5))] + [(tk, "perle", {}) for tk in self.tk] + [(self.tk[2] + .2, "accord_doux", {})]


def moitie(img, a, b, t, y0=1390, sol="0B0B1C"):
    """Deux scènes côte à côte, à la même hauteur et de même largeur, séparées par un pli de papier. Dessous, une eau sombre commune, où chacune se reflète de son côté."""
    y = np.arange(H, dtype=np.float32)[:, None]
    x = np.arange(W, dtype=np.float32)[None]
    d = x - (540 + 9 * np.sin(y / 118 + t * .5) + 4 * np.sin(y / 47 - t * .7))
    m = np.clip(d + .5, 0, 1)[..., None]
    img[:] = a * (1 - m) + b * m
    img *= (1 - .34 * np.exp(-np.abs(d) / 26))[..., None]
    img += (np.exp(-(d / 3.4) ** 2) * .85)[..., None] * np.float32((1, .95, .82))
    n = H - y0                                                                          # reflet : calculé au quart, donc doux, ridé par de petites vagues
    p = cv2.resize(img[:y0], (W // 4, y0 // 4), interpolation=cv2.INTER_AREA)
    k = np.arange(n // 4, dtype=np.float32)[:, None]
    gx = np.arange(W // 4, dtype=np.float32)[None] + (1.2 + k / 26) * np.sin(k / (2.2 + k / 34) - t * 2.6) + .8 * np.sin(k / 3.1 + t * 1.9)
    gy = np.broadcast_to(y0 / 4 - 2 - k * 1.12 - 1.6 * np.sin(k / 2.7 + t * 2.1), gx.shape)
    r = cv2.remap(cv2.GaussianBlur(p, (0, 0), 2.6), gx.astype(np.float32), gy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    r = r * (.09 + .30 * np.exp(-k / 46))[..., None] * (1 + .22 * np.sin(k / 1.9 - t * 3 + .9 * np.sin(gx / 17)))[..., None]
    img[y0:] = cv2.resize(r.astype(np.float32), (W, n), interpolation=cv2.INTER_CUBIC) + col(sol) * .9
    img += (np.exp(-((y - y0) / 3.2) ** 2) * .50)[..., None] * np.float32((1, .94, .80))
    np.clip(img, 0, 4, out=img)
    return img


def lampes_communes():
    """Petites lampes sur l'eau commune aux deux scènes : placées en miroir, autant d'un côté que de l'autre."""
    lp = K.Lampions(2, 31)
    lp.q = [(CX + s * x, z, .7 * k + (0 if s > 0 else 1.1), e) for k, (x, z, e) in enumerate(((560, 3.3, 1.0), (330, 2.8, .95), (640, 2.2, 1.0), (210, 2.0, .9), (420, 1.55, 1.0))) for s in (-1, 1)]
    lp.q.sort(key=lambda q: -q[1])
    return lp


class Paroles(Plan):
    """« Que la lumière soit » sur l'or, « Sois » sur le bleu, côte à côte : chaque parole dans sa langue (la voix la dit en français), deux éclats de même force."""
    debut = "soit:debut-0.40"
    transition = ("fondu", .70)
    etalon = "neutre"
    voile_st = "0C1024"
    force_st = .0
    CX_ = (296, 784)

    def preparer(self):
        v = self.v
        self.ta, self.tb = v("soit:soit") + .10, v("soit:sois") + .15
        self.a = fond([(0, "5A2E12"), (.27, "B06E2C"), (.42, "D8923E"), (.60, "8A4E1E"), (1, "3A1C0C")])
        self.b = fond([(0, "0E3264"), (.27, "1E6CA0"), (.42, "3A94C0"), (.60, "1A5A92"), (1, "061430")])
        d = Dessin(W, H)
        for q in range(9):
            O.frise_vegetale(d, -30, 90 + 165 * q, 580, 90 + 165 * q, 60, 5)
        self.oa = decoupe(d.alpha(), "FFD890", "B8742E", ombre=(0, 4, 8, .4), relief=.28, grain=0)
        d = Dessin(W, H)
        O.tracer_segments(d, O.etoiles8(190, 6, 11), 1, 5.0, 784, 600)
        self.ob = decoupe(d.alpha(), "8FE8EE", "2E7AA8", ombre=(0, 4, 8, .4), relief=.28, grain=0)
        self.oq = [cv2.resize(x[..., 3].astype(np.float32) / 255, (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 1.5 for x in (self.oa, self.ob)]
        self.na, self.nb = K.Ornements("feuille", 15), K.Ornements("etoile", 15)
        self.lp = lampes_communes()
        self.po = Poussieres(200, 4, (1, .94, .80), 2.6, 0, H, (3, -12))

    def image(self, t):
        u = self.u(t)
        a, b = self.a.copy(), self.b.copy()
        for im, orn, x, tk, c, oq, vol in ((a, self.oa, self.CX_[0], self.ta, "FFE2A0", self.oq[0], self.na), (b, self.ob, self.CX_[1], self.tb, "BFF6FF", self.oq[1], self.nb)):
            poser_libre(im, orn, 540, 960, 1.02 + .03 * u, 0, .36)
            on = pas(tk - .08, tk + .12, t)
            if t > tk:                                                                    # la parole court dans l'ornement : mêmes ondes, même vitesse des deux côtés
                K.onde_reseau(im, oq, t - tk, x, 700, 560, 2.1, 110, c, 1.0)
                K.trainee(im, lambda q, x=x: (x, 690), t, 700, 1.7, (c, "FFFFFF"), 3.2, (0, 30), 620, 1.0, 200, tk, tk + .22)
            vol.poser(im, t - (0 if x < 540 else .3), x, 1420, haut=1350, larg=190, pas_s=.75, vie=5.0, ech=.34, op=.9, sens=-1 if x < 540 else 1)
            K.envol(im, t, x - 230, x + 230, 1400, 1250, 70, 4.4, (c, "FFFFFF"), 2.8, 60, .9, 35)
            fl = math.exp(-max(t - tk, 0) * 2.0) * on
            y = 700
            halo(im, x, y, 270 + 330 * on, c, .26 + .34 * on + .6 * fl)
            halo(im, x, y, 110 + 50 * on, "FFFFFF", .06 + .10 * on + .9 * fl)
            if on > 0:
                for i in range(3):                                                      # la parole se propage : les mêmes ondes des deux côtés
                    w = (t - tk) / 2.1 - i / 3
                    if w > 0:
                        w %= 1
                        d = Dessin(W // 4, H // 4)
                        d.rond(x / 4, y / 4, (110 + 640 * w ** .85) / 4).trait(3.0)
                        N.ajouter(im, cv2.GaussianBlur(d.alpha(), (0, 0), 1.5)[..., None] * col(c), .60 * (1 - w) ** 1.2 * min(w * 7, 1), True)
                for i in range(10):
                    q = TAU * i / 10 + .30 * t
                    D.faisceau(im, x, y, x + math.cos(q) * 1100, y + math.sin(q) * 1100, 10, 90, c, .16 * on + .5 * fl, t, i)
        img = moitie(np.empty_like(a), a, b, t)
        for tk, x in ((self.ta, self.CX_[0]), (self.tb, self.CX_[1])):
            K.ronds_eau(img, x, 1480, t, tk + .15, 300, .20, "FFF2D8", .85, 5, 2.6, 1394)
        self.lp.poser(img, Camera(), t, 1390, 420)                                       # sur l'eau commune, de petites lampes
        eclat(img, .80, .42)
        self.po.poser(img, Camera(z=.05 * u), t, .8)
        return img

    def textes(self, img, t):
        for tk, x, mot, pol, T_, ref, c in ((self.ta - .55, self.CX_[0], "\u05d9\u05d4\u05d9 \u05d0\u05d5\u05e8", "hebreu", 100, "Genèse 1, 3", "3A1A08"),
                                            (self.tb - .45, self.CX_[1], "\u0643\u064f\u0646", "arabe", 160, "Coran 2, 117", "04122E")):
            a = pas(tk, tk + .35, t)
            if a <= .01:
                continue
            Y.assombrir(img, x - 120, 600, x + 120, 760, .34 * a, c, doux=190)
            Y.ecrire(img, mot, x, 712, pol, T_, OR_CLAIR, a, 0, .85, 0, ech=1 + .08 * (1 - sortie((t - tk) / .6)))
            Y.ecrire(img, ref, x, 828, "corps", 36, IVOIRE, a, .2, .9, 0)

    def moments(self):
        return [self.ta + .3, self.tb + .5, self.t1 - .5]

    def sons(self):
        return [(self.ta - .05, "lumiere", {}), (self.tb - .05, "lumiere", {}), (self.t0, "nuit", dict(d=self.t1 - self.t0))]


class CheminGenese(Plan):
    """Tout près des premières fenêtres, encore éteintes ; on recule, et le mur entier apparaît. La Genèse avance comme un calendrier : une lueur court de fenêtre en
    fenêtre et les sept scènes s'éclairent dans l'ordre, jusqu'au repos."""
    debut = "chemin:debut-0.45"
    transition = ("fondu", .80)
    etalon = "genese"
    voile_st = "2A1408"

    def preparer(self):
        v = self.v
        self.tc, self.tr = v("chemin:genese"), v("chemin:jusquau") + .10                     # la septième scène s'allume avant le mot « repos » et reste
        self.ta = [G.tableau(k) for k in range(1, 8)]
        self.pt = [cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for x in self.ta]
        self.fd = fond([(0, "3A1E0E"), (.45, "9A5E2C"), (.70, "C8863E"), (1, "3A1C0C")])
        d = Dessin(W, H)
        for q in range(9):
            O.frise_vegetale(d, 30, 60 + 226 * q, W - 30, 60 + 226 * q, 78, 4.6)
        self.orn = decoupe(d.alpha(), "E8B060", "8A5220", ombre=(0, 4, 8, .4), relief=.25, grain=0)
        self.oq = cv2.resize(d.alpha(), (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 1.5
        self.vl = [G.OiseauHaut(44, n=12, vitesse=1.7), G.OiseauHaut(36, ("C05A34", "7A2A1A"), ("D87244", "8A341E"), None, 12, "FFD98A", ("FFE8C8", .6, 2), 1.9)]
        self.pp, self.fe = K.Papillons(4, 35), K.Ornements("feuille", 19)
        # trois rangées : 1 2 3 / 4 5 6 / 7
        self.P = [(222, 432, .35), (540, 408, .35), (858, 432, .35), (222, 806, .35), (540, 782, .35), (858, 806, .35), (540, 1382, .64)]
        self.po = Poussieres(170, 16, (1, .92, .66), 2.6, 0, H, (4, -12))

    def quand(self, k):
        return self.tc + (self.tr - self.tc) * (k / 6) - .05

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        e0 = 1 - doux((t - self.t0 + .35) / 2.9)                                          # de tout près, on recule jusqu'au mur entier
        cam = Camera(x=-250 * e0, y=-330 * e0 + mix(-40, 36, doux((t - self.tr + .9) / 1.6)), z=.44 * e0 + .05 * u)
        X, Y_, s = cam.point(540, 960, 1.0)
        poser_libre(img, self.orn, X, Y_, 1.05 * s, 0, .40)
        halo(img, 540, 760, 700, "FFC870", .40)
        # le fil qui relie les jours
        Q = [cam.point(x, y, 1.0)[:2] for x, y, _ in self.P]
        d = Dessin(W // 2, H // 2)
        for k in range(6):
            a = pas(self.quand(k), self.quand(k + 1), t)
            if a > 0:
                x0, y0 = Q[k]
                x1, y1 = Q[k + 1]
                d.ligne([(x0 / 2, y0 / 2), (mix(x0, x1, a) / 2, mix(y0, y1, a) / 2)]).trait(2.2)
        g = min(max((t - self.tc + .05) / (self.tr - self.tc) * 6, 0), 6)                  # la lueur qui court de fenêtre en fenêtre
        k = min(int(g), 5)
        lx, ly = (mix(a, b, g - k) for a, b in zip(Q[k], Q[k + 1]))
        f = pas(self.tc - .5, self.tc - .1, t) * (1 - pas(self.tr + .3, self.tr + 1.0, t))
        gx, gy = np.arange(W // 4, dtype=np.float32)[None] * 4 + 2, np.arange(H // 4, dtype=np.float32)[:, None] * 4 + 2           # le feuillage s'allume autour de la lueur
        N.ajouter(img, (self.oq * (np.exp(-((gx - lx) ** 2 + (gy - ly) ** 2) / 260 ** 2) * f))[..., None].astype(np.float32) * col("FFE2A0"), 1.0, True)
        halo(img, lx, ly, 460, "FFD48A", .40 * f)
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 4)[..., None] * col("FFD88A"), 1.1, True)
        N.ajouter(img, m[..., None] * col("FFF0C8"), .8, True)
        for k, (x, y, e) in enumerate(self.P):
            tk = self.quand(k)
            on = pas(tk - .10, tk + .22, t)
            X, Y_, s = cam.point(x, y, 1.0)
            r = 1 + .08 * math.exp(-max(t - tk, 0) * 5) * (t > tk)
            if on > 0:
                halo(img, X, Y_, 330 * e / .37 * (.8 if k == 6 else .6), "FFE0A0", .55 * on)
            g = mix(.34, 1.05, on)
            poser_libre(img, self.pt[k], X, Y_, 2 * e * r * s, 0, 1, teinte=(g, g * mix(.92, 1, on), g * mix(.86, 1, on)))
        if f > .01:
            halo(img, lx, ly, 40 * (1 + .12 * math.sin(t * 13)), "FFF6DA", 1.1 * f)
            N.semer(img, np.float32([[lx - (lx - Q[k][0]) * w * .30 + 9 * math.sin(t * 9 + 5 * w), ly - (ly - Q[k][1]) * w * .30 + 7 * math.cos(t * 8 + 7 * w), 3.4 * (1 - w) + .8, 1, .94, .74, .9 * (1 - w) * f]
                                     for w in np.linspace(0, 1, 9)]), 2)
        def lueur_(q):
            g_ = min(max((q - self.tc + .05) / (self.tr - self.tc) * 6, 0), 6)
            k_ = min(int(g_), 5)
            return tuple(mix(a, b, g_ - k_) for a, b in zip(Q[k_], Q[k_ + 1]))
        K.trainee(img, lueur_, t, 90, 1.2, ("FFE2A0", "FFFFFF", "FFB850"), 3.0, (0, 50), 60, .95 * f, 211, self.tc - .2, self.tr + .2)
        for k in range(7):                                                               # chaque fenêtre s'ouvre et laisse échapper un peu de sa journée
            tk, (X, Y_) = self.quand(k), Q[k]
            K.trainee(img, lambda q, X=X, Y_=Y_: (X, Y_), t, 420, 1.5, (("FFF6DA", "FFFFFF"), ("9CE4F4", "FFFFFF"), ("A8E08A", "FFD0DC"), ("FFD070", "DCE6FF"), ("8AE0F0", "FFFFFF"), ("FFB070", "FFE2A0"), ("FFE2A0", "FFFFFF"))[k], 3.2, (0, 40), 330 if k < 6 else 620, 1.0, 220 + k, tk, tk + .22)
            v_ = t - tk
            if k == 4 and 0 < v_ < 3:
                for j in range(6):
                    poser_libre(img, self.vl[j % 2].texture(t, .17 * j), X + (j - 2.5) * 34 + (j - 2.5) * 92 * v_ + 120 * v_, Y_ - 40 - 250 * v_ - 30 * (j % 3), .95, -.95 + .12 * j, sat(v_ * 4) * pas(3, 2.2, v_))
            if k == 2 and v_ > 0:
                self.fe.poser(img, t, X, Y_ + 40, tk, 760, 150, .32, 3.4, .36, .95)
        if t > self.quand(5):
            self.pp.poser(img, t, 1080, 1640, sat((t - self.quand(5)) * 2), self.quand(5) - .4, .8)
        l = pas(self.tr - .1, self.tr + .6, t)
        if l > 0:
            K.envol(img, t, Q[6][0] - 260, Q[6][0] + 260, Q[6][1] + 340, 900, 90, 3.6, ("FFE2A0", "FFFFFF"), 3.0, 80, .95 * l, 39)
        halo(img, *Q[6], 620, "FFE0A0", .30 * l)
        eclat(img, .82, .38)
        self.po.poser(img, cam, t, .8)
        return img

    def moments(self):
        return [self.t0 + 1.0, self.tc + .8, self.t1 - .5]

    def sons(self):
        return [(self.quand(k) - .05, "perle", {}) for k in range(6)] + [(self.tr - .05, "cloche", {})]


class CheminCoran(Plan):
    """Le Coran revient sur la même scène : à chaque porte, une lumière traverse la nuit et ajoute un détail au tableau."""
    debut = "chemin:le#3-0.30"
    transition = ("fondu", .80)
    etalon = "coran"
    voile_st = "040A24"
    R = 372

    def preparer(self):
        v = self.v
        t0, t1 = v("chemin:revient"), v("chemin:detail") + .15
        self.tk = [t0 - .10 + (t1 - t0) * k / 3 for k in range(4)]
        self.fd = fond([(0, "040820"), (.45, "0E2A62"), (1, "040A20")])
        self.et = Etoiles(700, 47, -100, H + 100)
        self.ros = O.rosace(120)
        n = 2 * self.R + 40
        c = n / 2
        dd = Dessin(n, n)
        dd.rond(c, c, self.R).plein()
        self.m = dd.alpha()
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)

        def disque(rgb, a=1.0):
            return vers8(np.clip(rgb, 0, 1), self.m * a)

        def dessin(fn, a, b, **k):
            d = Dessin(n, n)
            fn(d)
            return decoupe(d.alpha() * self.m, a, b, y0=0, y1=n, **k)
        g = degrade([(0, "0A1C4C"), (.55, "2A6A9A"), (.62, "7CC0CC"), (.63, "4A4A58"), (1, "221C2A")], n)
        self.base = disque(np.repeat(g[:, None], n, 1))
        # 7 : les cieux ; 41 : montagnes et ressources ; 21 : l'eau et la vie ; 50 : la clarté égale, sans fatigue
        yh = n * .62

        def arcs(d):
            for k in range(9):
                d.c.new_sub_path()
                d.c.arc(c, yh, 60 + 38 * k, math.pi, TAU)
                d.trait(3.4 if k % 3 == 0 else 1.6)
            for k in range(6):
                a = math.pi + math.pi * (k + .5) / 6
                O.etoile(d, c + 212 * math.cos(a), yh + 212 * math.sin(a), 15, 8, .55).plein()
        self.det = [dessin(arcs, "FFF4CC", "E8B65A", ombre=(0, 2, 5, .4), relief=.2, grain=0)]

        def monts(d):
            for (x0, h, l) in ((c - 180, 170, 210), (c + 230, 150, 190), (c + 50, 250, 270)):
                X = np.linspace(-1, 1, 240)
                yy = yh + 14 - h * profil_mont(240, int(x0) % 90 + 3)
                d.ligne(np.vstack([np.column_stack([x0 + X * l, yy]), [(x0 + l, yh + 60), (x0 - l, yh + 60)]]), True).plein()
        a = dessin(monts, "E8CFA0", "7A6460", bord=("FFF8E0", .8, 4), ombre=(0, 8, 14, .5), relief=.3)
        a = O._sur(a, dessin(lambda d: (V.arbre(d, c - 235, yh + 46, 150, 3, "chene"), V.arbre(d, c + 256, yh + 50, 165, 7, "chene"), V.arbre(d, c - 130, yh + 44, 105, 9, "olivier")), "9AD09A", "2E6A54", bord=("FFFFE0", .6, 3), ombre=(0, 5, 9, .4)))
        self.det.append(a)

        def eau_(d):
            xx = np.arange(n)
            d.ligne(np.vstack([np.column_stack([xx, yh + 40 + 8 * np.sin(xx / 34.0) + 4 * np.sin(xx / 13.0)]), [(n, n), (0, n)]]), True).plein()
        a = dessin(eau_, "8AE8EE", "1E6A9A", bord=("FFFFFF", .9, 4), ombre=(0, -5, 10, .4), relief=.2)

        def vie(d):
            for (px, py, s_) in ((c - 150, yh + 130, 42), (c + 40, yh + 175, 52), (c + 190, yh + 118, 36)):
                F.poisson(d, px, py, s_, 0, 1.2)
        self.det.append(O._sur(a, dessin(vie, "FFE0A0", "E08A4A", bord=("FFFFFF", .7, 3), ombre=(0, 4, 7, .4))))
        r = np.hypot(x - c, y - yh)
        self.det.append(disque(np.ones((n, n, 1), np.float32) * col("FFF2C8"), np.exp(-(r / (self.R * .62)) ** 2) * .62))
        d = Dessin(n + 120, n + 120)                                                     # cadre du tableau
        q = (n + 120) / 2
        for rr, e in ((self.R + 6, 16), (self.R + 30, 3), (self.R + 40, 3)):
            d.rond(q, q, rr).trait(e)
        for k in range(48):
            O.etoile(d, q + (self.R + 20) * math.cos(TAU * k / 48), q + (self.R + 20) * math.sin(TAU * k / 48), 7, 8, .55).plein()
        self.cadre = decoupe(d.alpha(), "FFE6A8", "C08430", bord=("FFFBE6", .7, 3), ombre=(0, 12, 22, .6), relief=.35)
        self.po = Poussieres(170, 27, (.85, .96, 1), 2.4, 0, H, (3, -8))
        d = Dessin(W, H)
        O.tracer_segments(d, O.etoiles8(206, 6, 11), 1, 4.0, 540, 905)
        self.res = decoupe(d.alpha(), "2E6AA8", "123A70", ombre=(0, 6, 12, .5), relief=.3, grain=0)
        self.oq = cv2.resize(d.alpha(), (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 1.5
        self.vl = [G.OiseauHaut(44, n=12, vitesse=1.7), G.OiseauHaut(36, ("3A8AB0", "1C4A7A"), ("4A9AC0", "24588A"), None, 12, "FFE6A8", ("D8F4FF", .6, 2), 1.9)]
        self.pp, self.oe, self.fi = K.Papillons(4, 35), K.Ornements("etoile", 19), K.Filantes(65, 1.1, 60, 460)

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        cam = Camera(z=.05 * u, rot=.02 * u)
        self.et.poser(img, cam, t, .9)
        self.fi.poser(img, t, .8)
        x, y = 540, 905
        poser_libre(img, self.res, 540, 960, 1.04 + .03 * u, 0, .42)
        gx, gy = np.arange(W // 4, dtype=np.float32)[None] * 4 + 2, np.arange(H // 4, dtype=np.float32)[:, None] * 4 + 2           # le treillis s'allume autour de chaque porte qui parle
        halo(img, x, y, 640, "2E9CC4", .45)
        n = self.base.shape[0]
        e = 1.0 + .05 * doux(u)
        M = [(150, 500), (930, 500), (150, 1420), (930, 1420)]
        for k, ((mx, my), num) in enumerate(zip(M, (7, 41, 21, 50))):
            on = pas(self.tk[k] - .15, self.tk[k] + .15, t)
            if on > 0:                                                                   # le rayon va de la porte au tableau
                w = sortie((t - self.tk[k] + .12) / .5)
                X1, Y1 = mix(mx, x, .55), mix(my, y, .55)
                D.faisceau(img, mx, my, mix(mx, X1, w), mix(my, Y1, w), 26, 90, ("FFE0A0", "8AE8F4")[k % 2], .75 * on * (.45 + .55 * math.exp(-max(t - self.tk[k], 0) * 1.5)), t, k)
                N.ajouter(img, (self.oq * np.exp(-((gx - mx) ** 2 + (gy - my) ** 2) / 300 ** 2) * on * (.35 + .65 * math.exp(-max(t - self.tk[k], 0) * 1.1)))[..., None].astype(np.float32) * col("9CEBFF"), 1.0, True)
                K.trainee(img, lambda q, mx=mx, my=my, k=k: (mix(mx, x, .62 * sat((q - self.tk[k]) / .7)), mix(my, y, .62 * sat((q - self.tk[k]) / .7))), t, 160, 1.2, ("FFE6A8", "FFFFFF", "8AE8F4"), 3.0, (0, 0), 70, 1.0, 230 + k, self.tk[k] - .05, self.tk[k] + .7)
        poser_libre(img, self.base, x, y, e)
        for k, tex in enumerate(self.det):
            v = t - self.tk[k] - .12
            if v > 0:
                a = pas(0, .45, v)
                dy = (0, 60, 90, 0)[k] * (1 - rebond(sat(v / .6), 1.0))
                f = 1 + .7 * math.exp(-v * 3.2)
                poser_libre(img, tex, x, y + dy * e, e * (1 if k else .9 + .1 * rebond(sat(v / .6))), 0, a, teinte=(f, f, f))
        poser_libre(img, self.cadre, x, y, e, .03 * t)
        for k in range(4):                                                               # chaque détail qui se pose fait jaillir la lumière du tableau
            K.trainee(img, lambda q: (x, y), t, 480, 1.5, (("FFF0C0", "FFFFFF"), ("E8CFA0", "A8E08A"), ("8AE8EE", "FFFFFF"), ("FFF2C8", "FFFFFF"))[k], 3.2, (0, 40), 620, 1.0, 240 + k, self.tk[k] + .10, self.tk[k] + .32)
        v_ = t - self.tk[2] - .12
        if 0 < v_ < 3:                                                                    # « toute chose vivante » : des oiseaux quittent le tableau
            for j in range(6):
                poser_libre(img, self.vl[j % 2].texture(t, .17 * j), x + (j - 2.5) * 46 + (j - 2.5) * 92 * v_ - 60 * v_, y - 60 - 270 * v_ - 30 * (j % 3), .95, -1.45 + .16 * (j - 2.5), sat(v_ * 4) * pas(3, 2.2, v_))
        if v_ > 0:
            self.pp.poser(img, t, 1080, 1640, sat(v_ * 2), self.tk[2] - .2, .8)
        if t > self.tk[1]:
            for c_ in (-1, 1):
                self.oe.poser(img, t + (0 if c_ > 0 else .3), x + 330 * c_, 1420, self.tk[1], 1000, 110, .55, 3.6, .34, .95, c_)
        for k, ((mx, my), num) in enumerate(zip(M, (7, 41, 21, 50))):
            on = pas(self.tk[k] - .15, self.tk[k] + .15, t)
            s = 1.0 + .10 * math.exp(-max(t - self.tk[k], 0) * 4) * (t > self.tk[k])
            halo(img, mx, my, 190, "FFE0A0", .10 + .60 * on)
            poser_libre(img, self.ros, mx, my, s, .15 * t * (1 if k % 2 else -1), 1, teinte=(mix(.45, 1.05, on),) * 3)
            Y.ecrire(img, str(num), mx, my + 22, "titre", 66 if num > 9 else 76, IVOIRE, mix(.4, 1, on), 0, .7, 0, ech=s, note=False)
        eclat(img, .78, .44)
        self.po.poser(img, cam, t, .7)
        return img

    def moments(self):
        return [self.tk[0] + .3, self.tk[2] + .3, self.t1 - .5]

    def sons(self):
        return [(tk - .05, "medaillon", dict(k=i)) for i, tk in enumerate(self.tk)] + [(self.tk[3] + .1, "accord_doux", {})]


class Doute(Plan):
    """Le lac immobile d'un côté, les portes qui ne ralentissent jamais de l'autre : les deux passages côte à côte, à la même hauteur et de même taille."""
    debut = "doute:debut-0.45"
    transition = ("fondu", .80)
    etalon = "neutre"
    voile_st = "0C1024"
    force_st = .0
    GAUCHE_, DROITE_ = JourSept, PorteCinquante
    CX_ = (296, 784)

    def preparer(self):
        v = self.v
        self.ta, self.tb, self.tr = v("doute:repose") - .25, v("doute:sans") - .10, v("doute:regardons")
        self.a = self.GAUCHE_(self.v, self.t0 - 6.0, self.t1)
        self.b = self.DROITE_(self.v, self.v(self.DROITE_.debut), self.v("compare:debut-0.45"))
        self.a.preparer()
        self.b.preparer()
        self.lp = lampes_communes()

    def image(self, t):
        A = self.a.image(t)                                                               # le cerf et la rive, ramenés dans la moitié gauche, au-dessus du sol commun
        A = cv2.warpAffine(A, np.float32([[.80, 0, -292], [0, .80, 150]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * .88
        B_ = self.b.monde(self.b.t1 - 3 + (t - self.t0))
        B_ = cv2.warpAffine(B_, np.float32([[.86, 0, 784 - .86 * 540], [0, .86, 740 - .86 * 905]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * 1.12
        img = moitie(np.empty_like(A), A, B_, t)
        for k in range(4):                                                               # la même eau sous les deux passages : mêmes lampes, mêmes ronds
            for x in self.CX_:
                K.ronds_eau(img, x, 1500 + 60 * (k % 2), t, self.t0 + .3 + 1.3 * k, 250, .20, "FFF2D8", .7, 4, 2.6, 1394)
        self.lp.poser(img, Camera(), t, 1390, 420)
        r = pas(self.tr - .1, self.tr + .8, t)                                            # « regardons les mots » : les deux scènes s'effacent un peu, ensemble
        img *= 1 - .24 * r
        eclat(img, .84, .26)
        return img

    def textes(self, img, t):
        for tk, x, ref in ((self.ta, self.CX_[0], "Genèse 2, 2"), (self.tb, self.CX_[1], "Coran 50, 38")):
            a = pas(tk, tk + .35, t)
            if a > .01:
                Y.assombrir(img, x - 70, 293, x + 70, 313, (.20 if x < 540 else .55) * a, "2A1408" if x < 540 else "0A1236", doux=130)
                Y.ecrire(img, ref, x, 308, "corps", 36, IVOIRE, a, .2, .9, 0)

    def moments(self):
        return [self.ta + .6, self.tb + .6, self.t1 - .5]

    def sons(self):
        return [(self.t0, "lac", dict(d=self.t1 - self.t0)), (self.ta, "cloche", {}), (self.tb, "passage", dict(k=3)), (self.tb + .75, "passage", dict(k=4))]


class Hebreu(Plan):
    """Le verbe hébreu s'écrit au calame, de droite à gauche ; à « veut d'abord dire cesser », l'encre devient or."""
    debut = "hebreu:debut-0.45"
    transition = ("page", .90, {})
    etalon = "parchemin"

    def preparer(self):
        v = self.v
        self.th, self.tv, self.tr, self.tc = v("hebreu:verbe") - .30, v("hebreu:verbe"), v("hebreu:reposer"), v("hebreu:veut") + .10      # « cesser » s'affiche dès « veut d'abord dire »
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
        self.base = 985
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
        d = Dessin(W, H)                                                                  # deux rinceaux d'encre qui poussent dans les marges pendant que le mot s'écrit
        O.frise_vegetale(d, 120, 1700, 960, 1700, 62, 6)
        O.frise_vegetale(d, 120, 330, 960, 330, 62, 6)
        self.rin = decoupe(d.alpha(), "C8682A", "8A3E14", bord=("FFE0A8", .5, 3), ombre=(0, 3, 5, .3), relief=.25)
        self.fe = K.Ornements("feuille", 23)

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
        for bande_, sens in (((0, 660), 1), ((1240, H), -1)):                              # le rinceau du haut pousse vers la gauche, celui du bas vers la droite
            q = sat((t - self.th + .2) / 2.6)
            if q > 0:
                tex = self.rin[bande_[0]:bande_[1]].astype(np.float32)
                xx = np.arange(W, dtype=np.float32) / W
                xx = 1 - xx if sens > 0 else xx
                tex = tex * np.clip((q * 1.15 - xx) * 14, 0, 1)[None, :, None]
                N.poser(img, np.ascontiguousarray(tex.astype(np.uint8)), np.float32([[1, 0, 0], [0, 1, bande_[0]]]), .92, (1 + .5 * c3,) * 3)
        self.fe.poser(img, t, 96, 1980, self.th, 2050, 60, .85, 5.2, .34, .95)
        self.fe.poser(img, t + .4, 984, 1980, self.th, 2050, 60, .85, 5.2, .34, .95, -1)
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
        for i, (g, x, oy, gw, gh, S) in enumerate(self.let):                                 # à « cesser », le mot devient or et sème des paillettes
            X, Y_, k = cam.point(x + gw / 2, self.base + oy + gh / 2, 1.0)
            K.trainee(img, lambda q, X=X, Y_=Y_: (X, Y_), t, 330, 1.6, ("E8A030", "FFD070", "C87818"), 4.6, (0, -60), 420, 1.0, 260 + i, self.tc - .15, self.tc + .15, plein=True)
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
        reference(img, t, self.th, "Genèse 2, 2", "Sens du verbe : note de la NET Bible", self.t1 - .1, 4.6, encre=("2E170A", "A8421A"))
    def moments(self):
        return [self.t0 + .8, self.th + .45, self.tr + .1, self.tc + .35]

    def sons(self):
        return [(self.t0 - .1, "parchemin", {}), (self.t0 + .60, "goutte", {})] + [(a, "calame", dict(d=b)) for a, b in zip(self.deb, self.dur)] + [(self.tc - .1, "accord_doux", {})]


class Isaie(Plan):
    """De retour dans la grotte : un long rouleau s'ouvre ; une phrase du livre d'Isaïe s'éclaire."""
    debut = "hebreu:bible-0.10"
    transition = ("fondu", .70)
    etalon = "neutre"
    voile_st = "140A08"

    def preparer(self):
        v = self.v
        self.ti, self.td = v("hebreu:disaie"), v("hebreu:dieu")
        self.fd = G.anneau_roche(-900, -900, 4, 4, 9, "7A5238", "33201A", lisere=None, w=1300, h=2200)
        # le parchemin : colonnes de lignes abstraites
        w, h = 1500, 800
        N.graine(91)
        a, b = N.bruit(w, h, 1, 2, .005, .005, .3, 5, .55, 0, 1.0), N.bruit(w, h, 5, 1, .020, .020, .8, 5, .55)
        N.graine(7)
        d = Dessin(w, h)
        d.c.rectangle(0, 24, w, h - 48)
        d.plein()
        m = d.alpha()
        m = m * np.clip((np.minimum(np.arange(h) - 24, h - 25 - np.arange(h)).astype(np.float32)[:, None] - 7 - 7 * b) / 1.6 + .5, 0, 1)
        t = decoupe(m.astype(np.float32), "EED2A0", "B98A54", y0=0, y1=h, bord=("FFF4D8", .8, 4), ombre=(0, 16, 30, .6), relief=.18, grain=.08)
        f = t.astype(np.float32)
        f[..., :3] = np.minimum(f[..., :3] * (1 + .14 * a + .06 * b)[..., None], f[..., 3:4])
        t = np.clip(f, 0, 255).astype(np.uint8)
        d = Dessin(w, h)
        r = np.random.default_rng(3)
        for c0 in (60, 545, 1030):
            for k in range(14):
                y, x = 92 + 47 * k, c0 + 410
                while x > c0 + 12:
                    l = r.uniform(26, 86)
                    x1 = max(x - l, c0)
                    d.ligne([(x, y + r.uniform(-1, 1)), (x1, y + r.uniform(-1, 1))]).trait(r.uniform(5.2, 7.4))
                    x = x1 - r.uniform(12, 18)
        self.par = O._sur(t, decoupe(d.alpha() * m * .92, "3E2614", "2E1A10", ombre=None, relief=0, grain=0))
        d = Dessin(w, h)                                                                # la ligne qui s'éclaire
        d.c.rectangle(560, 92 + 47 * 6 - 21, 380, 42)
        d.plein()
        self.ligne = flou(d.alpha(), 9)
        # les deux rouleaux
        W_, H_ = 170, 1080
        d = Dessin(W_, H_)
        d.c.rectangle(30, 110, 110, H_ - 220)
        d.plein()
        q = decoupe(d.alpha(), "E4C490", "A87A48", bord=("FFF0CC", .7, 4), ombre=(0, 14, 30, .6), relief=.2)
        g = q.astype(np.float32)
        x = np.arange(W_, dtype=np.float32)
        g[..., :3] = np.minimum(g[..., :3] * (.42 + .78 * np.exp(-((x - 72) / 34) ** 2))[None, :, None], g[..., 3:4])
        q = g.astype(np.uint8)
        d = Dessin(W_, H_)
        for y0, y1 in ((20, 112), (H_ - 112, H_ - 20)):
            d.c.rectangle(66, y0, 38, y1 - y0)
            d.plein()
        for y in (26, H_ - 26):
            d.rond(85, y, 26).plein()
        for y in (112, H_ - 112):
            d.c.rectangle(24, y - 10, 122, 20)
            d.plein()
        self.rl = O._sur(q, decoupe(d.alpha(), "B8743E", "5E3218", bord=("FFE0B0", .7, 4), ombre=(0, 8, 14, .5), relief=.35))
        self.la = G.Lanterne()
        self.sol = bande(1500, 40, 700, 1610, 2.0, 18, 9, 2.0, "colline", "9A6844", "2E1A10", x=540, bord=("FFC88A", .5, 3))
        self.ob = [(G.jarre(440, "B87A4A", "5A321E"), 130, 1650, .92, 0), (G.jarre(520), 292, 1690, .82, 0), (G.jarre(480, "D29A66", "70422A", False), 942, 1680, .95, 0), (G.rouleau(430), 610, 1704, .80, -.03), (G.rouleau(380, "DDBE88", "8E6236"), 742, 1754, .76, .05)]
        self.po = Poussieres(200, 31, (1, .84, .58), 2.3, 100, 1800, (4, -8), (.4, 2.2))

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        poser_libre(img, self.fd, 540, 960, 1.02 + .05 * u, .02)
        o = doux((t - self.t0 + .15) / 1.9)
        larg = int(mix(60, 1180, o))
        x, y = 540, 800
        e = .70 + .02 * u
        c = 750 + int(10 * math.sin(t * .4))
        a, b = max(c - larg // 2, 0), min(c + larg // 2, 1500)
        M = [[e, 0, x + (a - 750) * e], [0, e, y - 400 * e]]
        N.poser(img, np.ascontiguousarray(self.par[:, a:b]), M, 1.0, (1, 1, 1))
        on = pas(self.td - .45, self.td + .25, t)
        for s, xx in ((-1, x + (a - 750) * e), (1, x + (b - 750) * e)):
            poser_libre(img, self.rl, xx, y, .74, .01 * math.sin(t + s), 1)
        self.sol.poser(img, Camera(z=.05 * u))                                             # les jarres et les rouleaux de la grotte, au pied du mur
        for o_, ox, oy, k_, r_ in self.ob:
            o_.poser(img, ox, oy, k_ * (1 + .04 * u), r_)
        f = G.vacille(t)
        bal = .30 + .70 * o                                                                  # la lanterne passe devant les colonnes : de droite à gauche, puis elle revient
        lx, ly = 540 + 320 * bal * math.cos(1.45 * (t - self.t0 - .5)), 720 + 130 * bal * math.sin(1.45 * (t - self.t0 - .5))
        ha, hb = 540 + .62 * (lx - 540), 210 + .30 * (ly - 720)                            # la lanterne, tenue au-dessus du rouleau
        an_ = .16 * math.sin(1.45 * (t - self.t0 - .5) + 1.2)
        K.ombres_lanterne(img, ha, hb + 170, an_, t, .30)
        G.eclairer(img, [(lx, ly, 520, "FFDCA8", 1.12 * f), (540, 740, 760, "FFD49A", .40), (540, 1100, 900, "FFB878", .32), (540, 1650, 620, "FFB070", .42 * f), (ha, hb + 170, 420, "FFD49A", .55 * f), (60, 1560, 700, "5470C0", .22)], (.085, .085, .125))
        if on > 0:
            z = np.zeros((H, W, 3), np.float32)
            q = np.empty(self.ligne.shape + (4,), np.uint8)
            q[..., 3] = 255 * self.ligne
            q[..., :3] = (self.ligne[..., None] * col("FFD070") * 255).astype(np.uint8)
            N.poser(z, q, [[e, 0, x - 750 * e], [0, e, y - 400 * e]], 1.0, (1, 1, 1), 1)
            img += z * (.50 * on)
            K.trainee(img, lambda b_: (mix(x + 190 * e, x - 190 * e, ((b_ - self.td + .45) * .8) % 1.0), y - 26 * e), t, 60, 1.3, ("FFE2A0", "FFFFFF", "FFB850"), 2.8, (0, -60), 70, .95 * on, 271, self.td - .4)      # une lueur lit la phrase, de droite à gauche
        K.trainee(img, lambda q: (540 + .62 * 320 * (.30 + .70 * o) * math.cos(1.45 * (q - self.t0 - .5)), 400), t, 40, 1.4, ("FFD890", "FFB45A"), 2.6, (0, -40), 150, .85, 291)
        self.la.poser(img, ha, hb, .56, an_, t, 1, .8)
        eclat(img, .78, .40)
        self.po.poser(img, Camera(z=.06 * u), t, .9)
        return img

    def textes(self, img, t):
        reference(img, t, self.ti - .25, "Isaïe 40, 28", t1=self.t1 - .1)
    def moments(self):
        return [self.t0 + .8, self.ti + .4, self.td + .7]

    def sons(self):
        return [(self.t0, "parchemin", {}), (self.t0 + .5, "parchemin", {}), (self.t0, "feu", dict(d=self.t1 - self.t0)), (self.td - .3, "accord_doux", {})]


class Jardin(Plan):
    """On rallume la lanterne ; sa lumière découvre un jardin, et un arbre dont un fruit brille plus que les autres : la suite du voyage."""
    debut = "outro:debut-0.50"
    transition = ("fondu", 1.0)
    etalon = "neutre"

    def preparer(self):
        v = self.v
        self.ta, self.ti, self.ts = v("outro:arbre"), v("outro:interdit"), v("outro:arbre") + .25
        self.tl = v("outro:rallume") + .15
        self.dv = max(self.t1 - self.t0, 1)                                            # la caméra avance jusqu'à la dernière image
        self.carton("outro:jardin-0.10", self.t1 + 1, ["Adam et l'arbre", "*interdit*"], etiquette="ÉPISODE 2", taille=104, voile=.40, c_voile="081024")
        self.la = G.Lanterne()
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
        ok = S[(S[:, 1] < 860) & ((S[:, 1] > 712) | (S[:, 0] > 1040))]                    # pas de fruit derrière le titre : on le prendrait pour un signe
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
        m = self.m = 66
        self.px, self.py, self.pp, self.pz = r.uniform(-60, W + 60, m), r.uniform(-200, H, m), r.uniform(0, TAU, m), r.uniform(1.1, 3.2, m)
        n = self.n = 70
        self.lx, self.ly, self.lp, self.lz = r.uniform(0, W, n), r.uniform(760, 1640, n), r.uniform(0, TAU, n), r.uniform(1.0, 4, n)
        self.fl = K.Fleurs(8)
        self.pf = [K.Parterre(self.fl, 20, 1400, (1.75, 2.7), 41, (.34, .52), pente_y=170), K.Parterre(self.fl, 20, 1700, (1.05, 1.4), 43, (.34, .54), pente_y=300)]
        self.to = K.Touffes(26, 1970, (.96, 1.3), 45, "2A4A5A", "0A1428", (90, 300), (.65, 1.05), bord=("A8C0F0", .5, 2.5), etage=130)
        self.pap = K.Papillons(6, 47, (("FFE0B0", "E89A5A"), ("D8C8FF", "7A5AC8"), ("BFF0FF", "4A8AC8")))
        self.fi, self.gn = K.Filantes(69, 1.4, 60, 420), K.Graines(16, 49)
        self.ti_ = (.56, .54, .86)

    def image(self, t):
        v = t - self.t0
        img = self.fd.copy()
        cam = Camera(z=mix(-.20, .22, doux(v / self.dv)), x=mix(-44, 18, doux(v / self.dv)), y=-9 * v, cy=1010)
        self.et.poser(img, cam, t, .9)
        self.fi.poser(img, t, .8)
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
        K.trainee(img, lambda q: (pt[0] + 62 * math.cos(3.4 * q), pt[1] + 62 * math.sin(3.4 * q)), t, 60, 1.4, ("FFD070", "FFF2C0", "FF9A40"), 2.8, (0, 70), 60, pt[2], 281, self.ta)          # le fruit défendu s'entoure d'étincelles
        self.pf[0].poser(img, cam, t, self.tl + .35, 1.2, depuis=292, vague=.0013, teinte=self.ti_)          # la lumière ouvre les fleurs, de proche en proche
        self.gn.poser(img, cam, t, self.tl + .8, .9)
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
        self.pf[1].poser(img, cam, t, self.tl + .7, 1.2, depuis=292, vague=.0013, teinte=(.62, .58, .84))
        self.to.poser(img, cam, t, 1)
        self.pap.poser(img, t, 1020, 1560, .95, self.tl + .9, .85)
        brume(img, 1500, 2050, "5A58B8", .34, t, .012, -.20, 25)
        # avant qu'on rallume : la nuit ; puis la lanterne découvre le jardin
        on = pas(self.tl, self.tl + .55, t)
        j = pas(self.tl + .1, self.tl + 2.2, t)
        lx, ly, ang = 292 + 6 * math.sin(t * .7), 690, .06 * math.sin(t * 1.25) + .10 * math.exp(-max(v, 0) * 1.2) * math.sin(t * 3)
        fx, fy = self.la.flamme(lx, ly, .82, ang)
        if j < 1:
            G.eclairer(img, [(fx, fy, 480 + 700 * j, "FFD9A0", 1.10 * on * (1 - j))], tuple(np.float32((.10, .12, .24)) * (1 - j) + np.float32((1.0, 1.0, 1.0)) * j))
        w1, w2 = .030 * math.sin(t * 1.5), .030 * math.sin(t * 1.3 + 1)
        ga = tuple(np.float32((1, 1, 1)) * mix(.35, 1, j))
        poser_libre(img, self.cadre, -250 - 34 * min(v, 5), -250 - 8 * min(v, 5), .92 + .05 * min(v, 5), w1, .97, ax=0, ay=0, teinte=ga)
        poser_libre(img, self.cadre, W + 260 + 34 * min(v, 5), -300 - 8 * min(v, 5), .92 + .05 * min(v, 5), w2, .97, ax=0, ay=0, sx=-1, teinte=ga)
        d = Dessin(W // 2, H // 2)                                                       # la corde qui la suspend
        d.courbe([(lx / 2 + 6, 0), (lx / 2 + 3 * math.sin(t), ly / 4), (lx / 2, ly / 2)]).trait(1.6)
        m = cv2.resize(d.alpha(), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        img *= 1 - .85 * m
        img += .85 * m * col("6A4A2A") * mix(.4, 1.1, on)
        self.la.poser(img, lx, ly, .82, ang, t, on, 1.0)
        eclat(img, .74, .48)
        return img

    def textes(self, img, t):
        Y.legende(img, t, self.ts - .1, self.t1 + 1, "Traductions : Segond 1910, Hamidullah", "", y=1196, voile=.36, taille=32)
    def moments(self):
        return [self.t0 + .5, self.tl + .7, self.ta + .2, self.ti + .6, self.t1 - .3]

    def sons(self):
        return [(self.tl - .05, "embrase", {}), (self.tl, "feu", dict(d=self.t1 - self.tl)), (self.tl + .6, "jardin", dict(d=self.t1 - self.tl - .6)), (self.ti, "accord", {})]



PLANS = [LivreMonde, Envol, Grotte, Fragment, Souffle, Commencement, Abime, JourUn, SoirMatin, JourDeux, JourTrois, JourQuatre, Enigme1, LampeBasile, SoleilPorte, Plongee, Oiseaux, JourSix, Empreintes, JourSept, RefrainAbsent,
         Desert, Feuillets, Couloir, PorteSept, Trone, NuitPoursuit, AstresSoumis, PorteQuaranteEtUn, Fumee, Reponse, SeptCieux, Enigme2, EtudeDamas, Calcul, PorteVingtEtUn, PorteCinquante,
         CoteACote, Paroles, CheminGenese, CheminCoran, Doute, Hebreu, Isaie, Jardin]


# ================================================================ BANDE-SON
# Demande de Nathan (31/12/2026) : « les effets sonores ne sont pas correctement adaptés ». Donc : de vrais enregistrements, peu à la fois, et chaque son montre ce
# que l'image montre au même instant. Aucun animal avant le cinquième jour, ni cri, ni grillon ; le moment du souffle et le septième jour sont presque nus.
# Le même geste pour les deux textes : mêmes sons pour les deux manuscrits, même signal au début des deux énigmes, même ponctuation, à gauche puis à droite, pour les deux paroles.
_bruit, _lieu = E.bruit, E.lieu
_PAS = (.14, .72, 1.32, 1.96, 2.56, 3.84, 5.66, 6.22)                               # huit pas nets dans l'enregistrement « gravier » ; adoucis, ils sonnent comme du sable


def _porte(p, k, monde=()):
    """Un battant ancien qui s'ouvre ; le monde qui est derrière s'entend dès l'ouverture."""
    cle, deb, v = (("porte", 1.0, .92), ("porte2", .5, 1.0), ("porte", 2.0, .86), ("porte2", 2.2, .94))[k]
    return [_lieu(p, "vent_fort", -18, b=p.to + .8, aigu=700), _bruit(p.to - .10, cle, -7, debut=deb, d=1.30, v=v, att=.06, rel=.5, rev=.30)] + list(monde)


def _pas_dans_le_sable(p):
    out = []
    for i, (tk, x, z, g, c) in enumerate(p.pas_):
        if tk < p.t1 - .15:
            out.append(_bruit(tk - .05, "gravier", -4.0 - .5 * (i // 2), debut=_PAS[(i // 2 * 3 + c) % 8], d=.42, v=(.94, 1.06)[c], aigu=3000, att=.02, rel=.20, largeur=0, pan=(-.35, .35)[c]))
    return out


def _tunnel(p):
    out, k = [], 1
    while p.t0 + k * p.DZ / p.VIT < p.t1 - .3:
        q = p.t0 + (k * p.DZ + .02) / p.VIT
        if q > p.to + .9 and k % 2 == 0:
            out.append(_bruit(q - .55, "passage", -16, v=.80, pan=.45 * (-1) ** (k // 2), rev=.3))
        k += 1
    return out


def _ecoute(p):
    """« Et le septième jour… écoute. » La voix se tait : un pinson chante sa phrase, puis la reprend plus loin."""
    t = p.v("ecoute:fin")
    return [_bruit(t + .22, "pinson", -5, pan=-.25, rev=.22), _bruit(p.v("repos:acheve>") + .02, "pinson2", -16, pan=.55, rev=.40)]


MIXAGE = dict(sons=-12.8, effacement=-10.0, effacement_sons=.85)                  # les sons s'ouvrent dans les silences et s'effacent sous la voix ; un peu plus bas qu'avant : le vieux conteur est grave, un bruit le couvre plus vite
BANDE_SON = {
    # ---- le départ
    "LivreMonde": lambda p: [_lieu(p, "vent_fort", -10, v=1.08, aigu=3200), _bruit(.05, "page2", -9, d=1.25, pan=-.25), _bruit(p.v("hook:dedans>") - .55, "passage", -9, v=.8, rev=.2)],
    "Envol": lambda p: [_lieu(p, "vent_fort", -5, aigu=3500), _lieu(p, "mer", -13, grave=160), _bruit(p.v("question:fin") + .05, "vent_fort", -3, d=2.2, va=(-.7, .7), att=.8, rel=.9, aigu=3500)],
    "Grotte": lambda p: [_lieu(p, "vent_fort", -13, aigu=700, rev=.3), _bruit(p.t0 - .7, "gravier", -8, debut=.1, d=2.3, largeur=0, rev=.25, att=.2, rel=.7), _lieu(p, "feu", -14, a=p.t0 + 1.5),
                         _bruit(p.v("grotte:morte>") - .85, "goutte2", -12, rev=.6, pan=.55), _bruit(p.v("grotte:ans>") - .25, "goutte", -12, rev=.6, pan=-.55)],
    "Fragment": lambda p: [_lieu(p, "vent_fort", -18, aigu=600, rev=.3), _lieu(p, "feu", -11), _bruit(p.t0 + .15, "parchemin2", -7, debut=.2, d=1.2, rev=.2), _bruit(p.th + 1.6, "goutte2", -16, rev=.6, pan=.6),
                           _bruit(p.v("fragment:entre>") - .45, "passage", -12, v=.75, rev=.25)],
    # ---- on souffle la flamme : le souffle seul, puis presque rien
    "Souffle": lambda p: [_lieu(p, "feu", -9, b=p.tc + .10, rel=.15), _bruit(p.tc - .90, "souffle_bougie", -3, rev=.12), _lieu(p, "vent_fort", -20, a=p.tc + .3, aigu=450, att=1.4, rev=.3)],
    "Commencement": lambda p: [_lieu(p, "vent_fort", -8, aigu=1800, v=.85), _bruit(p.tt - .4, "grondement", -12, d=5.0, rel=2.0, rev=.2)],
    "Abime": lambda p: [_lieu(p, "mer", -7, aigu=1500, v=.85), _lieu(p, "vent_fort", -13, v=.85, aigu=1800), _bruit(p.te - .5, "vent_fort", -2, d=3.8, va=(-.8, .8), att=1.4, rel=1.6, aigu=3500)],
    # ---- la lumière : la mer se tait, un temps vide, puis l'air s'ouvre
    "JourUn": lambda p: [_lieu(p, "mer", -10, b=p.tl - .05, aigu=1500, v=.85, rel=1.3), _bruit(p.tp - .42, "goutte", -9, rev=.65), _bruit(p.tl - .12, "vent_fort", -5, d=4.0, att=.30, rel=3.0), _lieu(p, "clapotis", -9, a=p.tl + .1, att=1.2)],
    "SoirMatin": lambda p: [_lieu(p, "clapotis", -9), _lieu(p, "vent_fort", -16), _bruit(p.v("jour1:soir>") - .75, "bois", -17, v=.55, rev=.25), _bruit(p.v("jour1:matin>") - .60, "bois", -17, v=.62, rev=.25)],
    "JourDeux": lambda p: [_lieu(p, "mer", -8, b=p.tb, aigu=2500), _bruit(p.v("jour2:separent>") - .6, "cascade", -6, d=3.4, att=.6, rel=2.2), _bruit(p.v("jour2:separent>") - .3, "grosse_mer", -10, d=3.2, att=.6, rel=1.9), _lieu(p, "clapotis", -10, a=p.tb), _lieu(p, "vent_fort", -12, a=p.tc - .6, att=1.4)],
    "JourTrois": lambda p: [_lieu(p, "ressac", -6, b=p.te + 1.8, rel=1.8), _bruit(p.te - .9, "grondement", -9, debut=1.0, d=4.0, rel=1.6), _bruit(p.te - .25, "eboulis", -10, v=.85, d=2.4, rel=1.4),
                            _bruit(p.tv - .3, "feuillage_monte", -12, debut=1.2, d=3.4, att=.6, rel=1.0), _lieu(p, "vent_feuilles", -10, a=p.tv, att=1.5), _bruit(p.v("jour3:semence>") - .75, "buisson", -12, pan=-.35),
                            _bruit(p.ta - .5, "bois", -14, v=.7, pan=.3), _bruit(p.ta + .3, "feuillage_monte", -10, debut=2.6, d=2.8, att=.6, rel=1.1, pan=.35), _bruit(p.v("jour3:fruits>") + .05, "buisson", -9, v=1.2, pan=-.2)],
    "JourQuatre": lambda p: [_lieu(p, "vent_feuilles", -8), _lieu(p, "clapotis", -13)],                      # ni grillon, ni oiseau : les animaux viennent au cinquième jour
    # ---- première énigme : une lampe
    "Enigme1": lambda p: [_lieu(p, "vent_fort", -20, aigu=800), _bruit(p.td - .5, "passage", -13, v=.8, rev=.3)],
    "LampeBasile": lambda p: [_lieu(p, "vent_fort", -20, aigu=700), _bruit(p.tl - .15, "allumette", -7, rev=.15, grave=250), _lieu(p, "feu", -9, a=p.tl + .05, att=.6)],
    "SoleilPorte": lambda p: [_lieu(p, "vent_fort", -12), _lieu(p, "feu", -17, v=.7), _bruit(p.tp - .5, "passage", -11, v=.7, rev=.3)],
    # ---- la vie
    "Plongee": lambda p: [_lieu(p, "clapotis", -7, b=p.tp + .25, rel=.3), _bruit(p.tp - .50, "plouf", -1, d=1.45, rel=.95), _lieu(p, "eau_profonde", -7, a=p.tp + .25, att=.6), _lieu(p, "bulles", -12, a=p.tp + .6), _bruit(p.v("jour5:toi>") - .30, "passage", -7, v=.42, aigu=650, rev=.3, va=(.6, -.6))],
    "Oiseaux": lambda p: [_bruit(p.t0 - .55, "envol", -11, pan=-.2), _bruit(p.v("jour5:ciel>") - .35, "ailes", -7, pan=.45, d=2.0), _lieu(p, "mouettes", -7, debut=(5.9 - (p.v("jour5:ciel>") + .3 - p.t0 + .5)) % 11.0), _lieu(p, "mer", -9), _lieu(p, "vent_fort", -16)],
    "JourSix": lambda p: [_lieu(p, "cigales", -17), _lieu(p, "vent_fort", -16), _lieu(p, "sabots", -11), _bruit(p.v("jour6:betail>") - .12, "moutons2", -9, d=1.25, rel=.45, pan=-.35), _bruit(p.v("jour6:reptiles>") - .35, "buisson", -6, v=1.25, pan=.45),
                          _bruit(p.v("jour6:terrestres>") - .50, "sabots", -3, v=.55, aigu=600, d=2.2, largeur=.3)],
    "Empreintes": lambda p: [_lieu(p, "vent_fort", -15, aigu=2500)] + _pas_dans_le_sable(p),
    "JourSept": lambda p: [_lieu(p, "clapotis", -14), _lieu(p, "vent_feuilles", -17), _lieu(p, "oiseaux", -12, debut=9.0, largeur=.35)] + _ecoute(p),
    "RefrainAbsent": lambda p: [_lieu(p, "clapotis", -14), _lieu(p, "vent_feuilles", -17), _lieu(p, "oiseaux", -12, debut=15.0, largeur=.35), _bruit(p.v("repos:pas>") + .25, "pinson", -10, pan=.35, rev=.35), _bruit(p.ts - .5, "bois", -18, v=.55, rev=.25)],
    # ---- la traversée
    "Desert": lambda p: [_lieu(p, "vent_fort", -4), _lieu(p, "clochettes", -11, va=(.5, -.5)), _lieu(p, "gravier", -13, aigu=2200)],
    "Feuillets": lambda p: [_lieu(p, "vent_fort", -20, aigu=700), _bruit(p.td - .30, "parchemin", -12, d=1.7, rev=.2), _bruit(p.v("feuillets:parchemin>") - .10, "parchemin2", -9, debut=2.05, d=.9, rev=.2)],
    "Couloir": lambda p: [_lieu(p, "clapotis", -8, aigu=4000), _lieu(p, "vent_fort", -17, aigu=900), _bruit(p.v("portes:porte#2>") - .30, "passage", -9, v=.7, rev=.3)],
    # ---- sourate 7
    "PorteSept": lambda p: _porte(p, 0, [_lieu(p, "vent_fort", -9, a=p.to + .1), _lieu(p, "vent_feuilles", -14, a=p.to + .7)]),
    "Trone": lambda p: [_lieu(p, "vent_fort", -9, v=1.1, aigu=3500)],
    "NuitPoursuit": lambda p: [_lieu(p, "vent_fort", -9), _bruit(p.t0 + .05, "vent_fort", -3, d=2.5, va=(-1, 1), att=.8, rel=1.0), _bruit(p.v("astres:sarreter>") - .1, "passage", -11, v=.75, va=(-.8, .8))],
    "AstresSoumis": lambda p: [_lieu(p, "vent_fort", -18, aigu=900), _lieu(p, "horloge", -14, largeur=.2)],
    # ---- sourate 41
    "PorteQuaranteEtUn": lambda p: _porte(p, 1, [_lieu(p, "vent_fort", -9, a=p.to + .1, aigu=2500), _bruit(p.tt - .4, "grondement", -10, debut=1.0, d=4.2, rel=1.6), _bruit(p.tm - .05, "eboulis", -9, v=.9, d=2.8, rel=1.4),
                                                 _lieu(p, "ruisseau", -8, a=p.tr - .1, att=1.0), _bruit(p.v("coran41:place>") - .9, "feuillage_monte", -9, debut=2.4, d=2.4, att=.6, rel=1.0, pan=.3)]),
    "Fumee": lambda p: [_lieu(p, "vent_fort", -5, v=.85, aigu=2500), _bruit(p.v("appel:gre#2>") - 1.3, "vent_fort", -5, d=3.2, va=(-.6, .6), att=1.2, rel=1.4, aigu=3000)],
    "Reponse": lambda p: [_lieu(p, "vent_fort", -11, v=.85, aigu=2500), _lieu(p, "ruisseau", -12), _bruit(p.v("reponse:obeissants>") - .7, "vent_fort", -6, d=3.4, att=.8, rel=2.2), _lieu(p, "vent_feuilles", -13, a=p.tn, att=1.2)],
    "SeptCieux": lambda p: [_lieu(p, "vent_fort", -14), _lieu(p, "ruisseau", -15)] + [_bruit(p.t7 - .12 + .13 * i, "page", -16, debut=.22, d=.26, v=.78 + .07 * i, att=.02, rel=.12, pan=.4 * (-1) ** i, rev=.25) for i in range(7)]
    + [_bruit(p.v("cieux:lampes>") - .45 + .26 * i, "allumette", -11, grave=300, d=1.0, pan=(-.5, .5, 0)[i], rev=.3) for i in range(3)],
    # ---- seconde énigme : des lampes (même signal que la première)
    "Enigme2": lambda p: [_lieu(p, "clapotis", -14, aigu=3000)] + [_bruit(tk - .12, "allumette", -12, grave=300, d=1.2, pan=q, rev=.25) for tk, q in zip(p.tk, (-.5, 0, .5))],
    "EtudeDamas": lambda p: [_lieu(p, "feu", -17), _bruit(p.t0 + .05, "parchemin2", -12, debut=.2, d=.9), _lieu(p, "plume", -5, a=p.t0 + .5, att=.2, rel=.5, largeur=0)],
    "Calcul": lambda p: [_lieu(p, "clapotis", -12, aigu=3000), _bruit(p.tp - .3, "passage", -13, v=.8, rev=.3)],
    # ---- sourate 21
    "PorteVingtEtUn": lambda p: _porte(p, 2, [_lieu(p, "vent_fort", -12, a=p.to + .1, aigu=1200), _bruit(p.ts - .5, "grondement", -10, debut=1.0, d=4.4, rel=1.8), _bruit(p.ts + .1, "eboulis", -9, v=.85, d=3.0, rel=1.6),
                                              _lieu(p, "pluie", -9, a=p.te - .3, att=1.0), _lieu(p, "ruisseau", -13, a=p.te), _bruit(p.v("coran21:vivante>") - .8, "feuillage_monte", -9, debut=2.4, d=2.4, att=.6, rel=1.0), _lieu(p, "oiseaux", -8, a=p.tv - .1, debut=(5.45 - (p.v("coran21:vivante>") + .1 - p.tv + .1)) % 21.0, largeur=.35)]),
    # ---- sourate 50
    "PorteCinquante": lambda p: _porte(p, 3, [_lieu(p, "vent_fort", -10, a=p.to + .1, aigu=2500)] + _tunnel(p)),
    # ---- les deux livres
    "CoteACote": lambda p: [_lieu(p, "vent_fort", -15, aigu=2500), _bruit(p.t0 - .45, "page", -9, pan=-.45), _bruit(p.t0 - .05, "page", -10, v=.93, pan=.45), _bruit(p.v("compare:cote#2>") - .15, "page", -7, v=1.05, d=.8, pan=-.45), _bruit(p.v("compare:suffit>") + .02, "page", -8, v=.98, pan=.45)],
    "Paroles": lambda p: [_lieu(p, "vent_fort", -20, aigu=800), _bruit(p.v("soit:soit>") - .45, "passage", -14, v=.75, pan=-.6, rev=.35), _bruit(p.v("soit:sois>") - .45, "passage", -14, v=.75, pan=.6, rev=.35)],
    # la Genèse avance comme un calendrier : on tourne six feuilles, puis l'eau calme du repos
    "CheminGenese": lambda p: [_bruit(p.quand(k) - .15, "page", -11, debut=.10, d=.55, v=.95 + .03 * k, att=.03, rel=.25, pan=(-.4, 0, .4)[k % 3]) for k in range(6)] + [_bruit(p.quand(4) + .10, "ailes", -13, d=1.7, pan=.25), _lieu(p, "clapotis", -11, a=p.tr - .3, att=.7)],
    # le Coran revient et ajoute : chaque porte rend un son de son monde, et les sons s'additionnent
    "CheminCoran": lambda p: [_lieu(p, "vent_fort", -11, a=p.tk[0] - .3, att=.6), _bruit(p.tk[1] - .2, "eboulis", -13, v=.9, d=2.2, rel=1.2, pan=.3), _lieu(p, "ruisseau", -12, a=p.tk[2] - .2, att=.5), _bruit(p.tk[2] + .22, "ailes", -13, d=1.7, pan=-.25), _bruit(p.v("chemin:detail>") - .5, "passage", -11, v=.8, pan=.3, rev=.3)],
    "Doute": lambda p: [_lieu(p, "clapotis", -7, pan=-.75), _lieu(p, "vent_fort", -8, pan=.75, aigu=2500)],
    "Hebreu": lambda p: [_lieu(p, "vent_feuilles", -17), _bruit(p.t0 + .45, "goutte", -14, rev=.2)] + [_bruit(a - .03, "plume", -4, debut=(1.24, 3.04, 4.28, 6.88)[i % 4], d=b + .10, att=.03, rel=.12, largeur=0, pan=.2) for i, (a, b) in enumerate(zip(p.deb, p.dur))],
    "Isaie": lambda p: [_lieu(p, "feu", -15), _lieu(p, "vent_fort", -20, aigu=700), _bruit(p.t0 + .05, "parchemin", -4, d=2.2, rev=.2)],
    # ---- on rallume la lanterne : le jardin s'éveille
    "Jardin": lambda p: [_bruit(p.tl - .15, "allumette", -3, rev=.12, grave=200), _lieu(p, "feu", -13, a=p.tl + .05, b=p.t1, att=.6), _lieu(p, "grillons", -11, a=p.tl + .6, b=p.t1, att=1.8), _lieu(p, "vent_feuilles", -13, a=p.tl + .8, b=p.t1, att=1.5),
                         _bruit(p.tl + 1.9, "grince", -17, v=1.2, pan=-.3)],
}

# ================================================================ MUSIQUE
# Un vrai orchestre de chambre (film/orchestre.py), des accords longs. Mêmes harmonies et mêmes instruments pour les scènes jumelles : les deux manuscrits, les deux énigmes, les deux réponses.
# Le refrain du soir et du matin a son air (flûte et harpe) : il revient à la fin de chaque jour, et le septième jour il manque, au moment où la voix le fait remarquer.
ORCHESTRE = True
_FIN_JOUR = [("%s:fin-0.05" % b, "%s:fin+1.70" % b, ["D"], "refrain", 1.0) for b in ("jour2", "jour3", "jour4", "jour5", "humain")]
_ENIGMES = [("%s:debut-0.55" % b, "%s:debut+2.5" % b, ["Dm"], "question", 1.0) for b in ("enigme1", "enigme2")]           # le même signal pour les deux énigmes
_PAROLES = [("soit:%s>-0.10" % m, "soit:%s>+2.5" % m, ["D"], "signal", .9) for m in ("soit", "sois")]                          # la même ponctuation pour les deux paroles
MUSIQUE = [("0", "question:debut-0.3", ["Dm", "Bb"], "ample", 1.0), ("question:debut-0.3", "grotte:debut-0.4", ["F", "C"], "elan", .95),
           ("grotte:debut-0.4", "fragment:debut-0.4", ["Dm", "Gm"], "tension", .80), ("fragment:debut-0.4", "souffle:soufflela-0.1", ["Bb", "F", "Gm", "A7"], "calme", .95, dict(fin=.5)),
           ("abime:des-0.3", "abime:fin+0.5", ["Dm", "Dsus"], "tension", .55, dict(fin=.8)),
           ("parole:soit+0.50", "jour1:et#2-0.2", ["D", "G"], "ample", 1.0), ("jour1:et#2-0.2", "jour1:soir-0.25", ["Bm", "G"], "calme", .85), ("jour1:soir-0.25", "jour2:debut-0.4", ["D"], "calme", .85), ("jour1:soir-0.15", "jour1:matin+1.2", ["D"], "refrain", 1.0, dict(matin="jour1:matin-0.10")),
           ("jour2:debut-0.4", "jour2:autres-0.2", ["Em", "Bm"], "tension", .80), ("jour2:autres-0.2", "jour3:debut-0.3", ["G", "D"], "ample", .95),
           ("jour3:debut-0.3", "jour3:verdure-0.3", ["Em", "G"], "calme", .90), ("jour3:verdure-0.3", "jour4:debut-0.3", ["G", "Bm", "D"], "elan", .95),
           ("jour4:debut-0.3", "jour4:nuit-0.3", ["G", "Bm"], "ample", 1.0), ("jour4:nuit-0.3", "enigme1:debut-0.5", ["Em", "D"], "calme", .95),
           ("enigme1:debut-0.5", "lampe:debut-0.4", ["Dm", "Bb", "Gm", "A7"], "corde", .90), ("lampe:debut-0.4", "lampe:pour-0.3", ["Gm", "Dm"], "calme", .90), ("lampe:pour-0.3", "jour5:debut-0.4", ["Bb", "D"], "ample", .95),
           ("jour5:debut-0.4", "jour5:lahaut-0.3", ["Em", "G", "Bm"], "corde", 1.0), ("jour5:lahaut-0.3", "jour6:debut-0.3", ["G", "D"], "elan", 1.0),
           ("jour6:debut-0.3", "humain:debut-0.3", ["G", "Em"], "elan", .95), ("humain:debut-0.3", "humain:fin+1.2", ["Bm", "G", "D"], "calme", .95),
           ("repos:debut-0.2", "repos:cette-0.3", ["G", "D"], "calme", .65),
           ("desert:debut-0.5", "feuillets:debut-0.4", ["Dm", "Bb", "C"], "elan", 1.0), ("feuillets:debut-0.4", "portes:debut-0.4", ["Bb", "F", "Gm"], "calme", .95), ("portes:debut-0.4", "coran7:debut-0.4", ["Dm", "C", "Bb"], "corde", 1.0),
           ("coran7:debut-0.4", "coran7:dieu-0.3", ["Dm"], "tension", .80), ("coran7:dieu-0.3", "astres:debut-0.4", ["F", "C", "Dsus"], "ample", 1.0), ("astres:debut-0.4", "coran41:debut-0.4", ["Bb", "C", "Dm"], "elan", .95),
           ("coran41:debut-0.4", "coran41:la-0.3", ["Gm"], "tension", .80), ("coran41:la-0.3", "fumee:debut-0.4", ["Dm", "Bb", "F"], "ample", .95), ("fumee:debut-0.4", "appel:debut-0.3", ["Gm"], "tension", .75),
           ("appel:debut-0.3", "reponse:debut-0.3", ["Gm", "A7"], "calme", .90), ("reponse:debut-0.3", "cieux:debut-0.4", ["Bb", "F"], "ample", 1.0), ("cieux:debut-0.4", "enigme2:debut-0.5", ["Bb", "C", "D"], "ample", 1.0),
           ("enigme2:debut-0.5", "calcul:debut-0.4", ["Dm", "Bb", "Gm", "A7"], "corde", .90), ("calcul:debut-0.4", "calcul:pour-0.3", ["Gm", "Dm"], "calme", .90), ("calcul:pour-0.3", "coran21:debut-0.4", ["Bb", "D"], "ample", .95),
           ("coran21:debut-0.4", "coran21:dieu-0.3", ["Gm", "Dm"], "tension", .80), ("coran21:dieu-0.3", "coran50:debut-0.4", ["F", "C", "D"], "elan", .95), ("coran50:debut-0.4", "compare:debut-0.4", ["Bb", "C", "F"], "corde", 1.0),
           ("compare:debut-0.4", "soit:debut-0.3", ["Dm", "Bb", "F", "C"], "calme", 1.0), ("soit:debut-0.3", "chemin:debut-0.4", ["D", "G"], "calme", .80),
           ("chemin:debut-0.4", "chemin:le#3-0.3", ["Bm", "G", "D"], "corde", .95), ("chemin:le#3-0.3", "doute:debut-0.4", ["Bb", "C", "Dm"], "corde", .95),
           ("doute:debut-0.4", "hebreu:debut-0.4", ["Gm", "A7"], "tension", .75), ("hebreu:debut-0.4", "outro:debut-0.5", ["Dsus", "Gm", "Dm"], "calme", .90),
           ("outro:rallume+0.1", "outro:et-0.2", ["Bb", "C"], "ample", 1.0), ("outro:et-0.2", "fin", ["Gm", "Dm"], "calme", 1.0)] + _FIN_JOUR + _ENIGMES + _PAROLES
