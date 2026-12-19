# LA SCIENCE DANS L'ASSIETTE — comment bien cuisiner, et la science derrière le goût

Série TikTok narrée (voix de synthèse « Estelle »), en motion design, **un reportage par semaine** (le lundi à
18 h ; routine automatique : `ROUTINE_ASSIETTE.md` à la racine du dépôt). Elle remplace INFINIMENT depuis le
13/12/2026 (décision de Nathan : « des vrais reportages dynamiques et scénarisés sur la cuisine, comment bien
cuisiner et la science derrière le goût des plats »). Pilote : GOÛT MOLÉCULAIRE, « Le piment n'est pas chaud »,
publié le 03/12/2026 (227 vues au 13/12), hors de ce dépôt.

## La promesse

Un geste de cuisine raté ou un goût mystérieux, une **enquête** pour comprendre, la **révélation** scientifique
(molécules, températures, capteurs du goût), et une **astuce** qu'on peut appliquer le soir même. Chaque fait est
sourcé (sources en description). 80 à 90 s.

## Structure d'un épisode : une enquête en 4 chapitres

La barre des chapitres, en haut de l'écran, est la signature visuelle de la série (elle remplace la règle des
puissances de dix d'INFINIMENT) : `"chapitres": ["LE MYSTÈRE", "L'ENQUÊTE", "LA RÉVÉLATION", "L'ASTUCE"]` dans
`episode.json`, et chaque scène porte `"chapitre": 1…4` (la scène `fin` n'en a pas).

1. **Le mystère** (≤ 10 s) : deux situations qu'on connaît, un résultat qui surprend (scène `duel` : deux objets
   côte à côte, « VS »). La couverture (miniature) pose la question.
2. **L'enquête** : des indices, un par plan (« Premier indice : … »). Scènes `jauge` (thermomètre), `heros`.
3. **La révélation** : le mécanisme, nommé (réaction, molécule, capteur), avec la nuance des sources (« entre 130
   et 150 °C environ, selon les sources »). Scène `reaction` (deux réactifs, un choc, des produits).
4. **L'astuce** : 2 ou 3 gestes concrets (scène `etapes`, coches vertes), puis un rebond (« la même réaction… »).
5. **Fin** : « Prochain épisode : … » + « Les sources sont en description ».

## Rythme « reportage TV » (thème `"theme": "cuisine"`)

- Un plan toutes les 2 à 4 s : découper les blocs en plans (`a_partir_de`) dès qu'une phrase change d'idée.
- Le titre « tape » à son entrée, la caméra pousse à chaque coupe, les objets arrivent avec un léger rebond ; coupes
  plus courtes (0,18 s) qu'INFINIMENT.
- Bruitages : grésillement (poêle), bouillonnement (casserole), coches, choc de la réaction ; `"bruitages":
  ["gresillement:mot", "bouillon:mot"]` dans une scène pour en ajouter sur un mot.
- Jamais d'écran vide : si les objets arrivent sur un mot tardif, mettre un objet d'attente dès `debut`
  (`jusqua` le mot suivant).

## Leçons des contre-vérifications

- 13/12/2026 (ép. 1) : une température de réaction est un **seuil** (« au-delà de 130 à 150 °C environ, selon les
  sources »), pas une fenêtre (« entre … et … ») : une bande de thermomètre va du seuil jusqu'en haut de l'échelle,
  la zone d'incertitude en dégradé ; « au niveau de la mer » se source (USDA, USGS) ; une réaction « s'emballe »
  (elle existe, lente, à basse température), elle ne « se déclenche » pas ; « certains sucres » (les sucres
  réducteurs) ; Maillard « participe » à la couleur du pain ou du café (la caramélisation aussi) ; une astuce
  annoncée pour l'épisode suivant a elle aussi besoin de 2 sources (l'« oignon froid » est contredit par Live
  Science : à démonter, pas à conseiller).
- 19/12/2026 (ép. 2) : un chiffre de presse se vérifie sur ce qu'il mesure (le « up to 40 m/s » de Physics World
  est la vitesse de coupe, celui de Cornell et d'arXiv la vitesse des gouttelettes) ; un schéma de molécule ne
  réutilise pas celui d'une autre (l'acide sulfénique n'a pas d'azote) : « schéma simplifié » ne couvre pas une
  composition fausse.

## Ton

Tutoiement, phrases courtes, une idée par phrase, verbes d'action. 230 à 245 mots (≈ 85 s avec Estelle). Nombres
en chiffres dans la narration, mais « degrés » en toutes lettres (« 100 degrés ») ; l'écran affiche « 100 °C ». Ni
points de suspension ni balises. Pas d'emphase qui dépasse les sources :
- une température de réaction est une plage (« vers », « entre … et … environ, selon les sources ») ;
- « presque aussitôt », « trop lente pour vraiment » quand la source nuance ;
- la réaction de Maillard n'est pas la caramélisation (sucres seuls) : ne pas les confondre.

## Rigueur

