# -*- coding: utf-8 -*-
"""Vrais enregistrements : ambiances et bruitages de terrain (domaine public, CC0), rangés dans moteur/film/sons/.

Un fichier par son (.ogg) et une fiche par son dans sons/fiches.json : provenance (freesound.org), auteur, licence, type.
  type « ambiance » : son continu, mis en boucle sans couture ; les deux oreilles entendent deux moments différents, d'où l'espace.
  type « coup »     : son ponctuel (une porte, une page, une éclaboussure).
Niveaux préparés d'avance (préparer.py) : ambiance à -26 dB efficaces, coup à -14 dB sur ses 50 ms les plus fortes.

Dans un film, le bruitage « reel » :  (instant, "reel", dict(cle="grotte", d=6.0, db=-4))
  cle : nom du son ; d : durée voulue (ambiance) ou durée gardée (coup) ; db : niveau, 0 = normal ; pan de -1 à 1 ; rev : part de réverbération, 0 à 1 ;
  att, rel : montée et descente en secondes ; grave, aigu : coupe tout sous / au-dessus de cette fréquence ; v : vitesse (0,8 = plus grave et plus lent) ;
  debut : où commencer dans l'enregistrement ; va : (pan de départ, pan d'arrivée), pour ce qui traverse l'image."""
import functools
import json
import os
import subprocess

import numpy as np
from scipy import signal

from vf import sound as S

SR = S.SR
DOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sons")


@functools.lru_cache(maxsize=1)
def fiches():
    return json.load(open(os.path.join(DOS, "fiches.json"), encoding="utf-8"))


@functools.lru_cache(maxsize=80)
def lire(cle, v=1.0):
    """Son décodé, (n, 2), à la fréquence du mixage ; v : vitesse de lecture (change aussi la hauteur)."""
    if cle not in fiches():
        raise KeyError(f"son inconnu : {cle} (voir moteur/film/sons/fiches.json)")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(DOS, fiches()[cle]["fichier"]), "-f", "f32le", "-ac", "2", "-ar", str(int(round(SR / v))), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def _bord(n, att, rel):
    x = np.arange(n) / SR
    return np.sin(np.clip(x / max(att, 1e-3), 0, 1) * np.pi / 2) ** 2 * np.sin(np.clip((n / SR - x) / max(rel, 1e-3), 0, 1) * np.pi / 2) ** 2


def boucle(x, n, i0, f=.8):
    """n échantillons d'un son mis en boucle, à partir de i0, avec un fondu croisé de f secondes à la couture."""
    k = min(int(f * SR), len(x) // 3)
    corps = x[:len(x) - k].copy()
    w = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    corps[:k] = x[:k] * w[:, None] + x[len(x) - k:] * (1 - w)[:, None]
    i = (i0 + np.arange(n)) % len(corps)
    return corps[i]


def evenement(p, r):
    """Bruitage « reel » -> [(signal, décalage, gain, pan, réverbération)]."""
    f = fiches()[p["cle"]]
    x = lire(p["cle"], float(p.get("v", 1.0)))
    amb = f["type"] == "ambiance"
    n = int(round(p["d"] * SR)) if p.get("d") else len(x) - int(p.get("debut", 0) * SR)
    if amb:
        i0 = int(p["debut"] * SR) if "debut" in p else int(r.integers(0, len(x)))
        g, d = boucle(x, n, i0), boucle(x, n, i0 + int(.43 * len(x)))                       # deux moments du même lieu : l'espace s'ouvre
        larg = p.get("largeur", .75)
        y = np.stack([g[:, 0], (1 - larg) * g[:, 1] + larg * d[:, 1]], 1)
    else:
        i0 = int(p.get("debut", 0) * SR)
        y = x[i0:i0 + n].copy()
    if p.get("grave"):
        y = signal.sosfilt(signal.butter(2, p["grave"], "highpass", fs=SR, output="sos"), y, axis=0)
    if p.get("aigu"):
        y = signal.sosfilt(signal.butter(2, p["aigu"], "lowpass", fs=SR, output="sos"), y, axis=0)
    y = y * _bord(len(y), p.get("att", .9 if amb else .004), p.get("rel", 1.1 if amb else min(.25, len(y) / SR / 3)))[:, None]
    if p.get("pan"):                                                                      # le mixeur ne place que les sons mono : ici, balance entre les deux oreilles
        y = y * (np.sqrt(2) * np.array([np.cos((p["pan"] + 1) * np.pi / 4), np.sin((p["pan"] + 1) * np.pi / 4)]))[None]
    if p.get("va"):                                                                       # traverse l'image d'un côté à l'autre
        a = np.linspace(p["va"][0], p["va"][1], len(y))
        m = y.mean(1)
        y = np.stack([m * np.cos((a + 1) * np.pi / 4), m * np.sin((a + 1) * np.pi / 4)], 1) * 1.25
    return [(y, p.get("dec", 0.0), 10 ** (p.get("db", 0) / 20), 0.0, p.get("rev", .06 if amb else .16))]


# ---------------------------------------------------------------- pour écrire une bande-son (BANDE_SON d'un film.py)
def bruit(t, cle, db=0.0, **k):
    """Un son ponctuel (ou un extrait d'ambiance) à l'instant t."""
    return (max(t, 0.0), "reel", dict(cle=cle, db=db, **k))


def lieu(p, cle, db=0.0, av=.5, ap=.5, a=None, b=None, **k):
    """L'ambiance d'un plan, du début à la fin (a, b : autres bornes). Elle déborde d'une demi-seconde de chaque côté : le lieu suivant arrive en fondu."""
    a = max(p.t0 - av if a is None else a, 0.0)
    b = p.t1 + ap if b is None else b
    d = max(b - a, .4)
    k.setdefault("att", min(1.0, d / 3))
    k.setdefault("rel", min(1.0, d / 3))
    return (a, "reel", dict(cle=cle, db=db, d=d, **k))
