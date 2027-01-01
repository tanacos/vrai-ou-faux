# -*- coding: utf-8 -*-
"""Musique jouée avec les notes d'un vrai orchestre de chambre (VSCO 2 Community Edition, domaine public, CC0 ; dossier moteur/film/orchestre/).

section(M, t0, t1, suite, genre, tr, r, accords, niv) remplace les cordes de synthèse de son.py. Genres :
  calme    altos et violoncelles, tout doux ; une note de harpe au début de chaque accord
  corde    harpe seule, arpège lent, sur une tenue d'altos
  tension  trémolos graves, contrebasse
  ample    tout l'orchestre, tenu, sur un arpège de harpe qui s'ouvre
  elan     violons plus présents, harpe plus vive
  refrain  quatre notes de flûte et de harpe, un petit air qui revient : deux qui descendent (le soir), deux qui montent (le matin)
  question quatre notes de harpe qui montent et restent en l'air (la dernière ne se résout pas), tenues par la flûte : le signal des énigmes
  signal   une octave de harpe sur un coup de grosse caisse très doux : ponctue une parole, à l'identique pour les deux textes
Pour le quiz « Vrai ou faux ? » (cordes pincées, marimba, carillon, petites percussions) :
  malice   basse en pizzicato sur les temps, altos à contretemps, marimba qui trottine ; « malice_douce » : sans tambourin, plus clairsemée, derrière un énoncé
  compte   trois temps égaux jusqu'au verdict (t0 : le « 3 » s'affiche, t1 : la voix reprend) ; le battement monte et se resserre
  vrai     l'accord s'ouvre vers le haut ; faux : deux marches qui descendent, sur un coup de timbale
  fenetre  quatre notes de carillon et un coup de grelots : on revient devant la vitrine
fin : temps de chute des derniers accords ; matin : instant des deux notes montantes du refrain.
Une musique de documentaire reste derrière la voix : peu de notes, des accords longs, des entrées douces."""
import functools
import json
import math
import os
import subprocess

import numpy as np

from vf import sound as S

SR = S.SR
DOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "orchestre")


@functools.lru_cache(maxsize=1)
def notes():
    return json.load(open(os.path.join(DOS, "notes.json"), encoding="utf-8"))["pupitres"]


@functools.lru_cache(maxsize=220)
def _lire(fichier, demi_tons):
    """Note décodée (n, 2), transposée de quelques demi-tons au plus (vitesse de lecture)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(DOS, fichier), "-f", "f32le", "-ac", "2", "-ar", str(int(round(SR / 2 ** (demi_tons / 12)))), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def note(pupitre, midi, d, force="p", att=.30, rel=.9):
    """Une note tenue d secondes (plus la chute), jouée par le pupitre ; l'enregistrement le plus proche est transposé."""
    L = notes()[pupitre]
    c = L[0] if midi is None else min(L, key=lambda q: abs(q["midi"] - midi) + (.6 if q["force"] != force else 0))      # midi None : percussion sans hauteur
    x = _lire(c["fichier"], 0 if midi is None else midi - c["midi"])
    n = int((d + rel) * SR)
    if len(x) < n:                                                                         # note plus courte que l'accord : on prolonge la tenue par un fondu croisé
        i0, k = int(1.2 * SR), int(.7 * SR)
        y = x[:int(len(x) - .4 * SR)]
        while len(y) < n and len(x) - i0 - k > k:
            w = np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2
            s = x[i0:int(len(x) - .4 * SR)]
            y = np.concatenate([y[:-k], y[-k:] * (1 - w) + s[:k] * w, s[k:]])
        x = y
    x = x[:n].copy()
    t = np.arange(len(x)) / SR
    e = np.sin(np.clip(t / max(att, .003), 0, 1) * np.pi / 2) ** 2 * np.cos(np.clip((t - d) / rel, 0, 1) * np.pi / 2) ** 2
    return x * e[:, None]


