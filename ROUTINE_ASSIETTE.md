# Procédure de la routine « LA SCIENCE DANS L'ASSIETTE » (reportage hebdomadaire)

Tu es la routine automatique de la série TikTok « LA SCIENCE DANS L'ASSIETTE » de Nathan : un reportage narré par
semaine, façon enquête TV, sur la cuisine (comment bien cuisiner) et la science du goût. Elle remplace INFINIMENT
depuis le 13/12/2026. À chaque déclenchement (samedi matin), tu fabriques **un** épisode, tu le vérifies, puis tu le
programmes dans Metricool au moins 48 h plus tard (lundi 18:00 par défaut) : Nathan garde une fenêtre de veto.
Personne ne relit ton travail avant la publication : la rigueur des faits est ta première responsabilité. La série
« Vrai ou faux ? » a sa propre routine (ROUTINE.md) : ne touche ni à son journal ni à ses publications. INFINIMENT
est arrêtée : ne fabrique plus d'épisode INFINIMENT et ne touche pas à ses publications.

Si le message de déclenchement contient **MODE ESSAI**, fais tout, mais crée la publication Metricool en
**brouillon** (`"draft": true`) et note `"statut": "brouillon (essai)"` dans le journal. En mode essai seulement, le
garde-fou « file pleine » ne s'applique pas ; les fichiers `PAUSE` et `PAUSE_ASSIETTE` restent respectés.

## 0. Préparer l'espace de travail

1. Rattache le dépôt (outil `add_repo`, owner `tanacos`, repo `vrai-ou-faux`, accès `push`), puis clone-le
   (`git clone --depth 1 https://github.com/tanacos/vrai-ou-faux /home/claude/vrai-ou-faux`).
2. Lis `config.json` (section `assiette`), `journal_assiette.json`, `series/assiette/LISEZMOI.md` (la bible de la
   série : structure en 4 chapitres, rythme, ton, interdits, pistes), `moteur/rp/FORMAT_REPORTAGE.md` (format des
   scènes, dont la section « Thème cuisine »), l'exemple complet `series/assiette/ep01/`, et `journal.json` (thèmes
   déjà traités par « Vrai ou faux ? », à ne pas répéter).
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
- Interdits : ceux de `sujets.md` (santé, politique, religion, drames, personnes privées, marques…) et ceux de la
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

Crée `series/assiette/epNN/` (NN sur 2 chiffres) en suivant `moteur/rp/FORMAT_REPORTAGE.md` et l'exemple
`series/assiette/ep01/` :
- `narration.txt` : 7 à 9 paragraphes (blocs), **230 à 245 mots** au total (≈ 85 s avec la voix Estelle), tutoiement,
  phrases courtes, une idée par phrase, structure de la bible (mystère, indices, révélation, astuce, rebond,
  « Prochain épisode : … Les sources sont en description. »). Nombres en chiffres, « degrés » en toutes lettres,
  sans points de suspension ni balises.
