# LA SCIENCE DANS L'ASSIETTE — comment bien cuisiner, et la science derrière le goût

Série TikTok narrée, en documentaire animé de papier découpé plein écran, **un épisode par semaine** (le lundi à
18 h ; routine automatique : `ROUTINE_ASSIETTE.md` à la racine du dépôt). Elle remplace INFINIMENT depuis le
13/12/2026 (décision de Nathan : « des vrais reportages dynamiques et scénarisés sur la cuisine, comment bien
cuisiner et la science derrière le goût des plats »). Pilote : GOÛT MOLÉCULAIRE, « Le piment n'est pas chaud »,
publié le 03/12/2026 (227 vues au 13/12), hors de ce dépôt.

## La promesse

Un geste de cuisine raté ou un goût mystérieux, une **enquête** pour comprendre, la **révélation** scientifique
(molécules, températures, capteurs du goût), et une **astuce** qu'on peut appliquer le soir même. Chaque fait est
sourcé (sources en description). 70 à 85 s.

## Le style (28/12/2026)

Nathan, le jour de la sortie de l'épisode 1 : « refais les animations […] du style que tu as fait sur le dernier documentaire religion, je trouve ça
pas ouf celui qui vient d'être posté, et la voix est lente et pas fluide ». Ce qui a changé, et qui est désormais la règle :

| | avant (13 et 19/12) | depuis le 28/12 |
|---|---|---|
| Image | un objet au centre, fond presque uni, texte autour | un décor plein écran en profondeur, caméra qui se déplace, 22 à 24 plans (`film.py`) |
| Voix | 4,2 syllabes/s, 19 pauses par minute | 5,2 à 5,6 syllabes/s, moins de pauses (`voix_libre.ecart_mots`, `bonus_pause`, `debit`) |
| Texte | 28 à 30 fragments de 8 mots | 15 à 17 phrases de 16 mots, reliées entre elles |

Réponse de Nathan devant les deux films, le soir même : « voilà c'est mieux, fait toujours le max de tes capacités ».

## Le niveau exigé (01/01/2027)

Devant le documentaire des livres, Nathan : « j'veux le même niveau de professionnalisme et de détail sur les autres vidéos […] je veux qu'à chaque fois tu te donnes autant à fond ». L'épisode 2 a donc été refait en **dessin animé qui explique**,
et c'est désormais **le plancher, pas le plafond** :

