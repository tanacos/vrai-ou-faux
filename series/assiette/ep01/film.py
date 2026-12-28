# -*- coding: utf-8 -*-
"""Épisode 1 « Pourquoi la viande bouillie reste grise ? » en documentaire animé de papier découpé : 22 plans, tous calés sur la narration.

Bleu = l'eau à 100 °C, or et braise = la poêle et la réaction. Couleurs fidèles : viande crue rouge, bouillie grise, saisie brune.
Molécules : schémas simplifiés (c'est écrit à l'écran)."""
from film.plans_cuisine import *  # noqa: F401,F403

CHAPITRES = [("LE MYSTÈRE", "hook"), ("L'ENQUÊTE", "indice1"), ("LA RÉACTION", "maillard"), ("L'ASTUCE", "astuce")]
FIN_SOUS_TITRES = "outro:debut-0.1"
FEU, EAU, BLEU = "2A0C08", "06283A", "9FEAF2"


# ================================================================ LE MYSTÈRE
class Plongeon(Plan):
    """Une entrecôte crue tombe dans une casserole de cuivre où l'eau bout, sur un feu vif."""
    debut = 0.0
    etalon, voile_st = "braise", FEU

    def preparer(self):
        self.tb = self.v("hook:bouillante") + .14
        self.carton(-.9, self.t1 + .05, ["Pourquoi la viande", "bouillie reste *grise* ?"], etiquette="LE MYSTÈRE", taille=86, voile=.50, c_voile=FEU)
        self.cu, self.ca, self.vi = C.Cuisine("chaud", etagere_y=800), C.Casserole(), C.Viande(("cru",))
        self.fl, self.fo = C.Flammes(1300, 640, 8), C.fourneau(1700)
        self.ec = C.Eclats(80, 3, "DFF6FA", (.35, .8), (500, 1500), 2600, (3, 8))
        self.po = Poussieres(90, 3, (1, .85, .6), 2.4, 0, H, (5, -14))

    def image(self, t):
        u, w = self.u(t), t - self.tb
        img = np.zeros((H, W, 3), np.float32)
        p = doux((t - self.tb + .30) / max(self.t1 - self.tb + .55, .3))
        c2 = Camera(x=-24 + 50 * u, y=16 - 26 * u, z=.10 * u + .25 * p)
        self.cu.poser(img, c2, t)
        cam = Cam3D((mix(-.30, .05, p), mix(2.55, 3.35, p), mix(5.0, 3.5, p)), (0, mix(1.02, .86, p), 0), 1500, 540, mix(1150, 1120, p))
        self.fl.poser(img, 540, 1800, t)
        zb = profondeurs()
        self.ca.rendre(img, cam, zb, feu=.75)
        self.ca.eau(img, cam, zb, t, .88, 1.0 + .6 * pas(0, .1, w) * (1 - pas(.2, .8, w)))
        x, y, _ = cam.proj(np.array([[0, .90, .05]]))[0]
        q = sat((t - .30) / (self.tb - .30))
        if w < .10:
            yy = mix(2.02 + .04 * math.sin(t * 2.6), .55, q ** 2.7)
            self.vi.rendre(img, cam, zb, (.02, yy, .05), .66, C.rotation(ax=1.02 - .75 * q, ay=.16 * math.sin(1.4 * t), az=-.35 + .42 * t))
        self.ca.arete(img, cam)
        if w > 0:
            C.couronne(img, x, y + 6, w, 440, 560)
            self.ec.poser(img, x, y, 210, t, pas(0, .05, w) * (1 - pas(.25, .75, w)), 60)
            halo(img, x, y, 420, "CFF6FF", .7 * math.exp(-w * 5))
        C.vapeur(img, 540, y - 30, 620, 640, t, .85, 6, 3)
        self.fo.poser(img, Camera(x=c2.x, y=c2.y))
        eclat(img, .78, .42)
        self.po.poser(img, c2, t, .8)
        return img

    def moments(self):
        return [0.0, self.tb - .35, self.tb + .14]

    def sons(self):
        return [(0, "ouverture", {}), (0, "bouillon", dict(d=self.t1 + .3)), (0, "feu", dict(d=self.t1 + .3)), (self.tb, "plouf", {})]


class Gris(Plan):
    """Dans l'eau qui bout, la viande passe du rouge au gris, puis remonte."""
    debut = "hook:bouillante+0.52"
    transition = ("traversee", .50, dict(cx=540, cy=1080, fort=1.3))
    etalon, voile_st = "eau", EAU

    def preparer(self):
        self.tr, self.tg = self.v("hook:ressort"), self.v("hook:gris")
        self.carton("hook:il-0.05", self.t1 + .05, ["Dans l'eau,", "toute *grise*"], etiquette="LE MYSTÈRE", taille=100, voile=.42, accent=BLEU, c_voile=EAU)
        self.e, self.vi = C.DansLEau(250, 1), C.Viande(("cru", "bouilli"))
        self.ec = C.Bulles(46, 9, (330, 750), (420, 1300), (1.0, 1.3), (12, 34), 900)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        cam = Camera(x=-18 + 40 * u, y=30 - 60 * u, z=.06 + .10 * u)
        img = self.e.fond(None, cam, t)
        a = pas(self.t0 + .30, self.tg + .15, t)
        y = mix(1.55, -.06, sortie((w + .35) / 1.0, 2.6)) + .30 * pas(self.tr, self.tg, t) + 1.3 * pas(self.tg + .10, self.t1 + .95, t) ** 1.7
        c3 = Cam3D((.10, .85, 3.35), (0, 0, 0), 1500, 545, 905)
        X, Y_, _ = c3.proj(np.array([[0, y, 0]]))[0]
        halo(img, X, Y_, 420, mix(col("FF8A70"), col("E8F6F6"), a), .30)
        self.vi.rendre(img, c3, profondeurs(), (0, y, 0), .86, C.rotation(ax=.92 + .10 * math.sin(t * 1.7), ay=.20 * math.sin(t * 1.3), az=.45 - .34 * w), (("cru", 1.0), ("bouilli", a)), lum=(.86, .98, 1.04))
        self.ec.poser(img, Camera(y=-60), t, 1 - pas(.5, 1.3, w))
        self.e.devant(img, cam, t)
        eclat(img, .82, .34)
        return img

    def moments(self):
        return [self.t0 + .35, self.tg + .15]

    def sons(self):
        return [(self.t0 - .1, "sous_eau", dict(d=self.t1 - self.t0 + .4)), (self.tg, "vide", {})]


class Saisie(Plan):
    """Le même steak, cru, tombe dans une poêle brûlante : il grésille et sa surface devient brune et dorée."""
    debut = "hook:pose-0.10"
    transition = ("lumiere", .50, dict(cx=540, cy=1000, c="FFB060"))
    etalon, voile_st = "braise", FEU

    def preparer(self):
        v = self.v
        self.tp, self.td, self.tb = v("hook:poele") + .05, v("hook:devient") - .05, v("hook:dore") + .35
        self.carton("hook:poele-0.10", self.t1 + .05, ["À la poêle,", "brune et *dorée*"], etiquette="LE MYSTÈRE", taille=96, voile=.46, c_voile=FEU)
        self.cu, self.po_, self.vi = C.Cuisine("chaud", etagere_y=700), C.Poele(), C.Viande(("cru", "saisi"))
        self.fl, self.fo, self.ec = C.Flammes(1350, 640, 8, graine=5), C.fourneau(1710), C.Eclats(110, 4)
        self.po = Meteo_("braises")

    def image(self, t):
        u, w = self.u(t), t - self.tp
        img = np.zeros((H, W, 3), np.float32)
        a = doux(u) * .6 + u * .4
        c2 = Camera(x=mix(70, -60, a), y=mix(-10, 24, a), z=.12 * a)
        self.cu.poser(img, c2, t)
        cam = Cam3D((mix(1.05, -.35, a), mix(2.35, 1.75, a), mix(4.0, 3.25, a)), (.10, .12, 0), 1500, 530, 960)
        self.fl.poser(img, 540, 1790, t, 1.0)
        zb = profondeurs()
        self.po_.rendre(img, cam, zb, ang=-.42, feu=.85, chaleur=.32 + .10 * math.sin(t * 5))
        b = pas(self.td, self.tb, t)
        q = sat((t - self.t0 + .25) / (self.tp - self.t0 + .25))
        y = mix(2.1, C.Poele.FOND, q ** 2.2) if w < 0 else C.Poele.FOND + .05 * math.exp(-w * 7) * abs(math.sin(w * 16))
        self.vi.rendre(img, cam, zb, (0, y, 0), .63, C.rotation(ax=.55 * (1 - q) if w < 0 else 0, az=.35 + .5 * (1 - q)), (("cru", 1.0), ("saisi", b)))
        self.po_.arete(img, cam)
        x, Y_, _ = cam.proj(np.array([[0, .06, 0]]))[0]
        g = pas(0, .08, w)
        if g > 0:
            halo(img, x, Y_, 420, "FFC070", .55 * math.exp(-w * 4) + .14 * g)
            self.ec.poser(img, x, Y_ + 8, 215, t, g * (.55 + .45 * math.exp(-w * 2)), 66)
            C.vapeur(img, x, Y_ - 40, 520, 560, t, .75 * g, 5, 8, "FFE8D0")
            for k in range(4):
                C.bouffee(img, x + (-190, -70, 90, 200)[k], Y_ + 20, w - .04 * k, 1.0, k, 1.1, "FFF4E4", "F0D8C0", .34)
        self.fo.poser(img, c2)
        eclat(img, .76, .44)
        self.po.poser(img, t, .5)
        return img

    def moments(self):
        return [self.tp - .10, self.tp + .25, self.tb]

    def sons(self):
        return [(self.t0, "feu", dict(d=self.t1 - self.t0)), (self.tp, "gresille", dict(d=self.t1 - self.tp + .3)), (self.tp, "impact_doux", {})]


def Meteo_(genre, n=None, graine=1):
    return B.Meteo(genre, n, graine)


