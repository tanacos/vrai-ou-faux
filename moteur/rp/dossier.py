#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dossier de contre-vérification d'un reportage : narration, tous les textes affichés, ce que les images affirment,
calcul, sources (URL + extraits) et légende, en texte simple, pour un vérificateur qui n'a pas vu la recherche.

    python3 moteur/rp/dossier.py series/assiette/epNN  > /tmp/dossier_epNN.txt
    python3 moteur/rp/dossier.py episodes/NNN-slug     > /tmp/dossier_NNN.txt      (quiz : les sources sont rangées idée par idée)
"""
import json
import math
import os
import sys


def ordre_grandeur(e):
    """Même règle que l'affichage (moteur/rp/base.py) : a × 10ⁿ avec a ≤ 5 → 10ⁿ, sinon 10ⁿ⁺¹."""
    n = math.floor(float(e) + 1e-9)
    return int(n + (1 if float(e) - n > math.log10(5) + 1e-9 else 0))


def lignes_scene(s):
    out = []
    for k in ("couverture", "titre"):
        if s.get(k):
            out.append(f"{k} : {' / '.join(s[k])}")
    for t in s.get("titres", []):
        out.append(f"titre (sur « {t.get('quand', 'debut')} ») : {' / '.join(t['lignes'])}")
    for i in s.get("infos", []):
        out.append(f"info (sur « {i.get('quand', 'debut')} ») : {i['texte']}")
    for ch in s.get("chiffres", []) + ([s["chiffre"]] if s.get("chiffre") else []):
        if ch.get("affichage"):
            montre = f"{ch['affichage']} (texte fixe affiché ; valeur exacte du calcul : {ch['valeur']})"
        else:
            v = ch["valeur"]
            d = ch.get("decimales", 0)
            montre = f"{ch.get('prefixe', '')}{v:,.{d}f}".replace(",", " ").replace(".", ",") + ch.get("suffixe", "")
        out.append(f"chiffre (sur « {ch.get('quand', 'debut')} ») : {montre} — {ch.get('unite', '')} "
                   f"(source affichée : {ch.get('source', '—')})")
    if s.get("objet"):
        out.append(f"objet dessiné : {json.dumps(s['objet'], ensure_ascii=False)}")
    for o in s.get("objets", []):
        out.append(f"objet dessiné : {json.dumps(o.get('objet'), ensure_ascii=False)}")
    for p in s.get("paliers", []):
        out.append(f"palier (sur « {p.get('quand')} ») : objet {p['objet'].get('type')}, titre "
                   f"{' / '.join(p.get('titre', []))}, info {p.get('info', '')}, règle 10^{p.get('expo')} m "
                   f"(affichée : 10^{ordre_grandeur(p['expo'])} m)" if p.get('expo') is not None else "")
    for a in s.get("anneaux", []):
        out.append(f"anneau à l'échelle (rayon relatif {a['rayon']}) : {a.get('texte', '')}")
    if (s.get("centre") or {}).get("texte"):
        out.append(f"centre : {s['centre']['texte']}")
    if s.get("remplissage"):
        out.append(f"intérieur du grand cercle : {s['remplissage'].get('type')}")
    for k in ("depart", "arrivee"):
        if (s.get(k) or {}).get("texte"):
            out.append(f"{k} : {s[k]['texte']}")
    if s.get("mobile"):
        out.append(f"mobile : {s['mobile'].get('type')}" + (f", support étiré ×{s.get('etirement')}"
                                                              if s.get("etirement") else ""))
    if s.get("mesures"):
        out.append(f"mesures : {s['mesures'].get('aujourdhui')} / {s['mesures'].get('parcouru')}")
    if s.get("compteur"):
        c = s["compteur"]
        out.append(f"compteur : {c.get('de', 0)} → {c['a']} {c.get('unite', '')}")
    for cle in ("gauche", "droite"):                       # duel, réaction (thème cuisine)
        c = s.get(cle) or {}
        if c:
            parts = [f"{cle} : objet {json.dumps(c.get('objet'), ensure_ascii=False)}"]
            if c.get("texte"):
                parts.append(f"étiquette « {c['texte']} »")
            if c.get("valeur"):
                parts.append(f"valeur « {c['valeur']} » (sur « {c.get('valeur_quand', 'debut')} »)")
            if c.get("verdict"):
                parts.append(f"verdict {'✓' if c['verdict'] == 'oui' else '✗'} (sur « {c.get('verdict_quand')} »)")
            out.append(", ".join(parts))
    if s.get("vs"):
        out.append("pastille « VS » entre les deux")
    if s.get("type") == "jauge":
        out.append(f"thermomètre de {s.get('min', 0)} à {s.get('max', 200)} {s.get('unite', '°C')} ; graduations "
                   f"étiquetées : {', '.join(str(g) for g in s.get('graduations', []))}")
        for n in s.get("niveaux", []):
            out.append(f"niveau du liquide → {n['valeur']} {s.get('unite', '°C')} (sur « {n.get('quand')} »)")
        for r in s.get("reperes", []):
            out.append(f"repère à {r['valeur']} : « {r.get('texte', '')} » (sur « {r.get('quand')} »)")
        for b in s.get("bandes", []):
            out.append(f"bande de {b['de']} à {b['a']} : « {b.get('texte', '')} » (sur « {b.get('quand')} »)"
                       + (f" ; dégradé de {b['seuil'][0]} à {b['seuil'][1]} (zone du seuil)" if b.get("seuil") else ""))
    if s.get("type") == "reaction":
        out.append(f"choc des deux réactifs sur « {s.get('choc')} » ; nuage de produits (points de couleur, illustratif)"
                   + (f" ; puis objet {json.dumps((s.get('apres') or {}).get('objet'), ensure_ascii=False)}"
                      f" sur « {(s.get('apres') or {}).get('quand')} »" if s.get("apres") else ""))
    for k, e in enumerate(s.get("etapes", []), 1):
        out.append(f"étape {k} (sur « {e.get('quand')} ») : {e['texte']} (avec une coche verte)")
    for x in s.get("lignes", []):
        out.append(f"ligne du tableau (sur « {x.get('quand')} ») : {x.get('sujet')} | BIBLE : {x.get('bible')} | "
                   f"CORAN : {x.get('coran')} ({'accord' if x.get('accord') else 'différence'})")
    if s.get("chapitre"):
        out.append(f"chapitre affiché dans l'en-tête : n° {s['chapitre']}")
    if s.get("prochain"):
        out.append("prochain épisode : " + " / ".join(s["prochain"]))
    if s.get("type") == "fin":
        out.append("textes fixes : PROCHAIN ÉPISODE ; Sources en description ↓")
    ex = s.get("expo")
    if isinstance(ex, (int, float)):
        out.append(f"règle des puissances de dix : {ex} (affichée : 10^{ordre_grandeur(ex)} m)")
    elif isinstance(ex, list):
        out.append("règle des puissances de dix : " + ", ".join(f"{v} sur « {k} » (affichée : 10^{ordre_grandeur(v)} m)"
                                                             for k, v in ex))
    return out


