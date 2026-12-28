# -*- coding: utf-8 -*-
"""Plans et accessoires de scène communs aux épisodes « LA SCIENCE DANS L'ASSIETTE » : plan de travail en volume, socle, ombres, brouillard de gouttelettes,
couche de cellules sous la lame. Les objets sont dans cuisine.py ; chaque épisode assemble ses plans dans son film.py."""
from film.plans import *  # noqa: F401,F403
from film import cuisine as C
from film.base import cloche, entree  # noqa: F401
from film.objets3d import Cam3D, nappe, normales  # noqa: F401
import functools


def profondeurs():
    """Tampon de profondeur vierge : un par image et par scène en volume."""
    return np.full((H, W), 1e9, np.float32)


def normales_(P):
    n = normales(P)
    return n * np.where(n[..., 1:2] < 0, -1, 1)


def lisser(P, n):
    """n points réguliers le long d'une courbe lisse passant par P (Catmull-Rom)."""
    p = np.asarray(P, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]
        for u in np.linspace(0, 1, 10, endpoint=False):
            out.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    out = np.array(out + [p[-1]])
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(out, axis=0).T))])
    x = np.linspace(0, L[-1], n)
    return np.column_stack([np.interp(x, L, out[:, 0]), np.interp(x, L, out[:, 1])])


@functools.lru_cache(maxsize=1)
def _tache():
    y, x = np.mgrid[0:256, 0:256].astype(np.float32)
    d = ((x - 128) ** 2 + (y - 128) ** 2) / 128 ** 2
    a = np.clip(1 - d, 0, 1) ** 1.6
    return vers8_(np.zeros((256, 256, 3), np.float32), a)


def vers8_(rgb, a):
    from film.base import vers8
    return vers8(rgb, a)


def ombre_sol(img, cam, x, y, z, rx, rz=None, op=.6):
    """Ombre portée douce sous un objet posé (plan horizontal à la hauteur y)."""
    rz = rx if rz is None else rz
    if op <= .01:
        return
    P = np.array([[[x - rx, y, z - rz], [x + rx, y, z - rz]], [[x - rx, y, z + rz], [x + rx, y, z + rz]]])
    nappe(img, None, cam, P, _tache(), 1.0, min(op, 1))


TEINTES = {"creme": ("FFF6E0", "E4CDA0"), "jaune": ("FFEFA0", "E8C04A"), "violet": ("F0DCFF", "C09AEC"), "orange": ("FFDCB4", "E8A05A"), "bleu": ("E0F6FF", "9CCCE4"), "rouge": ("FFD4C0", "E8906C"), "vert": ("E4FBE0", "A0D89C")}


@functools.lru_cache(maxsize=40)
def _etiquette(w, h, c0, c1):
    m = C.masque(w + 40, h + 40, lambda d: d.courbe([(26, 20), (w + 14, 20), (w + 20, 28), (w + 20, h + 12), (w + 14, h + 20), (26, h + 20), (20, h + 12), (20, 28)], True, .3).plein())
    return decoupe(m, c0, c1, ombre=(0, 7, 10, .55), bord=("FFFFFF", .8, 3), relief=.3, grain=.05)


def etiquette(img, t, txt, x, y, a, b=None, teinte="creme", taille=36, encre="2E1418", rot=0.0):
    """Étiquette de papier centrée en (x, y), texte sombre lisible sur tout fond ; visible de a à b. À appeler dans textes()."""
    op = pas(a, a + .18, t) * (1 if b is None else 1 - pas(b - .2, b, t))
    if op <= .01:
        return
    e = .86 + .14 * rebond(sat((t - a) / .35), 2.2)
    if not Y.A_SEC[0]:
        poser_libre(img, _etiquette(int(Y.largeur(txt, "corps", taille) / 4) * 4 + 44, taille + 28, *TEINTES[teinte]), x, y, e, rot, op)
    Y.ecrire(img, txt, x, y + taille * .35, "corps", taille, col(encre), op, 0, 0, align=0, rot=rot)