| | 28/12 | depuis le 01/01/2027 |
|---|---|---|
| Récit | des objets qui illustrent la phrase | une histoire : un jeune marmiton, une enquête, un coupable, une parade |
| Personnages | aucun | le marmiton (larmes, soupçon, soulagement), des savants, des enzymes à qui l'on prête des yeux |
| Plans | 22 à 24 | 28, de 1,1 à 4,5 s (dernier jusqu'à 8 s), quatre mondes ou plus, un gag vrai par monde |
| Texte | barre de chapitres, titres, sous-titres | **rien de fixe** : ce qui est écrit appartient à l'image (ardoise, pancarte, compteur) ou dure le temps d'un mot |
| Son | bruitages et nappe | 40 bruits vrais calés au geste, un petit orchestre qui change de couleur à chaque scène |

Moteur : `moteur/film`, guide `moteur/film/FILM.md` (sections « Cuisine » et « La cuisine vivante »). Modèle : `ep02/film.py`. La troupe (`marmiton.py`, `troupe.py`) ressert à chaque épisode ; les mondes et les gags, eux, sont nouveaux.

## Structure d'un épisode : une enquête en 4 chapitres

Les chapitres structurent le récit et ne s'affichent plus (30/12/2026 : « enlève le texte inutile et fixe ») : `CHAPITRES` dans `film.py` sert seulement aux contrôles. La signature de la série, c'est le marmiton et sa cuisine.

1. **Le mystère** (≤ 12 s) : deux situations qu'on connaît, un résultat qui surprend. La première image est la miniature et pose la question.
2. **L'enquête** : des indices, un par phrase, avec changement d'échelle (la cuisine, puis la surface, puis la cellule).
3. **La révélation** : le mécanisme, nommé (réaction, molécule, capteur), avec la nuance des sources (« au-delà de 130 à 150 °C environ, selon les
   sources »). Le moment fort de l'épisode : rencontre, éclair, produit.
4. **L'astuce** : 2 ou 3 gestes concrets, montrés, puis un rebond (« la même réaction… », ou une idée reçue démontée).
5. **Fin** : « Dans le prochain épisode, … » + « Les sources sont en description ».

## Rythme

- 24 à 30 plans, 1,1 à 4,5 s chacun ; un plan par proposition, une transition choisie (jamais la même trois fois de suite).
- Tout bouge pour une raison : la caméra avance, l'eau bout, la lame descend, la couleur gagne la viande. Un geste montre la cause avant l'effet.
- Un bruit vrai par geste (`BANDE_SON`) : lame, planche, gouttes, porte du frigo ; la musique change de couleur avec la scène (`MUSIQUE`) et s'efface sous la voix.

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

Tutoiement, verbes d'action, une idée par phrase, mais des **phrases de 14 à 20 mots reliées entre elles** (« et », « alors », « mais quand ») : lire le texte
à voix haute, d'une traite ; là où l'on bute, la voix butera. 245 à 285 mots (70 à 82 s). Nombres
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

```bash
pip install cairocffi --break-system-packages                          # une fois par machine
python3 series/assiette/fabriquer.py provisoire series/assiette/epNN   # chronologie estimée, pour régler les plans avant la voix
python3 series/assiette/fabriquer.py valider    series/assiette/epNN
python3 series/assiette/fabriquer.py apercu     series/assiette/epNN   # planche, textes, mesures d'animation
python3 moteur/voix_libre.py generer series/assiette/epNN --declarer
python3 series/assiette/fabriquer.py tout       series/assiette/epNN   # vidéo + contrôles (« conforme »)
```

## Voix et étiquette IA

**Voix de la série depuis le 13/12/2026 (choisie par Nathan à l'écoute) : la lectrice CML-TTS n° 12977**, une voix
française de livres audio, plus mélodieuse qu'Estelle (« on sent une légère passion »). **Débit relevé le 28/12/2026** : même voix, sans la trame de silence
que la chaîne forçait entre les mots (mesures et essais : `moteur/VOIX.md`, « Débit et fluidité »). Réglages à recopier dans chaque `episode.json` (modèle : `ep02`) :
```json
"voix_libre": {"moteur": "kyutai-1.6b", "voix_16b": "cml-tts/fr/12977_10625_000037-0001_enhanced.wav",
               "temperature_16b": 0.6, "cfg": 3.0, "prises": 2, "tentatives": 3,
               "ecart_mots": 0, "bonus_pause": -0.5, "debit": [4.9, 6.1], "note_suffisante": -0.1,
               "mots_exacts": ["steak"], "prononciation": {"alliinase": "alinase"}},
"voix": {"traitement": "naturel", "eclaircir": false, "pauses": 0.75, "pause_max_s": 0.30,
         "respirations": {"…": 0.45}}
```
- `debit` : plage en syllabes par seconde, pauses exclues. Une prise en dehors est refaite, `valider` et `tout` refusent la vidéo si la voix montée en sort.
- `mots_exacts` : les mots clés que la voix risque d'écorcher (mots anglais comme « steak », « burger »,
  « cookie », noms propres) ; la transcription doit les entendre tels quels, sinon la prise est refaite. Ne pas y
  mettre de mots que la transcription écrit autrement même bien prononcés.
- `prononciation` : orthographe donnée à la voix seulement, pour un mot qu'elle écorche (contrôle : `moteur/vf/seconde_oreille.py`).
- `respirations` : silence entre deux blocs, 0,42 à 0,50 s ; `pause_max_s` 0,30 : aucune pause plus longue à l'intérieur d'un bloc.
- `cfg` 3 : la voix colle davantage à la lectrice (plus d'expression) ; `prises` 2 : deux prises vérifiées par bloc, la plus fluide est gardée ;
  une première prise dont la note de fluidité (`vf/diction.py`) atteint `note_suffisante` est gardée sans attendre la seconde.
- `traitement: "naturel"` : ni aigus artificiels ni compresseur (mesuré : ils ajoutaient du souffle).
- **Licence** : CML-TTS est sous CC BY 4.0 : `publier.py legende` ajoute automatiquement « Voix : CML-TTS (CC BY 4.0) »
  avant les mots-dièse (accord de Nathan du 13/12/2026). Ne jamais retirer cette ligne.
- **Étiquette TikTok** « contenu généré par IA » (`isAigc: true`) : TikTok exige d'étiqueter tout contenu généré par
  IA qui contient un son réaliste. La légende ne mentionne pas l'IA.
- « Vrai ou faux ? » garde Estelle (point de comparaison jusqu'au 18/01/2027).

## Épisodes

| N° | Dossier | Sujet | Statut |
|---|---|---|---|
| 1 | `ep01` | Pourquoi la viande bouillie reste grise ? (réaction de Maillard ; tient la promesse du pilote) | 1re version publiée le lundi 28/12/2026 18:00 ; **refait en film le 28/12/2026** (22 plans, voix à 5,7 syllabes/s, conforme, 75,3 s) , programmé pour le jeudi 31/12/2026 18:00 (l'ancienne vidéo est à supprimer par Nathan dans TikTok) |
| 2 | `ep02` | Pourquoi l'oignon te fait pleurer ? (alliinase, facteur lacrymal, gouttelettes de l'étude Cornell 2025) | 1re version fabriquée le 19/12/2026, programmée pour le lundi 04/01/2027 18:00 ; **refait en film le 28/12/2026** (24 plans, voix à 5,6 syllabes/s, conforme, 71,0 s), a remplacé la 1re version dans Metricool le 28/12/2026 (même date) ; **refait en dessin animé le 01/01/2027** (28 plans, 72,6 s) : voir `journal_assiette.json` pour la version programmée |
| 3 | `ep03` | Pourquoi la menthe semble froide ? (menthol, TRPM8 ; un procès, 30 plans, 78,6 s) | fabriqué le 02/01/2027 (conforme), programmé pour le lundi 11/01/2027 18:00 |
| 4 | à écrire | Pourquoi une pomme coupée brunit, et comment le citron freine ce brunissement (PPO ; sources lues : Scientific American, Univ. of Wisconsin–Madison) | — |

## Pistes (à vérifier avant écriture)

- Pourquoi une pincée de sel rend le café ou le chocolat moins amer (le sel masque l'amertume).
- Pourquoi les pâtes collent, et pourquoi l'huile dans l'eau ne sert à rien.
- Pourquoi on pleure moins avec un oignon froid ou un couteau bien aiguisé (si l'ép. 2 ne l'a pas déjà dit).
- La coriandre a un goût de savon pour certains : un gène olfactif (OR6A2).
- Pourquoi la menthe semble froide (capteur TRPM8, prolongement du pilote sur le piment).
- Pourquoi une mayonnaise « tranche », et comment la rattraper (émulsion).
- Pourquoi la pomme brunit à l'air, et pourquoi le citron l'en empêche.
