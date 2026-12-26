# -*- coding: utf-8 -*-
"""Objets en vraie perspective : livre ouvert dont les pages tournent, portes à deux battants, rouleau, disque.
Repère 3D : x à droite, y vers le haut, z vers le spectateur. Unité libre (page de livre = 1 de large)."""
import functools
import math

import numpy as np

from . import noyau as N
from . import ornement as O
from .base import W, H, TAU, Dessin, col, decoupe, mix, papier, vers8, flou


class Cam3D:
    def __init__(self, pos=(0, 2.2, 3.2), cible=(0, 0, 0), focale=1500, cx=W / 2, cy=H / 2, roulis=0.0):
        self.pos = np.array(pos, float)
        f = np.array(cible, float) - self.pos
        f /= np.linalg.norm(f)
        r = np.cross(f, [0, 1, 0])
        r /= np.linalg.norm(r) + 1e-12
        u = np.cross(r, f)
        c, s = math.cos(roulis), math.sin(roulis)
        self.r, self.u, self.f = r * c + u * s, u * c - r * s, f
        self.fo, self.cx, self.cy = focale, cx, cy

    def proj(self, P):
        q = np.asarray(P, float) - self.pos
        z = q @ self.f
        zz = np.maximum(z, 1e-3)
        return np.column_stack([self.cx + (q @ self.r) / zz * self.fo, self.cy - (q @ self.u) / zz * self.fo, np.where(z > .05, z, 0)])


def grille(nu, nv):
    t = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            t += [(a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1)]
    return np.array(t, np.int32)


_G = {}


def nappe(img, zb, cam, P, tex, lum=(1, 1, 1), op=1.0, mode=0, uv=None):
    """Surface (nv+1, nu+1, 3) texturée ; lum : gain (nv+1, nu+1, 3), (3,) ou nombre."""
    nv, nu = P.shape[0] - 1, P.shape[1] - 1
    if (nu, nv) not in _G:
        _G[(nu, nv)] = grille(nu, nv)
    s = cam.proj(P.reshape(-1, 3))
    h, w = tex.shape[:2]
    if uv is None:
        u = np.tile(np.linspace(0, w, nu + 1), nv + 1)
        v = np.repeat(np.linspace(0, h, nv + 1), nu + 1)
    else:
        u, v = uv[..., 0].ravel() * w, uv[..., 1].ravel() * h
    L = np.broadcast_to(np.asarray(lum, float), P.shape).reshape(-1, 3) if np.ndim(lum) != 2 else np.repeat(np.asarray(lum).reshape(-1, 1), 3, 1)
    N.maillage(img, tex, np.column_stack([s, u, v, L]), _G[(nu, nv)], zb, op, mode)


def normales(P):
    du = np.gradient(P, axis=1)
    dv = np.gradient(P, axis=0)
    n = np.cross(du, dv)
    return n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-9)


# ---------------------------------------------------------------- pages
def _lignes(d, x0, x1, y0, y1, n, sens, graine, ep, c, marges=None):
    """Lignes d'écriture abstraites (tirets de longueur variable) ; jamais de faux texte sacré."""
    r = np.random.default_rng(graine)
    k = d.c
    d.couleur(c)
    k.set_line_width(ep)
    for i in range(n):
        y = mix(y0, y1, (i + .5) / n)
        a, b = x0, x1
        if marges:
            a, b = marges(y, a, b)
        x = a if sens > 0 else b
        fin = b if sens > 0 else a
        if i % 7 == 6:
            fin = mix(x, fin, r.uniform(.5, .8))
        while (fin - x) * sens > ep * 2:
            L = min(r.uniform(ep * 3, ep * 11), abs(fin - x))
            dy = r.normal(0, ep * .10)
            k.move_to(x, y + dy)
            k.line_to(x + sens * L, y + dy)
            if r.uniform() < .5:
                q = x + sens * L * r.uniform(.2, .8)
                k.move_to(q, y + dy)
                k.line_to(q + ep * .1, y - ep * r.choice([1.4, 1.1, -1.1]))
            x += sens * (L + ep * 2.1)
    k.stroke()


