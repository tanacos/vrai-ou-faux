# -*- coding: utf-8 -*-
"""Montage du film : plans calés sur la voix, transitions, habillage (titres, sous-titres, repère), rendu par plans,
planche de contrôle, audit des textes et mesures d'animation (écran noir, mouvement).

Un épisode = un module film.py qui définit :
    PLANS = [ClassePlan1, ClassePlan2, …]        # dans l'ordre
    CHAPITRES = [("LA QUESTION", "hook"), …]     # (nom, bloc où commence le chapitre)
Chaque plan hérite de Plan : debut = repère de la voix ; preparer() fabrique les calques (une fois) ; image(t) renvoie
l'image float (sans texte) ; cartons, compteur… se déclarent dans preparer() ; sons() liste les bruitages."""
import hashlib
import importlib.util
import json
import math
import os
import re
import sys
import time

import cv2
import numpy as np

from . import noyau as N
from . import typo as Y
from .base import FPS, H, W, TAU, Camera, Dessin, col, doux, finir, mix, pas, sat, sortie, eclat, _grille

T0 = .30                                                            # avance de l'image sur la voix (miniature lisible)


def _mot(s):
    import unicodedata
    s = unicodedata.normalize("NFD", str(s).lower())
    return re.sub(r"[^a-z0-9œæ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


class Voix:
    """Repères de la narration (instants dans la vidéo)."""

    def __init__(self, chrono):
        self.c = chrono
        self.duree = round((chrono["duree"] + T0 + .25) * FPS) / FPS

    def bloc(self, b):
        s, e = self.c["blocs"][b]
        return s + T0, e + T0

    def __call__(self, repere):
        """« bloc:mot », « bloc:mot#2 », « bloc:mot+0.3 », « bloc:debut », « bloc:fin-0.2 » ou un nombre de secondes. « bloc:mot> » (ou « bloc:mot#2>+0.1 ») : la fin du mot,
        pour poser un son ou un geste dans le blanc qui le suit."""
        if isinstance(repere, (int, float)):
            return float(repere)
        b, q = repere.split(":", 1)
        if b not in self.c["blocs"]:
            raise KeyError(f"bloc inconnu dans {repere!r} ; blocs : {', '.join(self.c['blocs'])}")
        m = re.match(r"^(.+?)(?:#(\d+))?(>)?([+-]\d+(?:\.\d+)?)?$", q)
        mot, n, off = m.group(1), int(m.group(2) or 1) - 1, float(m.group(4) or 0)
        s, e = self.bloc(b)
        if mot in ("debut", "fin"):
            return (s if mot == "debut" else e) + off
        v = self.c["reperes"].get(f"{b}:{mot}") or self.c["reperes"].get(f"{b}:{_mot(mot)}")
        if not v or len(v) <= n:
            mots = [k.split(":", 1)[1] + (f" (×{len(x)})" if len(x) > 1 else "") for k, x in self.c["reperes"].items() if k.startswith(b + ":")]
            raise KeyError(f"repère introuvable : {repere!r} ; mots de ce bloc : {', '.join(mots)}")
        x = v[n] if not m.group(3) else min((w for w in self.c["mots"] if w["b"] == b), key=lambda w: abs(w["s"] - v[n]))["e"]
        return x + T0 + off


class Plan:
    debut = 0.0                                                     # repère du début (transition centrée dessus)
    transition = ("fondu", .30)                                     # vers CE plan : (genre, durée)
    etalon = "neutre"
    voile_st = (.015, .012, .025)                                   # teinte et force du voile sous les sous-titres
    force_st = .60
    encre = None                                                    # (texte, accent) sombres pour un fond clair, ex. parchemin

    def part_encre(self, t):
        """Part de l'encre sombre (0 à 1) pour le carnet et pour les sous-titres. À redéfinir quand le fond s'éclaire ou s'assombrit pendant le plan :
        un voile sombre sur un ciel clair fait une tache, un texte à l'encre se lit sans rien salir."""
        return 1.0, 1.0

    def __init__(self, voix, t0, t1):
        self.v, self.t0, self.t1 = voix, t0, t1
        self.cartons, self.pret = [], False

    @property
    def nom(self):
        return type(self).__name__

    def carton(self, a, b, lignes, **k):
        """Titre de l'instant a à l'instant b (repères ou secondes)."""
        self.cartons.append(Y.Carton(self.v(a), self.v(b), lignes, **k))

    def preparer(self):
        pass

    def image(self, t):
        raise NotImplementedError

    def textes(self, img, t):
        pass

    def sons(self):
        return []

    def moments(self):
        """Instants à regarder sur la planche."""
        d = self.t1 - self.t0
        return [self.t0 + d * u for u in (.12, .5, .88)] if d > 2.2 else [self.t0 + d * .5]

    def expo(self, t):
        return 1.0

    @classmethod
    def dependances(cls):
        """Plans que celui-ci réutilise (attributs de classe) : leur code compte dans l'empreinte du plan."""
        def fouille(v):
            if isinstance(v, type) and issubclass(v, Plan):
                return [v]
            return [c for x in v for c in fouille(x)] if isinstance(v, (tuple, list)) else []
        return [c for v in vars(cls).values() for c in fouille(v)]

    def u(self, t):
        return sat((t - self.t0) / (self.t1 - self.t0))


# ---------------------------------------------------------------- transitions (images float a -> b, u de 0 à 1)
def _agrandir(img, s, cx=W / 2, cy=H / 2):
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _flou_zoom(img, s, cx, cy, n=5):
    out = _agrandir(img, 1.0, cx, cy)
    for k in range(1, n):
        out = cv2.addWeighted(out, k / (k + 1), _agrandir(img, 1 + s * k / (n - 1), cx, cy), 1 / (k + 1), 0)
    return out


def t_fondu(a, b, u, **k):
    v = doux(u)
    return cv2.addWeighted(a, 1 - v, b, v, 0)


def t_lumiere(a, b, u, c=(1, .90, .70), cx=W / 2, cy=H * .45, **k):
    """Éblouissement : une lumière teintée monte depuis (cx, cy) pendant que a se fond en b ; l'image reste lisible aux bords."""
    f = math.sin(math.pi * sat(u)) ** 1.2
    w = pas(.32, .68, u)
    im = cv2.addWeighted(a, 1 - w, b, w, 0)
    gx, gy = _grille(W // 4, H // 4)
    d = np.hypot(gx - cx / 4, (gy - cy / 4) * .8) / (W / 4)
    m = f * (.70 * np.exp(-(d / (.40 + .50 * f)) ** 2) + .24 * f)
    N.ajouter(im, m[..., None] * col(c), 1.0, True)
    return im


def t_traversee(a, b, u, cx=W / 2, cy=H / 2, fort=1.0, flash=.35, **k):
    """La caméra traverse l'image a pour arriver dans b. flash : éclair blanc au passage (plus faible si l'image a est déjà claire)."""
    v = doux(u)
    A = _flou_zoom(_agrandir(a, 1 + 1.6 * fort * v ** 2, cx, cy), .16 * v, cx, cy, 4) if u < .98 else a
    B = _agrandir(b, 1 + .35 * fort * (1 - v) ** 2, cx, cy) if u > .02 else b
    w = pas(.30, .78, u)
    im = cv2.addWeighted(A, 1 - w, B, w, 0)
    im += flash * math.sin(math.pi * u) ** 3 * np.float32((1, .92, .75))
    return im


def t_etoile(a, b, u, cx=W / 2, cy=H * .47, n=8, c=(1, .82, .42), tour=.5, **k):
    """Ouverture en étoile à 8 branches, liseré doré."""
    from .ornement import etoile
    v = doux(u)
    R = 20 + 1750 * v ** 1.7
    d = Dessin(W // 2, H // 2)
    etoile(d, cx / 2, cy / 2, R / 2, n, .765, math.pi / 8 + tour * v).plein()
    m = cv2.resize(d.alpha(), (W, H), interpolation=cv2.INTER_LINEAR)
    im = a.copy()
    N.fondre(im, b, m)
    d = Dessin(W // 2, H // 2)
    for e, al in ((9, .5), (3.2, 1)):
        d.c.set_source_rgba(1, 1, 1, al)
        etoile(d, cx / 2, cy / 2, R / 2, n, .765, math.pi / 8 + tour * v).trait(e * (1 + v))
    g = cv2.GaussianBlur(cv2.resize(d.alpha(), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3)
    f = (1 - pas(.75, 1, u)) * pas(0, .1, u)
    N.ajouter(im, g[..., None] * np.float32(c), 1.6 * f, True)
    N.ajouter(im, cv2.resize(d.alpha(), (W // 2, H // 2))[..., None] * np.float32(c), .9 * f, True)
    return im


_BR = {}


def t_encre(a, b, u, c=(.62, .74, .92), bord=.07, graine=3, sens=None, **k):
    """L'image b gagne comme une encre ; bord lumineux froid. Un bord chaud ressemble à du papier qui brûle : jamais sur un livre,
    une page ou un médaillon (`valider` le refuse, sauf braise=True pour un vrai feu)."""
    if graine not in _BR:
        n = N.bruit(W // 2, H // 2, graine * 3.1, graine * 1.7, .0062, .0062, graine, 5, .55, 0, .8)
        n = (n - n.min()) / (n.max() - n.min())
        _BR[graine] = n.astype(np.float32)
    n = _BR[graine]
    if sens is not None:
        gx, gy = _grille(W // 2, H // 2)
        p = {"haut": gy / (H / 2), "bas": 1 - gy / (H / 2), "gauche": gx / (W / 2), "droite": 1 - gx / (W / 2),
             "centre": np.hypot(gx - W / 4, gy - H / 4) / (H / 3.2)}[sens]
        n = n * .38 + p * .62
        n = (n - n.min()) / (n.max() - n.min())
    s = mix(-bord * 1.5, 1 + bord * 1.5, doux(u))
    m = np.clip((s - n) / bord + .5, 0, 1).astype(np.float32)
    im = a.copy()
    N.fondre(im, b, cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR))
    if c is not None:
        e = np.clip(1 - np.abs(n - s) / (bord * .9), 0, 1) ** 2
        N.ajouter(im, cv2.GaussianBlur(e, (0, 0), 2)[..., None] * col(c), 1.1 * math.sin(math.pi * u) ** .5, True)
    return im


def t_page(a, b, u, sens=1, **k):
    """L'image a se tourne comme une page et découvre b."""
    from .objets3d import Cam3D, nappe
    v = doux(u)
    im = b.copy()
    omb = 1 - .55 * (1 - v)
    im *= omb
    tex = np.empty((H, W, 4), np.uint8)
    tex[..., :3] = np.clip(a * 255, 0, 255)
    tex[..., 3] = 255
    nu, nv = 30, 6
    U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
    ph = v * math.pi * .62
    th = ph * (.55 + .9 * U[0]) * 1.25
    du = 1 / nu * 1.0
    x = np.concatenate([[0], np.cumsum(np.cos(th[:-1]) * du)])
    z = np.concatenate([[0], np.cumsum(np.sin(th[:-1]) * du)])
    D = 1.9
    P = np.stack([np.broadcast_to(x * W / H - W / H / 2, U.shape), .5 - V, np.broadcast_to(z * W / H, U.shape)], -1)
    cam = Cam3D((0, 0, D), (0, 0, 0), H * D, W / 2, H / 2)
    l = np.clip(1.0 - .55 * np.sin(th) ** 2 * (v > 0), .3, 1.1)
    nappe(im, None, cam, P, tex, np.broadcast_to(l[None, :, None], P.shape), op=1 - pas(.86, 1, u))
    return im


def t_glisse(a, b, u, sens=1, **k):
    """Panoramique filé."""
    v = doux(u)
    dx = int(W * v)
    im = np.empty_like(a)
    if sens > 0:
        im[:, :W - dx], im[:, W - dx:] = a[:, dx:], b[:, :dx]
    else:
        im[:, dx:], im[:, :dx] = a[:, :W - dx], b[:, W - dx:]
    f = math.sin(math.pi * u)
    if f > .08:
        n = int(70 * f) | 1
        im = cv2.blur(im, (n, 1))
    return im


TRANSITIONS = dict(fondu=t_fondu, lumiere=t_lumiere, traversee=t_traversee, etoile=t_etoile, encre=t_encre, page=t_page, glisse=t_glisse)


# ---------------------------------------------------------------- film
class Film:
    def __init__(self, dossier, module="film.py"):
        self.d = os.path.abspath(dossier)
        self.ep = json.load(open(os.path.join(self.d, "episode.json"), encoding="utf-8"))
        self.chrono = json.load(open(os.path.join(self.d, "chrono.json"), encoding="utf-8"))
        self.v = Voix(self.chrono)
        self.DUR = self.v.duree
        self.NF = int(round(self.DUR * FPS))
        sp = importlib.util.spec_from_file_location("film_ep", os.path.join(self.d, module))
        self.m = importlib.util.module_from_spec(sp)
        sys.modules["film_ep"] = self.m
        sp.loader.exec_module(self.m)
        q = float(getattr(self.m, "QUEUE", 0.0))                                     # secondes d'image et de musique après le dernier mot
        if q:
            self.v.duree = self.DUR = round((self.DUR + q) * FPS) / FPS
            self.NF = int(round(self.DUR * FPS))
        self.grain = float(getattr(self.m, "GRAIN", 1.0))                            # film long : moins de grain, plus de débit pour les détails
        ts = [self.v(p.debut) if k else 0.0 for k, p in enumerate(self.m.PLANS)] + [self.DUR]
        assert all(b > a for a, b in zip(ts, ts[1:])), f"plans dans le désordre : {[round(x, 2) for x in ts]}"
        self.plans = [p(self.v, a, b) for p, a, b in zip(self.m.PLANS, ts, ts[1:])]
        ch = [(n, self.v(f"{b}:debut") - .35 if i else 0.0) for i, (n, b) in enumerate(self.m.CHAPITRES)]
        fin = self.v(getattr(self.m, "FIN_CHAPITRES", "outro:debut-0.2"))
        self.chap = [(n, a, (ch[i + 1][1] if i + 1 < len(ch) else fin)) for i, (n, a) in enumerate(ch)]
        lant = getattr(self.m, "LANTERNE", None)                                     # carnet de voyage : (repère où elle s'éteint, repère où elle se rallume)
        self.repere = Y.Repere(self.ep["serie"], self.ep["numero"], self.chap) if lant is None else \
            Y.Carnet(self.ep["serie"], self.ep["numero"], self.chap, self.DUR, self.v(lant[0]), self.v(lant[1]))
        self.fin_rep = fin
        self.st = Y.SousTitres(self.chrono, open(os.path.join(self.d, self.ep["narration"]), encoding="utf-8").read(), T0,
                               **getattr(self.m, "SOUS_TITRES", {}))
        self.st_fin = self.v(getattr(self.m, "FIN_SOUS_TITRES", self.DUR))
        self.texte_fixe = bool(getattr(self.m, "TEXTE_FIXE", True))                  # False : ni bandeau de série, ni carnet de voyage, ni sous-titres
        self._garde = []

    def prets(self, *ks):
        """Prépare les plans demandés et libère les autres (mémoire)."""
        for k in ks:
            if not self.plans[k].pret:
                self.plans[k].cartons = []
                self.plans[k].preparer()
                self.plans[k].pret = True
                self._garde.append(k)
        for k in list(self._garde):
            if k not in ks and len(self._garde) > 3:
                p = self.plans[k]
                for a in list(vars(p)):
                    if a not in ("v", "t0", "t1"):
                        delattr(p, a)
                p.cartons, p.pret = [], False
                self._garde.remove(k)

    def index(self, t):
        return max(k for k, p in enumerate(self.plans) if p.t0 <= t + 1e-6)

    def duree_tr(self, k):
        return self.plans[k].transition[1] if k else 0.0

    def brute(self, t):
        """Image composée (transitions comprises) avant habillage, et plan principal."""
        k = self.index(t)
        for j in (k, k + 1):                                        # transition centrée sur le début du plan j
            if 0 < j < len(self.plans):
                d = self.duree_tr(j)
                b = self.plans[j].t0
                if d > 0 and abs(t - b) < d / 2:
                    self.prets(j - 1, j)
                    u = (t - b) / d + .5
                    g, _, *o = self.plans[j].transition
                    A, B = self.plans[j - 1].image(t), self.plans[j].image(t)
                    return TRANSITIONS[g](A, B, u, **(o[0] if o else {})), (j if u > .5 else j - 1), (j - 1, j, u)
        self.prets(k)
        return self.plans[k].image(t), k, None

    def frame(self, i, sortie8=True):
        t = i / FPS
        img, k, tr = self.brute(t)
        for j in ({k} if tr is None else {tr[0], tr[1]}):
            p = self.plans[j]
            for c in p.cartons:
                c.dessiner(img, t)
        self.plans[k].textes(img, t)
        p = self.plans[k]
        o_c, o_s = pas(-.5, .1, t) * (1 - pas(self.fin_rep - .3, self.fin_rep, t)), 1 - pas(self.st_fin - .15, self.st_fin, t)
        e_c, e_s = p.part_encre(t) if p.encre else (0.0, 0.0)
        journal = Y.JOURNAL
        for a_c, a_s, encre in ((1 - e_c, 1 - e_s, None), (e_c, e_s, p.encre)) if self.texte_fixe else ():
            Y.JOURNAL = journal if a_c >= .5 else None                                      # pendant le fondu blanc-encre, l'audit ne compte le texte qu'une fois
            if a_c > .004:
                self.repere.dessiner(img, t, o_c * a_c, encre)
            Y.JOURNAL = journal if a_s >= .5 else None
            if a_s > .004:
                self.st.dessiner(img, t, o_s * a_s, col(p.voile_st), 0.0 if encre else p.force_st, encre)
        Y.JOURNAL = journal
        if not sortie8:
            return img
        if tr and self.plans[tr[0]].etalon != self.plans[tr[1]].etalon:
            from .base import ETALONNAGES as E
            a, b = E[self.plans[tr[0]].etalon], E[self.plans[tr[1]].etalon]
            e = tuple(mix(x, y, doux(tr[2])) for x, y in zip(a, b))
            return finir(img, i, self._grain(e), mix(self.plans[tr[0]].expo(t), self.plans[tr[1]].expo(t), tr[2]))
        return finir(img, i, self._grain(p.etalon), p.expo(t))

    def _grain(self, e):
        """Étalonnage avec le grain du film (GRAIN dans film.py)."""
        if self.grain == 1.0:
            return e
        from .base import ETALONNAGES as E
        e = list(E[e] if isinstance(e, str) else e)
        e[4] *= self.grain
        return tuple(e)

    # -- contrôles
    def audit(self, pas_=3):
        pb = {}
        Y.A_SEC[0] = True
        img = np.zeros((H, W, 3), np.float32)
        for i in range(0, self.NF, pas_):
            t = i / FPS
            Y.JOURNAL = []
            k = self.index(t)
            for j in (k - 1, k, k + 1):
                if 0 <= j < len(self.plans) and (j == k or abs(t - self.plans[max(j, k)].t0) < self.duree_tr(max(j, k)) / 2):
                    self.prets(j)
                    for c in self.plans[j].cartons:
                        c.dessiner(img, t)
            self.plans[k].textes(img, t)
            if self.texte_fixe:
                self.repere.dessiner(img, t, 1 - pas(self.fin_rep - .3, self.fin_rep, t))
                self.st.dessiner(img, t, 1 - pas(self.st_fin - .15, self.st_fin, t))
            for cle in Y.audit_zones(Y.JOURNAL):
                pb.setdefault(cle, round(t, 2))
        Y.JOURNAL, Y.A_SEC[0] = None, False
        return pb

    def sons_du_plan(self, k):
        """Bruitages du plan k : ceux de BANDE_SON = {nom du plan: fonction(plan)} si le film.py écrit sa bande-son à part, sinon Plan.sons()."""
        self.prets(k)
        p = self.plans[k]
        partition = getattr(self.m, "BANDE_SON", None) or {}
        return partition[p.nom](p) if p.nom in partition else p.sons()

    def bruitages(self):
        """Tous les bruitages du film : [(instant, nom, paramètres, plan)] (leurs instants sont calculés dans preparer())."""
        return [(float(t), nom, par, p.nom) for k, p in enumerate(self.plans) for t, nom, par in self.sons_du_plan(k)]

    def moments(self):
        ts = [0.0]
        for p in self.plans:
            self.prets(self.plans.index(p))
            ts += p.moments()
        return sorted(min(max(x, 0), self.DUR - 1 / FPS) for x in ts)

    def planche(self, chemin, ts=None, cols=6, tw=360):
        from PIL import Image
        ts = ts or self.moments()
        th = tw * 16 // 9
        rows = (len(ts) + cols - 1) // cols
        f = np.zeros((rows * (th + 8), cols * (tw + 8), 3), np.uint8)
        for q, t in enumerate(ts):
            r, c = divmod(q, cols)
            im = cv2.resize(self.frame(int(t * FPS)), (tw, th), interpolation=cv2.INTER_AREA)
            f[r * (th + 8) + 4:r * (th + 8) + 4 + th, c * (tw + 8) + 4:c * (tw + 8) + 4 + tw] = im
            cv2.putText(f, f"{t:.1f} {self.plans[self.index(t)].nom}", (c * (tw + 8) + 10, r * (th + 8) + 24), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 0), 1, cv2.LINE_AA)
        Image.fromarray(f).save(chemin, quality=88)
        return chemin
