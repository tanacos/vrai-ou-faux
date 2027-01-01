#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mise en ligne d'une vidéo terminée et tenue du journal, pour les séries : « Vrai ou faux ? » (journal.json,
#vraioufaux), le reportage « LA SCIENCE DANS L'ASSIETTE » (journal_assiette.json, #sciencedanslassiette) et
l'ancien reportage INFINIMENT (journal_reportages.json, #infiniment ; arrêté le 13/12/2026). La série d'un épisode se
lit dans son episode.json ; pour « etat » et « creneau », --serie assiette (ou infiniment) choisit le reportage.

  python3 moteur/publier.py heberger episodes/004-sommeil SORTIE/video.mp4
      -> dépose la vidéo dans la branche « videos » du dépôt public et affiche son lien direct
         (raw.githubusercontent.com) à donner à Metricool ; vérifie sa présence via l'API GitHub.
  python3 moteur/publier.py creneau [JSON_DES_POSTS_METRICOOL]
      -> prochain créneau libre (mercredi ou samedi, au moins 48 h plus tard), au format ISO, d'après config.json
         et la liste des publications déjà programmées (fichier JSON de getScheduledPosts, facultatif).
  python3 moteur/publier.py journal episodes/004-sommeil --cle valeur [--cle valeur…]
      -> ajoute ou met à jour l'entrée de l'épisode dans journal.json.
  python3 moteur/publier.py legende episodes/004-sommeil [RAPPORT.json]
      -> légende finale = légende du script, sans rien y ajouter (légende simple depuis le 28/10/2026 : ni
         mention de la voix, ni crédit ; le crédit des pictogrammes sous licence est affiché dans la vidéo).
  python3 moteur/publier.py etat [--serie assiette] [JSON_DES_POSTS_METRICOOL]
      -> point de départ de la routine : pause ?, file pleine ?, épisode à reprendre (statut « écrit », « voix faite »,
         « fabriqué » ou « hébergé » après un run interrompu) ou nouveau numéro, publications Metricool absentes du journal.
         Chaque série ne compte que ses propres publications (son mot-dièse : #vraioufaux, #sciencedanslassiette…).
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
TZ = ZoneInfo(CONFIG.get("fuseau", "Europe/Paris"))
JOURS = {"lundi": 0, "mardi": 1, "mercredi": 2, "jeudi": 3, "vendredi": 4, "samedi": 5, "dimanche": 6}
_REP = CONFIG.get("reportage", {})
_ASS = CONFIG.get("assiette", {})
_TXT = CONFIG.get("textes", {})
SERIES = {
    "vraioufaux": dict(journal="journal.json", hashtag="#vraioufaux", prefixe="vrai_ou_faux", pauses=("PAUSE",),
                       jours=CONFIG["jours_publication"], heure=CONFIG.get("heure_defaut", "18:00"),
                       file_max=CONFIG.get("file_max", 3)),
    "infiniment": dict(journal=_REP.get("journal", "journal_reportages.json"), hashtag=_REP.get("hashtag", "#infiniment"),
                       prefixe="infiniment", pauses=("PAUSE", "PAUSE_REPORTAGE"),
                       jours=_REP.get("jours_publication", ["lundi"]), heure=_REP.get("heure_defaut", "18:00"),
                       file_max=_REP.get("file_max", 2)),
    "assiette": dict(journal=_ASS.get("journal", "journal_assiette.json"),
                     hashtag=_ASS.get("hashtag", "#sciencedanslassiette"), prefixe="assiette",
                     pauses=("PAUSE", "PAUSE_ASSIETTE"), jours=_ASS.get("jours_publication", ["lundi"]),
                     heure=_ASS.get("heure_defaut", "18:00"), file_max=_ASS.get("file_max", 2)),
    "textes": dict(journal=_TXT.get("journal", "journal_textes.json"), hashtag=_TXT.get("hashtag", "#unrecitdeuxtextes"),
                   prefixe="textes", pauses=("PAUSE", "PAUSE_TEXTES"), jours=_TXT.get("jours_publication", list(JOURS)),
                   heure=_TXT.get("heure_defaut", "12:00"), file_max=_TXT.get("file_max", 3)),
}
REPORTAGES = ("infiniment", "assiette", "textes")         # séries narrées (moteur rp) : même journal, même reprise


def serie_de(spec):
    s = str(spec.get("serie", "")).upper()
    if s == "INFINIMENT":
        return "infiniment"
    if s == "LA SCIENCE DANS L'ASSIETTE":          # (pas d'après « theme » : les quiz ont aussi un champ theme)
        return "assiette"
    if s == "UN RÉCIT, DEUX TEXTES":
        return "textes"
    return "vraioufaux"


def lire_journal(serie):
    p = os.path.join(ROOT, SERIES[serie]["journal"])
    if not os.path.exists(p):
        return {"episodes": []}
    return json.load(open(p, encoding="utf-8"))


def nom_video(spec):
    sr = serie_de(spec)
    return f"{SERIES[sr]['prefixe']}_{int(spec['numero']):02d}_{spec.get('slug', 'episode')}.mp4"


def sh(*cmd, check=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r


def episode_info(ep_dir):
    spec = json.load(open(os.path.join(ep_dir, "episode.json"), encoding="utf-8"))
    return spec, int(spec["numero"]), spec.get("slug", "episode")


def url_ok(url, tries=6):
    """Vérifie qu'une URL publique répond (redirections suivies) ; renvoie (ok, code, taille)."""
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "vrai-ou-faux"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return True, r.status, int(r.headers.get("Content-Length") or 0)
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(5 * (k + 1))
    return False, str(last), 0


VIDEOS_DIR = "/tmp/vrai-ou-faux-videos"


def heberger(ep_dir, mp4):
    """Dépose la vidéo dans la branche « videos » du dépôt public (les releases GitHub sont refusées aux sessions
    Claude) et renvoie son lien direct raw.githubusercontent.com, que Metricool télécharge puis recopie chez lui.
    Les vidéos des épisodes déjà publiés sont retirées de la branche (Metricool en garde sa propre copie)."""
    import shutil
    spec, num, slug = episode_info(ep_dir)
    repo = CONFIG["depot"]
    name = nom_video(spec)
    if not os.path.isdir(os.path.join(VIDEOS_DIR, ".git")):
        shutil.rmtree(VIDEOS_DIR, ignore_errors=True)
        r = sh("git", "clone", "--depth", "1", "--branch", "videos", "--single-branch",
               f"https://github.com/{repo}", VIDEOS_DIR, check=False)
        if r.returncode != 0:
            if "not found" not in (r.stderr + r.stdout).lower():
                raise RuntimeError(f"clonage de la branche videos impossible :\n{r.stderr}")
            # branche supprimée par Nathan (entretien, voir README) : on la recrée, vide d'historique
            shutil.rmtree(VIDEOS_DIR, ignore_errors=True)
            os.makedirs(VIDEOS_DIR)
            sh("git", "-C", VIDEOS_DIR, "init", "-q", "-b", "videos")
            sh("git", "-C", VIDEOS_DIR, "remote", "add", "origin", f"https://github.com/{repo}")
            with open(os.path.join(VIDEOS_DIR, "LISEZMOI.md"), "w", encoding="utf-8") as f:
                f.write("Vidéos en transit vers Metricool (qui en garde sa propre copie). Branche jetable.\n")
    else:
        sh("git", "-C", VIDEOS_DIR, "pull", "--ff-only")
    # ménage : retirer les vidéos d'épisodes (des deux séries) dont la date de publication est passée
    now = dt.datetime.now(TZ)
    for sr in SERIES:
        for e in lire_journal(sr).get("episodes", []):
            f = f"{SERIES[sr]['prefixe']}_{int(e['numero']):02d}_{e.get('slug', '')}.mp4"
            pub = e.get("publication")
            if pub and os.path.exists(os.path.join(VIDEOS_DIR, f)) and f != name:
                if dt.datetime.fromisoformat(pub) < now:
                    sh("git", "-C", VIDEOS_DIR, "rm", "-q", f)
    for f in os.listdir(VIDEOS_DIR):
        if f.startswith("essai") and f.endswith(".mp4"):
            sh("git", "-C", VIDEOS_DIR, "rm", "-q", f)
    shutil.copyfile(mp4, os.path.join(VIDEOS_DIR, name))
    sh("git", "-C", VIDEOS_DIR, "add", "-A")
    st = sh("git", "-C", VIDEOS_DIR, "status", "--porcelain").stdout.strip()
    if st:
        sh("git", "-C", VIDEOS_DIR, "commit", "-q", "-m", f"Vidéo de l'épisode {num} ({slug})")
        sh("git", "-C", VIDEOS_DIR, "push", "-q", "origin", "videos")
    # vérification côté GitHub : le fichier existe bien dans la branche, avec la bonne taille
    meta = json.loads(sh("gh", "api", f"repos/{repo}/contents/{name}?ref=videos").stdout)
    size_local = os.path.getsize(mp4)
    ok = int(meta.get("size", -1)) == size_local
    # lien figé sur le commit : immuable, donc jamais servi depuis un cache périmé
    sha = sh("git", "-C", VIDEOS_DIR, "rev-parse", "HEAD").stdout.strip()
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/{name}"
    out = dict(url=url, present_sur_github=ok, taille=size_local)
    # l'historique de la branche garde chaque vidéo (les sessions Claude ne peuvent pas le réécrire) : on surveille
    try:
        kio = int(sh("gh", "api", f"repos/{repo}", "--jq", ".size").stdout.strip())
        out["taille_depot_mio"] = round(kio / 1024)
        if kio > TAILLE_ALERTE_KIO:
            out["alerte"] = (f"Le dépôt pèse {kio / 1024 / 1024:.1f} Gio. Entretien conseillé : sur GitHub, onglet "
                             "« Branches », supprimer la branche « videos » (la routine la recrée toute seule au "
                             "prochain épisode ; Metricool garde ses copies).")
    except Exception:  # noqa: BLE001 — la mesure de taille est un confort, jamais bloquante
        pass
    print(json.dumps(out, ensure_ascii=False))
    return url if ok else None


TAILLE_ALERTE_KIO = 2 * 1024 * 1024        # 2 Gio : GitHub recommande de rester sous 5 Gio par dépôt


def anciennes(e):
    """Publications passées d'un même épisode, qui ne sont donc pas orphelines : versions refaites (« ancienne_version », une ou plusieurs)
    et essai en privé (« essai_prive »)."""
    a = e.get("ancienne_version") or []
    return (a if isinstance(a, list) else [a]) + [x for x in [e.get("essai_prive")] if x]


def etat(posts_json=None, serie="vraioufaux"):
    """Point de départ de la routine : pause, file d'attente, épisode à reprendre ou nouvel épisode, publications
    Metricool absentes du journal (run précédent interrompu après la programmation). Seules les publications de la
    série (son mot-dièse) comptent."""
    cfg = SERIES[serie]
    J = lire_journal(serie)
    eps = sorted(J.get("episodes", []), key=lambda e: e["numero"])
    out = dict(serie=serie, pause=any(os.path.exists(os.path.join(ROOT, f)) for f in cfg["pauses"]))
    reprises = ("fabriqué", "hébergé", "en attente de voix", "voix faite")
    if serie in ("textes", "assiette", "vraioufaux"):                                                     # séries en film animé : le script est écrit avant les images
        reprises += ("écrit",)
    en_cours = [e for e in eps if e.get("statut") in reprises]
    if en_cours:
        e = en_cours[0]
        dossier = e.get("dossier") or f"episodes/{int(e['numero']):03d}-{e.get('slug', '')}"
        out.update(action="reprendre", numero=e["numero"], statut=e["statut"], dossier=dossier, video=e.get("video"))
    elif serie in REPORTAGES:
        out.update(action="nouveau", numero=int(J.get("dernier_numero", 0)) + 1,
                   sujet_impose=J.get("prochain_sujet"))
    else:
        out.update(action="nouveau", numero=int(J.get("dernier_numero", 0)) + 1,
                   idee_1_imposee=J.get("prochaine_affirmation"))
    if posts_json:
        data = json.load(open(posts_json, encoding="utf-8"))
        posts = data.get("data", data) if isinstance(data, dict) else data
        tk = [p for p in posts if any((pr or {}).get("network") == "tiktok" for pr in p.get("providers") or [])]
        mien = [p for p in tk if cfg["hashtag"] in (p.get("text") or "")]
        maintenant = dt.datetime.now(TZ).strftime("%Y-%m-%dT%H:%M")      # la liste peut remonter au 1er du mois
        a_venir = [p for p in mien if not p.get("draft")
                   and (p.get("publicationDate") or {}).get("dateTime", "")[:16] > maintenant]
        out["file_attente"] = len(a_venir)
        out["file_max"] = cfg["file_max"]
        out["file_pleine"] = len(a_venir) >= out["file_max"]
        dates = {str(e.get("publication", ""))[:16] for e in eps}
        dates |= {str(v.get("publication", ""))[:16] for e in eps for v in anciennes(e)}                # épisode refait, essai privé
        orph = []
        for p in mien:
            d = (p.get("publicationDate") or {}).get("dateTime", "")[:16]
            if d not in dates:
                orph.append(dict(id=p.get("id"), uuid=p.get("uuid"), date=d, brouillon=bool(p.get("draft")),
                                 debut=(p.get("text") or "")[:90]))
        out["orphelins"] = orph
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def reste_quota(mois, posts, now):
    """Publications que la série « textes » peut encore placer dans le mois (« 2027-01 ») sans priver les autres :
    quota mensuel de Metricool, moins ce qui est publié ou programmé ce mois-là (tous réseaux, brouillons exclus), moins
    les créneaux que « Vrai ou faux ? » et L'ASSIETTE doivent encore remplir. quota_mensuel null = illimité."""
    quota = CONFIG.get("quota_mensuel")
    if quota is None:
        return 10 ** 6
    du_mois = [p for p in posts if not p.get("draft")
               and (p.get("publicationDate") or {}).get("dateTime", "")[:7] == mois]
    reserve = 0
    for sr in ("vraioufaux", "assiette"):
        deja = {p["publicationDate"]["dateTime"][:10] for p in du_mois if SERIES[sr]["hashtag"] in (p.get("text") or "")}
        d = max(now.date(), dt.date.fromisoformat(mois + "-01"))
        while d.isoformat()[:7] == mois:
            if d.weekday() in [JOURS[j] for j in SERIES[sr]["jours"]] and d.isoformat() not in deja:
                reserve += 1
            d += dt.timedelta(days=1)
    return quota - len(du_mois) - reserve


def creneau_textes(posts_json, now=None):
    """Créneau de la série hebdomadaire : un jour sans autre épisode de la série, à au moins 48 h, dans la limite du
    quota. Quand le quota ne permet pas un épisode par jour, les épisodes sont espacés sur le mois."""
    if not posts_json:
        raise RuntimeError("la série « textes » exige la liste des publications (depuis le 1er du mois) : quota mensuel")
    cfg = SERIES["textes"]
    now = now or dt.datetime.now(TZ)
    data = json.load(open(posts_json, encoding="utf-8"))
    posts = data.get("data", []) if isinstance(data, dict) else data
    miens = {p["publicationDate"]["dateTime"][:10] for p in posts
             if cfg["hashtag"] in (p.get("text") or "") and not p.get("draft")}
    eps = lire_journal("textes").get("episodes", [])
    miens |= {e["publication"][:10] for e in eps if e.get("publication")}
    hors_rythme = {e["publication"][:10] for e in eps if e.get("ancienne_version") and e.get("publication")}
    hh, mm = map(int, cfg["heure"].split(":"))
    for k in range(60):
        d = now.date() + dt.timedelta(days=k)
        cand = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=TZ)
        if cand - now < dt.timedelta(hours=CONFIG.get("delai_veto_h", 48)) or d.isoformat() in miens \
                or d.weekday() not in [JOURS[j] for j in cfg["jours"]]:
            continue
        reste = reste_quota(d.isoformat()[:7], posts, now)
        if reste <= 0:
            continue
        fin = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
        pas = max(1, (fin - d).days // reste)
        # la remise en ligne d'un épisode refait ne décale pas le suivant : elle ne compte pas dans l'espacement
        avant = [dt.date.fromisoformat(x) for x in miens if x < d.isoformat() and x not in hors_rythme]
        if avant and (d - max(avant)).days < pas:
            continue
        return cand.isoformat()
    raise RuntimeError("aucun créneau libre dans les 60 prochains jours")


def creneau(posts_json=None, now=None, serie="vraioufaux"):
    """Premier créneau libre parmi les jours de publication de la série, au moins delai_veto_h heures plus tard ;
    un jour qui a déjà une publication (n'importe quelle série) est pris."""
    if serie == "textes":
        return creneau_textes(posts_json, now)
    cfg = SERIES[serie]
    now = now or dt.datetime.now(TZ)
    jours = [JOURS[j] for j in cfg["jours"]]
    delai = dt.timedelta(hours=CONFIG.get("delai_veto_h", 48))
    h0 = cfg["heure"]
    pris = set()
    if posts_json:
        data = json.load(open(posts_json, encoding="utf-8"))
        for p in data.get("data", data if isinstance(data, list) else []):
            if SERIES["textes"]["hashtag"] in (p.get("text") or ""):
                continue
            d = (p.get("publicationDate") or {}).get("dateTime", "")[:10]
            if d:
                pris.add(d)
    for sr in SERIES:
        if sr == "textes":                       # ses jours sont réservés à part (creneau_textes)
            continue
        for e in lire_journal(sr).get("episodes", []):
            if e.get("publication"):
                pris.add(e["publication"][:10])
    d = now.date()
    for _ in range(60):
        hh, mm = map(int, h0.split(":"))
        cand = dt.datetime(d.year, d.month, d.day, hh, mm, tzinfo=TZ)
        if d.weekday() in jours and cand - now >= delai and d.isoformat() not in pris:
            return cand.isoformat()
        d += dt.timedelta(days=1)
    raise RuntimeError("aucun créneau libre dans les 60 prochains jours")


def journal(ep_dir, kv):
    spec, num, slug = episode_info(ep_dir)
    serie = serie_de(spec)
    path = os.path.join(ROOT, SERIES[serie]["journal"])
    J = lire_journal(serie)
    eps = J.setdefault("episodes", [])
    e = next((x for x in eps if x.get("numero") == num), None)
    if e is None:
        e = dict(numero=num, slug=slug)
        eps.append(e)
    if serie in REPORTAGES:
        e.update(dict(titre=spec.get("titre", slug), dossier=os.path.relpath(os.path.abspath(ep_dir), ROOT),
                      sources=[x.get("url") for x in spec.get("sources", [])], prochain=spec.get("prochain")))
    else:
        e.update(dict(titre=" ".join(spec["titre"]), theme=spec.get("theme", slug),
                      idees=[dict(affirmation=i["affirmation"], verdict=i["verdict"],
                                  sources=[x.get("url") for x in i.get("sources", [])]) for i in spec["idees"]],
                      prochain=spec["prochain"]["affirmation"]))
    if kv.get("publication"):
        # « 2026-10-21T18:00:00 » (heure de Paris, telle que Metricool la donne) -> avec le bon décalage été/hiver
        d = dt.datetime.fromisoformat(kv["publication"])
        kv["publication"] = (d if d.tzinfo else d.replace(tzinfo=TZ)).isoformat()
    e.update(kv)
    eps.sort(key=lambda x: x["numero"])
    J["dernier_numero"] = max(x["numero"] for x in eps)
    if serie in REPORTAGES:
        J["prochain_sujet"] = eps[-1].get("prochain")
    else:
        J["prochaine_affirmation"] = eps[-1].get("prochain")
    json.dump(J, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(e, ensure_ascii=False, indent=1))


CREDIT_CML = "Voix : CML-TTS (CC BY 4.0)"


def legende(ep_dir, rapport=None):
    """Légende publiée = légende du script. Décision de Nathan du 28/10/2026 : légende simple, sans mention de la
    voix de synthèse ni ligne de crédit (et sans étiquette IA TikTok, `isAigc: false`) ; exception : une voix tirée de
    CML-TTS (LA SCIENCE DANS L'ASSIETTE depuis le 13/12/2026) porte son crédit de licence, « Voix : CML-TTS (CC BY 4.0) », sauf si le script dit
    que la vidéo l'affiche elle-même (`publication.credit_dans_la_video`: true ; UN RÉCIT, DEUX TEXTES depuis le 30/12/2026 : dernière image). Le crédit qu'exige la
    licence des pictogrammes game-icons est affiché dans la vidéo (fin du quiz, `vf/episode.py`) ; INFINIMENT
    refuse ces pictogrammes (`rp/rendu.py valider`). Une ancienne ligne « Voix de synthèse » ou « Pictogrammes »
    restée dans un script est retirée ici. `rapport` n'est plus utilisé (gardé pour les appels existants)."""
    spec, num, slug = episode_info(ep_dir)
    lignes = spec["publication"]["legende"].strip().split("\n")
    lignes = [l_ for l_ in lignes if not l_.strip().lower().startswith(("voix de synthèse", "pictogrammes :",
                                                                        "pictogramme :", "voix : cml-tts"))]
    # voix tirée de CML-TTS (licence CC BY 4.0) : crédit obligatoire, accepté par Nathan le 13/12/2026 ; placé
    # avant la ligne des mots-dièse
    v16 = str((spec.get("voix_libre") or {}).get("voix_16b") or (spec.get("voix") or {}).get("voix_16b") or "")
    if v16.startswith("cml-tts/") and not spec["publication"].get("credit_dans_la_video"):
        k = len(lignes) - 1 if lignes and lignes[-1].strip().startswith("#") else len(lignes)
        lignes.insert(k, CREDIT_CML)
    txt = "\n".join(lignes).strip()
    print(txt)
    return txt


if __name__ == "__main__":
    args = sys.argv[1:]
    serie = "vraioufaux"
    if "--serie" in args:
        k = args.index("--serie")
        serie = args[k + 1]
        del args[k:k + 2]
        if serie not in SERIES:
            print(f"série inconnue : {serie} ({', '.join(SERIES)})")
            sys.exit(1)
    if not args:
        print(__doc__)
        sys.exit(1)
    c = args[0]
    if c == "heberger":
        sys.exit(0 if heberger(args[1], args[2]) else 2)
    elif c == "creneau":
        print(creneau(args[1] if len(args) > 1 else None, serie=serie))
    elif c == "journal":
        rest = args[2:]
        kv = {}
        for k, v in zip(rest[0::2], rest[1::2]):
            kv[k.lstrip("-")] = v
        journal(args[1], kv)
    elif c == "legende":
        legende(args[1], args[2] if len(args) > 2 else None)
    elif c == "etat":
        etat(args[1] if len(args) > 1 else None, serie=serie)
    else:
        print(__doc__)
        sys.exit(1)