@functools.lru_cache(maxsize=8)
def page(genre="bible", cote="gauche", w=760, h=1040, graine=1, lettrine=True, ech=1.0, lettre="", texte=None):
    """Texture d'une page. genre « bible » : parchemin, lettrine et rinceaux ; « coran » : cadre géométrique, repères de
    versets dorés, lignes de droite à gauche."""
    WW, HH = int(w * ech), int(h * ech)

    def nd():
        d = Dessin(WW, HH)
        d.c.scale(ech, ech)
        return d
    y = np.linspace(0, 1, HH, dtype=np.float32)[:, None, None]
    x = np.linspace(0, 1, WW, dtype=np.float32)[None, :, None]
    base = col("F0DDB4") if genre == "bible" else col("F3E8CC")
    rgb = np.broadcast_to(base, (HH, WW, 3)) * (1 - .10 * y)
    bx = np.minimum(np.minimum(x, 1 - x) * w, np.minimum(y, 1 - y) * h)
    rgb = rgb * (1 - .20 * np.exp(-bx / 46)) * (1 + .040 * papier(HH, WW, 3, dy=graine * 40)[..., None])
    im = vers8(rgb, np.ones((HH, WW), np.float32))
    r = np.random.default_rng(graine)
    d = nd()
    if genre == "bible":
        m = 86
        encre = "3B2618"
        if lettrine and cote == "gauche":
            L = 250

            def marges(yy, u, v):
                return (u + L + 26, v) if yy < 150 + L + 14 else (u, v)
            if texte:
                im = _texte_page(im, texte, ech, m + 26, w - m + 6, 140, L + 24, lettre)
            else:
                _lignes(d, m + 30, w - m, 140, h - 110, 32, 1, graine, 5.6, encre, marges)
        else:
            mi = w / 2
            _lignes(d, m, mi - 22, 120, h - 110, 32, 1, graine, 5.4, encre)
            _lignes(d, mi + 22, w - m, 120, h - 110, 32, 1, graine + 5, 5.4, encre)
        if not texte:
            d.couleur("A8322A")
            for _ in range(5):
                q = r.integers(1, 24)
                d.rond(m + 12, 140 + (h - 250) * (q + .5) / 25, 7).plein()
        im = O._sur(im, d.rgba())
        if lettrine and cote == "gauche":
            im = O._sur(im, _lettrine_tex(nd, m + 26, 140, 250, ech, lettre))
        d = nd()
        X = 46 if cote == "gauche" else w - 46
        O.frise_vegetale(d, X, 90, X, h - 80, 30, 4)
        O.frise_vegetale(d, 130, h - 52, w - 120, h - 52, 26, 3.6)
        im = O._sur(im, decoupe(d.alpha(), "D9A036", "A86A18", ombre=(0, 2, 3, .35), relief=.18))
    else:
        for k, (b, c, e) in enumerate(((40, "16407A", 24), (40, "D9A036", 4), (66, "D9A036", 3), (82, "1E8F96", 7), (92, "D9A036", 2.5))):
            d.couleur(c)
            d.c.rectangle(b, b, w - 2 * b, h - 2 * b)
            d.trait(e)
        d.couleur("F2C860")
        for i in range(40):
            u = i / 40
            for (px, py) in ((40 + (w - 80) * u, 40), (40 + (w - 80) * u, h - 40), (40, 40 + (h - 80) * u), (w - 40, 40 + (h - 80) * u)):
                O.etoile(d, px, py, 9, 8, .6).plein()
        _lignes(d, 128, w - 128, 150 if lettrine and cote == "droite" else 122, h - 122, 21, -1, graine, 6.6, "2A2018",
                (lambda yy, u, v: (v, v) if (lettrine and cote == "droite" and yy < 285) else (u, v)))
        im = O._sur(im, d.rgba())
        d = nd()
        for i in range(9):
            yy = mix(150, h - 122, (r.integers(4, 21) + .5) / 21)
            xx = r.uniform(170, w - 170)
            O.petales(d, xx, yy, 8, 17, 8).plein()
            d.rond(xx, yy, 11).plein()
        if lettrine and cote == "droite":
            d.c.set_fill_rule(0)
            O.arc_brise(d.c, w / 2, 284, 0, 0)
            d.c.new_path()
        im = O._sur(im, decoupe(d.alpha(), "F2C860", "C98A2A", ombre=(0, 2, 3, .35), relief=.18))
        if lettrine and cote == "droite":
            d = nd()
            d.c.rectangle(112, 112, w - 224, 158)
            d.plein()
            im = O._sur(im, decoupe(d.alpha(), "1B4C92", "102C60", bord=("F2C860", .5, 2), ombre=(0, 3, 5, .4)))
            d = nd()
            seg = O.etoiles8(53, 6, 1)
            d.c.rectangle(118, 118, w - 236, 146)
            d.c.clip()
            O.tracer_segments(d, seg, 1, 3.2, w / 2, 191)
            im = O._sur(im, decoupe(d.alpha(), "FFE3A3", "D9A036", ombre=(0, 2, 2, .4)))
    f = im.astype(np.float32)
    f[:2], f[-2:], f[:, :2], f[:, -2:] = 0, 0, 0, 0
    return f.astype(np.uint8)