class PlanDeTravail(Plan):
    """Base : un plan de travail en bois, en perspective, sous une lampe chaude, et une planche à découper."""
    etalon, voile_st = "braise", "2A0C08"
    BOIS = ("8A5030", "4A2616")

    def table(self, img, cam, cx=0.0, cz=-.1, force=1.0, demi=3.4, fond_=-3.6, devant=3.0, teinte=(1.05, .98, .88), amb=.38, etale=3.2):
        q = np.stack(np.meshgrid(np.linspace(-demi, demi, 15), np.linspace(fond_, devant, 15)), -1)
        P = np.stack([q[..., 0], np.full(q.shape[:2], -.10), q[..., 1]], -1)
        l = amb + .82 * np.exp(-((q[..., 0] - cx) ** 2 + (q[..., 1] - cz) ** 2) / etale)
        nappe(img, None, cam, P, C.bois_table(1000, 1000, *self.BOIS), l[..., None] * np.array(teinte) * force)

    def planche(self, img, cam, zb, larg=1.45, prof=1.0, ep=.09, lum=(1, 1, 1)):
        """Planche à découper ; renvoie la hauteur de sa surface."""
        t = getattr(self, "_pl", None)
        if t is None:
            m = C.masque(900, 640, lambda d: d.courbe([(40, 14), (860, 14), (886, 40), (886, 600), (860, 626), (40, 626), (14, 600), (14, 40)], True, .35).plein())
            b = C.bois_table(900, 640, "D8A468", "A8703C", 4, 9)
            t = (b.astype(np.float32) * m[..., None]).astype(np.uint8)
            self._pl = t = C.sur(t, decoupe(C.masque(900, 640, lambda d: d.courbe([(74, 52), (826, 52), (848, 74), (848, 566), (826, 588), (74, 588), (52, 566), (52, 74)], True, .35).trait(9)) * .55, "7A4420", "5A2E14", ombre=None, relief=.5))
        for k in range(7):
            y = -.10 + ep * k / 6
            P = np.array([[[-larg, y, -prof], [larg, y, -prof]], [[-larg, y, prof], [larg, y, prof]]])
            nappe(img, zb, cam, P, t, np.asarray(lum, float) * ((.55 + .05 * k) if k < 6 else 1.08))
        return -.10 + ep


def socle(img, cam, zb, R=1.5, haut=.22, c0="6A4A8A", c1="2E1C4A", lum=1.0, y=0.0):
    """Estrade ronde de papier : dessus à la hauteur y."""
    P = C.tour([(.001, y), (R * .55, y), (R * .97, y), (R, y - .03), (R, y - haut), (R * 1.03, y - haut)], 72)
    t = _socle_tex(c0, c1)
    g = C.eclairer(P, cam, 1, amb=.55, dif=.5, spec=.15)
    g2 = C.eclairer(P, cam, -1, amb=.55, dif=.5, spec=.15)
    nappe(img, zb, cam, P, t, np.maximum(g, g2) * lum)


@functools.lru_cache(maxsize=6)
def _socle_tex(c0, c1):
    w, h = 1024, 256
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    rgb = col(c0) * (1 - y) + col(c1) * y
    from film.base import papier
    rgb = np.repeat(rgb, w, 1) * (1 + .06 * papier(h, w, 3))[..., None]
    for q in (.52, .60, .82):
        rgb[int(q * h) - 2:int(q * h) + 2] *= 1.5
    return vers8_(np.clip(rgb, 0, 1), np.ones((h, w), np.float32))


