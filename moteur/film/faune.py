# -*- coding: utf-8 -*-
"""Animaux en papier découpé, articulés : cycle de marche (4 pattes, cinématique inverse), vol, nage.
Unités : hauteur au garrot = 1, animal tourné vers la droite, y vers le haut ; cadre() convertit en pixels.
Aucune silhouette humaine dans ce module (règle de la série)."""
import math

import numpy as np

from .base import TAU, Dessin, decoupe, mix


def _ik(hx, hy, fx, fy, l1, l2, sens):
    """Articulation intermédiaire d'une patte (hanche -> pied), pliée du côté « sens »."""
    dx, dy = fx - hx, fy - hy
    d = min(math.hypot(dx, dy), (l1 + l2) * .9995)
    d = max(d, abs(l1 - l2) + 1e-3)
    a = math.atan2(dy, dx)
    c = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    b = math.acos(c) * sens
    return hx + math.cos(a + b) * l1, hy + math.sin(a + b) * l1


def _membre(d, pts, eps):
    """Patte effilée : suite de points et d'épaisseurs."""
    g, dr = [], []
    n = len(pts)
    for i in range(n):
        x, y = pts[i]
        x0, y0 = pts[max(i - 1, 0)]
        x1, y1 = pts[min(i + 1, n - 1)]
        tx, ty = x1 - x0, y1 - y0
        q = math.hypot(tx, ty) or 1
        nx, ny = -ty / q, tx / q
        g.append((x + nx * eps[i] / 2, y + ny * eps[i] / 2))
        dr.append((x - nx * eps[i] / 2, y - ny * eps[i] / 2))
    d.courbe(g + dr[::-1], True).plein()


def _pas(p, foulee, leve):
    """Trajectoire du pied (phase 0..1) : 62 % d'appui, 38 % de vol."""
    p %= 1.0
    if p < .62:
        return foulee * (.5 - p / .62), 0.0
    u = (p - .62) / .38
    s = u * u * (3 - 2 * u)
    return foulee * (-.5 + s), leve * math.sin(math.pi * u)


