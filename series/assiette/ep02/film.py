# -*- coding: utf-8 -*-
"""Épisode 2 « Pourquoi l'oignon te fait pleurer ? » en documentaire animé de papier découpé : 24 plans, tous calés sur la narration.

Cuivre = la pelure ; violet = l'enzyme gardée dans son sac ; jaune = les composés soufrés ; vert acide = l'irritant ; bleu = les larmes.
Cellules, enzymes et molécules : schémas simplifiés (c'est écrit à l'écran). Gouttelettes illustratives : ni décompte, ni vitesse à l'échelle."""
from film.plans_cuisine import *  # noqa: F401,F403
from film import cuisine as C

CHAPITRES = [("LE MYSTÈRE", "hook"), ("L'ENQUÊTE", "indice1"), ("LA RÉACTION", "revelation"), ("LA PARADE", "astuce")]
FIN_SOUS_TITRES = "outro:debut-0.1"
NUIT_, CELL, ACIDE, LARME = "140C24", "1C1038", "DCF24A", "9FE4F8"


@functools.lru_cache(maxsize=1)
def oignon_():
    return C.Oignon()


@functools.lru_cache(maxsize=2)
def pelure(g=0):
    d = Dessin(150, 120)
    d.courbe([(12, 70), (40, 22), (96, 14), (138, 44), (120, 96), (66, 108), (30, 100)], True).plein()
    return C.grain_matiere(decoupe(d.alpha() * .95, "FFC878", "C8702A", bord=("FFF0D0", .8, 4), relief=.4), .3, .03, 3 + g)


class Tissu:
    """Fond vivant des schémas : de grandes cellules floues, en profondeur, qui dérivent."""

    def __init__(self, teinte=(.55, .50, .70), graine=2):
        r = np.random.default_rng(graine)
        self.te = teinte
        t = [floutex(C.cellule(470, 330, g)[0], 5) for g in (1, 3, 4)]
        self.c = [Calque(t[(i + j) % 3], 540 + (i - 1) * 860 + (430 if j % 2 else 0) + r.uniform(-30, 30), 250 + j * 590 + r.uniform(-30, 30), 3.4, 1.72, rot=r.uniform(-.06, .06), op=.62) for j in range(4) for i in range(3)]

    def poser(self, img, cam, t, op=1.0):
        for k, c in enumerate(self.c):
            c.poser(img, cam, dx=26 * math.sin(t * .35 + k), dy=22 * math.cos(t * .30 + k * 1.7), op=op, teinte=self.te)


# ================================================================ LE MYSTÈRE
class Entier(PlanDeTravail):
    """Un oignon entier tombe sur la planche, la nuit, dans la cuisine."""
    debut = 0.0
    etalon, voile_st = "genese", NUIT_
    BOIS = ("7A4A3A", "3A1C22")

    def preparer(self):
        self.tp = .30
        self.carton(-.9, self.t1 + .05, ["Pourquoi l'oignon", "te fait *pleurer* ?"], etiquette="LE MYSTÈRE", taille=92, voile=.50, c_voile=NUIT_)
        self.cu, self.o = C.Cuisine("nuit", etagere_y=800), oignon_()
        self.po = Poussieres(120, 3, (1, .85, .6), 2.4, 0, H, (5, -12))
        r = np.random.default_rng(4)
        self.pe = [(r.uniform(-1, 1), r.uniform(.5, 1.4), r.uniform(0, TAU), r.uniform(.35, .8)) for _ in range(9)]

    def image(self, t):
        u, w = self.u(t), t - self.tp
        img = np.zeros((H, W, 3), np.float32)
        self.cu.poser(img, Camera(x=mix(-30, 40, u), y=mix(10, -20, u), z=mix(.06, .20, u)), t)
        cam = Cam3D((mix(-.75, .45, u), mix(1.95, 1.55, u), mix(5.4, 4.5, doux(u))), (0, .98, 0), 1500, 540, 900)
        self.table(img, cam, 0, .2, 1.0, 4.6, -3.9, 4.0)
        zb = profondeurs()
        y0 = self.planche(img, cam, zb, 1.9, 1.15)
        y = 2.2 * (min(w, 0) / .75) ** 2 if w < 0 else .16 * math.exp(-w * 6) * abs(math.sin(w * 13))
        x, Y_, k = cam.proj(np.array([[0, 1.1 + y, 0]]))[0]
        halo(img, x, Y_, 560, "FFA860", .42)
        ombre_sol(img, cam, 0, y0 + .004, 0, 1.25 - .3 * min(y, 1), .85, .75 * (1 - .6 * min(y, 1)))
        self.o.rendre(img, cam, zb, (0, y0 + y, 0), 1.0, .3 + .55 * t, lum=(1.10, 1.06, 1.04))
        for dx, v, a, e in self.pe:                                                  # quelques pelures qui s'envolent au choc
            if w > 0:
                X, YY, kk = cam.proj(np.array([[dx * (.8 + v * w * .9), .15 + 1.5 * v * w - 1.6 * w * w + .02, .5]]))[0]
                poser_libre(img, pelure(), X, min(YY, cam.proj(np.array([[0, y0, .9]]))[0, 1]), e, a + 4 * w * (1 if a > 3 else -1), 1 - pas(.9, 1.4, w))
        eclat(img, .80, .40)
        self.po.poser(img, Camera(z=.15 * u), t, .9)
        return img

    def moments(self):
        return [0.0, self.tp + .1, self.t1 - .3]

    def sons(self):
        return [(0, "ouverture", {}), (self.tp, "impact_doux", {}), (self.tp + .02, "morceau", {})]


class YeuxBien(Plan):
    """Un œil calme, grand ouvert, regarde autour de lui et cligne une fois."""
    debut = "hook:et-0.06"
    transition = ("lumiere", .44, dict(cx=540, cy=905, c="FFE0B8"))
    etalon, voile_st = "genese", "1C0E1C"

    def preparer(self):
        self.tb = self.v("hook:vont") + .10
        self.carton("hook:et", self.t1 + .05, ["Tes yeux", "vont *très bien*"], etiquette="LE MYSTÈRE", taille=104, voile=.44, c_voile="1C0E1C")
        self.oe = C.Oeil(905, 430)
        self.po = Poussieres(90, 6, (1, .9, .75), 2.6, 0, H, (4, -10))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = np.zeros((H, W, 3), np.float32)
        b = math.exp(-((t - self.tb) / .085) ** 2)
        rx = .13 * math.sin(w * 3.1 + .5)
        self.oe.poser(img, t, 540 + 14 * math.sin(t * .9), 1.0 - .98 * b, (rx, .035 * math.sin(w * 2.2)), ech=mix(1.16, 1.0, doux(u * 1.1)))
        eclat(img, .86, .30)
        self.po.poser(img, Camera(), t, .7)
        return img

    def sons(self):
        return [(self.t0, "souffle_doux", {}), (self.tb, "goutte", {})]


class Coupe(PlanDeTravail):
    """Le couteau tombe : l'oignon s'ouvre en deux, la moitié avant bascule et découvre les anneaux."""
    debut = "hook:bien+0.24"
    transition = ("fondu", .24)
    etalon, voile_st = "genese", NUIT_
    BOIS = Entier.BOIS

    def preparer(self):
        self.tc = self.v("hook:coupele") + .30
        self.carton("hook:coupele", self.t1 + .05, ["*Coupe-le*", "en deux"], etiquette="LE MYSTÈRE", taille=108, voile=.46, c_voile=NUIT_)
        self.cu, self.o, self.co = C.Cuisine("nuit", etagere_y=800), oignon_(), C.couteau(1500)
        self.br = Brouillard(260, 5, "F4FFD0", 1.0, (200, 1100), 2.6, 200, (1.4, 4.6), 14)

    def image(self, t):
        u, w = self.u(t), t - self.tc
        img = np.zeros((H, W, 3), np.float32)
        s = 10 * math.exp(-max(w, 0) * 9) * math.sin(w * 70) if w > 0 else 0
        self.cu.poser(img, Camera(x=20 + 20 * u, y=s, z=.18), t)
        cam = Cam3D((mix(.55, .15, u), mix(1.7, 2.05, u), mix(4.7, 4.35, u)), (0, .92, 0), 1500, 540, 930 + s)
        self.table(img, cam, 0, .2, 1.0, 4.6, -3.9, 3.8)
        zb = profondeurs()
        y0 = self.planche(img, cam, zb, 1.9, 1.15)
        k = ressort(max(w - .04, 0) / .75, 1.2, 4.2)
        x, Y_, _ = cam.proj(np.array([[0, 1.1, 0]]))[0]
        halo(img, x, Y_, 560, mix(col("FFA860"), col("F0F8C0"), pas(0, .3, w)), .44)
        ombre_sol(img, cam, 0, y0 + .004, .1, 1.3, 1.0, .7)
        g = 1.16
        self.o.rendre(img, cam, zb, (0, y0, -.02 - .10 * k), 1, math.pi / 2 + .02, ecart=.004, moities=(-1,), lum=(g, g, g))
        y = mix(3.3, y0 + .02, entree((w + .30) / .30, 2.2)) if w < 0 else y0 + .02 + 3.0 * pas(.16, .75, w)
        X, YY, d = cam.proj(np.array([[.28 + 1.4 * pas(.16, .75, w), y, 0]]))[0]
        if y < 3.4:
            self.co.poser(img, X, YY, 1500 / d / 460, -.05 - .22 * pas(.16, .75, w))
        a = 1.34 * k
        self.o.rendre(img, cam, zb, (-.95 * k, y0, .02 + .10 * k), 1, math.pi / 2 - .75 * k, ecart=.004, incl=a, moities=(1,), lum=(g, g, g))
        if w > 0:
            self.br.poser(img, x, Y_ - 40, w, .9, .8)
            halo(img, x, Y_, 420, "FFFCE0", 1.1 * math.exp(-w * 9))
        eclat(img, .84, .36)
        return img

    def moments(self):
        return [self.tc - .06, self.tc + .16, self.t1 - .1]

    def sons(self):
        return [(self.tc - .22, "couteau", {}), (self.tc, "coupe", {}), (self.tc + .25, "morceau", {})]


class Piquent(Plan):
    """Une brume vert acide arrive sur l'œil : il rougit, se plisse, et les larmes débordent."""
    debut = "hook:quils-0.06"
    transition = ("lumiere", .40, dict(cx=540, cy=900, c="E8FFA0"))
    etalon, voile_st = "genese", "1C0E1C"

    def preparer(self):
        v = self.v
        self.tq, self.tl = v("hook:piquent"), v("hook:larmes")
        self.carton("hook:quils", self.t1 + .05, ["Ils *piquent*,", "les larmes *coulent*"], etiquette="LE MYSTÈRE", taille=96, voile=.46, accent=LARME, c_voile="1C0E1C")
        self.oe = C.Oeil(905, 430)
        self.po = Poussieres(260, 8, (.86, 1, .35), 3.0, 0, H, (-30, -26))
        self.m = C.facteur_lacrymal(24)
        r = np.random.default_rng(3)
        self.mo = [(r.uniform(-120, W + 120), r.uniform(300, 1500), r.uniform(.6, 1.3), r.uniform(0, TAU)) for _ in range(16)]
        self.gt = (self.tl - .10, self.tl + .25, v("hook:coulent") - .05, v("hook:coulent") + .30, v("hook:coulent") + .55)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = np.zeros((H, W, 3), np.float32)
        q = pas(self.tq - .30, self.tq + .30, t)
        tr = 5 * q * math.sin(t * 38) * math.exp(-max(t - self.tq, 0) * 2.2)
        ou = mix(.98, .56, q) + .05 * q * math.sin(t * 11) - .5 * math.exp(-((t - self.tq - .12) / .07) ** 2)
        e = pas(self.tl - .45, self.tl + .35, t)
        self.oe.poser(img, t, 540 + tr, max(ou, .06), (.05 * math.sin(t * 5), .03), .95 * q, e, .55 * q, 1 - .18 * q, mix(1.0, 1.10, u), larmes=self.gt)
        for x, y, z, p in self.mo:
            poser_libre(img, self.m, x + 70 * math.sin(t * .8 + p) - 60 * w * z, y - 70 * w * z + 30 * math.sin(t * 1.3 + p), z, p + t * .6, .85 * pas(0, .4, w))
        brume(img, 300, 1700, "D8F24A", .22 * pas(-.2, .5, w), t, .010, .09, 3)
        eclat(img, .86, .30)
        self.po.poser(img, Camera(), t, .8)
        return img

    def moments(self):
        return [self.tq + .1, self.tl + .1, self.t1 - .2]

    def sons(self):
        return [(self.t0, "brume", dict(d=1.4)), (self.tq, "nerf", {})] + [(q, "larme", {}) for q in self.gt[1:4]]


