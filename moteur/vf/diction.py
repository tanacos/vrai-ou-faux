# -*- coding: utf-8 -*-
"""Diction d'une voix : débit d'articulation, pauses, mélodie. Sert à choisir la prise la plus fluide et à refuser une voix lente.

Repères (28/12/2026, demande de Nathan : « la voix est lente et pas fluide ») :
  - débit d'articulation (syllabes par seconde, pauses exclues) en français : ≈ 4,2 lent, ≈ 5,2 normal (Pasdeloup, JEP 2004) ; journalistes de
    radio ≈ 5,8 (Praxématique, journals.openedition.org/praxematique/1899) ;
  - épisode du steak posté le 28/12/2026 : 4,2 syllabes/s, 19 pauses par minute ; la lectrice réelle que la voix imite : 5,2, sans pause sur 5 s.
Les syllabes sont comptées sur le texte (approximation, la même pour toutes les mesures : elles se comparent entre elles)."""
import re

import numpy as np

CIBLE = 5.4                                                         # syllabes par seconde, pauses exclues


def syllabes(texte):
    """Syllabes orales approximatives : groupes de voyelles, e muet final non compté."""
    n = 0
    for w in re.findall(r"[a-zàâäéèêëîïôöùûüçœæ]+", texte.lower().replace("’", "'")):
        k = len(re.findall(r"[aeiouyàâäéèêëîïôöùûüœæ]+", w))
        if k > 1 and re.search(r"(e|es|ent)$", w) and not re.search(r"[éèê](e|es)?$", w):
            k -= 1
        n += k
    return n


def _plages(x, sr, seuil=35.0):
    hop, win = int(sr * .01), int(sr * .03)
    p = np.convolve(np.asarray(x, np.float64) ** 2, np.ones(win) / win, "same")[::hop]
    db = 10 * np.log10(p + 1e-12)
    act = db > np.percentile(db, 99) - seuil
    idx = np.flatnonzero(act)
    if not len(idx):
        return []
    s, out, k = act[idx[0]:idx[-1] + 1], [], 0
    while k < len(s):
        j = k
        while j < len(s) and s[j] == s[k]:
            j += 1
        out.append((bool(s[k]), (j - k) * .01))
        k = j
    return out


def melodie(x, sr):
    """Étendue mélodique (demi-tons, 5e au 95e centile) ; 0 sans Praat."""
    try:
        import parselmouth
    except ImportError:
        return 0.0
    f = parselmouth.Sound(np.asarray(x, np.float64), sampling_frequency=sr).to_pitch_ac(time_step=.01, pitch_floor=75, pitch_ceiling=600).selected_array["frequency"]
    f = f[f > 0]
    if len(f) < 20:
        return 0.0
    st = 12 * np.log2(f / np.median(f))
    return float(np.percentile(st, 95) - np.percentile(st, 5))


def mesurer(x, sr, texte):
    """x : audio mono ; texte : tel qu'il est lu (nombres en lettres)."""
    r = _plages(x, sr)
    dur = sum(d for _, d in r)
    pauses = [d for v, d in r if not v and d >= .15]
    parole = max(dur - sum(pauses), .01)
    return dict(duree_s=round(dur, 2), syllabes_s=round(syllabes(texte) / parole, 2), mots_min=round(len(re.findall(r"[\w'’-]+", texte)) / max(dur, .01) * 60),
                pauses_min=round(len(pauses) / max(dur, .01) * 60, 1), pause_max_s=round(max(pauses or [0]), 2), melodie_dt=round(melodie(x, sr), 1))


def note(m):
    """Fluidité d'une prise : près du débit visé, peu de pauses, aucune longue, mélodie vivante. Plus c'est grand, mieux c'est."""
    return round(-1.3 * abs(m["syllabes_s"] - CIBLE) - m["pauses_min"] / 40 - 2 * max(m["pause_max_s"] - .55, 0) + .8 * min(m["melodie_dt"], 14) / 14, 3)
