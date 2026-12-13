# -*- coding: utf-8 -*-
"""Scènes « enquête TV » de la série LA SCIENCE DANS L'ASSIETTE (thème cuisine). Même principe que scenes.py :
une scène = un bloc (ou un plan d'un bloc), chaque élément apparaît sur un mot de la narration.

- duel     : deux cas côte à côte (gauche / droite), étiquette, valeur, verdict ✗ / ✓ ;
- jauge    : thermomètre vertical, niveaux animés, repères (« plafond »), bandes de température ;
- reaction : deux réactifs qui se rencontrent, choc, nuage de produits ;
- etapes   : liste numérotée de gestes (l'astuce), coche à chaque étape.

Zones : sous y = 840 aucun texte au-delà de x = 780 (boutons TikTok) : les étiquettes des objets de droite sont
au-dessus de 840."""
import math

import numpy as np

from . import objets as O
from .base import (CX, WHITE, AMBER, CYAN, LIGHT, GREEN, F_DBLACK, F_DBOLD, F_SEMI, text_width, couleur, clamp,
                   sstep, eout, eback, lerp, txt, compose_glow, crisp_lines, crisp_fill, crisp_dot, circle_poly,
                   gcircle, add_pts_col, rrect)
from .scenes import Scene, _ajuste

ROUGE = np.array([1.00, 0.32, 0.30], np.float32)
XMAX_BAS = 772


def _punch(t, s0):
    """Petite poussée de caméra à l'entrée du plan (rythme reportage)."""
    return 1 + 0.08 * (1 - eout((t - s0) / 0.4))


def verdict(cv, gl, x, y, r, kind, a):
    """Pastille ✓ (vert) ou ✗ (rouge), dessinée (pas un texte)."""
    if a <= 0.005 or r < 2:
        return
    col = GREEN if kind == "oui" else ROUGE
    crisp_dot(cv, x, y, r, col * 0.85, a)
    gcircle(gl, (x, y), r * 1.3, col * 0.35 * a, -1)
    if kind == "oui":
        crisp_lines(cv, [[(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)]],
                    WHITE, a, max(int(r * 0.22), 3))
    else:
        d = r * 0.38
        crisp_lines(cv, [[(x - d, y - d), (x + d, y + d)], [(x - d, y + d), (x + d, y - d)]], WHITE, a,
                    max(int(r * 0.22), 3))