ESPECES = {
    "elephant": dict(
        L=(1.9, 1.35), foulee=.36, leve=.038, cycle=1.55,
        corps=[(-.60, .74), (-.55, .90), (-.38, .99), (-.12, .985), (.10, .99), (.30, 1.03), (.44, .98), (.50, .80), (.42, .55), (.22, .43),
               (-.08, .39), (-.34, .43), (-.52, .50), (-.62, .60)],
        tete=[(.36, 1.00), (.44, 1.11), (.56, 1.14), (.68, 1.08), (.75, .95), (.77, .80), (.80, .62), (.815, .42), (.79, .24), (.74, .12), (.70, .085),
              (.675, .115), (.715, .18), (.735, .28), (.735, .44), (.70, .60), (.64, .665), (.55, .66), (.44, .72)],
        pivot=(.42, .92), oreille=[(.47, 1.03), (.34, 1.05), (.235, .93), (.23, .76), (.31, .60), (.40, .63), (.47, .76), (.515, .92)],
        defense=[(.655, .665), (.73, .58), (.83, .575), (.74, .625), (.69, .70)], oeil=(.625, .91, .012),
        av=dict(h=(.28, .60), l=(.315, .315), ep=(.20, .150, .135, .160), sens=1), ar=dict(h=(-.40, .62), l=(.325, .325), ep=(.24, .165, .135, .158), sens=-1),
        ecart=.10, queue=[(-.60, .80), (-.68, .62), (-.67, .42), (-.69, .34)], qep=(.035, .022, .014, .035)),
    "cerf": dict(
        L=(1.9, 2.55), foulee=.46, leve=.13, cycle=1.05,
        corps=[(-.56, .84), (-.53, .97), (-.38, 1.02), (-.12, .98), (.12, .99), (.28, 1.05), (.42, 1.17), (.52, 1.36), (.555, 1.50), (.66, 1.47), (.655, 1.33),
               (.60, 1.12), (.53, .92), (.42, .76), (.20, .685), (-.08, .68), (-.30, .72), (-.48, .72)],
        tete=[(.535, 1.50), (.565, 1.60), (.655, 1.60), (.76, 1.52), (.875, 1.43), (.915, 1.385), (.89, 1.335), (.80, 1.335), (.70, 1.355), (.63, 1.34)],
        pivot=(.60, 1.45), oreille=[(.575, 1.58), (.50, 1.665), (.405, 1.70), (.455, 1.61), (.545, 1.54)], oeil=(.71, 1.50, .013), bois=True,
        av=dict(h=(.32, .82), l=(.40, .435), ep=(.155, .072, .046, .052), sens=1), ar=dict(h=(-.42, .86), l=(.43, .47), ep=(.215, .078, .046, .052), sens=-1),
        ecart=.07, queue=[(-.55, .95), (-.625, .90), (-.64, .81)], qep=(.05, .06, .02)),
    "lion": dict(
        L=(2.3, 1.62), foulee=.50, leve=.09, cycle=1.2,
        corps=[(-.72, .74), (-.67, .90), (-.50, .97), (-.22, .92), (.05, .92), (.28, 1.00), (.46, 1.00), (.60, .84), (.56, .62), (.38, .50), (.08, .47),
               (-.22, .51), (-.44, .54), (-.62, .58)],
        tete=[(.56, 1.08), (.66, 1.155), (.78, 1.13), (.865, 1.05), (.955, .985), (.985, .925), (.955, .865), (.88, .845), (.80, .80), (.68, .80), (.58, .88)],
        pivot=(.55, .95), criniere=(.56, .915, .335, .39), oreille=[(.625, 1.14), (.615, 1.225), (.675, 1.235), (.715, 1.155)], oeil=(.815, 1.03, .013),
        av=dict(h=(.36, .66), l=(.34, .345), ep=(.20, .125, .095, .125), sens=1), ar=dict(h=(-.54, .70), l=(.37, .385), ep=(.27, .135, .090, .125), sens=-1),
        ecart=.09, queue=[(-.70, .85), (-.88, .74), (-.99, .56), (-1.03, .40), (-.98, .31)], qep=(.055, .038, .030, .030, .11)),
    "girafe": dict(
        L=(1.75, 2.75), foulee=.42, leve=.10, cycle=1.35,
        corps=[(-.44, .84), (-.42, .95), (-.28, 1.02), (-.05, 1.09), (.12, 1.18), (.24, 1.36), (.36, 1.68), (.47, 2.02), (.555, 2.17), (.655, 2.13), (.605, 1.98),
               (.50, 1.64), (.40, 1.28), (.345, 1.03), (.26, .84), (.06, .75), (-.18, .74), (-.36, .76)],
        tete=[(.53, 2.16), (.555, 2.265), (.645, 2.28), (.75, 2.215), (.865, 2.115), (.895, 2.06), (.855, 2.02), (.76, 2.045), (.665, 2.05), (.59, 2.06)],
        pivot=(.58, 2.13), oreille=[(.565, 2.24), (.475, 2.30), (.41, 2.285), (.485, 2.225)], oeil=(.70, 2.175, .013), cornes=True, taches=True,
        av=dict(h=(.21, .92), l=(.46, .475), ep=(.165, .080, .055, .062), sens=1), ar=dict(h=(-.32, .93), l=(.465, .485), ep=(.205, .086, .055, .062), sens=-1),
        ecart=.06, queue=[(-.43, .92), (-.50, .74), (-.505, .56), (-.49, .47)], qep=(.032, .018, .014, .045)),
    "belier": dict(
        L=(1.9, 1.75), foulee=.34, leve=.08, cycle=.95,
        corps=[(-.58, .72), (-.57, .92), (-.42, 1.06), (-.15, 1.09), (.12, 1.07), (.32, 1.08), (.46, 1.00), (.50, .80), (.40, .56), (.15, .46), (-.15, .45),
               (-.42, .50), (-.56, .58)],
        tete=[(.44, 1.16), (.52, 1.27), (.64, 1.26), (.76, 1.12), (.835, .985), (.83, .92), (.755, .905), (.655, .945), (.55, .93), (.45, .97)],
        pivot=(.48, 1.05), oeil=(.665, 1.14, .014), corne_spirale=True, laine=True,
        av=dict(h=(.28, .60), l=(.30, .305), ep=(.15, .070, .055, .065), sens=1), ar=dict(h=(-.38, .62), l=(.31, .325), ep=(.19, .078, .055, .065), sens=-1),
        ecart=.08, queue=[(-.58, .88), (-.67, .78), (-.67, .66)], qep=(.09, .09, .04)),
    "chameau": dict(
        L=(2.3, 2.25), foulee=.50, leve=.10, cycle=1.45,
        corps=[(-.60, .86), (-.56, 1.00), (-.40, 1.08), (-.24, 1.24), (-.08, 1.38), (.06, 1.27), (.18, 1.10), (.34, 1.06), (.48, 1.02), (.62, 1.12), (.72, 1.34),
               (.76, 1.52), (.875, 1.49), (.855, 1.26), (.76, 1.00), (.60, .84), (.40, .76), (.12, .70), (-.18, .71), (-.44, .74)],
        tete=[(.745, 1.50), (.77, 1.615), (.87, 1.64), (.99, 1.59), (1.105, 1.52), (1.13, 1.45), (1.08, 1.405), (.97, 1.42), (.87, 1.42)],
        pivot=(.81, 1.50), oreille=[(.79, 1.61), (.755, 1.685), (.80, 1.69), (.84, 1.63)], oeil=(.925, 1.555, .013),
        av=dict(h=(.34, .86), l=(.42, .445), ep=(.17, .090, .060, .085), sens=1), ar=dict(h=(-.44, .90), l=(.445, .47), ep=(.23, .096, .060, .085), sens=-1),
        ecart=.07, queue=[(-.60, .95), (-.68, .78), (-.66, .62)], qep=(.035, .022, .045)),
}


