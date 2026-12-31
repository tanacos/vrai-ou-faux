# Couche voix

Deux voix possibles pour « Vrai ou faux ? » (tableau) ; **UN RÉCIT, DEUX TEXTES a une voix créée sur mesure, voir la dernière section** ; tout le reste (montage, sous-titres, mixage, contrôles) se fait ici, de façon reproductible.

| | **Estelle (Kyutai TTS 1.6B)**, par défaut | Célian (ElevenLabs), facultative |
|---|---|---|
| Licence | poids CC BY 4.0 : usage commercial permis, licence des poids du modèle ; depuis le 28/10/2026, aucune mention dans la légende (décision de Nathan) ; voix Estelle cédée en CC0 | offre gratuite : **aucun usage commercial** ; offre payante requise pour un compte rémunéré |
| Où elle tourne | dans la session de la routine (processeur), ≈ 20 min par épisode (5 min pour un paragraphe à refaire) | serveurs ElevenLabs, via le connecteur + relais GitHub |
| Prérequis | accès réseau à PyPI, download.pytorch.org et Hugging Face (voir plus bas) | crédits (1 par caractère) |

`config.json` : `"voix_active": true`, `"voix_moteur": "kyutai-1.6b"`.

## Estelle : `moteur/voix_libre.py`

```bash
python3 moteur/voix_libre.py diagnostic                          # {"ok": true} si tout est prêt, sinon ce qui manque
python3 moteur/voix_libre.py installer                           # paquets + ffmpeg, puis diagnostic (code 0 = prêt)
python3 moteur/voix_libre.py generer DOSSIER_DE_L_EPISODE --declarer
#   interrompu en route : relancer la même commande, les paragraphes déjà vérifiés sont repris (voix/partiel, hors dépôt)
python3 moteur/voix_libre.py generer DOSSIER --declarer --refaire bloc1,bloc2   # ne refait que ces paragraphes
python3 moteur/voix_libre.py generer DOSSIER --declarer --refaire auto          # ceux dont le texte a changé
python3 moteur/voix_libre.py horodater DOSSIER                   # refait les mots horodatés d'une prise, bloc par bloc
```
- Environnement : `installer` crée un Python à part dans `/opt/voix-kyutai` (moshi impose numpy < 2.3, le moteur
  vidéo utilise un numpy récent) ; `diagnostic`, `generer` et `horodater` s'y relancent tout seuls. moshi 0.2.11 est
  installé sans ses dépendances puis complété une à une, avec sentencepiece ≥ 0.2.1 : la version 0.2.0 qu'il exige
  n'existe pas compilée pour Python 3.13 et sa compilation échoue (constaté le 21/10/2026).
- Texte lu : épisode « Vrai ou faux ? » → les blocs de `vf.voix.narration_quiz` (ouverture, affirmations,
  verdicts, panneaux, score, annonce ; clés `voix_*` du script pour corriger une lecture) ; reportage → le fichier
  `narration` (un paragraphe par bloc). Les nombres, unités et sigles sont écrits en lettres pour la voix
  seulement (`vf/nombres.py` : « 380 000 » → « trois cent quatre-vingt mille », « ADN » → « A-D-N ») ; l'écran et
  les sous-titres gardent les chiffres.
- Chaque bloc est généré séparément (0,5 s de silence entre deux blocs, bornes exactes notées dans
  `prise_mots.json` → `blocs` : le découpage du quiz se fait sur ces bornes, pas sur la transcription), puis relu
  par une transcription indépendante (faster-whisper medium) et refait (4 essais) s'il manque 3 mots ou plus, s'il
  s'en ajoute, ou s'il y a une syllabe parasite au début. Un bloc de 3 mots ou moins doit en plus être entendu mot
  pour mot ; un bloc de 6 mots ou moins ne doit pas s'étirer (parole ≤ 0,3 s par syllabe + 0,35 s), et le mot
  « faux » ou « vrai » qu'il contient doit être entendu tel quel. Constaté le 20 et le 21/10/2026 : « Faux ! » isolé
  sortait en « Fouuuu… » (1,1 s) ou entendu « fou », « C'est faux ! » entendu « c'est fou » 4 fois sur 6 ; le verdict
  se dit donc « Eh non, c'est faux ! » / « Eh oui, c'est vrai ! » (6 prises justes sur 6 chacune), et un bloc court a
  8 essais au lieu de 4. Code de sortie 0 seulement si tout est vérifié ; `--declarer` écrit alors le champ `voix`
  dans `episode.json` (`"eclaircir": true` : étape « micro studio »).
