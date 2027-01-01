#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fabrication d'un épisode de « LA SCIENCE DANS L'ASSIETTE » en documentaire animé (papier découpé, plein écran).

Chaque épisode est un dossier : episode.json (voix, sources, légende), narration (texte lu, un paragraphe par bloc), film.py (les plans
animés : moteur/film/FILM.md, section « Cuisine » ; modèles : ep01 et ep02), voix/ (prise + mots horodatés). La voix pilote tout : chaque
animation et chaque sous-titre se cale sur ses mots. Depuis le 28/12/2026, un épisode sans film.py est refusé (demande de Nathan : les
animations du documentaire « UN RÉCIT, DEUX TEXTES », et une voix plus rapide et plus fluide).

  python3 series/assiette/fabriquer.py provisoire DOSSIER   chronologie estimée, SANS voix (régler les plans)
  python3 series/assiette/fabriquer.py valider    DOSSIER   repères, bruitages, rythme des plans, durée, débit de la voix
  python3 series/assiette/fabriquer.py voix       DOSSIER   chronologie réelle + piste voix (prise requise) + mesure de la diction
  python3 series/assiette/fabriquer.py images     DOSSIER S1 S2 …   images finales aux secondes données (sortie/images.jpg)
  python3 series/assiette/fabriquer.py planches   DOSSIER [pas]     une image par seconde (sortie/planche_00.jpg…)
  python3 series/assiette/fabriquer.py apercu     DOSSIER   planche (3 images par plan), audit des textes, mesures d'animation (≈ 5 min)
  python3 series/assiette/fabriquer.py tout       DOSSIER   vidéo finale + contrôles (≈ 20 min)
  python3 series/assiette/fabriquer.py son        DOSSIER   refait seulement la bande-son de la vidéo finale + contrôles

Sortie : <épisode>/sortie/ (video.mp4, audio.wav, planche.jpg, rapport.json). Codes : 0 conforme, 1 erreur de préparation, 2 contrôle
qualité en échec. La chaîne est celle de series/textes/fabriquer.py ; seule la mesure de la diction est propre à cette série."""
import importlib.util
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("chaine_film", os.path.join(os.path.dirname(ICI), "textes", "fabriquer.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)                                          # ajoute aussi moteur/ au chemin

import numpy as np  # noqa: E402

from vf import diction  # noqa: E402
from vf import voix as V  # noqa: E402
from vf.nombres import parlable  # noqa: E402

_voix = F.cmd_voix


def exiger_film(ep_dir):
    if not F.est_film(ep_dir):
        raise SystemExit("film.py manquant : depuis le 28/12/2026 chaque épisode est un documentaire animé (moteur/film/FILM.md, section "
                         "« Cuisine » ; modèles : series/assiette/ep01/film.py et ep02/film.py). L'ancien rendu n'est plus utilisé.")
    from film import fabrication as FB
    return FB


def cmd_voix(ep_dir):
    """Chronologie réelle, puis diction de la voix montée (débit, pauses), gardée dans chrono.json : `valider` la contrôle."""
    ch = _voix(ep_dir)
    c = F.conf(ep_dir)
    texte = V.Narration.sans_balises(open(os.path.join(ep_dir, c["narration"]), encoding="utf-8").read())
    m = diction.mesurer(np.load(os.path.join(F.sortie(ep_dir), "voix.npy")), V.SR, parlable(texte))
    ch["diction"] = m
    json.dump(ch, open(os.path.join(ep_dir, "chrono.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    F.log(f"diction : {m['syllabes_s']} syllabes/s (pauses exclues), {m['mots_min']} mots/min, {m['pauses_min']} pauses/min, plus longue pause {m['pause_max_s']} s, "
          f"étendue mélodique {m['melodie_dt']} demi-tons")
    return ch


F.exiger_film, F.cmd_voix = exiger_film, cmd_voix

if __name__ == "__main__":
    sys.exit(F.principal(sys.argv[1:], __doc__))