class Brouillard:
    """Gouttelettes éjectées d'une fente : éventail vers le haut, freiné par l'air, puis brouillard qui flotte. Illustratif : ni décompte ni vitesse à l'échelle."""

    def __init__(self, n=420, graine=1, c="F0FFC8", etal=.55, vit=(300, 1500), frein=2.4, g=260, taille=(1.5, 6), sprites=36, burst=.30, vie=(1.0, 2.6), larg=0.0):
        r = np.random.default_rng(graine)
        self.n, self.c, self.fr, self.g, self.ns = n, col(c), frein, g, sprites
        self.a = -math.pi / 2 + np.clip(r.normal(0, etal, n), -1.45, 1.45)
        self.v = r.uniform(*vit, n) * (1 - .35 * np.abs(self.a + math.pi / 2))
        self.t = r.uniform(0, burst, n) ** 1.0
        self.r = r.uniform(*taille, n) ** 1.0
        self.vie, self.p, self.x0 = r.uniform(*vie, n), r.uniform(0, TAU, n), r.uniform(-1, 1, n) * larg
        self.sp = [C.bulle(R, c, .60) for R in (12, 20, 30)]

    def lieux(self, x, y, w, ech=1.0):
        s = np.maximum(w - self.t, 0)
        d = self.v / self.fr * (1 - np.exp(-self.fr * s)) * ech
        X = x + self.x0 * ech + np.cos(self.a) * d + 16 * ech * np.sin(s * 1.4 + self.p) * np.minimum(s, 1)
        Y_ = y + np.sin(self.a) * d + .5 * self.g * s ** 2 * ech * .5
        op = np.where(w > self.t, np.clip((self.vie - s) / (self.vie * .4), 0, 1), 0)
        return X, Y_, op

    def poser(self, img, x, y, w, force=1.0, ech=1.0, halo_=.16, part=1.0):
        """w : secondes depuis l'éjection ; part : fraction des gouttelettes montrées."""
        if w <= 0 or force <= .01:
            return
        X, Y_, op = self.lieux(x, y, w, ech)
        k = int(self.n * part)
        C_ = np.tile(self.c, (k, 1))
        op = op[:k] * force
        N.semer(img, np.column_stack([X[:k], Y_[:k], self.r[:k] * ech, C_, op * .95]), 0)
        N.semer(img, np.column_stack([X[:k], Y_[:k], self.r[:k] * 4.5 * ech, C_, op * halo_]), 0)
        for i in range(min(int(self.ns * part), k)):
            if op[i] > .03 and -40 < X[i] < W + 40 and -40 < Y_[i] < H + 40:
                poser_libre(img, self.sp[i % 3], X[i], Y_[i], (.55 + .6 * (i % 5) / 5) * ech, 0, min(op[i] * 1.2, 1))


