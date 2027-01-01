#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fabrication d'un épisode de la série « UN RÉCIT, DEUX TEXTES » (la Bible et le Coran face à face), en documentaire animé.

Chaque épisode est un dossier : episode.json (voix, sources, légende), narration (texte lu, un paragraphe par bloc),
film.py (les plans animés, voir moteur/film/FILM.md), voix/ (prise + mots horodatés). La voix pilote tout : chaque
animation et chaque sous-titre se cale sur ses mots. Depuis le 26/12/2026, un épisode sans film.py est refusé (l'ancien
rendu, pictogrammes sur fond noir, est retiré à la demande de Nathan : « beaucoup plus visuel, un documentaire »).

  python3 series/textes/fabriquer.py provisoire DOSSIER   chronologie estimée, SANS voix (régler les scènes)
  python3 series/textes/fabriquer.py valider    DOSSIER   repères, bruitages, rythme des plans, durée
  python3 series/textes/fabriquer.py voix       DOSSIER   chronologie réelle + piste voix (prise requise)
  python3 series/textes/fabriquer.py images     DOSSIER S1 S2 …   images finales aux secondes données (sortie/images.jpg)
  python3 series/textes/fabriquer.py planches   DOSSIER [pas]     une image par seconde (sortie/planche_00.jpg…), pour la contre-vérification des images (≈ 2 min)
  python3 series/textes/fabriquer.py clarte     DOSSIER S1 S2 …   luminance de l'image et de ses deux moitiés : même lumière pour les deux textes
  python3 series/textes/fabriquer.py apercu     DOSSIER   planche (3 images par plan), audit des textes, mesures d'animation (≈ 5 min)
  python3 series/textes/fabriquer.py tout       DOSSIER   vidéo finale + contrôles (≈ 1 h pour 5 minutes de film ; les plans inchangés sont repris)
  python3 series/textes/fabriquer.py son        DOSSIER   refait seulement la bande-son de la vidéo finale + contrôles (≈ 5 min)

