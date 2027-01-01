# -*- coding: utf-8 -*-
"""Contrôle de la bande-son d'un film.py : ce qu'une oreille entendrait, sans oreille humaine.

    python3 moteur/film/controle_son.py DOSSIER              niveaux de chaque plan ; plans où l'on entend un son étroit et aigu (chant, cri, insecte, tintement) ; passages où un son couvre la voix
    python3 moteur/film/controle_son.py DOSSIER --oreille    en plus, un modèle d'écoute (CLAP) dit ce qu'il reconnaît dans les bruitages de chaque plan, puis dans la musique

Écrit dans DOSSIER/sortie/son/ : fx.wav (bruitages seuls), musique.wav, mixage.wav.
Lire le résultat avec bon sens : CLAP connaît mal les oiseaux et les pas feutrés ; il est utile pour voir qu'un vent sonne « synthétiseur » ou qu'un feuillage sonne « pluie » (constaté le 31/12/2026).
L'écoute demande transformers, torch et soundfile : /opt/voix-qwen3 (voix_libre.py installer qwen3-tts)."""
import json
import os
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
PYTHONS = ("/opt/voix-qwen3/bin/python", "/opt/qwen3/bin/python")
SONS = {"vent": "wind blowing outdoors", "vent qui hurle": "wind howling through a cave", "feu": "a small fire crackling", "flamme allumée": "striking a match and lighting a flame", "souffle": "someone blowing out a candle",
        "page": "turning the pages of a book", "parchemin": "unrolling a sheet of old parchment paper", "pas": "footsteps", "pas dans le gravier": "footsteps on gravel", "goutte": "water dripping in a cave", "mer": "ocean waves",
        "clapotis": "calm water lapping gently on a lake shore", "cascade": "a powerful waterfall, rushing water", "ruisseau": "a small stream of water flowing", "pluie": "rain falling", "plongeon": "a big splash, someone diving into water",
        "sous l'eau": "underwater ambience with bubbles", "tonnerre": "deep thunder rumble, earthquake", "éboulis": "rocks and rubble falling", "feuilles": "leaves rustling in the trees", "oiseaux": "birds singing in nature",
        "mouettes": "seagulls calling over the sea", "ailes": "a flock of birds flapping their wings", "moutons": "sheep bleating", "sabots": "hooves of animals walking", "clochettes": "cowbells of a herd", "cigales": "cicadas in summer heat",
        "grillons": "crickets at night", "porte": "an old heavy wooden door creaking open", "horloge": "a clock ticking", "plume": "writing with a pen on paper", "air qui passe": "a soft whoosh of air", "bois qui craque": "wood creaking",
        "couteau sur planche": "a knife chopping on a wooden cutting board", "affûtage": "sharpening a kitchen knife", "jet, brouillard": "a strong spray hissing out", "ressort": "a funny cartoon boing, elastic band twang",
        "ronflement": "someone snoring", "frigo": "opening a fridge door", "bulles": "bubbles in a glass", "appareil photo": "a camera taking a picture with flash", "machine": "a small machine running", "croquer": "biting something crunchy",
        "chose molle": "a wet splat", "éclatement": "a balloon popping", "voiture qui passe": "a car passing by fast", "rire": "a small evil laugh", "glace": "ice cracking", "tintement": "a small bell ding",
        "MUSIQUE": "music", "VOIX": "a person speaking", "BRUIT BLANC": "white noise, static hiss", "MÉTAL": "metal clanging", "SYNTHÉTISEUR": "electronic synthesizer beep", "MOTEUR": "a car engine"}
MUSIQUES = {"orchestre de documentaire": "orchestral documentary film score, strings and harp", "vrais violons": "a real string orchestra playing slowly", "synthé bon marché": "cheap synthesizer music", "jeu vidéo": "8-bit video game music",
            "nappe": "ambient drone", "bande-annonce": "epic cinematic trailer music", "harpe seule": "solo harp music", "flûte": "a flute melody", "film d'horreur": "horror movie tension music", "fausses notes": "out of tune music"}