def _texte_page(im, versets, ech, x0, x1, y0, L, lettre, corps=25.5, inter=33.0):
    """Vrai texte composé et justifié autour de la lettrine : versets = ((numéro, texte), …) ; texte du domaine public
    seulement, relu à la source. La première lettre est portée par la lettrine."""
    from PIL import Image, ImageDraw
    from .typo import police
    H_, W_ = im.shape[:2]
    noir, rouge = Image.new("L", (W_, H_), 0), Image.new("L", (W_, H_), 0)
    dn, dr = ImageDraw.Draw(noir), ImageDraw.Draw(rouge)
    f, fg, fn = police("livre", int(corps * ech)), police("titre", int(corps * 1.32 * ech)), police("livre", int(corps * .74 * ech))
    mots = []
    for num, t in versets:
        if num != 1:
            mots.append((str(num), "n"))
        for k, q in enumerate(t.split()):
            if num == 1 and k == 0 and lettre:
                q = q[len(lettre):]
            mots.append((q, "g" if num == 1 and k < 2 else "t"))
    F = dict(n=fn, g=fg, t=f)
    esp = f.getlength(" ")
    i, li = 0, 0
    while i < len(mots) and y0 + li * inter < 1040 - 104:
        y = (y0 + 24 + li * inter) * ech
        a = (x0 + (L if li * inter < L - 4 else 0)) * ech
        larg = x1 * ech - a
        j, w = i, 0.0
        while j < len(mots):
            q = F[mots[j][1]].getlength(mots[j][0]) + (esp if j > i else 0)
            if w + q > larg:
                break
            w += q
            j += 1
        j = max(j, i + 1)
        sup = (larg - w) / max(j - i - 1, 1) if j < len(mots) and larg - w < larg * .3 else 0
        x = a
        for q, g in mots[i:j]:
            (dr if g == "n" else dn).text((x, y - (6 * ech if g == "n" else 0)), q, font=F[g], fill=255, anchor="ls")
            x += F[g].getlength(q) + esp + sup
        i, li = j, li + 1
    A = np.asarray(noir, np.float32) / 255 * .92
    im = O._sur(im, decoupe(A, "2E1B10", "2E1B10", ombre=None, relief=0, grain=.12))
    return O._sur(im, decoupe(np.asarray(rouge, np.float32) / 255, "A8322A", "A8322A", ombre=None, relief=0, grain=.08))