# ==================================================================== duel : deux cas côte à côte
class Duel(Scene):
    """spec : gauche / droite {objet, quand, texte, texte_quand, valeur, valeur_quand, couleur, verdict ("oui" |
    "non"), verdict_quand, taille}, vs (bool), vs_quand ; plus titres, infos, chiffres comme toutes les scènes."""
    type = "duel"
    XS = (290, 790)
    Y_OBJ, Y_LAB, Y_VAL = 985, 742, 796

    def preparer(self):
        super().preparer()
        self.cotes = []
        for cle, x in zip(("gauche", "droite"), self.XS):
            c = dict(self.spec.get(cle) or {})
            c["x"] = x
            c["t"] = self.q(c.get("quand"), self.s0)
            c["t_lab"] = self.q(c.get("texte_quand") or c.get("quand"), c["t"])
            c["t_val"] = self.q(c.get("valeur_quand"), c["t"]) if c.get("valeur") else None
            c["t_ver"] = self.q(c.get("verdict_quand")) if c.get("verdict") else None
            self.cotes.append(c)
        self.t_vs = self.q(self.spec.get("vs_quand"), self.s0) if self.spec.get("vs") else None

    def rendre(self, t):
        cv, gl = self.fond(t)
        dim = 1 - 0.45 * self.chiffre_visible(t)
        prog = clamp((t - self.s0) / max(self.s1 - self.s0, 1))
        pu = _punch(t, self.s0)
        a_sep = sstep(self.s0, self.s0 + 0.4, t) * dim
        crisp_lines(cv, [[(540, 730), (540, 1130)]], LIGHT, 0.30 * a_sep, 3)
        for c in self.cotes:
            if not c.get("objet"):
                continue
            a = sstep(c["t"] - 0.15, c["t"] + 0.3, t)
            if a <= 0.005:
                continue
            e = eback((t - c["t"] + 0.1) / 0.55) if c["t"] > 0 else 1.0
            R = 148 * float(c.get("taille", 1.0)) * (0.75 + 0.25 * e) * pu * (1 + 0.04 * prog)
            O.dessiner(cv, gl, c["objet"], c["x"], self.Y_OBJ, R, a * dim, t)
        for c in self.cotes:
            if c["t_ver"] is not None:
                k = eback((t - c["t_ver"] + 0.05) / 0.4)
                av = sstep(c["t_ver"] - 0.05, c["t_ver"] + 0.15, t) * dim
                verdict(cv, gl, c["x"] + 118, 868, 40 * max(k, 0.05), c["verdict"], av)
        compose_glow(cv, gl)
        kz = 1 - self.zone_chiffres(t)
        for c in self.cotes:
            if c.get("texte"):
                a = sstep(c["t_lab"] - 0.05, c["t_lab"] + 0.25, t) * dim * kz
                sz = _ajuste(c["texte"], F_DBOLD, 36, 330, 3.0)
                txt(cv, c["texte"], c["x"], self.Y_LAB, sz, F_DBOLD, couleur(c.get("couleur"), "clair"), a, 0, 3.0)
            if c.get("valeur") and c["t_val"] is not None:
                a = sstep(c["t_val"] - 0.05, c["t_val"] + 0.25, t) * dim * kz
                sz = _ajuste(c["valeur"], F_DBLACK, 50, 330)
                txt(cv, c["valeur"], c["x"], self.Y_VAL, sz, F_DBLACK, couleur(c.get("couleur_valeur"), "blanc"), a)
        if self.t_vs is not None:
            a = sstep(self.t_vs - 0.05, self.t_vs + 0.25, t) * dim
            crisp_dot(cv, 540, self.Y_OBJ, 34, (0.10, 0.07, 0.05), 0.9 * a)
            crisp_lines(cv, [circle_poly(540, self.Y_OBJ, 34, 40)], AMBER, 0.9 * a, 3, True)
            txt(cv, "VS", 540, self.Y_OBJ, 30, F_DBLACK, AMBER, a)
        self.dessiner_titres(cv, t)
        self.dessiner_infos(cv, t)
        self.dessiner_chiffres(cv, t)
        return cv

    def moments(self):
        ts = super().moments() + [c["t"] + 0.6 for c in self.cotes]
        ts += [c["t_ver"] + 0.5 for c in self.cotes if c["t_ver"] is not None]
        return ts

    def evenements(self):
        ev = super().evenements()
        for c in self.cotes:
            if c["t"] > self.t_debut + 0.2:
                ev.append(dict(t=c["t"], type="apparition"))
            if c["t_ver"] is not None:
                ev.append(dict(t=c["t_ver"], type="coche" if c["verdict"] == "oui" else "refus"))
        return ev


