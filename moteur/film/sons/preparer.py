# -*- coding: utf-8 -*-
"""Prépare les sons du film : enregistrements CC0 de FSD50K (copie des clips de freesound.org, étiquetés à la main) -> .ogg coupés, nettoyés, mis au même niveau, avec leur fiche.

    python preparer.py [clé …]      (environnement avec numpy, scipy, soundfile et ffmpeg ; ≈ 1 min)

Ajouter un son : une ligne dans SONS = clé : (numéro freesound, type, début, fin, coupe-bas en Hz, coupe-haut ou 0, ce qu'on entend)."""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy import signal

ICI = os.path.dirname(os.path.abspath(__file__))
BASE = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/"
SONS = {
    # ambiances
    "vent_fort": ("344887", "ambiance", 0, 19.6, 55, 0, "vent fort dans un désert"),
    "vent_creux": ("113173", "ambiance", 0, 11.1, 45, 0, "vent qui hurle dans un lieu vide (tonal : pris pour un synthétiseur, à éviter ou très bas)"),
    "roseaux": ("411846", "ambiance", .5, 10, 250, 0, "vent dans des roseaux (sonne comme la pluie : préférer vent_feuilles)"),
    "feuilles": ("347557", "ambiance", 0, 18.8, 180, 0, "feuillage remué (sonne comme la pluie : préférer vent_feuilles)"),
    "vent_feuilles": ("336652", "ambiance", 0, 10.2, 300, 9000, "vent dans des feuilles"),
    "mer": ("404684", "ambiance", 1.5, 29.5, 70, 0, "mer calme, vagues régulières"),
    "ressac": ("388408", "ambiance", 0, 20.5, 60, 0, "vagues qui montent sur le sable et se retirent"),
    "clapotis": ("364694", "ambiance", 0, 21.5, 90, 0, "eau d'un lac contre des rochers"),
    "grosse_mer": ("222468", "ambiance", 0, 14.6, 40, 0, "grosse mer contre la côte"),
    "cascade": ("352902", "ambiance", 0, 21.4, 40, 0, "grande chute d'eau"),
    "ruisseau": ("238506", "ambiance", 0, 20, 120, 0, "petit ruisseau"),
    "feu": ("400900", "ambiance", .5, 25.5, 110, 0, "petit feu de bois qui crépite"),
    "eau_profonde": ("190918", "ambiance", 0, 18.8, 60, 1100, "eau entendue par un hydrophone"),
    "bulles": ("213566", "ambiance", 0, 15.8, 90, 0, "bulles et gargouillis"),
    "mouettes": ("174903", "ambiance", 5.5, 17, 700, 0, "mouettes"),
    "oiseaux": ("254081", "ambiance", 0, 21.6, 1300, 0, "petits oiseaux qui chantent"),
    "cigales": ("243044", "ambiance", 0, 16.5, 400, 0, "insectes d'un soir chaud"),
    "grillons": ("202749", "ambiance", 0, 16, 1500, 0, "grillons, la nuit"),
    "clochettes": ("184477", "ambiance", 0, 22.3, 250, 0, "cloches d'un troupeau en marche"),
    "sabots": ("159498", "ambiance", .5, 8.4, 60, 0, "deux bêtes qui marchent sur un chemin de terre"),
    "pluie": ("101676", "ambiance", 0, 13.3, 150, 0, "pluie régulière"),
    "horloge": ("209535", "ambiance", 0, 8.8, 140, 0, "mécanisme d'horloge"),
    "plume": ("138081", "ambiance", 0, 7.7, 150, 0, "plume ou stylo sur du papier"),
    "gravier": ("267499", "ambiance", .3, 8.9, 70, 0, "pas sur du gravier"),
    "sable": ("74924", "ambiance", .2, 6.9, 110, 0, "pas sur une plage (peu reconnaissable : préférer gravier, aigu=3000)"),
    # coups
    "souffle_bougie": ("406645", "coup", 2.2, 3.4, 110, 0, "quelqu'un souffle une bougie"),
    "allumette": ("160485", "coup", 0, 2.4, 90, 0, "allumette qu'on craque"),
    "grince": ("104097", "coup", .15, 2.0, 150, 0, "petit grincement de charnière"),
    "page": ("211246", "coup", .3, 1.7, 160, 0, "feuille qu'on tourne"),
    "page2": ("382654", "coup", 14.9, 16.9, 200, 0, "pages qu'on fait défiler"),
    "parchemin": ("112579", "coup", 0, 2.4, 120, 0, "vieille feuille épaisse qu'on déplie"),
    "parchemin2": ("112579", "coup", 4.9, 7.9, 120, 0, "vieille feuille épaisse qu'on déplie"),
    "goutte": ("249806", "coup", .1, 1.5, 200, 0, "goutte d'eau dans une grotte"),
    "goutte2": ("249806", "coup", 1.9, 3.6, 200, 0, "goutte d'eau dans une grotte"),
    "rocher_eau": ("378262", "coup", .8, 3.3, 60, 0, "gros rocher dans une rivière"),
    "eboulis": ("132929", "coup", 1.0, 7.4, 45, 0, "gravats qui roulent"),
    "grondement": ("234736", "coup", 1.2, 9.8, 28, 400, "fin de tonnerre, très grave"),
    "tonnerre": ("187772", "coup", 5.5, 18, 35, 0, "tonnerre au loin"),
    "buisson": ("168423", "coup", .2, 1.9, 180, 0, "branches et feuilles qu'on écarte"),
    "feuillage_monte": ("368453", "coup", 2.6, 8.5, 200, 0, "feuilles de plus en plus agitées"),
    "bois": ("159645", "coup", .3, 2.2, 120, 0, "bois qui craque"),
    "plouf": ("320330", "coup", 1.95, 5.8, 55, 0, "quelqu'un saute dans l'eau"),
    "envol": ("146328", "coup", 0, 2.2, 160, 0, "battements d'ailes"),
    "ailes": ("120107", "coup", .9, 3.6, 140, 0, "ailes d'un pigeon, de près"),
    "pinson": ("122618", "coup", 2.3, 3.75, 900, 0, "un pinson chante sa phrase"),
    "pinson2": ("122618", "coup", 9.6, 11.1, 900, 0, "le pinson recommence"),
    "passage": ("423792", "coup", .3, 1.7, 80, 0, "souffle d'air qui passe"),
    "bol": ("202003", "coup", 0, 12, 90, 0, "bol chantant"),
    "bol_doux": ("170669", "coup", 0, 11, 200, 0, "bol chantant aigu, très doux (seul, pris pour un bip)"),
    "gong": ("194432", "coup", 0, 14, 40, 0, "gong"),
    "porte": ("273466", "coup", .2, 4.7, 60, 0, "grande porte de bois qui s'ouvre"),
    "porte2": ("125956", "coup", .2, 4.8, 70, 0, "porte qui grince longuement"),
    "verre": ("104815", "coup", 0, 1.0, 400, 0, "verre qu'on fait tinter"),
    "moutons": ("428103", "coup", .4, 5.4, 160, 0, "moutons"),
    "moutons2": ("428103", "coup", 10.3, 13.2, 160, 0, "moutons"),
    "vache": ("233130", "coup", .2, 3.2, 90, 0, "vache"),
    # froid, verre, mécanique (quiz et cuisine, depuis le 01/01/2027)
    "grelots": ("369506", "coup", .04, .9, 300, 0, "grelots de traîneau, un coup"),
    "grelots_trot": ("235465", "ambiance", .08, 8.2, 300, 0, "grelots au trot"),
    "glace_craque": ("177214", "coup", 1.0, 2.35, 120, 0, "glace qui craque"),
    "glace_clac": ("262635", "coup", .10, .75, 200, 0, "un craquement sec de glace"),
    "gel": ("262632", "ambiance", 0, 10, 150, 0, "petits craquements dans un bloc de glace"),
    "glacon": ("119917", "coup", 1.34, 2.8, 120, 0, "glaçons qui tombent dans un verre"),
    "glacons_verre": ("406249", "ambiance", .15, 4.7, 200, 0, "glaçons remués dans un verre d'eau"),
    "ascenseur": ("263829", "ambiance", 5.6, 19.8, 40, 0, "vieil ascenseur en marche"),
    "ding": ("394795", "coup", .04, 1.2, 200, 0, "un « ding »"),
    "impact": ("430977", "coup", 0, 2.5, 30, 1200, "gros choc sourd"),
    "planche": ("104003", "coup", .24, 1.8, 60, 0, "planche qui tombe dans une grande salle"),
    "volet": ("270879", "coup", .30, .50, 200, 0, "un clac de volet mécanique"),
    "treuil": ("395042", "ambiance", 0, 6.7, 90, 0, "manivelle d'une vieille machine"),
    "enclume": ("386102", "coup", 0, 1.6, 400, 0, "marteau sur une enclume, très clair"),
    "pop": ("212974", "coup", 1.82, 2.12, 120, 0, "un « pop »"),
    "tic": ("417593", "coup", 0, .40, 300, 0, "un tic d'horloge"),
    "claves": ("368522", "coup", 0, .35, 200, 0, "deux bouts de bois qu'on cogne"),
    "corde_air": ("389771", "coup", .30, .95, 80, 0, "corde qui fouette l'air"),
    "neige_pas": ("379212", "ambiance", 1.4, 6.4, 80, 0, "pas dans la neige profonde"),
    "grenouilles": ("103049", "ambiance", 0, 25, 150, 0, "grenouilles d'un étang"),
    "lion": ("223978", "coup", 7.1, 9.2, 40, 0, "lion qui gronde"),
    # cuisine
    "tchac": ("269483", "coup", .08, .62, 70, 0, "un coup de lame franc sur une planche"),
    "oignon_coupe": ("360649", "coup", 11.10, 11.58, 90, 0, "un oignon tranché sur la planche"),
    "hachage": ("378689", "ambiance", .40, 11.9, 90, 0, "couteau qui hache très vite sur une planche"),
    "croque": ("144166", "coup", .02, 1.35, 150, 0, "on croque dans quelque chose de croustillant"),
    "affute": ("322437", "ambiance", .05, 8.7, 200, 0, "couteau de boucher passé sur le fusil, aller-retour réguliers (un coup toutes les 0,26 s)"),
    "lame_air": ("394338", "coup", .10, 1.7, 200, 0, "lame qu'on dégaine, elle tinte"),
    "lames_choc": ("118796", "coup", .02, 1.5, 150, 0, "deux lames qui se heurtent"),
    "pose": ("164582", "coup", .14, .80, 45, 0, "petit choc sourd : un légume posé sur le bois"),
    "mijote": ("411761", "ambiance", .6, 19.8, 120, 3200, "petits bouillons dans une casserole"),
    "paille": ("139769", "ambiance", .05, 10.6, 120, 0, "bulles soufflées à la paille"),
    "ronfle": ("108519", "ambiance", .5, 5.0, 90, 0, "ronflement de dessin animé"),
    "extincteur": ("155516", "ambiance", .3, 11.5, 120, 0, "jet puissant, façon extincteur"),
    "cocotte": ("383368", "ambiance", 0, 10, 200, 0, "cocotte sous pression qui siffle"),
    "pschitt": ("178751", "coup", .98, 1.75, 250, 0, "un coup de vaporisateur"),
    "evier": ("273223", "ambiance", 3.5, 27, 120, 0, "eau qui éclabousse dans un évier"),
    "fontaine": ("251002", "ambiance", .4, 6.4, 120, 0, "petite fontaine"),
    "couic": ("240015", "coup", .15, 1.2, 300, 0, "jouet de bain qu'on presse"),
    "splat": ("402402", "coup", .02, .6, 90, 0, "quelque chose de mou qui s'écrase"),
    "splat2": ("148972", "coup", .14, .7, 90, 0, "fruit écrasé"),
    "vitre": ("148948", "coup", .42, 3.6, 150, 0, "doigt mouillé qui glisse et couine sur une vitre"),
    "frigo_ouvre": ("427089", "coup", 1.30, 3.5, 60, 0, "porte de frigo qu'on ouvre, les bouteilles tintent"),
    "frigo_ferme": ("427089", "coup", 4.30, 5.9, 50, 0, "porte de frigo qui claque"),
    "frigo_ronron": ("413566", "ambiance", 0, 15.9, 40, 2500, "frigo qui ronronne"),
    "flash": ("142906", "coup", 2.72, 4.5, 200, 0, "photo au flash"),
    "polaroid": ("151795", "coup", 1.05, 3.9, 150, 0, "appareil à développement instantané qui sort la photo"),
    "machine": ("136878", "ambiance", 0, 5.0, 60, 0, "petite machine qui tourne en rythme"),
    "engrenages": ("336328", "ambiance", 0, 12.2, 90, 0, "roues dentées d'une vieille horloge"),
    "gloup": ("418853", "coup", .06, .62, 90, 0, "une gorgée avalée"),
    "rire_mechant": ("344992", "coup", .46, 2.7, 120, 0, "petit rire de méchant"),
    "gloussement": ("343991", "coup", .12, .8, 200, 0, "gloussement"),
    "arc": ("396240", "ambiance", .25, 4.5, 200, 0, "étincelles d'un arc électrique"),
    "voiture": ("350674", "coup", 4.6, 10.4, 50, 0, "voiture lancée qui passe"),
    "caoutchouc": ("332675", "coup", .05, .95, 200, 0, "caoutchouc qu'on frotte"),
    "caoutchouc2": ("185830", "ambiance", .75, 3.05, 200, 0, "caoutchouc qui se tend et couine"),
    "ballon": ("324535", "coup", .40, 1.2, 60, 0, "ballon qui éclate"),
    "hourra": ("162395", "coup", .08, 1.9, 200, 0, "quelques amis crient leur joie"),
    "tissu": ("389170", "coup", .10, .62, 80, 0, "tissu qui claque dans l'air"),
    "elastique": ("173054", "coup", .15, 1.6, 80, 0, "élastique de guitare jouet : rebond comique"),
    "elastique2": ("173047", "coup", .18, 1.5, 70, 0, "élastique de guitare jouet, plus grave"),
    "poele": ("405753", "ambiance", .9, 7.5, 200, 0, "eau froide dans une poêle brûlante"),
    "hochet": ("86127", "ambiance", .22, 2.1, 400, 0, "hochet secoué : des dents qui claquent"),
}