def dossier(d):
    c = json.load(open(os.path.join(d, "episode.json"), encoding="utf-8"))
    o = ["=== NARRATION (lue par la voix, un paragraphe par bloc ; les sous-titres reprennent ces mots) ===",
         open(os.path.join(d, c["narration"]), encoding="utf-8").read().strip(), ""]
    film = os.path.exists(os.path.join(d, "film.py"))
    if film:                                                  # documentaire animé : les textes et les images sont dans film.py
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from film import fabrication
        o.append(fabrication.dossier(d))
    else:
        o += ["=== TEXTES AFFICHÉS À L'ÉCRAN (par bloc ; *…* = mot en couleur) ===",
              f"En-tête permanent : {c.get('serie', 'INFINIMENT')} · ÉP. {c.get('numero')}"]
        if c.get("chapitres"):
            o.append("Barre des chapitres (en-tête) : " + " ; ".join(f"{k} · {x}" for k, x in enumerate(c["chapitres"], 1)))
    for bl in [] if film else c["blocs"]:
        s = c["scenes"].get(bl, {})
        plans = s if isinstance(s, list) else [s]
        for k, p in enumerate(plans):
            o.append(f"[{bl}{f' (plan {k + 1})' if len(plans) > 1 else ''}] type {p.get('type', 'heros')}")
            o += ["  - " + x for x in lignes_scene(p)]
    o += ["", "=== IMAGES (ce que les dessins affirment) ===", c.get("images", "(non renseigné)"),
          "", "=== CALCUL ===", c.get("calcul", "(non renseigné)"), "", "=== SOURCES ==="]
    rangees = [(None, s) for s in c.get("sources", [])]
    for k, i in enumerate(c.get("idees", []), 1):                                             # « Vrai ou faux ? » : verdict et sources de chaque idée
        rangees += [((f"IDÉE {k} : {i['affirmation']} -> verdict annoncé : {i['verdict']}") if j == 0 else None, s) for j, s in enumerate(i.get("sources", []))]
    for tete, s in rangees:
        if tete:
            o += ["", tete]
        o.append(f"- {s.get('editeur')} — {s.get('titre', '')} — {s.get('url')}")
        for e in s.get("extraits") or ([s["extrait"]] if s.get("extrait") else []):
            o.append(f"    extrait : « {e} »")
        if s.get("sert_a"):
            o.append(f"    sert à : {s['sert_a']}")
    pub = c.get("publication", {})
    o += ["", "=== LÉGENDE TIKTOK ===", pub.get("legende", "(manquante)"), "",
          "=== ANNONCE DU PROCHAIN ÉPISODE ===", str(c.get("prochain", "(non renseignée)"))]
    return "\n".join(o)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    print(dossier(sys.argv[1]))
