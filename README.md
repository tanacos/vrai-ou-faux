# Vrai ou faux ?

Fabrique automatique de la série TikTok **« Vrai ou faux ? »** : 4 idées reçues par épisode, un compte à rebours,
le verdict, l'explication et les sources. Les vidéos sont fabriquées, vérifiées et programmées sans intervention
humaine, avec une fenêtre de veto d'au moins 48 h.

## Comment ça marche

```
lundi et jeudi, 6 h 07 (Paris) ── routine Claude planifiée
   1. choisit le thème (l'idée n° 1 est celle annoncée à la fin de l'épisode précédent)
   2. vérifie chaque fait : 2 sources fiables minimum, extraits recopiés, chiffres sourcés
   3. écrit le script (episode.json, narration.txt), puis le film animé : episodes/NNN-theme/film.py
   4. fait recontrôler les faits et les images par un agent indépendant, puis fabrique la voix et la vidéo (moteur/film) : images, bande-son,
      encodage, 20 contrôles qualité (dont textes hors zone sûre, textes superposés, passages figés)
   5. dépose la vidéo dans la branche « videos » de ce dépôt (lien direct public)
   6. programme la publication TikTok dans Metricool, mercredi ou samedi vers 18 h, au moins 48 h plus tard
   7. met à jour journal.json et envoie un rapport
```
La procédure complète suivie par la routine est dans [`ROUTINE.md`](ROUTINE.md). Les épisodes sont lus par la voix
de synthèse « Estelle » (modèle libre Kyutai TTS, voir [`moteur/VOIX.md`](moteur/VOIX.md)) ; sans voix vérifiée, l'épisode attend.

**Le niveau, depuis le 01/01/2027** (demande de Nathan) : les trois séries sont des films animés en papier découpé, chacune avec un modèle qui sert de plancher (`moteur/film/FILM.md`) : `series/textes/ep01`, `series/assiette/ep02`, `episodes/024-chaudfroid`.

## LA SCIENCE DANS L'ASSIETTE : un reportage cuisine par semaine

Depuis le 13/12/2026, la routine du samedi (5 h 54, Paris) fabrique un reportage « enquête TV » sur la cuisine et la
science du goût, en 4 chapitres (le mystère, l'enquête, la révélation, l'astuce), publié le lundi vers 18 h :
procédure dans [`ROUTINE_ASSIETTE.md`](ROUTINE_ASSIETTE.md), bible de la série dans
[`series/assiette/LISEZMOI.md`](series/assiette/LISEZMOI.md), texte exact de la tâche dans
[`TACHE_PLANIFIEE_ASSIETTE.md`](TACHE_PLANIFIEE_ASSIETTE.md). Depuis le 01/01/2027 : un dessin animé qui explique, avec un jeune marmiton (`moteur/film/marmiton.py`, `troupe.py`).

## UN RÉCIT, DEUX TEXTES (tâche hebdomadaire, depuis le 22/12/2026)

La Bible et le Coran comparés livre par livre, en mini-documentaires de 4 à 5 minutes (« un voyage à travers les livres », format demandé par Nathan le 29/12/2026). Procédure : [`ROUTINE_TEXTES.md`](ROUTINE_TEXTES.md) ; règles et programme :
[`series/textes/LISEZMOI.md`](series/textes/LISEZMOI.md). Pause de cette seule série : fichier `PAUSE_TEXTES` à la racine.

## INFINIMENT (arrêtée le 13/12/2026, archive)

```
samedi, 5 h 54 (Paris) ── seconde routine Claude planifiée
   1. reprend l'épisode prêt, ou écrit le suivant (sujet annoncé à la fin du précédent, 2 sources minimum)
   2. narration + scènes décrites dans series/infiniment/epNN/episode.json (moteur générique moteur/rp)
   3. contre-vérification par un agent indépendant, voix Estelle vérifiée, vidéo + contrôles qualité
   4. programmation TikTok le lundi vers 18 h (au moins 48 h plus tard), mot-dièse #infiniment
```
Procédure : [`ROUTINE_REPORTAGE.md`](ROUTINE_REPORTAGE.md) ; bible de la série :
[`series/infiniment/LISEZMOI.md`](series/infiniment/LISEZMOI.md). Pause de cette seule série : fichier
`PAUSE_REPORTAGE` à la racine (le fichier `PAUSE` arrête les deux séries). Au plus 2 reportages en attente.

