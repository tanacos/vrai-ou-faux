# -*- coding: utf-8 -*-
"""Fabrication d'un épisode en film animé (dossier avec film.py) : aperçu, mesures d'animation, rendu par plans, assemblage.

Un fichier vidéo encodé par plan (transitions comprises), réutilisé tant que le plan, ses voisins, le moteur et la
chronologie ne changent pas ; assemblage sans réencodage. Seuils : SEUILS (écran noir, mouvement, nombre de plans)."""
import hashlib
import inspect
import json
import multiprocessing as mp
import os
import re
import subprocess
import time

import cv2
import numpy as np

from .base import FPS, H, W
from . import montage as MO
from . import son as SO

ICI = os.path.dirname(os.path.abspath(__file__))
# part de l'écran quasi noire (%), part de l'écran qui bouge en 0,1 s (%), durée moyenne d'un plan (s), plus long passage calme (s)
SEUILS = dict(noir_max=25.0, mouvement_min=18.0, plan_moyen_max=6.0, immobile_max=1.6)
PLAN_LONG = 9.0                                                     # un plan de plus de 9 s lasse dans une vidéo de 90 s : le couper en deux
F = None


def limites(ep):
    """Durée et rythme attendus, par série (config.json) : la vidéo de 90 s a ses seuils par défaut ; le documentaire long de la série « textes »
    (demande de Nathan du 29/12/2026 : « beaucoup trop rapide, pas assez dans le détail ») a les siens."""
    L = dict(duree=(61.0, 96.0), plan_long=PLAN_LONG, plan_moyen_max=SEUILS["plan_moyen_max"], immobile_max=SEUILS["immobile_max"], noir_max=SEUILS["noir_max"],
             mouvement_min=SEUILS["mouvement_min"], debit_mots=None, poids_max_mio=95.0)
    c = json.load(open(os.path.join(os.path.dirname(os.path.dirname(ICI)), "config.json"), encoding="utf-8"))
    for v in c.values():
        if isinstance(v, dict) and v.get("serie") == ep.get("serie"):
            L["duree"] = (float(v.get("duree_min_s", 61)), float(v.get("duree_max_s", 95)) + 1)
            for a, b in (("plan_long", "plan_long_s"), ("plan_moyen_max", "plan_moyen_max_s"), ("immobile_max", "immobile_max_s"), ("noir_max", "noir_max"), ("mouvement_min", "mouvement_min"), ("debit_mots", "mots_par_minute")):
                if b in v:
                    L[a] = v[b]
    return L


def est_long(film):
    return film.DUR > 120


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def _sig_moteur(source):
    """Empreinte des modules du moteur dont dépend un film.py : le cœur, plus ceux qu'il importe."""
    coeur = {"base.py", "noyau.py", "noyau.c", "montage.py", "typo.py"}
    M = {f[:-3] for f in os.listdir(ICI) if f.endswith(".py")}

    def importe(s):
        """Modules du moteur importés par un source : « from film import a, b », « from film.a import … », « from . import a », « from .a import … »."""
        return {m for m in M if re.search(rf"^\s*(?:from\s+(?:film)?\.{m}\s+import\b|from\s+(?:film|\.)\s+import\s+[^#\n]*\b{m}\b|import\s+film\.{m}\b)", s, re.M)}
    vus, file = set(), importe(source)
    while file:                                                                     # de proche en proche : un film qui n'emploie ni la cuisine ni le quiz ne se refait pas quand ils changent
        m = file.pop()
        if m not in vus:
            vus.add(m)
            file |= importe(open(os.path.join(ICI, m + ".py"), encoding="utf-8").read()) - vus
    noms = {m + ".py" for m in vus}
    h = hashlib.sha1()
    for f in sorted((coeur | noms) - {"son.py", "fabrication.py", "echantillons.py", "orchestre.py", "controle_son.py"}):
        h.update(open(os.path.join(ICI, f), "rb").read())
    return h.hexdigest()


