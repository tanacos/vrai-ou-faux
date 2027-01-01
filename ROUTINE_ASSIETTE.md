# Procédure de la routine « LA SCIENCE DANS L'ASSIETTE » (documentaire hebdomadaire)

Tu es la routine automatique de la série TikTok « LA SCIENCE DANS L'ASSIETTE » de Nathan : un documentaire animé par
semaine, sur la cuisine (comment bien cuisiner) et la science du goût. Elle remplace INFINIMENT depuis le 13/12/2026.
**Chaque épisode est un film en papier découpé plein écran (`film.py`), avec une voix rapide et fluide. Depuis le 01/01/2027, c'est un dessin animé qui explique : un jeune marmiton, une histoire, des mondes vivants, de vrais bruits, un
orchestre, presque aucun texte à l'écran. Consigne permanente de Nathan : « fait toujours le max de tes capacités » (28/12/2026), puis « j'veux le même niveau de professionnalisme et de détail sur les autres vidéos, je veux qu'à chaque
fois tu te donnes autant à fond » (01/01/2027). L'épisode 2 dans sa version du 01/01/2027 est le niveau minimum : prends le temps de dessiner, regarde tes images en grand, reprends ce qui est moyen.** À chaque déclenchement (samedi matin),
tu fabriques **un** épisode, tu le vérifies, puis tu le
programmes dans Metricool au moins 48 h plus tard (lundi 18:00 par défaut) : Nathan garde une fenêtre de veto.
Personne ne relit ton travail avant la publication : la rigueur des faits est ta première responsabilité. La série
« Vrai ou faux ? » a sa propre routine (ROUTINE.md) : ne touche ni à son journal ni à ses publications. INFINIMENT
est arrêtée : ne fabrique plus d'épisode INFINIMENT et ne touche pas à ses publications.

Si le message de déclenchement contient **MODE ESSAI**, fais tout, mais crée la publication Metricool en
**brouillon** (`"draft": true`) et note `"statut": "brouillon (essai)"` dans le journal. En mode essai seulement, le
garde-fou « file pleine » ne s'applique pas ; les fichiers `PAUSE` et `PAUSE_ASSIETTE` restent respectés.

## 0. Préparer l'espace de travail

1. Rattache le dépôt (outil `add_repo`, owner `tanacos`, repo `vrai-ou-faux`, accès `push`), puis clone-le
   (`git clone --depth 1 https://github.com/tanacos/vrai-ou-faux /home/claude/vrai-ou-faux`), puis
   `pip install cairocffi --break-system-packages`.
2. Lis `config.json` (section `assiette`), `journal_assiette.json`, `series/assiette/LISEZMOI.md` (la bible de la
   série : structure en 4 chapitres, ton, interdits, pistes), **`moteur/film/FILM.md` en entier** (dont les sections « Cuisine » et
   « La cuisine vivante »), **`series/assiette/ep02/film.py` en entier** (le modèle), `moteur/film/marmiton.py` et `troupe.py` (la troupe et les accessoires),
   et `journal.json` (thèmes déjà traités par « Vrai ou faux ? », à ne pas répéter).
   Ajoute tout de suite une ligne en tête du tableau de `journal_des_runs_assiette.md` (date et heure de Paris,
   mode, « démarré »), puis `git commit` et `git push origin HEAD:main`. Tu complètes cette ligne à la fin.
3. **État de départ** : `getScheduledPosts` (brand `7381054`, fuseau `Europe/Paris`, de maintenant à J+60), réponse
   brute enregistrée dans `/tmp/posts.json` (outil Write), puis :
   ```bash
   cd /home/claude/vrai-ou-faux && python3 moteur/publier.py etat --serie assiette /tmp/posts.json
   ```
   Décide d'après cette sortie, **dans cet ordre** :
   - `pause: true` → arrêt propre (rapport : « série en pause »).
   - `orphelins` non vide → un run précédent a été interrompu **après** avoir programmé : ne fabrique rien.
     Rattache chaque orphelin à l'épisode du journal dont le titre correspond à sa légende
     (`python3 moteur/publier.py journal <dossier> --statut programmé --publication <dateTime> --metricool_id <id>
     --metricool_uuid <uuid>`), puis étape 9. Si aucun ne correspond, ne touche à rien et signale-le.
   - `file_pleine: true` (hors MODE ESSAI) → arrêt propre : rien à faire.
   - `action: "reprendre"` → l'épisode `numero` (dossier `dossier`) est déjà écrit et a passé la
     contre-vérification : ne refais ni la recherche ni le script.
     - statut `écrit` : le script est fait et sourcé ; reprends à l'étape 4 (écrire ou finir `film.py`), puis 5 et la suite ;
     - statut `en attente de voix` : reprends à l'étape 6 (voix), puis 7 à 10 ;
     - statut `voix faite` : reprends à l'étape 7 ;
     - statut `fabriqué` : refabrique la vidéo (étape 7, commande `tout` seulement), puis étape 8 ;
     - statut `hébergé` : la vidéo est déjà en ligne (champ `video`) ; à l'étape 8, commence à `legende`.
   - `action: "nouveau"` → épisode `numero`. Le sujet est **obligatoirement** `sujet_impose` s'il existe (annoncé à
     la fin de l'épisode précédent). Fais les étapes 1 à 9.