QUESTION = [(-.44, -.46), (-.40, -.78), (-.10, -1.0), (.28, -.92), (.46, -.62), (.32, -.30), (.06, -.10), (.0, .12), (.0, .34)]


class Suspect(Plan):
    """Le même oignon tourne sur son estrade, sous un faisceau : intact d'un côté, coupé de l'autre ; la vapeur qui s'en échappe dessine un point d'interrogation."""
    debut = "hook:cest-0.06"
    transition = ("fondu", .36)
    etalon, voile_st = "genese", NUIT_

    def preparer(self):
        self.ta = self.v("hook:alors")
        self.carton("hook:cest", self.ta - .10, ["C'est le *même*", "oignon"], etiquette="LE MYSTÈRE", taille=100, voile=.42, c_voile=NUIT_)
        self.carton("hook:alors", self.t1 + .05, ["Qui *attaque*", "tes yeux ?"], etiquette="LA QUESTION", taille=108, voile=.42, c_voile=NUIT_)
        self.fd = fond([(0, "0E0820"), (.40, "2E1A48"), (.66, "4A2850"), (1, "120818")])
        N.graine(12)
        a = N.bruit(W // 4, H // 4, 3, 1, .010, .012, .6, 5, .55, 1, .8)
        N.graine(7)
        N.ajouter(self.fd, (np.clip(a - .5, 0, 1) * 1.2)[..., None] * col("7A4A9A"), .7, True)
        self.o, self.po = oignon_(), Poussieres(170, 7, (1, .9, .7), 2.4, 0, H, (4, -10))
        self.q = lisser(QUESTION, 70)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        D.faisceau(img, 900, -80, 560, 1130, 40, 380, "FFE0A8", .55 + .04 * math.sin(t * 3), t, 3)
        D.faisceau(img, 60, -80, 520, 1130, 30, 300, "C8A8FF", .32, t, 5)
        cam = Cam3D((mix(-.3, .3, u), mix(1.75, 1.45, u), mix(5.6, 4.9, u)), (0, 1.0, 0), 1500, 540, 935)
        zb = profondeurs()
        socle(img, cam, zb, 1.75, .30, "7A5298", "2A1642")
        ombre_sol(img, cam, 0, .004, .05, 1.25, .95, .7)
        a = mix(math.pi / 2 - .3, 1.5 * math.pi + .10, doux((t - self.t0 + .15) / max(self.ta + .35 - self.t0, .6))) + .10 * math.sin((t - self.ta) * .9) * pas(self.ta, self.ta + .8, t)
        self.o.rendre(img, cam, zb, (0, 0, 0), 1.0, a, ecart=.004, moities=(1,), lum=(1.14, 1.10, 1.06))
        x, y, _ = cam.proj(np.array([[0, 1.1, .2]]))[0]
        q = pas(self.ta - .15, self.ta + .25, t)
        halo(img, x, y, 430, "DCF24A", .30 * q)
        if q > .01:
            C.vapeur(img, x, y - 120, 520, 560, t, .55 * q, 5, 4, "E8FF9A", 24)
            n = int(6 + 64 * sortie((t - self.ta + .10) / .85, 2.2))
            P = self.q[:n] * (172, 165) + (852 + 6 * math.sin(t * 1.6), 770)
            C.ruban(img, P, 50, "F4FF9A", "A8D020", .96, .12, t)
            f = rebond(sat((t - self.ta - .62) / .35), 2.4)
            if f > .02:
                poser_libre(img, C.bulle(30, "E8FF7A", .92), 852 + 6 * math.sin(t * 1.6), 884, .90 * f)
                halo(img, 852, 800, 200, "DCF24A", .30 * f)
        eclat(img, .82, .40)
        self.po.poser(img, Camera(), t, .9)
        return img

    def moments(self):
        return [self.t0 + .3, self.ta - .1, self.ta + .75, self.t1 - .1]

    def sons(self):
        return [(self.t0, "vide", {}), (self.ta - .05, "fracture", {}), (self.ta, "brume", dict(d=self.t1 - self.ta))]


# ================================================================ L'ENQUÊTE
class Plongee(Plan):
    """On entre dans l'oignon : ses couches s'ouvrent l'une après l'autre, de la pelure cuivrée au cœur violet des cellules."""
    debut = "indice1:debut-0.14"
    transition = ("traversee", .54, dict(cx=540, cy=930, fort=1.5))
    etalon, voile_st = "genese", CELL

    def preparer(self):
        self.carton("indice1:debut", self.t1 + .05, ["Dans un oignon", "*intact*"], etiquette="PREMIER INDICE", taille=100, voile=.42, c_voile=CELL)
        P = lisser(C._PROFIL, 60)
        P = np.column_stack([np.maximum(P[:, 0], 0), P[:, 1]])
        self.L = []
        c = [("E89A48", "7A3214"), ("F4C078", "A85C28"), ("FFF4DC", "D8C49A"), ("FFFDF0", "DCD8AE"), ("F8FCE0", "C8D898"), ("F0F8D0", "B0CC84"), ("E4F0D8", "9AB49A"), ("D8D4F0", "8A7AC0"), ("C8B0F0", "6A48B0")]
        w, h = 1000, 1720
        for k, (a, b) in enumerate(c):
            z = 1.0 + .62 * k
            R = 300 / z ** .72 / 1.28
            d = Dessin(w, h)
            d.c.set_fill_rule(1)
            d.c.rectangle(0, 0, w, h)
            Q = [(w / 2 + x * R, h / 2 - y * R) for x, y in P] + [(w / 2 - x * R, h / 2 - y * R) for x, y in P[::-1]]
            d.ligne(Q, True).plein()
            t = decoupe(d.alpha(), a, b, ombre=(0, 13, 19, .62), bord=("FFFFFF", .75, 5), relief=.35, grain=.045, lum=[(w / 2, h / 2, 380, "FFFFFF", .10)])
            if k < 2:
                t = C.grain_matiere(t, .22, .02, 4 + k)
            self.L.append((Calque(t, 540, 930, z, 1.28), Calque(floutex(t, 3.2), 540, 930, z, 1.28)))
        self.po = Poussieres(180, 3, (1, .95, .8), 3.0, 0, H, (0, -14), (.5, 6))

    def image(self, t):
        u = sat((t - self.t0 + .25) / (self.t1 - self.t0 + .35))
        cam = Camera(z=mix(-.4, 5.3, u ** 1.15), rot=mix(-.10, .16, u), x=20 * math.sin(t * 1.3), cy=930)
        img = fond([(0, "1A0C3A"), (.5, "4A2A8A"), (1, "140A2C")])
        halo(img, 540, 930, 420, "D8B8FF", .9)
        for q, qf in self.L[::-1]:
            d = q.z - cam.z
            if d > .24:
                te, op = tuple(np.float32((1, .98, .96)) * (.62 + .42 * math.exp(-d * .28))), pas(.24, .50, d)
                f = pas(1.5, 2.6, q.z / d)                                           # tout près : profondeur de champ
                if f < 1:
                    q.poser(img, cam, teinte=te, op=op)
                if f > 0:
                    qf.poser(img, cam, teinte=te, op=op * f)
        halo(img, 540, 930, 330, "E8D0FF", .30)
        eclat(img, .84, .36)
        self.po.poser(img, cam, t, .8)
        return img

    def sons(self):
        return [(self.t0 - .1, "passage", dict(k=1)), (self.t0, "elevation", dict(d=self.t1 - self.t0))]


class _Mur(Plan):
    """Base : un mur de cellules en papier ; l'enzyme violette dans son sac, les composés soufrés jaunes autour (schéma simplifié)."""
    etalon, voile_st = "coran", CELL
    PX, PY, E = 530, 366, 1.13

    def mur(self, y0=860):
        r = np.random.default_rng(5)
        self.fd = fond([(0, "120A2E"), (.5, "2E1C5E"), (1, "0E0824")])
        self.mol, self.enz = C.compose_soufre(15), C.enzyme(120, "F0D0FF", "8A4AD8", 3)
        self.cel = []
        for j in range(-3, 5):
            for i in range(-2, 3):
                g = 1 + int(r.integers(0, 6))
                x, y = 540 + i * self.PX + (self.PX / 2 if j % 2 else 0), y0 + j * self.PY
                if not -420 < x < W + 420:
                    continue
                m = [(sx * r.uniform(.29, .335), sy * r.uniform(.30, .345), r.uniform(-.5, .5), r.uniform(0, TAU)) for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
                e = [(r.uniform(-.11, -.07), r.uniform(-.09, .07), r.uniform(0, TAU)), (r.uniform(.07, .11), r.uniform(-.07, .09), r.uniform(0, TAU))]
                self.cel.append(dict(x=x, y=y, g=g, m=m, e=e, i=i, j=j))

    def dedans(self, img, c, X, Y_, k, t, gm=0.0, ge=0.0, op=1.0):
        w, h = 470 * k, 330 * k
        _, (sx, sy), _ = C.cellule(470, 330, c["g"])
        for dx, dy, p in c["e"]:
            poser_libre(img, self.enz, X + (sx - 235) * k + dx * w + 5 * k * math.sin(t * 1.4 + p), Y_ + (sy - 165) * k + dy * h + 5 * k * math.cos(t * 1.2 + p), .30 * k * (1 + .12 * ge), .4 * math.sin(t * .7 + p), op, teinte=tuple(np.float32((1, 1, 1)) * (1 + .15 * ge)))
        for dx, dy, a, p in c["m"]:
            poser_libre(img, self.mol, X + dx * w + 5 * k * math.sin(t * 1.1 + p), Y_ + dy * h + 4 * k * math.cos(t * 1.5 + p), .74 * k * (1 + .14 * gm), a + .15 * math.sin(t * .9 + p), op, teinte=tuple(np.float32((1, 1, 1)) * (1 + .25 * gm)))


class Cellules(_Mur):
    """Un mur de cellules : dans chacune, l'enzyme violette est enfermée dans son petit sac ; les composés soufrés, jaunes, restent dehors."""
    debut = "indice1:des-0.10"
    transition = ("fondu", .36)

    def preparer(self):
        v = self.v
        self.tc, self.te, self.ts = v("indice1:composes"), v("indice1:enzyme"), v("indice1:separes")
        self.carton("indice1:des", self.t1 + .05, ["Deux ingrédients", "bien *séparés*"], etiquette="PREMIER INDICE", ref="schéma simplifié", taille=88, voile=.52, c_voile=CELL)
        self.mur()
        self.po = Poussieres(120, 4, (.9, .8, 1), 2.6, 0, H, (5, -8))

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        cam = Camera(x=mix(-60, 46, u), y=mix(26, -8, u), z=mix(-.06, .05, u), rot=mix(.025, -.015, u), cy=860)
        gm, ge = cloche(t, self.tc - .12, self.tc + .15, self.te - .25, self.te), pas(self.te - .10, self.te + .20, t)
        gs = pas(self.ts - .3, self.ts, t)
        for c in self.cel:
            X, Y_, k = cam.point(c["x"], c["y"], 1.0)
            k *= self.E
            if not (-330 * k < X < W + 330 * k and -240 * k < Y_ < H + 240 * k):
                continue
            tx, (sx, sy), (a, b) = C.cellule(470, 330, c["g"])
            poser_libre(img, tx, X, Y_, k)
            if gm > .02:
                halo(img, X, Y_, 250 * k, "FFE060", .13 * gm)
            if ge > .02:
                halo(img, X + (sx - 235) * k, Y_ + (sy - 165) * k, 105 * k, "C890FF", .42 * ge * (1 + .3 * math.sin(t * 5)))
            self.dedans(img, c, X, Y_, k, t, gm, ge)
            if gs > .02:                                                             # la cloison du sac s'illumine
                d = Dessin(int(a * 2.3 * k / 2), int(b * 2.3 * k / 2))
                d.rond(d.w / 2, d.h / 2, a * k / 2 * 1.02, b * k / 2 * 1.02).trait(2.4)
                m = d.alpha() * gs * (.75 + .25 * math.sin(t * 6))
                poser_libre(img, decoupe(m, "FFF4FF", "FFE0FF", ombre=None, relief=0, grain=0), X + (sx - 235) * k, Y_ + (sy - 165) * k, 2.0)
        self.hero = cam.point(540, 860, 1.0)
        eclat(img, .84, .34)
        self.po.poser(img, cam, t, .7)
        return img

    def textes(self, img, t):
        if not hasattr(self, "hero"):
            self.image(t)
        x, y, k = self.hero
        etiquette(img, t, "composés soufrés", x, 1036, self.tc - .1, None, "jaune")
        etiquette(img, t, "alliinase", x, y + 82 * k, self.te, None, "violet")

    def moments(self):
        return [self.tc + .3, self.te + .5, self.ts + .1]

    def sons(self):
        return [(self.t0, "vide", {}), (self.tc, "perle", dict(k=1)), (self.te, "perle", dict(k=3)), (self.ts, "carillon", {})]


class Lame(_Mur):
    """La lame descend à travers le mur : les parois craquent, les sacs éclatent, tout se mélange."""
    debut = "indice1:mais-0.10"
    transition = ("fondu", .30)

    def preparer(self):
        v = self.v
        self.tl, self.tb = v("indice1:lame"), v("indice1:cellules")
        self.carton("indice1:quand", v("indice1:la#2") - .06, ["La lame *casse*", "les cellules"], etiquette="PREMIER INDICE", ref="schéma simplifié", taille=96, voile=.50, c_voile=CELL)
        self.carton("indice1:la#2", self.t1 + .05, ["La barrière", "*cède*"], etiquette="PREMIER INDICE", ref="schéma simplifié", taille=108, voile=.50, c_voile=CELL)
        self.mur()
        self.X0 = 640
        self.co = coin_acier(150, 2100, biseau=1200)
        self.T = np.linspace(self.t0 - .4, self.t1 + .5, 200)
        self.yt = np.array([self.pointe(q) for q in self.T])
        r = np.random.default_rng(8)
        self.ec = [(r.uniform(0, TAU, 26), r.uniform(120, 620, 26), r.uniform(5, 20, 26)) for _ in range(9)]
        self.bu = [C.bulle(R, "B070F0", .85) for R in (12, 18, 26)]
        self.po = Poussieres(120, 4, (.9, .8, 1), 2.6, 0, H, (5, -8))

    def pointe(self, t):
        q = sat((t - self.tl + .30) / (self.v("indice1:cede") + .35 - self.tl + .30))
        return mix(-160, 1700, q ** 1.35)

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        yb = self.pointe(t)
        s = 5 * math.sin(t * 60) * (1 if -100 < yb < 1650 else 0)
        cam = Camera(x=mix(-30, 26, u) + s, y=mix(-10, 24, u), z=mix(.13, .05, u))

        def ouv(y):                                                                  # demi-largeur de la fente à la hauteur y
            return 0 if y > yb else min((yb - y) * .115, 84)
        crues = []
        for c in self.cel:
            X, Y_, k = cam.point(c["x"], c["y"], 1.0)
            k *= self.E
            if not (-400 * k < X < W + 400 * k and -240 * k < Y_ < H + 240 * k):
                continue
            tx, (sx, sy), _ = C.cellule(470, 330, c["g"])
            dx = self.X0 - X
            g = ouv(Y_)
            if abs(dx) < 205 * k and yb > Y_ - 165 * k:                              # cellule tranchée : deux moitiés qui s'écartent
                n = int(np.clip(235 + dx / k, 20, 450))
                for q, sg in ((tx[:, :n], -1), (tx[:, n:], 1)):
                    if q.shape[1] < 6:
                        continue
                    q = q.copy()
                    q[:, 0] = q[:, -1] = 0
                    cx = X + ((0 if sg < 0 else n) + q.shape[1] / 2 - 235) * k
                    poser_libre(img, q, cx + sg * g * 1.02, Y_, k, sg * .0011 * g)
                crues.append((c, X, Y_, k, sx, sy, len(crues)))
            else:
                p = math.copysign(1, -dx) * g * .92
                poser_libre(img, tx, X + p, Y_, k)
                self.dedans(img, c, X + p, Y_, k, t)
        h, w = self.co.shape[:2]
        for c, X, Y_, k, sx, sy, n in crues:                                         # le sac éclate, enzymes et composés se mêlent
            tk = float(np.interp(Y_ - 20, self.yt, self.T))
            w_ = t - tk
            if w_ < 0:
                self.dedans(img, c, X, Y_, k, t)
                continue
            A, V_, R = self.ec[n % 9]
            d = V_ / 3.2 * (1 - np.exp(-3.2 * w_)) * k
            halo(img, self.X0, Y_, 240, "D8A0FF", .9 * math.exp(-w_ * 5))
            for i in range(26):
                poser_libre(img, self.bu[i % 3], self.X0 + math.cos(A[i]) * (d[i] + 50), Y_ + math.sin(A[i]) * d[i] * .8 + 60 * w_ * w_, R[i] / (12, 18, 26)[i % 3] * k * .8, 0, .95 * (1 - pas(.9, 1.7, w_)))
            e = sortie(w_ / 1.0, 2.4)
            for i, (dx, dy, p) in enumerate(c["e"]):
                sg = 1 if i else -1
                poser_libre(img, self.enz, X + (sx - 235) * k + dx * 470 * k + sg * e * 165 * k, Y_ + dy * 330 * k + e * 40 * math.sin(p) + 6 * math.sin(t * 2 + p), .34 * k, p + w_ * 1.4 * sg)
            for i, (dx, dy, a, p) in enumerate(c["m"]):
                poser_libre(img, self.mol, X + dx * 470 * k * (1 + .25 * e) + 34 * e * math.sin(p + t), Y_ + dy * 330 * k * (1 - .5 * e) + 26 * e * math.cos(p * 2 + t), .80 * k, a + w_ * (1.8 if i % 2 else -1.5))
        poser_libre(img, self.co, self.X0, yb, 1.0, 0, 1, ay=(h - 14) / h)
        if -60 < yb < H:
            halo(img, self.X0, yb, 120, "FFFFFF", .55)
            halo(img, self.X0, yb + 10, 330, "C890FF", .35)
        eclat(img, .84, .36)
        self.po.poser(img, cam, t, .7)
        return img

    def moments(self):
        return [self.tl + .2, self.tb + .1, self.v("indice1:cede") + .1]

    def sons(self):
        return [(self.tl - .25, "couteau", {}), (self.tl + .15, "coupe", {}), (self.tb, "morceau", {}), (self.v("indice1:barriere"), "fracture", {}), (self.v("indice1:cede"), "pschit", {})]


class Choc(Plan):
    """L'enzyme violette et le composé soufré se retrouvent face à face et s'emboîtent."""
    debut = "indice1:et#2-0.10"
    transition = ("fondu", .28)
    etalon, voile_st = "coran", CELL

    def preparer(self):
        self.tr = min(self.v("indice1:rencontrent") + .20, self.t1 - .35)
        self.carton("indice1:et#2", self.t1 + .05, ["Et ils se", "*rencontrent*"], etiquette="PREMIER INDICE", ref="schémas simplifiés", taille=104, voile=.44, c_voile=CELL)
        self.fd = fond([(0, "120A2E"), (.45, "3A2270"), (.62, "4A2A78"), (1, "0E0824")])
        self.en, self.mo, self.ti = C.enzyme(230), C.compose_soufre(40), Tissu()
        self.fl = [(floutex(m, 6), x, y, z, p) for m, (x, y, z, p) in zip((C.enzyme(120), C.compose_soufre(30), C.enzyme(90), C.compose_soufre(24)), ((40, 1500, .8, 1), (980, 1560, .9, 2), (1010, 640, 1.2, 3), (90, 700, 1.4, 4)))]
        self.po = Poussieres(170, 9, (.95, .85, 1), 2.6, 0, H, (4, -12))

    def image(self, t):
        w = t - self.tr
        img = self.fd.copy()
        cam = Camera(x=12 * math.sin(t * .8) + 40 * self.u(t), z=.07 * self.u(t))
        self.ti.poser(img, cam, t)
        for tex, x, y, z, p in self.fl:
            Calque(tex, x, y, z + .4, op=.6).poser(img, cam, dx=22 * math.sin(t * .6 + p), dy=26 * math.cos(t * .5 + p), rot=.3 * t * (1 if p % 2 else -1))
        q = entree((t - self.t0 + .25) / (self.tr - self.t0 + .25), 1.8)
        x0, x1 = mix(190, 410, q), mix(1040, 696, q)
        f = math.exp(-max(w, 0) * 3.4) * pas(-.05, .03, w)
        y = 885
        halo(img, x0, y, 380, "B070FF", .45)
        halo(img, x1, y, 330, "FFE060", .40)
        poser_libre(img, self.en, x0, y + 10 * math.sin(t * 2), .90 + .10 * f, .10 * math.sin(t * 1.7))
        poser_libre(img, self.mo, x1, y + 6 * math.sin(t * 2.4) + 10, 1 + .12 * f, .12 * math.sin(t * 2.1) * (1 - q) - .06)
        if w > -.05:
            halo(img, 540, y, 360 + 420 * max(w, 0), "FFF0D0", 1.05 * f)
            for k in range(2):
                v = w - .10 * k
                if 0 < v < .9:
                    d = Dessin(W // 2, H // 2)
                    d.rond(270, y / 2, (60 + 640 * sortie(v / .9)) / 2).trait(5 * (1 - v / .9) + .5)
                    N.ajouter(img, d.alpha()[..., None] * col("F0D8FF"), .9 * (1 - v / .9), True)
        eclat(img, .78, .44)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.tr - .35, self.tr + .06]

    def sons(self):
        return [(self.tr - .6, "montee", dict(d=.6)), (self.tr, "accord", {}), (self.tr, "impact_doux", {})]


class Fil(Plan):
    """Gros plan sur la lame : une lumière glisse le long du tranchant."""
    debut = "indice2:debut+0.05"
    transition = ("glisse", .44, dict(sens=1))
    etalon, voile_st = "genese", NUIT_

    def preparer(self):
        self.carton("indice2:debut", self.t1 + .05, ["Le couteau ne fait", "pas que *trancher*"], etiquette="DEUXIÈME INDICE", taille=88, voile=.42, c_voile=NUIT_)
        self.fd = fond([(0, "0E0A22"), (.45, "3A2242"), (.62, "7A4A44"), (1, "160A16")])
        c = C.coeur_oignon(300, 10)
        self.co = Calque(floutex(c, 3), 700, 1000, 3.2, 2.3)
        self.k = C.couteau(1500)
        self.po = Poussieres(150, 5, (1, .92, .8), 2.6, 0, H, (6, -10))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        cam = Camera(x=mix(-60, 60, u), y=mix(20, -20, u), z=.10 * u)
        self.co.poser(img, cam, rot=.10 * w, teinte=(.62, .52, .58))
        halo(img, 760, 700, 620, "FFC890", .34)
        r = mix(-.42, -.30, doux(u))
        x, y = mix(640, 560, sortie(u, 2)), mix(700, 985, sortie((w + .25) / 1.0, 2.6))
        e = 1.02
        halo(img, x, y + 60, 560, "0A0612", .0)
        self.k.poser(img, x, y, e, r)
        # reflet : un point de lumière court le long du fil
        q = pas(.10, .95, u)
        s = mix(-.36, .27, q) * 1500 * e
        yy = -(abs(s / 1500 / e + .02) * 26 if s < 0 else 0)
        X, Y_ = x + s * math.cos(r) - yy * math.sin(r), y + s * math.sin(r) + yy * math.cos(r) - 6
        halo(img, X, Y_, 90, "FFFFFF", 1.0)
        halo(img, X, Y_, 330, "FFE8C0", .55)
        d = Dessin(W // 2, H // 2)
        L = 150
        for a, l in ((r, 1.0), (r + math.pi / 2, .62)):
            d.ligne([((X - L * l * math.cos(a)) / 2, (Y_ - L * l * math.sin(a)) / 2), ((X + L * l * math.cos(a)) / 2, (Y_ + L * l * math.sin(a)) / 2)]).trait(1.7)
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 4)[..., None] * col("FFF4E0"), 1.2, True)
        N.ajouter(img, m[..., None] * col("FFFFFF"), .8, True)
        eclat(img, .82, .44)
        self.po.poser(img, cam, t, .9)
        return img

    def sons(self):
        return [(self.t0 - .05, "couteau", {}), (self.t0 + .5, "carillon", {})]


class Pression(Plan):
    """En coupe : la lame enfonce la peau de la couche, les cellules se tassent, la pression monte, puis la peau cède. Schéma simplifié."""
    debut = "indice2:en-0.10"
    transition = ("fondu", .36)
    etalon, voile_st = "coran", CELL

    def preparer(self):
        v = self.v
        self.tp = v("indice2:perce") + .12
        self.ta = v("indice2:appuyant") - .10
        self.carton("indice2:en", v("indice2:et#2") - .06, ["En appuyant :", "*sous pression*"], etiquette="DEUXIÈME INDICE", ref="schéma simplifié", taille=92, voile=.44, c_voile=CELL)
        self.carton("indice2:et#2", self.t1 + .05, ["Puis la peau", "*cède*"], etiquette="DEUXIÈME INDICE", ref="schéma simplifié", taille=108, voile=.44, c_voile=CELL)
        self.fd = fond([(0, "120C2A"), (.40, "3E2A5A"), (.52, "7A5870"), (1, "120A24")])
        self.c, self.co = Couche(), coin_acier(190, 2500, biseau=1000)
        self.br = Brouillard(420, 3, "F4FFD0", .62, (500, 2000), 2.5, 260, (1.6, 6), 30, .22)
        self.po = Poussieres(130, 5, (1, .9, .95), 2.6, 0, H, (5, -10))

    def image(self, t):
        u, w = self.u(t), t - self.tp
        img = self.fd.copy()
        halo(img, 640, 620, 620, "F0B8D8", .28)
        p = doux((t - self.ta) / max(self.tp - self.ta, .4))
        z = mix(1.0, 1.10, u)
        x, ys = 610, 915
        e = 205 * p if w < 0 else 205 * (.30 + .70 * math.exp(-w * 6) * math.cos(w * 22))
        g = 0 if w < 0 else 58 * sortie(w / .35, 2.5)
        tr = (3 + 4 * p) * math.sin(t * 47) * p if w < 0 else 9 * math.exp(-w * 7) * math.sin(w * 60)
        self.c.poser(img, x + tr, ys, e, g, dx=14 * math.sin(t * .5), lum=mix(np.ones(3), np.array([1.10, .92, .98]), p))
        yb = ys + e if w < 0 else ys + 205 + 620 * w ** 1.1
        h = self.co.shape[0]
        if w < 0 and p > .02:                                                        # la pression : des ondes qui se serrent sous la lame
            d = Dessin(W // 2, H // 2)
            for j in range(6):
                q = ((t * .85 + j / 6) % 1.0)
                R = (70 + 330 * (1 - q)) * (1 - .25 * p)
                d.c.set_source_rgba(1, 1, 1, min(q * 1.4, 1) * min((1 - q) * 6, 1) * p)
                d.c.new_sub_path()
                d.c.arc((x + tr) / 2, (yb + 34) / 2, R / 2, .16 * math.pi, .84 * math.pi)
                d.trait(1.6 + 2.6 * q)
            m = d.alpha()
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("FF6A9A"), 1.7, True)
            N.ajouter(img, m[..., None] * col("FFE0E8"), .9, True)
            halo(img, x, yb + 120, 340, "FF5A8A", .75 * p ** 1.5)
        poser_libre(img, self.co, x + tr, yb, 1.0, 0, 1, ay=(h - 16) / h)
        if w > 0:
            halo(img, x, ys + 40, 460, "F0FFC0", 1.2 * math.exp(-w * 6))
            self.br.poser(img, x - 40, ys + 10, w, 1.0, 1.05)
            self.br.poser(img, x + 40, ys + 10, w * .94, 1.0, 1.05, part=.6)
        if z > 1:
            M = np.float32([[z, 0, (1 - z) * x], [0, z, (1 - z) * 900]])
            img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        eclat(img, .82, .40)
        self.po.poser(img, Camera(), t, .7)
        return img

    def moments(self):
        return [self.ta + .3, self.tp - .12, self.tp + .10, self.t1 - .1]

    def sons(self):
        return [(self.ta, "presse", {}), (self.ta + .2, "montee", dict(d=max(self.tp - self.ta - .2, .5))), (self.tp, "coupe", {}), (self.tp + .02, "pschit", {}), (self.tp, "impact_doux", {})]


class Jet(Plan):
    """Un brouillard de gouttelettes jaillit de la fente ; la caméra file avec elles vers le haut."""
    debut = "indice2:un-0.08"
    transition = ("lumiere", .34, dict(cx=610, cy=900, c="F0FFC0"))
    etalon, voile_st = "genese", NUIT_

    def preparer(self):
        v = self.v
        self.tj, self.t40 = v("indice2:jaillit") - .25, v("indice2:40")
        self.carton("indice2:un", v("indice2:jusqua") - .08, ["Un *brouillard*", "de gouttelettes"], etiquette="DEUXIÈME INDICE", taille=96, voile=.42, c_voile=NUIT_)
        self.carton("indice2:jusqua", self.t1 + .05, ["Jusqu'à *40 mètres*", "par seconde"], etiquette="DEUXIÈME INDICE", ref="soit 144 km/h", taille=88, voile=.42, c_voile=NUIT_)
        self.cu = C.Cuisine("nuit", etagere_y=700)
        w = 1900
        d = Dessin(w, 900)
        d.courbe([(-40, 330), (300, 150), (660, 60), (930, 34), (970, 60), (1240, 60), (1600, 150), (1940, 330), (1940, 950), (-40, 950)], True, .6).plein()
        m = d.alpha()
        s = C.masque(w, 900, lambda q: q.ligne([(880, 0), (1020, 0), (958, 260), (942, 260)], True).plein())
        t = decoupe(m * (1 - s), "F4B860", "7A3414", ombre=(0, -8, 20, .5), bord=("FFF0C8", .9, 7), relief=.35, lum=[(950, 40, 260, "F0FFB0", .40)])
        n = C.masque(w, 900, lambda q: [q.courbe([(950 + x * .25, 60), (950 + x * .7, 330), (950 + x, 900)]).trait(5) for x in range(-1500, 1501, 118)])
        self.o = C.grain_matiere(C.sur(t, decoupe(n * m * (1 - s) * .7, "8A4018", "4A1C0C", **C.GRAVE)), .2, .008, 4)
        self.br = [Brouillard(420, 11, "F4FFD0", .34, (900, 3400), 1.5, 120, (1.6, 6.5), 24, .9, (1.2, 2.4)), Brouillard(420, 12, "E8FFB8", .46, (600, 2900), 1.6, 120, (1.4, 5), 18, 1.0, (1.2, 2.4))]
        r = np.random.default_rng(6)
        self.tr = [(r.uniform(0, W), r.uniform(0, 1), r.uniform(.7, 1.6), r.uniform(60, 240), r.uniform(.8, 2.4)) for _ in range(46)]
        self.po = Poussieres(120, 5, (.95, 1, .75), 2.6, 0, H, (5, -20))

    def image(self, t):
        u, w = self.u(t), t - self.t0 + .35
        img = np.zeros((H, W, 3), np.float32)
        p = doux((t - self.t0 - .25) / max(self.t1 - self.t0 - .3, .8))
        dy = 640 * p                                                                  # la caméra monte
        self.cu.poser(img, Camera(x=20 * math.sin(t * .5), y=-dy * .45 + 120, z=.10), t)
        x, y = 540, 1130 + dy
        halo(img, x, y - 180, 620, "E8FF9A", .50)
        v = cloche(t, self.t40 - .5, self.t40, self.t1 - .1, self.t1 + .4)
        d = Dessin(W // 2, H // 2)                                                    # traits de vitesse
        for q, p0, s, L, e in self.tr:
            yy = H - ((t * 1500 * s + p0 * (H + 400)) % (H + 400)) + 200
            d.c.set_source_rgba(1, 1, 1, .55 * v)
            d.ligne([(q / 2, yy / 2), ((q + (q - 540) * .04) / 2, (yy + L * (1 + v)) / 2)]).trait(e)
        N.ajouter(img, d.alpha()[..., None] * col("F0FFD0"), .6, True)
        for k in range(6):
            self.br[k % 2].poser(img, x, y - 10, w * 1.05 - .85 * k, 1.0, 1.0 + .10 * v)
        poser_libre(img, self.o, 540, y - 60, 1.0, .01 * math.sin(t * 1.3), ay=0)
        halo(img, x, y, 170, "FAFFE0", .85)
        eclat(img, .80, .46)
        self.po.poser(img, Camera(y=-dy), t, .9)
        return img

    def moments(self):
        return [self.t0 + .35, self.tj + .4, self.t40 + .3]

    def sons(self):
        return [(self.t0 + .02, "pschit", {}), (self.t0, "brume", dict(d=self.t1 - self.t0)), (self.t40 - .55, "passage", dict(k=2)), (self.t40, "accord_doux", {})]


# ================================================================ LA RÉACTION
class Transforme(Plan):
    """L'alliinase saisit un composé soufré, un éclair, et en relâche un autre : l'acide sulfénique. Schémas simplifiés."""
    debut = "revelation:debut-0.14"
    transition = ("encre", .48, dict(sens="bas", c="B890FF"))
    etalon, voile_st = "coran", CELL
    X, YE = 392, 850

    def preparer(self):
        v = self.v
        self.ta, self.tt, self.tc, self.ts = v("revelation:lalliinase"), v("revelation:transforme") + .15, v("revelation:composes"), v("revelation:acide")
        self.carton("revelation:lalliinase-0.10", self.t1 + .05, ["Première enzyme :", "l'*alliinase*"], etiquette="LA RÉACTION", ref="schémas simplifiés", taille=88, voile=.44, c_voile=CELL)
        self.fd = fond([(0, "120A30"), (.40, "3A2070"), (.66, "5A3280"), (1, "0E0826")])
        self.en, self.a, self.b, self.ti = C.enzyme(250), C.compose_soufre(33), C.acide_sulfenique(46), Tissu()
        self.k = [self.tt] + [q for q in (self.tt + (self.ts - self.tt) * .55, self.ts + .15) if q < self.t1 - .1]
        self.fl = [(floutex(m, 6), x, y, z, p) for m, (x, y, z, p) in zip((C.enzyme(120), C.compose_soufre(26), C.enzyme(90)), ((60, 1580, .8, 1), (960, 1600, .9, 2), (1000, 560, 1.5, 3)))]
        self.po = Poussieres(170, 9, (.95, .85, 1), 2.6, 0, H, (4, -12))

    def image(self, t):
        img = self.fd.copy()
        cam = Camera(x=10 * math.sin(t * .8) + 60 * self.u(t), z=.10 * self.u(t))
        self.ti.poser(img, cam, t)
        for tex, x, y, z, p in self.fl:
            Calque(tex, x, y, z + .4, op=.6).poser(img, cam, dx=20 * math.sin(t * .6 + p), dy=24 * math.cos(t * .5 + p), rot=.3 * t * (1 if p % 2 else -1))
        f = max([math.exp(-max(t - q, 0) * 5) * pas(-.06, .02, t - q) for q in self.k])
        X, Y_ = self.X, self.YE + 8 * math.sin(t * 1.8)
        halo(img, X, Y_, 460, "B070FF", .50 + .35 * f)
        px, py = X + 185, Y_                                                         # la poche de l'enzyme
        for q in self.k:                                                             # arrivée par en haut, départ par en bas
            w = t - q
            if -.75 < w < 0:
                e = entree((w + .75) / .75, 1.7)
                x, y = mix(1180, px + 62, e), mix(600, py, e ** 1.6)
                halo(img, x, y, 190, "FFE060", .35)
                poser_libre(img, self.a, x, y, 1.0 - .10 * e, .5 * (1 - e) + .08 * math.sin(t * 3))
            elif 0 <= w < 1.7:
                e = entree((w - .05) / 1.6, 1.5)
                x, y = mix(px + 40, 1190, e), mix(py, 915, sat(e * 1.6) ** .9)
                halo(img, x, y, 190, "FFB050", .45)
                poser_libre(img, self.b, x, y, .9 + .15 * math.exp(-w * 6), .10 * math.sin(t * 2) + .25 * e)
        poser_libre(img, self.en, X, Y_, 1 + .07 * f, .05 * math.sin(t * 1.5))
        halo(img, px, py, 210, "FFF4E0", 1.1 * f)
        eclat(img, .80, .42)
        self.po.poser(img, cam, t, .9)
        return img

    def textes(self, img, t):
        etiquette(img, t, "composé soufré", 800, 655, self.k[0] - .55, None, "jaune")
        etiquette(img, t, "acide sulfénique", 640, 1034, self.ts - .12, None, "orange")

    def moments(self):
        return [self.k[0] - .3, self.k[0] + .35, self.ts + .4]

    def sons(self):
        return [(self.t0, "vide", {})] + [(q, "perle", dict(k=1 + i)) for i, q in enumerate(self.k)] + [(q, "pschit", dict(g=.5)) for q in self.k]


class Japon(Plan):
    """2002 : devant un grand soleil rouge et des vagues de papier, une deuxième enzyme, turquoise, se lève."""
    debut = "revelation:et-0.08"
    transition = ("page", .62, {})
    etalon, voile_st = "genese", "1A0E2C"

    def preparer(self):
        v = self.v
        self.ti = v("revelation:identifiee")
        self.carton("revelation:une-0.10", self.ti - .06, ["Une *deuxième*", "enzyme"], etiquette="LA RÉACTION", taille=104, voile=.42, c_voile="1A0E2C")
        self.carton("revelation:identifiee", self.t1 + .05, ["*2002* : des chercheurs", "japonais l'identifient"], etiquette="LA RÉACTION", taille=80, voile=.46, c_voile="1A0E2C")
        self.fd = fond([(0, "1C1440"), (.26, "5A2E5E"), (.44, "C8584A"), (.58, "FFB07A"), (1, "F0D0A0")])
        d = Dessin(900, 900)
        d.rond(450, 450, 350).plein()
        self.so = C.grain_matiere(decoupe(d.alpha(), "F0503A", "B8221E", bord=("FFD8B0", .8, 6), ombre=(0, 6, 22, .35), relief=.2), .10, .008, 5)
        self.mo = [bande(2000, 40, 1400, 1180, 5.0, 300, 17, 2.2, "montagne", "8A5A8A", "4A2E62", bord=("FFD8C0", .7, 4)), bande(2000, 40, 1400, 1270, 3.2, 210, 29, 2.8, "montagne", "5A3A70", "2A1C48", bord=("FFC8B0", .7, 4))]
        self.nu = [Calque(D.banc_nuages(700, 110, "FFF0DC", "F0B898", 40 + k), x, y, z) for k, (x, y, z) in enumerate(((160, 930, 4.0), (930, 1010, 3.4)))]
        self.va = [Calque(C.seigaiha(1700, 620, 118, "F2D8B0", "2E4A8A", "FFF6E0"), 540, y, z, ay=0) for y, z in ((1200, 2.4), (1330, 1.7), (1500, 1.15))]
        self.en = C.enzyme(190, "5AE8E0", "146A8A", 5)
        self.po = Poussieres(140, 5, (1, .9, .7), 2.6, 0, H, (5, -10))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        cam = Camera(x=mix(-50, 50, u), y=mix(20, -12, u), z=mix(0, .12, u))
        x, y, k = cam.point(600, 830, 9)
        halo(img, x, y, 620, "FFC890", .45)
        poser_libre(img, self.so, x, y, k * (.98 + .02 * math.sin(t)))
        for q in self.mo:
            q.poser(img, cam)
        for i, q in enumerate(self.nu):
            q.poser(img, cam, dx=(14 if i else -14) * w)
        brume(img, 940, 1400, "FFD8B8", .30, t, .008, .05, 3)
        e = sortie((w - .02) / 1.15, 2.6)
        X, Y_ = x - 20, mix(1420, 838, e) + 9 * math.sin(t * 1.7)
        for i, q in enumerate(self.va):
            if i == 1:
                halo(img, X, Y_, 330, "8AFFF4", .50 * e)
                poser_libre(img, self.en, X, Y_, mix(.75, 1.0, e), .25 * math.sin(t * .9))
            q.poser(img, cam, dx=(24, -30, 36)[i] * math.sin(t * .9 + i * 1.7), dy=12 * math.sin(t * 1.5 + i * 1.3) + 26 * (1 - e) * i)
        eclat(img, .84, .38)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.t0 + .5, self.ti - .1, self.ti + .6, self.t1 - .1]

    def sons(self):
        return [(self.t0 - .1, "parchemin", {}), (self.t0, "lac", dict(d=self.t1 - self.t0)), (self.ti, "cloche", {})]


class Irritant(Plan):
    """La deuxième enzyme saisit l'acide sulfénique ; il en ressort vert acide, brillant : le facteur lacrymal, l'irritant. Schémas simplifiés."""
    debut = "revelation:le-0.12"
    transition = ("fondu", .36)
    etalon, voile_st = "neutre", "0C1E1C"

    def preparer(self):
        v = self.v
        self.tc, self.tf = v("revelation:change") + .22, v("revelation:facteur")
        self.carton("revelation:le", v("revelation:quon") - .05, ["Elle le change", "en *irritant*"], etiquette="LA RÉACTION", ref="schémas simplifiés", taille=96, voile=.44, accent=ACIDE, c_voile="0C1E1C")
        self.carton("revelation:quon", self.t1 + .05, ["Le *facteur*", "*lacrymal*"], etiquette="L'IRRITANT", ref="schéma simplifié", taille=112, voile=.44, accent=ACIDE, c_voile="0C1E1C")
        self.fd = fond([(0, "061A22"), (.42, "0E4450"), (.66, "2A6A4A"), (1, "061412")])
        self.en, self.a, self.b = C.enzyme(240, "5AE8E0", "146A8A", 5), C.acide_sulfenique(46), C.facteur_lacrymal(92)
        self.p_, self.ti = C.facteur_lacrymal(30), Tissu((.30, .62, .46), 4)
        r = np.random.default_rng(4)
        self.ess = [(k * 2.39996, .48 + .95 * math.sqrt(k / 44), r.uniform(.6, 1.3), r.uniform(0, TAU)) for k in range(44)]
        self.po = Poussieres(260, 9, (.9, 1, .4), 2.8, 0, H, (4, -18))

    def image(self, t):
        w = t - self.tc
        img = self.fd.copy()
        cam = Camera(x=10 * math.sin(t * .8) - 60 * self.u(t), z=.10 * self.u(t))
        self.ti.poser(img, cam, t)
        y = 850 + 8 * math.sin(t * 1.8)
        s = pas(self.tc + .10, self.tc + .85, t)                                      # l'enzyme s'écarte, la molécule vient au centre
        X = mix(400, 60, s)
        f = math.exp(-max(w, 0) * 3.6) * pas(-.06, .02, w)
        halo(img, X, y, 420, "40D8E0", .45 * (1 - .5 * s))
        poser_libre(img, self.en, X, y, (1 + .07 * f) * mix(1, .92, s), .05 * math.sin(t * 1.5) - .3 * s)
        if w < 0:
            e = entree((w + .70) / .70, 1.7)
            x = mix(1200, X + 215, e)
            halo(img, x, y, 220, "FFB050", .40)
            poser_libre(img, self.a, x, y, 1, .4 * (1 - e) + .06 * math.sin(t * 3))
        else:
            q = sortie(w / .8, 2.4)
            x = mix(X + 215, 552, q)
            g = pas(self.tf - .25, self.tf + .25, t)
            halo(img, x, y, 380 + 60 * math.sin(t * 5), "D8FF3A", .55 + .30 * g)
            halo(img, x, y, 170, "F8FFC0", .30)
            for a, d, z, p in self.ess:                                              # il se multiplie
                R = 620 * d * sortie((t - self.tf + .20) / 1.2, 2.0) * g
                if g > .02:
                    poser_libre(img, self.p_, x + R * math.cos(a + .16 * t), y + R * .92 * math.sin(a + .16 * t), z * (.4 + .6 * g), p + t * .7, g)
            poser_libre(img, self.b, x, y, mix(.50, 1.0, rebond(q, 1.4)) * (1 + .02 * math.sin(t * 7)), -.10 + .12 * math.sin(t * 1.2))
            halo(img, x, y, 460 + 500 * w, "F4FFC0", 1.15 * f)
            for k in range(2):
                v = w - .10 * k
                if 0 < v < .9:
                    d = Dessin(W // 2, H // 2)
                    d.rond(x / 2, y / 2, (60 + 640 * sortie(v / .9)) / 2).trait(5 * (1 - v / .9) + .5)
                    N.ajouter(img, d.alpha()[..., None] * col("E8FF9A"), .9 * (1 - v / .9), True)
        eclat(img, .78, .46)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.tc - .2, self.tc + .08, self.tc + .7, self.tf + .5]

    def sons(self):
        return [(self.tc - .6, "montee", dict(d=.6)), (self.tc, "accord", {}), (self.tc, "embrase", dict(d=1.0, g=.5)), (self.tf, "nerf", {})]


class Montee(PlanDeTravail):
    """De l'oignon coupé, l'irritant s'évapore en volutes vert acide ; la caméra le suit jusqu'à l'œil, tout en haut."""
    debut = "oeil:debut-0.14"
    transition = ("lumiere", .46, dict(cx=552, cy=850, c="E8FF9A"))
    etalon, voile_st = "genese", "141A10"
    BOIS = Entier.BOIS

    def preparer(self):
        v = self.v
        self.tm = v("oeil:monte")
        self.carton("oeil:debut", self.tm - .12, ["Il *s'évapore*", "très vite"], etiquette="L'IRRITANT", taille=100, voile=.44, accent=ACIDE, c_voile="141A10")
        self.carton("oeil:monte-0.02", self.t1 + .05, ["Il monte", "jusqu'à *tes yeux*"], etiquette="L'IRRITANT", taille=96, voile=.44, accent=ACIDE, c_voile="141A10")
        self.cu, self.o, self.oe = C.Cuisine("nuit", etagere_y=700), oignon_(), C.Oeil(905, 430)
        self.m = C.facteur_lacrymal(30)
        r = np.random.default_rng(9)
        self.mo = [(r.uniform(-360, 360), r.uniform(0, 1), r.uniform(.6, 1.35), r.uniform(0, TAU)) for _ in range(34)]
        self.R = [((-300, 285, -190, 180, -250, 240)[k], r.uniform(0, TAU), r.uniform(.80, 1.20), k) for k in range(6)]
        self.po = Poussieres(240, 9, (.88, 1, .4), 2.8, 0, H, (4, -60))

    def image(self, t):
        w = t - self.t0
        p = doux((t - self.tm + .35) / max(self.t1 - self.tm + .25, .6))
        D_ = 1560 * p
        img = np.zeros((H, W, 3), np.float32)
        self.cu.poser(img, Camera(x=10 * math.sin(t * .6), y=-D_ * .42, z=.12), t)
        cam = Cam3D((mix(.3, -.1, self.u(t)), 2.1, 4.9), (0, .9, 0), 1500, 540, 960 + D_)
        zb = profondeurs()
        if D_ < 1500:
            self.table(img, cam, 0, .2, 1.0, 4.6, -3.9, 4.0)
            y0 = self.planche(img, cam, zb, 1.9, 1.15)
            for s, x, a in ((-1, -.98, .42), (1, .98, -.42)):
                ombre_sol(img, cam, x, y0 + .004, .1, 1.05, .8, .65)
                self.o.rendre(img, cam, zb, (x, y0, 0), .82, math.pi / 2 + a, ecart=.004, moities=(-1,), lum=(1.12, 1.10, 1.0))
        x, y, _ = cam.proj(np.array([[0, 1.0, .3]]))[0]
        halo(img, x, y - 200, 640, "DCF24A", .42)
        yo = 905 - 1330 * (1 - p)                                                     # l'œil descend dans le cadre
        for x0, ph, s, k in self.R:
            q = np.linspace(0, 1, 60) * sortie((w + .4 - .06 * k) / 1.1, 1.8)
            yy = y + 90 - (1280 + 150 * s) * q
            xx = x + x0 * (1.0 - .55 * q) + (24 + 190 * q) * np.sin(q * 8.6 * s + ph + t * 1.7) + 50 * q * np.sin(q * 3.1 - ph + t * .8)
            C.ruban(img, np.column_stack([xx, yy]), 58 if k % 2 else 40, *(("FBFFC8", "DCF25A"), ("F4FFA0", "C4E44A"), ("FFFFE4", "E8F88A"))[k % 3], op=.66, pli=.8, t=t + k)
        C.vapeur(img, x, y + 60, 760, 1000, t, .75, 8, 6, "F0FF9A", 46, .30)
        for dx, ph, z, a in self.mo:
            q = (w * .55 * z + ph) % 1.0
            poser_libre(img, self.m, x + dx * (1.1 - .3 * q) + 40 * math.sin(q * 6 + a), y - 60 - 1350 * q, z, a + 1.6 * t * (1 if a > 3 else -1), min(q * 6, 1) * min((1 - q) * 5, 1))
        if yo > -760:
            E = np.zeros((H, W, 3), np.float32)
            self.oe.y = yo
            self.oe.poser(E, t, 540, .98 - .10 * p, (.02 * math.sin(t * 3), .10 * (1 - p)), .12 * p)
            xs = np.arange(W, dtype=np.float32)
            b = yo + 640 + 300 * p - 210 * ((xs - 540) / 540) ** 2                    # bord de la joue de papier
            yy = np.arange(H, dtype=np.float32)[:, None]
            m = np.clip(b[None] - yy, 0, 1)
            om = np.clip(1 - (yy - b[None]) / 70, 0, 1) ** 2 * .55 * (yy >= b[None])
            img *= (1 - om)[..., None]
            li = np.exp(-((yy - b[None] + 3) / 3.0) ** 2) * .5
            E += li[..., None] * col("FFD8B8")
            img[:] = img * (1 - m)[..., None] + E * m[..., None]
            for dx, ph, z, a in self.mo[:14]:                                        # les premières molécules passent devant l'œil
                q = (w * .55 * z + ph) % 1.0
                poser_libre(img, self.m, x + dx * (1.1 - .3 * q) + 40 * math.sin(q * 6 + a), y - 60 - 1350 * q, z, a + 1.6 * t * (1 if a > 3 else -1), .9 * p * min(q * 6, 1) * min((1 - q) * 5, 1))
        eclat(img, .82, .42)
        self.po.poser(img, Camera(y=-D_), t, .9)
        return img

    def moments(self):
        return [self.t0 + .5, self.tm + .15, self.t1 - .15]

    def sons(self):
        return [(self.t0, "brume", dict(d=self.tm - self.t0 + .4)), (self.tm - .2, "elevation", dict(d=self.t1 - self.tm + .2))]


class Cornee(Plan):
    """Tout près de l'œil : l'irritant touche la cornée et ses nerfs s'allument l'un après l'autre."""
    debut = "oeil:et-0.06"
    transition = ("traversee", .46, dict(cx=540, cy=900, fort=1.35))
    etalon, voile_st = "genese", "1C0E10"

    def preparer(self):
        self.ti, self.tn = self.v("oeil:irrite"), self.v("oeil:nerfs")
        self.carton("oeil:irrite-0.12", self.t1 + .05, ["Il irrite les *nerfs*", "de la cornée"], etiquette="L'IRRITANT", taille=88, voile=.48, accent=ACIDE, c_voile="1C0E10")
        self.oe = C.Oeil(905, 430, graine=5)
        self.m = C.facteur_lacrymal(34)
        r = np.random.default_rng(2)
        self.ch = [(self.t0 + .10 + .13 * k, r.uniform(-250, 250), r.uniform(-230, 230), r.uniform(0, TAU), r.uniform(.8, 1.3)) for k in range(14)]
        self.po = Poussieres(200, 9, (.9, 1, .4), 2.8, 0, H, (4, -20))

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        n = pas(self.tn - .45, self.tn + .20, t)
        tr = 4 * math.sin(t * 52) * n
        self.oe.poser(img, t, 540 + tr, .96 - .16 * n + .03 * math.sin(t * 13) * n, (.02 * math.sin(t * 4), .02), .25 + .60 * n, .30 * u, 1.15 * n, 1 - .20 * n, mix(1.36, 1.50, u))
        for tk, dx, dy, a, z in self.ch:
            w = t - tk
            if w < 0:
                e = 1 - sat(-w / .8)
                if e > 0:
                    d = 900 * (1 - e) ** 1.2
                    poser_libre(img, self.m, 540 + dx + math.cos(a) * d, 900 + dy + math.sin(a) * d, z, a + 3 * w, min(e * 3, 1))
            else:
                halo(img, 540 + dx, 900 + dy, 130, "E8FF6A", 1.0 * math.exp(-w * 7))
                poser_libre(img, self.m, 540 + dx, 900 + dy, z * (1 - .25 * sat(w * 3)), a + .1 * math.sin(t * 8), 1 - pas(.7, 1.5, w))
        halo(img, 540, 900, 420, "FF7A3A", .35 * n * (.6 + .4 * math.sin(t * 17)))
        eclat(img, .84, .36)
        self.po.poser(img, Camera(), t, .8)
        return img

    def moments(self):
        return [self.ti + .1, self.tn + .2, self.t1 - .1]

    def sons(self):
        return [(self.ti, "nerf", {}), (self.tn, "nerf", {}), (self.t0, "brume", dict(d=self.t1 - self.t0))]


class Deluge(Plan):
    """Les larmes débordent : une vague de papier bleu balaie les molécules de l'irritant."""
    debut = "oeil:alors-0.06"
    transition = ("fondu", .34)
    etalon, voile_st = "eau", "06283A"

    def preparer(self):
        v = self.v
        self.tp = v("oeil:pleurer")
        self.carton("oeil:alors", self.t1 + .05, ["Les larmes", "le *chassent*"], etiquette="L'IRRITANT", taille=108, voile=.44, accent=LARME, c_voile="06283A")
        self.oe = C.Oeil(850, 430)
        self.v_ = B.Vagues(5, "9ADCF2", "1A6A94", 7, 62, "FFFFFF")
        self.m = C.facteur_lacrymal(34)
        r = np.random.default_rng(7)
        self.mo = [(r.uniform(-60, W + 60), r.uniform(0, 1), r.uniform(.7, 1.3), r.uniform(0, TAU)) for _ in range(20)]
        self.gt = tuple(self.t0 - .2 + .28 * k for k in range(9))
        self.po = Poussieres(130, 3, (.8, .95, 1), 2.6, 0, H, (8, 10))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = np.zeros((H, W, 3), np.float32)
        b = .5 * math.exp(-((t - self.tp - .10) / .10) ** 2)
        self.oe.poser(img, t, 540, max(.62 - .10 * math.sin(t * 3) * .4 - b, .06), (.03 * math.sin(t * 3), .02), .75 * (1 - .5 * u), 1.0, .4 * (1 - u), .85, 1.02, larmes=self.gt)
        h = pas(self.t0 - .1, self.tp + .10, t)
        y = mix(H + 160, 1030, h) + 16 * math.sin(t * 1.9)
        dx = 230 * w

        def entre(k):
            for x, p, z, a in self.mo:
                if int(p * 4.999) == k:
                    X = (x + dx * (1.0 + .3 * z) + 60) % (W + 260) - 130
                    poser_libre(img, self.m, X, y + 40 + 74 * k + 26 * math.sin(X / 130 + t * 2.2 + a), z, .5 * math.sin(t * 2 + a), .98)
        self.v_.poser(img, Camera(x=-dx * .9), t, y, 88, 1.15, entre)
        halo(img, 540, y - 40, 520, "BFF0FF", .22 * h)
        eclat(img, .84, .34)
        self.po.poser(img, Camera(), t, .8)
        return img

    def moments(self):
        return [self.t0 + .4, self.tp + .2, self.t1 - .3]

    def sons(self):
        return [(self.t0, "lac", dict(d=self.t1 - self.t0 + .2)), (self.tp - .1, "plouf", dict(g=.6))] + [(q, "larme", {}) for q in self.gt[2:7:2]]


# ================================================================ LA PARADE
class Aiguise(PlanDeTravail):
    """Une lame brillante descend lentement à travers l'oignon ; à peine quelques gouttelettes."""
    debut = "astuce:debut-0.16"
    transition = ("lumiere", .50, dict(cx=540, cy=900, c="FFE0A0"))
    etalon, voile_st = "braise", "2A1208"

    def preparer(self):
        v = self.v
        self.tc, self.tl = v("astuce:couteau"), v("astuce:lente")
        self.carton("astuce:debut", v("astuce:un") - .06, ["La *parade* :", "deux gestes"], etiquette="LA PARADE", taille=100, voile=.46, c_voile="2A1208")
        self.carton("astuce:un", self.t1 + .05, ["Couteau *aiguisé*,", "coupe *lente*"], etiquette="LA PARADE", taille=92, voile=.46, c_voile="2A1208")
        self.cu, self.o, self.co = C.Cuisine("chaud", etagere_y=800), oignon_(), C.couteau(1500)
        self.br = Brouillard(46, 5, "F4FFD0", .8, (100, 420), 2.0, 240, (1.6, 4), 5, 1.6, (.8, 1.6))
        self.po = Poussieres(140, 3, (1, .88, .62), 2.4, 0, H, (5, -10))

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        self.cu.poser(img, Camera(x=mix(40, -30, u), y=10 - 20 * u, z=mix(.05, .20, u)), t)
        cam = Cam3D((mix(-.55, .45, u), mix(1.75, 1.95, u), mix(5.1, 4.5, u)), (0, 1.0, 0), 1500, 540, 935)
        self.table(img, cam, 0, .2, 1.1, 4.6, -3.9, 4.0)
        zb = profondeurs()
        y0 = self.planche(img, cam, zb, 1.9, 1.15)
        q = doux((t - self.tc + .5) / max(self.t1 - self.tc + .3, 1))
        ec = .10 * pas(.75, 1.0, q)
        x, Y_, _ = cam.proj(np.array([[0, 1.1, 0]]))[0]
        halo(img, x, Y_, 560, "FFC070", .40)
        ombre_sol(img, cam, 0, y0 + .004, .1, 1.3, 1.0, .7)
        self.o.rendre(img, cam, zb, (0, y0, -.02 - ec), 1, math.pi / 2, ecart=.004, moities=(-1,), lum=(1.12, 1.08, 1.02))
        y = mix(3.05, .22, q)
        X, YY, d = cam.proj(np.array([[.30 + .30 * math.sin(q * 5), y0 + y, 0]]))[0]
        self.co.poser(img, X, YY, 1500 / d / 460, -.05 + .02 * math.sin(t * 2))
        s = pas(self.tc + .10, self.tc + .75, t)
        if 0 < s < 1:                                                                # éclat qui court sur la lame
            a = mix(-520, 300, s) * 1500 / d / 460 * .9
            halo(img, X + a, YY - 40, 90, "FFFFFF", .95 * math.sin(math.pi * s))
            halo(img, X + a, YY - 40, 300, "FFF0D0", .5 * math.sin(math.pi * s))
        self.o.rendre(img, cam, zb, (0, y0, .02 + ec), 1, math.pi / 2, ecart=.004, moities=(1,), lum=(1.12, 1.08, 1.02))
        if y < 2.3:
            self.br.poser(img, x, cam.proj(np.array([[0, y0 + 2.2, 0]]))[0, 1], t - self.tl + .55, .9)
        eclat(img, .80, .40)
        self.po.poser(img, Camera(), t, .9)
        return img

    def moments(self):
        return [self.t0 + .6, self.tc + .4, self.tl + .1]

    def sons(self):
        return [(self.tc, "couteau", {}), (self.tl - .3, "coupe", dict(g=.45))]


class Emousse(Plan):
    """Écran partagé : à gauche la lame aiguisée glisse doucement, à droite la lame émoussée frappe vite et fait jaillir bien plus de gouttelettes. Schéma simplifié."""
    debut = "astuce:parce-0.08"
    transition = ("glisse", .42, dict(sens=1))
    etalon, voile_st = "coran", CELL

    def preparer(self):
        v = self.v
        self.te, self.tp, self.tr = v("astuce:emoussee"), v("astuce:plus"), v("astuce:rapide")
        self.carton("astuce:quune", self.t1 + .05, ["Émoussée, rapide :", "bien *plus* de gouttelettes"], etiquette="LA PARADE", ref="schéma simplifié", taille=78, voile=.50, c_voile=CELL)
        self.fA, self.fB = fond([(0, "0C1A34"), (.45, "2A4A70"), (1, "0C1428")]), fond([(0, "240E1C"), (.45, "6A2E3A"), (1, "1C0A18")])
        self.cA, self.cB = Couche(graine=2, ech=.52), Couche(graine=4, ech=.52)
        self.lA, self.lB = coin_acier(110, 1700), coin_acier(170, 1700, True)
        d = max(self.t1 - self.te, 1.6)
        self.fr = [self.te - .12 + .56 * k for k in range(int((self.t1 + .3 - self.te) / .56) + 1)]
        self.bA = Brouillard(38, 5, "E8FFD8", .8, (120, 520), 2.0, 260, (1.6, 4), 5, .5, (.8, 1.6))
        self.bB = [Brouillard(300, 20 + k, "F4FFC0", .70, (400, 1900), 2.3, 300, (1.6, 6), 26, .16, (.9, 2.0)) for k in range(4)]
        self.po = Poussieres(130, 5, (1, .95, .9), 2.4, 0, H, (5, -10))

    def image(self, t):
        w = t - self.t0
        A, B_ = self.fA.copy(), self.fB.copy()
        ys = 965
        # aiguisée et lente
        q = doux(w / max(self.t1 - self.t0, 1))
        halo(A, 270, 760, 420, "9FD8F4", .28)
        g = 26 * pas(.18, .5, q)
        self.cA.poser(A, 270, ys, 34 * pas(0, .2, q) * (1 - .6 * pas(.2, .4, q)), g, 0, 540, larg=60)
        yb = ys + mix(-60, 360, q)
        h = self.lA.shape[0]
        poser_libre(A, self.lA, 270, yb, 1, 0, 1, ay=(h - 16) / h)
        halo(A, 270, yb, 60, "FFFFFF", .5)
        self.bA.poser(A, 270, ys, t - self.t0 - .55, .9)
        # émoussée et rapide
        halo(B_, 810, 760, 420, "FF9A7A", .30)
        k = sum(t > f for f in self.fr)
        f0 = self.fr[k - 1] if k else self.t0 - 9
        f1 = self.fr[k] if k < len(self.fr) else self.t1 + 9
        x = t - f0
        haut = 250 * math.sin(math.pi * sat((t - f0) / max(f1 - f0, .1))) if k and f1 - f0 < 2 else (0 if k else 250 * sat((f1 - t) / .30))
        e = 150 * math.exp(-x * 7) * (1 if x > 0 else 0)
        s = 12 * math.exp(-x * 9) * math.sin(x * 70) if x > 0 else 0
        g = 46 * pas(-.02, .06, x) * math.exp(-max(x - .1, 0) * 1.6) + 16 * min(k, 1)
        self.cB.poser(B_, 810 + s, ys, e, g, 540, W, larg=150, lum=(1.05, .92, .92))
        h = self.lB.shape[0]
        poser_libre(B_, self.lB, 810 + s, ys + e + 30 - haut, 1, 0, 1, ay=(h - 16) / h)
        if k:
            halo(B_, 810, ys, 300, "F4FFC0", .9 * math.exp(-x * 8))
        for i, f in enumerate(self.fr):
            if t > f:
                self.bB[i % 4].poser(B_, 810 + (-46 if i % 2 else 46), ys, t - f, 1.0)
        img = A
        img[:, 540:] = B_[:, 540:]
        D.faisceau(img, 540, -60, 540, H + 60, 9, 9, "FFF2D8", .85, t, 2)
        eclat(img, .82, .40)
        self.po.poser(img, Camera(), t, .7)
        return img

    def textes(self, img, t):
        etiquette(img, t, "aiguisée, lente", 270, 716, self.t0 + .25, None, "bleu")
        etiquette(img, t, "émoussée, rapide", 800, 716, self.te - .1, None, "rouge")

    def moments(self):
        return [self.t0 + .3, self.te + .1, self.tp + .2, self.t1 - .1]

    def sons(self):
        return [(f, "morceau", {}) for f in self.fr if f < self.t1] + [(f + .02, "pschit", dict(g=.7)) for f in self.fr if f < self.t1]


class Lunettes(Plan):
    """Deux yeux ; des lunettes de natation se posent devant eux, l'irritant et les gouttelettes rebondissent sur les verres."""
    debut = "astuce:et#3-0.10"
    transition = ("fondu", .40)
    etalon, voile_st = "neutre", "0C1830"

    def preparer(self):
        v = self.v
        self.tl, self.tb = v("astuce:lunettes"), v("astuce:barriere")
        self.carton("astuce:et#3", v("astuce:des") - .06, ["Pour *vraiment*", "protéger tes yeux"], etiquette="LA PARADE", taille=88, voile=.46, accent=LARME, c_voile="0C1830")
        self.carton("astuce:des", self.t1 + .05, ["Des *lunettes*", "de natation"], etiquette="LA PARADE", taille=104, voile=.46, accent=LARME, c_voile="0C1830")
        self.oe = C.Oeil(890, 430, ("F2B48C", "C8714E", "6A4E8A", "2E3A7A", "14204A"), ("6ABCE8", "2A6AA8", "C8D8A0"))
        self.lu = C.lunettes(1000)
        self.m = C.facteur_lacrymal(30)
        r = np.random.default_rng(6)
        self.ch = []
        for k in range(22):
            s = 1 if k % 2 else -1
            a = r.uniform(-2.6, -.5) if k % 3 else r.uniform(.3, 2.8)
            self.ch.append((self.tl + .42 + .115 * k, 540 + s * 262 + r.uniform(-140, 140), 890 + r.uniform(-90, 90), a, r.uniform(.7, 1.2)))
        self.po = Poussieres(170, 5, (.9, 1, .5), 2.6, 0, H, (6, -14))

    def image(self, t):
        u = self.u(t)
        E = np.zeros((H, W, 3), np.float32)
        b = math.exp(-((t - self.tl - .42) / .09) ** 2) + math.exp(-((t - self.t0 - .55) / .08) ** 2)
        q = pas(self.tl + .1, self.tl + .7, t)
        self.oe.poser(E, t, 278, max(mix(.70, 1.0, q) - .95 * b, .05), (.05 * math.sin(t * 1.8), .02), .45 * (1 - q), .5 * (1 - q), 0, 1, .52)
        E[:, 540:] = E[:, :540][:, ::-1]                                             # visage symétrique, façon masque de papier
        z = mix(1.06, 1.0, u)
        img = cv2.warpAffine(E, np.float32([[z, 0, (1 - z) * 540], [0, z, (1 - z) * 890]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        halo(img, 540, 890, 620, "9FD0FF", .16)
        w = t - self.tl - .05
        g = sat((w + .55) / .55)
        y = 890 - 1050 * (1 - g ** 1.9) + (16 * math.exp(-w * 7) * math.sin(w * 26) if w > 0 else 0)
        if g > 0:
            poser_libre(img, self.lu, 540, y, z * (1 + .03 * math.exp(-max(w, 0) * 8)), .05 * (1 - g))
            if w > 0:
                x = (t * 420) % 2600 - 500                                            # reflet qui glisse sur les verres
                if -300 < x < W + 300:
                    halo(img, x, y - 40, 130, "FFFFFF", .35)
        for tk, x, yy, a, s in self.ch:
            v = t - tk
            if -.7 < v < 0:
                d = 1100 * (-v / .7)
                poser_libre(img, self.m, x + math.cos(a) * d, yy + math.sin(a) * d, s, a + 5 * v, 1)
            elif 0 <= v < 1.0:
                halo(img, x, yy, 110, "E8FF8A", .9 * math.exp(-v * 9))
                poser_libre(img, self.m, x + math.cos(a) * 520 * v + 60 * v * math.sin(x), yy + math.sin(a) * 420 * v + 700 * v * v, s, a - 7 * v, 1 - pas(.6, 1.0, v))
        eclat(img, .84, .36)
        self.po.poser(img, Camera(), t, .7)
        return img

    def moments(self):
        return [self.t0 + .4, self.tl - .05, self.tl + .6, self.tb + .1]

    def sons(self):
        return [(self.tl - .35, "passage", dict(k=2)), (self.tl + .05, "impact_doux", {}), (self.tb, "carillon", {})] + [(q[0], "goutte", {}) for q in self.ch[1:14:3] if q[0] < self.t1]


# ================================================================ idée reçue : le frigo
class Frigo_(Plan):
    """La porte du frigo s'ouvre dans la nuit : lumière froide, brume, et l'oignon sur sa clayette ; la caméra s'approche de lui."""
    debut = "frigo:debut-0.16"
    transition = ("fondu", .46)
    etalon, voile_st = "eau", "0A1830"

    def preparer(self):
        v = self.v
        self.to, self.tp = v("frigo:passer") - .35, v("frigo:parce")
        self.carton("frigo:debut", self.tp - .06, ["On dit souvent :", "au *frigo* !"], etiquette="IDÉE REÇUE ?", taille=96, voile=.42, accent=LARME, c_voile="0A1830")
        self.carton("frigo:parce", self.t1 + .05, ["Le froid", "*freinerait* l'irritant"], etiquette="IDÉE REÇUE ?", taille=84, voile=.66, bande=True, accent=LARME, c_voile="0A1830")
        self.cu, self.fr, self.o = C.Cuisine("nuit", etagere_y=520), C.Frigo(), oignon_()
        self.fl = [C.flocon(60, k + 1) for k in range(3)]
        r = np.random.default_rng(3)
        self.ne = [(r.uniform(0, W), r.uniform(0, 1), r.uniform(.35, 1.0), r.uniform(0, TAU), int(r.integers(0, 3))) for _ in range(26)]
        self.po = Poussieres(130, 9, (.85, .95, 1), 2.4, 0, H, (4, 12))
        self.sol = fond([(0, "0A1024"), (1, "1A2440")])

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        a = 1.92 * ressort((t - self.to) / 1.5, .8, 3.6) if t > self.to else 0
        l = .25 + .95 * pas(.05, 1.0, a)
        p = doux((t - self.to - .30) / max(self.t1 - self.to - .4, 1))
        self.cu.poser(img, Camera(x=mix(40, -20, u), z=mix(.0, .20, p)), t, lum=.70 + .3 * p)
        cam = Cam3D((mix(.95, .30, p), mix(2.15, 2.05, p), mix(7.4, 3.6, p)), (mix(.05, .10, p), mix(1.78, 1.86, p), -.35), 1500, 540, mix(930, 905, p))
        g = np.stack(np.meshgrid(np.linspace(-7, 7, 12), np.linspace(-3, 6.5, 12)), -1)
        P = np.stack([g[..., 0], np.full(g.shape[:2], -.10), g[..., 1]], -1)
        lu = .16 + 1.15 * l * np.exp(-((g[..., 0] - .2) ** 2 + (g[..., 1] - .9) ** 2) / 3.4) * pas(.1, 1.0, a)
        nappe(img, None, cam, P, C.carreaux(900, 900, 150, "5A6A8A", "3A4668", "1A2038", 4), lu[..., None] * np.array([.85, .97, 1.1]))
        zb = profondeurs()

        def contenu(z):
            ombre_sol(img, cam, .06, 1.625, -.62, .52, .34, .55)
            self.o.rendre(img, cam, z, (.06, 1.63, -.62), .36, .5 + .1 * t, lum=(1.0, 1.0, 1.08))
        self.fr.rendre(img, cam, zb, a, l, contenu if a > .05 else None)
        x, y, d = cam.proj(np.array([[.05, 2.1, -.6]]))[0]
        halo(img, x, y, 640, "BFE8FF", .40 * pas(.1, 1.2, a))
        x0, yb, _ = cam.proj(np.array([[0, 0, .3]]))[0]
        C.vapeur(img, x, mix(yb, 1500, p), 760, 520, t, .55 * pas(.2, 1.2, a), 7, 4, "E8F8FF", 40, .22)
        brume(img, 1080, 2000, "CFEAF8", .34 * pas(.2, 1.4, a), t, .009, .06, 2)
        for X, ph, s, r, k in self.ne:                                               # flocons de papier qui sortent du froid
            q = (t * .16 * (.6 + s) + ph) % 1.0
            poser_libre(img, self.fl[k], X + 60 * math.sin(t * .8 + r), -60 + (H + 120) * q, s * .8, r + t * .5 * (1 if k else -1), .85 * pas(.3, 1.3, a) * min(q * 8, 1))
        eclat(img, .84, .36)
        self.po.poser(img, Camera(), t, .8)
        return img

    def moments(self):
        return [self.t0 + .3, self.to + .45, self.tp + .2, self.t1 - .1]

    def sons(self):
        return [(self.to, "frigo", dict(d=max(self.t1 - self.to, 1))), (self.to + .3, "souffle_doux", {})]


class Cornell(Plan):
    """L'étude : deux oignons sous deux lames qui tombent ensemble ; celui qui sort du frigo projette plus de gouttelettes. Illustration."""
    debut = "frigo:pourtant-0.12"
    transition = ("encre", .46, dict(sens="haut", c="BFE8FF"))
    etalon, voile_st = "coran", "10102C"

    def preparer(self):
        v = self.v
        self.tr, self.tp = v("frigo:refrigeres"), v("frigo:refrigeres") + .30
        self.carton("frigo:pourtant", self.t1 + .05, ["Réfrigéré : *plus*", "de gouttelettes"], etiquette="ÉTUDE DE CORNELL", ref="publiée en 2025 · illustration", taille=88, voile=.46, accent=LARME, c_voile="10102C")
        self.fd = fond([(0, "0C0C28"), (.42, "2A2A5A"), (.66, "3E3E70"), (1, "0A0A20")])
        self.o, self.lm = oignon_(), C.couteau(900)
        self.bA = Brouillard(130, 5, "F4FFD0", .62, (300, 1150), 2.4, 260, (1.6, 5), 12, .18, (1.2, 2.6))
        self.bB = Brouillard(460, 6, "F0FFE0", .72, (300, 1150), 2.4, 260, (1.6, 5), 40, .30, (1.2, 2.8))
        self.fl = [C.flocon(44, k + 1) for k in range(3)]
        r = np.random.default_rng(5)
        self.gi = [(r.uniform(-1, 1), r.uniform(.35, 1.9), int(r.integers(0, 3)), r.uniform(.25, .6), r.uniform(0, TAU)) for _ in range(18)]
        self.po = Poussieres(150, 5, (.95, .97, 1), 2.4, 0, H, (5, -10))

    def image(self, t):
        u, w = self.u(t), t - self.tp
        img = self.fd.copy()
        D.faisceau(img, 250, -80, 290, 1100, 60, 260, "FFE8C0", .34, t, 3)
        D.faisceau(img, 830, -80, 790, 1100, 60, 260, "BFE8FF", .46, t, 5)
        cam = Cam3D((mix(-.35, .35, u), mix(1.9, 1.7, u), mix(7.0, 6.2, u)), (0, 1.12, 0), 1500, 540, 890)
        zb = profondeurs()
        for i, x in enumerate((-1.16, 1.16)):
            self.soc(img, cam, zb, x, ("8A6A5A", "3A2430") if i == 0 else ("6A9AC0", "1E3A68"))
            k = ressort(max(w - .05, 0) / .7, 1.1, 4.4) if w > 0 else 0
            l = np.array([1.12, 1.06, 1.0]) if i == 0 else np.array([.86, 1.02, 1.22])
            ombre_sol(img, cam, x, .004, .05, .95, .7, .65)
            self.o.rendre(img, cam, zb, (x, 0, -.02 - .06 * k), .80, math.pi / 2, ecart=.004, moities=(-1,), lum=l)
            y = mix(3.3, .05, entree((w + .28) / .28, 2.2)) if w < 0 else .05 + 3.6 * pas(.20, .80, w)
            X, Y_, d = cam.proj(np.array([[x + .10, y, 0]]))[0]
            if y < 3.35:
                self.lm.poser(img, X, Y_, 1500 / d / 400 * .72, -.04)
            self.o.rendre(img, cam, zb, (x + (.30 if i else -.30) * k, 0, .02 + .16 * k), .80, math.pi / 2 + (.5 if i else -.5) * k, ecart=.004, incl=.42 * k, moities=(1,), lum=l)
            X, Y_, _ = cam.proj(np.array([[x, 1.7, .1]]))[0]
            if i:                                                                    # givre
                for a, b, f, s, r in self.gi:
                    q = cam.proj(np.array([[x + a * .72, b * .80, .55]]))[0]
                    poser_libre(img, self.fl[f], q[0], q[1] + 4 * math.sin(t + r), s * .75, r + .2 * t, .85)
                halo(img, X, Y_ + 100, 330, "9FE0FF", .32)
            if w > 0:
                halo(img, X, Y_, 300, "F8FFE0", .9 * math.exp(-w * 7))
                (self.bB if i else self.bA).poser(img, X, Y_, w, 1.0, .82)
        eclat(img, .82, .40)
        self.po.poser(img, Camera(), t, .9)
        self.xx = [cam.proj(np.array([[x, 0, 1]]))[0, 0] for x in (-1.16, 1.16)]
        return img

    def soc(self, img, cam, zb, x, c):
        P = C.tour([(.001, 0), (.6, 0), (1.05, 0), (1.10, -.03), (1.10, -.30), (1.14, -.30)], 56) + np.array([x, 0, 0])
        from film.plans_cuisine import _socle_tex
        g = np.maximum(C.eclairer(P, cam, 1, amb=.55, dif=.5, spec=.15), C.eclairer(P, cam, -1, amb=.55, dif=.5, spec=.15))
        nappe(img, zb, cam, P, _socle_tex(*c), g)

    def textes(self, img, t):
        if not hasattr(self, "xx"):
            self.image(t)
        etiquette(img, t, "à température ambiante", max(self.xx[0], 332), 1036, self.t0 + .35, None, "creme", 32)
        etiquette(img, t, "réfrigéré", 700, 1036, self.t0 + .60, None, "bleu", 36)

    def moments(self):
        return [self.t0 + .6, self.tp + .12, self.tp + .6, self.t1 - .15]

    def sons(self):
        return [(self.tp - .2, "couteau", {}), (self.tp, "coupe", {}), (self.tp + .02, "pschit", {}), (self.tp + .1, "brume", dict(d=max(self.t1 - self.tp, .6)))]


class ProchainMenthe(Plan):
    """Annonce : un bouquet de menthe dans un souffle glacé ; à côté, le thermomètre ne bouge pas."""
    debut = "outro:debut-0.16"
    transition = ("fondu", .50)
    etalon, voile_st = "eau", "06281E"

    def preparer(self):
        v = self.v
        self.ts = v("outro:sources")
        self.carton("outro:prochain", self.t1 + 1, ["Pourquoi la menthe", "semble *froide*"], etiquette="PROCHAIN ÉPISODE", taille=92, voile=.46, accent=LARME, c_voile="06281E")
        self.fd = fond([(0, "04181C"), (.36, "0E4A4A"), (.60, "4A9A84"), (.78, "1E5A52"), (1, "041414")])
        self.f = [C.feuille_menthe(L, a, b, g) for L, a, b, g in ((470, "8AE89A", "1E7A4E", 1), (430, "6AD08A", "166A48", 2), (380, "A8F0A8", "2A8A54", 3), (330, "5AC088", "125A44", 4))]
        self.pl = [Calque(floutex(C.feuille_menthe(420, "2E8A66", "0A3A30", 5).tex, 5), x, y, z, rot=r) for x, y, z, r in ((80, 560, 3.0, -.7), (1010, 700, 2.6, .9), (930, 1500, 1.6, 2.2), (120, 1560, 1.5, -2.0))]
        self.fl = [C.flocon(56, k + 1) for k in range(4)]
        r = np.random.default_rng(8)
        self.ne = [(r.uniform(0, W), r.uniform(0, 1), r.uniform(.35, 1.05), r.uniform(0, TAU), int(r.integers(0, 4))) for _ in range(34)]
        self.th = C.Thermometre(400, 0, 40, 10, 66)
        self.po = Poussieres(150, 5, (.85, 1, .95), 2.4, 0, H, (8, -8))
        self.affiche = ["thermomètre de 0 à 40 °C, niveau fixe à 20 °C (température ambiante, illustratif), sans chiffre affiché"]

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        cam = Camera(x=mix(-36, 36, u), y=mix(24, -14, u), z=mix(0, .18, u))
        halo(img, 480, 860, 640, "BFFFE8", .42)
        rayons_dieu(img, 480, 500, .25, (.7, 1, .9), .70, .9)
        for q in self.pl:
            q.poser(img, cam, rot=.05 * math.sin(t * .8 + q.x))
        X, Y_, k = cam.point(450, 1120, 1.2)
        d = Dessin(W // 2, H // 2)
        d.courbe([(X / 2, (Y_ + 260) / 2), ((X + 10) / 2, (Y_ - 60) / 2), ((X - 6) / 2, (Y_ - 330) / 2)]).trait(9)
        N.poser(img, decoupe(d.alpha(), "7AC88A", "2A6A4A", bord=("E8FFE0", .7, 3), relief=.3), [[2, 0, 0], [0, 2, 0]], 1)
        b = rebond(sat((w + .3) / .9), 1.6)
        o = [(0, -1.95, .80, 60), (0, 1.95, .80, 60), (3, -2.35, .75, 150), (3, 2.35, .75, 150), (1, -1.22, .86, -50), (1, 1.22, .86, -50), (2, -.62, .84, -190), (2, .62, .84, -190), (0, .02, .82, -300)]
        for i, (g, a, e, dy) in enumerate(o):
            s = .05 * math.sin(t * 1.5 + i * 1.1)
            self.f[g].poser(img, X, Y_ + dy * k, k * e * (.3 + .7 * b), a * (.4 + .6 * b) + s, teinte=tuple(np.float32((1, 1, 1)) * (.80 + .05 * i)))
        self.th.poser(img, *cam.point(884, 1195, 1.1)[:2], 20 + .15 * math.sin(t * 3), t, 1.0)
        C.vapeur(img, 430, 900, 700, 520, t, .55, 6, 4, "E0FFFA", 34, .22)
        for x, ph, s, r, g in self.ne:
            q = (t * .15 * (.6 + s) + ph) % 1.0
            poser_libre(img, self.fl[g], (x + 60 * math.sin(t * .7 + r) + 40 * w) % (W + 120) - 60, H + 60 - (H + 120) * q, s * .85, r + t * .5 * (1 if g % 2 else -1), .85 * min(q * 8, 1) * min((1 - q) * 6, 1))
        eclat(img, .84, .38)
        self.po.poser(img, cam, t, .9)
        return img

    def textes(self, img, t):
        a = pas(self.ts - .1, self.ts + .3, t)
        if a > .01:
            Y.assombrir(img, 60, 1130, 460, 1190, .40 * a, self.voile_st)
            Y.ecrire(img, "Sources en description", 120, 1172, "fin", 36, (.95, .95, .92), a, 1.0, .9)

    def sons(self):
        return [(self.t0, "vent", dict(d=self.t1 - self.t0)), (self.t0 + .2, "carillon", {}), (self.ts, "accord_doux", {})]


PLANS = [Entier, YeuxBien, Coupe, Piquent, Suspect, Plongee, Cellules, Lame, Choc, Fil, Pression, Jet, Transforme, Japon, Irritant, Montee, Cornee, Deluge, Aiguise, Emousse, Lunettes, Frigo_, Cornell, ProchainMenthe]

# (début, fin, accords, genre, niveau)
MUSIQUE = [("0", "hook:cest-0.06", ["Em", "C", "Am", "B7"], "tension", 1.0), ("hook:cest-0.06", "indice1:debut", ["Em", "B7"], "ample", .9), ("indice1:debut", "indice2:debut", ["Em", "G", "Am", "B7"], "corde", 1.0),
           ("indice2:debut", "revelation:debut", ["C", "G", "D", "B7"], "elan", 1.0), ("revelation:debut", "oeil:debut", ["Em", "C", "G", "D", "Am", "B7"], "ample", 1.0), ("oeil:debut", "astuce:debut", ["Am", "Em", "C", "B7"], "tension", 1.0),
           ("astuce:debut", "frigo:debut", ["G", "D", "Em", "C"], "elan", 1.0), ("frigo:debut", "outro:debut", ["Am", "Em", "C", "B7"], "corde", 1.0), ("outro:debut", "fin", ["C", "Em"], "calme", 1.0)]