def dessiner(d, espece, ech, x0, y0, phase=0.0, marche=1.0, tete=0.0, plan="tout", queue_ph=None):
    """Trace l'animal sur le Dessin. ech = pixels par unité (hauteur au garrot), (x0, y0) = sol sous le centre.
    phase : 0..1 du cycle ; marche 0..1 : amplitude (0 = debout) ; plan : « loin » (pattes du fond), « pres », « tout »,
    « detail » (oreille, œil, taches : à poser dans une autre teinte)."""
    e = ESPECES[espece]
    c = d.c
    c.save()
    c.translate(x0, y0)
    c.scale(ech, -ech)
    osc = .012 * marche * math.sin(TAU * phase * 2)
    fo = e["foulee"] * marche
    pattes = [("ar", 0.0, 1), ("av", .25, 1), ("ar", .5, 0), ("av", .75, 0)]          # (membre, déphasage, près ?)

    def patte(nom, dph, pres):
        m = e[nom]
        dx = 0 if pres else e["ecart"] * (.8 if nom == "av" else -.6)
        hx, hy = m["h"][0] + dx, m["h"][1] + osc
        px, py = _pas(phase + dph, fo, e["leve"] * marche)
        fx, fy = m["h"][0] + dx + px - (.02 if nom == "ar" else 0), py + .02
        l1, l2 = m["l"]
        if marche < .01:                                                     # debout : les quatre pattes se voient
            fx += (0 if nom == "av" else -.03) + (0 if pres else (.13 if nom == "av" else -.15))
            hx += 0 if pres else (.03 if nom == "av" else -.02)
        gx, gy = _ik(hx, hy, fx, fy, l1, l2, m["sens"])
        ep = m["ep"]
        _membre(d, [(hx, hy + ep[0] * .30), (hx, hy), (mix(hx, gx, .55), mix(hy, gy, .55)), (gx, gy), (mix(gx, fx, .5), mix(gy, fy, .5)), (fx, fy + .02), (fx + .008, -.005 + py)],
                [ep[0] * .8, ep[0], mix(ep[0], ep[1], .62), ep[1], ep[2] * 1.06, ep[2], ep[3]])
        d.courbe([(fx - ep[3] * .5, py - .006), (fx - ep[3] * .36, py + ep[3] * .62), (fx + ep[3] * .30, py + ep[3] * .58), (fx + ep[3] * .78, py + .002)], True).plein()

    if plan in ("loin", "tout"):
        for nom, dph, pres in pattes:
            if not pres:
                patte(nom, dph, pres)
    if plan in ("pres", "tout"):
        c.save()
        c.translate(0, osc)
        d.courbe(e["corps"], True).plein()
        if e.get("laine"):
            r = np.random.default_rng(3)
            cp = np.array(e["corps"])
            for i in range(len(cp)):
                for u in np.linspace(0, 1, 4)[:-1]:
                    q = cp[i] * (1 - u) + cp[(i + 1) % len(cp)] * u
                    if q[1] > .5:
                        d.rond(q[0] * .97, q[1] * .985, r.uniform(.055, .085)).plein()
        q = e["queue"]
        bal = .10 * math.sin(TAU * (phase if queue_ph is None else queue_ph))
        _membre(d, [(x + bal * (i / (len(q) - 1)) ** 1.5, y) for i, (x, y) in enumerate(q)], e["qep"])
        c.restore()
        for nom, dph, pres in pattes:
            if pres:
                patte(nom, dph, pres)
    if plan in ("pres", "tout", "detail"):
        c.save()
        px, py = e["pivot"]
        c.translate(px, py + osc * 1.4)
        c.rotate(tete + .035 * marche * math.sin(TAU * phase * 2 + .8))
        c.translate(-px, -py)
        if plan != "detail":
            if e.get("criniere"):
                mx, my, rx, ry = e["criniere"]
                r = np.random.default_rng(5)
                n = 46
                pts = []
                for k in range(n):
                    a = TAU * k / n
                    f = (1.0 if k % 2 else .90) * r.uniform(.96, 1.05)
                    pts.append((mx + rx * f * math.cos(a - .10 * (k % 2)), my + ry * f * math.sin(a - .10 * (k % 2))))
                d.courbe(pts, True).plein()
            d.courbe(e["tete"], True).plein()
            if e.get("oreille") and espece != "elephant":
                d.courbe(e["oreille"], True).plein()
            if e.get("defense"):
                d.courbe(e["defense"], True).plein()
            if e.get("cornes"):
                for x in (.575, .625):
                    c.set_line_width(.026)
                    c.move_to(x, 2.25)
                    c.line_to(x - .02, 2.37)
                    c.stroke()
                    d.rond(x - .02, 2.375, .020).plein()
            if e.get("bois"):
                for dx, ec in ((0, 1.0), (.055, .93)):
                    P = [(.60 + dx, 1.58), (.55 + dx, 1.74), (.47 + dx, 1.90), (.47 + dx, 2.08), (.56 + dx, 2.24), (.66 + dx, 2.33)]
                    _membre(d, P, [.045, .042, .038, .034, .026, .010])
                    for (x, y), (u, v) in (((.565, 1.69), (.72, 1.79)), ((.49, 1.86), (.645, 1.98)), ((.465, 2.02), (.35, 2.17)), ((.50, 2.15), (.44, 2.33))):
                        _membre(d, [(x + dx, y), (mix(x, u, .55) + dx, mix(y, v, .40)), (u + dx, v * ec + (1 - ec) * y)], [.034, .026, .008])
            if e.get("corne_spirale"):
                pts = []
                for k in range(26):
                    a = 1.9 + k * .235
                    q = .175 * (1 - k * .024)
                    pts.append((.545 + math.cos(a) * q - .02, 1.14 + math.sin(a) * q))
                _membre(d, pts, [.085 * (1 - k * .030) for k in range(26)])
        else:
            ox, oy, r0 = e["oeil"]
            d.rond(ox, oy, r0 * 1.15).plein()
            if e.get("oreille"):
                c.set_line_width(.012)
                d.courbe(e["oreille"], True).c.stroke()
            if e.get("defense"):
                d.courbe(e["defense"], True).plein()
            if e.get("corne_spirale"):
                pts = [(.525 + math.cos(1.9 + k * .235) * .175 * (1 - k * .024), 1.14 + math.sin(1.9 + k * .235) * .175 * (1 - k * .024)) for k in range(26)]
                c.set_line_width(.012)
                d.courbe(pts).c.stroke()
        c.restore()
        if plan == "detail" and e.get("taches"):
            r = np.random.default_rng(8)
            c.save()
            c.translate(0, osc)
            d.courbe([(x * .985, y) for x, y in e["corps"]], True)
            c.clip()
            for _ in range(170):
                x, y = r.uniform(-.46, .66), r.uniform(.74, 2.2)
                n = 6
                q = r.uniform(.028, .050)
                a0 = r.uniform(0, TAU)
                d.ligne([(x + q * r.uniform(.75, 1.2) * math.cos(a0 + TAU * k / n), y + q * r.uniform(.75, 1.2) * math.sin(a0 + TAU * k / n)) for k in range(n)], True).plein()
            c.restore()
    c.restore()