Sortie : <épisode>/sortie/ (video.mp4, audio.wav, planche.jpg, rapport.json). Codes : 0 conforme, 1 erreur de
préparation, 2 contrôle qualité en échec."""
import importlib.util
import json
import os
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "moteur"))

import numpy as np  # noqa: E402

from vf import voix as V  # noqa: E402
from vf import qc as QC  # noqa: E402


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def charger_module(path, nom):
    spec = importlib.util.spec_from_file_location(nom, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def conf(ep_dir):
    return json.load(open(os.path.join(ep_dir, "episode.json"), encoding="utf-8"))


def sortie(ep_dir):
    d = os.path.join(ep_dir, "sortie")
    os.makedirs(d, exist_ok=True)
    return d


def appliquer_retraits(ep_dir, c):
    """Phrases retirées de la prise après coup (correction de fond sans régénérer la voix) : « voix.retraits » =
    [{"bloc", "phrase"}], appliqués à la prise lue d'après « voix.narration_prise ». La narration finale (« narration »)
    doit être exactement ce texte moins ces phrases. Renvoie (prise, mots) à utiliser."""
    import re
    v = c["voix"]
    prise, mots = os.path.join(ep_dir, v["prise"]), os.path.join(ep_dir, v["mots"])
    if not v.get("retraits"):
        return prise, mots
    texte = open(os.path.join(ep_dir, v["narration_prise"]), encoding="utf-8").read()
    out = sortie(ep_dir)
    for k, r in enumerate(v["retraits"]):
        pa, pm = os.path.join(out, f"prise_retrait{k}.wav"), os.path.join(out, f"prise_retrait{k}_mots.json")
        rep = V.retirer_phrase(prise, mots, texte, c["blocs"], r["bloc"], r["phrase"], pa, pm)
        log(f"retrait ({r['bloc']}) : {rep['duree']:.2f} s retirées, coupes à {rep['niveau_coupe_db'][0]:.0f} et "
            f"{rep['niveau_coupe_db'][1]:.0f} dBFS (silence < {rep['seuil_silence_db']:.0f})")
        if max(rep["niveau_coupe_db"]) > rep["seuil_silence_db"] + 6:
            raise RuntimeError(f"retrait {k} : coupe dans la parole ({rep['niveau_coupe_db']})")
        texte = re.sub(r"[ \t]*(\[[^\]]*\][ \t]*)?" + re.escape(r["phrase"]), "", texte, count=1)
        prise, mots = pa, pm
    final = open(os.path.join(ep_dir, c["narration"]), encoding="utf-8").read()
    mots_a = [V.nettoyer_mot(m) for m in V.Narration.sans_balises(texte).split()]
    mots_b = [V.nettoyer_mot(m) for m in V.Narration.sans_balises(final).split()]
    if mots_a != mots_b:
        raise RuntimeError("la narration finale ne correspond pas à la prise moins les phrases retirées")
    return prise, mots


def cmd_voix(ep_dir):
    c = conf(ep_dir)
    v = c["voix"]
    prise, mots = appliquer_retraits(ep_dir, c)
    narr = V.Narration(open(os.path.join(ep_dir, c["narration"]), encoding="utf-8").read(), ids=c["blocs"])
    M = V.Montage(narr, prise, mots, tempo=v.get("tempo", 1.0), respirations=v.get("respirations"),
                  garder_pauses=v.get("pauses", 1.0), eclaircir=v.get("eclaircir", False),
                  traitement=v.get("traitement", "radio"), pause_max=v.get("pause_max_s"), egalisation=v.get("egalisation"))
    ch = M.chrono()
    if (c.get("voix_libre") or {}).get("debit"):                    # débit contrôlé par `valider`, bloc par bloc : les silences voulus entre les blocs ne comptent pas
        from vf import diction
        from vf.nombres import parlable
        paras = [p.strip() for p in open(os.path.join(ep_dir, c["narration"]), encoding="utf-8").read().split("\n\n") if p.strip()]
        m = diction.mesurer_blocs(M.voix, V.SR, ch["blocs"], {b: parlable(V.Narration.sans_balises(p)) for b, p in zip(c["blocs"], paras)}, M.silences_dedans)
        ch["diction"] = m
        log(f"diction : {m['syllabes_s']} syllabes/s, {m['mots_min_avec_silences']} mots/min silences compris, {round(m['part_silence'] * 100)} % de silence ; plus rapide {m['plus_rapide']}, "
            f"plus lent {m['plus_lent']}, plus longue pause dans une phrase {m['pause_max_s']} s ({m['pause_max_bloc']})")
    json.dump(ch, open(os.path.join(ep_dir, "chrono.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for b, fichier in (v.get("retouches") or {}).items():           # {bloc: fichier} : phrase redite après coup, chronologie et images inchangées (VOIX.md)
        M.voix = V.retoucher(M.voix, ch["blocs"], b, V.lire_audio(os.path.join(ep_dir, fichier)), v.get("tempo", 1.0))
        log(f"retouche : « {b} » remplacé par {fichier}")
    np.save(os.path.join(sortie(ep_dir), "voix.npy"), M.voix.astype(np.float32))
    log(f"voix : prise {ch['duree_prise']:.2f} s -> montée {ch['duree']:.2f} s, {len(ch['coupes'])} silences "
        f"raccourcis, alignement {ch['taux_alignement'] * 100:.0f} %, {len(ch['sous_titres'])} sous-titres")
    if ch["taux_alignement"] < 0.9:
        log("ATTENTION : moins de 90 % des mots du script retrouvés dans la transcription (mot sauté ou mal prononcé ?)")
    return ch


def sur_mesure(ep_dir, nom):
    return os.path.exists(os.path.join(ep_dir, nom))


def est_film(ep_dir):
    """Épisode en documentaire animé (film.py) : c'est la règle depuis le 26/12/2026."""
    return sur_mesure(ep_dir, "film.py")


def exiger_film(ep_dir):
    if not est_film(ep_dir):
        raise SystemExit("film.py manquant : depuis le 26/12/2026 chaque épisode est un documentaire animé (moteur/film/FILM.md, "
                         "modèle : series/textes/ep01/film.py). L'ancien rendu n'est plus utilisé pour cette série.")
    from film import fabrication as FB
    return FB