def filtrer(x, sr, bas, haut):
    if bas:
        x = signal.sosfiltfilt(signal.butter(2, bas, "highpass", fs=sr, output="sos"), x)
    if haut:
        x = signal.sosfiltfilt(signal.butter(3, haut, "lowpass", fs=sr, output="sos"), x)
    return x


def niveau(x, sr, pas):
    h = max(int(pas * sr), 1)
    return np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-14)


def main(seuls):
    fic = os.path.join(ICI, "fiches.json")
    F = json.load(open(fic, encoding="utf-8")) if os.path.exists(fic) else {}
    cat = json.load(open(os.environ.get("CATALOGUE", os.path.join(ICI, "catalogue.json")), encoding="utf-8")) if os.path.exists(os.environ.get("CATALOGUE", os.path.join(ICI, "catalogue.json"))) else {}
    for cle, (num, typ, a, b, bas, haut, quoi) in SONS.items():
        if seuls and cle not in seuls:
            continue
        loc = os.path.join(os.environ.get("BRUTS", "/nulle/part"), num + ".wav")
        if not os.path.exists(loc):
            loc = os.path.join(tempfile.gettempdir(), num + ".wav")
            for sp in ("dev", "eval"):
                if subprocess.run(["curl", "-sfL", "--retry", "3", "-o", loc, f"{BASE}clips/{sp}/{num}.wav"]).returncode == 0:
                    break
        x, sr = sf.read(loc, dtype="float64")
        x = x.mean(1) if x.ndim > 1 else x
        x = filtrer(x, sr, bas, haut)[int(a * sr):int(b * sr)]
        if typ == "ambiance":
            x *= 10 ** (-26 / 20) / np.percentile(niveau(x, sr, .4), 80)                     # niveau habituel, pas celui des pointes
            x = np.tanh(x / .9) * .9
        else:
            n = int(.012 * sr)
            x[:n // 4] *= np.linspace(0, 1, n // 4)
            x[-n * 6:] *= np.linspace(1, 0, n * 6) ** 1.5
            x *= 10 ** (-14 / 20) / niveau(x, sr, .05).max()
            x = np.tanh(x / .85) * .85
        o = os.path.join(ICI, cle + ".ogg")
        with tempfile.NamedTemporaryFile(suffix=".wav") as t:
            sf.write(t.name, x, sr, subtype="FLOAT")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", t.name, "-ac", "1", "-c:a", "libvorbis", "-q:a", "6", o], check=True)
        q = cat.get(num, {})
        F[cle] = dict(fichier=cle + ".ogg", type=typ, entend=quoi, duree=round(len(x) / sr, 2), source=f"https://freesound.org/s/{num}/", titre=q.get("titre", F.get(cle, {}).get("titre")),
                      auteur=q.get("qui", F.get(cle, {}).get("auteur")), licence="CC0 1.0 (domaine public)", extrait=[a, b], coupe=[bas, haut])
        print(f"{cle:16s} {typ:9s} {len(x) / sr:5.1f} s  {os.path.getsize(o) // 1024:4d} Kio  {q.get('titre', '')[:60]}", flush=True)
    json.dump(F, open(fic, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