def _refrain(M, t0, matin, tonique, r, niv):
    """Quatre notes à la flûte et à la harpe : deux descendent (le soir), deux montent (le matin). Une octave au-dessus des cordes, sinon l'accord les avale."""
    for t, m, L, g in ((t0, tonique + 7, .44, .9), (t0 + .40, tonique + 4, 1.0, .8), (matin, tonique + 7, .44, .9), (matin + .40, tonique + 12, 1.9, 1.0)):
        t += float(r.normal(0, .006))
        M.put(max(t, 0), note("harpe", m, 2.2, "p", .003, 1.4), .34 * g * niv, rev=.45, bus=M.bed)
        M.put(max(t - .04, 0), note("flute", m, L, "p", .09, .50), .40 * g * niv, rev=.55, bus=M.bed)


def _question(M, t0, tonique, r, niv):
    """Tonique, tierce mineure, quinte, sensible : l'arpège s'arrête une note avant l'arrivée."""
    for k, (m, g) in enumerate(((0, .8), (3, .8), (7, .9), (11, 1.0))):
        M.put(max(t0 + .20 * k + float(r.normal(0, .006)), 0), note("harpe", tonique + 24 + m, 2.8, "p", .003, 1.6), .28 * g * niv, rev=.5, bus=M.bed)
    M.put(t0 + .62, note("flute", tonique + 35, 2.2, "p", .35, 1.1), .20 * niv, rev=.6, bus=M.bed)


def _signal(M, t0, tonique, r, niv):
    for k, m in enumerate((0, 7, 12)):
        M.put(max(t0 + .07 * k, 0), note("harpe", tonique + m, 3.0, "p", .003, 1.8), .30 * niv, rev=.5, bus=M.bed)
    M.put(t0, note("grosse_caisse", None, 2.2, "f", .003, 1.2), .16 * niv, rev=.3, bus=M.bed)


# ---------------------------------------------------------------- quiz
def _place(m, bas, haut):
    """Ramène une note dans une tessiture, octave par octave."""
    while m < bas:
        m += 12
    while m > haut:
        m -= 12
    return m