## 1. Sujet

- Un geste de cuisine ou un goût du quotidien, un mécanisme scientifique démontrable en 80 à 90 s, et une astuce
  applicable : voir « La promesse » et « Pistes » dans `series/assiette/LISEZMOI.md`.
- Jamais un sujet déjà traité (journal des séries, y compris le pilote sur le piment). Alterne « technique de
  cuisine » et « science du goût » d'un épisode à l'autre.
- Interdits : ceux de `sujets.md` (santé, politique, drames, personnes privées, marques…) et ceux de la
  bible : aucune allégation santé ni conseil nutritionnel ; aucune consigne de sécurité alimentaire sans source
  officielle (ANSES, ministère de l'Agriculture, USDA FSIS).

## 2. Recherche et vérification des faits (étape décisive)

Comme pour « Vrai ou faux ? » (ROUTINE.md, étape 2) : `WebSearch` puis **lecture** des pages (`WebFetch`), au moins
**2 sources fiables d'éditeurs différents** pour le fait central, au moins une pour chaque autre fait (universités,
instituts de recherche, sociétés savantes comme l'American Chemical Society, musées et encyclopédies reconnues,
grands médias scientifiques ; un site de recettes ou une marque seulement en complément). Wikipédia sert seulement
à trouver les sources primaires. Recopie dans `sources[].extraits` les phrases exactes. **Chaque nombre dit ou
affiché figure dans un extrait ou découle d'un calcul écrit dans `calcul`** (vérifie le calcul avec un outil, pas de
tête). Quand les sources donnent des valeurs différentes (une température, une date), dis la plage et « selon les
sources ». Au moindre doute non résolu, change de sujet. Vérifie aussi que le sujet que tu annonceras pour
l'épisode suivant (`prochain`) a au moins 2 sources : il engage la semaine suivante.

## 3. Script

Crée `series/assiette/epNN/` (NN sur 2 chiffres) sur le modèle de `series/assiette/ep02/` :
- `narration.txt` : 7 à 9 paragraphes (blocs), **245 à 285 mots** au total (70 à 82 s au débit de la série), tutoiement, structure de la
  bible (mystère, indices, révélation, astuce, rebond, « Dans le prochain épisode, … Les sources sont en description. »).
  **Phrases de 14 à 20 mots, reliées entre elles** (« et », « alors », « mais quand ») : jamais une suite de fragments de 5 mots, c'est ce qui rendait la
  voix hachée. **Écris pour l'image** : des gestes, des objets, une matière qui change ; une action par phrase. Nombres en chiffres, « degrés » en
  toutes lettres, sans points de suspension ni balises.
- `episode.json` : `"theme": "cuisine"`, `"serie": "LA SCIENCE DANS L'ASSIETTE"`, `blocs`, `voix_libre` et `voix` **recopiés de `ep02`** (voix de la
  série : lectrice CML-TTS 12977 ; `ecart_mots` 0, `bonus_pause` −0,5, `debit` [4,9 ; 6,1] : ne pas les changer ; dans `voix_libre.mots_exacts`, les
  mots anglais ou noms propres que la voix risque d'écorcher, comme « steak » ; `mots_exacts` et `prononciation` de `ep02` sont propres à l'oignon :
  les vider), `sources`, `calcul`, `images` (ce que montrent les plans, ce qui est
  illustratif), `publication` (légende **simple**, décision de Nathan du 28/10/2026 ; modèle : `ep02` : accroche + « LA SCIENCE
  DANS L'ASSIETTE, épisode N. », puis « Sources : … », puis les mots-dièse dont `#sciencedanslassiette`,
  indispensable au comptage de la file ; ni explication en plus ni mention de l'IA ; le crédit de licence de la voix,
  « Voix : CML-TTS (CC BY 4.0) », est ajouté automatiquement par `publier.py legende` : ne pas le retirer), `prochain`. Plus de `scenes` : les images
  sont dans `film.py`.
