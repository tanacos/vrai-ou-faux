# -*- coding: utf-8 -*-
"""Socle du moteur « film » (documentaire animé) : dimensions, courbes, papier découpé, caméra multiplan, lumière,
brume, finition. Voir FILM.md.

Repère : image 1080 x 1920. Un calque est décrit par sa place à l'écran quand la caméra est au repos et par sa
profondeur z (1 = plan de référence, 0,5 = tout proche, 30 = horizon). La caméra se déplace (x, y), avance (z), zoome,
tourne : chaque calque réagit selon sa profondeur, d'où le relief."""
import functools
import math

import cairocffi as cairo
import cv2
import numpy as np

from . import noyau as N

cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
CX, CY = W / 2, H / 2
TAU = 2 * math.pi


# ---------------------------------------------------------------- courbes et couleurs
def sat(x):
    return 0.0 if x <= 0 else 1.0 if x >= 1 else float(x)


def pas(a, b, x):
    """0 avant a, 1 après b, transition douce."""
    if b == a:
        return 1.0 if x >= b else 0.0
    u = sat((x - a) / (b - a))
    return u * u * (3 - 2 * u)


def doux(u):
    u = sat(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def sortie(u, p=3.0):
    return 1 - (1 - sat(u)) ** p


def entree(u, p=3.0):
    return sat(u) ** p


def rebond(u, s=1.6):
    u = sat(u) - 1
    return u * u * ((s + 1) * u + s) + 1


def ressort(u, f=2.2, a=5.0):
    """Arrivée élastique amortie : 0 -> 1 avec un léger dépassement."""
    if u <= 0:
        return 0.0
    return 1 - math.exp(-a * u) * math.cos(TAU * f * u * .5)


def mix(a, b, u):
    return a + (b - a) * u


def cloche(t, a, b, c, d):
    return pas(a, b, t) * (1 - pas(c, d, t))


def hexa(s):
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def col(c):
    return hexa(c) if isinstance(c, str) else np.asarray(c, np.float32)


def melange(c0, c1, u):
    return col(c0) * (1 - u) + col(c1) * u


OR = hexa("F2B84B")
OR_CLAIR = hexa("FFE3A3")
OR_SOMBRE = hexa("8A5A1C")
TURQUOISE = hexa("35C4C8")
TURQ_CLAIR = hexa("A9F1EC")
NUIT = hexa("0B1230")
IVOIRE = hexa("F6EBD3")
PARCHEMIN = hexa("E4CFA2")
ENCRE = hexa("1B1410")


# ---------------------------------------------------------------- cairo
class Dessin:
    """Surface cairo de w x h ; .c = contexte ; .rgba() = texture prémultipliée ; .alpha() = masque float."""

    def __init__(self, w, h):
        self.w, self.h = int(w), int(h)
        self.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.w, self.h)
        self.c = cairo.Context(self.s)
        self.c.set_line_cap(cairo.LINE_CAP_ROUND)
        self.c.set_line_join(cairo.LINE_JOIN_ROUND)
        self.c.set_source_rgba(1, 1, 1, 1)

    def brut(self):
        self.s.flush()
        return np.frombuffer(self.s.get_data(), np.uint8).reshape(self.h, self.s.get_stride(), 1)[:, :self.w * 4, 0] \
            .reshape(self.h, self.w, 4)

    def rgba(self):
        return np.ascontiguousarray(self.brut()[..., [2, 1, 0, 3]])

    def alpha(self):
        return self.brut()[..., 3].astype(np.float32) / 255

    # -- aides de tracé
    def couleur(self, c, a=1.0):
        c = col(c)
        self.c.set_source_rgba(float(c[0]), float(c[1]), float(c[2]), a)
        return self

    def courbe(self, pts, ferme=False, tension=0.5):
        """Courbe lisse (Catmull-Rom) passant par les points."""
        p = np.asarray(pts, float)
        n = len(p)
        c = self.c
        c.move_to(*p[0])
        for i in range(n if ferme else n - 1):
            p0 = p[(i - 1) % n] if (ferme or i > 0) else p[0]
            p1, p2 = p[i % n], p[(i + 1) % n]
            p3 = p[(i + 2) % n] if (ferme or i + 2 < n) else p[-1]
            c1, c2 = p1 + (p2 - p0) * tension / 3, p2 - (p3 - p1) * tension / 3
            c.curve_to(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
        if ferme:
            c.close_path()
        return self

    def ligne(self, pts, ferme=False):
        p = np.asarray(pts, float)
        self.c.move_to(*p[0])
        for q in p[1:]:
            self.c.line_to(*q)
        if ferme:
            self.c.close_path()
        return self

    def rond(self, x, y, r, ry=None):
        c = self.c
        if ry is None:
            c.new_sub_path()
            c.arc(x, y, max(r, .01), 0, TAU)
        else:
            c.save()
            c.translate(x, y)
            c.scale(1, ry / r)
            c.new_sub_path()
            c.arc(0, 0, max(r, .01), 0, TAU)
            c.restore()
        return self

    def plein(self, garder=False):
        (self.c.fill_preserve if garder else self.c.fill)()
        return self

    def trait(self, ep, garder=False):
        self.c.set_line_width(ep)
        (self.c.stroke_preserve if garder else self.c.stroke)()
        return self


# ---------------------------------------------------------------- papier
def _flou_tore(a, sx, sy=None):
    """Flou gaussien sans couture (l'image se répète)."""
    sy = sx if sy is None else sy
    m = int(max(sx, sy) * 4) + 2
    b = cv2.GaussianBlur(np.pad(a, m, mode="wrap"), (0, 0), sigmaX=sx, sigmaY=sy)
    return b[m:-m, m:-m]


@functools.lru_cache(maxsize=4)
def _fibres(graine=3):
    r = np.random.default_rng(graine)
    n = 1024

    def b():
        return r.standard_normal((n, n)).astype(np.float32)
    f1, f2, f3, f4 = _flou_tore(b(), .8), _flou_tore(b(), 5, .7), _flou_tore(b(), 26), _flou_tore(b(), .7, 4)
    t = f1 / f1.std() * .55 + f2 / f2.std() * .35 + f4 / f4.std() * .25 + f3 / f3.std() * .75
    return t / t.std()


def papier(h, w, graine=3, dx=0, dy=0):
    """Texture de papier centrée sur 0, écart-type 1."""
    f = _fibres(graine)
    n = f.shape[0]
    reps = (int(math.ceil((h + dy) / n)), int(math.ceil((w + dx) / n)))
    return np.tile(f, reps)[dy:dy + h, dx:dx + w]


def flou(a, s):
    if s <= .3:
        return a
    if s > 6:                                                     # large flou : à taille réduite
        k = 4 if s > 14 else 2
        h, w = a.shape[:2]
        p = cv2.resize(a, (max(w // k, 1), max(h // k, 1)), interpolation=cv2.INTER_AREA)
        return cv2.resize(cv2.GaussianBlur(p, (0, 0), s / k), (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a, (0, 0), s)


def vers8(rgb, a, graine=0):
    """(rgb droit, alpha) float -> RGBA prémultiplié 8 bits, avec tramage contre les bandes."""
    out = np.empty(a.shape + (4,), np.float32)
    out[..., :3] = np.clip(rgb, 0, 1) * a[..., None]
    out[..., 3] = a
    out *= 255
    f = _fibres(5)
    n = f.shape[0]
    t = np.tile(f, (a.shape[0] // n + 1, a.shape[1] // n + 1))[:a.shape[0], :a.shape[1]]
    out[..., :3] += (t * .45 * np.minimum(a * 4, 1))[..., None]
    out += .5
    np.clip(out, 0, 255, out=out)
    out[..., :3] = np.minimum(out[..., :3], out[..., 3:4])
    res = out.astype(np.uint8)
    res[0], res[-1], res[:, 0], res[:, -1] = 0, 0, 0, 0
    return res


def _decale(m, dx, dy):
    """Masque déplacé de (dx, dy) sans revenir par le bord opposé (sinon le pied d'une montagne ferait une ombre droite au-dessus du sommet)."""
    h, w = m.shape
    z = np.zeros_like(m)
    if abs(dx) < w and abs(dy) < h:
        z[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return z


def decoupe(m, haut, bas=None, lum=None, grain=.045, bord=None, ombre=(0, 9, 14, .55), y0=None, y1=None, relief=.10, graine=3,
            opaque=1.0):
    """Transforme un masque (h, w) en calque de papier découpé.
    haut, bas : couleurs du dégradé vertical (de y0 à y1, défaut : toute la hauteur du masque)
    lum : [(x, y, rayon, couleur, force), …] lumière qui traverse le papier
    bord : (couleur, force, épaisseur) liseré éclairé sur les arêtes hautes
    ombre : (dx, dy, flou, force) ombre portée sur le calque de derrière."""
    h, w = m.shape
    haut = col(haut)
    bas = haut if bas is None else col(bas)
    ys = np.where(m.max(axis=1) > .02)[0]
    a0 = (ys[0] if len(ys) else 0) if y0 is None else y0
    a1 = (ys[-1] if len(ys) else h) if y1 is None else y1
    g = np.clip((np.arange(h, dtype=np.float32) - a0) / max(a1 - a0, 1), 0, 1)[:, None, None]
    rgb = np.broadcast_to(haut * (1 - g) + bas * g, (h, w, 3)).copy()
    for (lx, ly, lr, lc, lf) in (lum or []):
        yy = (np.arange(h, dtype=np.float32) - ly)[:, None] / lr
        xx = (np.arange(w, dtype=np.float32) - lx)[None, :] / lr
        rgb += (np.exp(-(xx * xx + yy * yy)) * lf)[..., None] * col(lc)
    if grain:
        rgb *= (1 + grain * papier(h, w, graine, dx=(graine * 137) % 700, dy=(graine * 71) % 700))[..., None]
    if relief:                                                    # arêtes : clair en haut, sombre en bas (épaisseur)
        s = flou(m, 2.2)
        e = np.roll(s, 3, 0) - np.roll(s, -3, 0)
        rgb *= (1 - relief * 2.2 * np.clip(e, -1, 1))[..., None]
    if bord:
        bc, bf, be = col(bord[0]), bord[1], bord[2]
        dec = np.roll(m, int(max(be, 1)), 0)
        r = flou(np.clip(m - dec, 0, 1), be * .35)
        rgb += (r * bf)[..., None] * bc
    a = m * opaque
    if ombre and ombre[3] > 0:
        dx, dy, fl, fo = ombre
        s = flou(_decale(m, int(dx), int(dy)), fl) * fo
        A = a + s * (1 - a)
        rgb = rgb * (a / np.maximum(A, 1e-4))[..., None]
        a = A
    return vers8(rgb, a)


def image8(rgb, a=None):
    """Image float pleine -> texture 8 bits."""
    if a is None:
        a = np.ones(rgb.shape[:2], np.float32)
    return vers8(np.asarray(rgb, np.float32), np.asarray(a, np.float32))


def floutex(tex, s):
    """Texture prémultipliée floutée (profondeur de champ)."""
    m = int(s * 2.5) + 2
    t = cv2.copyMakeBorder(tex, m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    return flou(t, s)


# ---------------------------------------------------------------- caméra multiplan
class Camera:
    def __init__(self, x=0.0, y=0.0, z=0.0, zoom=1.0, rot=0.0, cx=CX, cy=CY):
        self.x, self.y, self.z, self.zoom, self.rot, self.cx, self.cy = x, y, z, zoom, rot, cx, cy

    def point(self, x, y, z=1.0):
        """Point (place au repos, profondeur) -> (x écran, y écran, échelle)."""
        d = max(z - self.z, .02)
        k = z / d
        px, py = (x - self.cx) * k - self.x / d, (y - self.cy) * k - self.y / d
        c, s = math.cos(self.rot), math.sin(self.rot)
        return (self.cx + (px * c - py * s) * self.zoom, self.cy + (px * s + py * c) * self.zoom, k * self.zoom)


class Calque:
    def __init__(self, tex, x=CX, y=CY, z=1.0, ech=1.0, ax=.5, ay=.5, rot=0.0, op=1.0, mode=0, teinte=(1, 1, 1), boucle=False):
        self.tex, self.x, self.y, self.z, self.ech, self.ax, self.ay = tex, x, y, z, ech, ax, ay
        self.rot, self.op, self.mode, self.teinte, self.boucle = rot, op, mode, teinte, boucle

    def poser(self, img, cam, dx=0.0, dy=0.0, ech=1.0, rot=0.0, op=1.0, teinte=None, sx=1.0, sy=1.0, ymin=None, ymax=None):
        x, y, k = cam.point(self.x + dx, self.y + dy, self.z)
        s = k * self.ech * ech
        h, w = self.tex.shape[:2]
        a = cam.rot + self.rot + rot
        c, n = math.cos(a) * s, math.sin(a) * s
        ox, oy = self.ax * w, self.ay * h
        M = [[c * sx, -n * sy, x - (c * sx * ox - n * sy * oy)], [n * sx, c * sy, y - (n * sx * ox + c * sy * oy)]]
        N.poser(img, self.tex, M, self.op * op, self.teinte if teinte is None else teinte, self.mode, self.boucle, ymin, ymax)


def poser_libre(img, tex, x, y, ech=1.0, rot=0.0, op=1.0, mode=0, teinte=(1, 1, 1), ax=.5, ay=.5, sx=1.0):
    h, w = tex.shape[:2]
    c, n = math.cos(rot) * ech, math.sin(rot) * ech
    ox, oy = ax * w, ay * h
    N.poser(img, tex, [[c * sx, -n, x - (c * sx * ox - n * oy)], [n * sx, c, y - (n * sx * ox + c * oy)]], op, teinte, mode)


# ---------------------------------------------------------------- lumière et atmosphère
QW, QH = W // 4, H // 4


def degrade(arrets, h=H):
    """Dégradé vertical : [(position 0..1, couleur), …] -> (h, 3)."""
    p = np.array([a for a, _ in arrets], np.float32)
    c = np.stack([col(x) for _, x in arrets])
    y = np.linspace(0, 1, h, dtype=np.float32)
    return np.stack([np.interp(y, p, c[:, k]) for k in range(3)], 1).astype(np.float32)


def cles(etapes, u):
    """Interpole une suite de palettes : [(u, [(position, couleur), …]), …] -> [(position, couleur), …]."""
    if u <= etapes[0][0]:
        return etapes[0][1]
    for (a, pa), (b, pb) in zip(etapes, etapes[1:]):
        if u <= b:
            v = pas(a, b, u)
            return [(mix(x, y, v), melange(c, d, v)) for (x, c), (y, d) in zip(pa, pb)]
    return etapes[-1][1]


def fond(arrets):
    return np.repeat(degrade(arrets)[:, None, :], W, axis=1)


@functools.lru_cache(maxsize=2)
def _grille(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y


def halo(img, x, y, r, c, force=1.0, ecran=True):
    """Grand halo doux (calculé au quart)."""
    if force <= .002 or r <= .5:
        return
    gx, gy = _grille(QW, QH)
    d = ((gx - x / 4) ** 2 + (gy - y / 4) ** 2) / (r / 4) ** 2
    m = np.exp(-d) * .65 + .35 / (1 + d * 3.2)
    m *= np.clip(1.25 - np.sqrt(d) * .18, 0, 1)
    N.ajouter(img, m[..., None] * col(c), force, ecran)


def reduire(img):
    return cv2.resize(img, (QW, QH), interpolation=cv2.INTER_AREA)


def eclat(img, seuil=.72, force=.5, teinte=(1, .92, .80), tailles=(3, 9, 26)):
    """Débordement lumineux des zones claires."""
    p = reduire(img)
    b = np.clip(p - seuil, 0, 1.2)
    s = sum(cv2.GaussianBlur(b, (0, 0), k) * f for k, f in zip(tailles, (.5, .32, .25)))
    N.ajouter(img, s, tuple(force * v for v in teinte), True)


def rayons_dieu(img, lx, ly, force=.6, teinte=(1, .86, .6), seuil=.55, portee=.95, n=44, decr=.968, module=None):
    """Faisceaux volumétriques : la lumière traverse les découpes et s'étire depuis (lx, ly)."""
    p = reduire(img).max(axis=2)
    s = np.clip(p - seuil, 0, 1.0)
    if module is not None:
        s = s * module
    r = N.rayons(s, lx / 4, ly / 4, n, portee, decr)
    r = cv2.GaussianBlur(r, (0, 0), 1.6)
    N.ajouter(img, r, tuple(force * v for v in teinte), True)


def brume(img, y0, y1, c, op, t=0.0, ech=.012, vit=.05, graine=0.0, bords=.35):
    """Voile de brume mouvant entre deux hauteurs."""
    if op <= .003:
        return
    w, h = 135, 240
    b = N.bruit(w, h, graine * 9.1 + t * vit, graine * 3.3, ech * 2, ech * 5, t * .06 + graine, 4, .5, 0, .6) * .9 + .55
    y = (np.arange(h, dtype=np.float32) + .5) * 8
    d = max((y1 - y0) * bords, 1)
    v = np.clip((y - y0) / d, 0, 1) * np.clip((y1 - y) / d, 0, 1)
    v = v * v * (3 - 2 * v)
    N.voile(img, np.clip(b, 0, 1) * v[:, None], col(c), op)


class Etoiles:
    """Ciel étoilé à scintillement ; positions en profondeur (réagissent à la caméra)."""

    def __init__(self, n=700, graine=2, y0=-200, y1=H * .8, x0=-300, x1=W + 300, taille=1.0):
        r = np.random.default_rng(graine)
        self.x, self.y = r.uniform(x0, x1, n), r.uniform(y0, y1, n)
        self.m = r.uniform(0, 1, n) ** 5
        self.r = (.55 + 1.9 * self.m) * taille
        self.ph, self.f = r.uniform(0, TAU, n), r.uniform(.8, 3.2, n)
        ch = r.uniform(0, 1, n)[:, None]
        self.c = np.where(ch < .2, [[1, .84, .64]], np.where(ch > .72, [[.72, .84, 1]], [[1, .97, .92]]))
        self.ordre = r.uniform(0, 1, n)
        self.z = r.uniform(18, 40, n)

    def poser(self, img, cam, t, op=1.0, allumage=1.0, vitesse=(0, 0)):
        """allumage 0..1 : les étoiles s'allument une à une."""
        if op <= .003:
            return
        x, y, k = _projeter(cam, self.x + vitesse[0] * t, self.y + vitesse[1] * t, self.z)
        a = (.30 + .9 * self.m) * (.72 + .28 * np.sin(self.ph + t * self.f)) * op
        a = a * np.clip((allumage - self.ordre) * 6 + 0, 0, 1) if allumage < 1.17 else a
        N.semer(img, np.column_stack([x, y, self.r, self.c, a]), 0)
        g = self.m > .55
        if g.any():
            N.semer(img, np.column_stack([x[g], y[g], self.r[g] * 5, self.c[g], a[g] * .16]), 0)


def _projeter(cam, x, y, z):
    d = np.maximum(z - cam.z, .02)
    k = z / d
    px, py = (x - cam.cx) * k - cam.x / d, (y - cam.cy) * k - cam.y / d
    c, s = math.cos(cam.rot), math.sin(cam.rot)
    return cam.cx + (px * c - py * s) * cam.zoom, cam.cy + (px * s + py * c) * cam.zoom, k * cam.zoom


class Poussieres:
    """Poussières en suspension dans la lumière (petites et nettes, ou grosses et floues au premier plan)."""

    def __init__(self, n=140, graine=4, c=(1, .86, .6), taille=2.2, y0=0, y1=H, vit=(6, -9), z=(.5, 1.6)):
        r = np.random.default_rng(graine)
        self.n, self.c = n, col(c)
        self.x, self.y = r.uniform(-100, W + 100, n), r.uniform(y0, y1, n)
        self.y0, self.y1 = y0, y1
        self.z = r.uniform(*z, n)
        self.r = taille * r.uniform(.4, 1.5, n) / self.z
        self.ph, self.v = r.uniform(0, TAU, n), vit
        self.a = r.uniform(.15, .8, n)

    def poser(self, img, cam, t, op=1.0):
        if op <= .003:
            return
        lw, lh = W + 200, self.y1 - self.y0
        x = (self.x + self.v[0] * t / self.z + 14 * np.sin(t * .5 + self.ph) + 100) % lw - 100
        y = (self.y + self.v[1] * t / self.z + 10 * np.cos(t * .4 + self.ph * 2) - self.y0) % lh + self.y0
        X, Y, k = _projeter(cam, x, y, self.z)
        a = self.a * (.6 + .4 * np.sin(t * 1.3 + self.ph)) * op
        g = self.r > 4.5
        C = np.broadcast_to(self.c, (self.n, 3))
        N.semer(img, np.column_stack([X, Y, self.r * k, C, a * .75])[~g], 0)
        if g.any():
            N.semer(img, np.column_stack([X, Y, self.r * k * 1.5, C, a * .16])[g], 1)


# ---------------------------------------------------------------- finition
@functools.lru_cache(maxsize=1)
def _grain():
    r = np.random.default_rng(12)
    g = r.standard_normal((768, 768)).astype(np.float32)
    g = _flou_tore(g, .7)
    return np.ascontiguousarray(g / g.std())


ETALONNAGES = {
    # expo, contraste, saturation, vignette, grain, ombres(3), lumières(3), noir
    "neutre": (1.0, .55, 1.04, .30, .010, .000, .001, .006, .006, .003, -.004, .0),
    "genese": (1.0, .62, 1.08, .30, .010, .004, .001, .004, .016, .006, -.012, .0),
    "coran": (1.0, .60, 1.08, .30, .010, -.002, .003, .012, .010, .006, -.004, .0),
    "braise": (1.02, .66, 1.10, .30, .010, .006, .001, .002, .016, .006, -.010, .0),
    "eau": (1.0, .60, 1.08, .28, .010, -.004, .003, .010, .004, .006, .000, .0),
    "parchemin": (1.0, .45, 1.02, .38, .011, .006, .003, .000, .010, .004, -.010, .0),
}


def finir(img, i=0, etalon="neutre", expo=1.0):
    p = list(ETALONNAGES[etalon] if isinstance(etalon, str) else etalon)
    p[0] *= expo
    r = (i * 7919) % 100003
    return N.finir(img, p, _grain(), (r * 37) % 768, (r * 101) % 768)
