# -*- coding: utf-8 -*-
"""Bande-son du film : ambiances et bruitages calés sur les plans (Plan.sons()), musique orchestrale synthétisée par
sections, voix au premier plan. Tout est calculé ici : aucune musique ni aucun son sous droits.

Un bruitage = (instant, nom, paramètres). Noms disponibles : les clés de BRUITS (voir FILM.md)."""
import json
import math
import os

import numpy as np
from scipy import signal

from . import echantillons as E
from . import orchestre as OR
from vf import loudness as LN
from vf import sound as S
from vf import voix as V

SR = S.SR
TAU = 2 * np.pi


def tl(d):
    return np.arange(max(int(round(d * SR)), 1)) / SR


def bp(x, a, b, o=2):
    return signal.sosfilt(signal.butter(o, (a, b), "bandpass", fs=SR, output="sos"), x, axis=0)


def lp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, "lowpass", fs=SR, output="sos"), x, axis=0)


def hp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, "highpass", fs=SR, output="sos"), x, axis=0)


def norme(x):
    return x / (np.abs(x).max() + 1e-9)


def glisse(d, f0, f1, env, r, larg=.42, p=1.0):
    """Souffle dont la bande glisse de f0 à f1 (banc de filtres), stéréo."""
    x = tl(d)
    n = len(x)
    fc = np.log(f0) + (np.log(f1) - np.log(f0)) * (x / d) ** p
    a, b = np.log(min(f0, f1)) - .5, np.log(max(f0, f1)) + .5
    c = np.linspace(a, b, max(int((b - a) / .42), 3))
    out = np.zeros((n, 2))
    for q in c:
        f = float(np.exp(q))
        nz = r.standard_normal((n, 2))
        w = np.exp(-((fc - q) / larg) ** 2)
        out += bp(nz, max(f * .82, 25), min(f * 1.22, 20000)) * w[:, None] * (1 / math.sqrt(f * .4)) * 30
    return out * env(x / d)[:, None]


def cloche_env(pk=.5, a=2.0, b=1.6):
    return lambda u: np.where(u < pk, (u / pk) ** a, np.clip((1 - u) / (1 - pk), 0, 1) ** b)


def pluck(m, d=1.8, br=.5, r=None):
    """Corde pincée douce (partiels amortis)."""
    f = float(S.midi(m))
    x = tl(d)
    o = np.zeros(len(x))
    for k in range(1, 9):
        if f * k > 9000:
            break
        o += np.sin(TAU * f * k * (1 + .0004 * k * k) * x + k) * np.exp(-x * (1.6 + 1.5 * k * (1.2 - br))) / k ** (1.5 - .5 * br)
    return o * np.clip(x / .003, 0, 1)


def metal(m, d=3.0, part=((1, 1, 1.0), (2.0, .55, .7), (3.01, .35, .5), (4.17, .22, .32), (5.43, .16, .22), (6.8, .10, .15))):
    f = float(S.midi(m))
    x = tl(d)
    return sum(a * np.sin(TAU * f * q * x + q) * np.exp(-x / (d * .33 * t)) for q, a, t in part) * np.clip(x / .002, 0, 1)


def coup(d=1.2, f0=44, chute=70, dec=.32):
    x = tl(d)
    s = np.tanh(1.8 * np.sin(TAU * np.cumsum(f0 + chute * np.exp(-x / .05)) / SR))
    return s * np.exp(-x / dec) * np.clip(x / .002, 0, 1)


def choeur(notes, d, att=.5, rel=1.0, br=1.0, seed=1):
    """Nappe vocale « a » : dents de scie désaccordées à travers trois formants."""
    r = np.random.default_rng(seed)
    x = tl(d)
    out = np.zeros((len(x), 2))
    for m in notes:
        f = float(S.midi(m))
        for v in range(4):
            vib = 1 + .0035 * np.sin(TAU * r.uniform(4.3, 5.6) * x + r.uniform(0, 6)) + r.normal(0, .0022)
            ph = TAU * np.cumsum(f * vib) / SR + r.uniform(0, 6)
            s = sum(np.sin(k * ph) / k for k in range(1, 15) if k * f < 6000)
            p = r.uniform(.15, .85)
            out[:, 0] += s * math.cos(p * math.pi / 2)
            out[:, 1] += s * math.sin(p * math.pi / 2)
    y = bp(out, 560, 880) * 1.0 + bp(out, 1000, 1350) * .6 * br + bp(out, 2500, 3200) * .30 * br + lp(out, 420) * .55
    env = np.clip(x / att, 0, 1) ** 1.4 * np.clip((d - x) / rel, 0, 1) ** 1.4
    return norme(y) * env[:, None]


def cordes(notes, d, att=.8, rel=1.2, coup_=1500, seed=2, trem=0.0):
    """Section de cordes : scies désaccordées, léger vibrato, filtre doux."""
    r = np.random.default_rng(seed)
    x = tl(d)
    out = np.zeros((len(x), 2))
    for i, m in enumerate(notes):
        f = float(S.midi(m))
        for v in range(5):
            vib = 1 + .0026 * np.sin(TAU * r.uniform(4.6, 6.1) * x + r.uniform(0, 6)) * np.clip(x / 1.2, 0, 1) + r.normal(0, .0028)
            ph = np.cumsum(f * vib) / SR + r.uniform(0, 1)
            nh = max(int(min(5200, coup_ * 4) / f), 2)
            s = sum(np.sin(TAU * k * ph) / k * 1 / math.sqrt(1 + (k * f / coup_) ** 4) for k in range(1, min(nh, 22) + 1))
            p = np.clip(.5 + (i - len(notes) / 2) * .10 + r.normal(0, .16), .05, .95)
            out[:, 0] += s * math.cos(p * math.pi / 2)
            out[:, 1] += s * math.sin(p * math.pi / 2)
    if trem:
        out *= (1 - trem * .5 * (1 + np.sin(TAU * 7.5 * x)))[:, None]
    env = np.clip(x / att, 0, 1) ** 1.3 * np.clip((d - x) / rel, 0, 1) ** 1.3
    return out / (len(notes) * 5) * env[:, None]