- Lance ensuite `python3 moteur/publier.py journal series/assiette/epNN --statut écrit`, commit, push : une coupure ne fait rien perdre.

## 4. Film : un dessin animé qui explique (le cœur du travail, compte 3 à 5 heures)

1. **L'histoire d'abord.** En trois lignes : qui veut quoi, ce qui l'en empêche, comment ça se dénoue (ép. 2 : « qui attaque tes yeux ? » ; un interrogatoire, un coupable, une parade). Le fil se voit dès la première image.
2. **Découpage**, avant tout code : un tableau « phrase → ce qu'on voit → qui bouge, avec quelle émotion → idée visuelle ou gag → son », **24 à 30 plans** de 1,1 à 4,5 s (le dernier jusqu'à 8 s).
   Relis-le avec la liste « Ce qui fait la différence » de `FILM.md` : chaque image se comprend-elle sans le son ? Quatre mondes au moins ? Un chiffre est-il devenu une situation ? Deux plans voisins se ressemblent-ils ?
   Une couleur par rôle, tenue jusqu'au bout ?
3. **`series/assiette/epNN/film.py`**, `TEXTE_FIXE = False` : ni sous-titres, ni bandeau, ni titre posé sur l'image (demande de Nathan du 30/12/2026). Le marmiton est le héros ; la troupe est dans `troupe.py`. Un objet qui manque se dessine
   (formes simples, couleurs fidèles) et, s'il peut resservir, va dans `troupe.py` ou `cuisine.py` ; jamais d'image téléchargée. Reprendre un plan d'un épisode passé : au plus deux fois, et transformé ; **le décor, l'heure et la première image
   changent à chaque épisode**.
   Écris par paquets de 5 ou 6 plans, et regarde 3 instants par plan avant de continuer :
   `python3 series/assiette/fabriquer.py images series/assiette/epNN 0 1.2 2.4 …` ; puis les transitions (juste avant, pendant, juste après).
4. **Bande-son et musique** à la fin de `film.py` (`BANDE_SON`, `MIXAGE`, `ORCHESTRE = True`, `MUSIQUE` ; `FILM.md`, « Sons et musique de la cuisine ») : un vrai bruit par geste, calé sur l'image ; une couleur de musique par scène.
5. Contrôle au fur et à mesure, sans attendre la fin :
```bash
cd /home/claude/vrai-ou-faux
python3 series/assiette/fabriquer.py provisoire series/assiette/epNN          # chronologie estimée, sans voix
python3 series/assiette/fabriquer.py valider    series/assiette/epNN          # "ok": true exigé
python3 series/assiette/fabriquer.py images     series/assiette/epNN 0 4.2 9  # images finales en grand : sortie/images.jpg
python3 series/assiette/fabriquer.py apercu     series/assiette/epNN          # planche, audit, mesures : tout « OK » exigé
```
6. Regarde (`Read`) `sortie/planche.jpg` et au moins 12 images en grand (ombres coupées net, bras qui cache le sujet, texte trop bas dans son cadre, objet qui flotte). Reprends tout plan vide, immobile, illisible ou qui ressemble à son
   voisin : **au moins un tour de corrections complet**, toujours. Vérifie la 1re image : c'est la miniature.
7. Les images sont des affirmations : couleurs fidèles (viande crue rouge, bouillie grise, saisie brune), niveaux de thermomètre justifiés ou dits
   illustratifs, molécules et cellules présentées comme des schémas (`schema(…)`), leur composition vérifiée. Un gag ne contredit jamais la science. Ce qu'« on dit » reste dans une bulle de pensée. Docstring de chaque plan : ce que montre l'image,
   et ce qui est illustratif.
8. Commit et push de `film.py` après chaque paquet de plans : une coupure ne fait rien perdre.

Temps ou outils insuffisants pour finir : pousse l'état, garde le statut `écrit`, rapporte-le. Un épisode en retard vaut mieux qu'un épisode sans animation.

## 5. Contre-vérification indépendante (obligatoire, avant la voix)

