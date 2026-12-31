# UN RÉCIT, DEUX TEXTES — la Bible et le Coran face à face, livre par livre

Série TikTok narrée demandée par Nathan le 22/12/2026 : « que chaque livre de la Bible soit comparé au Coran, juste en
disant les choses factuelles […] une sorte de leçon de connaissance ». Routine : `ROUTINE_TEXTES.md`. Un épisode = un
récit ou un thème : ce que dit la Bible, ce que dit le Coran, ce qui se ressemble, ce qui diffère.

**Format depuis le 29/12/2026 : un mini-documentaire de 4 à 5 minutes, raconté comme un voyage.** Nathan, sur la version de 90 s : « beaucoup trop
rapide et pas assez dans le détail, je veux […] une vidéo documentaire, comme un voyage à travers les livres, une expérience vivante et d'aventure ».
Modèle : `ep01/` (narration, `episode.json`, `film.py`). Fil rouge : une lanterne ; un lieu réel et un objet daté pour chaque texte ; le récit
biblique étape par étape ; le Coran, **une sourate = une porte** ; deux énigmes, une par texte ; de vrais silences.

## Trois faits à ne jamais trahir

1. **Le Coran n'a pas de livres équivalents aux livres bibliques** (pas de « Genèse des musulmans ») : ses récits sont
   répartis dans plusieurs sourates. On compare des **passages**, en suivant l'ordre des livres de la Bible.
2. **Beaucoup de livres bibliques n'ont aucun parallèle net** (Ruth, les lettres de Paul…). On le dit, c'est une
   information ; on n'en fabrique jamais un. Regrouper ces livres dans un même épisode.
3. **Une ressemblance ne prouve ni un emprunt ni une origine commune.** Ne rien affirmer sur ce point sans spécialiste
   cité, et présenter les avis comme des avis.

## Neutralité

- On rapporte ce que disent les textes : « la Genèse raconte », « selon le Coran ». Jamais « en réalité », « corrige »,
  « déforme », « contredit la vérité », jamais de gagnant, jamais de jugement sur une foi ou des croyants.
- Même place, même ton, même nombre de références pour les deux textes. Les tableaux disent « accord » ou
  « différence », jamais vrai ou faux.
