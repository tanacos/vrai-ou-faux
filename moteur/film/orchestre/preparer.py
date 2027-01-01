# -*- coding: utf-8 -*-
"""Notes d'un vrai orchestre de chambre (VS Chamber Orchestra: Community Edition, Versilian Studios, CC0 1.0 : https://github.com/sgossner/VSCO-2-CE) -> .ogg légers + notes.json.

    python preparer.py DOSSIER_DES_WAV [pupitre …]      (télécharge ce qui manque ; environnement avec numpy, soundfile et ffmpeg ; sans nom de pupitre : tous)

Les noms de fichiers de la banque comptent les octaves une plus bas (« C3 » = do du milieu) pour les cordes d'ensemble, la contrebasse, la flûte et la clarinette ; pas pour la harpe."""
import json
import os
import re
import subprocess
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

ICI = os.path.dirname(os.path.abspath(__file__))
BASE = "https://raw.githubusercontent.com/sgossner/VSCO-2-CE/master/"
N = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
#            clé         dossier de la banque                 octave  durée gardée
PUPITRES = {"violons": ("Strings/Violin Section/susVib", 12, 9.0), "altos": ("Strings/Viola Section/susvib", 12, 9.0), "violoncelles": ("Strings/Cello Section/susvib", 12, 9.0),
            "contrebasse": ("Strings/Solo Contrabass/SusVib", 12, 9.0), "violons_trem": ("Strings/Violin Section/Trem", 12, 8.0), "altos_trem": ("Strings/Viola Section/trem", 12, 8.0),
            "violoncelles_trem": ("Strings/Cello Section/trem", 12, 8.0), "harpe": ("Strings/Harp", 0, 6.0), "flute": ("Woodwinds/Flute/expvib", 12, 9.0),
            # quiz « Vrai ou faux ? » : cordes pincées, lames et petites percussions
            "pizz_graves": ("Strings/Cello Section/pizzT", 12, 2.2), "pizz_altos": ("Strings/Viola Section/pizz", 12, 1.6), "pizz_violons": ("Strings/Violin Section/Pizz", 12, 1.4),
            "marimba": ("Percussion/Marimba", 12, 2.4), "carillon": ("Percussion/Glock", 12, 3.2),
            # cuisine : vents comiques (piqués) et trompette bouchée du détective
            "basson": ("Woodwinds/Bassoon/stac", 12, .9), "clarinette": ("Woodwinds/Clarinet/stac", 12, .9), "trompette_bouchee": ("Brass/Trumpet/harmonM-sus", 12, 4.0)}
PINCES = ("harpe", "pizz_graves", "pizz_altos", "pizz_violons", "marimba", "carillon", "basson", "clarinette")   # notes qui s'éteignent seules : niveau réglé sur l'attaque
PERCU = {"grosse_caisse": ("Percussion/BDrumNewhit_v2_rr1_Sum.wav", 4.0), "grosse_caisse_forte": ("Percussion/BDrumNewhit_v4_rr1_Sum.wav", 5.0),
         "tambourin": ("Percussion/Tamb1-Hit_v1_rr1_Sum.wav", .7), "grelots": ("Percussion/Sleighbells_Hit_v1_rr1_Mid.wav", .9), "claves": ("Percussion/Claves1_Hit_v2_rr1_Sum.wav", .5),
         "timbale": ("Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav", 3.0), "guiro": ("Percussion/Guiro-Hit_v1_rr1_Sum.wav", .6), "guiro_vif": ("Percussion/Guiro-Fast_v1_Sum.wav", 1.2),
         "caisse_claire": ("Percussion/Snare2-taps_v2_rr1_Sum.wav", .5), "roulement": ("Percussion/Snare2-rollNS_v3_rr1_Sum.wav", 2.4), "triangle": ("Percussion/Triangle6-HitFM_v1_rr1_Sum.wav", 2.0)}


def main(src, seuls=()):
    liste = [x.strip() for x in open(os.path.join(src, "liste.txt"), encoding="utf-8") if x.strip()]
    T = []
    for cle, (dos, dec, d) in PUPITRES.items():
        if seuls and cle not in seuls:
            continue
        vus = {}
        for p in liste:
            if not p.startswith(dos + "/"):
                continue
            m = re.search(r"_([A-G]#?)(\d)(?:_|\.)", p)
            if not m:
                continue
            force = "p" if "_v1" in p or "_p" in p.lower() else "f"
            midi = 12 * (int(m[2]) + 1) + N[m[1]] + dec
            if (midi, force) in vus:
                continue
            vus[midi, force] = p
            T.append((cle, midi, force, p, d))
    T += [(k, None, "f", p, d) for k, (p, d) in PERCU.items() if not seuls or k in seuls]

    def faire(x):
        cle, midi, force, p, d = x
        loc = os.path.join(src, p.replace("/", "__").replace(" ", "_"))
        if not os.path.exists(loc):
            subprocess.run(["curl", "-sfL", "--retry", "3", "-o", loc, BASE + urllib.parse.quote(p)], check=True)
        a, sr = sf.read(loc, dtype="float64", always_2d=True)
        h = int(.01 * sr)
        e = np.sqrt((a[:len(a) // h * h].mean(1).reshape(-1, h) ** 2).mean(1))
        i = int(np.argmax(e > e.max() * .02)) * h                                              # le silence avant l'attaque
        a = a[max(i - h, 0):][:int(d * sr)]
        ref = np.sqrt((a[int(.4 * sr):int(3 * sr)] ** 2).mean()) if cle not in PERCU and cle not in PINCES else np.abs(a).max() / 4
        a = a * (10 ** (-26 / 20) / max(ref, 1e-6))
        n = int(min(.35, .25 * len(a) / sr) * sr)
        a[-n:] *= np.linspace(1, 0, n)[:, None]
        nom = f"{cle}_{midi if midi is not None else 'x'}_{force}.ogg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f64le", "-ar", str(sr), "-ac", str(a.shape[1]), "-i", "-", "-c:a", "libvorbis", "-q:a", "3", os.path.join(ICI, nom)], input=np.clip(a, -1, 1).tobytes(), check=True)
        return cle, midi, force, nom, round(len(a) / sr, 2)
    with ThreadPoolExecutor(2) as ex:
        R = list(ex.map(faire, T))
    fic = os.path.join(ICI, "notes.json")
    J = {k: v for k, v in json.load(open(fic, encoding="utf-8"))["pupitres"].items() if k not in {r[0] for r in R}} if seuls and os.path.exists(fic) else {}
    for cle, midi, force, nom, d in R:
        J.setdefault(cle, []).append(dict(midi=midi, force=force, fichier=nom, duree=d))
    json.dump(dict(source="VS Chamber Orchestra: Community Edition (VSCO 2 CE), Versilian Studios", adresse="https://github.com/sgossner/VSCO-2-CE", licence="CC0 1.0 (domaine public)", pupitres=J),
              open(os.path.join(ICI, "notes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in J.items()})


if __name__ == "__main__":
    main(sys.argv[1], tuple(sys.argv[2:]))