def _lettrine_tex(nd, x, y, L, ech=1.0, lettre=""):
    """Grande initiale enluminée : cadre d'or, fond bleu, rinceaux, lettre dorée en relief."""
    d = nd()
    d.c.rectangle(x, y, L, L)
    d.plein()
    t = decoupe(d.alpha(), "E2AC44", "A86A18", ombre=(0, 3, 6, .4), relief=.16)
    d = nd()
    d.c.rectangle(x + 13, y + 13, L - 26, L - 26)
    d.plein()
    t = O._sur(t, decoupe(d.alpha(), "1D3F86", "10224E", ombre=None))
    d = nd()
    for sx, sy, a, s in ((.22, .24, 2.4, 1), (.78, .24, .7, -1), (.22, .76, 3.9, -1), (.78, .76, 5.5, 1)):
        O.volute(d, x + L * sx, y + L * sy, L * .19, a, s, 1.3, L * .017)
    t = O._sur(t, decoupe(d.alpha(), "D9A036", "A8741E", ombre=(0, 2, 3, .4)))
    if lettre:
        from PIL import Image, ImageDraw
        from .typo import police
        im = Image.new("L", (t.shape[1], t.shape[0]), 0)
        ImageDraw.Draw(im).text(((x + L / 2) * ech, (y + L * .845) * ech), lettre, font=police("titre", int(L * .98 * ech)), fill=255, anchor="ms")
        t = O._sur(t, decoupe(np.asarray(im, np.float32) / 255, "FFF0C0", "E0A038", bord=("FFFFFF", .5, 3), ombre=(0, 6, 9, .6), relief=.2,
                              y0=int(y * ech), y1=int((y + L) * ech)))
    return t


@functools.lru_cache(maxsize=4)
def _tranche(c0="E6D2A6", c1="B99A66"):
    h, w = 64, 512
    r = np.random.default_rng(2)
    l = np.repeat(r.normal(0, 1, (h, 1)), w, 1).astype(np.float32)
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    rgb = (col(c0) * (1 - g) + col(c1) * g) * (1 + .13 * l[..., None])
    return vers8(rgb, np.ones((h, w), np.float32))


@functools.lru_cache(maxsize=6)
def couverture(genre="bible", w=560, h=760):
    c0, c1 = ("6B2B1E", "35120D") if genre == "bible" else ("12406B", "081E3A")
    d = Dessin(w, h)
    d.c.rectangle(6, 6, w - 12, h - 12)
    d.plein()
    t = decoupe(d.alpha(), c0, c1, ombre=None, grain=.10)
    d = Dessin(w, h)
    for b, e in ((34, 5), (50, 2.5)):
        d.c.rectangle(b, b, w - 2 * b, h - 2 * b)
        d.trait(e)
    if genre == "bible":
        for x, y, a, s in ((120, 120, 2.4, 1), (w - 120, 120, .7, -1), (120, h - 120, 3.9, -1), (w - 120, h - 120, 5.5, 1)):
            O.volute(d, x, y, 62, a, s, 1.3, 5)
        O.petales(d, w / 2, h / 2, 30, 104, 8).trait(5)
        d.rond(w / 2, h / 2, 62).trait(4)
    else:
        d.c.rectangle(52, 52, w - 104, h - 104)
        d.c.clip()
        O.tracer_segments(d, O.etoiles8(118, 3, 4), 1, 5, w / 2, h / 2)
    return O._sur(t, decoupe(d.alpha(), "FFE3A3", "B9771F", ombre=(0, 2, 3, .5), relief=.2))


