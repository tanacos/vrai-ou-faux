# -*- coding: utf-8 -*-
"""Deuxième oreille : la voix montée d'un épisode, relue bloc par bloc par Whisper large-v3 (la prise a été vérifiée par Whisper medium).

    /opt/voix-kyutai/bin/python moteur/vf/seconde_oreille.py DOSSIER [bloc1 bloc2 …]

À lancer après la commande « voix » (sortie/voix.npy et chrono.json). Affiche, pour chaque bloc, le texte écrit puis ce qui est entendu : à comparer
à la lecture. Constaté le 28/12/2026 (oignon) : « l'alliinase » dit « la linanase » et « projettent » dit « projetant » étaient passés."""
import json
import os
import re
import sys

import numpy as np


def main(ep, seuls=()):
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    a = resample_poly(np.load(os.path.join(ep, "sortie", "voix.npy")).astype(np.float32), 1, 3).astype(np.float32)          # 48 -> 16 kHz
    blocs = json.load(open(os.path.join(ep, "chrono.json"), encoding="utf-8"))["blocs"]
    c = json.load(open(os.path.join(ep, "episode.json"), encoding="utf-8"))
    texte = [b.strip() for b in re.split(r"\n\s*\n", open(os.path.join(ep, c["narration"]), encoding="utf-8").read().strip())]
    m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 2)
    for (b, (s, e)), t in zip(blocs.items(), texte):
        if seuls and b not in seuls:
            continue
        seg, _ = m.transcribe(a[int(max(s - .12, 0) * 16000):int((e + .15) * 16000)], language="fr", beam_size=5)
        print(f"[{b}]\n  écrit   : {t}\n  entendu : {' '.join(q.text.strip() for q in seg)}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2:])
