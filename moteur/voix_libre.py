#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Voix libre « Estelle » : narration lue par un modèle Kyutai (poids CC BY 4.0, usage commercial avec attribution
« Voix : Kyutai TTS (CC BY 4.0) »), chaque paragraphe vérifié par une transcription indépendante (faster-whisper) et
refait s'il manque ou s'il s'ajoute un passage.

    python3 moteur/voix_libre.py diagnostic
        -> {"ok": true} si le modèle peut tourner ici (paquets installés, Hugging Face joignable), sinon ce qui manque.
           Code de sortie 0 (prêt) ou 3 (pas prêt : l'épisode se fait sans voix).
    python3 moteur/voix_libre.py installer
        -> installe les paquets (PyPI, index CPU de PyTorch) et ffmpeg, puis refait le diagnostic (codes 0 / 3).
    python3 moteur/voix_libre.py horodater <dossier de l'épisode>
        -> refait les mots horodatés d'une prise existante, bloc par bloc, sans régénérer la voix.
    python3 moteur/voix_libre.py generer <dossier de l'épisode> [--declarer] [--refaire bloc1,bloc2]
        -> voix/prise.mp3 et voix/prise_mots.json (mots horodatés au format attendu par moteur/vf/voix.py).
           --declarer écrit aussi le champ « voix » dans episode.json. Code 0 : tous les paragraphes vérifiés ;
           2 : au moins un paragraphe non vérifié (ne pas utiliser la prise).
           --refaire : ne régénère que ces blocs (phrase corrigée) et reprend les autres de la prise existante,
           à condition que leur texte n'ait pas changé (≈ 3 min par bloc au lieu de toute la prise).
           Interrompu en route ? Relancer la même commande : les paragraphes déjà vérifiés sont repris (voix/partiel).
    (ancienne forme, toujours acceptée : python3 moteur/voix_libre.py <dossier>)

Texte lu :
  - série narrée (INFINIMENT) : le fichier « narration » de episode.json, un paragraphe par bloc ;
  - épisode « Vrai ou faux ? » (pas de champ « narration ») : les blocs de vf.voix.narration_quiz (ouverture,
    affirmations, verdicts, panneaux, score, annonce), exactement comme pour ElevenLabs.
  Nombres, unités et sigles sont écrits en lettres pour la voix seulement (vf/nombres.py) : l'écran garde les chiffres.

Moteurs (episode.json → "voix_libre" → "moteur") :
  "kyutai-1.6b" (défaut) : Kyutai TTS 1.6B en/fr, voix « estelle » (kyutai/tts-voices,
      unmute-prod-website/developpeuse-3.wav, cédée en CC0). Sur processeur : environ 10 fois plus lent que le temps
      réel sur 4 cœurs (≈ 15 à 20 min pour un épisode), environ 20 fois sur 2 cœurs.
      pip install "moshi==0.2.11" sphn faster-whisper --extra-index-url https://download.pytorch.org/whl/cpu
  "qwen3-tts" : Qwen3-TTS 1.7B (Apache 2.0, aucun crédit exigé), voix créée d'après une description (« voix_creee » : fiche et extrait dans
      moteur/voix_creees/, repris à chaque épisode pour garder la même voix). Environ 5 fois le temps réel sur 2 cœurs. Environnement Python à part :
      python3 moteur/voix_libre.py installer qwen3-tts ; nouvelle voix : python3 moteur/voix_libre.py creer-voix NOM "description en anglais"
  "pocket" : Kyutai Pocket TTS (100 M de paramètres), rapide mais plus robotique. pip install pocket-tts

Constaté lors des essais (19-20/10/2026) : sans vérification, une prise sur trois ajoutait une syllabe parasite au
début, et des morceaux trop longs faisaient sauter une phrase entière : la vérification fait partie de la chaîne."""
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)

import numpy as np  # noqa: E402

from vf import diction  # noqa: E402
from vf.nombres import parlable  # noqa: E402

VOIX_16B = "unmute-prod-website/developpeuse-3.wav"
DECLARATION = {
    "fournisseur": "Kyutai",
    "modele": "kyutai/tts-1.6b-en_fr",
    "nom": "Estelle",
    "voix_16b": VOIX_16B,
    "tempo": 1.0,
    "eclaircir": True,
    "prise": "voix/prise.mp3",
    "mots": "voix/prise_mots.json",
    "horodatage": "faster-whisper medium (transcription indépendante)",
    "licence": "poids CC BY 4.0 : mention « Voix : Kyutai TTS (CC BY 4.0) » dans la légende ; voix Estelle cédée en CC0",
}
MENTION = "Voix de synthèse : Kyutai TTS (CC BY 4.0)"
QWEN = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
QWEN_CREATION = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"
VOIX_CREEES = os.path.join(ICI, "voix_creees")
TEXTE_CREATION = ("Ce soir, la Bible et le Coran, on ne va pas les lire. On va entrer dedans. Attends… souffle la lanterne. Ici, la lumière n'existe pas encore. "
                  "Cinquième jour : on plonge ! Regarde, les grands poissons passent juste à côté de toi.")


def texte_parle(bloc):
    """Texte envoyé au modèle : mêmes mots que l'écran, balises retirées, nombres et sigles écrits comme ils se
    disent, points de suspension remplacés par une virgule (coupure trop longue sinon)."""
    s = bloc.replace(" ", " ").replace("\xa0", " ")
    s = re.sub(r"\[[^\]]*\]\s*", "", s)
    s = re.sub(r"\s*…\s*", ", ", s)
    s = s.replace("«", "").replace("»", "")
    return parlable(re.sub(r"\s+", " ", s)).strip(" ,")


def norm(w):
    w = w.replace("’", "'").lower()
    w = unicodedata.normalize("NFD", w)
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w%]+", "", w)


def sans_romains(texte):
    """« Au IVe siècle » → « Au 4e siècle » : la transcription écrit souvent les siècles en chiffres romains, alors que le script dit
    « quatrième » (29/12/2026 : quatre bonnes prises refusées à tort). Capitales seulement : « vie » et « ive » ne sont pas touchés."""
    v = dict(I=1, V=5, X=10)

    def nombre(m):
        n = [v[c] for c in m.group(1)]
        return str(sum(-a if b > a else a for a, b in zip(n, n[1:] + [0]))) + "e"
    return re.sub(r"\b([IVX]+)\s?(?:e|è|ème|ième|er|re|ᵉ)\b", nombre, texte)


def mots(texte):
    return [norm(w) for w in texte.replace("'", " ").replace("’", " ").replace("-", " ").split() if norm(w)]


def cle_phon(w):
    """Clé phonétique grossière d'un mot déjà normalisé : les homophones (« peaux » et « pots », « bout » et
    « boue ») donnent la même clé, pour ne pas compter comme mal dit un mot simplement transcrit autrement."""
    w = re.sub(r"e$", "", w) if len(w) > 2 else w
    w = re.sub(r"[sxtdzp]+$", "", w) if len(w) > 2 else w
    for a, b in (("eau", "o"), ("au", "o"), ("ph", "f"), ("qu", "k"), ("ck", "k"), ("c", "k"), ("ai", "e"),
                 ("ei", "e"), ("er", "e"), ("ez", "e"), ("y", "i"), ("h", "")):
        w = w.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", w)


def ressemblance(attendus, entendus):
    """Ressemblance (0 à 1) de deux suites de mots normalisés, sur l'écrit et sur la clé phonétique (la meilleure)."""
    r1 = difflib.SequenceMatcher(None, "".join(attendus), "".join(entendus), autojunk=False).ratio()
    r2 = difflib.SequenceMatcher(None, "".join(map(cle_phon, attendus)), "".join(map(cle_phon, entendus)),
                                 autojunk=False).ratio()
    return max(r1, r2)