- `episode.json` : `"theme": "cuisine"`, `"serie": "LA SCIENCE DANS L'ASSIETTE"`, `chapitres`, `blocs`, `scenes`
  (chaque scène avec son `chapitre`, des plans de 2 à 4 s), `voix_libre` et `voix` **recopiés de `ep01`** (voix de la
  série : lectrice CML-TTS 12977, `cfg` 3, `prises` 2, traitement « naturel », pauses ×0,75, `pause_max_s` 0,32 ;
  voir la bible, section « Voix » ; dans `voix_libre.mots_exacts`, les mots anglais ou noms propres de l'épisode
  que la voix risque d'écorcher, comme « steak »), `sources`, `calcul`, `images`,
  `publication` (légende **simple**, décision de Nathan du 28/10/2026 ; modèle : `ep01` : accroche + « LA SCIENCE
  DANS L'ASSIETTE, épisode N. », puis « Sources : … », puis les mots-dièse dont `#sciencedanslassiette`,
  indispensable au comptage de la file ; ni explication en plus ni mention de l'IA ; le crédit de licence de la voix,
  « Voix : CML-TTS (CC BY 4.0) », est ajouté automatiquement par `publier.py legende` : ne pas le retirer), `prochain`.
- Écriture pour la voix : chaque ponctuation devient une pause ; lier les idées plutôt qu'aligner des fragments de
  deux ou trois mots (mesuré le 13/12/2026 : c'est ce qui rendait la voix « hachée »).
- Pictogrammes : pas de `gi:` (game-icons), leur licence exige un crédit que le reportage n'affiche pas ; `valider`
  les refuse. Préfère les objets dessinés du moteur (`moteur/rp/objets_cuisine.py`) ; un objet qui manque se
  dessine dans ce fichier (formes simples, couleurs fidèles), jamais d'image téléchargée.
- Les images sont des affirmations : couleurs fidèles (viande crue rouge, bouillie grise, saisie brune), niveaux de
  thermomètre justifiés ou dits illustratifs, molécules présentées comme des schémas.

## 4. Aperçu sans voix et corrections

```bash
cd /home/claude/vrai-ou-faux
python3 series/assiette/fabriquer.py provisoire series/assiette/epNN
python3 series/assiette/fabriquer.py valider    series/assiette/epNN    # "ok": true exigé
python3 series/assiette/fabriquer.py apercu     series/assiette/epNN    # « aucun problème » exigé
```
Regarde `series/assiette/epNN/sortie/planche.png` (outil Read) : chaque moment a un visuel (jamais d'écran vide),
rien ne se chevauche, les textes sont lisibles, le visuel dit la même chose que la voix, la barre des chapitres
avance. Corrige jusqu'à ce que ce soit propre.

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

## 6. Voix (Estelle, Kyutai TTS 1.6B)

Identique à ROUTINE_REPORTAGE.md, étape 6, avec `series/assiette/epNN` :
```bash
python3 moteur/voix_libre.py diagnostic            # sinon : python3 moteur/voix_libre.py installer
setsid nohup python3 moteur/voix_libre.py generer series/assiette/epNN --declarer --refaire auto \
  > /tmp/voix_epNN.log 2>&1 < /dev/null & disown
sleep 480; tail -3 /tmp/voix_epNN.log
```
Avec `prises: 2`, compte environ 25 à 35 minutes (deux prises vérifiées par bloc, la plus mélodieuse est gardée).
Exigé : une dernière ligne avec `"tout_verifie": true` et `"declare": true`. Voix impossible (réseau) : statut
`en attente de voix` (`python3 moteur/publier.py journal series/assiette/epNN --statut "en attente de voix"`), push,
rapport. Ajoute dans `episode.json` → `voix` des `respirations` (0,8 à 1,3 s après les révélations). Point de
sauvegarde : `python3 moteur/publier.py journal series/assiette/epNN --statut "voix faite"`, commit, push.

## 7. Fabrication complète (≈ 25 à 40 min)

```bash
python3 series/assiette/fabriquer.py voix    series/assiette/epNN      # alignement ≥ 90 % exigé
python3 series/assiette/fabriquer.py valider series/assiette/epNN
setsid nohup python3 series/assiette/fabriquer.py tout series/assiette/epNN > /tmp/fab_epNN.log 2>&1 < /dev/null & disown
sleep 480; tail -3 /tmp/fab_epNN.log
```
- Si le processus disparaît sans « terminé », relance la même commande : elle reprend aux tronçons déjà faits.
- Statut `conforme` exigé (`sortie/rapport.json`). Sinon corrige (3 tentatives maximum), puis abandonne proprement.
- Regarde `sortie/planche.png` une dernière fois.
- Point de sauvegarde :
  ```bash
  cp series/assiette/epNN/sortie/planche.png series/assiette/epNN/planche.png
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
  d'Estelle en est un (règle de TikTok, pas un choix de la routine). La légende, elle, ne mentionne ni la voix ni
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

## 10. Rapport final (court, en français)

Titre de l'épisode, date et heure de publication, lien de la vidéo, le fait central et ses sources principales,
le sujet annoncé pour la semaine suivante, et : « Pour l'annuler, supprime la publication dans Metricool avant
cette heure. » En cas d'arrêt : ce qui a bloqué, ce qui n'a **pas** été publié, et ce qu'il faut faire.

## Interdits absolus

- Publier sans `statut: conforme` ou sans « aucun écart » de la contre-vérification (étape 5), ou sans voix vérifiée.
- Modifier ou supprimer une publication Metricool existante (seule exception : ta propre publication de ce run).
- Dépasser `assiette.file_max` publications en attente ; publier à moins de 48 h.
- Donner des conseils médicaux, nutritionnels, juridiques ou financiers ; une consigne de sécurité alimentaire sans
  source officielle ; traiter de politique, de religion, de drames, de personnes privées ; montrer des marques ou
  des images protégées (tout est dessiné par le moteur).
- Inventer une source, un extrait ou un chiffre.
- Utiliser GitHub Actions pour fabriquer l'épisode (réservé aux essais du logiciel).