- Chaque nombre dit ou affiché figure dans l'extrait d'une source (`episode.json` → `sources`), au moins deux
  éditeurs différents pour le fait central ; calcul écrit dans `calcul` ; ce que montrent les images dans `images`
  (les niveaux d'un thermomètre sont des affirmations : les justifier ou les dire illustratifs).
- Contre-vérification par un agent indépendant avant publication (`python3 moteur/rp/dossier.py`) : zéro écart.
- **Interdits propres au thème** : aucune allégation santé ni conseil nutritionnel (« bon / mauvais pour la
  santé », régimes, calories, cancer, acrylamide…), aucune consigne de sécurité alimentaire (cuisson de la volaille,
  du porc, des œufs…) sans source officielle (ANSES, ministère de l'Agriculture, USDA FSIS) ; pas de marques mises
  en avant (une source commerciale peut être citée en description, jamais montrée).

## Fabrication

Moteur générique `moteur/rp` (format : `moteur/rp/FORMAT_REPORTAGE.md`, section « Thème cuisine »).
```bash
python3 series/assiette/fabriquer.py provisoire series/assiette/epNN   # scènes réglées avant la voix
python3 series/assiette/fabriquer.py apercu     series/assiette/epNN
python3 moteur/voix_libre.py generer series/assiette/epNN --declarer
python3 series/assiette/fabriquer.py tout       series/assiette/epNN   # vidéo + contrôles (« conforme »)
```

## Voix et étiquette IA

**Voix de la série depuis le 13/12/2026 (choisie par Nathan à l'écoute) : la lectrice CML-TTS n° 12977**, une voix
française de livres audio, plus mélodieuse qu'Estelle (« on sent une légère passion »). Réglages, à recopier dans
chaque `episode.json` (modèle : `ep01`) :
```json
"voix_libre": {"moteur": "kyutai-1.6b", "voix_16b": "cml-tts/fr/12977_10625_000037-0001_enhanced.wav",
               "temperature_16b": 0.6, "cfg": 3.0, "prises": 2, "mots_exacts": ["steak"]},
"voix": {"traitement": "naturel", "eclaircir": false, "pauses": 0.75, "pause_max_s": 0.32,
         "respirations": {"…": 0.6}}
```
- `mots_exacts` : les mots clés que la voix risque d'écorcher (mots anglais comme « steak », « burger »,
  « cookie », noms propres) ; la transcription doit les entendre tels quels, sinon la prise est refaite. Ne pas y
  mettre de mots que la transcription écrit autrement même bien prononcés.
- `pause_max_s` 0,32 : aucune pause de plus de 0,32 s à l'intérieur d'un bloc (les passages d'un bloc à l'autre
  gardent leur respiration).
- `cfg` 3 : la voix colle davantage à la lectrice (plus d'expression) ; `prises` 2 : deux prises vérifiées par bloc,
  la plus mélodieuse est gardée (d'une prise à l'autre, l'étendue varie de 11 à 17 demi-tons).
- `traitement: "naturel"` : ni aigus artificiels ni compresseur (mesuré : ils ajoutaient du souffle) ;
  `pauses: 0.75` : pauses raccourcies d'un quart (le « haché » venait des pauses longues à chaque ponctuation).
- **Licence** : CML-TTS est sous CC BY 4.0 : `publier.py legende` ajoute automatiquement « Voix : CML-TTS (CC BY 4.0) »
  avant les mots-dièse (accord de Nathan du 13/12/2026). Ne jamais retirer cette ligne.
- **Étiquette TikTok** « contenu généré par IA » (`isAigc: true`) : TikTok exige d'étiqueter tout contenu généré par
  IA qui contient un son réaliste. La légende ne mentionne pas l'IA.
- Écriture pour cette voix : chaque point, deux-points ou virgule devient une pause. Lier les idées (« il ressort
  gris. Pose… » plutôt qu'une suite de fragments de deux mots) ; une série de phrases très courtes sonne hachée.
- « Vrai ou faux ? » garde Estelle (point de comparaison jusqu'au 18/01/2027).

## Épisodes

| N° | Dossier | Sujet | Statut |
|---|---|---|---|
| 1 | `ep01` | Pourquoi la viande bouillie reste grise ? (réaction de Maillard ; tient la promesse du pilote) | fabriqué le 13/12/2026 (conforme, 85,6 s), programmé pour le lundi 28/12/2026 18:00 |
| 2 | `ep02` | Pourquoi l'oignon te fait pleurer ? (alliinase, facteur lacrymal, gouttelettes de l'étude Cornell 2025) | fabriqué le 19/12/2026 (conforme, 83,3 s), programmé pour le lundi 04/01/2027 18:00 |
| 3 | à écrire | Pourquoi la menthe semble froide (TRPM8 ; sources lues : communiqué Nobel 2021, The Conversation) | — |

## Pistes (à vérifier avant écriture)

- Pourquoi une pincée de sel rend le café ou le chocolat moins amer (le sel masque l'amertume).
- Pourquoi les pâtes collent, et pourquoi l'huile dans l'eau ne sert à rien.
- Pourquoi on pleure moins avec un oignon froid ou un couteau bien aiguisé (si l'ép. 2 ne l'a pas déjà dit).
- La coriandre a un goût de savon pour certains : un gène olfactif (OR6A2).
- Pourquoi la menthe semble froide (capteur TRPM8, prolongement du pilote sur le piment).
- Pourquoi une mayonnaise « tranche », et comment la rattraper (émulsion).
- Pourquoi la pomme brunit à l'air, et pourquoi le citron l'en empêche.