class Odeur(Plan):
    """Gros plan sur la croûte dorée : des rubans d'arômes s'en échappent et montent."""
    debut = "hook:avec-0.06"
    transition = ("fondu", .34)
    etalon, voile_st = "braise", FEU

    def preparer(self):
        self.to = self.v("hook:odeur")
        self.carton("hook:avec", self.t1 + .05, ["Et cette odeur", "qui *donne faim*"], etiquette="LE MYSTÈRE", taille=96, voile=.46, c_voile=FEU)
        self.fd = fond([(0, "2A0E10"), (.34, "6A2414"), (.58, "C85A20"), (.78, "7A2C12"), (1, "1E0A08")])
        self.vi, self.po = C.Viande(("saisi",), R=420), Meteo_("braises", 260, 4)
        r = np.random.default_rng(6)
        self.R = [(r.uniform(-300, 300), r.uniform(0, TAU), r.uniform(.8, 1.25), k) for k in range(8)]
        self.co = (("FFE0A0", "F0A840"), ("FFC46A", "D8702A"), ("FFA85A", "B84A1E"), ("FFF0C8", "F2C060"))

    def rubans(self, img, t, devant):
        for x0, p, s, k in self.R:
            if (k % 2 == 0) != devant:
                continue
            g = sortie((t - self.t0 + .45 - .07 * k) / 1.6, 2.0)
            if g <= .02:
                continue
            q = np.linspace(0, 1, 56) * g
            y = 1130 - 760 * s * q
            x = 540 + x0 * (1 - .25 * q) + (50 + 120 * q) * np.sin(q * 5.6 * s + p + t * .9) + 60 * np.sin(q * 2.2 - p + t * .5)
            C.ruban(img, np.column_stack([x, y]), 46 if devant else 30, *self.co[k % 4], op=.95 if devant else .75, t=t + k)

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        halo(img, 540, 1080, 760, "FFB050", .60)
        cam = Cam3D((mix(-.35, .25, u), mix(1.45, 1.75, u), mix(2.15, 2.65, u)), (0, .20, 0), 1500, 545, 1190)
        self.rubans(img, t, False)
        self.vi.rendre(img, cam, profondeurs(), (0, 0, 0), .82, C.rotation(az=.3 + .10 * (t - self.t0)), (("saisi", 1.0),))
        x, y, _ = cam.proj(np.array([[0, .25, 0]]))[0]
        halo(img, x, y, 360, "FFC878", .26 + .05 * math.sin(t * 6))
        self.rubans(img, t, True)
        C.vapeur(img, 540, 1050, 640, 760, t, .5, 5, 2, "FFE0C0")
        eclat(img, .74, .46)
        self.po.poser(img, t, .8)
        return img

    def sons(self):
        return [(self.t0, "gresille", dict(d=self.t1 - self.t0 + .2)), (self.to - .1, "souffle_doux", {})]


class Duel(Plan):
    """Écran partagé, bleu et braise : le steak gris et le steak brun glissent l'un vers l'autre et ne font plus qu'un, moitié gris, moitié brun."""
    debut = "hook:cest-0.06"
    transition = ("fondu", .36)
    etalon, voile_st = "neutre", "120A12"

    def preparer(self):
        v = self.v
        self.tm, self.ta = v("hook:meme#2"), v("hook:alors")
        self.carton("hook:cest", v("hook:alors") - .10, ["La même", "*viande*"], etiquette="LE MYSTÈRE", taille=108, voile=.40, c_voile="120A12")
        self.carton("hook:alors", self.t1 + .05, ["Qu'est-ce", "qui *change* ?"], etiquette="LA QUESTION", taille=108, voile=.40, c_voile="120A12")
        self.A, self.B = C.Cuisine("froid", 1010, 330), C.Cuisine("chaud", 1010, 330)
        self.g, self.s = C.steak("bouilli", 400), C.steak("saisi", 400)
        self.bu, self.br = C.Bulles(40, 3, (-40, 520), (200, H + 60)), Meteo_("braises", 240, 7)

    def image(self, t):
        w = t - self.t0
        cam = Camera(x=30 * math.sin(t * .4), z=.05 * self.u(t))
        A, B_ = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32)
        self.A.poser(A, cam, t)
        self.B.poser(B_, cam, t)
        self.bu.poser(A, cam, t)
        self.br.poser(B_, t, 1.0)
        halo(A, 300, 900, 520, "9FE8F4", .42)
        halo(B_, 780, 900, 520, "FF9A40", .50)
        d = mix(330, 0, C.doux((t - self.tm + .15) / .75))                          # écart des deux steaks à l'axe
        y, r = 945 + 12 * math.sin(t * 1.4), -.10 + .05 * math.sin(t * .9)
        e = .92 + .05 * rebond(sat((t - self.tm - .35) / .5), 2.2)
        poser_libre(A, self.g, 540 - d, y, e, r)
        poser_libre(B_, self.s, 540 + d, y, e, r)
        img = A
        img[:, 540:] = B_[:, 540:]
        l = pas(self.tm + .35, self.tm + .60, t)
        f = math.exp(-max(t - self.tm - .50, 0) * 5) * l
        D.faisceau(img, 540, -60, 540, H + 60, 12, 12, "FFF2D8", .85 + .10 * math.sin(t * 6), t, 2)
        halo(img, 540, y, 260 + 260 * f, "FFF4DC", .30 * l + 1.1 * f)
        q = pas(self.ta - .05, self.ta + .35, t)
        for k in range(3):                                                           # ondes de la question
            z = ((t - self.ta) * .55 + k / 3) % 1.0
            if q > 0:
                h = Dessin(W // 4, H // 4)
                h.rond(135, y / 4, 60 + 150 * z).trait(1.6)
                N.ajouter(img, h.alpha()[..., None] * col("FFE8C0"), .55 * q * (1 - z) * min(z * 6, 1), True)
        eclat(img, .78, .40)
        return img

    def moments(self):
        return [self.t0 + .35, self.tm + .75, self.ta + .6]

    def sons(self):
        return [(self.t0, "sous_eau", dict(d=self.t1 - self.t0)), (self.t0, "gresille", dict(d=self.t1 - self.t0, g=.6)), (self.tm + .42, "impact_doux", {}), (self.ta, "fracture", {})]


# ================================================================ L'ENQUÊTE
class Surface(Plan):
    """Survol de la surface de la viande, vue de très près comme un paysage : collines rouges, rivières de gras, gouttes de jus."""
    debut = "indice1:debut-0.14"
    transition = ("traversee", .56, dict(cx=540, cy=905, fort=1.4))
    etalon, voile_st = "braise", "2A0A0E"

    def preparer(self):
        self.carton("indice1:debut", self.t1 + .05, ["Tout se joue", "à la *surface*"], etiquette="PREMIER INDICE", taille=100, voile=.34, c_voile="3A0C10")
        self.fd = fond([(0, "5A1A1E"), (.22, "B84A34"), (.40, "FFB070"), (.50, "FFE6B8"), (1, "7A1C20")])
        self.tx = C.chair("cru", 1500, 2400)
        x, z = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 46))
        self.z = 2.3 - 9.5 * z ** 1.4
        self.x = x * (1.5 + .75 * (2.6 - self.z))
        self.po = Poussieres(150, 5, (1, .85, .65), 2.6, 300, H, (-10, -14))

    def image(self, t):
        w = t - self.t0 + .3
        img = self.fd.copy()
        cam = Cam3D((mix(-.3, .3, self.u(t)), .78 + .06 * math.sin(t), 2.3), (0, .05, -1.6), 1250, 540, 905, .03 * math.sin(t * .7))
        a = w * .62
        Z = self.z - a
        Y_ = .16 * np.sin(self.x * 1.5 + 1.0) * np.cos(Z * 1.1) + .10 * np.sin(self.x * 3.1 + Z * 2.3)
        P = np.stack([self.x, Y_, self.z], -1)
        uv = np.stack([(self.x / 9.0 + .5) % 1.0001, np.clip(.98 - (Z + 9.5) / 13.5, .001, .999)], -1)
        n = normales_(P)
        l = np.clip(.42 + .80 * (n @ (np.array([.25, .55, -.80]) / 1.0)), .25, 1.7)
        br = np.exp(-np.maximum(1.2 - self.z, 0) / 5.5)
        nappe(img, None, cam, P, self.tx, (l * br)[..., None] * np.array([1.05, .98, .95]) + ((1 - br) * .55)[..., None] * np.array([1.0, .55, .38]), uv=np.clip(uv, 0, 1))
        yh = cam.proj(np.array([[0, 0, -7.2]]))[0, 1]
        halo(img, 640, yh - 20, 620, "FFD090", .85)
        halo(img, 640, yh - 10, 190, "FFF6DC", 1.0)
        rayons_dieu(img, 640, yh - 20, .40, (1, .80, .55), .86, .9)
        brume(img, yh - 90, yh + 170, "FFC890", .42, t, .009, .10, 2)
        eclat(img, .80, .42)
        self.po.poser(img, Camera(z=.10 * w), t, .9)
        return img

    def sons(self):
        return [(self.t0 - .1, "souffle", {}), (self.t0, "vent", dict(d=self.t1 - self.t0 + .3))]


class Plafond(Plan):
    """Un grand thermomètre plongé dans l'eau qui bout : le liquide rouge monte puis bute à 100 °C et n'en bouge plus."""
    debut = "indice1:dans-0.08"
    transition = ("encre", .46, dict(sens="bas", c="9FE8F4"))
    etalon, voile_st = "eau", EAU

    def preparer(self):
        v = self.v
        self.ta, self.tp, self.t100 = v("indice1:thermometre"), v("indice1:plafonne") + .15, v("indice1:100")
        self.carton("indice1:thermometre-0.10", self.t1 + .05, ["L'eau plafonne", "à *100 °C*"], etiquette="PREMIER INDICE", ref="au niveau de la mer", taille=84, voile=.44, accent=BLEU, c_voile=EAU)
        self.e = C.DansLEau(240, 4, .9, 150, parois=False)
        self.th = C.Thermometre(900)
        self.affiche = ["graduations 0, 100 et 200 °C ; le niveau part de 20 °C (illustratif) et s'arrête à 100 °C"]

    def valeur(self, t):
        a = pas(self.ta - .20, self.tp, t)
        v = mix(20, 100, a)
        w = t - self.tp
        return v if w < 0 else 100 - 3.2 * math.exp(-w * 4) * abs(math.sin(w * 15)) - .35 * (1 + math.sin(t * 22)) * .5

    def image(self, t):
        u, w = self.u(t), t - self.tp
        cam = Camera(x=mix(-40, 20, u), y=mix(40, -14, u), z=mix(0, .12, u))
        img = self.e.fond(None, cam, t)
        v = self.valeur(t)
        self.X, Y0, k = cam.point(838, 1560, 1.0)
        self.f = self.th.poser(img, self.X, Y0, v, t, k)
        yl = self.f(100)
        g = pas(0, .12, w)
        if g > 0:                                                                     # le plafond : une ligne de lumière que rien ne franchit
            c = 1 + 1.6 * math.exp(-w * 5)
            d = Dessin(W // 2, H // 2)
            L = 830 * sortie(w / .5)
            d.ligne([((self.X - 60 - L * q) / 2, (yl + 2.5 * math.sin(q * 26 + t * 7)) / 2) for q in np.linspace(0, 1, 50)]).trait(2.6)
            d.ligne([((self.X + 60 + 300 * q) / 2, (yl + 2.5 * math.sin(q * 9 + t * 7)) / 2) for q in np.linspace(0, 1, 12)]).trait(2.6)
            m = d.alpha()
            N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 7)[..., None] * col("FFB060"), 1.6 * g * c, True)
            N.ajouter(img, m[..., None] * col("FFF4DC"), 1.0 * g, True)
            halo(img, self.X, yl, 200 + 260 * math.exp(-w * 5), "FFC080", .5 * g * c)
        self.e.devant(img, cam, t)
        eclat(img, .82, .36)
        return img

    def textes(self, img, t):
        if not hasattr(self, "f"):
            self.image(t)
        for q in (0, 100, 200):
            on = pas(self.tp - .1, self.tp + .2, t) if q == 100 else 0
            if t < self.t0 + .30 or self.f(q) > 1236:
                continue
            Y.ecrire(img, f"{q} °C", min(self.X - 92, 782), self.f(q) + 15 - (30 * on if q == 100 else 0), "corps", int(38 + 14 * on), mix(col("E8F6F8"), col("FFE3A3"), on), 1, 0, .9, align=1)

    def moments(self):
        return [self.ta, self.tp + .10, self.t1 - .4]

    def sons(self):
        return [(self.t0, "bouillon", dict(d=self.t1 - self.t0 + .3)), (self.ta - .2, "montee", dict(d=max(self.tp - self.ta + .2, .4))), (self.tp, "butee", {})]