# ==================================================================== jauge : thermomètre
class Jauge(Scene):
    """Thermomètre vertical. spec : min, max, unite (« °C »), graduations [valeurs étiquetées à gauche],
    niveaux [{quand, valeur}] (le liquide monte ou descend d'un niveau au suivant), reperes [{valeur, texte, quand,
    couleur, style: "plafond"}], bandes [{de, a, texte, quand, couleur}], objet / objets (à droite, en bas)."""
    type = "jauge"
    X = 300
    Y0, Y1 = 1062, 772             # bas et haut de la colonne graduée
    XO, YO = 775, 1010             # objet d'accompagnement

    def preparer(self):
        super().preparer()
        sp = self.spec
        self.vmin, self.vmax = float(sp.get("min", 0)), float(sp.get("max", 200))
        self.unite = sp.get("unite", "°C")
        self.niv = sorted([dict(n, t=self.q(n.get("quand"), self.s0)) for n in sp.get("niveaux", [])],
                          key=lambda n: n["t"])
        self.rep = [dict(r, t=self.q(r.get("quand"), self.s0)) for r in sp.get("reperes", [])]
        self.ban = [dict(b, t=self.q(b.get("quand"), self.s0)) for b in sp.get("bandes", [])]
        self.objs = []
        if sp.get("objet"):
            self.objs.append(dict(objet=sp["objet"], t=self.s0, t_fin=None, dx=0, dy=0, taille=1.0))
        for o in sp.get("objets", []):
            self.objs.append(dict(objet=o["objet"], t=self.q(o.get("quand"), self.s0),
                                  t_fin=self.q(o["jusqua"]) if o.get("jusqua") else None, dx=o.get("dx", 0),
                                  dy=o.get("dy", 0), taille=o.get("taille", 1.0)))

    def y(self, v):
        return self.Y0 - (float(v) - self.vmin) / (self.vmax - self.vmin) * (self.Y0 - self.Y1)

    def niveau(self, t):
        if not self.niv:
            return self.vmin
        v = float(self.niv[0].get("de", self.vmin))
        for n in self.niv:
            d = float(n.get("duree", 1.1))
            v = lerp(v, float(n["valeur"]), eout((t - n["t"] + 0.1) / d))
        return v

    def rendre(self, t):
        cv, gl = self.fond(t)
        dim = 1 - 0.45 * self.chiffre_visible(t)
        a_in = sstep(self.s0, self.s0 + 0.35, t) if self.s0 > 0 else 1.0
        X, Y0, Y1 = self.X, self.Y0, self.Y1
        # objets d'accompagnement (casserole, poêle…)
        for o in self.objs:
            a = sstep(o["t"] - 0.15, o["t"] + 0.3, t)
            if o["t_fin"] is not None:
                a *= 1 - sstep(o["t_fin"] - 0.2, o["t_fin"] + 0.2, t)
            if a > 0.005:
                e = eback((t - o["t"] + 0.1) / 0.55) if o["t"] > 0 else 1.0
                O.dessiner(cv, gl, o["objet"], self.XO + o["dx"], self.YO + o["dy"],
                           128 * o["taille"] * (0.75 + 0.25 * e), a * dim, t)
        # bandes de température (derrière le tube)
        for b in self.ban:
            a = sstep(b["t"] - 0.1, b["t"] + 0.4, t) * dim * a_in
            if a <= 0.005:
                continue
            ya, yb = self.y(b["a"]), self.y(b["de"])
            col = couleur(b.get("couleur"), "ambre")
            w = 1 - eout((t - b["t"]) / 0.6) if b["t"] > 0 else 0.0
            xr = X + 40 + (560 - 40) * (1 - w)
            sl = b.get("seuil")
            if sl:                              # zone du seuil en dégradé (incertitude), plein au-delà
                n = 8
                for j in range(n):
                    v0 = sl[0] + (sl[1] - sl[0]) * j / n
                    v1 = sl[0] + (sl[1] - sl[0]) * (j + 1) / n
                    crisp_fill(cv, [np.array([[X - 40, self.y(v1)], [xr, self.y(v1)], [xr, self.y(v0)],
                                              [X - 40, self.y(v0)]])], col, 0.20 * a * (j + 0.5) / n)
                ys = self.y(sl[1])
                crisp_fill(cv, [np.array([[X - 40, ya], [xr, ya], [xr, ys], [X - 40, ys]])], col, 0.20 * a)
                crisp_lines(cv, [[(X - 40, ya), (xr, ya)]], col, 0.8 * a, 2)
                seg, x = [], X - 40
                while x < xr:
                    seg.append([(x, yb), (min(x + 12, xr), yb)])
                    x += 22
                crisp_lines(cv, seg, col, 0.6 * a, 2)
            else:
                crisp_fill(cv, [np.array([[X - 40, ya], [xr, ya], [xr, yb], [X - 40, yb]])], col, 0.20 * a)
                crisp_lines(cv, [[(X - 40, ya), (xr, ya)], [(X - 40, yb), (xr, yb)]], col, 0.8 * a, 2)
            gcircle(gl, (X, (ya + yb) / 2), 50, col * 0.25 * a, -1)
        # tube
        tube = rrect(X - 27, Y1 - 30, X + 27, Y0 + 10, 27, 8)
        crisp_fill(cv, [tube], (0.10, 0.08, 0.07), 0.85 * a_in)
        crisp_lines(cv, [tube], (0.85, 0.88, 0.92), 0.7 * a_in, 3, True)
        crisp_fill(cv, [circle_poly(X, Y0 + 44, 48, 48)], (0.10, 0.08, 0.07), 0.85 * a_in)
        crisp_lines(cv, [circle_poly(X, Y0 + 44, 48, 48)], (0.85, 0.88, 0.92), 0.7 * a_in, 3, True)
        # liquide : bleu froid → ambre → rouge chaud selon la valeur
        v = self.niveau(t)
        u = clamp((v - self.vmin) / (self.vmax - self.vmin))
        col = (np.array([0.35, 0.65, 1.0]) * (1 - clamp(u * 1.6)) + np.array([1.0, 0.45, 0.22]) * clamp(u * 1.6))
        col = col.astype(np.float32)
        yv = self.y(v)
        crisp_fill(cv, [circle_poly(X, Y0 + 44, 37, 40)], col, a_in)
        if Y0 + 20 - yv > 2:
            crisp_fill(cv, [rrect(X - 14, yv, X + 14, Y0 + 28, 13, 6)], col, a_in)
        gcircle(gl, (X, (yv + Y0) / 2), 46, col * 0.30 * a_in, -1)
        gcircle(gl, (X, Y0 + 44), 54, col * 0.35 * a_in, -1)
        # graduations
        pas = float(self.spec.get("pas", (self.vmax - self.vmin) / 10))
        ticks = []
        g = self.vmin
        while g <= self.vmax + 1e-6:
            yy = self.y(g)
            ticks.append([(X + 27, yy), (X + 40, yy)])
            g += pas
        crisp_lines(cv, ticks, LIGHT, 0.5 * a_in, 2)
        # repères (lignes horizontales)
        for r in self.rep:
            a = sstep(r["t"] - 0.05, r["t"] + 0.3, t) * dim * a_in
            if a <= 0.005:
                continue
            yy = self.y(r["valeur"])
            c = couleur(r.get("couleur"), "cyan")
            segs = []
            x = X + 40
            while x < 620:
                segs.append([(x, yy), (min(x + 16, 620), yy)])
                x += 26
            crisp_lines(cv, segs, c, 0.85 * a, 3)
            if r.get("style") == "plafond":
                fl = clamp((t - r["t"]) / 0.6)
                if 0 < fl < 1:
                    gcircle(gl, (X + 200, yy), 60 + 160 * fl, c * (1 - fl) * 0.6, 3)
        compose_glow(cv, gl)
        # étiquettes de graduation (à gauche du tube)
        for g in self.spec.get("graduations", []):
            yy = self.y(g)
            s = f"{int(g) if float(g).is_integer() else g} {self.unite}"
            txt(cv, s, X - 44, yy, 28, F_DBOLD, LIGHT, 0.85 * a_in * dim, 1, 2.0)
        # textes des repères et des bandes (à droite du tube : bord droit ≤ 772 sous y = 840)
        for r in self.rep:
            if not r.get("texte"):
                continue
            a = sstep(r["t"] + 0.1, r["t"] + 0.4, t) * dim * a_in
            yy = self.y(r["valeur"]) - 26
            sz = _ajuste(r["texte"], F_DBOLD, 32, XMAX_BAS - (X + 48) - 4, 2.0)
            txt(cv, r["texte"], X + 48, yy, sz, F_DBOLD, couleur(r.get("couleur"), "cyan"), a, -1, 2.0)
        for b in self.ban:
            if not b.get("texte"):
                continue
            a = sstep(b["t"] + 0.2, b["t"] + 0.5, t) * dim * a_in
            yy = self.y(b["a"]) - 26
            lim = (XMAX_BAS if yy + 20 > 840 else 950) - (X + 48)
            sz = _ajuste(b["texte"], F_DBOLD, 32, lim, 2.0)
            txt(cv, b["texte"], X + 48, yy, sz, F_DBOLD, couleur(b.get("couleur"), "ambre"), a, -1, 2.0)
        self.dessiner_titres(cv, t)
        self.dessiner_infos(cv, t)
        self.dessiner_chiffres(cv, t)
        return cv

    def moments(self):
        return super().moments() + [n["t"] + 1.0 for n in self.niv] + [r["t"] + 0.6 for r in self.rep] + \
            [b["t"] + 0.7 for b in self.ban]

    def evenements(self):
        ev = super().evenements()
        for n in self.niv:
            ev.append(dict(t=n["t"] - 0.1, type="montee", fin=n["t"] + float(n.get("duree", 1.1)) * 0.8))
        for r in self.rep:
            ev.append(dict(t=r["t"], type="impact_doux" if r.get("style") != "plafond" else "impact"))
        for b in self.ban:
            ev.append(dict(t=b["t"], type="pop"))
        return ev