class Animal:
    """Animal préparé en papier découpé : cycle de marche en n images."""

    def __init__(self, espece, taille, c_haut, c_bas, bord=("FFD9A0", .6, 2.5), fond=None, n=22, detail=("FFE3B0", .30), marche=1.0, lum=None, tete=0.0,
                 ombre=(0, 4, 8, .30)):
        from .base import col
        e = ESPECES[espece]
        self.cycle, self.taille = e["cycle"], taille
        self.vitesse = e["foulee"] * taille / (.62 * e["cycle"])          # px/s pour que les pieds ne glissent pas
        w, h = int(e["L"][0] * taille) + 60, int(e["L"][1] * taille) + 60
        self.w, self.h = w, h
        x0, y0 = w * (.5 if espece not in ("girafe", "cerf", "elephant") else .42), h - 26
        self.ax, self.ay = x0 / w, y0 / h
        self.im = []
        c_loin = [mix(col(c_haut) * .82, col(fond), .10), mix(col(c_bas) * .82, col(fond), .10)] if fond is not None else [col(c_haut) * .72, col(c_bas) * .72]
        for k in range(n if marche > 0 else 1):
            ph = k / n
            a = Dessin(w, h)
            dessiner(a, espece, taille, x0, y0, ph, marche, tete, "loin")
            tl = decoupe(a.alpha(), *c_loin, grain=.03, relief=.05, ombre=None, y0=0, y1=h)
            b = Dessin(w, h)
            dessiner(b, espece, taille, x0, y0, ph, marche, tete, "pres")
            tp = decoupe(b.alpha(), c_haut, c_bas, lum=lum, bord=bord, ombre=ombre, grain=.045, y0=0, y1=h)
            im = _sur(tl, tp)
            if detail:
                q = Dessin(w, h)
                dessiner(q, espece, taille, x0, y0, ph, marche, tete, "detail")
                im = _sur(im, decoupe(q.alpha() * detail[1], detail[0], grain=0, relief=0, ombre=None))
            self.im.append(im)

    def texture(self, t, ph0=0.0, vit=1.0):
        n = len(self.im)
        return self.im[int((t * vit / self.cycle + ph0) * n) % n]