class Bain(Plan):
    """La viande dans l'eau : l'eau à 100 °C l'enveloppe de toutes parts, sa surface ne peut pas être plus chaude que ce bain."""
    debut = "indice1:et-0.06"
    transition = ("fondu", .40)
    etalon, voile_st = "eau", EAU

    def preparer(self):
        self.tq = self.v("indice1:chaude")
        self.carton("indice1:et+0.05", self.t1 + .05, ["La viande ne peut", "pas aller *plus haut*"], etiquette="PREMIER INDICE", taille=84, voile=.44, accent=BLEU, c_voile=EAU)
        self.e, self.g = C.DansLEau(240, 7, .8, 120), C.steak("bouilli", 330)
        P = np.array(C._BIFTECK)
        self.P = P

    def image(self, t):
        u, w = self.u(t), t - self.t0
        cam = Camera(x=mix(24, -24, u), y=mix(-20, 16, u), z=mix(.12, .0, u))
        img = self.e.fond(None, cam, t)
        x, y, k = cam.point(545, 900 + 10 * math.sin(t * 1.3), 1.0)
        halo(img, x, y, 560, "CFF6F8", .34)
        d = Dessin(W // 2, H // 2)
        r = -.10 + .04 * math.sin(t * .8)
        c, s = math.cos(r), math.sin(r)
        for j in range(5):                                                            # la chaleur de l'eau se resserre jusqu'à la surface, et s'y arrête
            q = 1 - ((w * .42 + j / 5) % 1.0)
            R = 330 * k * (1.06 + .95 * q)
            Q = [((x + (a * c - b * s) * R) / 2, (y + (a * s + b * c) * R) / 2) for a, b in self.P * (1, 1.0 + .10 * q)]
            d.c.set_source_rgba(1, 1, 1, min((1 - q) * 1.3, 1) * min(q * 9, 1) * .9)
            d.courbe(Q, True).trait(1.6 + 2.6 * (1 - q))
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 5)[..., None] * col("BFF8FA"), .8, True)
        N.ajouter(img, m[..., None] * col("F4FFFF"), .75, True)
        poser_libre(img, self.g, x, y, k * (1 + .008 * math.sin(t * 5)), r, teinte=(.92, 1.0, 1.03))
        self.e.devant(img, cam, t)
        eclat(img, .84, .34)
        self.pos = (x, y, k)
        return img

    def textes(self, img, t):
        a = pas(self.tq - .15, self.tq + .15, t)
        Y.ecrire(img, "100 °C maximum", 545, 945, "corps", 48, (1, 1, .98), a, 0, .95, align=0)

    def sons(self):
        return [(self.t0, "sous_eau", dict(d=self.t1 - self.t0 + .3)), (self.tq, "vide", {})]


class Jus(Plan):
    """Au ras de la poêle rougeoyante : des gouttes de jus tombent du steak et explosent en vapeur dès qu'elles touchent le métal."""
    debut = "indice2:debut-0.14"
    transition = ("glisse", .44, dict(sens=1))
    etalon, voile_st = "braise", FEU

    def preparer(self):
        v = self.v
        self.carton("indice2:debut", v("indice2:le") - .08, ["Dans la poêle,", "une autre *histoire*"], etiquette="DEUXIÈME INDICE", taille=88, voile=.40, c_voile=FEU)
        self.carton("indice2:le", self.t1 + .05, ["Le jus touche le métal", "et *s'évapore*"], etiquette="DEUXIÈME INDICE", taille=84, voile=.40, c_voile=FEU)
        self.fd = fond([(0, "1E0A10"), (.30, "4A1612"), (.52, "B04418"), (.62, "FF8A30"), (1, "5A1808")])
        self.mt = C.metal("4A3A3A", "2A1E20", 900, 900, 21, 40)
        self.vi, self.po, self.ec = C.Viande(("cru",), R=430), Meteo_("braises", 260, 9), C.Eclats(60, 8, "FFE8C0", (.18, .5), (200, 700), 1900, (1.4, 4))
        a, b, c = v("indice2:jus"), v("indice2:touche"), v("indice2:metal")
        self.G = [(self.t0 + .75, -.95, .9), (a + .02, .10, 1.25), (b + .10, -.55, 1.0), (c + .02, .62, 1.15), (c + .50, -.12, .9), (v("indice2:sevapore") + .02, .25, 1.4), (v("indice2:sevapore") + .30, -.80, 1.1),
                  (v("indice2:presque") + .15, .85, 1.0), (v("indice2:aussitot") + .10, -.30, 1.2)]
        x, z = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(0, 1, 24))
        self.Z = 2.6 - 7.5 * z ** 1.3
        self.X = x * (1.3 + .8 * (2.8 - self.Z))

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        cam = Cam3D((mix(-.45, .35, u), .66, 3.25), (mix(-.10, .08, u), .52, 0), 1500, 540, 1105)
        yh = cam.proj(np.array([[0, 0, -30.0]]))[0, 1]
        halo(img, 540, yh, 760, "FF9A40", .75)
        P = np.stack([self.X, np.zeros_like(self.X), self.Z], -1)
        r = np.hypot(self.X * .8, self.Z)
        l = .50 + .10 * math.sin(t * 5)
        L = np.full(P.shape, .95) + (np.exp(-(r / 1.7) ** 2) * (2.6 + l))[..., None] * np.array([1.9, .62, .16])
        nappe(img, None, cam, P, self.mt, L, uv=np.clip(np.stack([self.X / 8 + .5, (self.Z + 5) / 8], -1), 0, 1))
        zb = profondeurs()
        self.vi.rendre(img, cam, zb, (0, 1.02 + .02 * math.sin(t * 1.6), -.15), 1.02, C.rotation(ax=-.18, ay=.03 * math.sin(t), az=.2), (("cru", 1.0),), lum=(1.05, .95, .9))
        for k, (tk, x, e) in enumerate(self.G):
            w = t - tk
            y = 0 if w >= 0 else 1.0 - 1.0 * sat((w + .42) / .42) ** 2
            q = cam.proj(np.array([[x, y, .25]]))[0]
            if -.42 < w < 0:
                L_ = 20 * e * (1 + .6 * sat((w + .42) / .42))
                d = Dessin(120, 170)
                d.c.move_to(60, 85 - L_ * 1.7)
                d.c.curve_to(60 + L_ * .35, 85 - L_ * .7, 60 + L_, 85, 60, 85 + L_)
                d.c.curve_to(60 - L_, 85, 60 - L_ * .35, 85 - L_ * .7, 60, 85 - L_ * 1.7)
                d.plein()
                poser_libre(img, decoupe(d.alpha() * .95, "FF7A5A", "A81E1E", bord=("FFFFFF", .9, 3), relief=.4, ombre=None, lum=[(52, 82, 14, "FFE0D0", .7)]), q[0], q[1])
            elif 0 <= w < 1.15:
                halo(img, q[0], q[1], 260 * e, "FFD090", 1.0 * math.exp(-w * 7))
                self.ec.poser(img, q[0], q[1], 40, t + k, math.exp(-w * 5) * pas(0, .02, w))
                C.bouffee(img, q[0], q[1] + 10, w, .78 * e, k, 1.15, "FFF2E0", "F0B888", .90)
        C.vapeur(img, 540, yh + 180, 900, 620, t, .55, 7, 5, "FFD8B0")
        eclat(img, .74, .48)
        self.po.poser(img, t, .8)
        return img

    def moments(self):
        return [self.t0 + .9, self.G[1][0] - .10, self.G[3][0] + .25, self.G[5][0] + .35]

    def sons(self):
        return [(self.t0, "feu", dict(d=self.t1 - self.t0 + .2))] + [(tk, "pschit", dict(g=.8 + .2 * (k % 2))) for k, (tk, _, _) in enumerate(self.G) if tk < self.t1]