# ==================================================================== réaction : deux réactifs, un choc, des produits
class Reaction(Scene):
    """spec : gauche / droite {objet, texte}, choc (repère : rencontre au centre), produits {quand (défaut : choc),
    objet (défaut : aromes)}, apres {objet, quand} (objet qui apparaît au centre après, ex. un steak saisi)."""
    type = "reaction"
    XG, XD, YR = 270, 810, 985
    Y_LAB = 742

    def preparer(self):
        super().preparer()
        sp = self.spec
        self.g, self.d = dict(sp.get("gauche") or {}), dict(sp.get("droite") or {})
        self.t_choc = self.q(sp.get("choc"), self.t_debut + 1.5)
        pr = sp.get("produits") or {}
        self.t_prod = self.q(pr.get("quand"), self.t_choc) if pr.get("quand") else self.t_choc
        self.prod = pr.get("objet", {"type": "aromes"})
        ap = sp.get("apres") or {}
        self.apres = ap.get("objet")
        self.t_apres = self.q(ap.get("quand"), self.t_choc + 1.5) if self.apres else None

    def rendre(self, t):
        cv, gl = self.fond(t)
        dim = 1 - 0.45 * self.chiffre_visible(t)
        a_in = sstep(self.s0, self.s0 + 0.35, t) if self.s0 > 0 else 1.0
        u = clamp((t - self.s0) / max(self.t_choc - self.s0, 0.3))
        k = u ** 2.2                                   # accélération vers le choc
        a_reac = a_in * (1 - sstep(self.t_choc, self.t_choc + 0.45, t))
        for (sp, x0, sgn) in ((self.g, self.XG, 1), (self.d, self.XD, -1)):
            if sp.get("objet") and a_reac > 0.005:
                x = lerp(x0, CX - sgn * 70, k)
                wob = 6 * math.sin(t * 7 + sgn)
                O.dessiner(cv, gl, sp["objet"], x, self.YR + wob, 135, a_reac * dim, t)
        if self.t_choc - 0.05 <= t <= self.t_choc + 0.9:
            fl = clamp((t - self.t_choc) / 0.9)
            gcircle(gl, (CX, self.YR), 40 + 380 * eout(fl), AMBER * (1 - fl) * 0.9, 6)
            gcircle(gl, (CX, self.YR), 90 * (1 - fl), np.array([1.0, 0.9, 0.7]) * (1 - fl), -1)
        ap = sstep(self.t_prod - 0.05, self.t_prod + 0.5, t)
        if ap > 0.005:
            exp = 0.25 + 1.0 * eout((t - self.t_prod) / 1.4)
            a_p = ap * (1 - (0.6 * sstep(self.t_apres, self.t_apres + 0.6, t) if self.t_apres else 0))
            O.dessiner(cv, gl, dict(self.prod, expansion=exp), CX, self.YR - 10, 290, a_p * dim, t)
        if self.apres:
            aa = sstep(self.t_apres - 0.1, self.t_apres + 0.4, t)
            if aa > 0.005:
                e = eback((t - self.t_apres + 0.1) / 0.55)
                O.dessiner(cv, gl, self.apres, CX, self.YR + 20, 150 * (0.75 + 0.25 * e), aa * dim, t)
        compose_glow(cv, gl)
        kz = 1 - self.zone_chiffres(t)
        for (sp, x0) in ((self.g, 300), (self.d, 780)):
            if sp.get("texte"):
                a = a_reac * dim * kz * sstep(self.s0 + 0.1, self.s0 + 0.4, t) if self.s0 > 0 else a_reac * dim * kz
                sz = _ajuste(sp["texte"], F_DBOLD, 36, 330, 3.0)
                txt(cv, sp["texte"], x0, self.Y_LAB, sz, F_DBOLD, couleur(sp.get("couleur"), "clair"), a, 0, 3.0)
        self.dessiner_titres(cv, t)
        self.dessiner_infos(cv, t)
        self.dessiner_chiffres(cv, t)
        return cv

    def moments(self):
        ts = super().moments() + [self.t_choc - 0.4, self.t_choc + 0.8]
        if self.t_apres:
            ts.append(self.t_apres + 0.6)
        return ts

    def evenements(self):
        ev = super().evenements()
        ev.append(dict(t=self.s0 + 0.1, type="montee", fin=self.t_choc))
        ev.append(dict(t=self.t_choc, type="choc"))
        if self.t_apres:
            ev.append(dict(t=self.t_apres, type="apparition"))
        return ev