- Mots horodatés : la transcription indépendante de **chaque bloc** (celle de la vérification), placée sur la prise
  (`voix/prise_mots.json`) ; un bloc repris par `--refaire` garde ses mots d'origine. Ils sont ensuite alignés sur le
  script **à l'intérieur de leur bloc** (`vf.voix.aligner_dans_blocs`, ≥ 90 % exigé) : un mot retrouvé hors de son
  bloc est rejeté, et les mots non retrouvés sont répartis sur la parole réelle de leur bloc. (Le 20/10/2026, la
  transcription d'une prise entière avait sauté « vers nous depuis presque 13,8 milliards d'années. Alors pourquoi
  46 milliards, et » : les sous-titres de ce passage auraient défilé en un éclair.)
- Mémoire : modèle de voix + transcription ≈ 7,5 Gio au maximum. Sur une machine de moins de 14 Gio, `generer`
  ajoute un fichier d'échange sur disque (`/var/tmp/voix_libre.swap`) pour que le pic ne fasse pas tuer le calcul.

Mesures (GitHub Actions, 4 cœurs, 16 Go, 20/10/2026) : quiz « sommeil » (20 blocs, 81 s de voix) en 22 min, mémoire
maximale 7,2 Gio ; reportage INFINIMENT 2 (7 blocs, 88 s) en 19 min, 6,4 Gio ; tous les blocs vérifiés au premier
essai. Sur 2 cœurs, compter environ le double. Une session à 8 Go de mémoire est juste : `generer` y ajoute un
fichier d'échange de 6 à 7 Go ; si la génération est tout de même tuée, l'épisode sort sans voix (quiz) ou attend
(reportage).

### Ce que l'environnement de la tâche planifiée doit autoriser

Les sessions des tâches planifiées créées depuis l'application Claude prennent leurs droits réseau dans **claude.ai →
Paramètres → Capacités** → « Exécution de code et création de fichiers » → accès réseau sortant (le proxy de la
session l'indique lui-même). Liste réglée par Nathan le 21/10/2026 (les « *. » ne sont pas pris en compte : chaque
nom exact compte) :
```
pypi.org, files.pythonhosted.org      (gestionnaires de paquets)
huggingface.co                        (adresses des fichiers du modèle)
us.aws.cdn.hf.co                      (serveur qui les envoie réellement)
download.pytorch.org                  (PyTorch pour processeur, ≈ 200 Mo…)
download-r2.pytorch.org               (… dont les fichiers sont servis ici)
```
Une tâche planifiée de type Claude Code (dépôt et environnement choisis dans claude.ai/code/routines) prend au
contraire ses droits dans son environnement : **Network access** → **Custom**, mêmes domaines. `voix_libre.py
diagnostic` télécharge 16 octets d'un vrai fichier du modèle : il dit en quelques secondes si tout passe, et sinon
quel serveur est refusé.

Mesures dans une session de tâche planifiée (2 cœurs Xeon avec AMX, 8 Go, 21/10/2026) : installation 47 s ;
téléchargement et chargement du modèle 284 s (5,3 Go, bfloat16, 3,4 Gio en mémoire) ; un paragraphe de 11,9 s
d'audio généré et vérifié en 115 s (≈ 10 fois le temps réel) ; mémoire maximale 5,7 Gio (fichier d'échange de
7 Go ajouté, inutilisé). Un épisode complet (≈ 85 s de voix) : ≈ 15 à 20 min de génération.

Les poids (≈ 4 Go pour la voix, 1,5 Go pour la transcription) se téléchargent au premier usage de chaque session.

GitHub Actions (branche `essai-voix`, workflows `voix-episode` et `controle-ecoute`) sert aux **essais** du moteur
seulement : les conditions de GitHub réservent ses machines à la construction et aux tests du logiciel, pas à la
production de chaque épisode.

## Contrôles

`python3 -m vf.voix verifier episodes/NNN-slug/episode.json` (quiz) : alignement ≥ 90 %, aucune coupe entre deux
blocs tombée dans la parole. La fabrication ajoute ensuite « synchro voix » (≤ 40 ms), « voix alignée sur le
script », « phrases découpées dans les silences », « phrases sans chevauchement ».