## Garder la main

- **Annuler un épisode** : supprimer la publication dans Metricool avant son heure de diffusion.
- **Mettre la série en pause** : désactiver la tâche planifiée dans Claude, ou créer un fichier nommé `PAUSE` à la
  racine de ce dépôt (bouton « Add file » sur GitHub). La routine s'arrête tant que ce fichier existe.
- **Orienter les sujets** : modifier [`sujets.md`](sujets.md).
- La routine n'ajoute rien si 3 épisodes sont déjà en attente.
- **Run interrompu** (limite d'utilisation du compte Claude, panne) : rien à faire. Le run suivant reprend l'épisode
  là où il s'était arrêté (`publier.py etat`), sans refaire la recherche et sans créer de doublon dans Metricool.
- **Entretien, environ une fois par an** : chaque vidéo reste dans l'historique de la branche `videos`
  (≈ 35 Mo par épisode) et les sessions Claude n'ont pas le droit de le purger. Quand un rapport signale que le
  dépôt dépasse 2 Gio, supprimer la branche `videos` sur GitHub (onglet « Branches », icône corbeille) : la routine
  la recrée toute seule au prochain épisode, et Metricool garde ses propres copies.

## Contenu du dépôt

| Dossier / fichier | Rôle |
|---|---|
| `moteur/` | moteur de fabrication (Python : NumPy, OpenCV, SciPy, Pillow ; FFmpeg) ; `FORMAT.md` décrit les scripts |
| `episodes/` | un dossier par épisode : script JSON avec les sources et leurs extraits |
| `journal.json` | épisodes déjà faits, verdicts, dates de publication, prochaine affirmation annoncée |
| `config.json` | jours et heures de publication, délai de veto, taille maximale de la file |
| `sujets.md` | pistes de thèmes et interdits |
| `archives/` | scripts sur mesure des épisodes 1 (foudre) et 2 (cerveau) |
| branche `videos` | vidéos en attente de publication (MP4 1080 × 1920, 30 i/s, H.264 + AAC, −14,5 LUFS) ; retirées une fois publiées |
| `journal_des_runs.md` | une ligne par déclenchement de la tâche planifiée : résultat, ou raison de l'arrêt |
| `series/infiniment/`, `journal_reportages.json`, `journal_des_runs_reportage.md` | série INFINIMENT : épisodes, journal, déclenchements |
| `moteur/rp/` | moteur générique des reportages (scènes, objets dessinés, sous-titres, bande-son) |
| `moteur/film/` | moteur des films animés (papier découpé, caméra, personnages, bruitages, orchestre) des trois séries, guide `FILM.md` |
| `moteur/voix_libre.py`, `moteur/vf/nombres.py` | voix Estelle (Kyutai TTS), vérifiée par une transcription indépendante |

## Fabriquer un épisode à la main

```bash
pip install cairocffi --break-system-packages
python3 episodes/fabriquer.py valider episodes/024-chaudfroid
python3 episodes/fabriquer.py apercu  episodes/024-chaudfroid
python3 episodes/fabriquer.py tout    episodes/024-chaudfroid          # vidéo dans episodes/024-chaudfroid/sortie/
```
(Épisodes 1 à 23 : ancien rendu, `moteur/fabriquer.py`.)

## Licences des éléments embarqués

Pictogrammes extraits du paquet react-icons 5.7.0 : Phosphor (MIT), Material Design (Apache 2.0), Ionicons 5 (MIT),
Remix Icon (Apache 2.0), Bootstrap Icons (MIT), Game Icons (CC BY 3.0 — crédit obligatoire : le quiz l'affiche
seul à l'écran, sous les sources de fin ; INFINIMENT ne les utilise pas). Police : Inter (SIL OFL), fournie par le
système. Légendes simples depuis le 28/10/2026 (décision de Nathan) : ni liste de sources pour le quiz (elles sont à
l'écran), ni mention de la voix de synthèse, ni crédit ; pas d'étiquette TikTok « contenu généré par IA » non plus
(depuis le 25/10/2026). Nathan connaît le risque : TikTok demande de signaler un son IA réaliste.