def signatures(film):
    """Empreinte de chaque plan : moteur + code commun du film.py + code du plan et de ses voisins + chronologie."""
    src = open(os.path.join(film.d, "film.py"), encoding="utf-8").read()
    P = [inspect.getsource(type(p)) for p in film.plans]
    commun = src
    for c in P:
        commun = commun.replace(c, "")
    P = [c + "".join(inspect.getsource(q) for q in type(p).dependances()) for c, p in zip(P, film.plans)]
    commun = re.split(r"\n(?:MUSIQUE|# =+ BANDE-SON)", commun)[0]                       # changer la musique ou les bruitages ne fait pas refaire les images
    base = " ".join(X264L if est_long(film) else X264) + _sig_moteur(src) + commun + json.dumps(film.chrono, sort_keys=True) + json.dumps(film.ep.get("numero"))
    n = len(P)
    return [hashlib.sha1((base + "".join(P[j] for j in (k - 1, k, k + 1) if 0 <= j < n)).encode()).hexdigest() for k in range(n)]


def bornes(film):
    b = [int(np.ceil(p.t0 * FPS - 1e-6)) for p in film.plans] + [film.NF]
    return list(zip(b[:-1], b[1:]))


def _image(i):
    return F.frame(i).tobytes()


def _petite(i):
    """Images i et i + 3 en petit (mesures de noir et de mouvement)."""
    a = cv2.cvtColor(cv2.resize(F.frame(i), (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    b = cv2.cvtColor(cv2.resize(F.frame(min(i + 3, F.NF - 1)), (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    return i, float((a < 16).mean() * 100), float((cv2.absdiff(a, b) > 6).mean() * 100)


def verdict(noir, mouv, n_plans, duree, immobile, S=SEUILS):
    c = [("écran jamais vide", noir <= S["noir_max"], f"{noir:.0f} % de l'écran quasi noir en moyenne (maximum {S['noir_max']:.0f} %)"),
         ("image vivante", mouv >= S["mouvement_min"], f"{mouv:.0f} % de l'écran bouge en 0,1 s (minimum {S['mouvement_min']:.0f} %)"),
         ("rythme des plans", duree / n_plans <= S["plan_moyen_max"], f"{n_plans} plans, {duree / n_plans:.1f} s en moyenne (maximum {S['plan_moyen_max']:.0f} s)"),
         ("aucun passage figé", immobile <= S["immobile_max"], f"plus long passage presque immobile : {immobile:.1f} s (maximum {S['immobile_max']:.1f} s)")]
    return [dict(controle=a, ok=bool(b), detail=d) for a, b, d in c]


def mesurer_apercu(film, pas=15):
    """Mesures sur un échantillon d'images calculées (avant le rendu complet)."""
    global F
    F = film
    with mp.get_context("fork").Pool(2) as pool:
        R = pool.map(_petite, range(0, film.NF - 4, pas), chunksize=6)
    m = np.array([x[2] for x in R])
    long_, best = 0, 0
    for v in m < 3.0:
        long_ = long_ + 1 if v else 0
        best = max(best, long_)
    return verdict(float(np.mean([x[1] for x in R])), float(m.mean()), len(film.plans), film.DUR, best * pas / FPS, limites(film.ep)), R


def mesurer_video(mp4, film):
    """Mêmes mesures sur la vidéo finale."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=10,scale=270:480:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270)
    noir = float((v < 16).mean() * 100)
    d = np.array([(cv2.absdiff(a, b) > 6).mean() * 100 for a, b in zip(v[:-1], v[1:])])
    best = run = 0
    for x in d < 3.0:
        run = run + 1 if x else 0
        best = max(best, run)
    return verdict(noir, float(d.mean()), len(film.plans), film.DUR, best / 10, limites(film.ep))


# tous les plans d'un épisode doivent avoir exactement ces réglages : ils sont assemblés sans réencodage (en-têtes communs)
X264 = ["-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "21", "-maxrate", "5600k", "-bufsize", "11200k",
        "-x264-params", "stitchable=1:aq-mode=3:aq-strength=0.8:keyint=60:min-keyint=6:open-gop=0"]


# film long : plans intermédiaires presque sans perte, puis un seul encodage final en deux passes, au débit qui tient sous 95 Mio (limite de GitHub)
X264L = ["-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "15", "-x264-params", "stitchable=1:keyint=30:min-keyint=30:open-gop=0"]


def encodeur(sortie, X264=X264):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", *X264, "-colorspace", "bt709", "-color_primaries", "bt709",
                             "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "15360", sortie], stdin=subprocess.PIPE)


def rendre_plans(film, dossier, seuls=None):
    """Rend les plans manquants ou modifiés ; renvoie la liste des fichiers."""
    global F
    F = film
    os.makedirs(dossier, exist_ok=True)
    sg, bo = signatures(film), bornes(film)
    out, t0 = [], time.time()
    faits = total = 0
    todo = []
    for k, (p, (a, b)) in enumerate(zip(film.plans, bo)):
        f = os.path.join(dossier, f"p{k:02d}_{p.nom}.mp4")
        out.append(f)
        ok = os.path.exists(f) and os.path.exists(f + ".sig") and open(f + ".sig").read() == sg[k]
        if ok or (seuls and p.nom not in seuls):
            continue
        todo.append(k)
        total += b - a
    log(f"{len(todo)} plan(s) à rendre sur {len(bo)}, {total} images")
    with mp.get_context("fork").Pool(2) as pool:
        for k in todo:
            a, b = bo[k]
            tmp = out[k][:-4] + ".tmp.mp4"
            e = encodeur(tmp, X264L if est_long(film) else X264)
            for buf in pool.imap(_image, range(a, b), chunksize=5):
                e.stdin.write(buf)
            e.stdin.close()
            if e.wait() != 0:
                raise RuntimeError(f"encodage du plan {k} ({film.plans[k].nom}) impossible")
            os.replace(tmp, out[k])
            open(out[k] + ".sig", "w").write(sg[k])
            faits += b - a
            el = time.time() - t0
            log(f"plan {k + 1:02d}/{len(bo)} {film.plans[k].nom:16s} {b - a:4d} images | {faits}/{total} en {el:.0f} s, reste ≈ {el / faits * (total - faits):.0f} s")
    return out


def assembler(fichiers, wav, mp4, duree=None, poids_mio=93.0):
    """Met les plans bout à bout. duree donnée (film long) : encodage final en deux passes, au débit calculé pour le poids voulu."""
    lst = mp4 + ".txt"
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(x)}'\n" for x in fichiers)
    tmp = mp4[:-4] + ".tmp.mp4"
    if duree:
        vb = int(poids_mio * 8 * 2 ** 20 / duree - 168e3)
        log(f"encodage final en deux passes : {vb / 1e6:.2f} Mbit/s d'image")
        com = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst]
        v = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-b:v", str(vb), "-maxrate", str(int(vb * 2.4)), "-bufsize", str(int(vb * 4)), "-x264-params",
             "aq-mode=3:aq-strength=0.8:keyint=90:min-keyint=9", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-passlogfile", mp4 + ".passe"]
        subprocess.run(com + ["-map", "0:v", *v, "-pass", "1", "-an", "-f", "null", "/dev/null"], check=True)
        subprocess.run(com + ["-i", wav, "-map", "0:v", "-map", "1:a", *v, "-pass", "2", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", tmp], check=True)
        for x in (".passe-0.log", ".passe-0.log.mbtree"):
            if os.path.exists(mp4 + x):
                os.remove(mp4 + x)
        os.replace(tmp, mp4)
        os.remove(lst)
        return mp4
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-movflags", "+faststart", "-shortest", tmp], check=True)
    os.replace(tmp, mp4)
    os.remove(lst)
    return mp4


def remplacer_son(mp4, wav):
    tmp = mp4[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", tmp], check=True)
    os.replace(tmp, mp4)


# ---------------------------------------------------------------- commandes (appelées par series/textes/fabriquer.py)
def valider(ep):
    """Charge le film, prépare chaque plan, calcule une image de chacun et vérifie repères, bruitages, musique et rythme."""
    err, warn, f = [], [], None
    try:
        f = MO.Film(ep)
    except Exception as e:                                                          # repère introuvable, plans en désordre…
        return dict(ok=False, erreurs=[f"film.py : {type(e).__name__} : {e}"], avertissements=[], duree=None, plans=0)
    lim = limites(f.ep)
    for k, p in enumerate(f.plans):
        ici = f"plan {k + 1} « {p.nom} » ({p.t0:.1f} à {p.t1:.1f} s)"
        try:
            f.prets(k)
            for t, nom, par in f.sons_du_plan(k):
                if nom not in SO.BRUITS:
                    err.append(f"{ici} : bruitage inconnu {nom!r}")
                elif nom == "reel" and par.get("cle") not in SO.E.fiches():
                    err.append(f"{ici} : enregistrement inconnu {par.get('cle')!r} (moteur/film/sons/fiches.json)")
                elif not p.t0 - 2 <= t <= p.t1 + 1:
                    err.append(f"{ici} : son {par.get('cle', nom)!r} posé à {t:.1f} s, hors du plan")
            im = p.image(mix_(p.t0, p.t1, .55))
            if im.shape != (H, W, 3) or not np.isfinite(im).all():
                err.append(f"{ici} : image invalide {im.shape}")
        except Exception as e:
            err.append(f"{ici} : {type(e).__name__} : {e}")
        g, o = p.transition[0], (p.transition[2] if len(p.transition) > 2 else {})
        if g not in MO.TRANSITIONS:
            err.append(f"{ici} : transition inconnue {g!r}")
        elif g == "encre" and "c" in o and o["c"] is not None and not o.get("braise") and MO.col(o["c"])[0] > MO.col(o["c"])[2] + .10:
            err.append(f"{ici} : transition « encre » à bord chaud : elle ressemble à du papier qui brûle. Prends « fondu » ; braise=True seulement pour un vrai feu, "
                       "jamais près d'un livre, d'une page ou d'un médaillon")
        if p.t1 - p.t0 > lim["plan_long"]:
            err.append(f"{ici} : {p.t1 - p.t0:.1f} s, maximum {lim['plan_long']:.1f} s : coupe-le en deux")
        if p.t1 - p.t0 < 1.2:
            warn.append(f"{ici} : très court ({p.t1 - p.t0:.1f} s)")
        if not (type(p).__doc__ or "").strip():
            err.append(f"{ici} : pas de description (docstring) : elle sert à la contre-vérification")
    for nom in set(getattr(f.m, "BANDE_SON", None) or {}) - {p.nom for p in f.plans}:
        err.append(f"BANDE_SON : plan inconnu {nom!r}")
    genres = ("tension", "ample", "calme", "corde", "elan") + (("refrain", "question", "signal", "malice", "malice_douce", "compte", "vrai", "faux", "fenetre",
                                                                     "enquete", "usine", "galop", "japon", "berceuse", "larmes", "revelation", "montee") if getattr(f.m, "ORCHESTRE", False) else ())
    for a, b, suite, genre, _, *_opt in getattr(f.m, "MUSIQUE", []):
        try:
            x, y = 0.0 if a == "0" else f.v(a), f.DUR if b == "fin" else f.v(b)
            if y <= x or not suite or any(n not in SO.A for n in suite) or genre not in genres:
                err.append(f"musique {a} -> {b} : durée, accord ou genre invalide")
        except KeyError as e:
            err.append(f"musique : {e}")
    if not getattr(f.m, "MUSIQUE", None):
        warn.append("pas de MUSIQUE dans film.py : une seule couleur pendant toute la vidéo")
    if f.DUR / len(f.plans) > lim["plan_moyen_max"]:
        err.append(f"{len(f.plans)} plans pour {f.DUR:.0f} s : {f.DUR / len(f.plans):.1f} s en moyenne, maximum {lim['plan_moyen_max']:.0f} s")
    if not lim["duree"][0] <= f.DUR <= lim["duree"][1]:
        (warn if f.chrono.get("provisoire") else err).append(f"durée {f.DUR:.1f} s hors de {lim['duree'][0]:.0f} à {lim['duree'][1]:.0f} s")
    mpm = len(f.chrono["mots"]) / f.DUR * 60
    if lim["debit_mots"] and not lim["debit_mots"][0] <= mpm <= lim["debit_mots"][1]:
        (warn if f.chrono.get("provisoire") else err).append(f"récit à {mpm:.0f} mots par minute, silences compris ; attendu {lim['debit_mots'][0]} à {lim['debit_mots'][1]} : "
                                                             + ("trop rapide, ajoute des respirations (voix.respirations) ou retire des phrases" if mpm > lim["debit_mots"][1] else "trop lent, raccourcis les respirations"))
    if f.chrono.get("provisoire"):
        warn.append("chronologie provisoire (sans voix) : durée et repères estimés")
    elif float(f.chrono.get("taux_alignement", 1)) < .9:
        err.append(f"alignement de la voix {f.chrono['taux_alignement']} < 0,90")
    debit, m = (f.ep.get("voix_libre") or {}).get("debit"), f.chrono.get("diction")    # séries dont le débit de voix est contrôlé
    if debit and not f.chrono.get("provisoire"):
        if not m:
            err.append("diction non mesurée : relancer la commande « voix »")
        elif not debit[0] <= m["syllabes_s"] <= debit[1]:
            err.append(f"voix {'trop lente' if m['syllabes_s'] < debit[0] else 'trop rapide'} : {m['syllabes_s']} syllabes par seconde, attendu {debit[0]} à {debit[1]} "
                       "(voix_libre : ecart_mots, bonus_pause ; moteur/VOIX.md)")
        elif m["pause_max_s"] > 1.0:
            err.append(f"voix hachée : pause de {m['pause_max_s']} s (maximum 1,0 s ; voix.respirations)")
    return dict(ok=not err, erreurs=err, avertissements=warn, duree=round(f.DUR, 2), plans=len(f.plans),
                rythme=[f"{p.t0:6.2f} s  {p.t1 - p.t0:4.1f} s  {p.nom}  ({p.transition[0]})" for p in f.plans])


def mix_(a, b, u):
    return a + (b - a) * u


def _empreinte(film):
    return hashlib.sha1("".join(signatures(film)).encode()).hexdigest()


def apercu(ep, out, cache=False):
    """planche.jpg (trois images par plan), audit des textes, mesures d'animation. Renvoie (audit, mesures)."""
    f = MO.Film(ep)
    ap, sg = os.path.join(out, "audit.json"), _empreinte(f)
    if cache and os.path.exists(ap) and os.path.exists(os.path.join(out, "planche.jpg")):
        a = json.load(open(ap, encoding="utf-8"))
        if a.get("signature") == sg:
            log("planche, audit et mesures déjà faits sur ce contenu")
            return {(x, w): t for x, w, t in a["problemes"]}, a["mesures"]
    log("planche :", f.planche(os.path.join(out, "planche.jpg")))
    bad = f.audit(3)
    for (x, w), t in bad.items():
        log(f"AUDIT : {x!r} [{w}] à t={t}")
    m, detail = mesurer_apercu(f, 15)
    for c in m:
        log("OK   " if c["ok"] else "ÉCHEC", f"{c['controle']} : {c['detail']}")
    par = {}
    for i, n, v in detail:
        par.setdefault(f.index(i / FPS), []).append((n, v))
    for k, x in par.items():                                                        # les plans à retravailler
        n, v = np.mean([q[0] for q in x]), np.mean([q[1] for q in x])
        if n > 45 or v < 8:
            log(f"À REPRENDRE : plan {k + 1} « {f.plans[k].nom} » : {n:.0f} % de noir, {v:.0f} % de mouvement")
    json.dump({"signature": sg, "problemes": [[x, w, t] for (x, w), t in bad.items()], "mesures": m}, open(ap, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log("audit :", "aucun problème" if not bad else f"{len(bad)} problème(s)")
    return bad, m


def _sig_son(film, voix_npy):
    """Empreinte de tout ce dont dépend la bande-son : la voix, la musique et les bruitages calés, les niveaux, le code du son."""
    h = hashlib.sha1(open(voix_npy, "rb").read())
    h.update(json.dumps([film.DUR, film.ep.get("numero"), film.chrono, SO.mixage(film), getattr(film.m, "ORCHESTRE", False), getattr(film.m, "MUSIQUE", None), film.bruitages()],
                        sort_keys=True, default=str).encode())
    for x in ("son.py", "orchestre.py", "echantillons.py", "sons/fiches.json", "../vf/voix.py", "../vf/sound.py"):
        h.update(open(os.path.join(ICI, x), "rb").read())
    return h.hexdigest()


def bande_son(film, voix_npy, wav):
    """Bande-son du film (≈ 12 min pour 5 min de film) ; reprise telle quelle si rien de ce qui la compose n'a changé (images seules corrigées)."""
    fiche, sg = wav[:-4] + ".json", _sig_son(film, voix_npy)
    if os.path.exists(wav) and os.path.exists(fiche):
        d = json.load(open(fiche, encoding="utf-8"))
        if d.get("signature") == sg:
            log("bande-son déjà faite sur ce contenu")
            return d["mesures"]
    info = SO.rendre(film, voix_npy, wav)
    json.dump(dict(signature=sg, mesures=info), open(fiche, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return info


def a_coups(mp4, film, facteur=3.0, plancher=1.2):
    """Sauts isolés d'une image à l'autre À L'INTÉRIEUR des plans (élément qui surgit, éclair d'une image) : [(instant, plan, écart, écart habituel autour)].
    À regarder, jamais bloquant : une flamme soufflée ou une lampe qu'on allume sont voulues. Les passages d'un plan à l'autre sont ignorés."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "scale=108:192:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108)
    d = np.array([cv2.absdiff(a, b).mean() for a, b in zip(v[:-1], v[1:])])
    o = []
    for k, (p, (a, b)) in enumerate(zip(film.plans, bornes(film))):
        i0 = a + int(film.duree_tr(k) / 2 * FPS) + 2
        i1 = b - (int(film.duree_tr(k + 1) / 2 * FPS) + 3 if k + 1 < len(film.plans) else 2)
        for i in range(i0, min(i1, len(d))):
            m = float(np.median(d[max(i - 6, i0):i + 7]))
            if d[i] > facteur * m + plancher:
                o.append((round((i + 1) / FPS, 2), p.nom, round(float(d[i]), 1), round(m, 1)))
    return o


def tout(ep, out, voix_npy, bad):
    """Bande-son, plans, assemblage. Renvoie (film, chemin de la vidéo, infos du son, mesures sur la vidéo finale)."""
    f = MO.Film(ep)
    wav, mp4 = os.path.join(out, "audio.wav"), os.path.join(out, "video.mp4")
    info = bande_son(f, voix_npy, wav)
    log(f"bande-son : {info['lufs']:.2f} LUFS, crête vraie {info['true_peak']:.2f} dBTP, voix au-dessus du reste de {info['clarte']['mediane_db']} dB (médiane)")
    fichiers = rendre_plans(f, os.path.join(out, "plans"))
    assembler(fichiers, wav, mp4, f.DUR if est_long(f) else None)
    m = mesurer_video(mp4, f)
    c = info["clarte"]
    m.append(dict(controle="voix claire", ok=c["mediane_db"] >= 10 and c["centile10_db"] >= 3, detail=f"voix au-dessus de la musique et des bruitages : {c['mediane_db']} dB en médiane, {c['centile10_db']} dB au 10e centile (minimum 10 et 3)"))
    return f, mp4, info, m


def dossier(ep):
    """Ce que le film montre, plan par plan (contre-vérification par un agent qui n'a pas vu la recherche)."""
    f = MO.Film(ep)
    o = ["=== FILM : PLANS, IMAGES ET TEXTES AFFICHÉS (les sous-titres reprennent la narration mot à mot) ===",
         f"En-tête permanent : {f.ep['serie']} · ÉP. {f.ep['numero']} ; chapitres : " + " ; ".join(n for n, _, _ in f.chap)]
    for k, p in enumerate(f.plans):
        f.prets(k)
        o.append(f"\n[plan {k + 1} · {p.t0:.1f} à {p.t1:.1f} s · {p.nom}]")
        o.append("  voix : « " + " ".join(m["t"] for m in f.chrono["mots"] if p.t0 - MO.T0 - .05 <= m["s"] < p.t1 - MO.T0 - .05) + " »")
        o.append("  image : " + " ".join((type(p).__doc__ or "—").split()))
        for c in p.cartons:
            lignes = ["".join((" " if i and not colle else "") + m for i, (m, _, colle) in enumerate(l)) for l in c.lignes]
            o.append("  titre : " + " / ".join(lignes) + (f"  (étiquette : {c.et})" if c.et else "") + (f"  (référence : {c.ref})" if c.ref else ""))
        for x in getattr(p, "affiche", []):
            o.append("  texte dans l'image : " + x)
    return "\n".join(o)