# ---------------------------------------------------------------- bruitages : f(params, r) -> [(signal, décalage, gain, pan, réverb), …]
def _env_long(n, a=.5, b=.8):
    x = np.arange(n) / SR
    return np.clip(x / a, 0, 1) * np.clip((n / SR - x) / b, 0, 1)


def b_mer(p, r, houle=.16, br=.55):
    d = p.get("d", 3.0)
    n = len(tl(d))
    x = tl(d)
    o = np.zeros((n, 2))
    for c in range(2):
        w = r.standard_normal(n)
        h = .55 + .45 * np.sin(TAU * houle * x + c * .9 + 1) * np.sin(TAU * houle * .37 * x + 2)
        o[:, c] = lp(w, 420) * 2.2 * h + bp(w, 500, 2600) * br * h ** 2
    return [(o * _env_long(n)[:, None], 0, .16, 0, .15)]


def b_vent(p, r, g=.13):
    d = p.get("d", 3.0)
    x = tl(d)
    n = len(x)
    o = np.zeros((n, 2))
    for c in range(2):
        w = r.standard_normal(n)
        a = .5 + .5 * np.sin(TAU * .21 * x + c * 1.4 + r.uniform(0, 5)) * np.sin(TAU * .13 * x + 1)
        o[:, c] = bp(w, 180, 520) * (1.2 - a) * 1.6 + bp(w, 450, 1300) * a
    return [(o * _env_long(n)[:, None], 0, g, 0, .25)]


def pepiement(r):
    d = r.uniform(.05, .11)
    x = tl(d)
    f = r.uniform(2600, 4300) * (1 + r.uniform(-.3, .35) * x / d + .16 * np.sin(TAU * r.uniform(18, 34) * x))
    return np.sin(TAU * np.cumsum(f) / SR) * np.sin(np.pi * x / d) ** 2


def b_oiseaux(p, r, dens=2.2, g=.035):
    out, t = [], r.uniform(.05, .3)
    while t < p.get("d", 3) - .3:
        pan = r.uniform(-.8, .8)
        for j in range(int(r.integers(2, 6))):
            out.append((pepiement(r), t + j * r.uniform(.09, .15), g * r.uniform(.5, 1), pan, .5))
        t += r.exponential(1 / dens) + .25
    return out


def b_grillons(p, r):
    d = p.get("d", 4)
    x = tl(d)
    o = np.zeros((len(x), 2))
    for k in range(4):
        f, q, ph = r.uniform(3900, 4900), r.uniform(1.6, 2.6), r.uniform(0, 1)
        tr = np.clip(np.sin(TAU * 32 * x + k), 0, 1) ** 2 * (((x * q + ph) % 1) < .42)
        s = np.sin(TAU * f * x) * lp(tr, 90) * r.uniform(.4, 1)
        a = r.uniform(.1, .9)
        o[:, 0] += s * a
        o[:, 1] += s * (1 - a)
    return [(o * _env_long(len(x), .8, .8)[:, None], 0, .022, 0, .25)]


def b_page(r, d=.34, g=.16):
    x = tl(d)
    n = r.standard_normal((len(x), 2))
    cr = np.abs(lp(r.standard_normal(len(x)), 60)) * 9
    e = np.sin(np.pi * (x / d) ** .7) ** 1.6
    return (bp(n, 900, 6200) * (e * (.35 + cr))[:, None], g)


def f_pages(p, r):
    out, t, d = [], 0.0, p.get("d", 1.2)
    while t < d:
        s, g = b_page(r, r.uniform(.22, .40))
        out.append((s, t, g * r.uniform(.6, 1), r.uniform(-.4, .4), .18))
        t += r.uniform(.13, .22)
    return out


def f_calame(p, r):
    d = p.get("d", .5)
    x = tl(d)
    w = r.standard_normal(len(x))
    m = np.clip(.35 + lp(r.standard_normal(len(x)), 14) * 5, 0, 1.6)
    s = (bp(w, 2600, 7200) * .8 + bp(w, 900, 1700) * .5) * m * np.sin(np.pi * np.clip(x / d, 0, 1)) ** .35
    return [(s, 0, .085, .3, .12)]


def f_medaillon(p, r):
    g = (62, 65, 67, 69, 72, 74, 77, 79)
    m = g[p.get("k", 0) % 8]
    return [(pluck(m, 2.2, .7), 0, .15, .5 * math.sin(p.get("k", 0) * 1.7), .55), (metal(m + 24, 2.2), 0, .020, 0, .8), (coup(.5, 58, 40, .12), 0, .10, 0, .1)]


def f_perle(p, r):
    m = (62, 64, 66, 69, 71, 74, 78)[p.get("k", 0) % 7]
    return [(pluck(m + 12, 1.8, .9), 0, .12, -.3 + .1 * p.get("k", 0), .5), (metal(m + 24, 2.0), .005, .018, 0, .8)]


