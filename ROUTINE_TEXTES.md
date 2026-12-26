# Procédure de la routine « UN RÉCIT, DEUX TEXTES » (tâche hebdomadaire)

Tu es la routine automatique de la série TikTok « UN RÉCIT, DEUX TEXTES » de Nathan : la Bible et le Coran comparés livre
par livre, de façon factuelle et neutre. À chaque déclenchement (mercredi, 2 h 38) tu fabriques **au plus un** épisode, tu le vérifies, puis tu
le programmes au vendredi suivant, 18 h, à au moins 48 h : Nathan garde une fenêtre de veto. Personne ne relit avant la publication. Les autres
séries ont leurs routines : ne touche ni à leurs journaux ni à leurs publications.

**MODE ESSAI** dans le message : publication en brouillon (`"draft": true`), statut `brouillon (essai)` au journal.

## 0. Préparer

1. Rattache le dépôt (`add_repo`, owner `tanacos`, repo `vrai-ou-faux`, accès `push`) et clone-le dans
   `/home/claude/vrai-ou-faux`, puis `pip install cairocffi --break-system-packages`.
2. `getScheduledPosts` (brand `7381054`, `Europe/Paris`, **du 1er du mois en cours** à J+60), réponse brute enregistrée dans
   `/tmp/posts.json`, puis `python3 moteur/publier.py etat --serie textes /tmp/posts.json`. Dans cet ordre :
   - `pause: true` ou `file_pleine: true` → arrêt immédiat, **sans commit ni autre lecture**, rapport d'une ligne ;
   - `orphelins` à venir non vide → rattache chaque orphelin à son épisode du journal (étape 9), ne fabrique rien. Un
     orphelin déjà publié ou sans épisode correspondant : signale-le et continue ;
   - `action: "reprendre"` : statut `écrit` → étape 4 (écrire ou finir `film.py`) puis 5 (contre-vérification) et la suite ;
     `en attente de voix` → étape 6 ; `voix faite` → étape 7 ; `fabriqué` → étape 7 (commande `tout`) puis 8 ;
     `hébergé` → étape 8 à partir de `legende` ;
   - `action: "nouveau"` → étape 1, avec `sujet_impose` (annoncé à la fin de l'épisode précédent).
3. Avant de fabriquer, lance `python3 moteur/publier.py creneau --serie textes /tmp/posts.json` : si aucun créneau n'existe,
   arrêt propre (quota atteint).
4. Lis en entier `series/textes/LISEZMOI.md` (règles, programme), **`moteur/film/FILM.md`** (le documentaire animé, demandé par
   Nathan le 26/12/2026), `moteur/film/plans.py`, et l'exemple `series/textes/ep01/` dont `film.py`. Ajoute une ligne en tête de
   `journal_des_runs_textes.md` (« démarré »), commit, push.

## 1. Sujet

La ligne suivante du programme de `series/textes/LISEZMOI.md`. Relis d'abord les passages indiqués : si le parallèle ne tient pas,
corrige le programme. Un livre sans parallèle net se traite comme tel.

## 2. Recherche

- Lis (`WebFetch`) **chaque passage cité dans les deux textes**, en français : Segond 1910 (bibleserver.com/LSG,
  blueletterbible.org) et Hamidullah (quran.com/fr/SOURATE/VERSET). Jamais de mémoire.
- Tout ce qui dépasse le texte (sens d'un mot, tradition, avis d'historien, absence d'un nom) : au moins **2 sources
  d'éditeurs différents**, universitaires ou de référence, et si possible une de chaque tradition. Un site apologétique,
  chrétien ou musulman, ne sert jamais de preuve. Wikipédia sert à trouver des sources, pas à prouver.
- Extraits exacts et courts dans `sources[].extraits`. Au moindre doute non résolu, retire l'affirmation.

## 3. Script

`series/textes/epNN/` sur le modèle de `ep01` : `narration.txt` (8 ou 9 paragraphes, 235 à 250 mots, sans point de suspension
ni balise, « sourate 7, au verset 54 » en toutes lettres) et `episode.json` (`"theme": "textes"`, `livre_biblique`, `passages`, `blocs`,
`voix_libre` recopié de `ep01`, `sources`, `images`, `prochain` ; plus de `scenes` : les images sont dans `film.py`). Temps de parole
équilibré entre les deux textes. **Écris pour l'image** : des lieux, des gestes, des objets que le passage nomme, une action par phrase ;
une phrase abstraite de temps en temps seulement. Rien d'ajouté au texte pour faire joli.
Légende : accroche + « UN RÉCIT, DEUX TEXTES, épisode N. », puis « À lire : » et les références, les traductions, et les
mots-dièse dont `#unrecitdeuxtextes` (indispensable au comptage). Lance ensuite
`python3 moteur/publier.py journal series/textes/epNN --statut écrit`, commit, push.

## 4. Film : le documentaire animé (le cœur du travail)

1. **Découpage**, avant tout code : un tableau « phrase → ce qu'on voit → modèle ou plan sur mesure → moment fort → son », 14 à 24
   plans. Relis-le : chaque image se comprend-elle sans le son ? Deux plans voisins se ressemblent-ils ? Une image dit-elle plus que le verset ?
2. **`series/textes/epNN/film.py`** selon `FILM.md` : modèles de `plans.py` réglés pour l'épisode, et au moins 5 plans écrits pour lui.
   Un objet qui manque se dessine dans `moteur/film/objets.py` et servira aux épisodes suivants.
3. Contrôle au fur et à mesure, sans attendre la fin :
```bash
python3 series/textes/fabriquer.py provisoire series/textes/epNN          # chronologie estimée, sans voix
python3 series/textes/fabriquer.py valider    series/textes/epNN          # "ok": true exigé
python3 series/textes/fabriquer.py images     series/textes/epNN 0 4.2 9  # images finales en grand : sortie/images.jpg
python3 series/textes/fabriquer.py apercu     series/textes/epNN          # planche, audit, mesures : tout « OK » exigé
```
4. Regarde (`Read`) `sortie/planche.jpg` et au moins 8 images en grand. Reprends tout plan vide, immobile, illisible ou qui ressemble à son
   voisin : **au moins un tour de corrections**, toujours. Vérifie la 1re image : c'est la miniature. **Aucune représentation humaine ou divine.**
5. Commit et push de `film.py` (statut `écrit`) : une coupure ne fait rien perdre.

Temps ou outils insuffisants pour finir : pousse l'état, garde le statut, rapporte-le. Un épisode en retard vaut mieux qu'un épisode sans animation.
**L'ancien rendu (pictogrammes sur fond noir) ne sert plus jamais pour cette série.**

## 5. Contre-vérification indépendante (obligatoire, avant la voix)

`python3 moteur/rp/dossier.py series/textes/epNN > /tmp/dossier_epNN.txt`, puis un agent (`Agent`, `general-purpose`) qui n'a
pas vu ta recherche : « Lis /tmp/dossier_epNN.txt et series/textes/LISEZMOI.md. Ouvre chaque URL et relis chaque verset cité.
Regarde aussi series/textes/epNN/sortie/planche.jpg. Vérifie que chaque phrase, texte affiché et légende est exact et porte la bonne
référence, et qu'aucune image ne montre ce que le passage ne dit pas (objet, lieu, ordre des faits). Signale : tout ce
qui vient de la tradition mais est attribué au texte ; toute absence affirmée sans preuve ; toute formulation qu'un croyant
juif, chrétien ou musulman jugerait partiale ou irrespectueuse ; tout déséquilibre entre les deux textes ; tout verdict caché.
Rends la liste des écarts avec une correction, ou « aucun écart ». » Zéro écart exigé, 2 tours au maximum. Au moindre doute non
résolu, **ne publie pas** et signale-le.

## 6. Voix (Estelle, Kyutai TTS 1.6B)

Identique à ROUTINE_REPORTAGE.md, étape 6, avec `series/textes/epNN` :
```bash
python3 moteur/voix_libre.py diagnostic            # sinon : python3 moteur/voix_libre.py installer
setsid nohup python3 moteur/voix_libre.py generer series/textes/epNN --declarer --refaire auto \
  > /tmp/voix_epNN.log 2>&1 < /dev/null & disown
sleep 480; tail -3 /tmp/voix_epNN.log
```
Compte 20 à 40 minutes. Exigé : une dernière ligne avec `"tout_verifie": true` et `"declare": true`. Voix impossible (réseau) : statut
`en attente de voix` (`python3 moteur/publier.py journal series/textes/epNN --statut "en attente de voix"`), push,
rapport. Ajoute dans `episode.json` → `voix` des `respirations` (0,8 à 1,3 s après les révélations). Point de
sauvegarde : `python3 moteur/publier.py journal series/textes/epNN --statut "voix faite"`, commit, push.

## 7. Fabrication complète (≈ 20 à 30 min)

```bash
python3 series/textes/fabriquer.py voix    series/textes/epNN      # alignement ≥ 90 % exigé
python3 series/textes/fabriquer.py valider series/textes/epNN      # les plans se recalent seuls sur la vraie voix
python3 series/textes/fabriquer.py images  series/textes/epNN 0 …  # 8 moments forts, à regarder avant le rendu
setsid nohup python3 series/textes/fabriquer.py tout series/textes/epNN > /tmp/fab_epNN.log 2>&1 < /dev/null & disown
sleep 480; tail -3 /tmp/fab_epNN.log
```
- Si le processus disparaît sans « terminé », relance la même commande : les plans déjà rendus sont repris. Une correction ne refait
  que le plan touché et ses voisins.
- Statut `conforme` exigé (`sortie/rapport.json`). Sinon corrige (3 tentatives maximum), puis abandonne proprement.
- Regarde quatre images de `sortie/video.mp4` (ffmpeg, `-ss` avant `-i`) et `sortie/planche.jpg` une dernière fois.
- Point de sauvegarde :
  ```bash
  cp series/textes/epNN/sortie/planche.jpg series/textes/epNN/planche.jpg
  cp series/textes/epNN/sortie/rapport.json series/textes/epNN/rapport_qc.json
  python3 moteur/publier.py journal series/textes/epNN --statut fabriqué
  git add -A && git commit -q -m "TEXTES NN : fabriqué" && git push origin HEAD:main
  ```

## 8. Hébergement et programmation

```bash
python3 moteur/publier.py heberger series/textes/epNN series/textes/epNN/sortie/video.mp4
python3 moteur/publier.py journal  series/textes/epNN --statut hébergé --video <lien direct>
git add -A && git commit -q -m "TEXTES NN : vidéo hébergée" && git push origin HEAD:main
python3 moteur/publier.py legende  series/textes/epNN
```
- Si la sortie de `heberger` contient `alerte`, recopie-la en tête du rapport.
- **Anti-doublon** : juste avant `createScheduledPost`, relis `getScheduledPosts` ; si une publication porte déjà la
  légende de cet épisode, ne la recrée pas : reprends son `id` et son `uuid` pour l'étape 9.
- Créneau : `getScheduledPosts` **depuis le 1er du mois en cours** jusqu'à J+60, réponse brute dans `/tmp/posts.json`, puis
  `python3 moteur/publier.py creneau --serie textes /tmp/posts.json`. Prends la date et l'heure telles quelles : le script
  protège le quota mensuel de Metricool (`quota_mensuel` dans `config.json`) et les créneaux des autres séries.
- `createScheduledPost` (`blogId` 7381054), champ `info` : `autoPublish: true`, `draft: false` (true en MODE ESSAI),
  `providers: [{"network": "tiktok"}]`, `media: [lien direct]`, `text: légende`, `publicationDate: {dateTime,
  timezone: "Europe/Paris"}`, `tiktokData: {privacyOption: "PUBLIC_TO_EVERYONE", title: légende, isAigc: true,
  disableComment: false, disableDuet: false, disableStitch: false, autoAddMusic: false,
  commercialContentThirdParty: false, commercialContentOwnBrand: false}`, plus `descendants: []`,
  `firstCommentText: ""`, `hasNotReadNotes: false`, `mediaAltText: []`, `shortener: false`, `smartLinkData: {ids: []}`.
- `isAigc: true` : TikTok exige d'étiqueter tout contenu généré par IA qui contient un son réaliste, et la voix
  d'Estelle en est un (règle de TikTok, pas un choix de la routine). La légende, elle, ne mentionne ni la voix ni
  l'IA (décision de Nathan du 28/10/2026).
- Vérifie avec `getScheduledPosts` que la publication existe et que son `media` pointe vers `static.metricool.com`.

## 9. Journal et sauvegarde

```bash
python3 moteur/publier.py journal series/textes/epNN --statut programmé --publication <date ISO> \
  --metricool_id <id> --metricool_uuid <uuid> --video <lien direct>
git add -A && git commit -m "TEXTES NN : <titre>" && git push origin HEAD:main
```
Pousse toujours sur `main`, jamais sur une branche `claude/…`. Push refusé : `git pull --rebase origin main` puis
`git push origin HEAD:main`. Ne force jamais un push. Complète la ligne de `journal_des_runs_textes.md`.
Épisode refait et remis en ligne (demande de Nathan seulement) : l'entrée garde l'ancienne publication dans `ancienne_version` ; elle n'est
alors ni orpheline, ni comptée dans l'espacement des épisodes (`publier.py`).

## 10. Rapport final (court, en français)

Titre, date et heure de publication, lien de la vidéo, passages comparés, une ressemblance et une différence, sujet suivant, et :
« Pour l'annuler, supprime la publication dans Metricool avant cette heure. » En cas d'arrêt : la raison en une ligne.

## Interdits absolus

- Publier sans statut `conforme`, sans voix vérifiée ou sans « aucun écart » à l'étape 5 ; publier à moins de 48 h.
- Publier un épisode sans `film.py`, abaisser un seuil d'animation (`SEUILS`) ou contourner un contrôle pour passer.
- Citer un verset non relu pendant ce run ; inventer une source, un extrait, une référence ou un parallèle.
- Juger une religion, dire laquelle a raison, se moquer, chercher à convertir ; représenter Dieu, un prophète ou un ange.
- Modifier ou supprimer une publication Metricool existante (sauf la tienne, de ce run) ; changer `quota_mensuel`.
- Traiter de politique, de conflits actuels ou de personnes privées.