def verifier(transcrire, audio16, attendu, exacts=(), equivalents=None):
    """Transcription indépendante d'un paragraphe. Échec si un passage de 3 mots ou plus manque, si 3 mots ou plus
    s'ajoutent (hors nombres transcrits en chiffres), ou si quelque chose est ajouté avant le premier mot.
    Échec aussi si un passage est remplacé par autre chose (13/12/2026, ASSIETTE 01 : « elle est très lente »
    prononcé « pas d'emprendre connaissance » était passé, la règle « mots déformés mais présents » ne regardant que
    le nombre de mots) ou si un mot de `exacts` (mots clés de l'épisode, voix_libre.mots_exacts) n'est pas entendu
    autant de fois qu'il est écrit (« steak » prononcé « stack »). equivalents (voix_libre.equivalents) : graphies que la transcription donne à un mot
    clé pourtant bien dit, après contrôle au voisement ou à la deuxième oreille : {"sourate": ["sourad"]} (le t y est sourd, mesuré le 30/12/2026).
    La même transcription fournit les mots horodatés du paragraphe (« mots », en secondes depuis son début)."""
    entendu, mots_h = transcrire(audio16)
    e, h = mots(attendu), mots(sans_romains(entendu))
    ops = difflib.SequenceMatcher(None, e, h, autojunk=False).get_opcodes()
    trous, ajouts = [], []
    for tag, i1, i2, j1, j2 in ops:
        if tag == "replace" and not any(ch.isdigit() for w in h[j1:j2] for ch in w):
            r = ressemblance(e[i1:i2], h[j1:j2])
            if (i2 - i1 >= 2 and r < 0.5) or (i2 - i1 == 1 and len(e[i1]) >= 4 and r < 0.4):
                trous.append(f"mal dit : {' '.join(e[i1:i2])} → {' '.join(h[j1:j2])}")
                continue
        chiffres = any(ch.isdigit() for w in h[j1:j2] for ch in w)
        if tag in ("delete", "replace") and i2 - i1 >= 3:
            if tag == "replace" and chiffres:
                continue                                    # « quatre-vingt-dix-neuf… » transcrit « 99,9 % »
            if tag == "replace" and (j2 - j1) > (i2 - i1) - 2:
                continue                                    # mots déformés mais présents
            trous.append(" ".join(e[i1:i2]))
        if tag in ("insert", "replace") and (j2 - j1) - (i2 - i1) >= 3 and not chiffres:
            ajouts.append(" ".join(h[j1:j2]))
    ajout_debut = bool(ops) and ops[0][0] == "insert"
    court = len(e) <= 3 and len(h) > len(e) + 2               # « Faux ! » suivi d'une phrase inventée
    # bloc très court : chaque mot doit être entendu tel quel, et la parole ne doit pas s'étirer (20/10/2026 : un
    # « Faux ! » sorti en « Fouuuuu… » de 1,1 s était passé, faute de mot manquant à compter)
    deforme, etire = [], None
    if len(e) <= 3:
        chiffres_h = any(ch.isdigit() for w in h for ch in w)
        deforme = [w for w in e if w not in h and not (chiffres_h and w in NOMBRES_LETTRES)]
    if len(e) <= 6:
        # mot du verdict entendu tel quel (21/10/2026 : « faux » sortait souvent entendu « fou ») ; parole pas étirée
        # (≤ 0,3 s par syllabe + 0,35 s : un « C'est faux ! » de 1,1 s ou un « Eh non, c'est faux ! » de 1,9 s)
        deforme += [w for w in ("faux", "vrai") if w in e and w not in h and w not in deforme]
        p = duree_parole(audio16)
        if p > 0.3 * syllabes(attendu) + 0.35:
            etire = round(p, 2)
    muet = [w.rstrip("e") for w in h]                      # « Sourat 7 » pour « sourate 7 » : même son, l'e final ne s'entend pas
    for x in exacts:
        for w in set(mots(x)):
            formes = {q.rstrip("e") for q in [w] + [y for v in (equivalents or {}).get(x, []) for y in mots(v)]}   # graphies de la transcription déjà contrôlées à la mesure
            if sum(muet.count(q) for q in formes) < e.count(w):
                deforme.append(f"mot clé mal dit : {w}")
    ok = not trous and not ajouts and not ajout_debut and not court and not deforme and etire is None
    return ok, {"entendu": entendu, "trous": trous + deforme, "ajouts": ajouts, "ajout_debut": ajout_debut,
                "parole_etiree_s": etire, "mots": mots_h}


NOMBRES_LETTRES = {"un", "une", "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix"}


def syllabes(texte):
    """Nombre approximatif de syllabes (groupes de voyelles, e muet final non compté) : « Eh non, c'est faux ! » → 4."""
    n = 0
    for w in mots(texte):
        g = re.findall(r"[aeiouy]+", w)
        k = len(g)
        if k > 1 and w.endswith("e") and g[-1] == "e":
            k -= 1                                          # « tasse », « vide » : e muet
        n += k                                              # « c' », « l' » : 0
    return n