def f_pierre(p, r):
    x = tl(.22)
    c = bp(r.standard_normal(len(x)), 700, 3800) * np.exp(-x / .012)
    return [(coup(.6, 62, 60, .10), 0, .30, 0, .15), (c, 0, .32, .3 * math.sin(p.get("k", 0)), .35), (pluck((62, 66, 69, 71, 74, 78)[p.get("k", 0) % 6], 1.8, .6), 0, .09, 0, .5)]


def f_lumiere(p, r):
    d = 3.6
    o = choeur((62, 66, 69, 74, 78, 81), d, .05, 2.6, 1.3, 5)
    x = tl(1.6)
    imp = lp(r.standard_normal((len(x), 2)), 2400) * np.exp(-x / .22)[:, None]
    return [(coup(2.2, 36, 110, .62), 0, .95, 0, .15), (o, 0, .34, 0, .5), (imp, 0, .28, 0, .3), (glisse(2.4, 7000, 900, lambda u: np.exp(-u * 3.2), r), 0, .10, 0, .4),
            (cordes((50, 57, 62, 66, 69, 74), 3.8, .04, 2.6, 2600, 7), 0, 1.3, 0, .4)] + [(metal(m, 3.2), .03 * i, .030, .5 * (-1) ** i, .9) for i, m in enumerate((86, 90, 93, 98))]


def f_accord(p, r, g=1.0, n=(50, 57, 62, 66, 69, 74)):
    return [(coup(1.4, 42, 70, .36), 0, .46 * g, 0, .12), (cordes(n, 2.8, .05, 2.0, 1900, 9), 0, .85 * g, 0, .45)] + [(metal(m, 2.8), .02 * i, .026 * g, .4 * (-1) ** i, .9) for i, m in enumerate((86, 93))]


def f_arcs(p, r):
    out = []
    for k in range(p.get("n", 7)):
        t = k * p.get("pas", .12)
        out += [(pluck((62, 64, 66, 69, 71, 74, 78)[k % 7] + 12, 2.2, .9), t, .095, -.5 + .16 * k, .7), (glisse(.5, 500 + 160 * k, 1600 + 420 * k, cloche_env(.35), r), t, .035, 0, .4)]
    return out


def f_pas_lourds(p, r):
    out, t = [], .0
    while t < p.get("d", 1.6):
        x = tl(.25)
        out.append((coup(.5, 48, 30, .10), t, .20 * r.uniform(.7, 1), r.uniform(-.2, .3), .12))
        out.append((bp(r.standard_normal(len(x)), 500, 2600) * np.exp(-x / .05), t + .02, .035, r.uniform(-.3, .4), .15))
        t += r.uniform(.30, .40)
    return out


def f_pas_sable(p, r):
    x = tl(.20)
    s = bp(r.standard_normal(len(x)), 700, 4200) * np.exp(-x / .045) * np.clip(x / .006, 0, 1)
    return [(s, 0, .12, -.35 if p.get("k", 0) % 2 else .35, .12), (coup(.3, 70, 20, .05), 0, .07, 0, .05)]


def f_roue(p, r):
    """Roue qui ralentit : crans de plus en plus espacés."""
    d, out, t, k = p.get("d", 2.4), [], 0.0, 0
    while t < d - .05:
        u = 1 - t / d
        x = tl(.10)
        out.append((bp(r.standard_normal(len(x)), 1100, 3600) * np.exp(-x / .010) + .5 * np.sin(TAU * 420 * x) * np.exp(-x / .018), t, .085, .2, .25))
        t += .10 + .34 * (1 - u) ** 2.0
        k += 1
    return out


def b_pluie(p, r):
    d = p.get("d", 3.0)
    n = len(tl(d))
    o = np.stack([hp(r.standard_normal(n), 1800) * .5 + bp(r.standard_normal(n), 400, 1600) * .5 for _ in range(2)], 1)
    out = [(o * _env_long(n, .6, .6)[:, None], 0, .060, 0, .15)]
    for _ in range(int(d * 16)):                                                    # gouttes proches
        x = tl(.03)
        out.append((np.sin(TAU * r.uniform(1400, 3600) * x) * np.exp(-x / .005), float(r.uniform(0, d - .1)), .020, float(r.uniform(-.9, .9)), .3))
    return out


def b_feu(p, r):
    d = p.get("d", 3.0)
    n = len(tl(d))
    m = np.clip(.6 + lp(r.standard_normal(n), 5) * 14, .2, 1.4)
    o = np.stack([lp(r.standard_normal(n), 340) * 2.2 + bp(r.standard_normal(n), 500, 1500) * .35 for _ in range(2)], 1) * m[:, None]
    out = [(o * _env_long(n, .4, .5)[:, None], 0, .11, 0, .1)]
    for _ in range(int(d * 9)):                                                     # crépitements
        x = tl(.02)
        out.append((hp(r.standard_normal(len(x)), 1500) * np.exp(-x / .003), float(r.uniform(0, d - .1)), float(r.uniform(.04, .13)), float(r.uniform(-.6, .6)), .2))
    return out


def f_tonnerre(p, r):
    x = tl(3.2)
    o = np.stack([lp(r.standard_normal(len(x)), 150) * 6 * np.exp(-x / .9) * (.6 + .4 * np.sin(TAU * 2.3 * x + c)) for c in (0, 1.4)], 1)
    c = tl(.35)
    return [(o, .05, .20, 0, .35), (bp(r.standard_normal((len(c), 2)), 500, 5200) * np.exp(-c / .05)[:, None], 0, .16, 0, .4), (coup(1.4, 34, 60, .42), .02, .50, 0, .15)]


