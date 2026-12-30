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


def mesurer_blocs(x, sr, blocs, textes, silences=()):
    """Diction d'une voix montée avec de vrais silences entre les blocs (documentaire long) : chaque bloc est mesuré à part, si bien qu'une respiration
    voulue ne compte ni comme une pause ni comme une lenteur. blocs : {id: (début, fin)} en secondes ; textes : {id: texte tel qu'il est lu} ;
    silences : [(début, fin)] insérés entre deux phrases d'un même bloc (respirations « bloc:mot »), retirés avant la mesure."""
    dit_ = np.ones(len(x), bool)
    for a, b in silences:
        dit_[int(a * sr):int(b * sr)] = False

    def bout(t0, t1):
        i, j = int(max(t0 - .04, 0) * sr), int((t1 + .08) * sr)
        return x[i:j][dit_[i:j]]
    D = {b: mesurer(bout(t0, t1), sr, textes[b]) for b, (t0, t1) in blocs.items()}
    syl = sum(syllabes(textes[b]) for b in D)
    parole = sum(syllabes(textes[b]) / max(m["syllabes_s"], .1) for b, m in D.items())
    dit = sum(m["duree_s"] for m in D.values())
    mots = sum(len(re.findall(r"[\w'’-]+", textes[b])) for b in D)
    vite = max(D, key=lambda b: D[b]["syllabes_s"] if syllabes(textes[b]) >= 12 else 0)
    lent = min(D, key=lambda b: D[b]["syllabes_s"] if syllabes(textes[b]) >= 12 else 99)
    longue = max(D, key=lambda b: D[b]["pause_max_s"])
    return dict(syllabes_s=round(syl / max(parole, .01), 2), mots_min=round(mots / max(dit, .01) * 60), mots_min_avec_silences=round(mots / (len(x) / sr) * 60),
                pauses_min=round(sum(m["pauses_min"] * m["duree_s"] for m in D.values()) / max(dit, .01), 1), pause_max_s=D[longue]["pause_max_s"], pause_max_bloc=longue,
                melodie_dt=round(sum(m["melodie_dt"] * m["duree_s"] for m in D.values()) / max(dit, .01), 1), part_silence=round(1 - parole / (len(x) / sr), 2),
                plus_rapide=[vite, D[vite]["syllabes_s"]], plus_lent=[lent, D[lent]["syllabes_s"]], par_bloc={b: m["syllabes_s"] for b, m in D.items()})


def note(m, cible=None):
    """Fluidité d'une prise : près du débit visé (cible, 5,4 par défaut ; voix_libre.cible_debit : 4,9 pour le documentaire long), peu de pauses, aucune
    longue, mélodie vivante. Plus c'est grand, mieux c'est."""
    return round(-1.3 * abs(m["syllabes_s"] - (cible or CIBLE)) - m["pauses_min"] / 40 - 2 * max(m["pause_max_s"] - .55, 0) + .8 * min(m["melodie_dt"], 14) / 14, 3)
