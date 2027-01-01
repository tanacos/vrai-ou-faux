#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fabrication d'un épisode de « Vrai ou faux ? » en film animé de papier découpé (depuis le 01/01/2027, demande de Nathan : « le même niveau de
professionnalisme et de détail sur les autres vidéos »). L'ancien rendu (pictogrammes sur fond sombre, moteur/fabriquer.py) ne sert plus.

Un épisode est un dossier episodes/NNN-slug : episode.json (idées, verdicts, sources, voix, légende), narration.txt (texte lu, un paragraphe par bloc),
film.py (les plans animés : moteur/film/FILM.md, section « Quiz » ; modèle : 024-chaudfroid), voix/ (prise + mots horodatés).

  python3 episodes/fabriquer.py provisoire DOSSIER   chronologie estimée, SANS voix (régler les plans)
  python3 episodes/fabriquer.py valider    DOSSIER   repères, bruitages, rythme des plans, durée
  python3 episodes/fabriquer.py voix       DOSSIER   chronologie réelle + piste voix (prise requise) + mesure de la diction
  python3 episodes/fabriquer.py images     DOSSIER S1 S2 …   images finales aux secondes données (sortie/images.jpg)
  python3 episodes/fabriquer.py planches   DOSSIER [pas]     une image par seconde, pour la contre-vérification
  python3 episodes/fabriquer.py apercu     DOSSIER   planche, audit des textes, mesures d'animation
  python3 episodes/fabriquer.py tout       DOSSIER   vidéo finale + contrôles
  python3 episodes/fabriquer.py son        DOSSIER   refait seulement la bande-son de la vidéo finale + contrôles

Sortie : DOSSIER/sortie/ (video.mp4, audio.wav, planche.jpg, rapport.json). La chaîne est celle de series/textes/fabriquer.py."""
import importlib.util
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("chaine_assiette", os.path.join(os.path.dirname(ICI), "series", "assiette", "fabriquer.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)                                          # la chaîne des films + la mesure de la diction
F = A.F


def exiger_film(ep_dir):
    if not F.est_film(ep_dir):
        raise SystemExit("film.py manquant : depuis le 01/01/2027 chaque « Vrai ou faux ? » est un film animé (moteur/film/FILM.md, section « Quiz » ; "
                         "modèle : episodes/024-chaudfroid/film.py). L'ancien rendu n'est plus utilisé.")
    from film import fabrication as FB
    return FB


A.exiger_film = F.exiger_film = exiger_film

if __name__ == "__main__":
    sys.exit(F.principal(sys.argv[1:], __doc__))
