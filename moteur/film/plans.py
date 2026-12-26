# -*- coding: utf-8 -*-
"""Modèles de plans : une classe de film.py hérite d'un modèle et remplit ses attributs. Tout se cale sur la voix (repères
« bloc:mot », voir montage.Voix). Un modèle se complète avec ses crochets (derriere, milieu, devant) pour dessiner ce qui
n'existe pas encore. Exemple complet de plans entièrement sur mesure : series/textes/ep01/film.py.

  Paysage       décor en profondeur, heure du jour qui change sur un mot, eau, animaux, objets, météo
  FaceAFace     écran partagé : deux Paysage côte à côte, points communs reliés
  LivreOuvert   le livre s'ouvre, la caméra plonge dans la page (texte réel fourni, jamais inventé)
  PorteEtoilee  réseau d'étoiles, médaillon de la sourate, porte qui s'ouvre sur la lumière
  Medaillons    constellation de sourates reliées par un fil
  Arcades       travelling le long d'arches ; dans chaque arche, une scène (un Paysage)
  Passages      les passages déjà lus reprennent vie dans 2 à 4 arches étoilées ; le titre dit ce qu'ils ne mentionnent pas
  MotAncien     un mot hébreu, arabe ou grec s'écrit au calame, ses sens s'affichent côte à côte (aucun n'est barré)
  Carte         carte en relief de papier, lieux et trajet qui se tracent
  Prochain      annonce du prochain épisode (un Paysage)

RÈGLE ABSOLUE : ni Dieu, ni prophète, ni ange, ni silhouette humaine, ni visage."""
import math

import cv2
import numpy as np

from . import cartes as K
from . import decors as D
from . import faune as F
from . import nature as V
from . import noyau as N
from . import objets as B
from . import objets3d as T
from . import ornement as O
from . import typo as Y
from .base import (CX, H, IVOIRE, OR, OR_CLAIR, TAU, TURQUOISE, W, Calque, Camera, Dessin, Etoiles, Poussieres, brume, cles, col, decoupe, degrade, doux, eclat, floutex,
                   fond, halo, image8, melange, mix, papier, pas, poser_libre, rayons_dieu, rebond, ressort, sat, sortie, vers8)
from .montage import Plan

# ciel (haut -> bas), relief lointain et proche (haut, bas), lumière, brume, étoiles, eau (fond, reflets), voile des textes, teinte des objets
HEURES = {
    "aube": dict(ciel=[(0, "6A4A7A"), (.22, "C87A7A"), (.42, "FFC08A"), (.55, "FFEBC4"), (1, "E0B48A")], loin=("D8A088", "A87070"), pres=("5E3A40", "2A1820"), halo="FFD79A", brume="FFE0B8", nuage=("FFE8D0", "D89888"),
                 etoiles=0, eau=("5A4A5E", "FFE0B0"), voile="3A1A1C", objet=(1, .88, .80), etalon="genese"),
    "jour": dict(ciel=[(0, "3E86C8"), (.25, "7EBCE4"), (.45, "CDE8F2"), (.55, "FFF6DC"), (1, "A8CCD0")], loin=("A8C0C8", "7E9CA8"), pres=("4E7A4A", "1E3E30"), halo="FFF0C0", brume="FFFFFF", nuage=("FFFFFF", "B8C8DC"),
                 etoiles=0, eau=("2E6A88", "FFF4D0"), voile="12304A", objet=(1, 1, 1), etalon="neutre"),
    "jardin": dict(ciel=[(0, "4E9AC0"), (.25, "9AD0D0"), (.45, "E0F0C8"), (.55, "FFF6D0"), (1, "B8D0A0")], loin=("9EC49A", "6E9C78"), pres=("3E7A48", "143A2C"), halo="FFF2B8", brume="F4FFD8", nuage=("FFFFFF", "C0D8D0"),
                   etoiles=0, eau=("2A6A68", "FFF6CC"), voile="123A34", objet=(1, 1, .96), etalon="neutre"),
    "desert": dict(ciel=[(0, "5E9CC0"), (.25, "B8D0C8"), (.45, "FFE9BE"), (.55, "FFF4D4"), (1, "F0C890")], loin=("E8B880", "C88E5C"), pres=("B87444", "6A3C24"), halo="FFE8B0", brume="FFE8C0", nuage=("FFF6E4", "E0C8A8"),
                   etoiles=0, eau=("3A7A80", "FFF0C8"), voile="4A2A14", objet=(1, .95, .86), etalon="genese"),
    "couchant": dict(ciel=[(0, "7A3A4A"), (.20, "D8684A"), (.40, "FFAE62"), (.53, "FFE6A8"), (1, "F0B070")], loin=("D88A5A", "A05C44"), pres=("5A2A22", "1E0E10"), halo="FFC870", brume="FFD090", nuage=("FFD8A0", "C8604A"),
                     etoiles=0, eau=("6A3428", "FFE0A0"), voile="3A1408", objet=(1, .80, .64), etalon="genese"),
    "crepuscule": dict(ciel=[(0, "141A48"), (.28, "3A3A86"), (.46, "9A5A9A"), (.58, "F08A8A"), (1, "6A4A78")], loin=("7A5A9C", "4A3A78"), pres=("26304E", "0C1226"), halo="FFB090", brume="C890C0", nuage=("A080C0", "50407C"),
                       etoiles=.55, eau=("1E2248", "FFB8A8"), voile="0C1030", objet=(.62, .60, .86), etalon="neutre"),
    "nuit": dict(ciel=[(0, "050A22"), (.30, "0E1A48"), (.52, "2A4C90"), (1, "14204A")], loin=("3A5490", "22346A"), pres=("16284C", "070E22"), halo="A8C4FF", brume="5A78B8", nuage=("4A5C98", "1E2A58"),
                 etoiles=1, eau=("070C22", "C0D4FF"), voile="040A24", objet=(.48, .58, .90), etalon="coran"),
    "orage": dict(ciel=[(0, "161C2C"), (.30, "33405A"), (.52, "6A7C94"), (1, "2C3648")], loin=("56667E", "3A4860"), pres=("222C3C", "0C1018"), halo="B8C8E8", brume="8898B0", nuage=("5A6880", "262E40"),
                  etoiles=0, eau=("141E2C", "C8D8F0"), voile="0A101C", objet=(.60, .66, .80), etalon="neutre"),
    "feu": dict(ciel=[(0, "120810"), (.30, "3A1218"), (.50, "A03A1E"), (.58, "FF8A3A"), (1, "4A1A14")], loin=("7A3022", "3E1614"), pres=("241012", "0A0406"), halo="FF8A3A", brume="C85A30", nuage=("7A2A20", "2A0E12"),
                etoiles=0, eau=("1A0A0C", "FF9A50"), voile="1A0808", objet=(1.0, .66, .50), etalon="genese"),
    "turquoise": dict(ciel=[(0, "040A2A"), (.28, "0E2E6A"), (.46, "1E6C9C"), (.58, "8ADCE8"), (1, "1C5A84")], loin=("4A9CB8", "245A84"), pres=("123A58", "06142A"), halo="A8F4F4", brume="8ADCE8", nuage=("5AA8C4", "1E4A78"),
                      etoiles=.7, eau=("0A2444", "C0FAFF"), voile="040A24", objet=(.55, .78, .92), etalon="coran"),
}
AMBIANCES = {"jour": "savane", "jardin": "savane", "aube": "savane", "desert": "vent", "couchant": "savane", "crepuscule": "jardin", "nuit": "jardin", "orage": "vent", "feu": "vent", "turquoise": "vent"}


def bande(w, tete, corps, base, z, *a, x=CX, **k):
    """Relief prêt à poser : calque dont la crête moyenne tombe à y = base."""
    t, y = D.colline(int(w), int(tete), int(corps), *a, **k)
    c = Calque(t, x, base, z, ax=.5, ay=tete / t.shape[0])
    c.crete = y
    return c


def _planter(d, y, x, genre, h, g):
    i = int(min(max(x, 0), len(y) - 1))
    if genre == "palmier":
        V.palmier(d, x, y[i], h, g)
    elif genre == "buisson":
        V.buisson(d, x, y[i], h * .5, g)
    elif genre == "fougere":
        V.fougere(d, x, y[i] + 16, h, .1 if g % 2 else -.1, g)
    elif genre == "rocher":
        V.rocher(d, x, y[i] - h * .2, h * .5, g)
    else:                                                                           # chene, olivier, acacia, cypres, pin, mort
        V.arbre(d, x, y[i], h, g, genre)