class Couche:
    """Coupe d'une couche d'oignon (schéma) : une peau tendue sur des cellules pleines de jus. La lame l'enfonce, la pression monte, la peau cède."""
    PEAU = 96                                                                        # hauteur de la peau dans la texture

    def __init__(self, w=1320, h=1150, graine=1, ech=.62):
        self.w, self.h = w, h
        t = np.zeros((h, w, 4), np.uint8)
        t[self.PEAU + 10:, :] = np.array([44, 26, 78, 255], np.uint8)
        L, K = 430 * ech, 296 * ech
        img = np.zeros((h, w, 3), np.float32)
        img[self.PEAU + 10:] = col("2C1A4E")
        r = np.random.default_rng(graine)
        for j in range(int(h / K) + 2):
            for i in range(-1, int(w / L) + 2):
                tx, _, _ = C.cellule(470, 330, 1 + int(r.integers(0, 5)), True, ("D8C8F0", "8A68C0"), ("5A4090", "33205E"))
                poser_libre(img, tx, i * L + (L / 2 if j % 2 else 0), self.PEAU + 28 + K * (j + .5), ech)
        y = np.arange(h, dtype=np.float32)
        img *= np.clip(1.08 - (y - self.PEAU) / (h * 1.15), .25, 1.1)[:, None, None]
        a = np.clip((y - self.PEAU - 8) / 6, 0, 1)
        img[:self.PEAU + 8] = 0
        t = image8(np.clip(img, 0, 1), np.repeat(a[:, None], w, 1))
        pe = decoupe(C.masque(w, h, lambda d: (d.c.rectangle(0, self.PEAU - 34, w, 68), d.plein())), "FFE8B8", "D89A4A", ombre=(0, 10, 14, .55), bord=("FFFFFF", .9, 6), relief=.35)
        pe = C.grain_matiere(pe, .18, .02, 5)
        self.t = C.sur(t, pe)

    def poser(self, img, x, ys, enfonce=0.0, ouvre=0.0, x0=0, x1=W, dx=0.0, larg=170.0, lum=(1, 1, 1)):
        """x : position de la lame à l'écran ; ys : hauteur de la peau au repos ; enfonce : pixels sous la lame ; ouvre : demi-largeur de la fente."""
        q = 4
        H_ = int(H - ys + self.PEAU)
        y0 = int(ys - self.PEAU)
        H_ = min(H_, self.h)
        gx, gy = np.meshgrid(np.arange(x0, x1, q, dtype=np.float32), np.arange(0, H_, q, dtype=np.float32))
        d = np.abs(gx - x)
        p = np.maximum(gy - self.PEAU, 0)
        e = enfonce * (.70 * np.exp(-d / larg) + .30 * np.exp(-(d / (larg * 1.9)) ** 2))
        D_ = e * np.exp(-p / 430)
        G = ouvre * np.exp(-np.maximum(gy - self.PEAU - enfonce, 0) / 330)
        s = np.sign(gx - x)
        mx = gx - s * G * np.exp(-np.maximum(d - G, 0) / 420) + (self.w - W) / 2 + dx
        my = gy - D_
        mx = np.where(d < G, -50, mx)
        n = (x1 - x0, H_)
        mx, my = cv2.resize(mx.astype(np.float32), n, interpolation=cv2.INTER_LINEAR), cv2.resize(my.astype(np.float32), n, interpolation=cv2.INTER_LINEAR)
        t = cv2.remap(self.t, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        N.poser(img, t, [[1, 0, x0], [0, 1, y0]], 1, tuple(lum))


@functools.lru_cache(maxsize=4)
def coin_acier(larg=210, haut=1300, emousse=False, biseau=900):
    """Lame vue par la tranche (coupe) : deux facettes d'acier et le fil, en bas, sur une hauteur biseau ; émoussée : fil arrondi, ébréché."""
    w, h = larg + 60, haut
    x = w / 2
    r, hb = 46 if emousse else 3, max(h - biseau, 4)

    def forme(d):
        c = d.c
        c.move_to(x - larg / 2, 2)
        c.line_to(x - larg / 2, hb)
        c.line_to(x - r, h - 20 - r)
        c.curve_to(x - r * .9, h - 12, x + r * .9, h - 12, x + r, h - 20 - r)
        c.line_to(x + larg / 2, hb)
        c.line_to(x + larg / 2, 2)
        c.close_path()
        d.plein()

    def droite(d):
        d.ligne([(x + larg * .06, 2), (x + larg * .06, hb), (x, h - 14), (x + r, h - 20 - r), (x + larg / 2, hb), (x + larg / 2, 2)], True).plein()
    c0, c1 = ("A8ACB4", "6A6E78") if emousse else ("F4FAFF", "A8BACC")
    m = C.masque(w, h, forme)
    t = decoupe(m, c0, c1, ombre=(0, 8, 22, .6), bord=("FFFFFF", .6, 3), relief=.2)
    t = C.grain_matiere(t, .22 if emousse else .10, .012, 5, None if not emousse else "4A3A30", .12)
    t = C.sur(t, decoupe(C.masque(w, h, droite) * .92, melange(c0, "2A3A50", .55), melange(c1, "1A2638", .55), ombre=None, relief=.1),
              decoupe(C.masque(w, h, lambda d: d.ligne([(x + larg * .06, 2), (x + larg * .06, hb), (x, h - 16)]).trait(5)), "FFFFFF", "FFFFFF", ombre=None, relief=0, grain=0))
    if emousse:
        q = np.random.default_rng(2)
        e = C.masque(w, h, lambda d: [d.rond(x + q.uniform(-40, 40), h - 14 + q.uniform(-6, 6), q.uniform(7, 14)).plein() for _ in range(5)])
        t = (t.astype(np.float32) * (1 - e)[..., None]).astype(np.uint8)
    return t