def cmd_tout_film(ep_dir):
    FB = exiger_film(ep_dir)
    t0 = time.time()
    c, out = conf(ep_dir), sortie(ep_dir)
    rapport = dict(serie=c["serie"], numero=c["numero"], debut=time.strftime("%Y-%m-%d %H:%M:%S"), rendu="film")
    ch = cmd_voix(ep_dir)
    r = FB.valider(ep_dir)
    if not r["ok"]:
        for e in r["erreurs"]:
            log("ERREUR :", e)
        raise SystemExit(1)
    bad, m0 = FB.apercu(ep_dir, out, cache=True)
    if not all(x["ok"] for x in m0):
        log("ÉCHEC avant rendu : images trop vides ou trop immobiles, voir ci-dessus")
        json.dump({**rapport, "statut": "contrôle qualité en échec", "controles": m0}, open(os.path.join(out, "rapport.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return 2
    f, mp4, son, m = FB.tout(ep_dir, out, os.path.join(out, "voix.npy"), bad)
    voix = np.load(os.path.join(out, "voix.npy")).astype(np.float64)
    checks = QC.run_narre(mp4, f.DUR, f.NF, bad, voix=voix, t0=c["voix"].get("avance_image_s", 0.3), size_max_mb=95.0) + m
    ok = all(x["ok"] for x in checks)
    for x in checks:
        log(("OK   " if x["ok"] else "ÉCHEC"), f"{x['controle']} : {x['detail']}")
    sauts = FB.a_coups(mp4, f)
    for t, nom, e, m_ in sauts:                                                      # élément qui surgit, éclair : regarder l'image, corriger si ce n'est pas voulu
        log(f"À REGARDER : saut d'une image à {t:.2f} s, plan « {nom} » (écart {e} contre {m_} autour)")
    rapport.update(statut="conforme" if ok else "contrôle qualité en échec", controles=checks, duree_video=f.DUR, plans=len(f.plans), bande_son=son, sauts_a_regarder=sauts,
                   voix=dict(duree_prise=ch["duree_prise"], duree_montee=ch["duree"], alignement=ch["taux_alignement"], tempo=c["voix"].get("tempo", 1.0)),
                   fin=time.strftime("%Y-%m-%d %H:%M:%S"), duree_fabrication_s=round(time.time() - t0))
    json.dump(rapport, open(os.path.join(out, "rapport.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    log(f"terminé en {time.time() - t0:.0f} s : {rapport['statut']}")
    return 0 if ok else 2


def cmd_son(ep_dir):
    """Refait seulement la bande-son de la vidéo déjà fabriquée (BANDE_SON, MIXAGE ou MUSIQUE changés) : l'image est recopiée telle quelle, puis tous les contrôles sont refaits (≈ 5 min)."""
    FB = exiger_film(ep_dir)
    from film import montage as MO
    from film import son as SO
    t0 = time.time()
    c, out = conf(ep_dir), sortie(ep_dir)
    f, mp4, npy, wav = MO.Film(ep_dir), os.path.join(out, "video.mp4"), os.path.join(out, "voix.npy"), os.path.join(out, "audio.wav")
    son = SO.rendre(f, npy, wav)
    FB.remplacer_son(mp4, wav)
    m = FB.mesurer_video(mp4, f)
    q = son["clarte"]
    m.append(dict(controle="voix claire", ok=q["mediane_db"] >= 10 and q["centile10_db"] >= 3, detail=f"voix au-dessus de la musique et des bruitages : {q['mediane_db']} dB en médiane, {q['centile10_db']} dB au 10e centile (minimum 10 et 3)"))
    checks = QC.run_narre(mp4, f.DUR, f.NF, {}, voix=np.load(npy).astype(np.float64), t0=c["voix"].get("avance_image_s", 0.3), size_max_mb=95.0) + m
    for x in checks:
        log(("OK   " if x["ok"] else "ÉCHEC"), f"{x['controle']} : {x['detail']}")
    ok = all(x["ok"] for x in checks)
    p = os.path.join(out, "rapport.json")
    r = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    r.update(statut="conforme" if ok else "contrôle qualité en échec", controles=checks, bande_son=son, son_refait=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(r, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    log(f"son refait en {time.time() - t0:.0f} s : {r['statut']}")
    return 0 if ok else 2


def principal(a, aide=None):
    """Commandes communes aux séries en film (les fabriquer.py des autres séries l'appellent après avoir remplacé cmd_voix et exiger_film)."""
    if len(a) < 2:
        print(aide or __doc__)
        return 1
    cmd, ep = a[0], os.path.abspath(a[1])
    if cmd == "provisoire":
        from rp import provisoire as PV
        PV.main(ep)
    elif cmd == "valider":
        r = exiger_film(ep).valider(ep)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 2
    elif cmd == "images":
        exiger_film(ep)
        from film import montage as MO
        ts = [float(x) for x in a[2:]]
        print(MO.Film(ep).planche(os.path.join(sortie(ep), "images.jpg"), ts, cols=min(len(ts), 4), tw=540 if len(ts) < 5 else 420))
    elif cmd == "planches":
        exiger_film(ep)
        from film import montage as MO
        f = MO.Film(ep)
        ts = [float(x) for x in np.arange(0, f.DUR - .02, float(a[2]) if len(a) > 2 else 1.0)]
        for k in range(0, len(ts), 50):
            print(f.planche(os.path.join(sortie(ep), f"planche_{k // 50:02d}.jpg"), ts[k:k + 50], cols=10, tw=200), flush=True)
    elif cmd == "clarte":
        exiger_film(ep)
        from film import montage as MO
        f = MO.Film(ep)
        for t in map(float, a[2:]):
            l = (f.frame(int(round(t * 30))).astype(np.float32) / 255) @ np.float32((.2126, .7152, .0722))
            print(f"{t:6.1f} s  {f.plans[f.index(t)].nom:18s} image {l[:1500].mean():.2f}   moitié gauche {l[:1030, :530].mean():.2f}   moitié droite {l[:1030, 550:].mean():.2f}", flush=True)
    elif cmd == "apercu":
        bad, m = exiger_film(ep).apercu(ep, sortie(ep))
        return 0 if not bad and all(x["ok"] for x in m) else 1
    elif cmd == "tout":
        return cmd_tout_film(ep)
    elif cmd == "voix":
        cmd_voix(ep)
    elif cmd == "son":
        return cmd_son(ep)
    else:
        print(aide or __doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