def _malice(M, t0, t1, suite, tr, r, accords, niv, bpm=112, douce=False):
    """Pizzicati espiègles : basse sur les temps 1 et 3, altos à contretemps, marimba en croches avec des trous, tambourin léger."""
    J = lambda t, sig, g, pan=0.0, rev=.28: M.put(max(t + float(r.normal(0, .005)), 0), sig, g * niv, pan, rev, bus=M.bed)
    n = max(int(round((t1 - t0) * bpm / 60)), 1)                                          # nombre entier de temps : la phrase finit juste avant la section suivante
    p = (t1 - t0) / n
    motif = ((3, 0, 2, 3, 0, 2, 1, 0), (3, 2, 0, 4, 0, 3, 2, 0), (4, 0, 3, 0, 2, 3, 0, 1), (3, 0, 4, 3, 0, 2, 0, 1))
    for k in range(n):
        ch = [m + tr for m in accords[suite[min(int(k * len(suite) / n), len(suite) - 1)]]]
        t = t0 + k * p
        b = _place(ch[0], 38, 50)
        v = sorted(_place(m, 55, 67) for m in ch[1:])
        if k % 2 == 0:
            J(t, note("pizz_graves", b if k % 4 == 0 else _place(b + 7, 40, 54), .9, "p", .002, .5), .52, -.15)
        else:
            for q, m in enumerate(v[:2] if douce else v):
                J(t + .006 * q, note("pizz_altos", m, .45, "p", .002, .3), .22, .18)
            if not douce:
                J(t, note("tambourin", None, .35, "f", .002, .2), .05, .30)
        x = [None, v[0] + 12, v[1] + 12, v[-1] + 12, v[0] + 24]
        for q in (0, 1):
            i = motif[(k // 4) % 4][(2 * k + q) % 8]
            if i and not (douce and (2 * k + q) % 4 in (1, 3)) and t + q * p / 2 < t1 - .12:
                J(t + q * p / 2, note("marimba", x[i], .9, "f", .002, .6), (.21 if q == 0 else .16) * (.90 if douce else 1), .10 * (-1) ** k)


def _compte(M, t0, t1, suite, tr, r, accords, niv):
    """Compte à rebours : trois temps, chacun en quatre battements de pizzicato ; un degré de plus à chaque temps, un carillon sur le chiffre."""
    J = lambda t, sig, g, pan=0.0, rev=.30: M.put(max(t, 0), sig, g * niv, pan, rev, bus=M.bed)
    p = (t1 - .10 - t0) / 3
    b = _place(accords[suite[0]][0] + tr, 43, 54)
    for k in range(3):
        for q in range(4):
            J(t0 + (k + q / 4) * p, note("pizz_graves", b + (0, 2, 4)[k], .30, "p", .002, .18), (.44 if q == 0 else .24) * (1 + .18 * k), -.1)
            if k == 2 and q:
                J(t0 + (k + q / 4) * p, note("pizz_altos", _place(b + 4 + 12, 55, 70), .25, "p", .002, .15), .22, .15)
        J(t0 + k * p, note("carillon", _place(b + (0, 2, 4)[k] + 36, 84, 96), 1.0, "f", .002, .8), .09 + .02 * k, .2, .45)


def _vrai(M, t, suite, tr, r, accords, niv):
    ch = [m + tr for m in accords[suite[0]]]
    J = lambda t, sig, g, pan=0.0, rev=.40: M.put(max(t, 0), sig, g * niv, pan, rev, bus=M.bed)
    b = _place(ch[0], 38, 50)
    v = sorted(_place(m, 60, 71) for m in ch[1:])
    J(t, note("pizz_graves", b, 1.2, "f", .002, .8), .60)
    J(t, note("timbale", None, 1.6, "f", .002, .9), .10)
    for k, m in enumerate((v[0], v[1], v[2], v[0] + 12)):
        J(t + .075 * k, note("marimba", m, 1.2, "f", .002, .8), .26, -.2 + .13 * k)
        J(t + .075 * k, note("harpe", m, 2.0, "f", .002, 1.2), .20, -.2 + .13 * k)
        J(t + .075 * k, note("carillon", m + 24, 1.8, "f", .002, 1.2), .10 + .02 * k, .2)


def _faux(M, t, suite, tr, r, accords, niv):
    ch = [m + tr for m in accords[suite[0]]]
    J = lambda t, sig, g, pan=0.0, rev=.34: M.put(max(t, 0), sig, g * niv, pan, rev, bus=M.bed)
    b = _place(ch[0], 40, 52)
    J(t, note("timbale", None, 1.8, "f", .002, 1.0), .16)
    for k, (m, g) in enumerate(((7, .9), (6, .9), (1, 1.0), (0, 1.1))):                     # quinte, quinte diminuée, seconde, tonique : une glissade comique
        d = (.0, .15, .36, .54)[k]
        J(t + d, note("pizz_graves", b + m, .7, "f", .002, .5), .50 * g, -.1)
        J(t + d, note("marimba", _place(b + m, 48, 62), .8, "f", .002, .5), .24 * g, .12)


def _fenetre(M, t, suite, tr, r, accords, niv):
    ch = [m + tr for m in accords[suite[0]]]
    v = sorted(_place(m, 84, 95) for m in ch[1:])
    for k, m in enumerate((v[2], v[0], v[1], v[2])):
        M.put(max(t + .17 * k, 0), note("carillon", m, 2.0, "f", .002, 1.4), (.27, .22, .22, .29)[k] * niv, .25 * (-1) ** k, .55, bus=M.bed)
        M.put(max(t + .17 * k, 0), note("harpe", m - 24, 2.0, "f", .002, 1.4), .24 * niv, -.2, .45, bus=M.bed)
    M.put(max(t, 0), note("grelots", None, .8, "f", .002, .3), .12 * niv, .2, .3, bus=M.bed)


def section(M, t0, t1, suite, genre, tr, r, accords, niv=1.0, fin=None, matin=None):
    if genre in ("malice", "malice_douce"):
        return _malice(M, t0, t1, suite, tr, r, accords, niv, douce=genre == "malice_douce") if t1 - t0 > .4 else None
    if genre == "compte":
        return _compte(M, t0, t1, suite, tr, r, accords, niv)
    if genre in ("vrai", "faux", "fenetre"):
        return {"vrai": _vrai, "faux": _faux, "fenetre": _fenetre}[genre](M, t0, suite, tr, r, accords, niv)
    n = len(suite)
    d = (t1 - t0) / n
    if d <= .2:
        return
    if genre == "refrain":
        return _refrain(M, t0, matin if matin is not None else t0 + .80, accords[suite[0]][0] + tr + 24, r, niv)
    if genre in ("question", "signal"):
        return (_question if genre == "question" else _signal)(M, t0, accords[suite[0]][0] + tr, r, niv)
    sur = lambda m, mini: m if m >= mini else m + 12                                        # dans la tessiture du pupitre
    J = lambda t, sig, g: M.put(max(t + float(r.normal(0, .010)), 0), sig, g * niv, rev=.42, bus=M.bed)
    for i, nom in enumerate(suite):
        a = t0 + i * d
        b, v1, v2, v3 = (m + tr for m in accords[nom])
        net = fin is not None and i == n - 1                                               # dernier accord d'une musique qui s'arrête net

        def tenir(pupitre, m, g, avance, att, rel=1.1, force="p"):
            J(a - avance, note(pupitre, m, d if net else d + .3, force, att, fin if net else rel), g)
        att = min(.55, d * .25)
        if genre == "calme":
            tenir("violoncelles", sur(b, 38), .52, .15, .7, 1.2)
            tenir("altos", sur(v1, 48), .42, .10, .8, 1.2)
            tenir("altos", v2, .40, .05, .9, 1.3)
            J(a, note("harpe", sur(v3, 66), 3.0, "p", .003, 1.5), .16)
        elif genre == "corde":
            tenir("altos", v2, .34, .15, .8)
            tenir("violoncelles", sur(b, 38), .34, .15, .8)
        elif genre == "tension":
            tenir("contrebasse", b - 12 if b - 12 >= 30 else b, .50, .15, .8, 1.0)
            tenir("violoncelles_trem", sur(b, 38), .34, .10, .7, .9)
            tenir("altos_trem", sur(v1, 48), .26, .05, .8, .9)
        elif genre in ("ample", "elan"):
            tenir("contrebasse", b - 12 if b - 12 >= 30 else b, .46, .15, .5)
            tenir("violoncelles", sur(b, 38), .50, .12, att, 1.1, "f" if genre == "elan" else "p")
            tenir("altos", sur(v1, 48), .40, .10, att)
            tenir("altos", v2, .38, .08, att)
            tenir("violons", sur(v3, 55), .40, .06, att + .1, 1.2)
            tenir("violons", v2 + 12, .34 if genre == "ample" else .42, .04, att + .2, 1.2)
            if i == 0:
                J(a, note("grosse_caisse", None, 2.5, "f", .003, 1.2), .20)
            for k, m in enumerate((b, v1, v2, v3, v2 + 12)) if genre == "ample" else ():     # l'arpège qui ouvre l'accord
                if k * .13 < d:
                    J(a + .13 * k, note("harpe", sur(m, 40), 2.6, "p", .003, 1.4), .17)
    if genre in ("corde", "elan"):
        pas, t, k = .62 if genre == "corde" else .46, t0, 0
        while t < t1 - .25:
            b, v1, v2, v3 = (m + tr for m in accords[suite[min(int((t - t0) / d), n - 1)]])
            m = (b, v1, v2, v3, v2 + 12, v3, v2, v1)[k % 8] + (12 if genre == "elan" else 0)
            J(t, note("harpe", sur(m, 40), 2.2, "p", .003, 1.3), (.26 if k % 4 == 0 else .19) * (1 + .12 * math.sin(k * 1.7)))
            t += pas
            k += 1