- Séparer trois niveaux : **le texte** (le verset), **la tradition** (Talmud, Pères, tafsir, hadith), **les historiens**.
  Un détail connu par la tradition seule (le fils du sacrifice nommé Ismaël, le nom d'Ève) n'est pas « dans le Coran ».
- « Absent » se dit du passage cité, sauf si l'absence dans tout le livre est vérifiée par une source.
- La Bible n'est pas la même pour tous : 39 livres dans l'Ancien Testament protestant, 46 dans le catholique. Le dire
  pour Tobie, Judith, Maccabées, Sagesse, Siracide et Baruch.
- Sujets inflammables (violence, statut des femmes, conflits actuels, politique) : hors de la série. Crucifixion et
  nature de Jésus : oui, en citant chaque texte, sans commentaire.

## Traductions

Bible : Louis Segond 1910. Coran : Muhammad Hamidullah (quran.com/fr). Les nommer sur la dernière image. Reformuler ;
une citation exacte fait au plus 12 mots et porte sa référence. Un mot hébreu, grec ou arabe commenté exige deux sources.

## Images : un documentaire animé (`moteur/film/FILM.md`)

Décisions de Nathan : 26/12/2026, « beaucoup plus visuel, de l'animation, du motion design, ressentir un documentaire » ; 29/12/2026, « un voyage à travers
les livres » ; 31/12/2026, « j'aimerais même encore plus de détail dans la vidéo, plus d'animation ». Chaque épisode a son `film.py` : 36 à 46 plans plein écran en papier découpé et lumière, 5 à 11 s chacun, calés sur la voix. Modèle : `ep01/film.py`.
**Presque aucun texte à l'écran.** Nathan, le 30/12/2026 : « enlève le texte inutile et fixe […] on a pas besoin voir le plan ou de voir les paroles de la fille ». Donc ni bandeau
de série, ni plan ou carte du voyage, ni sous-titres, ni grands titres, ni phrase que la voix dit déjà (`TEXTE_FIXE = False` dans `film.py`). Restent : le titre d'ouverture (miniature), une
référence, un lieu ou un auteur en petit en bas à gauche (`reference(…)`, 3 à 5 s, un seul à la fois), les chiffres d'une énigme sous leurs objets, un mot hébreu ou arabe quand c'est
lui le sujet, l'annonce de l'épisode suivant avec les traductions. **Des scènes pleines de vie** : dans chaque plan, un premier plan qui bouge, de l'air, deux ou trois gestes calés sur les mots, une lumière
qui vit (`moteur/film/vie.py`, mode d'emploi et interdits dans `FILM.md`). **Ce que la voix dit, on le montre** : trois points communs = trois fils de lumière entre les
deux livres ; « 6, et non 8 » = deux lampes qui baissent ; « le soleil la porte » = un disque éteint qui se pose sur la lumière.

**Jamais Dieu, un prophète, un ange, ni aucune silhouette humaine**, même de dos : lieux, objets, animaux, traces, lumière. Ne pas dessiner le Trône.
Bible = or, parchemin, enluminure végétale ; Coran = bleu nuit, turquoise, étoiles à huit branches ; même soin et même durée. Chaque passage lu a sa référence
affichée une fois. **Une image affirme** : elle ne montre que ce que dit le passage lu.

Finir par un point de méthode ou une nuance (sens critique) quand une source solide le permet.

## Voix et étiquette

**La voix de quelqu'un qui raconte, pas d'un professionnel qui lit.** Estelle n'était « pas la bonne » (30/12/2026) ; la lectrice de la cuisine, essayée ensuite, est « trop professionnelle pour ce genre de vidéo »
(31/12/2026). **La voix de la série est le vieux conteur** (`conteur`, `allure` 1.10) : « j'aime le vieux conteur mais juste un peu plus rapide et c'est parfait » (Nathan, 31/12/2026). Réglages dans `moteur/VOIX.md`,
« Voix créée sur mesure » ; copier `voix` et `voix_libre` de `ep01/episode.json`. Aucun crédit à afficher.
**Le texte parle à une seule personne**, au présent : « Regarde ce petit morceau », « Attends. Souffle-la. », « Compte avec moi », « Tu viens ? ». Le tutoiement s'adresse au voyageur, jamais au croyant : aucun « tu crois »,
« ta foi », aucun conseil. Les faits et les verbes attribués aux textes restent ceux des traductions.
`isAigc: true` : étiquette « contenu généré par IA » voulue par Nathan (30/12/2026) et exigée par TikTok pour les sons réalistes générés par IA.

## Sons et musique

De vrais enregistrements, peu à la fois, posés dans les silences ; un vrai orchestre de chambre (`moteur/film/FILM.md`, « Son »). Décision de Nathan, 31/12/2026 : « les effets sonores ne sont pas correctement adaptés ».
**Un son affirme, comme une image** : aucun animal ni insecte avant le cinquième jour, rien qui suggère une présence, une voix ou un pas de Dieu, et les deux textes reçoivent les mêmes sons aux mêmes endroits.

## Programme : toute la Bible (à suivre dans l'ordre ; références à relire dans le texte avant d'écrire)

| N° | Livre | Sujet | Bible | Coran |
|---|---|---|---|---|
| 1 | Genèse | La création en 6 jours | Gn 1-2,3 | 7:54 ; 41:9-12 ; 50:38 |
| 2 | Genèse | Adam et l'arbre interdit | Gn 2,4-3 | 2:30-39 ; 7:11-27 ; 20:115-123 |
| 3 | Genèse | Caïn et Abel | Gn 4 | 5:27-32 |
| 4 | Genèse | Noé et le déluge | Gn 6-9 | 11:25-49 ; 71 |
| 5 | Genèse | Abraham et les visiteurs | Gn 18 | 11:69-76 ; 51:24-37 |
| 6 | Genèse | Lot et la ville détruite | Gn 19 | 11:77-83 ; 15:57-77 |
| 7 | Genèse | Le sacrifice du fils | Gn 22 | 37:99-113 |
| 8 | Genèse | Joseph vendu par ses frères | Gn 37 | 12:4-20 |
| 9 | Genèse | Joseph en Égypte, les retrouvailles | Gn 39-45 | 12:21-101 |
| 10 | Exode | Moïse sauvé des eaux | Ex 2 | 20:38-40 ; 28:7-13 |
| 11 | Exode | Le buisson et le feu | Ex 3-4 | 20:9-36 ; 28:29-35 |
| 12 | Exode | Les plaies d'Égypte | Ex 7-12 | 7:130-136 ; 17:101 |
| 13 | Exode | La mer s'ouvre, la fin de Pharaon | Ex 14 | 10:90-92 ; 26:52-68 |
| 14 | Exode | Le veau d'or | Ex 32 | 20:83-98 |
| 15 | Exode | Les dix commandements | Ex 20 | 17:22-39 (parallèle proposé, pas une liste identique) |
| 16 | Lévitique | Les aliments interdits | Lv 11 | 2:173 ; 5:3 ; 6:145-146 |
| 17 | Nombres | Les explorateurs et les 40 ans | Nb 13-14 | 5:20-26 |
| 18 | Deutéronome | Un seul Dieu : deux professions | Dt 6,4 | 112 |
| 19 | Josué | L'entrée dans la terre promise | Jos 1-6 (et Nb 14,6-9) | 5:20-23 (deux hommes non nommés dans le verset) |
| 20 | Ruth | Un livre sans parallèle net : pourquoi ? | Rt 1-4 | rechercher d'abord |
| 21 | Juges | L'épreuve de l'eau : Gédéon et Talout | Jg 7,4-7 | 2:249 |
| 22 | 1 Samuel | Saül et Talout, David et Goliath | 1 S 9-10 ; 17 | 2:246-251 |
| 23 | 2 Samuel | David et la parabole des brebis | 2 S 11-12 | 38:21-26 |
| 24 | 1 Rois | Salomon et la reine de Saba | 1 R 10 | 27:15-44 |
| 25 | 1 Rois | Élie face au culte de Baal | 1 R 18 | 37:123-132 |
| 26 | 2 Rois | Élisée | 2 R 2-5 | 6:86 ; 38:48 |
| 27 | 1 et 2 Chroniques, Esdras, Néhémie | Esdras et le nom « Ouzayr » | Esd 7 ; Ne 8 | 9:30 (identification discutée) |
| 28 | Esther | Haman : deux récits, un nom | Est 3 | 28:6, 38 ; 40:36 |
| 29 | Job | Job et l'épreuve | Jb 1-2 ; 42 | 21:83-84 ; 38:41-44 |
| 30 | Psaumes | « Les justes hériteront de la terre » | Ps 37,29 | 21:105 |
| 31 | Proverbes, Ecclésiaste | Sagesse de Salomon, sagesse de Luqman | Pr 1-3 | 31:12-19 |
| 32 | Cantique des cantiques | Un poème d'amour sans parallèle net | Ct | rechercher d'abord |
| 33 | Lamentations | Jérusalem détruite | Lm 1-2 ; 2 R 25 | 17:4-7 (événements non nommés dans le texte) |
| 34 | Isaïe | « Dieu ne se fatigue pas » : les deux textes d'accord | Es 40,28 | 50:38 ; 46:33 |
| 35 | Jérémie | Des prophètes que le Coran ne nomme pas | Jr 1 | 40:78 |
| 36 | Ézéchiel | Gog et Magog | Ez 38-39 | 18:94-99 ; 21:96 |
| 37 | Daniel | Daniel, absent du Coran, présent dans la tradition | Dn 6 | à vérifier |
| 38 | Jonas | Jonas et le grand poisson | Jon 1-4 | 37:139-148 ; 21:87-88 |
| 39 | Osée, Joël, Amos, Abdias, Michée, Nahum, Habacuc, Sophonie, Aggée, Zacharie, Malachie | Les petits prophètes : justice et pauvres | Am 5 ; Mi 6,8 | rechercher d'abord (thème, pas récit) |
| 40 | Livres deutérocanoniques | Pourquoi deux Bibles ? | Tb, Jdt, 1-2 M, Sg, Si, Ba | sans parallèle net |
| 41 | Luc | Zacharie et la naissance de Jean | Lc 1 | 19:2-15 ; 3:38-41 |
| 42 | Luc | L'annonce à Marie | Lc 1,26-38 | 19:16-21 ; 3:42-47 |
| 43 | Matthieu, Luc | La naissance de Jésus | Mt 1-2 ; Lc 2 | 19:22-33 |
| 44 | Matthieu | Le chameau et l'aiguille : même image, autre cible | Mt 19,24 (un riche) | 7:40 (ceux qui rejettent les signes par orgueil) |
| 45 | Marc | Les miracles de Jésus | Mc 1-8 | 3:49 ; 5:110 |
| 46 | Marc | La semence qui pousse | Mc 4,26-29 | 48:29 (le Coran y cite l'Évangile) |
| 47 | Jean | « La Parole » : un mot, deux sens | Jn 1,1-14 | 3:45 ; 4:171 |
| 48 | Matthieu, Jean | La crucifixion | Mt 27 ; Jn 19 | 4:157-158 |
| 49 | Actes | La table et la Pentecôte | Ac 2 ; 10 | 5:112-115 (parallèle discuté) |
| 50 | Lettres de Paul | La foi d'Abraham | Rm 4 ; Ga 3 | 3:65-68 |
| 51 | Hébreux, Jacques | La foi et les actes | Jc 2,14-17 ; He 11 | 2:177 |
| 52 | 1 et 2 Pierre, lettres de Jean, Jude | Un jour comme mille ans | 2 P 3,8 | 22:47 |
| 53 | Apocalypse | La fin des temps | Ap 20-21 | 81 ; 99 |

La routine peut découper un sujet trop dense ou écarter un parallèle que les sources ne confirment pas ; elle note le
changement ici. **Objectif de Nathan (22/12/2026) : aller jusqu'à la fin de la Bible, en trouvant les parallèles avec le Coran.** Ne saute aucune ligne.
« Rechercher d'abord » : cherche un récit, un personnage, une image ou une loi commune, avec au moins 2 sources de référence ;
n'annonce « pas de parallèle net » qu'après cette recherche. Si un livre offre plusieurs parallèles solides, ajoute des lignes.
Après l'Apocalypse : signaler à Nathan que le programme est terminé, ne rien inventer.