def f_marteau(p, r):
    out = []
    for k in range(p.get("n", 4)):
        x = tl(.14)
        s = np.sin(TAU * 310 * x) * np.exp(-x / .020) + .6 * np.sin(TAU * 742 * x) * np.exp(-x / .010) + bp(r.standard_normal(len(x)), 900, 3400) * np.exp(-x / .008)
        out.append((s, k * p.get("pas", .34), .17, .35 * (-1) ** k, .35))
    return out


def f_trompe(p, r):
    d = p.get("d", 1.8)
    x = tl(d)
    f = 146.8 * (1 + .498 * pas_(x, .28, .34)) * (1 + .004 * np.sin(TAU * 5.2 * x))
    ph = TAU * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k ** 1.15 for k in range(1, 12)) + .10 * bp(r.standard_normal(len(x)), 300, 1800)
    return [(lp(s, 1500) * np.clip(x / .06, 0, 1) * np.clip((d - x) / .5, 0, 1), 0, .085, 0, .7)]


def pas_(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def f_mecanique(p, r):
    d, out = p.get("d", 3.5), []
    for k in range(int(d / .25)):
        x = tl(.06)
        s = np.sin(TAU * (2100 if k % 4 == 0 else 1500) * x) * np.exp(-x / .008) + bp(r.standard_normal(len(x)), 2500, 6000) * np.exp(-x / .004) * .4
        out.append((s, k * .25, .035 if k % 4 else .055, .35 * (-1) ** k, .30))
    return out


BRUITS = {
    "ouverture": lambda p, r: [(coup(2.0, 38, 90, .55), 0, .62, 0, .12), (glisse(1.6, 5200, 700, lambda u: np.exp(-u * 3), r), 0, .06, 0, .4)] + [(metal(m, 3.0), .02, .028, 0, .9) for m in (74, 81, 86)],
    "nuit": lambda p, r: b_vent(p, r, .045),
    "lampes": lambda p, r: [(metal((74, 78, 81, 86, 90, 93)[k % 6], 2.2), k * p.get("pas", .08), .050, -.6 + .24 * k, .8) for k in range(p.get("n", 6))]
    + [(pluck((62, 66, 69, 74, 78, 81)[k % 6], 1.6, .8), k * p.get("pas", .08), .07, .3, .5) for k in range(p.get("n", 6))],
    "fracture": lambda p, r: [(coup(1.2, 46, 80, .26), 0, .42, 0, .12), (glisse(.8, 2600, 500, cloche_env(.12), r), 0, .10, 0, .3), (metal(69, 2.4), 0, .025, 0, .7)],
    "pages": f_pages,
    "souffle": lambda p, r: [(glisse(1.0, 350, 3800, cloche_env(.62), r), -.35, .11, 0, .3)],
    "souffle_doux": lambda p, r: [(glisse(1.7, 300, 1700, cloche_env(.45), r), -.2, .055, 0, .5), (metal(86, 2.6), .1, .018, 0, .9)],
    "parchemin": lambda p, r: [(b_page(r, .7)[0], 0, .16, .2, .2), (b_page(r, .5)[0], .25, .10, -.2, .2)],
    "fil": lambda p, r: [(glisse(p.get("d", 1.4), 900, 4200, cloche_env(.75, 1.2), r), 0, .035, 0, .5)] + [(pluck(m, 1.6, .9), p.get("d", 1.4) * k / 7, .07, -.6 + .2 * k, .5) for k, m in enumerate((62, 64, 66, 69, 71, 74, 78))],
    "perle": f_perle, "medaillon": f_medaillon, "pierre": f_pierre, "lumiere": f_lumiere, "accord": f_accord,
    "accord_doux": lambda p, r: f_accord(p, r, .55),
    "impact_doux": lambda p, r: [(coup(1.2, 44, 60, .30), 0, .40, 0, .12), (glisse(.7, 2400, 500, cloche_env(.08), r), 0, .06, 0, .3)],
    "etoile": lambda p, r: [(glisse(.9, 500, 5200, cloche_env(.55), r), -.35, .10, 0, .4)] + [(metal(m, 2.6), .04 * i, .030, .5 * (-1) ** i, .9) for i, m in enumerate((74, 81, 86, 93))],
    "etoiles": lambda p, r: [(metal(int(r.choice((86, 90, 93, 98, 102))), 1.8), float(r.uniform(0, p.get("d", 1.2))), .016, float(r.uniform(-.8, .8)), .9) for _ in range(14)],
    "carillon": lambda p, r: [(metal(m, 3.0), .16 * i, .032, .3 * (-1) ** i, .8) for i, m in enumerate((74, 81))],
    "mer_nuit": lambda p, r: b_mer(p, r), "vent": lambda p, r: b_vent(p, r),
    "montee": lambda p, r: [(glisse(p.get("d", 1.0), 220, 5200, lambda u: u ** 2.4, r), 0, .16, 0, .3), (cordes((50, 57, 62), p.get("d", 1.0) + .05, p.get("d", 1.0) * .9, .04, 1800, 3, .5), 0, .55, 0, .2)],
    "terre": lambda p, r: [(lp(r.standard_normal((len(tl(1.5)), 2)), 130) * 9 * np.sin(np.pi * tl(1.5) / 1.5)[:, None], 0, .16, 0, .1), (coup(.8, 40, 30, .30), .30, .22, 0, .1), (glisse(1.0, 260, 1500, cloche_env(.5), r), 0, .06, 0, .2)],
    "savane": lambda p, r: b_vent(p, r, .06) + b_oiseaux(p, r, 2.6, .035), "pas_lourds": f_pas_lourds, "pas_sable": f_pas_sable,
    "lac": lambda p, r: [(s, a, g * .55, q, v) for s, a, g, q, v in b_mer(p, r, .22, .25)] + b_oiseaux(p, r, 1.0, .028),
    "cloche": lambda p, r: [(metal(62, 5.0, ((1, 1, 1), (2.0, .6, .8), (2.76, .5, .7), (4.1, .3, .4), (5.4, .2, .3))), 0, .085, 0, .7), (metal(74, 4.0), 0, .035, 0, .8)],
    "trace": lambda p, r: [(glisse(p.get("d", 1.6), 1500, 5200, cloche_env(.6, 1), r), 0, .030, 0, .5)] + [(pluck((62, 65, 69, 72, 74, 77, 81, 84)[k % 8], 1.4, 1.0), p.get("d", 1.6) * k / 12, .055, math.sin(k * 2.1) * .7, .6) for k in range(12)],
    "porte": lambda p, r: [(lp(r.standard_normal((len(tl(1.4)), 2)), 160) * 8 * np.sin(np.pi * tl(1.4) / 1.4)[:, None], 0, .15, 0, .2), (glisse(1.3, 300, 3600, cloche_env(.7), r), 0, .10, 0, .4), (choeur((62, 69, 74, 81), 2.6, .7, 1.2, 1, 8), .2, .14, 0, .6)],
    "arcs": f_arcs,
    "elevation": lambda p, r: [(glisse(p.get("d", 1.6) + .4, 400, 4600, cloche_env(.7, 1.4), r), 0, .07, 0, .5), (choeur((69, 74, 78, 81), p.get("d", 1.6) + 1.0, .6, 1.0, 1.1, 11), 0, .15, 0, .7)],
    "mecanique": f_mecanique,
    "passage": lambda p, r: [(glisse(.55, 3000, 420, cloche_env(.30), r), -.17, .085, .5 * (-1) ** p.get("k", 0), .25), (pluck((62, 65, 69, 74, 77, 81)[p.get("k", 0) % 6], 1.2, .7), 0, .06, 0, .5)],
    "fumee": lambda p, r: b_vent(p, r, .085),
    "pousse": lambda p, r: [(pluck((66, 69, 71, 74, 76, 78, 81, 83)[k], 1.2, 1.0), .06 * k, .075, -.6 + .17 * k, .5) for k in range(8)] + [(b_page(r, .5)[0], .05, .07, 0, .2)],
    "vide": lambda p, r: [(glisse(1.1, 1600, 260, lambda u: np.exp(-u * 2.6) * np.clip(u / .05, 0, 1), r), 0, .07, 0, .6), (pluck(57, 2.0, .2), 0, .10, 0, .6)],
    "pluie": b_pluie, "feu": b_feu, "tonnerre": f_tonnerre, "marteau": f_marteau, "trompe": f_trompe,
    "serpent": lambda p, r: [(glisse(p.get("d", 1.1), 3200, 6400, cloche_env(.35, 1, 1.4), r), 0, .050, .3, .3)],
    "effondrement": lambda p, r: [(lp(r.standard_normal((len(tl(2.2)), 2)), 180) * 7 * np.exp(-tl(2.2) / .7)[:, None], 0, .24, 0, .2), (coup(1.8, 32, 50, .5), 0, .55, 0, .1)],
    "goutte": lambda p, r: [(np.sin(TAU * np.cumsum(520 + 900 * (tl(.12) / .12) ** 2) / SR) * np.exp(-tl(.12) / .035), 0, .12, -.4, .45), (coup(.3, 120, 40, .04), 0, .05, -.4, .2)],
    "calame": f_calame, "roue": f_roue, "jardin": lambda p, r: b_grillons(p, r) + b_vent(p, r, .05),
}


# ---------------------------------------------------------------- bruits de cuisine (série « LA SCIENCE DANS L'ASSIETTE »)
def _semis(r, d, dens, f):
    """f(r) -> (signal, gain) : grains sonores semés au hasard pendant d secondes, dens par seconde."""
    out = []
    for _ in range(int(d * dens)):
        s, g = f(r)
        out.append((s, float(r.uniform(0, max(d - .12, .02))), g, float(r.uniform(-.7, .7)), .12))
    return out


def _bloup(r, f0=(170, 620), g=.05):
    d = r.uniform(.03, .09)
    x = tl(d)
    f = r.uniform(*f0) * (1 + r.uniform(.5, 1.6) * (x / d) ** 1.6)
    return np.sin(TAU * np.cumsum(f) / SR) * np.sin(np.pi * x / d) ** 1.2, g * r.uniform(.3, 1)


def c_bouillon(p, r):
    d, g = p.get("d", 3.0), p.get("g", 1.0)
    n = len(tl(d))
    m = np.clip(.7 + lp(r.standard_normal(n), 6) * 12, .3, 1.3)
    o = np.stack([lp(r.standard_normal(n), 260) * 2.4 + bp(r.standard_normal(n), 300, 900) * .35 for _ in range(2)], 1) * m[:, None]
    return [(o * _env_long(n, .3, .4)[:, None], 0, .085 * g, 0, .1)] + _semis(r, d, 30, lambda q: _bloup(q, g=.060 * g))


def c_sous_eau(p, r):
    d = p.get("d", 3.0)
    n = len(tl(d))
    o = np.stack([lp(r.standard_normal(n), 190, 3) * 5.0 for _ in range(2)], 1) * (.8 + .2 * np.sin(TAU * .4 * tl(d)))[:, None]
    return [(o * _env_long(n, .25, .4)[:, None], 0, .12, 0, .15)] + _semis(r, d, 20, lambda q: _bloup(q, (120, 380), .085))


def c_plouf(p, r):
    x = tl(1.1)
    e = bp(r.standard_normal((len(x), 2)), 300, 3600) * (np.exp(-x / .16) * np.clip(x / .006, 0, 1))[:, None]
    q = bp(r.standard_normal((len(x), 2)), 1800, 7000) * (np.exp(-((x - .20) / .12) ** 2) * .5)[:, None]
    return [(coup(.9, 62, 90, .18), 0, .55, 0, .15), (e, 0, .34, 0, .3), (q, 0, .16, 0, .35)] + [(s, .10 + .5 * r.uniform() ** .7, g, float(r.uniform(-.5, .5)), .3) for s, g in (_bloup(r, (160, 520), .16) for _ in range(12))]


def c_gresille(p, r):
    d, g = p.get("d", 3.0), p.get("g", 1.0)
    n = len(tl(d))
    m = np.clip(.75 + lp(r.standard_normal(n), 9) * 11, .25, 1.5)
    att = 1 + 1.6 * np.exp(-tl(d) / .28)
    o = np.stack([bp(r.standard_normal(n), 2600, 9500) for _ in range(2)], 1) * (m * att)[:, None]

    def cr(q):
        x = tl(q.uniform(.004, .016))
        return hp(q.standard_normal(len(x)), 1800) * np.exp(-x / .003), .11 * g * q.uniform(.3, 1)
    return [(o * _env_long(n, .02, .35)[:, None], 0, .075 * g, 0, .08)] + _semis(r, d, 34, cr)


def c_pschit(p, r):
    g = p.get("g", 1.0)
    x = tl(.85)
    o = bp(r.standard_normal((len(x), 2)), 1700, 9000) * (np.exp(-x / .20) * np.clip(x / .004, 0, 1) * (1 + .5 * np.exp(-x / .03)))[:, None]
    return [(o, 0, .20 * g, 0, .22), (coup(.25, 95, 50, .035), 0, .13 * g, 0, .05)]


def c_embrase(p, r):
    d, g = max(p.get("d", 2.0), .6), p.get("g", 1.0)
    x = tl(d)
    e = np.clip(x / (d * .45), 0, 1) ** 1.6 * np.clip((d - x) / .45, 0, 1)
    o = np.stack([lp(r.standard_normal(len(x)), 420) * 2.4 + bp(r.standard_normal(len(x)), 500, 2200) * .5 for _ in range(2)], 1) * (e * np.clip(.7 + lp(r.standard_normal(len(x)), 7) * 10, .3, 1.4))[:, None]

    def cr(q):
        y = tl(.018)
        return hp(q.standard_normal(len(y)), 1500) * np.exp(-y / .003), .10 * g * q.uniform(.4, 1)
    return [(o, 0, .17 * g, 0, .12), (glisse(min(d, 1.5), 240, 2600, cloche_env(.65, 1.5), r), 0, .055 * g, 0, .35)] + _semis(r, d, 22, cr)


def c_tic(p, r):
    out, k, t = [], 0, .0
    while t < p.get("d", 3.0) - .05:
        x = tl(.09)
        out.append((np.sin(TAU * (1250 if k % 2 == 0 else 980) * x) * np.exp(-x / .010) + .3 * np.sin(TAU * 2300 * x) * np.exp(-x / .005), t, .085, .2 * (-1) ** k, .45))
        t, k = t + .87, k + 1
    return out


def c_couteau(p, r):
    """Lame qui file."""
    x = tl(.9)
    s = sum(a * np.sin(TAU * f * (1 + .012 * np.exp(-x / .05)) * x) * np.exp(-x / q) for f, a, q in ((3150, 1, .30), (4720, .6, .22), (6240, .45, .16), (7810, .3, .10)))
    return [(s * np.clip(x / .02, 0, 1), 0, .030, .1, .5), (glisse(.35, 2400, 8200, cloche_env(.7), r), 0, .060, 0, .25)]


def c_coupe(p, r):
    """Lame qui traverse l'oignon et touche la planche : craquements serrés, choc du bois."""
    out = []
    for k in range(9):
        x = tl(.016)
        out.append((bp(r.standard_normal(len(x)), 900, 6500) * np.exp(-x / .004), .012 * k + float(r.uniform(0, .006)), .20 * r.uniform(.5, 1), float(r.uniform(-.2, .2)), .10))
    x = tl(.20)
    b = (np.sin(TAU * 190 * x) * np.exp(-x / .030) + .5 * np.sin(TAU * 410 * x) * np.exp(-x / .014)) * np.clip(x / .002, 0, 1)
    return out + [(b, .13, .34, 0, .18), (coup(.3, 80, 40, .05), .13, .16, 0, .08)]


def c_grains(p, r):
    def g(q):
        x = tl(.05)
        return np.sin(TAU * q.uniform(700, 1700) * x) * np.exp(-x / .007) + .5 * hp(q.standard_normal(len(x)), 2500) * np.exp(-x / .003), .060 * q.uniform(.4, 1)
    return _semis(r, p.get("d", 1.4), 38, g)


BRUITS["reel"] = lambda p, r: E.evenement(p, r)                                    # vrai enregistrement : voir echantillons.py

BRUITS.update({
    "bouillon": c_bouillon, "sous_eau": c_sous_eau, "plouf": c_plouf, "gresille": c_gresille, "pschit": c_pschit, "embrase": c_embrase, "tic": c_tic, "couteau": c_couteau, "coupe": c_coupe, "grains": c_grains,
    "butee": lambda p, r: [(metal(81, 1.8), 0, .060, 0, .5), (coup(.5, 120, 50, .06), 0, .34, 0, .12), (metal(69, 2.2), .01, .040, 0, .6)],
    "presse": lambda p, r: [(coup(.45, 58, 30, .09), 0, .30, 0, .1), (b_page(r, .42)[0], 0, .10, 0, .15)],
    "morceau": lambda p, r: [(coup(.35, 95, 45, .05), 0, .24, 0, .08)] + [(s, a, g * .55, q, v) for s, a, g, q, v in c_pschit(p, r)[:1]],
    "chute": lambda p, r: [(glisse(1.2, 2600, 260, lambda u: np.exp(-u * 1.8) * np.clip(u / .04, 0, 1), r), 0, .085, 0, .4), (pluck(50, 2.0, .2), 0, .13, 0, .5)],
    "vapeur": lambda p, r: [(bp(r.standard_normal((len(tl(p.get("d", 2.5))), 2)), 900, 5200) * _env_long(len(tl(p.get("d", 2.5))), .7, .5)[:, None], 0, .070, 0, .25)],
    "brume": lambda p, r: [(hp(r.standard_normal((len(tl(p.get("d", .9))), 2)), 3200) * (np.exp(-tl(p.get("d", .9)) / (p.get("d", .9) * .32)) * np.clip(tl(p.get("d", .9)) / .012, 0, 1))[:, None], 0, .115, 0, .35), (glisse(.7, 1800, 7000, cloche_env(.2), r), 0, .060, 0, .4)],
    "larme": lambda p, r: [(np.sin(TAU * np.cumsum(420 + 700 * (tl(.16) / .16) ** 2) / SR) * np.exp(-tl(.16) / .05), 0, .13, .2, .6), (pluck((74, 71, 69, 66)[p.get("k", 0) % 4], 2.2, .5), 0, .09, -.2, .7)],
    "frigo": lambda p, r: [(coup(.5, 70, 25, .07), 0, .26, 0, .12), (glisse(.6, 900, 300, cloche_env(.2), r), 0, .09, 0, .2), (sum(a * np.sin(TAU * f * tl(p.get("d", 3.0))) for f, a in ((50, .8), (100, 1), (150, .4), (200, .25))) * _env_long(len(tl(p.get("d", 3.0))), .4, .5), .1, .020, 0, .1)]
    + [(metal(m, 2.6), .15 + .09 * i, .024, .5 * (-1) ** i, .9) for i, m in enumerate((93, 98, 102, 95))],
    "nerf": lambda p, r: [(metal(m, 1.2), .07 * i, .030, .4 * (-1) ** i, .6) for i, m in enumerate((88, 91, 95, 100))] + [(glisse(.5, 1500, 5200, cloche_env(.3), r), 0, .045, 0, .4)],
})

# ---------------------------------------------------------------- musique
# accords (MIDI) : mêmes harmonies pour les deux textes, seules les couleurs d'instruments changent
A = dict(Dm=(50, 57, 62, 65), Bb=(46, 53, 58, 62), F=(41, 53, 57, 60), C=(48, 55, 60, 64), Gm=(43, 55, 58, 62), D=(50, 57, 62, 66), G=(43, 55, 59, 62), Bm=(47, 54, 59, 62), A7=(45, 52, 57, 61),
         Em=(40, 52, 59, 64), Dsus=(50, 57, 62, 67), Bb7=(46, 53, 57, 62), Am=(45, 52, 57, 60), B7=(47, 54, 57, 63))


def section(M, t0, t1, suite, genre, tr, r, bpm=92, niv=1.0):
    """genre : « tension », « ample », « calme », « corde » (cordes pincées), « elan »."""
    n = len(suite)
    d = (t1 - t0) / n
    pas = 60 / bpm / 2
    for i, nom in enumerate(suite):
        a = t0 + i * d
        ac = tuple(m + tr for m in A[nom])
        coup_ = dict(tension=900, ample=2000, calme=1000, corde=1100, elan=1500)[genre]
        M.put(a - .12, cordes(ac + ((ac[2] + 12,) if genre in ("ample", "elan") else ()), d + .9, .55 if genre != "calme" else 1.0, .95, coup_, 20 + i), .95 * niv, rev=.35, bus=M.bed)
        x = tl(d + .6)
        f = float(S.midi(ac[0] - 12))
        M.put(a - .05, (np.sin(TAU * f * x) + .35 * np.sin(2 * TAU * f * x)) * np.clip(x / .3, 0, 1) * np.clip((d + .6 - x) / .6, 0, 1), .085 * niv, rev=0, bus=M.bed)
        if genre in ("ample",):
            M.put(a, choeur(tuple(m + 12 for m in ac[1:]), d + .8, .7, .9, .8, 40 + i), .10 * niv, rev=.5, bus=M.bed)
    if genre in ("tension", "elan", "corde"):
        k, t = 0, t0
        while t < t1 - .05:
            ac = A[suite[min(int((t - t0) / d), n - 1)]]
            mot = (0, 2, 3, 2, 1, 2, 3, 1) if genre != "corde" else (0, 2, 1, 3, 2, 1, 2, 3)
            m = ac[mot[k % 8]] + tr + (12 if genre != "tension" else 0)
            g = (.055 if genre == "tension" else .070 if genre == "elan" else .075) * (1.25 if k % 4 == 0 else .85) * niv
            M.put(t, pluck(m, .9 if genre != "corde" else 1.6, .35 if genre == "tension" else .65), g, pan=.35 * math.sin(k * 1.3), rev=.35, bus=M.bed)
            if genre == "elan" and k % 4 == 0:
                M.put(t, coup(.5, 46, 40, .12), .13 * niv, bus=M.bed)
            t += pas
            k += 1


def construire(film):
    """film : montage.Film. Renvoie (mixeur musique + réverbe, bus des bruitages)."""
    dur = film.DUR
    num = int(film.ep.get("numero", 1))
    M = S.Mixer(dur, seed=100 + num)
    fx = np.zeros((M.N, 2))
    r = np.random.default_rng(500 + num)
    tr = (0, 2, -2, 3, -3)[(num - 1) % 5]
    for a, b, suite, genre, niv, *opt in getattr(film.m, "MUSIQUE", [("0", "fin", ["Dm", "Bb", "F", "C"], "tension", 1.0)]):
        ta = 0.0 if a == "0" else film.v(a)
        tb = dur if b == "fin" else film.v(b)
        if getattr(film.m, "ORCHESTRE", False):                                      # vraies notes d'orchestre (orchestre.py) au lieu des cordes de synthèse
            OR.section(M, ta, tb, suite, genre, tr, r, A, niv, **{c: film.v(x) if isinstance(x, str) else x for c, x in (opt[0] if opt else {}).items()})
        else:
            section(M, ta, tb, suite, genre, tr, r, niv=niv)
    for t, nom, par, plan in film.bruitages():
        if nom not in BRUITS:
            raise KeyError(f"bruitage inconnu : {nom} (plan {plan})")
        for sig, dec, g, pan, rev in BRUITS[nom](par, r):
            M.put(t + dec, np.asarray(sig), g, pan, rev, bus=fx)
    for k in range(1, len(film.plans)) if not getattr(film.m, "BANDE_SON", None) else ():       # souffle discret sur les transitions vives (une bande-son écrite à part les pose elle-même)
        g, d = film.plans[k].transition[:2]
        if g in ("glisse", "traversee", "page"):
            M.put(film.plans[k].t0 - d * .8, glisse(d * 1.5, 420, 3400, cloche_env(.55), r), .055, 0, .25, bus=fx)
    return M, fx


def mixage(film):
    """Niveaux du film : MIXAGE dans film.py. musique, sons : écart à la voix en LU ; effacement : baisse de la musique sous la voix, en dB ;
    effacement_sons : part de cette baisse appliquée aux bruitages (1 = autant que la musique : les sons s'ouvrent dans les silences)."""
    return dict(dict(musique=-13.5, sons=-11.5, effacement=-8.0, effacement_sons=.45), **(getattr(film.m, "MIXAGE", None) or {}))


def pistes(film, voix_npy):
    """Voix, musique + réverbération et bruitages, à leurs niveaux de mixage."""
    q = mixage(film)
    M, fx = construire(film)
    ir = S.make_ir()
    wet = np.stack([signal.fftconvolve(M.send[:, c], ir[:, c])[:M.N] for c in range(2)], 1)
    lit = hp(M.bed + wet * .42, 32)
    v = np.zeros(M.N)
    voix = np.load(voix_npy)
    from .montage import T0
    i0 = int(round(T0 * SR))
    n = min(len(voix), M.N - i0)
    v[i0:i0 + n] = voix[:n]
    Lv = LN.integrated_lufs(np.stack([v, v], 1))
    lit *= 10 ** (((Lv + q["musique"]) - LN.integrated_lufs(lit)) / 20)
    fx *= 10 ** (((Lv + q["sons"]) - LN.integrated_lufs(fx + 1e-9)) / 20)
    return v, lit, fx, Lv


def clarte(v, lit, fx, ducking_db=-8.0, pas_s=.4, part_sfx=.45):
    """Écart voix / reste dans la bande de la parole (300 à 4000 Hz), par tranche où la voix parle : (médiane, 10e centile, pire, instant du pire)."""
    act = V.activite(v)
    reste = bp(lit * 10 ** (ducking_db * act / 20)[:, None] + fx * 10 ** (part_sfx * ducking_db * act / 20)[:, None], 300, 4000).mean(axis=1)
    vb = bp(v, 300, 4000)
    n = int(pas_s * SR)
    k = len(v) // n
    ev, er = [np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(axis=1)) + 1e-9 for x in (vb, reste)]
    ok = ev > np.percentile(ev, 90) * .16
    d = 20 * np.log10(ev / er)
    i = int(np.argmin(np.where(ok, d, 99)))
    return dict(mediane_db=round(float(np.median(d[ok])), 1), centile10_db=round(float(np.percentile(d[ok], 10)), 1), pire_db=round(float(d[i]), 1), pire_a=round(i * pas_s, 1))


def rendre(film, voix_npy, wav):
    v, lit, fx, Lv = pistes(film, voix_npy)
    q = mixage(film)
    mix, info = V.mixer(v, lit, fx, ducking_db=q["effacement"], part_sfx=q["effacement_sons"])
    f = int(.02 * SR)
    mix[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]
    mix[-f:] *= np.linspace(1, 0, f)[:, None]
    V.ecrire_wav(wav, mix)
    info.update(lufs_voix_seule=round(Lv, 2), duree=round(len(v) / SR, 3), clarte=clarte(v, lit, fx, q["effacement"], part_sfx=q["effacement_sons"]))
    return info