# ==================================================================== étapes : l'astuce, geste par geste
class Etapes(Scene):
    """spec : etapes [{quand, texte, objet (petit, facultatif), coche (défaut true)}] : lignes numérotées."""
    type = "etapes"
    Y_PREM, PAS = 790, 118
    XB, XT = 165, 222

    def preparer(self):
        super().preparer()
        self.et = [dict(e, t=self.q(e.get("quand"), self.s0)) for e in self.spec.get("etapes", [])]
        # une seule taille pour toutes les lignes (la plus petite qui tient partout)
        self.sz = 50
        for k, e in enumerate(self.et):
            y = self.Y_PREM + k * self.PAS
            lim = (XMAX_BAS if y + 25 > 840 else 950) - self.XT - (64 if e.get("coche", True) else 0)
            self.sz = min(self.sz, _ajuste(e["texte"], F_DBLACK, 50, lim, 1.0))

    def rendre(self, t):
        cv, gl = self.fond(t)
        dim = 1 - 0.45 * self.chiffre_visible(t)
        for k, e in enumerate(self.et):
            a = sstep(e["t"] - 0.1, e["t"] + 0.25, t) * dim
            if a <= 0.005:
                continue
            y = self.Y_PREM + k * self.PAS
            pop = eback((t - e["t"] + 0.05) / 0.4)
            crisp_dot(cv, self.XB, y, 36 * max(pop, 0.05), AMBER, a)
            gcircle(gl, (self.XB, y), 46, AMBER * 0.35 * a, -1)
            if e.get("objet"):
                O.dessiner(cv, gl, e["objet"], 880, y, 46, a, t)
        compose_glow(cv, gl)
        for k, e in enumerate(self.et):
            a = sstep(e["t"] - 0.1, e["t"] + 0.25, t) * dim
            if a <= 0.005:
                continue
            y = self.Y_PREM + k * self.PAS
            txt(cv, str(k + 1), self.XB, y, 44, F_DBLACK, (0.10, 0.06, 0.03), a)
            sz = self.sz
            glisse = 30 * (1 - eout((t - e["t"]) / 0.35))
            txt(cv, e["texte"], self.XT + glisse, y, sz, F_DBLACK, WHITE, a, -1, 1.0)
            if e.get("coche", True):
                w = text_width(e["texte"], F_DBLACK, sz, 1.0)
                ac = sstep(e["t"] + 0.45, e["t"] + 0.6, t) * dim
                kk = eback((t - e["t"] - 0.45) / 0.35)
                verdict(cv, gl, self.XT + w + 40, y, 22 * max(kk, 0.05), "oui", ac)
        self.dessiner_titres(cv, t)
        self.dessiner_infos(cv, t)
        self.dessiner_chiffres(cv, t)
        return cv

    def moments(self):
        return super().moments() + [e["t"] + 0.7 for e in self.et]

    def evenements(self):
        ev = super().evenements()
        for e in self.et:
            ev.append(dict(t=e["t"], type="pop"))
            if e.get("coche", True):
                ev.append(dict(t=e["t"] + 0.5, type="coche"))
        return ev


TYPES = {"duel": Duel, "jauge": Jauge, "reaction": Reaction, "etapes": Etapes}