def etroits(x, sr):
    """Sons étroits et aigus (1,8 à 9 kHz, 16 dB au-dessus du spectre voisin, 50 ms au moins) : [(instant, durée, fréquence)]. Un chant d'oiseau ou un insecte caché dans une « mer » ou un « vent » se voit ici."""
    import numpy as np
    from numpy.lib.stride_tricks import sliding_window_view
    from scipy.signal import resample_poly
    x = resample_poly(x, 1, sr // 24000)
    n, h, w = 1024, 256, np.hanning(1024)
    f = np.fft.rfftfreq(n, 1 / 24000)
    b = (f > 1800) & (f < 9000)
    fb, out, debut = f[b], [], None
    T = (len(x) - n) // h
    for t0 in range(0, T, 4000):
        ts = np.arange(t0, min(t0 + 4000, T))
        L = 20 * np.log10(np.abs(np.fft.rfft(np.stack([x[t * h:t * h + n] * w for t in ts]), axis=1))[:, b] + 1e-9)
        ex = L - np.median(sliding_window_view(np.pad(L, ((0, 0), (20, 20)), mode="edge"), 41, axis=1), axis=2)
        i = ex.argmax(1)
        ok, q = (ex[np.arange(len(ts)), i] > 16) & (L[np.arange(len(ts)), i] > -28), fb[i]
        for k in range(len(ts) + 1):
            c = k < len(ts) and ok[k] and (debut is None or abs(q[k] - q[k - 1]) < 450)
            if c and debut is None:
                debut = k
            elif not c and debut is not None:
                if k - debut >= 5:
                    out.append((float((ts[0] + debut) * h / 24000), float((k - debut) * h / 24000), int(np.median(q[debut:k]))))
                debut = None
        debut = None
    return out


def mesurer(ep):
    sys.path[:0] = [os.path.dirname(ICI), ICI]
    import numpy as np
    from film import montage as MO
    from film import son as SN
    from vf import loudness as LN
    from vf import voix as V
    f = MO.Film(ep)
    d = os.path.join(f.d, "sortie", "son")
    os.makedirs(d, exist_ok=True)
    v, lit, fx, Lv = SN.pistes(f, os.path.join(f.d, "sortie", "voix.npy"))
    q = SN.mixage(f)
    for n, x in (("fx", fx), ("musique", lit)):
        V.ecrire_wav(os.path.join(d, n + ".wav"), np.clip(x * 10 ** ((-20 - LN.integrated_lufs(x + 1e-9)) / 20), -1, 1))
    mix, info = V.mixer(v, lit, fx, ducking_db=q["effacement"], part_sfx=q["effacement_sons"])
    V.ecrire_wav(os.path.join(d, "mixage.wav"), mix)
    json.dump([dict(nom=p.nom, t0=p.t0, t1=p.t1) for p in f.plans], open(os.path.join(d, "plans.json"), "w"))
    h = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9) - Lv
    for p in f.plans:
        a, b = int(p.t0 * SN.SR), int(p.t1 * SN.SR)
        print(f"{p.t0:6.1f} s {p.nom:20s} bruitages {h(fx[a:b]):6.1f} dB, musique {h(lit[a:b]):6.1f} dB par rapport à la voix")
    g = 10 ** ((-20 - LN.integrated_lufs(fx + 1e-9)) / 20)
    E = {}
    for t, d_, q_ in etroits(fx.mean(1) * g, SN.SR):
        E.setdefault(f.plans[f.index(min(t, f.DUR - .1))].nom, []).append((round(t, 1), q_))
    print("\nsons étroits et aigus (chant, cri, insecte, tintement) : à comparer à ce qui existe déjà à ce moment du récit")
    for nom, L in E.items():
        print(f"  {nom:20s} {len(L):3d} : " + ", ".join(f"{t} s à {q_} Hz" for t, q_ in L[:6]))
    act = V.activite(v)
    n = int(.4 * SN.SR)
    k = len(v) // n
    e = lambda x: np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-9
    ev = e(SN.bp(v, 300, 4000))
    el = e(SN.bp(lit * 10 ** (q["effacement"] * act / 20)[:, None], 300, 4000).mean(1))
    ex = e(SN.bp(fx * 10 ** (q["effacement_sons"] * q["effacement"] * act / 20)[:, None], 300, 4000).mean(1))
    ok = ev > np.percentile(ev, 90) * .16
    ec = 20 * np.log10(ev / np.sqrt(el ** 2 + ex ** 2))
    print(f"\nvoix au-dessus du reste : {np.median(ec[ok]):.1f} dB en médiane, {np.percentile(ec[ok], 10):.1f} au 10e centile, {ec[ok].min():.1f} au pire")
    B = f.bruitages()
    for i in np.where(ok & (ec < 5.5))[0]:
        t = i * .4
        enc = [f"{par.get('cle', nom)} ({par.get('db', 0)})" for tt, nom, par, _ in B if tt - .05 <= t + .4 and tt + (par.get("d") or 2.5) >= t]
        print(f"{t:6.1f} s {f.plans[f.index(t + .2)].nom:20s} écart {ec[i]:5.1f} dB : musique à {20 * np.log10(ev[i] / el[i]):.0f} dB, bruitages à {20 * np.log10(ev[i] / ex[i]):.0f} dB : {', '.join(enc)}")
    return d


def ecouter(d):
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    import numpy as np
    import soundfile as sf
    import torch
    from transformers import ClapModel, ClapProcessor
    m, pr = ClapModel.from_pretrained("laion/larger_clap_general").eval(), ClapProcessor.from_pretrained("laion/larger_clap_general")
    vec = lambda o: o if isinstance(o, torch.Tensor) else o.pooler_output

    def nor(A):
        return (A / A.norm(dim=-1, keepdim=True)).numpy()

    def lire(n):
        x, sr = sf.read(os.path.join(d, n), always_2d=True)
        return x.mean(1).astype(np.float32), sr
    with torch.no_grad():
        for titre, E, fichier, F in (("bruitages", SONS, "fx.wav", [(p["nom"], p["t0"], p["t1"]) for p in json.load(open(os.path.join(d, "plans.json")))]), ("musique", MUSIQUES, "musique.wav", None)):
            x, sr = lire(fichier)
            T = nor(vec(m.get_text_features(**pr(text=list(E.values()), return_tensors="pt", padding=True))))
            print(f"\n{titre} : ce que le modèle reconnaît")
            for nom, a, b in F or [(f"{a} à {a + 10} s", a, a + 10) for a in range(0, int(len(x) / sr) - 9, 10)]:
                y = x[int(a * sr):int(b * sr)]
                s = T @ nor(vec(m.get_audio_features(**pr(audio=[y / (np.abs(y).max() + 1e-6) * .7], sampling_rate=sr, return_tensors="pt"))))[0]
                print(f"  {nom:20s} " + " ; ".join(f"{list(E)[i]} {s[i]:.2f}" for i in np.argsort(-s)[:4]), flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    if sys.argv[1] == "--ecouter":
        ecouter(sys.argv[2])
    else:
        d = mesurer(os.path.abspath(sys.argv[1]))
        if "--oreille" in sys.argv:
            py = next((p for p in PYTHONS if os.path.exists(p)), None)
            if not py:
                raise SystemExit("modèle d'écoute absent : python3 moteur/voix_libre.py installer qwen3-tts")
            subprocess.run([py, os.path.abspath(__file__), "--ecouter", d], check=True, stderr=subprocess.DEVNULL)