class Paysage(Plan):
    """Décor en profondeur."""
    heure = "couchant"                                  # nom de HEURES, ou suite [("crepuscule", 0), ("nuit", "bloc:mot"), …]
    astre = ()                                          # ("soleil" ou "lune", x, y[, x final, y final]) ou liste
    nuages = 3
    relief = ()                                         # dict(z, y[, genre, amp, plantes=[(espèce, x écran, hauteur)], herbe, couleurs]) du plus loin au plus proche
    eau = None                                          # dict(y[, z, agitation])
    objets = ()                                         # (nom dans objets.py, arguments, x, y, z[, options]) — options : quand, entree, flotte, lueur, feu, ech, rot, va
    animaux = ()                                        # (espèce de faune.py, hauteur, x, y, z[, dict(phase, sens, marche)])
    oiseaux = 0
    meteo = ()                                          # genres de objets.Meteo, ou (genre, force, repère de début)
    eclairs = ()                                        # repères
    premier = "fougeres"                                # fougeres, herbes, rochers, palmes ou None
    travelling = dict(x=(-40, 60), y=(10, -14), z=(0, .16), rot=(0, 0))
    rayons = .5
    cote = None                                         # "bible" (or) ou "coran" (turquoise) : couleur et étiquette des titres
    titres = ()                                         # (début, fin ou None, [lignes], options du carton)
    bruits = ()                                         # (repère, nom dans son.BRUITS, paramètres)
    ambiance = True

    # ------------------------------------------------ préparation
    def preparer(self):
        h = [(self.heure, 0)] if isinstance(self.heure, str) else list(self.heure)
        self.ph = [HEURES[n] for n, _ in h]
        self.th = [self.t0 - 9 if q == 0 else self.v(q) for _, q in h]
        self.etalon, self.voile_st = self.ph[0]["etalon"], self.ph[0]["voile"]
        self.poser_titres()
        a = self.astre
        self.as_ = [a] if a and isinstance(a[0], str) else list(a)
        self.asT = [D.soleil(118) if q[0] == "soleil" else D.lune(92) for q in self.as_]
        self.et = Etoiles(760, 11, -160, 1300) if any(p["etoiles"] for p in self.ph) else None
        g = np.random.default_rng(abs(hash(self.nom)) % 9999 if False else sum(map(ord, self.nom)))
        self.nu = []
        for k in range(self.nuages):
            L, hh, x, y = g.uniform(520, 900), g.uniform(80, 140), g.uniform(0, W), 330 + 520 * (k + .5) / max(self.nuages, 1)
            self.nu.append([Calque(D.banc_nuages(L, hh, *p["nuage"], 20 + k), x, y, 7 + 1.5 * k) for p in self.ph])
        tr = {**Paysage.travelling, **self.travelling}
        self.tr = tr
        mx = max(abs(tr["x"][0]), abs(tr["x"][1]))
        self.rl = []
        for i, r in enumerate(self.relief):
            self.rl.append((r["z"], [self._relief(r, p, mx, i) for p in self.ph]))
        self.ob = []
        for q in self.objets:
            nom, arg, x, y, z = q[:5]
            o = dict(quand=None, entree="pousse", flotte=0, lueur=None, feu=None, ech=1.0, rot=0.0, va=(0, 0), teinte=None, op=1.0)
            o.update(q[5] if len(q) > 5 else {})
            f = nom if callable(nom) else (B.Serpent if nom == "serpent" else getattr(B, nom))
            o["t"] = self.v(o["quand"]) if o["quand"] is not None else None
            self.ob.append((f(**arg), x, y, z, o))
        self.an = []
        for q in self.animaux:
            e, hh, x, y, z = q[:5]
            o = dict(phase=.13 * len(self.an), sens=1, marche=1)
            o.update(q[5] if len(q) > 5 else {})
            p = self.ph[0]
            k = self._prof(z)
            c0, c1 = melange(p["pres"][0], p["loin"][0], k * .8), melange(p["pres"][1], p["loin"][1], k * .8)
            self.an.append((F.Animal(e, hh, tuple(np.clip(np.float32(c0) * 1.12, 0, 1)), c1, bord=(p["halo"], .55, 3), fond=p["brume"], marche=o["marche"]), x, y, z, o))
        if self.oiseaux:
            p = self.ph[0]
            self.oi = F.Vol(52, melange(p["pres"][0], p["loin"][1], .35), p["pres"][1], vitesse=1.8)
            self.vo = [(-70 * abs(k - self.oiseaux // 2) + g.uniform(-14, 14), 34 * (k - self.oiseaux // 2) + g.uniform(-8, 8), g.uniform(0, 1)) for k in range(self.oiseaux)]
        self.me = []
        for q in ((self.meteo,) if isinstance(self.meteo, str) else self.meteo):
            n, f, d = (q, 1.0, None) if isinstance(q, str) else (tuple(q) + (1.0, None))[:3]
            self.me.append((B.Meteo(n, graine=3 + len(self.me)), f, None if d is None else self.v(d), n))
        self.ec = [self.v(q) for q in self.eclairs]
        self.pp = [self._premier(p) for p in self.ph] if self.premier else None
        self.po = Poussieres(130, 7, tuple(col(self.ph[0]["halo"])), 2.4, 0, H, (8, -10))
        self.decor()

    def decor(self):
        """Crochet : textures supplémentaires de l'épisode."""

    def poser_titres(self):
        acc = {"bible": OR, "coran": TURQUOISE}.get(self.cote, OR)
        for k, q in enumerate(self.titres):
            a, b, lignes = q[:3]
            o = dict(taille=92, voile=.40, c_voile=self.voile_st, accent=acc, etiquette={"bible": "LA BIBLE", "coran": "LE CORAN"}.get(self.cote, ""))
            o.update(q[3] if len(q) > 3 else {})
            suivant = self.titres[k + 1][0] if k + 1 < len(self.titres) else None
            self.carton(a, b if b is not None else (self.v(suivant) - .12 if suivant is not None else self.t1 + .1), lignes, **o)

    @staticmethod
    def _prof(z):
        return sat((z - 1.0) / 9.0) ** .85

    def _relief(self, r, p, mx, i):
        z, y = r["z"], r["y"]
        k = self._prof(z)
        c0, c1 = r.get("couleurs") or (melange(p["pres"][0], p["loin"][0], k), melange(p["pres"][1], p["loin"][1], k))
        amp, pl = r.get("amp", 24 if r.get("genre", "colline") != "montagne" else 80), r.get("plantes", ())
        w = 1360 + 2 * mx / z + 260
        tete = max([q[2] * (1.35 if q[0] != "fougere" else 1.1) for q in pl], default=0) + amp * 2 + 60
        dx = w / 2 - CX

        def planter(d, yy):
            for n, q in enumerate(pl):
                _planter(d, yy, q[1] + dx, q[0], q[2], q[3] if len(q) > 3 else 3 * n + i + 2)
        herbe = r.get("herbe")
        herbe = (herbe, (10, 34) if z > 2 else (22, 76), 5 + i) if isinstance(herbe, int) else herbe
        return bande(w, tete, max(H - y + 260, 420), y, z, amp, r.get("graine", 31 + 7 * i), r.get("freq", 2.4), r.get("genre", "colline"), c0, c1, planter if pl else None, herbe,
                     bord=(p["halo"], .55, 3), x=CX)

    def _premier(self, p):
        c = (melange(p["pres"][0], p["pres"][1], .45), melange(p["pres"][1], "000000", .35))
        g = self.premier
        pl = {"fougeres": (("fougere", 60, 420), ("fougere", 980, 460), ("fougere", 520, 200)), "herbes": (), "rochers": (("rocher", 90, 300), ("rocher", 1000, 340)), "palmes": (("palmier", 30, 620), ("palmier", 1060, 700))}[g]
        r = dict(z=.94, y=1668, amp=20, couleurs=c, plantes=pl, herbe=(1300, (40, 150) if g == "herbes" else (28, 110), 9), graine=77)
        b = self._relief(r, p, max(abs(self.tr["x"][0]), abs(self.tr["x"][1])), 9)
        b.tex = floutex(b.tex, 2.0)
        b.ay = (b.ay * (b.tex.shape[0] - 2 * (int(2.0 * 2.5) + 2)) + int(2.0 * 2.5) + 2) / b.tex.shape[0]
        return b

    # ------------------------------------------------ image
    def _heure(self, t):
        k = max(i for i, q in enumerate(self.th) if q <= t + 1e-6)
        if k == 0:
            return 0, 0, 0.0
        v = pas(self.th[k], self.th[k] + 1.1, t)
        return (k - 1, k, v) if v < 1 else (k, k, 0.0)

    def camera(self, t):
        u = doux(self.u(t)) * .5 + self.u(t) * .5
        q = self.tr
        return Camera(x=mix(*q["x"], u), y=mix(*q["y"], u), z=mix(*q["z"], u), rot=mix(*q["rot"], u) + .004 * math.sin(t * .7))

    def derriere(self, img, cam, t):
        """Crochet : juste devant le ciel et les reliefs lointains."""

    def milieu(self, img, cam, t):
        """Crochet : entre le décor et le premier plan."""

    def devant(self, img, cam, t):
        """Crochet : tout devant."""

    def image(self, t):
        a, b, v = self._heure(t)
        P, Q = self.ph[a], self.ph[b]
        m = (lambda k: melange(P[k], Q[k], v)) if v else (lambda k: col(P[k]))
        ciel = cles([(0, P["ciel"]), (1, Q["ciel"])], v) if v else P["ciel"]
        img = fond(ciel)
        cam = self.camera(t)
        u, w = self.u(t), t - self.t0
        e = mix(P["etoiles"], Q["etoiles"], v)
        if self.et is not None and e > 0:
            self.et.poser(img, cam, t, e)
        def nues(ks):
            for k in ks:
                n = self.nu[k]
                dx = (30 + 12 * k) * w * (1 if k % 2 else -1)
                n[a].poser(img, cam, dx)
                if v:
                    n[b].poser(img, cam, dx, op=v)
        nues(range(self.nuages - 1, 0, -1))                                         # un seul banc passe devant l'astre
        lum = None
        for q, tex in zip(self.as_, self.asT):
            x0, y0 = q[1:3]
            x1, y1 = q[3:5] if len(q) > 3 else (x0, y0)
            x, y = mix(x0, x1, doux(u)), mix(y0, y1, doux(u))
            c = "FFD890" if q[0] == "soleil" else "B8CCFF"
            halo(img, x, y, 560, c if q[0] == "lune" else m("halo"), .75)
            halo(img, x, y, 190, "FFFBE8" if q[0] == "soleil" else "E8F0FF", .9 if q[0] == "soleil" else .5)
            poser_libre(img, tex, x, y, 1, .18 * t if q[0] == "soleil" else -.2)
            if lum is None or q[0] == "soleil":
                lum = (x, y)
        if lum is None:
            halo(img, 560, 960, 620, m("halo"), .55)
        nues(range(min(self.nuages, 1)))
        self.derriere(img, cam, t)
        I = [(z, 0, lambda c=c: self._couche(img, cam, c, a, b, v)) for z, c in self.rl]
        if self.eau:
            ze = self.eau.get("z", 4.0)
            I.append((ze, 1, lambda: self._mer(img, cam, t, ciel, lum, m, ze)))
        I += [(q[3], 2, lambda q=q: self._objet(img, cam, t, q, P, Q, v)) for q in self.ob]
        I += [(q[3], 3, lambda q=q: self._bete(img, cam, t, q)) for q in self.an]
        if self.oiseaux:
            I.append((6.0, 4, lambda: self._vol(img, cam, t)))
        brumes = [(4.6, 860, 1130, .46, 1), (2.6, 960, 1250, .30, 3)]
        I += [(z, 5, lambda q=q: brume(img, q[1], q[2], m("brume"), q[3], t, .009, .06, q[4])) for q in brumes for z in (q[0],)]
        if self.rayons and lum:
            I.append((2.0, 6, lambda: rayons_dieu(img, lum[0], lum[1], self.rayons, tuple(m("halo")), .84, .94, 46, .972)))
        for _, _, f in sorted(I, key=lambda q: (-q[0], q[1])):
            f()
        self.milieu(img, cam, t)
        if self.pp:
            dx = 7 * math.sin(t * 1.3)
            self.pp[a].poser(img, cam, dx)
            if v:
                self.pp[b].poser(img, cam, dx, op=v)
        for tk in self.ec:
            B.eclair(img, 300 + 480 * ((tk * 7.3) % 1), -20, 980, t, tk, int(tk * 10))
        for o, f, d, n in self.me:
            o.poser(img, t, f * (1 if d is None else pas(d, d + .5, t)), dx=-cam.x)
        self.devant(img, cam, t)
        eclat(img, .82, .42)
        self.po.poser(img, cam, t, .8)
        return img

    def _couche(self, img, cam, c, a, b, v):
        c[a].poser(img, cam)
        if v:
            c[b].poser(img, cam, op=v)

    def _mer(self, img, cam, t, ciel, lum, m, z):
        y = cam.point(0, self.eau["y"], z)[1]
        c = degrade([(0, ciel[3][1]), (.35, ciel[2][1]), (.7, ciel[1][1]), (1, ciel[0][1])], 40)
        f, l = (melange(self.ph[0]["eau"][i], self.ph[-1]["eau"][i], 0 if len(self.ph) == 1 else pas(self.th[-1], self.th[-1] + 1.1, t)) for i in (0, 1))
        N.eau(img, y, c, t * 1.2, lum[0] if lum else 560, reflet=self.eau.get("reflet", 1.1 if lum else .6), agitation=self.eau.get("agitation", .75), lumiere=l, fond=f, echelle=1.15, largeur=130)

    def _objet(self, img, cam, t, q, P, Q, v):
        ob, x, y, z, o = q
        s, op, dy = 1.0, o["op"], 0.0
        if o["t"] is not None:
            w = t - o["t"]
            if w < -.02:
                return
            if o["entree"] == "monte":
                dy = 420 * (1 - rebond(sat(w / .9), .9))
            elif o["entree"] == "fondu":
                op *= pas(0, .6, w)
            else:
                s = max(ressort(w / .7), .01)
        if o["flotte"]:
            dy += o["flotte"] * math.sin(t * 1.25 + x)
        u = self.u(t)
        X, Y_, k = cam.point(x + o["va"][0] * u, y + o["va"][1] * u + dy, z)
        k *= o["ech"] * s
        r = o["rot"] + (o["flotte"] * .0016 * math.sin(t * .95 + x) if o["flotte"] else 0)
        if o["lueur"]:
            halo(img, X, Y_ - 90 * k, 300 * k, o["lueur"], .8 * op)
        tn = o["teinte"] or tuple(np.float32(P["objet"]) * (1 - v) + np.float32(Q["objet"]) * v)
        if isinstance(ob, B.Serpent):
            ob.poser(img, X, Y_, t, k, r, op, teinte=tn)
        else:
            ob.poser(img, X, Y_, k, r, op, tn)
        if o["feu"]:                                                                # (dx, dy, largeur, hauteur[, repère])
            fx, fy, L, h, *d = o["feu"]
            B.feu(img, X + fx * k, Y_ + fy * k, L * k, h * k, t, 1.0 if not d else pas(self.v(d[0]), self.v(d[0]) + .5, t), 3)

    def _bete(self, img, cam, t, q):
        a, x, y, z, o = q
        w = t - self.t0
        X, Y_, k = cam.point(x + o["sens"] * a.vitesse * w * (1 if o["marche"] else 0), y, z)
        poser_libre(img, a.texture(t, o["phase"]), X, Y_, k, ax=a.ax, ay=a.ay, sx=o["sens"])

    def _vol(self, img, cam, t):
        w = t - self.t0
        for x, y, p in self.vo:
            X, Y_, k = cam.point(180 + 190 * w + x, 620 + y - 24 * w, 6)
            poser_libre(img, self.oi.texture(t, p), X, Y_, k)

    def sons(self):
        out = [(self.t0, AMBIANCES[self.heure if isinstance(self.heure, str) else self.heure[0][0]], dict(d=self.t1 - self.t0 + .5))] if self.ambiance else []
        if self.eau and self.ambiance:
            out.append((self.t0, "lac", dict(d=self.t1 - self.t0 + .5)))
        for _, _, d, n in self.me:
            if n in ("pluie", "sable"):
                out.append((self.t0 if d is None else d, "pluie" if n == "pluie" else "vent", dict(d=self.t1 - (self.t0 if d is None else d) + .3)))
        out += [(q + .06, "tonnerre", {}) for q in self.ec]
        for _, _, _, _, o in self.ob:
            if o["t"] is not None:
                out.append((o["t"], "impact_doux", {}))
            if o["feu"]:
                d = self.v(o["feu"][4]) if len(o["feu"]) > 4 else self.t0
                out.append((d, "feu", dict(d=self.t1 - d + .3)))
        return out + [(self.v(a), n, p) for a, n, p in self.bruits]


class Prochain(Paysage):
    """Annonce du prochain épisode."""
    heure = "crepuscule"
    suivant = ["Prochain", "*épisode*"]
    quand = "outro:prochain+0.05"
    sources = "outro:sources"
    meteo = ("lucioles",)
    affiche = ["Sources en description"]

    def poser_titres(self):
        self.carton(self.quand, self.t1 + 1, self.suivant, etiquette="PROCHAIN ÉPISODE", taille=104, voile=.44, c_voile=self.voile_st)

    def textes(self, img, t):
        ts = self.v(self.sources)
        a = pas(ts - .1, ts + .3, t)
        if a > .01:
            Y.assombrir(img, 60, 1130, 460, 1190, .40 * a, self.voile_st)
            Y.ecrire(img, "Sources en description", 120, 1172, "fin", 36, (.95, .93, .88), a, 1.0, .9)


class FaceAFace(Plan):
    """Écran partagé : à gauche la Bible (gauche), à droite le Coran (droite), deux classes Paysage sans titre."""
    gauche, droite = None, None
    titres = ()
    communs = ()                                        # repères : une étoile s'allume des deux côtés au même instant et un arc les relie
    bruits = ()
    voile_st = "0A0E1E"

    def preparer(self):
        self.A, self.B = self.gauche(self.v, self.t0, self.t1), self.droite(self.v, self.t0, self.t1)
        for p in (self.A, self.B):
            p.titres = ()
            p.preparer()
            p.cartons = []
        for k, q in enumerate(self.titres):
            a, b, lignes = q[:3]
            o = dict(taille=88, voile=.44, c_voile="0A0E1E", etiquette="FACE À FACE")
            o.update(q[3] if len(q) > 3 else {})
            s = self.titres[k + 1][0] if k + 1 < len(self.titres) else None
            self.carton(a, b if b is not None else (self.v(s) - .12 if s is not None else self.t1 + .1), lignes, **o)
        self.tc = [self.v(q) for q in self.communs]
        d = Dessin(150, 150)
        O.etoile(d, 75, 75, 36, 8, .62).plein()
        self.lampe = decoupe(d.alpha(), "FFFFFF", "F4F4F4", ombre=None, relief=0, grain=0)

    def image(self, t):
        A, B_ = self.A.image(t), self.B.image(t)
        o = sortie((t - self.t0 + .1) / .7)
        img = np.empty_like(A)
        dec = int(120 * (1 - o))
        img[:, :540], img[:, 540:] = A[:, 270 - dec:810 - dec], B_[:, 270 + dec:810 + dec]
        n = len(self.tc)
        d = Dessin(W // 2, H // 2)
        P = [(270 - 190 * (0 if n == 1 else (1 - 2 * k / (n - 1))) * .9, 800 - 60 * math.sin(math.pi * (k + 1) / (n + 1))) for k in range(n)]
        for (x, y), tk in zip(P, self.tc):
            u = pas(tk + .05, tk + .55, t)
            if u > 0:
                hh = 40 + (540 - x) * .42
                X2 = 1080 - x
                d.ligne([(((1 - s) * x + s * X2) / 2, (y - hh * 2 * s * (1 - s)) / 2) for s in np.linspace(0, u, 30)]).trait(1.4)
        m = d.alpha()
        if n and m.max() > 0:
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 4)[..., None] * col("FFE8B0"), 1.0, True)
            N.ajouter(img, m[..., None] * col("FFFBEA"), .85, True)
        for (x, y), tk in zip(P, self.tc):
            for c, X in ((0, x), (1, 1080 - x)):
                if t > tk - .05:
                    e = .9 * ressort((t - tk) / .5)
                    halo(img, X, y, 90 * e, ("FF9A2E", "18C8DC")[c], .9)
                    poser_libre(img, self.lampe, X, y, e, .4 * t, 1, teinte=(1, .96, .86) if c == 0 else (.93, 1, 1))
        l = 1 + .12 * math.sin(t * 6)
        D.faisceau(img, 540, -60, 540, H + 60, 14, 14, "FFF6DC", .9 * l * o, t, 2)
        img[:, 538:542] = np.minimum(img[:, 538:542] + .5 * o, 1.4)
        return img

    def sons(self):
        return [(self.t0 + .02, "impact_doux", {})] + [(q, "lampes", dict(n=2, pas=.05)) for q in self.tc] + [(self.v(a), n, p) for a, n, p in self.bruits]


class LivreOuvert(Plan):
    """Le livre s'ouvre, les pages tournent, la caméra plonge dans la page."""
    livre = "bible"                                     # ou "coran" (lignes abstraites : jamais de faux texte)
    lettre = ""                                         # première lettre enluminée du passage (Bible)
    texte = None                                        # ((n° de verset, "texte exact relu à la source"), …) ; Louis Segond 1910
    titres = ()
    force_st = .95

    def preparer(self):
        b = self.livre == "bible"
        self.etalon, self.voile_st = ("genese", "2A140A") if b else ("coran", "040A24")
        for k, q in enumerate(self.titres):
            o = dict(etiquette="LA BIBLE" if b else "LE CORAN", taille=96, voile=.30, accent=OR if b else TURQUOISE, c_voile="1A0C06" if b else "040A20")
            o.update(q[3] if len(q) > 3 else {})
            self.carton(q[0], q[1] if q[1] is not None else self.t1 - .1, q[2], **o)
        self.l = T.Livre(self.livre, 1 if b else 2)
        if b and self.texte:
            self.l.pg = T.page("bible", "gauche", graine=1, ech=2.4, lettre=self.lettre, texte=tuple(self.texte))
        elif not b:
            self.l.pg = T.page("coran", "gauche", graine=2, ech=2.0)
        self.fd = fond([(0, "140A08"), (.5, "3A1E12"), (1, "1A0D08")] if b else [(0, "04081C"), (.5, "10265A"), (1, "060C24")])
        d = Dessin(1800, 1500)
        d.c.rectangle(4, 4, 1792, 1492)
        d.plein()
        self.table = decoupe(d.alpha(), "6A3A20" if b else "1E3A70", "2A140A" if b else "0A1634", grain=.16, ombre=None, relief=0)
        self.po = Poussieres(170, 12, (1, .84, .55) if b else (.65, .95, 1), 2.4, 0, H, (7, -12))
        self.lu = "FFC868" if b else "6FE3E6"

    def image(self, t):
        u = self.u(t)
        e = doux(u * 1.04) ** 1.35
        L = np.array([-(1 - (112 + 125) / 760), .10, (-.5 + (140 + 125) / 1040) * 1.36]) if self.livre == "bible" else np.array([-.5, .10, -.05])
        r = .92 if self.livre == "bible" else 1.25
        cam = T.Cam3D((mix(.35, L[0] + .02, e), mix(3.1, r, e), mix(2.6, L[2] + .34, e)), (mix(0, L[0], e), 0, mix(.05, L[2], e)), 1500, mix(540, 400 if self.livre == "bible" else 540, e), mix(1010, 900, e), mix(-.10, .05, e))
        img = self.fd.copy()
        q = np.stack(np.meshgrid(np.linspace(-3, 3, 13), np.linspace(-2.6, 2.6, 13)), -1)
        T.nappe(img, None, cam, np.stack([q[..., 0], np.full(q.shape[:2], -.14), q[..., 1]], -1), self.table, .40 + .85 * np.exp(-(q[..., 0] ** 2 + q[..., 1] ** 2) / 2.6))
        pg = [sat((t - self.t0 + .30 - .17 * k) / .62) for k in range(5)]
        fz = 1 + .06 * math.sin(t * 9)
        self.l.rendre(img, cam, (0, 0, 0), 1.0, 0, .11, pg, .55 * fz, .60)
        b = cam.proj(np.array([[0, .2, -.1]]))[0]
        halo(img, b[0], b[1], 420, self.lu, .50 * fz * (1 - .6 * e))
        halo(img, 400, 900, 560, "FFD890" if self.livre == "bible" else "8AE8F0", .16)
        eclat(img, .74, .40)
        self.po.poser(img, Camera(z=.3 * u), t, .9)
        return img

    def sons(self):
        return [(self.t0 - .1, "pages", dict(d=1.2)), (self.t1 - .7, "souffle", {})]


class PorteEtoilee(Plan):
    """Réseau d'étoiles, médaillon de la sourate, porte ajourée qui s'ouvre sur la lumière."""
    sourate, quand_medaillon, quand_ouvre = 1, None, None           # nombre, repère du médaillon (et du nombre), repère de l'ouverture
    titres = ()
    etalon, voile_st = "coran", "040A24"

    def preparer(self):
        self.t7 = self.v(self.quand_medaillon) if self.quand_medaillon is not None else self.t0 + 1.4
        self.to = self.v(self.quand_ouvre) if self.quand_ouvre is not None else self.t1 - .9
        for k, q in enumerate(self.titres):
            o = dict(etiquette="LE CORAN", taille=100, voile=.40, accent=TURQUOISE, c_voile="040A20")
            o.update(q[3] if len(q) > 3 else {})
            s = self.titres[k + 1][0] if k + 1 < len(self.titres) else None
            self.carton(q[0], q[1] if q[1] is not None else (self.v(s) - .12 if s is not None else self.t1 + .05), q[2], **o)
        self.affiche = [f"numéro de sourate dans le médaillon : {self.sourate}"]
        self.p = T.Portes(620, 2060, "23509E", "0C2150", 206)
        self.seg, self.ros = O.etoiles8(206, 4, 6), O.rosace(300)
        self.fd = fond([(0, "05103A"), (.45, "103070"), (1, "050E30")])
        self.lum = fond([(0, "2A5CB0"), (.28, "8AD0E8"), (.46, "FFF6DC"), (.66, "F6C878"), (1, "8A5A6A")])
        self.po = Poussieres(170, 18, (.75, .95, 1), 2.5, 0, H, (4, -12))

    def image(self, t):
        l = pas(self.t7 - .55, self.t7 + .55, t)
        o = doux((t - self.to) / max(self.t1 + .30 - self.to, .3)) ** .8
        img = cv2.addWeighted(self.fd, 1 - l, self.lum, l, 0)
        x, y = 540, 905
        halo(img, x, y, 420 + 300 * o, "FFFCEE", .25 * l + .9 * l * (.4 + o))
        if o > .02:
            for i in range(10):
                a = TAU * i / 10 + .25 * t
                D.faisceau(img, x, y, x + math.cos(a) * 1300, y + math.sin(a) * 1300, 8, 90, ("7FE4F4", "FFE0A0")[i % 2], .55 * o, t, i)
        cam = T.Cam3D((0, 0, mix(4.75, 4.6, self.u(t)) - 2.6 * o ** 2), (0, 0, 0), 1900, 540, 960, 0)
        k = 1900 / (cam.pos[2])
        d = sat((t - self.t0 + .15) / min(1.75, max((self.t7 - self.t0) * 1.2, .9)))
        vis = pas(.62, 1.0, d)
        if vis > 0:
            base = img.copy() if vis < 1 else None
            self.p.rendre(img, cam, .80 * o, 620 / 413.0, 2060 / 413.0, lum=mix(np.float32((.62, .72, 1.0)), np.float32((.60, .66, .86)), l) * (1 - .12 * l), lueur=tuple(np.float32((1.0, .74, .40)) * .75 * o * l))
            if base is not None:
                img = cv2.addWeighted(base, 1 - vis, img, vis, 0)
        if l > .02:
            rayons_dieu(img, x, y, (.62 + .35 * o) * l, (1, .90, .70), .70, .92, 50, .973)
        tr = 1 - pas(self.t7 - .4, self.t7 + .5, t)
        if tr > .01:
            q = Dessin(W // 2, H // 2)
            q.c.scale(.5, .5)
            O.tracer_segments(q, self.seg * (k / 413.0), d, 5.0, 540, 960, rayon=1050)
            m = q.alpha()
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 6)[..., None] * col("35C4E8"), 1.5 * tr, True)
            N.ajouter(img, m[..., None] * col("FFE6A8"), 1.0 * tr, True)
        a = pas(self.t7 - .30, self.t7 + .10, t)
        if a > 0:
            e = .92 * rebond(sat((t - self.t7 + .30) / .6), 1.3) * (1 + 1.8 * o ** 2) * (k / 413.0) ** .3
            f = 1 - pas(.45, .85, o)
            on = pas(self.t7 - .1, self.t7 + .15, t)
            halo(img, x, y, 330 * e, "FFE6B0", .55 * f * (.4 + .6 * on))
            poser_libre(img, self.ros, x, y, e, .12 * (t - self.t7), a * f)
            if on > 0:
                Y.ecrire(img, str(self.sourate), x, y + (62, 54, 44)[len(str(self.sourate)) - 1], "titre", (190, 160, 128)[len(str(self.sourate)) - 1], IVOIRE, on * f, 0, .7, 0, ech=e * (1 + .5 * (1 - sortie((t - self.t7 + .1) / .4))), note=False)
        eclat(img, .74, .45)
        self.po.poser(img, Camera(z=.3 * o), t, .7)
        return img

    def sons(self):
        return [(self.t0, "trace", dict(d=min(1.7, self.t7 - self.t0 + .3))), (self.t7 - .1, "medaillon", dict(k=3)), (self.t7 - .1, "lampes", dict(n=3, pas=.09)), (self.to, "porte", {})]


class _FondCoran(Plan):
    etalon, voile_st = "coran", "040A24"

    def fond_coran(self, graine=3):
        self.fd = fond([(0, "050A2A"), (.42, "123478"), (.72, "0E2A66"), (1, "081440")])
        n = N.bruit(W // 4, H // 4, graine, 9, .009, .009, 1.9, 5, .55, 0, 1.3)
        N.ajouter(self.fd, (np.clip(n * 1.4 + .35, 0, 1) ** 2)[..., None] * col("1E7A90"), .60, True)
        self.et = Etoiles(800, 71 + graine, -100, H + 100)
        d = Dessin(1700, 2300)
        O.tracer_segments(d, O.etoiles8(300, 4, 5), 1, 3.4, 850, 1150)
        self.motif = Calque(decoupe(d.alpha() * .5, "3E78C0", "1E4A90", ombre=None, relief=0, grain=0), 540, 980, 5.5, ech=1.6)
        self.po = Poussieres(120, 72, (.65, .95, 1), 2.4, 0, H, (4, -8))

    def poser_fond(self, cam, t):
        img = self.fd.copy()
        self.et.poser(img, cam, t)
        self.motif.poser(img, cam, rot=-.055 * t, op=.95)
        brume(img, 1120, 1980, "2A86B8", .42, t, .010, .16, 5)
        brume(img, 560, 1240, "2FA8B8", .20, t, .009, -.12, 6)
        return img

    def poser_titres(self, titres, **k):
        for i, q in enumerate(titres):
            o = dict(taille=88, voile=.40, accent=TURQUOISE, c_voile="040A24", etiquette="LE CORAN")
            o.update(k)
            o.update(q[3] if len(q) > 3 else {})
            s = titres[i + 1][0] if i + 1 < len(titres) else None
            self.carton(q[0], q[1] if q[1] is not None else (self.v(s) - .12 if s is not None else self.t1 + .1), q[2], **o)


class Medaillons(_FondCoran):
    """Constellation de sourates : chaque médaillon porte un numéro, un fil les relie dans l'ordre donné."""
    sourates = (2, 7, 20)                               # 8 au plus, dans l'ordre d'allumage
    allumage = ()                                       # repères (un par sourate) ; complétés à intervalles réguliers
    titres = ()
    PLACES = [(285, 840, 1.5, 128), (715, 742, 2.1, 98), (870, 905, 1.9, 104), (545, 1010, 2.6, 92), (850, 1330, 1.3, 128), (250, 1405, 1.25, 138), (565, 1330, 2.0, 108), (900, 600, 3.0, 82)]

    def preparer(self):
        self.fond_coran(7)
        self.poser_titres(self.titres)
        self.affiche = ["numéros de sourate : " + ", ".join(map(str, self.sourates))]
        n = len(self.sourates)
        self.M = [(s, *self.PLACES[i]) for i, s in enumerate(self.sourates)]
        self.al = [self.v(q) for q in self.allumage]
        while len(self.al) < n:
            a = self.al[-1] if self.al else self.t0 + .35
            self.al.append(a + max((self.t1 - .4 - a) / (n - len(self.al) + 1), .12))
        self.ros = [O.rosace(int(q[4] * 1.35)) for q in self.M]

    def image(self, t):
        a = doux((t - self.t0 + .2) / 2.9)
        cam = Camera(x=mix(-330, 0, a) + 22 * math.sin(t * .7), y=mix(-150, 0, a), z=mix(.74, .0, a), rot=mix(-.07, .0, a) + .010 * math.sin(t * .6))
        img = self.poser_fond(cam, t)
        pos = [cam.point(x + 7 * math.sin(t * .9 + n), y + 9 * math.cos(t * .8 + n), z) for n, x, y, z, r in self.M]
        d = Dessin(W // 2, H // 2)
        for i in range(len(pos) - 1):
            u = pas(self.al[i], self.al[i + 1], t)
            if u <= 0:
                continue
            (x0, y0, _), (x1, y1, _) = pos[i], pos[i + 1]
            mx, my = (x0 + x1) / 2 + (y1 - y0) * .16, (y0 + y1) / 2 - (x1 - x0) * .16
            P = [((1 - s) ** 2 * x0 + 2 * s * (1 - s) * mx + s * s * x1, (1 - s) ** 2 * y0 + 2 * s * (1 - s) * my + s * s * y1) for s in np.linspace(0, u, 26)]
            d.ligne([(p / 2, q / 2) for p, q in P]).trait(1.5)
            if u < 1:
                halo(img, P[-1][0], P[-1][1], 70, "D8FFFA", 1.3)
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("35C4C8"), 1.6, True)
        N.ajouter(img, m[..., None] * col("FFE9B8"), .9, True)
        for i in sorted(range(len(pos)), key=lambda i: -self.M[i][3]):
            _medaillon(img, self.ros[i], self.M[i][0], *pos[i], self.M[i][4], t, self.al[i], i)
        eclat(img, .72, .45)
        self.po.poser(img, cam, t, .7)
        return img

    def sons(self):
        return [(a, "medaillon", dict(k=i)) for i, a in enumerate(self.al)]


def _medaillon(img, tex, n, x, y, k, r, t, al, i):
    on = pas(al - .05, al + .22, t)
    v = t - al
    e = k / 1.35 * (1 + (.16 * math.exp(-v * 6) * math.sin(v * 16) if v > 0 else 0))
    halo(img, x, y, r * k * 1.7, "2FB8C8", .15 + .70 * on)
    poser_libre(img, tex, x, y, e, .10 * t * (1 if i % 2 else -1), 1, teinte=tuple(mix(np.float32((.34, .38, .50)), np.float32((1.06, 1.06, 1.06)), on)))
    tl = int(max(min(r * k * (.66 if len(str(n)) < 3 else .52), 170), 18))
    Y.ecrire(img, str(n), x, y + tl * .35, "titre", tl, mix(col("8090B8"), IVOIRE, on), .55 + .45 * on, 0, .7, 0, note=False)
    if -.12 < v < .6:
        halo(img, x, y, r * k * (1.2 + 2 * max(v, 0)), "FFE9B8", .9 * pas(-.12, .04, v) * (1 - max(v, 0) / .6))


def arc_etoile(c, x, y0, y1, w, epais=0.0):
    """Tracé cairo d'une arche brisée outrepassée (y0 : sommet, y1 : bas, w : largeur du jour), agrandie de epais de chaque côté."""
    phi, e = .34, w * .16
    r = w / 2 + e + epais
    al = math.acos(e / r)
    yc = y0 - epais + r * math.sin(al)
    c.new_path()
    c.move_to(x + e - r * math.cos(phi), y1)
    c.line_to(x + e - r * math.cos(phi), yc + r * math.sin(phi))
    c.arc(x + e, yc, r, math.pi - phi, math.pi + al)
    c.arc(x - e, yc, r, -al, phi)
    c.line_to(x - e + r * math.cos(phi), y1)
    c.close_path()


class Passages(Plan):
    """Un mur d'arches étoilées : dans chaque arche, la scène d'un passage déjà lu reprend vie, sous le numéro de sa sourate."""
    passages = ()                                       # (numéro de sourate, classe du plan déjà vu, repère d'allumage ou None, repère du départ de la scène), 2 à 4
    ensemble = None                                     # repère où toutes les arches brillent à la fois
    titres = ()                                         # le titre dit ce que ces passages ne mentionnent pas ; aucune arche ne reste vide
    etalon, voile_st = "coran", "040A24"
    IPS = 15                                            # images calculées par seconde dans les arches (fondues entre elles)

    def preparer(self):
        for i, q in enumerate(self.titres):
            o = dict(etiquette="DIFFÉRENCE", taille=80, voile=.62, accent=TURQUOISE, c_voile="040A24")
            o.update(q[3] if len(q) > 3 else {})
            s = self.titres[i + 1][0] if i + 1 < len(self.titres) else None
            self.carton(q[0], q[1] if q[1] is not None else (self.v(s) - .12 if s is not None else self.t1 + .1), q[2], **o)
        n = len(self.passages)
        pas_, self.lj = {2: (430, 330), 3: (328, 262), 4: (250, 200)}[n]
        self.xs = [540 + pas_ * (i - (n - 1) / 2) for i in range(n)]
        self.y0, self.y1 = 862, 1720
        self.al = [self.v(q[2]) if q[2] is not None else self.t0 + .3 + .3 * i for i, q in enumerate(self.passages)]
        self.te = self.v(self.ensemble) if self.ensemble is not None else None
        self.sc, self.dep, self.im_ = [], [], {}
        for _, c, _, dep in self.passages:                                          # les vrais plans de l'épisode, rejoués en petit
            t0 = self.v(c.debut)
            p = c(self.v, t0, t0 + 9)
            p.preparer()
            self.sc.append(p)
            self.dep.append(self.v(dep))
        L, h, m = 1500, 2100, 210                                                    # mur plus large que l'écran, pour le mouvement de caméra
        d, t = Dessin(L, h), Dessin(L, h)
        d.c.rectangle(6, 6, L - 12, h - 12)
        d.plein()
        for x in self.xs:
            arc_etoile(t.c, x + m, self.y0 + 90, self.y1 + 90, self.lj)
            t.plein()
        jours = t.alpha()
        g = decoupe(np.clip(d.alpha() - jours, 0, 1), "2A62B4", "0B2358", lum=[(x + m, self.y0 + 300, 420, "35C4C8", .30) for x in self.xs], bord=("CFF6F4", .45, 3), ombre=(0, 14, 24, .7), relief=.14, grain=.06, y0=0, y1=h)
        d = Dessin(L, h)
        O.tracer_segments(d, O.etoiles8(150, 6, 8), 1, 3.0, L / 2, h / 2)
        reseau = d.alpha()
        q = Dessin(L, h)
        for x in self.xs:                                                            # le réseau d'étoiles s'arrête au cadre des arches
            arc_etoile(q.c, x + m, self.y0 + 90, self.y1 + 90, self.lj, 34)
            q.plein()
        g = O._sur(g, decoupe(reseau * np.clip(1 - q.alpha(), 0, 1) * .75, "F2CC7C", "A87428", ombre=(0, 3, 5, .5), relief=.2))
        d = Dessin(L, h)
        for x in self.xs:
            for e, l in ((11, 9), (27, 3)):
                arc_etoile(d.c, x + m, self.y0 + 90, self.y1 + 90, self.lj, e)
                d.trait(l)
            d.c.rectangle(x + m - self.lj * .5 - 16, self.y1 + 90, self.lj + 32, 22)
            d.plein()
        self.mur = Calque(O._sur(g, decoupe(d.alpha(), "FFE9B0", "C48E34", ombre=(0, 5, 9, .55), relief=.24)), 540, self.y0, 1.0, ax=.5, ay=(self.y0 + 90) / h)
        self.R = 62
        self.ros = [O.rosace(int(self.R * 1.35)) for _ in self.xs]
        self.po = Poussieres(120, 72, (.65, .95, 1), 2.4, 0, H, (4, -8))
        self.affiche = ["arches : " + ", ".join(f"sourate {q[0]} (scène « {q[1].__name__} »)" for q in self.passages)]

    def scene(self, i, k):
        """Image k de la scène i, réduite et cadrée sur l'arche."""
        if (i, k) not in self.im_:
            p = self.sc[i]
            im = np.clip(p.image(self.dep[i] + k / self.IPS), 0, 1.15)
            e = max((self.lj * 1.18 + 24) / 620, .50)
            im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)
            l = int(self.lj * 1.18 + 24)
            x0 = (im.shape[1] - l) // 2
            self.im_[(i, k)] = image8(im[:, x0:x0 + l])
        return self.im_[(i, k)]

    def image(self, t):
        v = t - self.t0
        cam = Camera(x=-16 + 10 * v, y=10 - 6 * v, z=.035 * v)
        img = np.empty((H, W, 3), np.float32)
        img[:] = col("050B28")
        ens = pas(self.te - .15, self.te + .25, t) if self.te is not None else 0
        f = max((v + .6) * self.IPS, 0)
        for i, x in enumerate(self.xs):
            on = pas(self.al[i] - .10, self.al[i] + .25, t)
            a, b = self.scene(i, int(f)), self.scene(i, int(f) + 1)
            im = cv2.addWeighted(a, 1 - f % 1, b, f % 1, 0)
            X, Y_, k = cam.point(x, (self.y0 + self.y1) / 2, 1.06)                     # un peu derrière le mur : la parallaxe creuse l'arche
            ech = max(k, (self.y1 - self.y0 + 40) * k / im.shape[0])
            poser_libre(img, im, X, Y_, ech, 0, 1, teinte=tuple(np.float32((1, 1, 1)) * (mix(.16, 1.04, on) + .16 * ens)))
        self.mur.poser(img, cam, teinte=(.86, .90, 1.0))
        for i, x in enumerate(self.xs):
            w = t - self.al[i]
            on = pas(self.al[i] - .10, self.al[i] + .25, t)
            X, Y_, k = cam.point(x, self.y0 + 330, 1.0)
            halo(img, X, Y_, 420, "7FE4EA", .20 * on + .16 * ens)                      # la lumière de la scène déborde sur le mur
            if -.1 < w < .8:
                halo(img, X, Y_ - 120, 260 + 260 * max(w, 0), "FFE9B8", .55 * pas(-.1, .05, w) * (1 - max(w, 0) / .8))
        for i, q in enumerate(self.passages):                                         # médaillon de la sourate, à la clé de l'arche
            X, Y_, k = cam.point(self.xs[i], self.y0 - 60, 1.0)
            _medaillon(img, self.ros[i], q[0], X, Y_, k, self.R, t, self.al[i], i)
        eclat(img, .74, .44)
        self.po.poser(img, cam, t, .7)
        return img

    def moments(self):
        return [self.al[0] + .3, self.t1 - .35]

    def sons(self):
        return [(a, "medaillon", dict(k=2 * i)) for i, a in enumerate(self.al)] + ([(self.te, "accord_doux", {})] if self.te is not None else [])


class Arcades(Plan):
    """Travelling le long d'un mur d'arches : dans chaque arche, une scène (classe Paysage, ou numéro 1 à 7 des vignettes de la création)."""
    scenes = (1, 2, 3)                                  # de 3 à 7
    numeros = True
    parcours = None                                     # repère du départ du travelling (avant : vue d'ensemble)
    titres = ()
    etalon, voile_st = "genese", "2A140A"
    PAS = 408

    def preparer(self):
        self.tb = self.v(self.parcours) if self.parcours is not None else self.t0 + .9
        for i, q in enumerate(self.titres):
            o = dict(etiquette="LA BIBLE", taille=90, voile=.40, c_voile="2A140A")
            o.update(q[3] if len(q) > 3 else {})
            s = self.titres[i + 1][0] if i + 1 < len(self.titres) else None
            self.carton(q[0], q[1] if q[1] is not None else (self.v(s) - .12 if s is not None else self.t1 + .1), q[2], **o)
        n = self.n = len(self.scenes)
        P = self.PAS
        L = self.L = P * (n + 1) + 1500
        h = 1500
        xs = self.xs = [L / 2 + P * (k - (n - 1) / 2) for k in range(n)]
        d, t = Dessin(L, h), Dessin(L, h)
        d.c.rectangle(6, 6, L - 12, h - 12)
        d.plein()
        for x in xs:
            O.arc_plein(t.c, x, 860, 306, 520)
        g = decoupe(np.clip(d.alpha() - t.alpha(), 0, 1), "D9B070", "7A4A28", lum=[(L * .5, 420, 1500, "FFD890", .16)], bord=("FFEBC0", .5, 3), ombre=(0, 12, 20, .6), relief=.14, grain=.07, y0=0, y1=h)
        d = Dessin(L, h)
        for x in xs:
            O.arcade(d, x, 862, 312, 524, 15)
            for s in (-1, 1):
                for a, b, c, e in ((183 - 11, 560, 22, 312), (183 - 19, 545, 38, 18), (183 - 19, 866, 38, 20)):
                    d.c.rectangle(x + (a if s > 0 else -a - c), b, c, e)
                    d.plein()
        for a, b in zip(xs[:-1], xs[1:]):
            x = (a + b) / 2
            O.volute(d, x - 34, 322, 50, 3.3, 1, 1.3, 5.5)
            O.volute(d, x + 34, 322, 50, -.15, -1, 1.3, 5.5)
            O.petales(d, x, 410, 9, 27, 8).plein()
        O.frise_vegetale(d, 60, 232, L - 60, 232, 34, 4.6)
        for y in (178, 282, 905):
            d.c.rectangle(40, y, L - 80, 5)
            d.plein()
        self.mur = O._sur(g, decoupe(d.alpha(), "FFE6A8", "B97C28", ombre=(0, 5, 8, .5), relief=.2, y0=150, y1=900))
        self.vi = []
        for s in self.scenes:
            if isinstance(s, int):
                im = D.vignette(s)
            else:
                p = s(self.v, self.t0, self.t1)
                p.titres = ()
                p.preparer()
                im = cv2.resize(np.clip(p.image(mix(self.t0, self.t1, .6)), 0, 1.1), (360, 640), interpolation=cv2.INTER_AREA)[60:620]
            self.vi.append(image8(im))
        self.med = []
        for j in range(n):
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
        self.cuir = Calque(decoupe(d.alpha(), "8A5426", "5A3014", ombre=(0, 7, 12, .6), relief=.22, y0=0, y1=2300, lum=[(700, 1100, 900, "FFB860", .22)]), 540, 960, 2.2)
        self.fd = fond([(0, "2E160C"), (.45, "6A381C"), (1, "2A130A")])
        self.po = Poussieres(110, 6, (1, .85, .55), 2.4, 200, 1700, (10, -10))

    def image(self, t):
        img = np.empty((H, W, 3), np.float32)
        img[:] = self.fd
        large = min(1000.0 / (self.PAS * self.n), .60)
        a = doux((t - self.tb + .35) / .95)
        z = mix(large, .92, a) + .025 * pas(self.t0, self.tb, t)
        b = doux((t - self.tb - .30) / max(self.t1 - self.tb - .10, .3))
        X = mix(self.L / 2, mix(self.xs[0] + 60, self.xs[-1] - 60, b), a)
        self.cuir.poser(img, Camera(x=(X - self.L / 2) * .16, z=.45 * (z - .33)), op=.95)
        ox, oy = 540 - X * z, 905 - mix(620, 640, a) * z
        for j, x in enumerate(self.xs):
            px, dec = 540 + (x - X) * z, (x - X) * .055 * z
            if -300 < px < W + 300:
                N.poser(img, self.vi[j], [[z * 1.06, 0, px - 180 * z * 1.06 - dec], [0, z * 1.0, oy + 322 * z]], 1, (1.06, 1.03, .98))
        N.poser(img, self.mur, [[z, 0, ox], [0, z, oy]], 1)
        yf = oy + 1040 * z
        d = Dessin(W // 2, H // 2)
        pts = [(ox + mix(self.xs[0] - 260, self.xs[-1] + 260, k / 90) * z, yf + 9 * z * math.sin(k * .55 + t * 2.2)) for k in range(91)]
        d.ligne([(p / 2, q / 2) for p, q in pts]).trait(3.4 * max(z, .5))
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 7)[..., None] * col("FFB040"), 1.5, True)
        N.ajouter(img, m[..., None] * col("FFE9B0"), 1.0, True)
        for j, x in enumerate(self.xs):
            px = ox + x * z
            if self.numeros and -120 < px < W + 120:
                e = max(ressort((t - self.t0 - .2 - .10 * j) / .55), .01) * z * 1.05
                pres = math.exp(-((px - 540) / 190) ** 2) * pas(self.tb, self.tb + .6, t)
                halo(img, px, yf, 110 * z, "FFC860", .35 + .8 * pres)
                poser_libre(img, self.med[j], px, yf, e * (1 + .20 * pres))
                Y.ecrire(img, str(j + 1), px, yf + 17 * e * (1 + .2 * pres), "titre", 50, IVOIRE, 1, 0, .6, 0, ech=e * (1 + .2 * pres), note=False)
        halo(img, 540, 760, 700, "FFC878", .16)
        eclat(img, .74, .38)
        self.po.poser(img, Camera(x=X * .5), t, .8)
        return img

    def sons(self):
        return [(self.t0, "parchemin", {})] + [(self.t0 + .2 + .10 * k, "perle", dict(k=k)) for k in range(self.n)] + [(self.tb, "souffle", {})]