def duree_parole(a, sr=16000):
    """Durée (s) des trames de parole d'un court extrait : fenêtres de 30 ms au-dessus de max(-50 dBFS, crête - 30 dB)."""
    hop, win = int(sr * 0.01), int(sr * 0.03)
    if len(a) < win:
        return 0.0
    p = np.convolve(np.asarray(a, np.float64) ** 2, np.ones(win) / win, "same")[::hop]
    db = 10 * np.log10(p + 1e-12)
    return float((db > max(-50.0, db.max() - 30.0)).sum() * 0.01)


def prononcer(texte, pron):
    """Orthographe donnée à la voix seulement, pour un mot qu'elle écorche (voix_libre.prononciation) : {"alliinase": "alinase"} ; un verbe
    en -ent lu « an » se réécrit au singulier (« projettent » -> « projette »). L'écran garde le mot juste."""
    for a, b in pron.items():
        texte = re.sub(r"(?<!\w)" + re.escape(a) + r"(?!\w)", b, texte)
    return texte


def blocs_a_lire(ep_dir, c):
    """[(identifiant, texte du script, texte lu)] dans l'ordre de la vidéo."""
    if c.get("narration"):
        texte = open(os.path.join(ep_dir, c["narration"]), encoding="utf-8").read()
        paras = [b for b in re.split(r"\n\s*\n", texte.strip()) if b.strip()]
        ids = c.get("blocs") or [f"b{i}" for i in range(len(paras))]
        if len(ids) != len(paras):
            raise SystemExit(f"{len(paras)} paragraphes de narration pour {len(ids)} blocs déclarés")
        vl = c.get("voix_libre") or {}
        pron, par_bloc = vl.get("prononciation") or {}, vl.get("prononciation_blocs") or {}          # pour toute la prise ; pour un bloc précis
        return [(k, p, prononcer(texte_parle(p), {**pron, **par_bloc.get(k, {})})) for k, p in zip(ids, paras)]
    from vf import voix as VX                   # épisode « Vrai ou faux ? »
    return [(k, t, texte_parle(t)) for k, t in VX.narration_quiz(c)]


# ------------------------------------------------------------------ diagnostic de l'environnement
def diagnostic(afficher=True):
    manque = []
    for mod, paquet in (("moshi", "moshi==0.2.11"), ("sphn", "sphn"), ("faster_whisper", "faster-whisper"),
                        ("torch", "torch (index CPU)"), ("scipy", "scipy")):
        try:
            __import__(mod)
        except Exception:  # noqa: BLE001
            manque.append(paquet)
    if subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0:
        manque.append("ffmpeg")
    import urllib.parse
    import urllib.request
    reseau = None
    # 16 premiers octets d'un vrai fichier du modèle (la voix Estelle) : huggingface.co répond par une redirection vers
    # son réseau de diffusion (us.aws.cdn.hf.co le 21/10/2026), qui doit être autorisé lui aussi
    url = "https://huggingface.co/kyutai/tts-voices/resolve/main/" + urllib.parse.quote(VOIX_16B + ".1e68beda@240.safetensors")
    hote = "huggingface.co"
    try:
        with urllib.request.urlopen("https://huggingface.co/api/models/kyutai/tts-1.6b-en_fr", timeout=20) as r:
            reseau = r.status == 200

        class _Note(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, hdrs, newurl):
                nonlocal hote
                hote = urllib.parse.urlparse(newurl).hostname or hote
                return super().redirect_request(req, fp, code, msg, hdrs, newurl)
        op = urllib.request.build_opener(_Note)
        with op.open(urllib.request.Request(url, headers={"Range": "bytes=0-15"}), timeout=30) as r:
            reseau = reseau and len(r.read()) > 0
    except Exception as e:  # noqa: BLE001
        reseau = False
        manque.append(f"téléchargement depuis {hote} refusé ({type(e).__name__}) : à autoriser sur claude.ai → "
                      "Paramètres → Capacités → accès réseau sortant (voir moteur/VOIX.md)")
    out = dict(ok=not manque, manque=manque, huggingface=reseau, coeurs=os.cpu_count())
    try:
        out["memoire_gio"] = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2 ** 30, 1)
    except (ValueError, OSError):
        pass
    if afficher:
        print(json.dumps(out, ensure_ascii=False))
    return out


# ------------------------------------------------------------------ génération
def niveau_parole(a, sr):
    """Niveau efficace de la parole d'un bloc (trames à moins de 30 dB du maximum), pour égaliser les blocs."""
    hop = max(int(sr * 0.02), 1)
    n = len(a) // hop
    if n == 0:
        return 1e-3
    rms = np.sqrt((a[:n * hop].reshape(n, hop).astype(np.float64) ** 2).mean(1) + 1e-12)
    act = rms[rms > rms.max() * 10 ** (-30 / 20)]
    return float(np.sqrt((act ** 2).mean())) if len(act) else float(rms.mean())


def rogner(a, sr, avant=.06, apres=.14):
    """Silence de tête et de queue ramené à presque rien (45 dB sous la trame la plus forte)."""
    hop = int(sr * .01)
    n = len(a) // hop
    if n < 5:
        return a
    e = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop).astype(np.float64) ** 2).mean(1)) + 1e-9)
    act = np.flatnonzero(e > e.max() - 45)
    return a[max(int((act[0] * .01 - avant) * sr), 0):int((act[-1] * .01 + .01 + apres) * sr)]


def lire_prise(path, sr):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).copy()


def memoire_gio():
    """Mémoire résidente actuelle du processus (Gio)."""
    try:
        for ligne in open("/proc/self/status"):
            if ligne.startswith("VmRSS:"):
                return int(ligne.split()[1]) / 2 ** 20
    except OSError:
        pass
    return 0.0


def assurer_memoire(cible_gio=14.0):
    """Le modèle de voix et la transcription montent à ≈ 7,5 Gio (mesuré sur GitHub Actions) : sur une machine de
    8 Go, le noyau tuerait la génération. On ajoute un fichier d'échange sur disque (plus lent qu'en mémoire, mais
    seulement pour les pics) quand mémoire + échange < cible. Sans droits root ou sans place : on continue sans."""
    try:
        page = os.sysconf("SC_PAGE_SIZE")
        ram = page * os.sysconf("SC_PHYS_PAGES") / 2 ** 30
        swap = 0.0
        for ligne in open("/proc/meminfo"):
            if ligne.startswith("SwapTotal:"):
                swap = int(ligne.split()[1]) / 2 ** 20
        manque = cible_gio - ram - swap
        if manque <= 0.5:
            return dict(memoire_gio=round(ram, 1), echange_gio=round(swap, 1), ajoute_gio=0)
        taille = int(np.ceil(manque))
        libre = os.statvfs("/").f_bavail * os.statvfs("/").f_frsize / 2 ** 30
        if libre < taille + 8:                             # garder la place des poids (≈ 6 Go) et de la vidéo
            return dict(memoire_gio=round(ram, 1), echange_gio=round(swap, 1), ajoute_gio=0, raison="disque")
        f = "/var/tmp/voix_libre.swap"
        if not os.path.exists(f):
            subprocess.run(["fallocate", "-l", f"{taille}G", f], check=True, capture_output=True)
            os.chmod(f, 0o600)
            subprocess.run(["mkswap", f], check=True, capture_output=True)
        subprocess.run(["swapon", f], check=True, capture_output=True)
        return dict(memoire_gio=round(ram, 1), echange_gio=round(swap + taille, 1), ajoute_gio=taille)
    except Exception as e:  # noqa: BLE001 — confort, jamais bloquant
        return dict(erreur=f"{type(e).__name__}: {e}"[:200])