Ce que les contrôles ne garantissent pas : la prononciation exacte d'un nombre ou d'un nom propre. La
transcription de contrôle se trompe elle-même sur certains nombres français (« trois cent quatre-vingt mille »
transcrit « 300-420 000 » par Whisper medium et large-v3) : un écart de chiffres n'est pas compté comme un trou.
Pour un doute, le workflow d'essai `controle-ecoute` (Whisper large-v3) ou une écoute humaine tranchent.

## Corriger après coup sans régénérer

Une phrase à **supprimer** d'une prise déjà générée (fait contesté découvert après coup) se retire sans
régénérer : dans `episode.json` (série INFINIMENT), `voix.narration_prise` = texte lu dans la prise,
`voix.retraits` = `[{"bloc": "…", "phrase": "…"}]`, et `narration` = ce texte moins ces phrases. La fabrication coupe
la prise au milieu des silences qui encadrent la phrase (`vf.voix.retirer_phrase`) et refuse une coupe tombée dans la
parole. Une phrase à **reformuler** impose une nouvelle prise.

## ElevenLabs (facultatif, offre payante)

Procédure conservée pour mémoire (épisodes de démonstration `demos/004-sommeil-voix`, `series/infiniment/ep01`) :
`python3 -m vf.voix texte …` (texte à faire lire), `creative_generate_speech` (`eleven_v4`, voix Célian
`DGTOOUoGpoP6UZ9uSWfA`), rapatriement par `moteur/relais.py` (les sessions ne joignent pas le stockage
d'ElevenLabs ; le relais passe par une branche jetable du dépôt public, donc les prises relayées sont publiques),
horodatage par `creative_transcribe_audio`, champ `voix` du script. Offre gratuite : aucun usage commercial, même
après un abonnement (« before or after », https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform).


## Réglages par épisode (13/12/2026)

Dans `episode.json` → `voix_libre` : `voix_16b` (voix du dépôt `kyutai/tts-voices`, ex.
`cml-tts/fr/12977_10625_000037-0001_enhanced.wav`), `temperature_16b` (0,6), `cfg` (guidage, valeurs permises 1 à 4
par pas de 0,5 ; 2 par défaut, 3 = voix plus expressive), `prises` (nombre de prises vérifiées par bloc ; la plus
mélodieuse est gardée, mesure Praat via `praat-parselmouth`), `mots_exacts` (mots clés que la transcription doit
entendre tels quels), `nom_voix`, `licence_voix`.
Vérification durcie le 13/12/2026 : un passage remplacé par autre chose (ressemblance écrite et phonétique sous 0,5
pour 2 mots ou plus, sous 0,4 pour un mot de 4 lettres ou plus) fait refaire la prise ; avant, un passage inventé
de même longueur passait (« elle est très lente » prononcé « pas d'emprendre connaissance »). Rejouée sur les 310
blocs archivés, la règle ne refuse que les deux vraies erreurs d'ASSIETTE 01 (les homophones comme « peaux » /
« pots » passent grâce à la clé phonétique).
Dans `episode.json` → `voix` : `traitement` (`"radio"` par défaut : chaîne d'origine ; `"naturel"` : sans
exciteur ni compresseur, mesuré plus net), `pauses` (multiplie les pauses gardées au montage), `pause_max_s`
(plafond des pauses à l'intérieur d'un bloc, mesuré sur l'onde : l'horodatage de Whisper déborde sur les silences
et laissait passer des pauses de 0,5 s ; une respiration au milieu d'un blanc ne le coupe pas en deux),
`respirations`.

Mesures du 13/12/2026 (Praat, voix générée comparée à l'enregistrement réel de la même lectrice et à 14 voix
humaines) : le « haché » venait des pauses longues à chaque ponctuation (5 pauses de 0,3 à 0,6 s en 12,7 s, contre
aucune au-delà de 0,11 s chez la vraie lectrice) ; le « bruit » du timbre de la lectrice (rapport harmoniques/bruit
12,2 dB dans son vrai enregistrement, 19,9 dB pour Estelle), aggravé par l'exciteur d'`eclaircir` (−2,9 dB). Pas
d'anomalie de rythme, de micro-coupures ni de battement à 12,5 Hz (trames du codec Mimi) par rapport aux voix humaines.
Crédit obligatoire pour une voix CML-TTS (CC BY 4.0) : ajouté par `publier.py legende`, ou affiché en petit sur la dernière image (`publication.credit_dans_la_video`: true, depuis le
30/12/2026 pour UN RÉCIT, DEUX TEXTES). La licence laisse choisir la forme « raisonnable » du crédit selon le support (article 3(a)(2)) ; l'étiquette IA de TikTok ne le remplace pas.

## Débit et fluidité (28/12/2026)

Demande de Nathan après la sortie du steak : « la voix est lente et pas fluide ». Mesuré, il a raison : 4,2 syllabes par seconde (pauses exclues) et 19 pauses par minute, là où
le français se lit autour de 5,2 (4,2 = lent : Pasdeloup, JEP 2004) et un journaliste de radio autour de 5,8 ; la vraie lectrice que la voix imite est à 5,2.

Deux causes, deux leviers :
1. **`voix_libre.ecart_mots`** (`padding_between` de moshi) : la chaîne forçait une trame de silence entre *tous* les mots (valeur 1, toujours le défaut pour les autres séries).
   À 0, le modèle enchaîne. **`voix_libre.bonus_pause`** (`padding_bonus`) : penchant à marquer des pauses. Essais sur le même texte, même voix, même graine :

   | `ecart_mots` | `bonus_pause` | syllabes/s | mots/min | pauses/min | mots mal dits |
   |---|---|---|---|---|---|
   | 1 | 0 (ancien réglage) | 3,6 | 148 | 33 | aucun |
   | 0 | 0 | 4,1 | 172 | 22 | aucun |
   | **0** | **−0,5 (retenu)** | **5,2** | **222** | **17** | aucun |
   | 0 | −1 | 6,1 | 265 | 13 | « steak » dit « stack » : trop rapide |
2. **Le texte** : des fragments de 5 à 8 mots séparés par des points donnent une voix hachée, quel que soit le réglage. Écrire des phrases de 14 à 20 mots, reliées (« et », « alors », « mais quand »).

`voix_libre.debit` = `[4.9, 6.1]` : une prise hors de cette plage est refaite, et la plus fluide des prises est gardée (`vf/diction.py` : débit, pauses, mélodie). La commande `voix` de
`series/assiette/fabriquer.py` mesure la voix montée, `valider` et `tout` refusent un épisode dont la voix est trop lente, trop rapide ou coupée par une pause de plus d'une seconde.
Sans ces clés dans `episode.json`, rien ne change : « Vrai ou faux ? » garde sa diction.

**Documentaire long (« UN RÉCIT, DEUX TEXTES »)** : une voix posée, jamais traînante, et de vrais silences *entre* les blocs, pas dans les phrases.

**Depuis le 30/12/2026, même lectrice que la cuisine** (CML-TTS 12977 ; Nathan, sur la version dite par Estelle : « c'est pas la bonne »). Réglages de `ep01` : `ecart_mots` 0, `bonus_pause` −0,5,
`cfg` 3.0, `debit` `[4.5, 6.1]`, `cible_debit` 5.2, `debit_plafond` 5.3, `prises` 2, `tentatives` 3, `note_suffisante` 0.35 ; montage `traitement` `"naturel"`, `eclaircir` false, `pauses` 1.3, `pause_max_s` 0.45.
Essai sur trois blocs : avec `bonus_pause` 0 la voix monte à 6,1 syllabes/s au lieu de ralentir ; −0,5 donne 5,0 à 5,7 et aucune pause de plus de 0,3 s. Résultat : 5,2 syllabes/s, 151 mots/min silences compris,
37 % de silence, 38 paragraphes sur 38 relus par Whisper large-v3 sans mot faux. Le crédit CML-TTS s'affiche sur la dernière image.
**Souffler entre deux phrases d'un même paragraphe** : `voix.respirations` accepte `"bloc:mot": secondes` (ou `"bloc:mot#2"`) = silence minimal **avant** ce mot. La voix doit déjà y marquer un blanc (40 ms),
sinon la commande `voix` refuse ; la mesure de diction ignore ces silences. À mettre après un point, quand l'image a besoin de temps : `"jour1:dieu": 1.3` laisse la lumière s'installer après « Et la lumière fut »,
`"jour5:et": 1.4` laisse passer le grand poisson. 0,45 à 1,4 s ; 25 respirations de ce genre dans `ep01`, 15 s en tout.
**« sourate » avec cette lectrice** : Whisper medium écrit « Sourad », large-v3 « sourate » ; au voisement (Praat) la consonne est bien sourde, donc un t. D'où `voix_libre.equivalents` = `{"sourate": ["sourad"]}`
(graphies acceptées pour un mot de `mots_exacts` après contrôle à la mesure ou à la deuxième oreille, jamais pour faire passer un mot faux) et `prononciation_blocs` `souratte` pour les nouvelles prises.

Réglages d'Estelle (29/12/2026), gardés pour mémoire :
`ecart_mots` 0, `bonus_pause` 0, `cfg` 2.0 (à 3.0 la même voix passe de 4,2 à 5,1 syllabes/s sur « La terre est informe et vide », de 4,9 à 5,4 sur le jour 2), `debit` `[4.1, 5.6]`, `prises` 2,
`tentatives` 3, et **`cible_debit` 4.9** : le débit autour duquel la meilleure prise est choisie (5,4 sans cette clé). `note_suffisante` −1,05 évite une deuxième prise quand la première est déjà bonne.
**`voix.pauses` 2.0** : garde les pauses naturelles de la prise (à 1,0 le montage coupe à 0,34 s après un point) ; mesuré : 156 → 150 mots/min, 86 → 11 silences coupés, plus longue pause 0,65 s.
**`debit_plafond` 5.15** : un paragraphe dit plus vite est ralenti jusque-là (12 % au plus, même hauteur, mots horodatés compris) ; toute la narration garde la même allure.
Un siècle écrit en chiffres romains par la transcription (« IVe » pour « quatrième ») ne fait plus refuser une bonne prise (`sans_romains`).
La commande `voix` de `series/textes/fabriquer.py` mesure **bloc par bloc** (`diction.mesurer_blocs`) : une respiration voulue (`voix.respirations`) ne compte ni comme une pause ni comme une lenteur.

Autre moteur essayé le même jour, non retenu : VoxCPM2 (Apache 2.0, 48 kHz) : débit comparable (5,0 à 5,2), 29 pauses/min en clonage simple, 12 à 14 fois le temps réel sur 2 cœurs, PyTorch 2.8 exigé.

**Mots écorchés** : `voix_libre.prononciation` = `{"alliinase": "alinase", "projettent": "projette"}` : orthographe envoyée à la voix seulement, l'écran et les sous-titres gardent le mot juste.
Pour un seul paragraphe : `voix_libre.prononciation_blocs` = `{"coran7": {"sourate": "souratte"}}` (dit « sourade » sinon, constaté le 29/12/2026) ; la vérification compare toujours aux vrais mots.
Constaté sur l'oignon : « l'alliinase » dit « la linanase », « projettent » lu « projetant » (terminaison -ent). La transcription de contrôle (Whisper medium) laisse passer ce genre d'écart parce que
le mot ressemble : avant le rendu, **relire la voix montée avec une deuxième oreille** :
```bash
/opt/voix-kyutai/bin/python moteur/vf/seconde_oreille.py series/assiette/epNN          # Whisper large-v3, ≈ 2 min 30 ; [bloc1 bloc2] pour quelques blocs
```
Un mot transcrit autrement mais qui se prononce pareil (« qu'ils piquent » / « qu'il pique », « composés soufrés » / « décomposé sous frais ») est bon ; une syllabe en trop, en moins ou un autre
mot : ajouter la prononciation, puis `generer DOSSIER --declarer --refaire bloc` (2 à 3 min par bloc).

## Voix créée sur mesure : Qwen3-TTS (31/12/2026)

Nathan, sur UN RÉCIT, DEUX TEXTES dit par la lectrice CML-TTS (celle de la cuisine) : « la voix est trop professionnelle pour ce genre de vidéo ». Une voix de livre audio raconte bien une recette, pas une aventure
à la deuxième personne. D'où un troisième moteur, qui **crée** une voix à partir d'une description, puis la garde d'un épisode à l'autre.

- **Moteur** : Qwen3-TTS 1.7B, licence Apache 2.0, aucune voix réelle copiée : **aucun crédit à afficher** (l'étiquette IA de TikTok reste obligatoire). ≈ 5 fois le temps réel sur 2 cœurs, 5,9 Gio de mémoire.
- **Installer** : `python3 moteur/voix_libre.py installer qwen3-tts` (environnement à part, `/opt/voix-qwen3`, puis 2 × 4,3 Go depuis Hugging Face). Mêmes domaines réseau que Kyutai.
- **Créer une voix** : `python3 moteur/voix_libre.py creer-voix NOM "description en anglais"` écrit `voix_creees/NOM.wav` et sa fiche (texte, description, graine). Ce qui a marché : décrire une personne et une situation
  (« like a friend sharing an incredible true story across the table »), et dire ce qu'on ne veut pas (« not an announcer, not a commercial voice-over »).
- **S'en servir** : `voix_libre` = `{"moteur": "qwen3-tts", "voix_creee": "conteur", "allure": 1.10, "temperature_qwen": 0.9, "prises": 1, "tentatives": 4, "debit": [3.4, 6.0], "cible_debit": 4.6, "debit_plafond": 5.2,
  "debit_plancher": 4.3, "mots_exacts": […]}`, puis `generer` comme d'habitude (≈ 45 min pour 5 min de récit).
- **Voix prêtes** : 1 `amie`, 2 `conteuse`, 3 `guide`, 4 `conteur`. **Choix de Nathan, 31/12/2026 : la n° 4**, « j'aime le vieux conteur mais juste un peu plus rapide et c'est parfait ». C'est la voix de UN RÉCIT, DEUX TEXTES.
- **« Un peu plus rapide » = `allure`** : l'extrait modèle est joué 1,10 fois plus vite (hauteur inchangée) et la voix prend d'elle-même ce rythme. Le conteur passe de 4,0 à 4,7 syllabes/s (+17 %) sans aucun étirement : timbre intact.
  Garder `tempo` ≈ 1.0 au montage. `debit_plafond` et `debit_plancher` ramènent les phrases extrêmes (12 % au plus) : même allure d'un bout à l'autre.
- **Une voix grave se perd sur un téléphone** : la moitié de l'énergie du conteur est sous 150 Hz ; au même niveau, un petit haut-parleur la rend 2,5 dB plus faible que `amie`. D'où `voix.egalisation` =
  `[["lowshelf", 150, 0.7, -4.5], ["peak", 1800, 0.6, 2.3]]` (chaleur gardée au casque), et des bruitages et une musique un peu plus bas (`MIXAGE = dict(sons=-12.8, effacement=-10.0, effacement_sons=.85)`).
- **Montage** : `traitement` `"naturel"`, `tempo` 1.01 (`amie` : 1.04), `pauses` 1.0, `pause_max_s` 0.40. Ces voix marquent de longs blancs aux virgules (0,25 à 0,5 s) : resserrés, on parle ; laissés, on lit. Les vrais silences
  se placent à la main (`respirations`). Résultat sur `ep01` avec le conteur : 4,7 syllabes/s, 154 mots/min, 28 % de silence, 297 s.
- **Elle bute parfois sur un mot** : « à traverser » dit « à se rap-traverser », « obéissants » incertain. Whisper medium l'avait écrit et la règle avait laissé passer : ajouter les mots sensibles à `mots_exacts`, et
  **relire toute la prise avec Whisper large-v3** avant le rendu (`vf/seconde_oreille.py`), puis `--refaire bloc`. Le conteur disait « nous venons, obéiss**ons** » : 13 prises à 3 orthographes, triées par large-v3 et medium, la fin écoutée seule. Une prise choisie ainsi se range avec la vérification habituelle
  (faux modèle qui rend le fichier : `Qwen3TTSModel.from_pretrained` remplacé avant d'appeler `generer(ep, refaire={bloc})`).
- **Un bloc peut sortir trop haut** : « Et le septième jour, écoute. » à 316 Hz pour une voix à 213. `generer` refuse maintenant une prise à plus de 4,5 demi-tons de l'extrait modèle, et `seconde_oreille.py` signale tout bloc à plus de 5 demi-tons du reste.
- **Redire une phrase après le rendu, sans refaire les images** : ranger la nouvelle prise dans `voix/` et déclarer `voix.retouches` = `{"ecoute": "voix/ecoute.wav"}`. Elle prend la place du bloc, chronologie inchangée ; elle doit
  tenir dans le bloc et le silence qui le suit. Décaler à la main, dans `BANDE_SON`, le son qui répondait à la fin de cette phrase.
- **Écrire pour elle** : du français parlé, à une seule personne (« Regarde », « Attends », « Tu viens ? »), des questions, des phrases qu'on dirait à table. C'est la moitié du naturel.