def _sur(a, b):
    """Compose deux textures prémultipliées (b sur a)."""
    fa, fb = a.astype(np.float32), b.astype(np.float32)
    return np.clip(fb + fa * (1 - fb[..., 3:4] / 255) + .5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- oiseaux et poissons
def oiseau(d, x, y, s, phase, genre="grue", a=0.0):
    """Oiseau en vol vers la droite, envergure ≈ 2 s. phase 0..1 du battement."""
    c = d.c
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    b = math.sin(TAU * phase)
    k = b * .85 + .10
    c.translate(0, .06 * b)
    if genre == "grue":
        d.courbe([(-.42, .02), (-.20, -.055), (.10, -.07), (.34, -.03), (.62, -.035), (.80, -.02), (.98, .005), (.80, .012), (.60, .012), (.34, .045), (.10, .075), (-.18, .055)], True).plein()
        c.set_line_width(.022)
        c.move_to(-.38, .02)
        c.line_to(-.86, .05 + .02 * b)
        c.stroke()
    elif genre == "colombe":
        d.courbe([(-.34, .0), (-.10, -.09), (.18, -.10), (.34, -.08), (.44, -.02), (.33, .02), (.16, .09), (-.10, .08)], True).plein()
        d.courbe([(-.28, -.02), (-.66, -.11), (-.70, .0), (-.64, .10), (-.28, .05)], True).plein()
    else:                                                                                  # hirondelle, corbeau
        d.courbe([(-.40, .0), (-.10, -.06), (.22, -.06), (.44, .0), (.20, .06), (-.10, .06)], True).plein()
        d.courbe([(-.34, -.01), (-.62, -.07), (-.60, .0), (-.62, .08), (-.34, .03)], True).plein()
    for dx, e, q in ((.13, .84, .92), (0.0, 1.0, 1.0)):                                     # aile du fond, puis aile proche
        kk = k * q
        ep = .055 * (1 - min(abs(kk), 1) * .6)
        P = [(.25 + dx, -.02), (.20 + dx + .05 * abs(kk), -.42 * kk * e - ep), (.02 + dx, -.80 * kk * e - ep * .8), (-.30 + dx, -1.06 * kk * e),
             (-.27 + dx, -.86 * kk * e + ep), (-.36 + dx, -.76 * kk * e + ep), (-.28 + dx, -.62 * kk * e + ep), (-.35 + dx, -.50 * kk * e + ep),
             (-.25 + dx, -.36 * kk * e + ep), (-.26 + dx, -.20 * kk * e + ep), (-.16 + dx, .03)]
        d.courbe(P, True, .55).plein()
    c.restore()


def poisson(d, x, y, s, a=0.0, onde=0.0, genre="simple"):
    """Poisson (nageoires, queue) de longueur ≈ 2 s, orienté selon a, corps ondulant."""
    c = d.c
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(s, s)
    n = 18

    def axe(u):
        return 1 - 1.75 * u, .10 * math.sin(onde + u * 3.4) * u
    hh = [.30 * math.sin(math.pi * min(u ** .72, 1)) + .035 * u for u in np.linspace(0, 1, n)]
    g = [(axe(u)[0], axe(u)[1] - h) for u, h in zip(np.linspace(0, 1, n), hh)]
    b = [(axe(u)[0], axe(u)[1] + h * .92) for u, h in zip(np.linspace(0, 1, n), hh)]
    d.courbe(g + b[::-1], True).plein()
    qx, qy = axe(1)
    w = .16 * math.sin(onde + 3.9)
    d.courbe([(qx + .06, qy - .03), (qx - .22, qy - .30 + w), (qx - .34, qy - .33 + w), (qx - .22, qy + w * .8), (qx - .34, qy + .33 + w), (qx - .22, qy + .30 + w), (qx + .06, qy + .03)], True).plein()
    d.courbe([(.35, -.27), (.10, -.52), (-.25, -.44), (-.18, -.24)], True).plein()
    d.courbe([(.30, .22), (.08, .48), (-.06, .44), (.05, .24)], True).plein()
    c.restore()


class Vol:
    """Oiseau préparé : n images de battement."""

    def __init__(self, s, c_haut, c_bas=None, genre="grue", n=20, bord=("FFE8C0", .5, 2), ombre=None, vitesse=1.6):
        self.im, self.v = [], vitesse
        w = int(s * 2.4) + 20
        for k in range(n):
            d = Dessin(w, w)
            oiseau(d, w / 2, w / 2, s, k / n, genre)
            self.im.append(decoupe(d.alpha(), c_haut, c_bas or c_haut, bord=bord, ombre=ombre, grain=.03, relief=.05))

    def texture(self, t, ph=0.0):
        return self.im[int((t * self.v + ph) * len(self.im)) % len(self.im)]
