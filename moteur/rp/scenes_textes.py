# -*- coding: utf-8 -*-
"""Scène « tableau » de la série « UN RÉCIT, DEUX TEXTES » : la Bible et le Coran face à face, ligne par ligne.

spec : lignes [{quand, sujet, bible, coran, accord: true | false}], 4 au plus. « accord » colore le sujet : vert =
les deux textes le disent, ambre = ils diffèrent (jamais un verdict sur ce qui est vrai)."""
from .base import (WHITE, AMBER, CYAN, GREEN, LIGHT, F_DBLACK, F_DBOLD, sstep, eout, txt, compose_glow, crisp_fill,
                   crisp_lines, rrect)
from .scenes import Scene, _ajuste


class Tableau(Scene):
    type = "tableau"
    XB, XC, Y0, PAS = 262, 602, 762, 88

    def preparer(self):
        super().preparer()
        self.lg = [dict(x, t=self.q(x.get("quand"), self.s0)) for x in self.spec.get("lignes", [])]
        cel = [str(x.get(k, "")) for x in self.lg for k in ("bible", "coran")]
        self.sz = min([_ajuste(c, F_DBLACK, 40, 312) for c in cel] or [40])

    def rendre(self, t):
        cv, gl = self.fond(t)
        a0 = sstep(self.s0, self.s0 + .3, t) if self.s0 > 0 else 1.0
        n = len(self.lg)
        crisp_fill(cv, [rrect(92, self.Y0 - 92, 772, self.Y0 + (n - 1) * self.PAS + 56, 22)], (0.03, 0.02, 0.03),
                   .72 * a0)
        compose_glow(cv, gl)
        crisp_lines(cv, [[(432, self.Y0 - 74), (432, self.Y0 + (n - 1) * self.PAS + 40)]], LIGHT, .3 * a0, 2)
        txt(cv, "BIBLE", self.XB, self.Y0 - 60, 32, F_DBOLD, AMBER, a0, 0, 4.0)
        txt(cv, "CORAN", self.XC, self.Y0 - 60, 32, F_DBOLD, CYAN, a0, 0, 4.0)
        for k, x in enumerate(self.lg):
            a = sstep(x["t"] - .1, x["t"] + .25, t)
            if a <= .005:
                continue
            y = self.Y0 + k * self.PAS + 14 * (1 - eout((t - x["t"]) / .35))
            txt(cv, x["sujet"], 432, y - 18, 24, F_DBOLD, GREEN if x.get("accord") else AMBER, a, 0, 2.0)
            txt(cv, x["bible"], self.XB, y + 22, self.sz, F_DBLACK, WHITE, a)
            txt(cv, x["coran"], self.XC, y + 22, self.sz, F_DBLACK, WHITE, a)
        self.dessiner_titres(cv, t)
        return cv

    def moments(self):
        return super().moments() + [x["t"] + .6 for x in self.lg]

    def evenements(self):
        return super().evenements() + [dict(t=x["t"], type="pop_doux") for x in self.lg]


TYPES = {"tableau": Tableau}