def melodie(a, sr):
    """Étendue mélodique d'une prise (demi-tons entre les 5e et 95e centiles de la hauteur) : plus c'est grand, moins
    la voix est plate. Sans parselmouth (Praat), renvoie 0 : la première prise vérifiée est alors gardée."""
    try:
        import parselmouth
    except ImportError:
        return 0.0
    p = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr).to_pitch_ac(
        time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f = p.selected_array["frequency"]
    f = f[f > 0]
    if len(f) < 20:
        return 0.0
    st = 12 * np.log2(f / np.median(f))
    return float(np.percentile(st, 95) - np.percentile(st, 5))


def hauteur(a, sr):
    """Hauteur médiane de la voix (Hz) ; 0 sans parselmouth ou sans voix."""
    try:
        import parselmouth
    except ImportError:
        return 0.0
    f = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr).to_pitch(.01, 60, 500).selected_array["frequency"]
    return float(np.median(f[f > 0])) if (f > 0).sum() > 10 else 0.0


def poser_debit(a, sr, det, lu, plafond, plancher=None):
    """Paragraphe dit plus vite que le plafond, ou plus lentement que le plancher (syllabes par seconde, pauses exclues) : ramené à la borne, sans changer la
    hauteur (12 % au plus). Un documentaire garde ainsi la même allure d'un bout à l'autre. Les mots horodatés suivent."""
    d = det.get("diction")
    if not d or not d["syllabes_s"]:
        return a, det
    if plafond and d["syllabes_s"] > plafond + 0.05:
        f = max(plafond / d["syllabes_s"], 0.88)
    elif plancher and d["syllabes_s"] < plancher - 0.05:
        f = min(plancher / d["syllabes_s"], 1.12)
    else:
        return a, det
    from vf import voix as VX
    a = VX.atempo(np.asarray(a, np.float64), f, sr).astype(np.float32)
    n = diction.mesurer(a, sr, lu)
    print(f"  débit posé : {d['syllabes_s']} → {n['syllabes_s']} syll/s", flush=True)
    return a, dict(det, diction=n, mots=[dict(w, start=round(float(w["start"]) / f, 3), end=round(float(w["end"]) / f, 3)) for w in det.get("mots") or []])