class Grimpe(Plan):
    """On monte le long du thermomètre : la vapeur se dissipe, la surface sèche et brunit à peine, le niveau dépasse largement 100 °C."""
    debut = "indice2:la#2-0.06"
    transition = ("fondu", .42)
    etalon, voile_st = "braise", FEU

    def preparer(self):
        v = self.v
        self.ts, self.tg, self.ta = v("indice2:seche"), v("indice2:grimpe"), v("indice2:audela")
        self.carton("indice2:seche-0.15", self.tg - .10, ["La surface", "*sèche*"], etiquette="DEUXIÈME INDICE", taille=104, voile=.38, c_voile=FEU)
        self.carton(self.tg - .02, self.t1 + .05, ["Et ça grimpe,", "*bien plus haut*"], etiquette="DEUXIÈME INDICE", taille=84, voile=.38, c_voile=FEU)
        self.th = C.Thermometre(900)
        self.vi = C.Viande(("cru", "saisi"), R=330)
        self.et = [(0, [(0, "3E7A8A"), (.4, "7AB0B8"), (.75, "D8E0D8"), (1, "A8C0C0")]), (.35, [(0, "B06A48"), (.4, "E8A878"), (.75, "F6DCC0"), (1, "C89A80")]), (1, [(0, "3A0E0A"), (.4, "B03A14"), (.75, "FF9A3A"), (1, "6A1E0C")])]
        self.nu = [Calque(floutex(C._nuee(k + 1, "FFFFFF", "D0DCE0"), 5), x, y, z, ech=e, op=.85) for k, (x, y, z, e) in enumerate(((150, 1250, 1.6, 2.4), (930, 1420, 1.3, 2.8), (480, 1560, 1.2, 3.0), (760, 1120, 2.4, 2.0), (90, 900, 2.6, 1.8)))]
        self.po = Meteo_("braises", 300, 3)
        self.affiche = ["graduations de 0 à 200 °C ; repère 100 °C ; niveau final vers 175 °C, sans chiffre affiché (illustratif)"]
        r = np.random.default_rng(3)
        self.go = [(r.uniform(-.75, .75), r.uniform(-.45, .45), r.uniform(6, 15), r.uniform(0, .7)) for _ in range(26)]

    def valeur(self, t):
        return mix(96, 176, doux((t - self.tg + .35) / max(self.t1 - .25 - self.tg + .35, .4))) + .6 * math.sin(t * 9)

    def image(self, t):
        u = self.u(t)
        v = self.valeur(t)
        a = sat((v - 96) / 80)
        img = fond(cles(self.et, a))
        s = pas(self.ts - .25, self.ts + .55, t)
        halo(img, 380, 900, 640, mix(col("E8F4F4"), col("FF9A40"), a), .50)
        dy = -(v - 100) * 4.05 * 1.05                                                # la caméra suit le niveau
        for c in self.nu:
            c.poser(img, Camera(), dx=26 * math.sin(t * .6 + c.x), dy=-dy * .9 / c.z ** .3 - 160 * s, op=(1 - .75 * s) * (1 - .8 * a))
        self.X = 830
        self.f = self.th.poser(img, self.X, 1500 - dy - 20, v, t, 1.05)
        yl = self.f(100)
        d = Dessin(W // 2, H // 2)
        d.ligne([((self.X - 60 - 900 * q) / 2, (yl + 3 * math.sin(q * 26 + t * 7)) / 2) for q in np.linspace(0, 1, 50)]).trait(2.2)
        m = d.alpha()
        N.ajouter(img, cv2.GaussianBlur(m, (0, 0), 6)[..., None] * col("9FE8F4"), 1.0, True)
        N.ajouter(img, m[..., None] * col("F0FFFF"), .8, True)
        cam = Cam3D((mix(-.3, .2, u), 1.25, 3.7), (0, .10, 0), 1500, 350, 945)
        M = C.rotation(ax=.50, ay=.05 * math.sin(t), az=.25 + .10 * (t - self.t0))
        self.vi.rendre(img, cam, profondeurs(), (0, 0, 0), .74, M, (("cru", 1.0), ("saisi", .55 * a)))
        P = np.array([[x * .74, .74 * 1.8 * .17 + .012, z * .74] for x, z, _, _ in self.go]) @ M.T
        q = cam.proj(P)
        for (x, y, _), (_, _, R, p) in zip(q, self.go):                              # les gouttes de jus s'effacent une à une
            f = 1 - pas(self.ts - .45 + p * .8, self.ts - .15 + p * .8, t)
            if f > .02:
                poser_libre(img, C.bulle(18, "FFD8CC", .5), x, y, R / 18 * f, 0, .95)
        C.vapeur(img, 350, 860, 420, 560, t, .9 * (1 - s) + .25, 5, 4, "FFFFFF")
        eclat(img, .78, .42)
        self.po.poser(img, t, a)
        return img

    def textes(self, img, t):
        if not hasattr(self, "f"):
            self.image(t)
        y = self.f(100) - 18
        if 660 < y < 1040 or 1240 < y < 1262:
            Y.ecrire(img, "100 °C", self.X - 92, y, "corps", 46, (.92, 1, 1), min(sat((y - 660) / 60), sat((1040 - y) / 60)) if y < 1041 else sat((1262 - y) / 20), 0, .95, align=1)

    def moments(self):
        return [self.t0 + .3, self.ts + .4, self.ta + .2, self.t1 - .3]

    def sons(self):
        return [(self.t0, "pschit", dict(g=.6)), (self.ts, "souffle_doux", {}), (self.tg - .2, "elevation", dict(d=self.t1 - self.tg))]


# ================================================================ LA RÉACTION
class Embrasement(Plan):
    """La réaction de Maillard gagne la viande : un front de braise part du centre et laisse derrière lui une croûte brune."""
    debut = "maillard:debut-0.16"
    transition = ("lumiere", .46, dict(cx=540, cy=905, c="FFC060"))
    etalon, voile_st = "braise", FEU

    def preparer(self):
        v = self.v
        self.te = v("maillard:semballe")
        self.carton("maillard:reaction-0.05", self.t1 + .05, ["La réaction", "de *Maillard*"], etiquette="LA RÉACTION", taille=112, voile=.40, c_voile=FEU)
        self.fd = fond([(0, "1A0808"), (.35, "4A140E"), (.55, "8A2C10"), (1, "1A0806")])
        self.br, self.po = C.Brunissement(440), Meteo_("braises", 420, 5)
        self.ec = C.Eclats(90, 2, "FFC060", (.4, .9), (300, 1000), 900, (1.6, 4.5))
        N.graine(31)
        a = N.bruit(W // 4, H // 4, 1, 4, .012, .012, .3, 5, .55, 1, .8)
        N.graine(7)
        N.ajouter(self.fd, (np.clip(a - .55, 0, 1) * 1.4)[..., None] * col("C84A14"), .8, True)

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        q = doux((t - self.te + .20) / max(self.t1 - self.te + .1, .5)) * .98
        x, y = 540, 940
        halo(img, x, y, 620, "FF8A30", .35 + .35 * q)
        e = mix(1.0, 1.14, u)
        self.br.poser(img, x, y, q, t, e, -.10 + .05 * u, 1.15)
        self.ec.poser(img, x, y, 330 * e * (.3 + .7 * q), t, .85 * pas(self.te - .1, self.te + .2, t), 220 * (.3 + .7 * q))
        C.vapeur(img, x, y - 60, 700, 760, t, .45 * q, 6, 7, "FFD8B0")
        f = math.exp(-abs(t - self.te - .05) * 6)
        halo(img, x - 40, y + 20, 340, "FFE8B0", .8 * f)
        eclat(img, .72, .52)
        self.po.poser(img, t, .6 + .4 * q)
        return img

    def moments(self):
        return [self.te + .15, mix(self.te, self.t1, .55), self.t1 - .25]

    def sons(self):
        return [(self.te - .05, "embrase", dict(d=self.t1 - self.te)), (self.te, "accord", {}), (self.t0, "gresille", dict(d=self.t1 - self.t0, g=.7))]


class Laboratoire(Plan):
    """Un laboratoire de chimie d'autrefois, la nuit : verrerie qui bouillonne, flamme de gaz, cahier ; la date, 1912."""
    debut = "maillard:decrite-0.10"
    transition = ("page", .70, {})
    etalon, voile_st = "genese", "1A1008"

    def preparer(self):
        v = self.v
        self.td = v("maillard:1912")
        self.carton("maillard:decrite+0.10", self.t1 + .05, ["En *1912*,", "Louis-Camille Maillard"], etiquette="LA RÉACTION", ref="chimiste français", taille=100, voile=.46, c_voile="1A1008")
        self.fd = fond([(0, "16241E"), (.45, "2E4234"), (.70, "3A3A26"), (1, "140E08")])
        w = 1500
        d = Dessin(w, 1500)
        for j in range(9):
            for i in range(8):
                O.petales(d, 95 + 190 * i + (95 if j % 2 else 0), 90 + 170 * j, 12, 46, 6, .8).plein()
        self.mur = Calque(decoupe(d.alpha() * .5, "4E6A50", "32483A", ombre=None, relief=.1), 540, 640, 7)
        r = np.random.default_rng(4)
        L = (("F2A43A", "A8481A"), ("8AD0C0", "2A6A6A"), ("C8402A", "6A1410"), ("E8D8A0", "A8803A"), ("7A5AB0", "3A2468"), ("9AC05A", "4A6A20"))

        def rayon(y, z, ech, g):
            q = np.random.default_rng(g)
            out, x = [], -120
            while x < W + 160:
                gr = q.choice(["flacon", "flacon", "erlen", "ballon"])
                out.append((C.ballon(int(q.choice([200, 230, 260])), gr, L[int(q.integers(0, 6))], float(q.uniform(.25, .60))), x, y, z, ech))
                x += q.uniform(105, 170)
            return out
        self.rg = [(rayon(700, 5.0, .95, 3), 700, 5.0), (rayon(985, 4.0, 1.05, 8), 985, 4.0)]
        p = Dessin(1700, 60)
        p.c.rectangle(4, 4, 1692, 34)
        p.plein()
        self.pl = decoupe(p.alpha(), "8A5A30", "4A2C14", bord=("FFE0A0", .5, 3), ombre=(0, 12, 16, .6))
        t = Dessin(1500, 640)
        t.c.rectangle(0, 6, 1500, 634)
        t.plein()
        self.ta = Calque(C.grain_matiere(decoupe(t.alpha(), "7A4C28", "2A160A", bord=("FFD890", .7, 5), ombre=(0, -10, 20, .5), relief=.2), .22, .010, 6), 540, 1430, 1.6, ay=0)
        self.av = [(C.ballon(470, "ballon", ("FFB848", "B8501A"), .46), 250, 1470, 1.35), (C.ballon(430, "cornue", ("7AD0C8", "1E6A70"), .42), 800, 1480, 1.30)]
        self.tr = C.trepied(330, 250)
        self.fl = C.Flammes(120, 190, 3, C.GAZ, graine=4)
        self.bec = C._objet(150, 210, [(lambda d: (d.c.rectangle(58, 10, 34, 160), d.plein()), "E8B060", "8A5220"), (lambda d: d.courbe([(14, 204), (40, 168), (110, 168), (136, 204)], True, .3).plein(), "6A4A30", "2E1C10")], .5, .97)
        self.po = Poussieres(130, 5, (1, .85, .55), 2.4, 0, H, (5, -10))
        self.br = [(r.uniform(-60, 60), r.uniform(0, 1), r.uniform(.5, 1.2), r.uniform(5, 13)) for _ in range(26)]

    def image(self, t):
        u = self.u(t)
        img = self.fd.copy()
        cam = Camera(x=mix(-90, 70, u), y=mix(26, -10, u), z=mix(0, .16, u))
        self.mur.poser(img, cam)
        halo(img, 640, 820, 760, "FFC060", .50)
        for R, y, z in self.rg:
            Calque(self.pl, 540, y + 14, z, 1.1).poser(img, cam, teinte=(.8, .8, .8))
            for o, x, yy, zz, e in R:
                X, Y_, k = cam.point(x, yy, zz)
                if -200 < X < W + 200:
                    o.poser(img, X, Y_, e * k, teinte=(.72, .74, .72))
        brume(img, 700, 1300, "E8B860", .18, t, .009, .05, 3)
        self.ta.poser(img, cam)
        for k, (o, x, y, z) in enumerate(self.av):
            X, Y_, s = cam.point(x, y, z)
            self.tr.poser(img, X - (0 if k == 0 else 95 * s), Y_ - 6 * s, s * (1.0 if k == 0 else .85))
            if k == 0:
                bx, by = X, Y_ + 320 * s
                self.bec.poser(img, bx, by, s)
                self.fl.poser(img, bx, by - 198 * s, t, 1.0, s * .85, .45)
                halo(img, X, Y_ - 130 * s, 330 * s, "FFB040", .55 + .06 * math.sin(t * 9))
            o.poser(img, X, Y_, s)
            cy = Y_ - (128 if k == 0 else 128) * s
            for dx, p, vv, R_ in self.br:                                             # bulles dans la fiole chauffée
                q = (t * vv + p) % 1.0
                if k == 0:
                    poser_libre(img, C.bulle(18, "FFF0C0", .4), X + dx * s * (1 - .2 * q), cy + 95 * s - 120 * s * q, R_ / 18 * s, 0, min(q * 6, 1) * min((1 - q) * 8, 1))
        X, Y_, s = cam.point(250, 1470, 1.35)
        C.vapeur(img, X, Y_ - 450 * s, 130, 420, t, .75, 4, 6, "FFE8C0", 18)
        f = math.exp(-abs(t - self.td - .10) * 5)
        halo(img, 540, 760, 640, "FFE0A0", .35 * f)
        eclat(img, .78, .42)
        self.po.poser(img, cam, t, .9)
        return img

    def moments(self):
        return [self.t0 + .8, self.td + .4, self.t1 - .3]

    def sons(self):
        return [(self.t0 - .1, "parchemin", {}), (self.t0, "bouillon", dict(d=self.t1 - self.t0 + .2, g=.45)), (self.td, "cloche", {})]


FORMES = None


def petites_molecules():
    """Six petites molécules de papier, de formes et de couleurs variées (illustratif)."""
    global FORMES
    if FORMES is None:
        m = C.molecule
        a = [(math.cos(TAU * k / 5), math.sin(TAU * k / 5)) for k in range(5)]
        FORMES = [m(tuple((x, y, "O" if k == 0 else "C") for k, (x, y) in enumerate(a)) + ((a[1][0] * 1.9, a[1][1] * 1.9, "C"),), tuple((k, (k + 1) % 5, 1 + k % 2) for k in range(5)) + ((1, 5, 1),), 26),
                  m(((0, 0, "C"), (1, .3, "C"), (1.6, -.6, "O"), (-.8, .6, "S")), ((0, 1, 1), (1, 2, 2), (0, 3, 1)), 28),
                  m(tuple((math.cos(TAU * k / 6), math.sin(TAU * k / 6), "N" if k in (0, 3) else "C") for k in range(6)), tuple((k, (k + 1) % 6, 1 + k % 2) for k in range(6)), 26),
                  m(((0, 0, "C"), (.9, -.45, "O"), (-.9, -.45, "C"), (0, 1.0, "C")), ((0, 1, 2), (0, 2, 1), (0, 3, 1)), 28),
                  m(((0, 0, "S"), (1, .2, "C"), (-1, .2, "C")), ((0, 1, 1), (0, 2, 1)), 28),
                  m(((0, 0, "C"), (1, 0, "C"), (1.9, .5, "O"), (-.9, .5, "O"), (1.2, -1, "C")), ((0, 1, 1), (1, 2, 1), (0, 3, 2), (1, 4, 1)), 26)]
    return FORMES


class Rencontre(Plan):
    """Deux molécules de papier, un sucre et un acide aminé, tournent l'une vers l'autre et s'assemblent dans un éclair. Schémas simplifiés."""
    debut = "maillard:certains-0.12"
    transition = ("lumiere", .46, dict(cx=300, cy=1100, c="FFC060"))
    etalon, voile_st = "braise", "1E0A12"

    def preparer(self):
        v = self.v
        self.ts, self.ta, self.tc = v("maillard:sucres"), v("maillard:acides"), v("maillard:combinent") + .10
        self.carton("maillard:certains", self.t1 + .05, ["Sucres et", "*acides aminés*"], etiquette="LA RÉACTION", ref="schémas simplifiés", taille=96, voile=.40, c_voile="1E0A12")
        self.fd = fond([(0, "1A0A18"), (.40, "4A1624"), (.70, "7A2418"), (1, "1A0808")])
        self.s, self.a = C.sucre(74), C.acide_amine(86)
        self.fl = [(floutex(m, 7), x, y, z, p) for m, (x, y, z, p) in zip([C.sucre(90), C.acide_amine(96), C.sucre(60), C.acide_amine(64)], ((60, 1560, .7, 1), (1010, 560, .8, 2), (960, 1700, 1.0, 3), (90, 560, 1.4, 4)))]
        self.po = Poussieres(170, 9, (1, .75, .45), 2.6, 0, H, (4, -16))
        self.affiche = ["étiquettes : « un sucre », « un acide aminé »"]

    def lieux(self, t):
        q = doux((t - self.t0 + .3) / (self.tc - self.t0 + .3)) ** 1.6
        d = mix(300, 96, q) - 30 * pas(self.tc - .12, self.tc + .02, t)
        y = 905
        a = mix(-.55, .10, q)
        return (540 - d, y + d * a, .5 - .55 * t), (540 + d, y - d * a, -.3 + .55 * t), q

    def image(self, t):
        w = t - self.tc
        img = self.fd.copy()
        cam = Camera(x=14 * math.sin(t * .6), z=.06 * self.u(t))
        (x0, y0, r0), (x1, y1, r1), q = self.lieux(t)
        for tex, x, y, z, p in self.fl:
            Calque(tex, x, y, z + .4, op=.55).poser(img, cam, dx=24 * math.sin(t * .5 + p), dy=30 * math.cos(t * .4 + p), rot=.25 * t * (1 if p % 2 else -1))
        g0, g1 = pas(self.ts - .15, self.ts + .2, t), pas(self.ta - .15, self.ta + .2, t)
        halo(img, x0, y0, 300, "FFB040", .30 + .35 * g0)
        halo(img, x1, y1, 300, "7AE0A0", .22 + .30 * g1)
        f = math.exp(-max(w, 0) * 3.2) * pas(-.05, .03, w)
        e = 1 + .22 * f
        poser_libre(img, self.s, x0, y0, e, r0)
        poser_libre(img, self.a, x1, y1, e, r1)
        if w > -.05:
            halo(img, 540, 905, 380 + 420 * max(w, 0), "FFE8B0", 1.0 * f)
            for k in range(2):
                v = w - .10 * k
                if 0 < v < .9:
                    d = Dessin(W // 2, H // 2)
                    d.rond(270, 452, (60 + 620 * sortie(v / .9)) / 2).trait(5 * (1 - v / .9) + .5)
                    N.ajouter(img, d.alpha()[..., None] * col("FFE0A0"), .9 * (1 - v / .9), True)
        eclat(img, .72, .50)
        self.po.poser(img, cam, t, .9)
        return img

    def textes(self, img, t):
        (x0, y0, _), (x1, y1, _), q = self.lieux(t)
        etiquette(img, t, "un sucre", min(max(x0, 235), 330), 1036, self.ts - .15, self.tc - .05, "jaune")
        etiquette(img, t, "un acide aminé", min(x1, 650), 1036, self.ta - .15, self.tc - .05, "vert")

    def moments(self):
        return [self.ta + .3, self.tc + .06]

    def sons(self):
        return [(self.ts, "perle", dict(k=1)), (self.ta, "perle", dict(k=3)), (self.tc - .6, "montee", dict(d=.6)), (self.tc, "accord_doux", {}), (self.tc, "pschit", dict(g=.7))]


class Centaines(Plan):
    """De la rencontre naît une galaxie de petites molécules ; elles se posent sur la viande, qui brunit, et montent en rubans d'arômes."""
    debut = "maillard:et#3-0.02"
    transition = ("lumiere", .40, dict(cx=540, cy=905, c="FFE8B0"))
    etalon, voile_st = "braise", FEU

    def preparer(self):
        v = self.v
        self.tc, self.tb, self.tr = v("maillard:centaines"), v("maillard:couleur"), v("maillard:aromes")
        self.carton("maillard:centaines-0.12", v("maillard:qui") - .02, ["Des *centaines*", "de molécules"], etiquette="LA RÉACTION", ref="illustration", taille=100, voile=.40, c_voile=FEU)
        self.carton("maillard:couleur-0.10", self.t1 + .05, ["Couleur *brune*,", "arômes de *grillé*"], etiquette="LA RÉACTION", taille=90, voile=.40, c_voile=FEU)
        self.fd = fond([(0, "160A16"), (.36, "4A1620"), (.60, "9A3414"), (.80, "5A1A0E"), (1, "160808")])
        r = np.random.default_rng(12)
        n = self.n = 230
        self.g = petites_molecules()
        self.a, self.r, self.z = r.uniform(0, TAU, n), r.uniform(.12, 1, n) ** .7, r.uniform(.8, 2.6, n)
        self.e, self.k, self.p = r.uniform(.45, 1.05, n), r.integers(0, 6, n), r.uniform(0, 1, n)
        self.x1, self.y1 = r.uniform(-.80, .80, n), r.uniform(-.55, .55, n)
        self.vi, self.po = C.Viande(("cru", "saisi"), R=400), Meteo_("braises", 220, 6)
        self.co = (("FFE0A0", "F0A840"), ("FFC46A", "D8702A"), ("FFA85A", "B84A1E"))

    def image(self, t):
        w = t - self.t0
        img = self.fd.copy()
        halo(img, 540, 880, 640, "FF9A3A", .45)
        s = pas(self.tb - .55, self.tb + .55, t)                                    # 0 : galaxie, 1 : posées sur la viande
        cam = Cam3D((.10, 1.75, 3.1), (0, .05, 0), 1500, 540, 1010)
        mv = pas(self.tb - .95, self.tb - .15, t)
        if mv > 0:
            y = mix(-1.15, 0, sortie(mv))
            b = pas(self.tb - .10, self.tb + .95, t)
            self.vi.rendre(img, cam, profondeurs(), (0, y, 0), .74, C.rotation(az=.25 + .06 * w), (("cru", 1.0), ("saisi", b)))
        X1 = cam.proj(np.column_stack([self.x1 * .74, np.full(self.n, .26), self.y1 * .74]))
        ex = sortie((w + .15) / 1.3, 2.2)
        for i in np.argsort(-self.z):
            q = sat((s * 1.6 - self.p[i] * .6))
            q = q * q * (3 - 2 * q)
            an = self.a[i] + (w * (1.15 - .55 * self.r[i])) + 1.6 * (1 - ex)
            R = 560 * self.r[i] * ex * (1 + .10 * math.sin(t + i))
            x = 540 + R * math.cos(an)
            y = 860 + R * math.sin(an) * .62 + 34 * math.sin(t * 1.2 + i)
            X, Y_ = mix(x, X1[i, 0], q), mix(y, X1[i, 1], q) - 160 * math.sin(math.pi * q)
            e = self.e[i] / self.z[i] ** .4 * mix(1.0, .42, q) * min(ex * 1.4, 1)
            a = 1 - pas(.80, 1, q)
            if a > .02 and -80 < X < W + 80:
                poser_libre(img, self.g[self.k[i]], X, Y_, e * 1.15, an + t * (.8 if i % 2 else -.7), a, teinte=(1.30, 1.18, 1.02))
        gr = pas(self.tr - .45, self.tr + .5, t)
        if gr > 0:
            for k in range(6):
                q = np.linspace(0, 1, 46) * sortie(gr)
                xx = 540 + (k - 2.5) * 105 * (1 - .15 * q) + (40 + 90 * q) * np.sin(q * 5.2 + k * 1.9 + t * .9)
                C.ruban(img, np.column_stack([xx, 960 - (560 + 60 * (k % 3)) * q]), 34, *self.co[k % 3], op=.92, t=t + k)
        f = math.exp(-w * 4)
        halo(img, 540, 880, 520, "FFF0C0", 1.1 * f)
        eclat(img, .74, .48)
        self.po.poser(img, t, .8)
        return img

    def moments(self):
        return [self.tc + .1, self.tb - .1, self.tr + .3, self.t1 - .3]

    def sons(self):
        return [(self.t0, "etoiles", dict(d=1.8)), (self.tb - .4, "souffle", {}), (self.tb + .1, "gresille", dict(d=max(self.t1 - self.tb, .5), g=.8)), (self.tr, "souffle_doux", {})]


class Lente(Plan):
    """Dans le froid bleu, les deux molécules dérivent et se manquent ; un sablier laisse tomber ses grains un à un."""
    debut = "seuil:debut-0.16"
    transition = ("encre", .55, dict(sens="haut", c="9FD8F4"))
    etalon, voile_st = "eau", "0A1A30"

    def preparer(self):
        v = self.v
        self.tl = v("seuil:lente")
        self.carton("seuil:basse-0.15", self.t1 + .05, ["À basse température :", "très *lente*"], etiquette="LA RÉACTION", taille=80, voile=.42, accent=BLEU, c_voile="0A1A30")
        self.fd = fond([(0, "0C1A38"), (.40, "1E4468"), (.66, "2E6484"), (1, "0A1628")])
        self.sa = C.Sablier(640)
        self.m = [C.sucre(58), C.acide_amine(64)]
        self.fl = [(floutex(m, 6), x, y, z) for m, x, y, z in ((C.sucre(84), 60, 1560, .8), (C.acide_amine(90), 1000, 1500, .9))]
        self.ne, self.po = B.Meteo("neige", 260, 3), Poussieres(110, 9, (.75, .92, 1), 2.4, 0, H, (3, 6))
        t = Dessin(1700, 860)
        t.c.rectangle(0, 6, 1700, 854)
        t.plein()
        self.ta = Calque(C.grain_matiere(decoupe(t.alpha(), "3A6A86", "0E2438", bord=("D8F4FF", .7, 5), ombre=(0, -10, 20, .5), relief=.2), .16, .010, 6), 540, 1290, 1.4, ay=0)

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = self.fd.copy()
        cam = Camera(x=mix(-110, 110, u), y=mix(40, -20, u), z=mix(-.05, .20, u))
        halo(img, 560, 880, 620, "9FD8F0", .42)
        brume(img, 300, 1500, "BFE4F4", .34, t, .008, .22, 4)
        self.ne.poser(img, t * .8, 1.0)
        x0, y0 = 150 + 74 * w, 800 + 60 * math.sin(w * .8)
        x1, y1 = 940 - 70 * w, 985 - 50 * math.sin(w * .8)
        self.ta.poser(img, cam)
        poser_libre(img, self.m[0], x0, y0, 1, .2 + .32 * w, teinte=(.78, .88, 1.0))
        X, Y_, k = cam.point(585, 985, 1.4)
        halo(img, X, Y_, 330, "FFE0A0", .22)
        self.sa.poser(img, X, Y_, .18 + .02 * w, t, k * 1.0, 0, True)
        poser_libre(img, self.m[1], x1, y1, 1, -.3 - .28 * w, teinte=(.80, .90, 1.0))
        for tex, x, y, z in self.fl:
            Calque(tex, x, y, z + .4, op=.6, teinte=(.6, .8, 1.0)).poser(img, cam, dx=20 * math.sin(t * .4 + x), rot=.06 * w)
        eclat(img, .82, .34)
        self.po.poser(img, cam, t, .8)
        return img

    def sons(self):
        return [(self.t0, "vent", dict(d=self.t1 - self.t0 + .3)), (self.t0 + .2, "tic", dict(d=self.t1 - self.t0 - .2))]


class Altitude(Plan):
    """La température comme une altitude : on s'élève au-dessus d'une mer à 100 °C jusqu'aux sommets dorés, au-delà de 130 à 150 °C, où la réaction crépite."""
    debut = "seuil:elle#2-0.10"
    transition = ("fondu", .50)
    etalon, voile_st = "genese", "2A1420"

    def preparer(self):
        v = self.v
        self.ta, self.tb, self.tn = v("seuil:quaudela"), v("seuil:130"), v("seuil:150")
        self.carton("seuil:quaudela-0.20", self.t1 + .05, ["Rapide au-delà de", "*130 à 150 °C*"], etiquette="LA RÉACTION", ref="environ, selon les sources", taille=82, voile=.50, c_voile="2A1420", bande=True)
        self.dec = PaysageChaleur()
        self.po = Meteo_("braises", 420, 8)
        self.affiche = ["échelle d'altitude : 100 °C au niveau de l'eau ; zone dorée 130 - 150 °C, présentée comme un seuil flou"]

    def alt(self, t):
        return mix(100, 138.5, doux((t - self.t0 + .1) / (self.tn - self.t0 + .3)))

    def image(self, t):
        a = self.alt(t)
        img, self.y = self.dec.image(t, a, t - self.t0)
        g = pas(self.tb - .3, self.tn + .2, t)
        self.po.poser(img, t, .15 + .85 * g)
        eclat(img, .80, .46)
        return img

    def textes(self, img, t):
        self.dec.echelle(img, self.dec.hauteur(self.alt(t)), pas(self.tb - .25, self.tb + .1, t))

    def moments(self):
        return [self.t0 + .4, self.ta + .2, self.tn + .3]

    def sons(self):
        return [(self.t0, "elevation", dict(d=max(self.tn - self.t0, .8))), (self.tn, "embrase", dict(d=self.t1 - self.tn + .2, g=.7)), (self.tb, "carillon", {})]


class PaysageChaleur:
    """Paysage de papier dont l'altitude est une température : mer à 100 °C, montagnes, sommets de braise au-delà de 130 à 150 °C (échelle continue)."""
    PX = 16.0                                                                        # pixels par degré

    def __init__(self, bateau=False):
        self.m = [bande(1900, 60, 2600, 0, 7.0, 230, 14, 3.0, "montagne", "E88A4A", "4A5A86", bord=("FFE8B0", .9, 4)), bande(2000, 60, 2600, 0, 4.2, 250, 23, 2.4, "montagne", "D86A34", "2E4470", bord=("FFE0A0", .9, 4)),
                  bande(2100, 60, 2600, 0, 2.6, 210, 37, 2.0, "montagne", "B84E2A", "1E3058", bord=("FFD890", .9, 4))]
        self.b = (960, 830, 680)                                                   # hauteur des crêtes au-dessus de la mer
        self.v = B.Vagues(4, "8AD8E4", "12405E", 5, 34, "FFFFFF")
        self.nu = [Calque(D.banc_nuages(760, 130, "FFF0D8", "E8A878", 40 + k), x, y, z) for k, (x, y, z) in enumerate(((180, -300, 5.2), (900, -420, 3.4), (420, -560, 3.0), (980, -180, 5.6)))]
        self.vi = C.Viande(("bouilli",), R=300) if bateau else None

    def image(self, t, alt, w):
        """alt : température au centre de l'écran. Renvoie (image, fonction température -> y)."""
        y0 = 900 + (alt - 100) * self.PX                                             # y de la mer (100 °C)
        c = sat((alt - 100) / 38.5)
        img = fond(cles([(0, [(0, "2E5A86"), (.4, "7AB4CC"), (.7, "D8E8E0"), (1, "9AC4CC")]), (.5, [(0, "8A4A5A"), (.4, "E89A6A"), (.7, "FFE0B0"), (1, "E8B890")]), (1, [(0, "3A1018"), (.4, "B8401E"), (.7, "FFB050"), (1, "D8702E")])], c))
        ym = y0 - 40 * self.PX                                                       # 140 °C : cœur de la zone dorée
        halo(img, 560, ym, 820, "FFC050", .85 * c + .10)
        halo(img, 560, ym, 300, "FFF2C8", .75 * c)
        for k, (q, b) in enumerate(zip(self.m, self.b)):
            p = 1 - .10 * (2 - k)
            q.poser(img, Camera(x=(18 + 14 * k) * w), dy=y0 - b * p + (alt - 100) * self.PX * (p - 1) * .5)
            brume(img, y0 - 420 - 120 * k, y0 + 120, ("FFE8C8", "FFD8A8", "FFE0B8")[k], .30, t, .008, .06, k)
        for k, n in enumerate(self.nu):
            n.poser(img, Camera(x=(26 + 10 * k) * w), dy=y0 - 10)
        rayons_dieu(img, 560, ym, .45 * c, (1, .80, .50), .84, .9)
        if y0 < H + 260:
            def entre(k):
                if k == 2 and self.vi:
                    cam = Cam3D((0, 1.0, 3.3), (0, 0, 0), 1500, 560, y0 + 96)
                    self.vi.rendre(img, cam, profondeurs(), (0, -.10 + .03 * math.sin(t * 1.4), 0), .56, C.rotation(ax=.18 + .05 * math.sin(t * 1.2), ay=.07 * math.sin(t * 1.5), az=.3), (("bouilli", 1.0),), lum=(.95, 1, 1.02))
            self.v.poser(img, Camera(x=20 * w), t, y0 - 24, 74, .8, entre)
        return img, (lambda q, y0=y0: y0 - (q - 100) * self.PX)

    def hauteur(self, alt):
        """Fonction température -> y à l'écran quand la caméra est à la température alt."""
        return lambda q: 900 + (alt - 100) * self.PX - (q - 100) * self.PX

    def echelle(self, img, f, on):
        """Graduations à droite, zone du seuil en dégradé."""
        x = 838
        y0, y1 = f(150), f(130)
        if on > 0:
            m = np.zeros((H, W, 1), np.float32)[:, :, 0]
            yy = np.arange(H, dtype=np.float32)
            g = np.clip((y1 - yy) / max(y1 - y0, 1), 0, 1) ** 1.2 * (yy < y1) * np.clip((yy - 640) / 120, 0, 1)
            xx = np.arange(W, dtype=np.float32)
            m = g[:, None] * np.exp(-(np.maximum(np.abs(xx - x) - 9, 0) / 5) ** 2)[None]
            if not Y.A_SEC[0]:
                N.ajouter(img, m[..., None] * col("FFD070"), 1.1 * on, True)
        for q in range(90, 171, 5):
            y = f(q)
            if 650 < y < (1062 if q in (100, 130, 150) else 1255):                    # les chiffres s'effacent avant les sous-titres
                a = min(sat((y - 650) / 50), sat(((1062 if q in (100, 130, 150) else 1255) - y) / 26))
                g = q in (100, 130, 150)
                if not Y.A_SEC[0]:
                    d = Dessin(90, 12)
                    d.c.rectangle(4 if g else 30, 3, 80 if g else 54, 6 if g else 3.4)
                    d.plein()
                    poser_libre(img, decoupe(d.alpha(), "FFF6E0", "FFE0A8", ombre=(0, 2, 3, .6), relief=0), x, y, 1, 0, a)
                if g:
                    Y.ecrire(img, f"{q} °C", x - 58, y + 13, "corps", 38, (1, .98, .92), a, 0, .95, align=1)


class EnBas(Plan):
    """Retour au ras de l'eau : le steak gris flotte sur la mer à 100 °C, loin sous les sommets dorés de la réaction."""
    debut = "seuil:voila-0.14"
    transition = ("fondu", .50)
    etalon, voile_st = "neutre", "0E2438"

    def preparer(self):
        v = self.v
        self.carton("seuil:voila", v("seuil:dans") - .05, ["Voilà", "*pourquoi*"], etiquette="LA RÉACTION", taille=104, voile=.46, c_voile="12283C", bande=True)
        self.carton("seuil:dans", self.t1 + .05, ["À 100 °C, elle ne", "*brunit* pas vraiment"], etiquette="LA RÉACTION", taille=84, voile=.46, c_voile="12283C", bande=True)
        self.dec = PaysageChaleur(True)
        self.po = Meteo_("braises", 120, 8)

    def alt(self, t):
        return mix(121, 101.2, doux((t - self.t0 + .25) / 1.7))

    def image(self, t):
        img, self.y = self.dec.image(t, self.alt(t), 3 + t - self.t0)
        C.vapeur(img, 560, self.y(100) + 60, 520, 380, t, .55, 5, 4)
        eclat(img, .84, .36)
        return img

    def textes(self, img, t):
        self.dec.echelle(img, self.dec.hauteur(self.alt(t)), 1)

    def moments(self):
        return [self.t0 + .35, self.t1 - .7]

    def sons(self):
        return [(self.t0, "vide", {}), (self.t0, "lac", dict(d=self.t1 - self.t0 + .3))]


# ================================================================ L'ASTUCE
class Seche(PlanDeTravail):
    """Première astuce : une feuille de papier absorbant se pose sur la viande humide, la presse, puis se retire ; les gouttes ont disparu."""
    debut = "astuce:debut-0.16"
    transition = ("lumiere", .50, dict(cx=540, cy=900, c="FFD890"))

    def preparer(self):
        v = self.v
        self.ts, self.tp, self.ta = v("astuce:seche"), v("astuce:papier"), v("astuce:absorbant")
        self.carton("astuce:debut", self.ts - .10, ["Pour une", "belle *croûte*"], etiquette="L'ASTUCE", taille=104, voile=.42, c_voile=FEU)
        self.carton("astuce:seche", self.t1 + .05, ["*Sèche*", "ta viande"], etiquette="ASTUCE 1 SUR 3", taille=104, voile=.42, c_voile=FEU)
        self.vi, self.es = C.Viande(("cru",), R=400), C.essuie_tout()
        r = np.random.default_rng(8)
        self.go = [(r.uniform(-.78, .78), r.uniform(-.50, .50), r.uniform(6, 15), r.uniform(0, 1)) for _ in range(34)]
        self.po = Poussieres(110, 7, (1, .85, .6), 2.4, 0, H, (5, -10))

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        img[:] = col("1A0A06")
        cam = Cam3D((mix(-.35, .30, u), mix(3.2, 2.9, u), mix(2.6, 2.3, u)), (0, 0, .02), 1500, 540, 935, mix(-.05, .03, u))
        self.table(img, cam)
        zb = profondeurs()
        y0 = self.planche(img, cam, zb)
        self.vi.rendre(img, cam, zb, (0, y0, 0), .72, C.rotation(az=.22), (("cru", 1.0),))
        M = C.rotation(az=.22)
        top = y0 + .72 * 1.8 * .17
        q = cam.proj(np.array([[x * .72, top + .01, z * .72] for x, z, _, _ in self.go]) @ np.eye(3))
        press = pas(self.tp - .10, self.tp + .25, t)
        leve = pas(self.ta + .15, self.ta + .75, t)
        for (x, y, _), (_, _, R, p) in zip(q, self.go):
            if press < .9:
                poser_libre(img, C.bulle(18, "FFDAD0", .55), x, y, R / 18, 0, 1)
        d = sat((t - self.ts + .55) / (self.tp - self.ts + .55))
        if d > 0 and leve < 1:
            n = 22
            U, V_ = np.meshgrid(np.linspace(-1, 1, n + 1), np.linspace(-1, 1, n + 1))
            x, z = U * 1.02, V_ * .88
            rr = (x / .80) ** 2 + (z / .60) ** 2
            bosse = np.where(rr < 1, top + .02, y0 + .02 + (top - y0) * np.exp(-(np.sqrt(np.maximum(rr, 1)) - 1) * 6))
            vol = .62 * (1 - sortie(d, 2.4)) * (1 + .5 * U) + .10 * (1 - press) * (1 + np.sin(U * 4 + t * 5) * .5)
            Y3 = bosse * press + (top + .06) * (1 - press) + vol + .05 * (1 - press) * np.sin(U * 5 + V_ * 3 + t * 6)
            Y3 = Y3 + leve * (1.7 + .8 * U)
            P = np.stack([x + leve * 2.6 + 2.5 * (1 - sortie(d, 2.0)), Y3, z - .5 * leve + .55 * (1 - d)], -1)
            nr = normales_(P)
            l = np.clip(.56 + .58 * (nr @ (np.array([-.45, .85, .30]) / 1.02)), .3, 1.15)
            hum = np.exp(-np.maximum(rr - .55, 0) * 3) * pas(self.tp, self.tp + .7, t) * .30      # le papier boit le jus
            nappe(img, None, cam, P, self.es, l[..., None] * (1 - hum[..., None] * np.array([.15, .75, .80])))
        halo(img, 540, 860, 620, "FFC880", .14)
        eclat(img, .86, .34)
        self.po.poser(img, Camera(), t, .8)
        return img

    def moments(self):
        return [self.t0 + .5, self.ts + .15, self.tp + .35, self.t1 - .1]

    def sons(self):
        return [(self.ts - .2, "parchemin", {}), (self.tp + .05, "presse", {}), (self.ta + .2, "souffle", {})]


class Chauffe(Plan):
    """Deuxième astuce : la poêle vide chauffe sur un feu qui grandit, son fond rougeoie."""
    debut = "astuce:chauffe-0.12"
    transition = ("glisse", .40, dict(sens=1))
    etalon, voile_st = "braise", FEU

    def preparer(self):
        self.carton("astuce:chauffe", self.t1 + .05, ["*Chauffe* bien", "ta poêle"], etiquette="ASTUCE 2 SUR 3", taille=104, voile=.44, c_voile=FEU)
        self.cu, self.pl = C.Cuisine("chaud", etagere_y=700), C.Poele()
        self.fl, self.fo, self.po = C.Flammes(1400, 860, 8, graine=9), C.fourneau(1700), Meteo_("braises", 260, 2)

    def image(self, t):
        u = self.u(t)
        img = np.zeros((H, W, 3), np.float32)
        c2 = Camera(x=mix(-50, 40, u), y=mix(20, -10, u), z=.10 * u)
        self.cu.poser(img, c2, t, lum=1 + .4 * u)
        self.fl.poser(img, 540, 1800, t, mix(.62, 1.0, doux(u)), 1.0, .5 + .3 * u)
        cam = Cam3D((mix(-.7, .1, u), mix(2.6, 2.2, u), mix(3.6, 3.2, u)), (.10, .05, 0), 1500, 530, 945)
        zb = profondeurs()
        self.pl.rendre(img, cam, zb, ang=-.42 + .05 * math.sin(t), feu=.9 + .3 * u, chaleur=mix(.25, 1.25, doux(u)) + .06 * math.sin(t * 7))
        self.pl.arete(img, cam, lueur=.6)
        x, y, _ = cam.proj(np.array([[0, .02, 0]]))[0]
        halo(img, x, y, 330, "FF8A30", .20 + .45 * u)
        C.vapeur(img, x, y - 20, 420, 560, t, .35 + .35 * u, 5, 3, "FFD0A0", 20)
        self.fo.poser(img, c2)
        eclat(img, .74, .50)
        self.po.poser(img, t, .4 + .6 * u)
        return img

    def sons(self):
        return [(self.t0, "feu", dict(d=self.t1 - self.t0 + .3)), (self.t0, "embrase", dict(d=self.t1 - self.t0, g=.6))]


class Surcharge(Plan):
    """Troisième astuce, vue de haut : les morceaux tombent les uns après les autres dans la poêle, sa lueur s'éteint, la vapeur envahit tout et la viande reste grise."""
    debut = "astuce:ne-0.14"
    transition = ("fondu", .36)
    etalon, voile_st = "braise", FEU

    def preparer(self):
        v = self.v
        self.tt, self.tc, self.tv = v("astuce:trop"), v("astuce:chute"), v("astuce:vapeur")
        self.carton("astuce:ne-0.04", v("astuce:avec#2") - .08, ["Ne la *surcharge*", "pas"], etiquette="ASTUCE 3 SUR 3", taille=100, voile=.46, c_voile=FEU)
        self.carton("astuce:avec#2", v("astuce:et#2") - .08, ["Trop de morceaux :", "ça *refroidit*"], etiquette="ASTUCE 3 SUR 3", taille=86, voile=.46, c_voile=FEU)
        self.carton("astuce:et#2", self.t1 + .05, ["Elle cuit", "à la *vapeur*"], etiquette="ASTUCE 3 SUR 3", taille=104, voile=.46, c_voile="1A2A34")
        self.pl, self.vi = C.Poele(), C.Viande(("cru", "bouilli", "saisi"), R=190, n=7)
        self.fd = fond([(0, "3A1810"), (.5, "7A2E16"), (1, "240C08")])
        self.ff = fond([(0, "1E2A34"), (.5, "3E5664"), (1, "141C24")])
        P = [(-.02, -.02)] + [(.50 * math.cos(TAU * k / 7 + .3), .50 * math.sin(TAU * k / 7 + .3)) for k in range(7)]
        T = [self.t0 - 2] + list(np.linspace(self.t0 + .16, v("astuce:morceaux") + .10, 7))
        self.M = [(x, z, tk, .6 * k) for k, ((x, z), tk) in enumerate(zip(P, T))]
        self.ec = C.Eclats(80, 6)
        self.nu = [(C._nuee(k % 5 + 1), 540 + 330 * math.cos(k * 2.4), 940 + 250 * math.sin(k * 2.4), .8 + .35 * (k % 3), k) for k in range(12)]

    def image(self, t):
        u = self.u(t)
        f = pas(self.tc - .35, self.tc + .55, t)                                    # la température chute
        img = cv2.addWeighted(self.fd, 1 - f, self.ff, f, 0)
        cam = Cam3D((mix(.10, -.10, u), mix(3.9, 4.25, u), mix(1.5, 1.35, u)), (0, 0, .05), 1500, 530, 935, mix(.04, -.05, u))
        x, y, _ = cam.proj(np.array([[0, 0, 0]]))[0]
        halo(img, x, y, 620, mix(col("FF7A28"), col("7AA0B4"), f), .55)
        zb = profondeurs()
        self.pl.rendre(img, cam, zb, ang=-.55, feu=.9 * (1 - f), chaleur=1.05 * (1 - f) * (1 - .06 * sum(t > m[2] for m in self.M)) + .05 * math.sin(t * 7) * (1 - f), lum=mix(np.ones(3), np.array([.75, .90, 1.0]), f))
        for xx, z, tk, a in self.M:
            w = t - tk
            if w < -.32:
                continue
            h = C.Poele.FOND + (1.3 * sat(-w / .32) ** 1.5 if w < 0 else .03 * math.exp(-w * 9) * abs(math.sin(w * 20)))
            b = pas(self.tc, self.tc + 1.2, t)
            s = .55 * pas(.4, 2.0, w) * (1 - b)
            self.vi.rendre(img, cam, zb, (xx, h, z), .315, C.rotation(ax=1.2 * sat(-w / .32), az=a), (("cru", 1.0), ("saisi", s), ("bouilli", b)))
            if 0 < w < .5:
                q = cam.proj(np.array([[xx, .05, z]]))[0]
                C.bouffee(img, q[0], q[1], w, .42, int(a * 10), .5, "FFF0E0", "E0C0A8", .8)
        self.pl.arete(img, cam, c=None if f < .5 else "D8E8F0")
        self.ec.poser(img, x, y, 250, t, .8 * (1 - f), 210)
        v = pas(self.tc - .1, self.tv + .1, t)
        for tex, X, Y_, e, k in self.nu:
            if v > 0:
                q = ((t * .22 + k * .37) % 1.0)
                poser_libre(img, tex, X + 40 * math.sin(t * .8 + k), Y_ - 260 * q + 60, e * (.6 + .7 * q), .3 * math.sin(k + t * .3), .62 * v * math.sin(math.pi * q), teinte=(.92, .97, 1.0))
        C.vapeur(img, x, y + 60, 720, 760, t, .30 + .70 * v, 8, 9, "F4FAFF" if f > .5 else "FFE0C0", 30)
        eclat(img, .80, .38)
        return img

    def moments(self):
        return [self.t0 + .6, self.tt - .1, self.tc + .3, self.tv + .2]

    def sons(self):
        return [(self.t0, "gresille", dict(d=self.tc - self.t0 + .3))] + [(m[2], "morceau", {}) for m in self.M[1:]] + [(self.tc, "chute", {}), (self.tc + .2, "vapeur", dict(d=self.t1 - self.tc))]


# ================================================================ la même réaction ailleurs
class Vitrines(Plan):
    """Travelling devant trois niches éclairées : une miche qui sort du four, un cornet de frites, une tasse de café et ses grains torréfiés."""
    debut = "bonus:debut-0.16"
    transition = ("fondu", .46)
    etalon, voile_st = "genese", FEU
    PAS, SOL = 980, 1470

    def preparer(self):
        v = self.v
        self.tk = [v("bonus:pain"), v("bonus:frites"), v("bonus:cafe")]
        self.carton("bonus:debut", v("bonus:puisquelle") - .05, ["Cette réaction,", "tu la *connais*"], etiquette="AILLEURS EN CUISINE", taille=92, voile=.48, c_voile=FEU)
        self.carton("bonus:couleur-0.10", v("bonus:pain") - .28, ["*Couleur*", "et arômes"], etiquette="AILLEURS EN CUISINE", taille=104, voile=.48, c_voile=FEU)
        self.carton(self.tk[0] - .20, self.t1 + .3, ["Pain, frites", "et *café torréfié*"], etiquette="AILLEURS EN CUISINE", taille=92, voile=.48, c_voile=FEU)
        P = self.PAS
        L, h = P * 3 + 1900, 2750
        self.L = L
        self.xs = [950 + P * (k + .5) for k in range(3)]
        q = Dessin(L, h)
        for x in self.xs:
            O.arc_plein(q.c, x, 1950, 640, 760)
        trous = q.alpha()
        t = C.carreaux(1500, 2750, 150, "A8583A", "5A2418", "2A0E08", 8)
        t = np.tile(t, (1, 4, 1))[:h, :L].copy()
        t = (t.astype(np.float32) * (1 - trous)[..., None]).astype(np.uint8)
        d = Dessin(L, h)
        for x in self.xs:
            O.arcade(d, x, 1950, 652, 768, 26)
            d.c.rectangle(x - 372, 1950, 744, 34)
            d.plein()
        self.mur = C.sur(t, decoupe(d.alpha(), "F2C078", "A8602A", bord=("FFF0C0", .7, 5), ombre=(0, 12, 20, .6), relief=.25, y0=900, y1=2000))
        self.fd = fond([(0, "2A0E08"), (.5, "8A3A16"), (.68, "FFB050"), (1, "3A140A")])
        self.pa, self.co, self.ta = C.miche(560), C.cornet(560), C.tasse(290)
        self.fl = C.Flammes(620, 300, 6, graine=3)
        r = np.random.default_rng(5)
        self.gr = [(r.uniform(-330, 330), r.uniform(0, 1), r.uniform(.6, 1.25), r.uniform(0, TAU), int(r.integers(0, 3))) for _ in range(46)]
        self.tg = [C.grain_cafe(R) for R in (34, 46, 58)]
        self.po = Poussieres(130, 4, (1, .85, .55), 2.5, 0, H, (6, -12))

    def cadre(self, t):
        T = self.tk
        k = 0 + doux((t - T[1] + .42) / .62) + doux((t - T[2] + .46) / .62)
        e = doux((t - self.t0 + .3) / max(T[0] - self.t0 - .1, .5))
        x = mix(self.xs[0] - 330, self.xs[0], e) + k * self.PAS + 26 * math.sin(t * .6)
        return x, mix(.80, .93, e) + .02 * math.sin(t * .5)

    def niche(self, img, k, X, z, t):
        """Contenu de la niche k, centrée en X, sol à y0."""
        y0 = self.SOL + (z - .93) * 300
        w = t - self.tk[k]
        on = .55 + .45 * pas(-.35, .05, w)
        halo(img, X, y0 - 330 * z, 420 * z, "FFB050", .75 * on)
        if k == 0:
            self.fl.poser(img, X, y0 - 40 * z, t, .75, z, .35)
            self.pa.poser(img, X, y0 - 6, z * (1 + .05 * rebond(sat((w + .1) / .5), 2)), teinte=tuple(np.float32((1, 1, 1)) * (.75 + .3 * on)))
            C.vapeur(img, X, y0 - 300 * z, 380 * z, 420 * z, t, .7 * on, 5, 4, "FFE8C8", 20)
        elif k == 1:
            b = rebond(sat((w + .15) / .5), 1.8)
            self.co.poser(img, X, y0 - 6 - 40 * z * (1 - b), z * (.94 + .06 * b), .03 * math.sin(t * 2), teinte=tuple(np.float32((1, 1, 1)) * (.8 + .25 * on)))
            C.vapeur(img, X, y0 - 520 * z, 300 * z, 320 * z, t, .55 * on, 4, 7, "FFE8C8", 18)
        else:
            for x, p, v, a, g in self.gr:                                            # pluie de grains derrière la tasse
                q = (t * .42 * v + p) % 1.0
                poser_libre(img, self.tg[g], X + x * z, y0 - 760 * z + 800 * z * q, z * .62, a + 3 * q * (1 if g else -1), .95 * min(q * 8, 1) * min((1 - q) * 9, 1), teinte=(.85, .82, .8))
            self.ta.poser(img, X, y0 - 4, z * 1.05)
            C.vapeur(img, X - 10, y0 - 270 * z, 200 * z, 420 * z, t, .95 * on, 4, 5, "FFF0D8", 22)

    def image(self, t):
        x, z = self.cadre(t)
        img = self.fd.copy()
        for k, xk in enumerate(self.xs):
            X = 540 + (xk - x) * z * .94
            if -420 < X < W + 420:
                self.niche(img, k, X, z, t)
        N.poser(img, self.mur, [[z, 0, 540 - x * z], [0, z, self.SOL + 10 - 1950 * z + (z - .93) * 300]], 1)
        for k, xk in enumerate(self.xs):
            X = 540 + (xk - x) * z
            if -420 < X < W + 420:
                halo(img, X, self.SOL - 390, 460, "FFC070", .24 + .22 * pas(-.3, .05, t - self.tk[k]))
        eclat(img, .78, .44)
        self.po.poser(img, Camera(x=x * .4), t, .9)
        return img

    def moments(self):
        return [self.t0 + .8, self.tk[0] + .25, self.tk[1] + .25, self.tk[2] + .5]

    def sons(self):
        return [(self.t0, "feu", dict(d=self.t1 - self.t0, g=.5))] + [(q - .25, "passage", dict(k=k)) for k, q in enumerate(self.tk)] + [(self.tk[2] + .1, "grains", dict(d=1.2))]


class ProchainOignon(PlanDeTravail):
    """Annonce : un oignon entier tourne lentement sur une planche, la nuit, dans la cuisine ; des larmes tombent autour de lui."""
    debut = "outro:debut-0.16"
    transition = ("fondu", .50)
    etalon, voile_st = "genese", "120C22"
    BOIS = ("7A4A3A", "3A1C22")

    def preparer(self):
        v = self.v
        self.ts = v("outro:sources")
        self.carton("outro:prochain", self.t1 + 1, ["Pourquoi l'oignon", "te fait *pleurer*"], etiquette="PROCHAIN ÉPISODE", taille=94, voile=.46, c_voile="120C22")
        self.cu, self.o = C.Cuisine("nuit", etagere_y=800), C.Oignon()
        r = np.random.default_rng(2)
        self.go = [(r.uniform(-500, 500), r.uniform(0, 1), r.uniform(.5, 1.2), r.uniform(14, 34), r.uniform(0, 1) < .5) for _ in range(38)]
        self.po = Poussieres(120, 5, (1, .85, .6), 2.4, 0, H, (5, -12))

    def larmes(self, img, t, devant):
        for x, p, v, R, d in self.go:
            if d == devant:
                q = (t * .34 * v + p) % 1.0
                poser_libre(img, C.larme(), 540 + x + 10 * math.sin(t * 1.2 + p * 9), 520 + 940 * q ** 1.3, R / 40 * (1.25 if devant else .8) * (.8 + .4 * q), 0, .92 * min(q * 6, 1) * min((1 - q) * 7, 1))

    def image(self, t):
        u, w = self.u(t), t - self.t0
        img = np.zeros((H, W, 3), np.float32)
        self.cu.poser(img, Camera(x=mix(-70, 70, u), y=mix(20, -20, u), z=mix(.02, .24, u)), t)
        cam = Cam3D((mix(1.1, -.9, u), mix(2.0, 1.55, u), mix(5.6, 4.6, u)), (0, .98, 0), 1500, 540, 915)
        self.table(img, cam, 0, .2, 1.0, 4.6, -3.9, 4.3)
        zb = profondeurs()
        y0 = self.planche(img, cam, zb, 1.9, 1.15)
        x, Y_, _ = cam.proj(np.array([[0, 1.1, 0]]))[0]
        halo(img, x, Y_, 560, "FFA860", .46 + .05 * math.sin(t * 3))
        self.larmes(img, t, False)
        ombre_sol(img, cam, 0, y0 + .004, 0, 1.25, .85, .75)
        self.o.rendre(img, cam, zb, (0, y0, 0), 1.0, .2 + .55 * w, lum=(1.10, 1.06, 1.04))
        self.larmes(img, t, True)
        eclat(img, .82, .40)
        self.po.poser(img, Camera(z=.15 * u), t, .9)
        return img

    def textes(self, img, t):
        a = pas(self.ts - .1, self.ts + .3, t)
        if a > .01:
            Y.assombrir(img, 60, 1130, 460, 1190, .40 * a, self.voile_st)
            Y.ecrire(img, "Sources en description", 120, 1172, "fin", 36, (.95, .93, .88), a, 1.0, .9)

    def sons(self):
        return [(self.t0, "jardin", dict(d=self.t1 - self.t0)), (self.t0 + .6, "goutte", {}), (self.t0 + 1.9, "goutte", {}), (self.t0 + 2.8, "larme", {}), (self.ts, "accord_doux", {})]


PLANS = [Plongeon, Gris, Saisie, Odeur, Duel, Surface, Plafond, Bain, Jus, Grimpe, Embrasement, Laboratoire, Rencontre, Centaines, Lente, Altitude, EnBas, Seche, Chauffe, Surcharge, Vitrines, ProchainOignon]

# (début, fin, accords, genre, niveau)
MUSIQUE = [("0", "hook:cest-0.06", ["Dm", "Bb", "Gm", "A7"], "tension", 1.0), ("hook:cest-0.06", "indice1:debut", ["Dm", "A7"], "ample", .9), ("indice1:debut", "indice2:debut", ["Dm", "F", "Gm", "A7"], "corde", 1.0),
           ("indice2:debut", "maillard:debut", ["Bb", "F", "C", "A7"], "elan", 1.0), ("maillard:debut", "seuil:debut", ["Dm", "Bb", "F", "C", "Gm", "A7"], "ample", 1.0), ("seuil:debut", "astuce:debut", ["Gm", "Dm", "Bb", "A7"], "calme", 1.0),
           ("astuce:debut", "bonus:debut", ["F", "C", "Dm", "Bb"], "elan", 1.0), ("bonus:debut", "outro:debut", ["Bb", "F", "C"], "ample", .9), ("outro:debut", "fin", ["Bb", "Dm"], "corde", 1.0)]