class Livre:
    """Livre ouvert posé dans le plan xz (dos le long de z), éclairé par une lueur qui sort de la reliure."""
    HP = 1.36                                                                       # hauteur de page pour une largeur de 1

    def __init__(self, genre="bible", graine=1, lueur=None):
        self.g = genre
        self.pg = page(genre, "gauche", graine=graine)
        self.pd = page(genre, "droite", graine=graine + 1)
        self.vol = [page(genre, "droite", graine=graine + 2, lettrine=False), page(genre, "gauche", graine=graine + 3, lettrine=False)]
        self.couv = couverture(genre)
        self.tr = _tranche()
        self.lueur = col(lueur or ("FFC868" if genre == "bible" else "6FE3E6"))

    @staticmethod
    def _profil(u, bosse):
        """Courbe d'une page posée : monte près du dos puis redescend vers le bord."""
        return bosse * (np.sin(np.pi * u ** .52) * .75 + .25 * (1 - u) * (u > 0))

    def _pose(self, base, ang, ech, P):
        c, s = math.cos(ang), math.sin(ang)
        x, y, z = P[..., 0] * ech, P[..., 1] * ech, P[..., 2] * ech
        return np.stack([base[0] + x * c + z * s, base[1] + y, base[2] - x * s + z * c], -1)

    def rendre(self, img, cam, base=(0, 0, 0), ech=1.0, ang=0.0, bosse=.11, pages=(), force=1.0, amb=.62, zb=None, incl=0.0, reflet=1.0, ouvert=1.0):
        """pages : avancements 0..1 des feuilles volantes (0 = page pas encore tournée, 1 = page lue : de droite à gauche pour la Bible
        en français, de gauche à droite pour le Coran, qui se lit de droite à gauche). incl : inclinaison du livre vers le
        spectateur (radians). ouvert 0..1 : ouverture des deux moitiés."""
        if self.g == "coran":
            pages = [1 - av for av in pages]
        if zb is None:
            zb = np.full((H, W), 1e9, np.float32)
        nu, nv = 22, 10
        u = np.linspace(0, 1, nu + 1)
        v = np.linspace(0, 1, nv + 1)
        U, V = np.meshgrid(u, v)
        ZZ = (V - .5) * self.HP
        ci, si = math.cos(incl), math.sin(incl)
        ferme = (1 - ouvert) * math.pi / 2

        def pose(P):
            P = P.copy()
            y, z = P[..., 1].copy(), P[..., 2].copy()
            P[..., 1], P[..., 2] = y * ci - z * si, y * si + z * ci
            return self._pose(base, ang, ech, P)

        def replier(P, cote):
            if ferme <= 0:
                return P
            x, y = P[..., 0] * cote, P[..., 1]
            c, s = math.cos(ferme), math.sin(ferme)
            return np.stack([(x * c - y * s) * cote, x * s + y * c, P[..., 2]], -1)
        ep = .085
        # couverture
        for cote in (-1, 1):
            P = np.stack([cote * (U * 1.055), np.full_like(U, -ep - .012), ZZ * 1.05], -1)
            nappe(img, zb, cam, pose(replier(P, cote)), self.couv, .50 + .25 * reflet)
        # tranches (bas et côtés)
        for cote in (-1, 1):
            h = self._profil(u, bosse)
            bas = np.stack([np.stack([cote * u, h, np.full_like(u, self.HP / 2)], -1), np.stack([cote * u, np.full_like(u, -ep), np.full_like(u, self.HP / 2)], -1)], 0)
            nappe(img, zb, cam, pose(replier(bas, cote)), self.tr, (.62 if cote < 0 else .70) * reflet)
            q = np.linspace(-.5, .5, nv + 1) * self.HP
            lat = np.stack([np.stack([np.full_like(q, cote * 1.0), np.full_like(q, h[-1]), q], -1), np.stack([np.full_like(q, cote * 1.0), np.full_like(q, -ep), q], -1)], 0)
            nappe(img, zb, cam, pose(replier(lat, cote)), self.tr, .55 * reflet)
        # pages posées
        for cote, tex in ((-1, self.pg), (1, self.pd)):
            Y = self._profil(U, bosse)
            P = np.stack([cote * U, Y, ZZ], -1)
            uv = np.stack([1 - U if cote < 0 else U, V], -1)
            pente = np.gradient(self._profil(u, bosse), u) * cote
            l = np.clip(amb + .30 - .42 * pente * cote * .8, .25, 1.15)[None, :, None] * reflet
            g = np.exp(-(u / .30) ** 1.2)[None, :, None] * self.lueur * force * 1.05
            nappe(img, zb, cam, pose(replier(P, cote)), tex, np.broadcast_to(l * np.array([1, .97, .92]) + g, P.shape), uv=uv)
        # feuilles volantes
        for av in pages:
            if av <= .002 or av >= .998:
                continue
            ph = av * math.pi
            fl = math.sin(ph) * .95
            du = 1 / nu
            th = ph + fl * (u - .55) * 1.1 - .55 * fl * u ** 2
            x = np.concatenate([[0], np.cumsum(np.cos(th[:-1] + np.diff(th) / 2) * du)])
            y = np.concatenate([[0], np.cumsum(np.sin(th[:-1] + np.diff(th) / 2) * du)]) + .02
            P = np.stack([np.broadcast_to(x, U.shape), np.broadcast_to(y, U.shape) + .012 * math.sin(ph) * np.sin(V * 5), ZZ], -1)
            recto = av < .5
            tex = self.vol[0] if recto else self.vol[1]
            uv = np.stack([U if recto else 1 - U, V], -1)
            l = (.50 + .42 * abs(math.cos(ph)))
            g = np.exp(-(u / .5) ** 1.3)[None, :, None] * self.lueur * force * 1.1
            nappe(img, zb, cam, pose(P), tex, np.broadcast_to(np.full(P.shape, l) * np.array([1, .96, .90]) + g, P.shape), uv=uv)
        return zb