def generer(ep_dir, declarer=False, refaire=None):
    import resource

    import scipy.io.wavfile
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly

    print("mémoire :", json.dumps(assurer_memoire(), ensure_ascii=False), flush=True)

    path_ep = os.path.join(ep_dir, "episode.json")
    c = json.load(open(path_ep, encoding="utf-8"))
    r = dict(moteur="kyutai-1.6b", voix="estelle", langue="french_24l", temperature=0.4, max_tokens=80, tentatives=4,
             silence_entre_blocs=0.5, temperature_16b=0.6, voix_16b=VOIX_16B, asr="medium", cfg=2.0, prises=1,
             ecart_mots=1, bonus_pause=0.0, debit=None, note_suffisante=None, cible_debit=None, debit_plafond=None, debit_plancher=None, temperature_qwen=0.9, allure=1.0)
    r.update(c.get("voix_libre") or {})
    blocs = blocs_a_lire(ep_dir, c)
    t0 = time.time()
    try:
        import torch
        torch.set_num_threads(os.cpu_count() or 4)
    except ImportError:
        torch = None
    if r["moteur"] == "kyutai-1.6b":
        from moshi.models.loaders import CheckpointInfo
        from moshi.models.tts import DEFAULT_DSM_TTS_REPO, TTSModel as DSM

        dsm = DSM.from_checkpoint_info(CheckpointInfo.from_hf_repo(DEFAULT_DSM_TTS_REPO), n_q=32,
                                       temp=r["temperature_16b"], device="cpu")
        cond = dsm.make_condition_attributes([dsm.get_voice_path(r["voix_16b"])], cfg_coef=float(r["cfg"]))
        sr = dsm.mimi.sample_rate
        dtype = str(next(dsm.lm.parameters()).dtype)

        # ecart_mots : trames de silence forcées entre deux mots (1 par défaut : diction posée ; 0 : le modèle enchaîne) ;
        # bonus_pause : penchant du modèle à marquer une pause (0 par défaut ; -0,5 : débit de documentaire, mesuré le 28/12/2026)
        dsm.padding_bonus = float(r["bonus_pause"])

        def produire(texte):
            res = dsm.generate([dsm.prepare_script([texte], padding_between=int(r["ecart_mots"]))], [cond])
            with dsm.mimi.streaming(1), torch.no_grad():
                return np.concatenate([np.clip(dsm.mimi.decode(f[:, 1:, :]).cpu().numpy()[0, 0], -1, 1)
                                       for f in res.frames[dsm.delay_steps:]]).astype(np.float32)
    elif r["moteur"] == "qwen3-tts":
        from qwen_tts import Qwen3TTSModel
        fiche = json.load(open(os.path.join(VOIX_CREEES, r["voix_creee"] + ".json"), encoding="utf-8"))
        qw = Qwen3TTSModel.from_pretrained(QWEN, device_map="cpu", dtype=torch.bfloat16)
        ref = os.path.join(VOIX_CREEES, r["voix_creee"] + ".wav")
        if abs(float(r["allure"]) - 1) > 1e-3:              # allure : l'extrait modèle est joué plus vite (ou moins), sans changer sa hauteur ; la voix prend d'elle-même ce rythme-là
            from vf import voix as VX
            x = VX.atempo(VX.lire_audio(ref), float(r["allure"]))
            ref = (np.clip(resample_poly(x, 1, VX.SR // 24000), -1, 1).astype(np.float32), 24000)
        invite = qw.create_voice_clone_prompt(ref_audio=ref, ref_text=fiche["texte"])
        sr = 24000
        h0 = hauteur(resample_poly(np.asarray(ref[0]), 1, 1), 24000) if isinstance(ref, tuple) else hauteur(lire_prise(ref, sr), sr)
        dtype = "bfloat16"

        def produire(texte):
            w, _ = qw.generate_voice_clone(text=texte, language="French", voice_clone_prompt=invite, do_sample=True, temperature=float(r["temperature_qwen"]), top_k=50, top_p=1.0,
                                           max_new_tokens=int(12.5 * (4 + len(texte) / 8)))      # 12,5 trames par seconde ; plafond large, contre une prise qui s'emballe
            return rogner(np.asarray(w[0], np.float32), sr)
    else:
        from pocket_tts import TTSModel
        tts = TTSModel.load_model(language=r["langue"], temp=r["temperature"])
        etat = tts.get_state_for_audio_prompt(r["voix"])
        sr = tts.sample_rate
        dtype = "pocket"

        def produire(texte):
            return tts.generate_audio(etat, texte, max_tokens=r["max_tokens"]).numpy().astype(np.float32)
    import gc
    gc.collect()
    # la transcription se charge APRÈS le modèle de voix : le pic de mémoire du chargement ne s'additionne pas
    asr = WhisperModel(r["asr"], device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    print(f"modèle {r['moteur']} chargé en {time.time() - t0:.0f} s ({dtype}, {os.cpu_count()} cœurs, "
          f"mémoire {memoire_gio():.1f} Gio)", flush=True)

    def transcrire(a16):
        """Texte entendu + mots horodatés (secondes depuis le début du paragraphe)."""
        segs, _ = asr.transcribe(a16, language="fr", beam_size=5, vad_filter=False, word_timestamps=True)
        segs = list(segs)
        ws = [{"text": w.word.strip(), "type": "word", "start": round(w.start, 3), "end": round(w.end, 3)}
              for s in segs for w in (s.words or []) if w.word.strip()]
        return " ".join(s.text for s in segs).strip(), ws

    anciens = {}                                           # --refaire : blocs repris de la prise existante
    if refaire is not None:
        mj = json.load(open(os.path.join(ep_dir, "voix", "prise_mots.json"), encoding="utf-8"))
        vieux = lire_prise(os.path.join(ep_dir, "voix", "prise.mp3"), sr)
        verif = {v["bloc"]: v for v in mj.get("verification", [])}
        for b in mj.get("blocs", []):
            v = verif.get(b["bloc"], {})
            # mots horodatés de ce bloc dans l'ancienne prise, ramenés au début du bloc (même audio, mêmes instants)
            mots_b = [dict(w, start=round(float(w["start"]) - b["debut"], 3), end=round(float(w["end"]) - b["debut"], 3))
                      for w in mj.get("words", []) if b["debut"] - 0.05 <= float(w["start"]) < b["fin"] + 0.05]
            anciens[b["bloc"]] = (v.get("texte_lu"), v, vieux[int(b["debut"] * sr):int(b["fin"] * sr)], mots_b)
        for bid, _ecran, lu in blocs:
            if bid not in refaire and (bid not in anciens or anciens[bid][0] != lu):
                raise SystemExit(f"bloc {bid} : texte changé ou absent de la prise existante, à mettre dans --refaire")

    # reprise après interruption : chaque paragraphe vérifié est gardé dans voix/partiel (hors dépôt) et repris tel quel si son texte et
    # les réglages n'ont pas changé ; un documentaire de 4 min demande 1 h 30 à 2 h de calcul sur 2 cœurs, on ne repart pas de zéro
    partiel = os.path.join(ep_dir, "voix", "partiel")
    reglages = {k: r.get(k) for k in ("moteur", "voix", "voix_16b", "cfg", "temperature_16b", "prises", "tentatives", "debit", "cible_debit", "note_suffisante",
                                      "ecart_mots", "bonus_pause", "mots_exacts") + (("voix_creee", "temperature_qwen", "allure") if r["moteur"] == "qwen3-tts" else ())}

    def fichier_partiel(bid, lu):
        cle = hashlib.sha1(json.dumps([bid, lu, reglages], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
        return os.path.join(partiel, cle)

    parts, rapport, bornes, deja, mots_prise = [], [], [], {}, []
    t_cur = 0.0
    for k, (bid, _ecran, lu) in enumerate(blocs):
        t1 = time.time()
        attendu = texte_parle(_ecran)                      # ce qu'on doit entendre : les vrais mots, pas l'orthographe donnée à la voix (prononciation)
        if refaire is not None and bid not in refaire:     # repris tel quel (déjà vérifié)
            _, v, a, mots_b = anciens[bid]
            ok, n_essais = bool(v.get("verifie")), 0
            det = dict(trous=v.get("trous", []), ajouts=v.get("ajouts", []), ajout_debut=v.get("ajout_debut", False),
                       entendu=v.get("entendu", ""), mots=mots_b, diction=v.get("diction"))
            if not ok:                                     # prise refusée par des règles corrigées depuis : relue avec celles d'aujourd'hui, sans la refaire
                ok, relu = verifier(transcrire, resample_poly(a, 2, 3).astype(np.float32), attendu, exacts=r.get("mots_exacts") or (), equivalents=r.get("equivalents"))
                det = dict(relu, diction=v.get("diction") or diction.mesurer(a, sr, lu))
                print(f"  {bid} : prise relue avec les règles actuelles, {'acceptée' if ok else 'toujours refusée'}", flush=True)
        elif lu in deja:                                   # même phrase (« Vrai ! ») : même prise vérifiée
            ok, det, a, n_essais = deja[lu]
        elif refaire is None and os.path.exists(fichier_partiel(bid, lu) + ".json"):
            q = json.load(open(fichier_partiel(bid, lu) + ".json", encoding="utf-8"))
            ok, det, n_essais, a = q["ok"], q["det"], q["essais"], np.load(fichier_partiel(bid, lu) + ".npy")
            deja[lu] = (ok, det, a, n_essais)
            print(f"  {bid} : repris du calcul interrompu", flush=True)
        else:
            essais = []
            # bloc très court (« C'est faux ! ») : 2 fois plus d'essais, chacun ne coûte que 20 à 30 s (21/10/2026 :
            # 2 rejets sur 3 pour « C'est faux ! », la vérification stricte des blocs courts fait son travail)
            n_max = r["tentatives"] * (2 if len(mots(lu)) <= 3 else 1)
            prises_voulues = max(1, int(r.get("prises", 1)))
            for _ in range(n_max + prises_voulues - 1):
                a = produire(lu)
                ok, det = verifier(transcrire, resample_poly(a, 2, 3).astype(np.float32), attendu,
                                   exacts=r.get("mots_exacts") or (), equivalents=r.get("equivalents"))
                if r["moteur"] == "qwen3-tts" and h0:       # une phrase partie dans l'aigu ou le grave sonne comme une autre personne (constaté le 31/12/2026)
                    h = hauteur(a, sr)
                    det["hauteur_hz"] = round(h)
                    if h and abs(12 * np.log2(h / h0)) > 4.5:
                        ok = False
                        print(f"  {bid} : prise refusée, hauteur {h:.0f} Hz pour une voix à {h0:.0f}", flush=True)
                if r["debit"]:                     # débit demandé (syllabes par seconde, pauses exclues) : une prise lente ou précipitée ne compte pas
                    det["diction"] = diction.mesurer(a, sr, lu)
                    det["au_debit"] = r["debit"][0] <= det["diction"]["syllabes_s"] <= r["debit"][1]
                essais.append((ok, det, a))
                if sum(1 for x in essais if x[0] and x[1].get("au_debit", True)) >= prises_voulues:
                    break
                if r["debit"] and r["note_suffisante"] is not None and ok and det["au_debit"] \
                        and diction.note(det["diction"], r["cible_debit"]) >= r["note_suffisante"]:
                    break                          # déjà fluide : pas besoin d'une deuxième prise (≈ 2 min gagnées par bloc)
            bonnes = [x for x in essais if x[0]]
            if r["debit"] and bonnes:              # la plus fluide des prises vérifiées, au débit demandé si possible
                bonnes = [x for x in bonnes if x[1]["au_debit"]] or bonnes
                notes = [diction.note(x[1]["diction"], r["cible_debit"]) for x in bonnes]
                print(f"  {bid} : " + " ; ".join(f"{x[1]['diction']['syllabes_s']} syll/s, {x[1]['diction']['pauses_min']} pauses/min, "
                                                 f"note {n}" for x, n in zip(bonnes, notes)), flush=True)
                ok, det, a = bonnes[int(np.argmax(notes))]
            elif len(bonnes) > 1:                  # plusieurs prises vérifiées : la plus mélodieuse (voix moins plate)
                notes = [melodie(x[2], sr) for x in bonnes]
                print(f"  {bid} : {len(bonnes)} prises vérifiées, étendue mélodique "
                      + ", ".join(f"{n:.1f}" for n in notes) + " demi-tons", flush=True)
                ok, det, a = bonnes[int(np.argmax(notes))]
            else:
                ok, det, a = next((x for x in essais if x[0]), essais[-1])
            n_essais = len(essais)
            deja[lu] = (ok, det, a, n_essais)
            if ok:
                os.makedirs(partiel, exist_ok=True)
                np.save(fichier_partiel(bid, lu) + ".npy", a)
                json.dump(dict(bloc=bid, ok=bool(ok), essais=n_essais, det=det), open(fichier_partiel(bid, lu) + ".json", "w", encoding="utf-8"), ensure_ascii=False,
                          default=lambda x: x.item() if hasattr(x, "item") else str(x))
        a, det = poser_debit(a, sr, det, lu, r["debit_plafond"], r["debit_plancher"])
        rapport.append(dict(bloc=bid, texte_lu=lu, essais=n_essais, verifie=ok, trous=det["trous"],
                            ajouts=det.get("ajouts", []), ajout_debut=det["ajout_debut"], entendu=det["entendu"],
                            **({"diction": det["diction"]} if det.get("diction") else {})))
        a = (a * (0.1 / max(niveau_parole(a, sr), 1e-4))).astype(np.float32)    # blocs au même niveau
        d = len(a) / sr
        bornes.append(dict(bloc=bid, debut=round(t_cur, 3), fin=round(t_cur + d, 3)))
        # mots horodatés du bloc, placés sur la prise : chaque bloc garde SA transcription (une transcription de la
        # prise entière peut sauter ou décaler un passage : constaté le 20/10/2026 sur INFINIMENT 2)
        mots_b = [dict(w, start=round(t_cur + float(w["start"]), 3), end=round(t_cur + min(float(w["end"]), d), 3))
                  for w in det.get("mots") or [] if float(w["start"]) < d]
        if not mots_b and lu.strip():
            print(f"  (bloc {bid} : aucun mot horodaté, ses mots seront répartis sur sa parole au montage)", flush=True)
        mots_prise += mots_b
        print(f"bloc {k + 1}/{len(blocs)} {bid} : {'vérifié' if ok else 'NON VÉRIFIÉ'} en {n_essais} essai(s)"
              f"{' (repris)' if refaire is not None and bid not in refaire else ''}, {d:.1f} s d'audio, "
              f"{time.time() - t1:.0f} s", flush=True)
        sil = np.zeros(int(r["silence_entre_blocs"] * sr), np.float32)
        parts += [a, sil]
        t_cur += d + len(sil) / sr
    y = np.concatenate(parts)
    y = y * min(1.0, 0.89 / max(1e-6, float(np.abs(y).max())))
    os.makedirs(os.path.join(ep_dir, "voix"), exist_ok=True)
    wav = os.path.join(ep_dir, "voix", "prise.wav")
    scipy.io.wavfile.write(wav, sr, (y * 32767).astype(np.int16))
    mp3 = os.path.join(ep_dir, "voix", "prise.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "160k", mp3], check=True)
    os.remove(wav)
    # horodatage mot à mot : la transcription indépendante de chaque bloc (faite pour la vérification), placée
    # sur la prise ; un bloc repris de l'ancienne prise garde ses mots d'origine
    ws = mots_prise
    tout_ok = all(x["verifie"] for x in rapport)
    json.dump({"words": ws, "modele": f"faster-whisper {r['asr']} (par bloc)", "voix": r, "blocs": bornes,
               "verification": rapport, "tout_verifie": tout_ok},
              open(os.path.join(ep_dir, "voix", "prise_mots.json"), "w", encoding="utf-8"), ensure_ascii=False)
    if tout_ok:
        shutil.rmtree(partiel, ignore_errors=True)
    if declarer and tout_ok:
        v = dict(DECLARATION)
        if r["moteur"] == "qwen3-tts":
            v = dict(fournisseur="Qwen", modele=QWEN, nom=fiche["nom"], voix_creee=r["voix_creee"], tempo=1.0, eclaircir=False, prise="voix/prise.mp3", mots="voix/prise_mots.json",
                     horodatage=DECLARATION["horodatage"], licence=fiche["licence"])
        elif r["moteur"] != "kyutai-1.6b":
            v.update(modele="kyutai/pocket-tts", voix_16b=None)
        elif r["voix_16b"] != VOIX_16B:
            v.update(voix_16b=r["voix_16b"], nom=r.get("nom_voix", r["voix_16b"].split("/")[-1]), eclaircir=False,
                     licence=r.get("licence_voix", "voix du dépôt kyutai/tts-voices : vérifier sa licence"))
        if r["moteur"] == "qwen3-tts":
            v.update(temperature=r["temperature_qwen"], prises=r.get("prises", 1))
        else:
            v.update(temperature=r["temperature_16b"], cfg=r["cfg"], prises=r.get("prises", 1))
        if r["moteur"] != "qwen3-tts" and (r["ecart_mots"] != 1 or r["bonus_pause"]):
            v.update(ecart_mots=r["ecart_mots"], bonus_pause=r["bonus_pause"])
        ancienne = c.get("voix") or {}
        for cle in ("tempo", "respirations", "pauses", "avance_image_s", "retraits", "narration_prise", "traitement",
                    "eclaircir", "pause_max_s"):
            if cle in ancienne:
                v[cle] = ancienne[cle]
        c["voix"] = v
        json.dump(c, open(path_ep, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
    print(json.dumps(dict(duree_s=round(len(y) / sr, 1), calcul_s=round(time.time() - t0), memoire_max_gio=round(rss, 1),
                          tout_verifie=tout_ok, non_verifies=[x["bloc"] for x in rapport if not x["verifie"]],
                          declare=bool(declarer and tout_ok)), ensure_ascii=False), flush=True)
    return 0 if tout_ok else 2


def blocs_changes(ep_dir):
    """--refaire auto : blocs dont le texte lu a changé depuis la prise existante (ou absents de celle-ci, ou non
    vérifiés). None s'il n'y a pas de prise utilisable : tout est à générer."""
    chemin = os.path.join(ep_dir, "voix", "prise_mots.json")
    if not (os.path.exists(chemin) and os.path.exists(os.path.join(ep_dir, "voix", "prise.mp3"))):
        return None
    mj = json.load(open(chemin, encoding="utf-8"))
    if not mj.get("blocs") or not mj.get("verification"):
        return None
    verif = {v["bloc"]: v for v in mj["verification"]}
    c = json.load(open(os.path.join(ep_dir, "episode.json"), encoding="utf-8"))
    return {bid for bid, _e, lu in blocs_a_lire(ep_dir, c)
            if bid not in verif or verif[bid].get("texte_lu") != lu or not verif[bid].get("verifie")}


def horodater(ep_dir):
    """Refait les mots horodatés d'une prise existante bloc par bloc (bornes de prise_mots.json → « blocs »), sans
    régénérer la voix : pour une prise dont la transcription d'ensemble a sauté ou décalé un passage."""
    from faster_whisper import WhisperModel
    chemin = os.path.join(ep_dir, "voix", "prise_mots.json")
    mj = json.load(open(chemin, encoding="utf-8"))
    if not mj.get("blocs"):
        raise SystemExit("prise sans bornes de blocs (« blocs ») : rien à refaire bloc par bloc")
    x = lire_prise(os.path.join(ep_dir, "voix", "prise.mp3"), 16000)
    asr = WhisperModel((mj.get("voix") or {}).get("asr", "medium"), device="cpu", compute_type="int8",
                       cpu_threads=os.cpu_count() or 4)
    ws = []
    for b in mj["blocs"]:
        d = b["fin"] - b["debut"]
        segs, _ = asr.transcribe(x[int(b["debut"] * 16000):int(b["fin"] * 16000)], language="fr", beam_size=5,
                                 vad_filter=False, word_timestamps=True)
        n0 = len(ws)
        for s in segs:
            for w in s.words or []:
                if w.word.strip() and w.start < d:
                    ws.append(dict(text=w.word.strip(), type="word", start=round(b["debut"] + w.start, 3),
                                   end=round(b["debut"] + min(w.end, d), 3)))
        print(f"bloc {b['bloc']} : {len(ws) - n0} mots", flush=True)
    mj.update(words=ws, modele=f"faster-whisper {(mj.get('voix') or {}).get('asr', 'medium')} (par bloc)")
    json.dump(mj, open(chemin, "w", encoding="utf-8"), ensure_ascii=False)
    return 0


def env_reseau():
    """Environnement des téléchargements : PyPI passe par le proxy de la session (la liste « no_proxy » des sessions
    Claude envoie pypi.org en direct, où le nom ne se résout pas : constaté le 21/10/2026), et Hugging Face sert les
    fichiers en HTTPS simple (son protocole Xet passe par d'autres serveurs, *.xethub.hf.co)."""
    env = dict(os.environ)
    for k in ("no_proxy", "NO_PROXY"):
        if k in env:
            env[k] = ",".join(h for h in env[k].split(",") if h.strip() not in ("pypi.org", "files.pythonhosted.org"))
    env.setdefault("HF_HUB_DISABLE_XET", "1")
    return env


VENV = "/opt/voix-kyutai"            # environnement Python à part : moshi impose numpy < 2.3, le moteur vidéo en a un récent
VENV_QWEN = "/opt/voix-qwen3"        # Qwen3-TTS : transformers récent, incompatible avec les versions qu'exige moshi


def py_venv(moteur="kyutai-1.6b"):
    return os.path.join(VENV_QWEN if moteur == "qwen3-tts" else VENV, "bin", "python")


def installer_qwen():
    """Environnement de Qwen3-TTS (≈ 1 min 30) puis ses deux modèles (4,3 Go chacun, ≈ 1 min) : Base (narration) et VoiceDesign (création d'une voix)."""
    env = env_reseau()
    if not os.path.exists(py_venv("qwen3-tts")):
        subprocess.run([sys.executable, "-m", "venv", VENV_QWEN], check=True, capture_output=True)
    pip = [py_venv("qwen3-tts"), "-m", "pip", "install", "-q", "--disable-pip-version-check", "--retries", "2", "--timeout", "60"]
    ok = True
    for nom, cmd in (("torch (index CPU)", pip + ["torch", "torchaudio", "--index-url", "https://download.pytorch.org/whl/cpu"]),
                     ("qwen-tts et vérification", pip + ["qwen-tts", "soundfile", "faster-whisper", "praat-parselmouth", "scipy"]),
                     ("modèles", [py_venv("qwen3-tts"), "-c", f"from huggingface_hub import snapshot_download as s; s('{QWEN}'); s('{QWEN_CREATION}')"])):
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400, env=env)
        ok = ok and r.returncode == 0
        print(json.dumps(dict(etape=nom, ok=r.returncode == 0, detail=None if r.returncode == 0 else (r.stderr or r.stdout)[-300:]), ensure_ascii=False), flush=True)
    return 0 if ok else 3


def creer_voix(nom, description, texte=TEXTE_CREATION, graine=7, titre=None):
    """Crée une voix d'après sa description et range l'extrait et sa fiche dans moteur/voix_creees/ : la narration la reprend ensuite à l'identique."""
    import scipy.io.wavfile
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count() or 2)
    m = Qwen3TTSModel.from_pretrained(QWEN_CREATION, device_map="cpu", dtype=torch.bfloat16)
    torch.manual_seed(graine)
    w, sr = m.generate_voice_design(text=texte, instruct=description, language="French", do_sample=True, temperature=.9, top_k=50, top_p=1.0, max_new_tokens=700)
    a = rogner(np.asarray(w[0], np.float32), sr)
    os.makedirs(VOIX_CREEES, exist_ok=True)
    scipy.io.wavfile.write(os.path.join(VOIX_CREEES, nom + ".wav"), sr, (np.clip(a, -1, 1) * 32767).astype(np.int16))
    json.dump(dict(nom=titre or nom, texte=texte, description=description, modele=QWEN_CREATION, reglages=dict(graine=graine, temperature=.9, top_k=50, top_p=1.0), date=time.strftime("%Y-%m-%d"),
                   licence="modèle Apache 2.0 ; voix créée d'après une description, sans personne réelle : aucun crédit exigé"),
              open(os.path.join(VOIX_CREEES, nom + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(dict(voix=nom, duree_s=round(len(a) / sr, 1)), ensure_ascii=False))
    return 0


def installer():
    """Installe la voix dans un environnement Python séparé (VENV) et ffmpeg si besoin, puis refait le diagnostic.

    Constaté le 21/10/2026 (Python 3.13 des sessions) : moshi 0.2.11 exige sentencepiece == 0.2.0, sans paquet
    compilé pour Python 3.13 (sa compilation échoue) ; on installe donc moshi sans ses dépendances, puis ses
    dépendances une à une avec sentencepiece ≥ 0.2.1. PyTorch vient de l'index CPU (≈ 200 Mo ; download.pytorch.org
    renvoie vers download-r2.pytorch.org), sinon de PyPI (version CUDA, ≈ 3 Go de plus, même résultat sur processeur).
    Code 0 : prêt ; 3 : pas prêt (accès réseau refusé par l'environnement, voir moteur/VOIX.md)."""
    t0 = time.time()
    if subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0:
        subprocess.run("apt-get update -qq && apt-get install -y -qq ffmpeg", shell=True, capture_output=True)
    env = env_reseau()
    if not os.path.exists(py_venv()):
        subprocess.run([sys.executable, "-m", "venv", VENV], check=True, capture_output=True)
    pip = [py_venv(), "-m", "pip", "install", "-q", "--disable-pip-version-check", "--retries", "2", "--timeout", "60"]
    torch_req = "torch>=2.2,<2.8"
    etapes = [("torch (index CPU)", pip + [torch_req, "--index-url", "https://download.pytorch.org/whl/cpu"]),
              ("torch (PyPI)", pip + [torch_req]),
              ("dépendances", pip + ["numpy>=1.26,<2.3", "safetensors>=0.4.0,<0.6", "huggingface-hub>=0.24,<0.34",
                                     "einops>=0.7,<0.9", "sphn>=0.1.4,<0.2", "aiohttp>=3.10.5,<3.12",
                                     "sentencepiece>=0.2.1", "faster-whisper", "scipy", "praat-parselmouth"]),
              ("moshi", pip + ["--no-deps", "moshi==0.2.11"])]
    torch_ok = False
    for nom, cmd in etapes:
        if nom == "torch (PyPI)" and torch_ok:
            continue
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=2400, env=env)
        if nom.startswith("torch"):
            torch_ok = torch_ok or r.returncode == 0
        print(json.dumps(dict(etape=nom, ok=r.returncode == 0, secondes=round(time.time() - t0),
                              detail=None if r.returncode == 0 else (r.stderr or r.stdout)[-300:]),
                         ensure_ascii=False), flush=True)
    r = subprocess.run([py_venv(), os.path.abspath(__file__), "diagnostic"], env=env)
    return r.returncode


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(1)
    if a[0] == "installer":
        sys.exit(installer_qwen() if a[1:] == ["qwen3-tts"] else installer())
    moteur_ = "qwen3-tts" if a[0] == "creer-voix" else "kyutai-1.6b"
    for d_ in a:                                          # l'épisode dit quel moteur il lui faut
        if os.path.exists(os.path.join(d_, "episode.json")):
            moteur_ = (json.load(open(os.path.join(d_, "episode.json"), encoding="utf-8")).get("voix_libre") or {}).get("moteur", moteur_)
    dans_venv = os.path.realpath(sys.prefix) == os.path.realpath(VENV_QWEN if moteur_ == "qwen3-tts" else VENV)
    if a[0] in ("diagnostic", "generer", "horodater", "creer-voix") and os.path.exists(py_venv(moteur_)) and not dans_venv:
        # relance dans l'environnement de la voix, avec les réglages réseau (env_reseau) et moins de mémoire
        # « réservée » par les fils de calcul (glibc)
        env = env_reseau()
        env["MALLOC_ARENA_MAX"] = "2"
        os.execve(py_venv(moteur_), [py_venv(moteur_), os.path.abspath(__file__)] + a, env)
    if a[0] == "creer-voix":
        sys.exit(creer_voix(a[1], a[2]))
    if a[0] == "diagnostic":
        sys.exit(0 if diagnostic()["ok"] else 3)
    if a[0] == "horodater":
        sys.exit(horodater(a[1]))
    if a[0] == "generer":
        a = a[1:]
    if not a or not os.path.isdir(a[0]):
        print(__doc__)
        sys.exit(1)
    ref = None
    if "--refaire" in a:
        val = a[a.index("--refaire") + 1]
        ref = blocs_changes(a[0]) if val == "auto" else set(val.split(","))
        if ref is not None:
            print(f"blocs à refaire : {', '.join(sorted(ref)) or 'aucun (prise reprise telle quelle)'}", flush=True)
    sys.exit(generer(a[0], declarer="--declarer" in a, refaire=ref))