```bash
python3 moteur/rp/dossier.py series/assiette/epNN > /tmp/dossier_epNN.txt
```
Lance un agent (outil `Agent`, type `general-purpose`) qui n'a pas vu ta recherche, avec cette consigne : « Lis
/tmp/dossier_epNN.txt. Ouvre chaque URL (WebFetch ; relance avec offset si la page est coupée) et vérifie que chaque
extrait y figure ; vérifie que chaque phrase de la narration, chaque texte affiché, chaque nombre (refais les
calculs), chaque niveau de thermomètre et la légende sont confirmés par les sources ; signale toute formulation qui
exagère les sources ou qui serait contestable par un spécialiste de la chimie des aliments, et toute image qui
affirme quelque chose de faux. Rends la liste des écarts avec une correction pour chacun, ou « aucun écart ». »
Zéro écart exigé : corrige, refais l'aperçu, refais vérifier (2 tours au maximum). Au moindre doute non résolu,
**ne publie pas** : abandonne proprement et signale-le.

## 6. Voix (lectrice CML-TTS 12977, Kyutai TTS 1.6B)

Identique à ROUTINE_REPORTAGE.md, étape 6, avec `series/assiette/epNN` :
```bash
python3 moteur/voix_libre.py diagnostic            # sinon : python3 moteur/voix_libre.py installer
setsid nohup python3 moteur/voix_libre.py generer series/assiette/epNN --declarer --refaire auto \
  > /tmp/voix_epNN.log 2>&1 < /dev/null & disown
sleep 480; tail -3 /tmp/voix_epNN.log
```
Avec `prises: 2`, compte environ 25 à 35 minutes (deux prises vérifiées par bloc, au débit demandé ; la plus fluide est gardée).
Exigé : une dernière ligne avec `"tout_verifie": true` et `"declare": true`. Voix impossible (réseau) : statut
`en attente de voix` (`python3 moteur/publier.py journal series/assiette/epNN --statut "en attente de voix"`), push,
rapport. Dans `episode.json` → `voix`, garde des `respirations` courtes entre les blocs (0,42 à 0,50 s, comme `ep02`) : une voix lente ou trouée de
silences est la première chose que Nathan a reprochée à la série. Point de
sauvegarde : `python3 moteur/publier.py journal series/assiette/epNN --statut "voix faite"`, commit, push.

## 7. Fabrication complète (≈ 25 à 40 min)

```bash
python3 series/assiette/fabriquer.py voix    series/assiette/epNN      # alignement ≥ 90 % exigé ; affiche le débit de la voix
python3 series/assiette/fabriquer.py valider series/assiette/epNN      # refuse une voix hors de 4,9 à 6,1 syllabes par seconde
/opt/voix-kyutai/bin/python moteur/vf/seconde_oreille.py series/assiette/epNN   # chaque bloc, écrit puis entendu : aucun mot écorché (moteur/VOIX.md)
python3 series/assiette/fabriquer.py images  series/assiette/epNN 0 …  # 12 moments forts, à regarder avant le rendu (les repères se sont recalés sur la vraie voix)
python3 moteur/film/controle_son.py series/assiette/epNN               # aucun passage où la musique ou un bruit dépasse la voix (écart ≥ 3 dB) ; --oreille : ce qu'un modèle d'écoute reconnaît
setsid nohup python3 series/assiette/fabriquer.py tout series/assiette/epNN > /tmp/fab_epNN.log 2>&1 < /dev/null & disown
sleep 480; tail -3 /tmp/fab_epNN.log
```
- Si le processus disparaît sans « terminé », relance la même commande : les plans déjà rendus sont repris. Une correction ne refait que le plan
  touché et ses voisins.
- Statut `conforme` exigé (`sortie/rapport.json`). Sinon corrige (3 tentatives maximum), puis abandonne proprement.
- Lis les lignes « À REGARDER : saut d'une image » du journal : ouvre l'image, garde si c'est voulu (choc, flash, verre qui casse), corrige sinon.
- Regarde six images de `sortie/video.mp4` (ffmpeg, `-ss` avant `-i`) et `sortie/planche.jpg` une dernière fois.
- Point de sauvegarde :
  ```bash
  cp series/assiette/epNN/sortie/planche.jpg series/assiette/epNN/planche.jpg
  cp series/assiette/epNN/sortie/rapport.json series/assiette/epNN/rapport_qc.json
  python3 moteur/publier.py journal series/assiette/epNN --statut fabriqué
  git add -A && git commit -q -m "ASSIETTE NN : fabriqué" && git push origin HEAD:main
  ```

## 8. Hébergement et programmation