class Portes:
    """Porte à deux battants ajourés d'un motif étoilé. ouverture 0..1 ; la lumière passe par les découpes."""

    def __init__(self, w=560, h=1560, c0="1B3F86", c1="0A1B40", pas=186):
        self.w, self.h = w, h
        self.tex = []
        for cote in (0, 1):
            d = Dessin(w, h)
            d.c.rectangle(4, 4, w - 8, h - 8)
            d.plein()
            m = d.alpha()
            t = Dessin(w, h)
            t.c.rectangle(46, 46, w - 92, h - 92)
            t.plein()
            pl = t.alpha()
            g = Dessin(w, h)
            O.tracer_segments(g, O.etoiles8(pas, 5, 9), 1, 21, w if cote == 0 else 0, h / 2)
            m = np.clip(m - pl, 0, 1) + pl * g.alpha()
            f = decoupe(np.clip(m, 0, 1), c0, c1, bord=("F2C860", .55, 3), ombre=None, relief=.16, grain=.06)
            q = Dessin(w, h)
            q.c.rectangle(46, 46, w - 92, h - 92)
            q.c.clip()
            O.tracer_segments(q, O.etoiles8(pas, 5, 9), 1, 6, w if cote == 0 else 0, h / 2)
            q.c.reset_clip()
            for b, e in ((22, 4), (40, 2.5)):
                q.c.rectangle(b, b, w - 2 * b, h - 2 * b)
                q.trait(e)
            self.tex.append(O._sur(f, decoupe(q.alpha(), "FFE3A3", "C98A2A", ombre=None, relief=.2)))

    def rendre(self, img, cam, ouverture=0.0, larg=1.0, haut=2.8, y0=0.0, z=0.0, lum=(1, 1, 1), lueur=(0, 0, 0)):
        a = ouverture * math.radians(104)
        nu, nv = 10, 14
        u, v = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)
        U, V = np.meshgrid(u, v)
        for cote in (0, 1):
            s = -1 if cote == 0 else 1
            dist = U if cote == 0 else 1 - U                                      # distance au gond
            x = s * larg - s * dist * larg * math.cos(a)
            zz = z - dist * larg * math.sin(a)                                    # s'ouvre vers l'intérieur
            P = np.stack([x, y0 + haut / 2 - V * haut, zz], -1)
            l = np.asarray(lum, float) * (1 - .45 * math.sin(a) * .8) + np.asarray(lueur, float) * dist[..., None] * (.4 + math.sin(a))
            nappe(img, None, cam, P, self.tex[cote], np.broadcast_to(l, P.shape))