class MotAncien(Plan):
    """Un mot hébreu, arabe ou grec s'écrit au calame sur le parchemin ; son sens s'affiche en français."""
    mot = "שבת"
    ecriture = "hebreu"                                 # hebreu, grec (police Cardo) ou arabe (police Amiri)
    quand = None                                        # repère du début de l'écriture ; duree : temps d'écriture
    duree = 1.6
    sens = ()                                           # (étiquette, texte, repère, principal ?) : ("traduit par", "se reposer", "piege:reposer", False) ; aucun n'est barré
    titres = ()
    taille = 400
    transition = ("page", .80, {})
    etalon, force_st, encre = "parchemin", 0.0, ("2E170A", "B4481A")

    def preparer(self):
        from PIL import Image, ImageDraw
        self.tw = self.v(self.quand) if self.quand is not None else self.t0 + 1.2
        for i, q in enumerate(self.titres):
            o = dict(etiquette="UN MOT", taille=100, voile=0, accent="8A4A1A", encre=("2E170A", "A8421A"))
            o.update(q[3] if len(q) > 3 else {})
            s = self.titres[i + 1][0] if i + 1 < len(self.titres) else None
            self.carton(q[0], q[1] if q[1] is not None else (self.v(s) - .12 if s is not None else self.t1 + .1), q[2], **o)
        self.affiche = [f"mot ancien : {self.mot}"] + [f"sens affiché : {q[0]} « {q[1]} »" + (" (en grand)" if q[3] else "") for q in self.sens]
        h, w = 2200, 1400
        N.graine(19)
        a, b = N.bruit(w, h, 1, 2, .0022, .0022, .5, 5, .55, 0, 1.0), N.bruit(w, h, 4, 7, .014, .014, 1.5, 4, .5)
        N.graine(7)
        rgb = np.empty((h, w, 3), np.float32)
        rgb[:] = col("F6DDA6")
        rgb *= (1 + .13 * a + .05 * b)[..., None] * (1 + .055 * papier(h, w, 3))[..., None]
        d = Dessin(w, h)
        for y in range(330, h - 260, 118):
            d.ligne([(150, y), (w - 150, y)]).trait(1.6)
        self.par = Calque(O._sur(vers8(np.clip(rgb, 0, 1), np.ones((h, w), np.float32)), decoupe(d.alpha() * .38, "9A7440", "9A7440", ombre=None, relief=0, grain=0)), 540, 980, 1.0)
        nom = {"hebreu": "hebreu", "grec": "hebreu", "arabe": "arabe"}[self.ecriture]
        S = self.taille
        k = dict(direction="rtl", language="ar") if self.ecriture == "arabe" else dict(direction="rtl") if self.ecriture == "hebreu" else {}
        while True:                                                                 # entre la référence (y = 610) et les sens affichés (y = 960)
            f = Y.police(nom, S)
            x0, y0, x1, y1 = f.getbbox(self.mot, anchor="ls", **k)
            if S <= 90 or (x1 - x0 <= 860 and y1 - y0 <= 275):
                break
            S -= 10
        im = Image.new("L", (x1 - x0 + 100, y1 - y0 + 100), 0)
        ImageDraw.Draw(im).text((50 - x0, 50 - y0), self.mot, font=f, fill=255, anchor="ls", **k)
        self.g = np.asarray(im, np.float32) / 255
        self.gy, self.o0 = 893 - max(y1, 0), y0
        self.omb = []
        for gr, L, fl in ((3, 1150, 13), (8, 900, 22)):                             # ombres de palmes
            d = Dessin(1300, 1300)
            for q, an in enumerate((2.0, 2.55, 1.5)):
                V.fougere(d, 90, 120 + 60 * q, L, an, gr + q, 11)
            self.omb.append(floutex(decoupe(d.alpha(), "6A3E16", ombre=None, relief=0, grain=0, bord=None), fl))
        self.encrier, self.calame = encrier(), calame()
        self.ex, self.ey = 790, 1440                                             # à droite : le calame ne passe pas sur les sous-titres
        self.po = Poussieres(150, 81, (1, .88, .62), 2.6, 0, H, (5, -8))
        self.fd = fond([(0, "1A0C06"), (.5, "3A1E0E"), (1, "140804")])
        self.ts = [self.v(q[2]) for q in self.sens]

    def image(self, t):
        img = self.fd.copy()
        u = self.u(t)
        z = mix(1.0, 1.09, u)
        cam = Camera(x=-10 + 22 * u, y=mix(14, -14, u), z=1 - 1 / z, rot=.014 * math.sin(t * .35) - .012)
        self.par.poser(img, cam)
        gh, gw = self.g.shape
        X0, Y0 = 540 - gw / 2, self.gy + self.o0 - 50
        v = sat((t - self.tw) / self.duree)
        rtl = self.ecriture != "grec"
        pointe = None
        if v > 0:
            xx = np.linspace(0, 1, gw, dtype=np.float32)[None, :]
            front = 1 - v * 1.06 if rtl else v * 1.06
            m = self.g * np.clip(((xx - front) if rtl else (front - xx)) / .035 + .5, 0, 1)
            hum = math.exp(-max(t - self.tw - self.duree, 0) * 1.4)
            c = melange("1E120C", "3A2A20", hum * .6)
            X, Y_, k = cam.point(X0 + gw / 2, Y0 + gh / 2, 1.0)
            poser_libre(img, decoupe(m, c, c * .82, bord=("FFE8B0", .20 + .5 * hum, 3), ombre=(0, 3, 6, .22), relief=.14, grain=.05), X, Y_, k, cam.rot)
            if v < 1:
                col_ = self.g[:, int(np.clip(front, 0, .999) * gw)]
                q = np.where(col_ > .4)[0]
                yp = (q.min() + (q.max() - q.min()) * (.5 + .5 * math.sin(t * 15))) if len(q) else gh * .55
                self._yp = yp
                pointe = (X0 + front * gw, Y0 + yp)
        for q, tex in enumerate(self.omb):
            b = math.sin(t * (1.15 + .35 * q) + q * 2) + .45 * math.sin(t * (2.3 + .4 * q) + q)
            X, Y_, k = cam.point((-170, 1290)[q] + (46, -38)[q] * b, (-60, 700)[q] + 24 * b, 1.0)
            poser_libre(img, tex, X, Y_, k * (1.25, 1.35)[q], (0, 1.2)[q] + (.060, -.050)[q] * b, (.46, .38)[q], ax=.10, ay=.12)
        X, Y_, k = cam.point(self.ex, self.ey, 1.0)
        poser_libre(img, self.encrier, X, Y_, k, cam.rot)
        halo(img, X - 26 + 10 * math.sin(t * 1.7), Y_ - 30, 30, "FFD9A0", .30 + .10 * math.sin(t * 7))
        fl = .92 + .08 * math.sin(t * 11) * math.sin(t * 4.3)
        halo(img, 250, 420, 760, "FFC070", .34 * fl)
        halo(img, 800, 1400, 700, "FF9A40", .14 * fl)
        fin = self.tw + self.duree
        dep = np.float32((X0 + (gw if rtl else 0), Y0 + gh * .5))
        if pointe is not None:
            P, a, r = np.float32(pointe), 1, .62 + .04 * math.sin(t * 17)
        elif t < self.tw:
            tp = max(self.tw - .75, self.t0 + .2)
            q = doux((t - tp) / max(self.tw - tp, .1))
            P, a, r = np.float32((self.ex, self.ey + 6)) * (1 - q) + dep * q + np.float32((90, -150) if rtl else (300, -300)) * math.sin(math.pi * q), 1, mix(.34, .62, q)
        else:
            q = pas(fin, fin + .3, t)
            P, a, r = np.float32((X0 + (0 if rtl else gw) + 260 * q, Y0 + gh * .5 - 300 * q)), 1 - q, .62
        if a > 0:
            X, Y_, k = cam.point(P[0], P[1], 1.0)
            poser_libre(img, self.calame, X, Y_, .95 * k, r, a, ax=.5, ay=.992)
        gx, gy = np.meshgrid(np.linspace(-1, 1, W // 8), np.linspace(-1, 1, H // 8))
        N.voile(img, np.clip(np.hypot(gx * .95, gy * .86) - .62, 0, 1).astype(np.float32) * 1.1, col("2A1206"), .70)
        eclat(img, .84, .34)
        self.po.poser(img, cam, t, .8)
        return img

    def textes(self, img, t):
        Y.sens_du_mot(img, t, [(q[0], q[1], ts, q[3]) for q, ts in zip(self.sens, self.ts)], (540, 912))

    def sons(self):
        return [(self.t0 - .1, "parchemin", {}), (max(self.tw - .8, self.t0), "goutte", {}), (self.tw, "calame", dict(d=self.duree))] + [(q, "accord_doux", {}) for q, s in zip(self.ts, self.sens) if s[3]]


def encrier(R=128):
    """Encrier de laiton vu de dessus."""
    w = 2 * R + 180
    c = R + 90
    d = Dessin(w, w)
    O.etoile(d, c, c, R, 16, .90, 0).plein()
    d.rond(c, c, R * .93).plein()
    e = decoupe(d.alpha(), "D9A548", "8A5A20", bord=("FFF0C0", .7, 4), ombre=(18, 20, 18, .55), relief=.45)
    d = Dessin(w, w)
    for q in range(16):
        an = q * TAU / 16
        d.rond(c + R * .80 * math.cos(an), c + R * .80 * math.sin(an), 5.5).plein()
    d.rond(c, c, R * .70).trait(5)
    e = O._sur(e, decoupe(d.alpha(), "5E3A12", "3E240A", ombre=None, relief=.3))
    d = Dessin(w, w)
    d.rond(c, c, R * .64).plein()
    return O._sur(e, decoupe(d.alpha(), "0C0708", "1C100E", ombre=None, relief=.5, grain=0, bord=("6A3A1A", .8, 5)))


def calame():
    """Roseau taillé ; pointe en bas (ax = .5, ay = .992)."""
    d = Dessin(150, 780)
    d.ligne([(75, 772), (58, 700), (52, 640), (50, 30), (75, 12), (100, 30), (98, 640), (92, 700)], True).plein()
    a = decoupe(d.alpha(), "C89A54", "8A5E2C", lum=[(60, 380, 60, "FFE6B0", .3)], ombre=(16, 14, 16, .5), bord=("FFF0CC", .4, 3), relief=.25)
    d = Dessin(150, 780)
    d.ligne([(75, 774), (62, 716), (88, 716)], True).plein()
    for y in (210, 430):
        d.c.rectangle(49, y, 53, 7)
        d.plein()
    return O._sur(a, decoupe(d.alpha(), "3A2212", "1A0E08", ombre=None))


class Carte(Plan):
    """Carte en papier découpé : la caméra survole la région, les lieux apparaissent, le trajet se trace."""
    centre, echelle = (38.0, 31.5), 52                  # (longitude, latitude) au centre, pixels par degré
    arrivee = None                                      # centre final (la caméra glisse)
    lieux = ()                                          # (nom, longitude, latitude, repère[, "g" ou "d" : côté du nom])
    trajet = ()                                         # suite de (longitude, latitude) ; trajet_quand = (début, fin)
    trajet_quand = None
    cote = "bible"
    titres = ()
    etalon = "genese"

    def preparer(self):
        b = self.cote == "bible"
        self.etalon, self.voile_st = ("genese", "3A1E0E") if b else ("coran", "040A24")
        for i, q in enumerate(self.titres):
            o = dict(etiquette="LA CARTE", taille=88, voile=.46, c_voile=self.voile_st, accent=OR if b else TURQUOISE)
            o.update(q[3] if len(q) > 3 else {})
            s = self.titres[i + 1][0] if i + 1 < len(self.titres) else None
            self.carton(q[0], q[1] if q[1] is not None else (self.v(s) - .12 if s is not None else self.t1 + .1), q[2], **o)
        self.affiche = ["lieux : " + ", ".join(q[0] for q in self.lieux)] if self.lieux else []
        self.S = 1900
        s = self.S
        h = 2500
        self.hh = h
        lo, la = self.centre
        t = K.carte(s, h, lo, la, self.echelle, ("EBCF98", "B4844C") if b else ("5AB4C0", "1E5A80"), bord=("FFF6DC", .8, 3) if b else ("C8FFFF", .7, 3))
        self.terre = Calque(t, 540, 960, 1.35)
        n = N.bruit(s // 4, h // 4, 3, 5, .012, .012, .2, 5, .55, 0, 1.0)
        rgb = (col("2E6A7E") if b else col("0A1E4A")) * (1 + .18 * n)[..., None]
        self.mer = Calque(image8(cv2.resize(np.clip(rgb, 0, 1).astype(np.float32), (s, h)) * (1 + .05 * papier(h, s, 3))[..., None]), 540, 960, 1.50)
        d = Dessin(s, h)
        for k in range(-30, 31):                                                    # graticule tous les 5 degrés
            x = s / 2 + (round(lo / 5) * 5 + 5 * k - lo) * self.echelle
            y = K.projeter([(lo, round(la / 5) * 5 + 5 * k)], lo, la, self.echelle, s / 2, h / 2)[0, 1] if abs(round(la / 5) * 5 + 5 * k) < 80 else -1
            d.ligne([(x, 0), (x, h)]).trait(1.2)
            if y > 0:
                d.ligne([(0, y), (s, y)]).trait(1.2)
        self.grille = Calque(decoupe(d.alpha() * .35, "FFF0D0", "FFF0D0", ombre=None, relief=0, grain=0), 540, 960, 1.33)
        self.nua = [Calque(floutex(D.banc_nuages(760, 150, "FFFFFF", "D8D0C0" if b else "9AC8E0", 40 + k), 5), x, y, .75, op=.55) for k, (x, y) in enumerate(((80, 420), (1000, 1500)))]
        self.pt = K.projeter([(q[1], q[2]) for q in self.lieux], lo, la, self.echelle, 540, 960) if self.lieux else np.zeros((0, 2))
        self.tl = [self.v(q[3]) for q in self.lieux]
        if self.trajet:
            P = K.projeter(self.trajet, lo, la, self.echelle, 540, 960)
            u = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
            x = np.linspace(0, u[-1], 160)
            C = np.column_stack([np.interp(x, u, P[:, k]) for k in (0, 1)])
            for _ in range(24):                                                     # tracé adouci
                C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
            self.C = C
            a, z = self.trajet_quand or (self.t0 + .6, self.t1 - .4)
            self.ta, self.tz = self.v(a), self.v(z)
        self.fd = fond([(0, "1E4A5E"), (1, "123040")] if b else [(0, "071434"), (1, "040A20")])
        self.po = Poussieres(110, 5, (1, .9, .7), 2.4, 0, H, (10, -6))

    def image(self, t):
        u = doux(self.u(t))
        dx = dy = 0
        if self.arrivee:
            q = K.projeter([self.arrivee], *self.centre, self.echelle, 540, 960)[0]
            dx, dy = (q[0] - 540) * u, (q[1] - 960) * u
        cam = Camera(x=dx * 1.35, y=dy * 1.35 + 20 - 40 * u, z=mix(-.10, .12, u), rot=mix(-.03, .015, u))
        img = self.fd.copy()
        self.mer.poser(img, cam, teinte=(1 + .04 * math.sin(t), 1, 1))
        brume(img, 0, H, "FFFFFF" if self.cote == "bible" else "6ACCE0", .10, t, .010, .12, 3)
        self.terre.poser(img, cam)
        self.grille.poser(img, cam)
        if self.trajet:
            v = pas(self.ta, self.tz, t)
            if v > 0:
                n = max(int(len(self.C) * v), 2)
                Q = np.array([cam.point(x, y, 1.35)[:2] for x, y in self.C[:n]])
                d = Dessin(W // 2, H // 2)
                d.c.set_dash([11, 8], 0)
                d.ligne(Q / 2).trait(3.6)
                m = d.alpha()
                N.voile(img, cv2.resize(flou_(m, 3), (135, 240), interpolation=cv2.INTER_AREA), col("3A1408"), .5)
                N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("FF9A3A"), .8, True)
                N.voile(img, m, col("FFF2D0"), 1.0)
                halo(img, Q[-1, 0], Q[-1, 1], 70, "FFE0A0", 1.2 * (1 if v < 1 else .5))
        for (x, y), tk in zip(self.pt, self.tl):
            w = t - tk
            if w < -.05:
                continue
            X, Y_, k = cam.point(x, y, 1.35)
            e = max(ressort((w + .05) / .5), .01)
            halo(img, X, Y_, 80 * e, "FFC860", .9)
            N.semer(img, np.array([[X, Y_, 17 * e, *col("7A2A14"), 1], [X, Y_, 11 * e, *col("FFF0C8"), 1]]), 2)
            if 0 < w < 1.0:
                d = Dessin(W // 4, H // 4)
                d.rond(X / 4, Y_ / 4, (20 + 150 * sortie(w)) / 4).trait(1.6)
                N.ajouter(img, d.alpha()[..., None] * col("FFF0C8"), .9 * (1 - w), True)
        for c in self.nua:
            c.poser(img, cam, dx=26 * (t - self.t0))
        eclat(img, .86, .3)
        self.po.poser(img, cam, t, .7)
        return img

    def textes(self, img, t):
        u = doux(self.u(t))
        for (x, y), tk, q in zip(self.pt, self.tl, self.lieux):
            a = pas(tk, tk + .3, t)
            if a > 0:
                dx = dy = 0
                if self.arrivee:
                    r = K.projeter([self.arrivee], *self.centre, self.echelle, 540, 960)[0]
                    dx, dy = (r[0] - 540) * u, (r[1] - 960) * u
                cam = Camera(x=dx * 1.35, y=dy * 1.35 + 20 - 40 * u, z=mix(-.10, .12, u), rot=mix(-.03, .015, u))
                X, Y_, _ = cam.point(x, y, 1.35)
                g = len(q) > 4 and q[4] == "g"
                Y.ecrire(img, q[0], X + (-30 if g else 30), Y_ + 14, "titre", 46, IVOIRE, a, 0, 1.0, 1 if g else -1)

    def sons(self):
        out = [(self.t0, "parchemin", {}), (self.t0, "vent", dict(d=self.t1 - self.t0))] + [(q, "pierre", dict(k=i)) for i, q in enumerate(self.tl)]
        return out + ([(self.ta, "fil", dict(d=max(self.tz - self.ta, .4)))] if self.trajet else [])


def flou_(m, s):
    return cv2.GaussianBlur(m, (0, 0), s)