```bash
python3 moteur/publier.py heberger series/assiette/epNN series/assiette/epNN/sortie/video.mp4
python3 moteur/publier.py journal  series/assiette/epNN --statut hébergé --video <lien direct>
git add -A && git commit -q -m "ASSIETTE NN : vidéo hébergée" && git push origin HEAD:main
python3 moteur/publier.py legende  series/assiette/epNN
```
- Si la sortie de `heberger` contient `alerte`, recopie-la en tête du rapport.
- **Anti-doublon** : juste avant `createScheduledPost`, relis `getScheduledPosts` ; si une publication porte déjà la
  légende de cet épisode, ne la recrée pas : reprends son `id` et son `uuid` pour l'étape 9.
- Créneau : `getScheduledPosts` (60 prochains jours) enregistré dans `/tmp/posts.json`, puis
  `python3 moteur/publier.py creneau --serie assiette /tmp/posts.json` (premier lundi libre à au moins 48 h).
  Affine l'heure avec `getBestTimeToPostByNetwork` (tiktok, ce jour-là) dans `fenetre_horaire` ; à défaut 18:00.
- `createScheduledPost` (`blogId` 7381054), champ `info` : `autoPublish: true`, `draft: false` (true en MODE ESSAI),
  `providers: [{"network": "tiktok"}]`, `media: [lien direct]`, `text: légende`, `publicationDate: {dateTime,
  timezone: "Europe/Paris"}`, `tiktokData: {privacyOption: "PUBLIC_TO_EVERYONE", title: légende, isAigc: true,
  disableComment: false, disableDuet: false, disableStitch: false, autoAddMusic: false,
  commercialContentThirdParty: false, commercialContentOwnBrand: false}`, plus `descendants: []`,
  `firstCommentText: ""`, `hasNotReadNotes: false`, `mediaAltText: []`, `shortener: false`, `smartLinkData: {ids: []}`.
- `isAigc: true` : TikTok exige d'étiqueter tout contenu généré par IA qui contient un son réaliste, et la voix
  de synthèse en est un (règle de TikTok, pas un choix de la routine). La légende, elle, ne mentionne ni la voix ni
  l'IA (décision de Nathan du 28/10/2026).
- Vérifie avec `getScheduledPosts` que la publication existe et que son `media` pointe vers `static.metricool.com`.

## 9. Journal et sauvegarde

```bash
python3 moteur/publier.py journal series/assiette/epNN --statut programmé --publication <date ISO> \
  --metricool_id <id> --metricool_uuid <uuid> --video <lien direct>
git add -A && git commit -m "ASSIETTE NN : <titre>" && git push origin HEAD:main
```
Pousse toujours sur `main`, jamais sur une branche `claude/…`. Push refusé : `git pull --rebase origin main` puis
`git push origin HEAD:main`. Ne force jamais un push. Complète la ligne de `journal_des_runs_assiette.md`.
Épisode refait et remis en ligne (demande de Nathan seulement) : l'entrée garde l'ancienne publication dans `ancienne_version` ; elle n'est alors
pas orpheline (`publier.py`).

## 10. Rapport final (court, en français)

Titre de l'épisode, date et heure de publication, lien de la vidéo, le fait central et ses sources principales,
le sujet annoncé pour la semaine suivante, et : « Pour l'annuler, supprime la publication dans Metricool avant
cette heure. » En cas d'arrêt : ce qui a bloqué, ce qui n'a **pas** été publié, et ce qu'il faut faire.

## Interdits absolus

- Publier sans `statut: conforme` ou sans « aucun écart » de la contre-vérification (étape 5), ou sans voix vérifiée.
- Publier un épisode sans `film.py`, abaisser un seuil d'animation (`SEUILS`) ou la plage de débit de la voix, ou contourner un contrôle pour passer.
- Publier un épisode en dessous du niveau de `ep02` (version du 01/01/2027) parce que le temps manque : pousse l'état, garde le statut, rapporte-le. Nathan préfère un épisode en retard à un épisode bâclé.
- Montrer une personne réelle, un personnage connu, un logo, ou remettre des sous-titres et des titres fixes.
- Modifier ou supprimer une publication Metricool existante (seule exception : ta propre publication de ce run).
- Dépasser `assiette.file_max` publications en attente ; publier à moins de 48 h.
- Donner des conseils médicaux, nutritionnels, juridiques ou financiers ; une consigne de sécurité alimentaire sans
  source officielle ; traiter de politique, de drames, de personnes privées ; montrer des marques ou
  des images protégées (tout est dessiné par le moteur).
- Inventer une source, un extrait ou un chiffre.
- Utiliser GitHub Actions pour fabriquer l'épisode (réservé aux essais du logiciel).
