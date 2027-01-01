# Film : le documentaire animé (moteur/film)

Demande de Nathan (26/12/2026) : « beaucoup plus visuel, de l'animation, du motion design, ressentir un documentaire », avant tout pour
la série sur les livres religieux. Avant : des pictogrammes posés sur du noir (69 % de l'écran vide, 1,5 % en mouvement). Depuis : un film
plein écran, en papier découpé éclairé de l'intérieur, dont chaque plan raconte la phrase qu'on entend.

**Le niveau exigé à chaque fois** (Nathan, 01/01/2027) : « j'veux le même niveau de professionnalisme et de détail sur les autres vidéos […] je veux qu'à chaque fois tu te donnes autant à fond ».
Trois modèles, un par série, **à lire en entier avant d'écrire** : ils sont le plancher, pas le plafond.

| Série | Modèle | Ses outils | Sa section ici |
|---|---|---|---|
| UN RÉCIT, DEUX TEXTES | `series/textes/ep01/film.py` (43 plans, 5 min) | `voyage.py`, `plans.py`, `vie.py` | « Documentaire long » |
| LA SCIENCE DANS L'ASSIETTE | `series/assiette/ep02/film.py` (28 plans, 73 s) | `marmiton.py`, `troupe.py`, `cuisine.py`, `plans_cuisine.py`, `vie.py` | « Cuisine », puis « La cuisine vivante » |
| Vrai ou faux ? | `episodes/024-chaudfroid/film.py` (20 plans, 86 s) | `quiz.py`, `menagerie.py`, `vie.py`, `faune.py`, `nature.py` | « Quiz » |

Méthode commune, celle qui a donné ces trois films : découper d'abord, sur papier ; écrire **par paquets de 5 ou 6 plans**, regarder 3 images par plan, corriger, passer au paquet suivant ; regarder les **transitions**
(une image avant, une pendant, une après) ; puis les sons, un geste après l'autre ; puis l'aperçu, et **au moins un tour complet de corrections** avant le rendu.

## Dépendances (à chaque nouvelle machine)

`pip install cairocffi --break-system-packages`. gcc, OpenCV, Pillow et ffmpeg sont présents. Le noyau C se compile au premier appel.

## Ce qui fait un documentaire (et pas un diaporama)

1. **Une phrase = une image qui la montre.** Lis la narration à voix haute, note pour chaque proposition ce qu'on *voit* : un lieu, un geste
   d'objet, une lumière qui change. « Le jour baisse » : l'heure change sur le mot. « Il oublie » : la flamme faiblit.
2. **14 à 24 plans** pour 80 à 90 s ; 2 à 7 s chacun, jamais plus de 9 (documentaire long de la série « textes » : voir plus bas). Deux plans qui se suivent n'ont ni le
   même cadre ni la même couleur.
3. **Tout bouge, tout le temps, pour une raison** : caméra (`travelling`), eau, feuillage, bêtes, météo, lumière. Aucun plan figé, même calme.
4. **Trois profondeurs au moins** : lointain, sujet, premier plan flou. C'est la parallaxe qui donne l'impression de film.
5. **Un moment fort par texte** (l'orage éclate, la mer s'ouvre, la porte s'ouvre) avec son bruitage et son accord de musique.
6. **La première image est la miniature** : sujet reconnaissable en 0,3 s, titre de 2 lignes, lumineuse. Différente à chaque épisode.
7. **Au moins 5 plans écrits pour cet épisode** (crochets d'un modèle ou plan entier), sinon les épisodes se ressembleront tous.

## Fidélité et respect (règles de la série, non négociables)

- **Jamais Dieu, un prophète, un ange, ni silhouette humaine, ni main, ni visage**, même de dos, même au loin. Une présence se raconte par des
  traces : empreintes, tente éclairée, outil posé, tunique vide, porte ouverte, barque amarrée. Le Trône n'est pas dessiné.
- **Une image affirme.** N'anime que ce que dit le passage lu, dans son ordre. Un détail absent du texte (une pomme, un nombre d'animaux, une
  ville précise) n'apparaît pas, ou reste manifestement décoratif. Une carte ne porte que des lieux sourcés ; un trajet discuté se dit discuté.
- **Rien avant son heure** : si le texte place le soleil au 4e jour ou les sept cieux au verset 12, ni l'un ni les autres n'apparaissent avant, même en décor
  (étoiles, nuages, bêtes, arches comptables). Un nombre que le passage ne donne pas ne se compte pas à l'écran.
- **Aucune image ne juge** : ni mot barré, ni case vide, ni croix, ni objet dégradé pour dire « ce texte n'en parle pas » ; une phrase neutre suffit. Une traduction
  discutée se montre à côté de l'autre, sans la rayer. Jamais un motif de livre sacré au sol, sous un animal ou sous des sous-titres.
- Côté Coran, un livre se feuillette de gauche à droite (`T.Livre("coran")` le fait) ; côté Bible en français, de droite à gauche.
- Deux livres ou deux médaillons des deux textes : même taille, même place, même temps, jusqu'à la fin du plan (transition comprise).
- **Même soin des deux côtés** : nombre de plans et durée comparables, aucune lumière « gentille » d'un côté et sombre de l'autre.
  Bible = or, parchemin, enluminure végétale. Coran = bleu nuit, turquoise, étoiles à huit branches.
- Texte visible sur une page : texte réel, relu à la source, Louis Segond 1910 (domaine public) ; donne au moins 900 signes, sinon la page est vide.
  Côté Coran, les pages portent des lignes abstraites : jamais de faux arabe. Un mot arabe, hébreu ou grec affiché exige deux sources.
- Chaque plan a une **docstring d'une phrase : ce que montre l'image**. Elle part dans le dossier de contre-vérification.

## Écrire film.py

```python
from film.plans import *

CHAPITRES = [("LA QUESTION", "hook"), ("LA BIBLE", "genese"), ("LE CORAN", "coran2"), ("FACE À FACE", "compare")]   # (nom, bloc de départ)
FIN_SOUS_TITRES = "outro:debut-0.1"

class Jardin(Paysage):
    """Un jardin au bord d'une rivière ; au centre, un seul arbre."""
    debut, transition, cote = "genese:jardin-0.1", ("traversee", .6, {}), "bible"
    heure, astre = "jardin", ("soleil", 820, 700)
    relief = (dict(z=9, y=1000, genre="montagne", amp=60),
              dict(z=4.4, y=1090, plantes=[("palmier", 120, 340), ("cypres", 300, 300)], herbe=500),
              dict(z=2.2, y=1330, plantes=[("chene", 560, 700)], herbe=900))
    eau = dict(y=1120, z=4.0)
    animaux = (("girafe", 120, 860, 1330, 2.3, dict(sens=-1)),)
    titres = (("genese:arbre-0.1", None, ["Un arbre", "*interdit*"], dict(ref="Genèse 2, 16-17")),)

PLANS = [Jardin, …]                                         # dans l'ordre ; le premier commence à 0.0
MUSIQUE = [("0", "genese:debut", ["Dm", "Bb", "F", "C"], "tension", 1.0), …, ("outro:debut", "fin", ["Bb", "Dm"], "corde", 1.0)]
```

**Repères** : `bloc:mot`, `bloc:mot#2` (2e occurrence), `bloc:mot-0.3` (décalage en s), `bloc:debut`, `bloc:fin`, ou un nombre. Majuscules et
accents ignorés ; « l'orage » s'écrit `l'orage`. **Écran** : 1080 × 1920 ; textes entre x = 120 et 960, y = 240 et 1260 ; les sous-titres occupent
x 120 à 770, y 1080 à 1200. **Le sujet du plan va donc au-dessus de y = 1050, ou à droite, ou sous 1250** ; l'interface de TikTok couvre le bas et la droite.

**Transitions vers un plan** : `("fondu", .4)`, `("lumiere", .5, dict(cx, cy, c))` éblouissement, `("traversee", .6, dict(cx, cy, fort))` la caméra
plonge, `("etoile", .6)` ouverture en étoile (entrée côté Coran), `("encre", .5, dict(sens="centre", c))` tache d'encre à bord froid, `("page", .8)`, `("glisse", .45, dict(sens=1))`.
**Rien ne brûle, ne se déchire ni ne tombe quand un livre, une page, une reliure, un mot ancien ou un médaillon est à l'écran** : là, `fondu`, `page` ou `lumiere`.

### Modèles (`plans.py`)

| Modèle | Attributs utiles |
|---|---|
| `Paysage` | `heure` (nom, ou `[("couchant", 0), ("nuit", "bloc:mot")]` : change sur le mot), `astre`, `relief`, `eau`, `objets`, `animaux`, `oiseaux`, `meteo`, `eclairs`, `premier`, `travelling`, `nuages`, `cote`, `titres`, `bruits` ; crochets `decor()`, `derriere`, `milieu`, `devant(img, cam, t)` |
| `FaceAFace` | `gauche`, `droite` (deux classes `Paysage`), `communs` (repères : une étoile s'allume des deux côtés), `titres` |
| `LivreOuvert` | `livre` bible ou coran, `lettre`, `texte` ((verset, texte), …), `titres` |
| `PorteEtoilee` | `sourate`, `quand_medaillon`, `quand_ouvre`, `titres` |
| `Medaillons` | `sourates` (8 au plus), `allumage` (repères), `titres` |
| `Arcades` | `scenes` (3 à 7 classes `Paysage`), `parcours` (repère du travelling), `numeros`, `titres` |
| `Passages` | `passages` ((numéro, ClassePlan déjà vue, repère d'allumage, repère de départ de la scène), …) 2 à 4, `ensemble`, `titres` : les scènes lues reprennent dans des arches ; le titre dit ce qu'elles ne mentionnent pas, jamais un emplacement vide |
| `MotAncien` | `mot`, `ecriture` hebreu, arabe ou grec, `quand`, `duree`, `sens` ((étiquette, texte, repère, principal), …) : jamais barré |
| `Carte` | `centre`, `echelle`, `arrivee`, `lieux` ((nom, lon, lat, repère, "g" ou "d")), `trajet`, `trajet_quand`, `cote` |
| `Prochain` | comme `Paysage`, avec `suivant` (2 lignes) |

- **Heures** : aube, jour, jardin, desert, couchant, crepuscule, nuit, orage, feu, turquoise. **Relief** : `genre` colline, montagne ou dune ; `z` de 12 (loin) à 1,6 (près).
- **Plantes** `(espèce, x, hauteur)` : palmier, chene, olivier, acacia, cypres, pin, mort, buisson, fougere, rocher.
- **Animaux** `(espèce, hauteur, x, y du sol, z, dict(sens, marche, phase))` : elephant, cerf, lion, girafe, belier, chameau.
- **Objets** (`objets.py`) `(nom, arguments, x, y, z, options)` : arche, tente, puits, panier, tablettes, ville (`remparts`), temple, pyramide, barque, autel, echelle,
  gerbe, champ, tunique, lampe, couronne, serpent. Options : `quand` (repère), `entree` pousse, monte ou fondu, `flotte`, `lueur`, `feu=(dx, dy, largeur, hauteur, repère)`, `va=(dx, dy)`, `ech`, `teinte`.
- **Météo** : pluie, neige, sable, cendres, braises, petales, feuilles, lucioles ; `("pluie", .9, "bloc:mot")` la fait commencer sur un mot. `objets.Vagues`, `objets.feu`, `objets.eclair` pour les crochets.

### Un plan sur mesure

Hérite de `Plan` : `preparer()` fabrique les calques une fois (découpes, textures), `image(t)` renvoie l'image float (H, W, 3), `textes(img, t)` écrit
par-dessus, `sons()` liste `(instant, bruitage, paramètres)`. Outils : `Dessin` (formes), `decoupe` (papier), `Calque` et `Camera` (profondeur), `halo`,
`rayons_dieu`, `brume`, `eclat`, `N.eau`, `T.Livre`, `T.Portes`, `K.Globe`. Un objet manquant se dessine dans `objets.py` (masque + `_piler`) et resservira.

Titres (`self.carton(repère, fin, lignes, …)`) : `ref` toujours remplie quand un passage est montré ; `retard=0.6` fait arriver l'étiquette et la référence
avant les mots (référence lisible au moins 1,2 s) ; `bande=True` sur un ciel clair ; `voile` de 0,4 à 0,6. Les sujets importants passent **entre y = 700 et 1060** ou sous 1230,
jamais derrière le titre. `Y.sens_du_mot` écrit plusieurs traductions d'un mot côte à côte.
**Sur un fond clair (ciel, lumière, parchemin), écrire à l'encre, pas en blanc sur un voile** : le voile y fait une tache sombre. Titre : `voile=0, accent="8A4A1A", encre=("3A1E10", "A8421A")` ;
bandeau et sous-titres : `encre = (texte, accent)` sur le plan, et `part_encre(t)` renvoie la part d'encre `(bandeau, sous-titres)` de 0 à 1 quand le fond change pendant le plan.
**Film sans texte fixe** : `TEXTE_FIXE = False` dans `film.py` retire le bandeau de série, le carnet de voyage et les sous-titres (UN RÉCIT, DEUX TEXTES depuis le 30/12/2026, demande de
Nathan). Alors plus de `self.carton`, sauf à l'ouverture et à la fin ; une référence ou un lieu passe par `reference(img, t, instant, "Genèse 1, 3-5")` (`ep01/film.py`, sur `Y.legende` : petite,
en bas à gauche, 3 à 5 s ; `encre=(texte, filet)` sur un fond clair ; `y=` si un objet passe derrière ; `taille=32` pour une ligne longue : sous y = 840, rien ne dépasse x = 780, `audit` le vérifie). Le sujet se recentre dans l'image, et **l'image dit ce que disait le titre**.

Pièges connus : laisser 40 à 90 px de marge dans une texture pour son ombre (sinon bord carré visible) ; hasard toujours avec graine ; aucune dérive
proportionnelle à `t` absolu (utiliser `t - self.t0`) ; épis ou troncs isolés en silhouette sombre : ils se lisent comme des jambes ; ≤ 0,8 s de calcul par image.

### Son

**De vrais enregistrements, écrits à part, un par un.** Nathan, le 31/12/2026, sur une version à 222 bruitages de synthèse dont une soixantaine de tintements : « les effets sonores ne sont pas
correctement adaptés ». Il avait raison, et il y avait pire que le timbre : des pépiements d'oiseaux aux jours 2 et 3 et des grillons au jour 3, alors que les animaux arrivent au cinquième jour.

```python
ORCHESTRE = True                                                     # musique jouée avec les notes d'un vrai orchestre de chambre (orchestre.py), pas de cordes de synthèse
MIXAGE = dict(sons=-11.5, effacement_sons=.8)                        # les sons s'ouvrent dans les silences et s'effacent sous la voix
BANDE_SON = {                                                        # toute la bande-son au même endroit, avant MUSIQUE ; elle remplace Plan.sons()
    "Plongee": lambda p: [E.lieu(p, "clapotis", -7, b=p.tp + .25), E.bruit(p.tp - .27, "plouf", -1), E.lieu(p, "eau_profonde", -7, a=p.tp + .25)],
}
```
- `E.lieu(plan, clé, dB, …)` : l'ambiance d'un plan, en fondu avec la suivante. `E.bruit(instant, clé, dB, …)` : un son ponctuel. Options (`v`, `aigu`, `grave`, `pan`, `va`, `rev`, `debut`, `d`…) : `echantillons.py`.
  Les clés, leur origine et leur licence (domaine public, CC0) : `sons/fiches.json`. Un son manque : une ligne dans `sons/preparer.py` (numéro freesound d'un clip CC0 de FSD50K).
- **Un son montre ce que l'image montre au même instant.** Trois couches au plus. **Rien avant son heure** : aucun cri, chant ni insecte avant les animaux ; pas de grillons la nuit du quatrième jour.
- **Le bruit va dans le silence qui suit le mot**, pas dessus : repère `"bloc:mot>"` = fin du mot. « Le bétail, » puis le mouton ; « on plonge ! » puis l'éclaboussure ; « Souffle-la. » puis le souffle.
- **Peu de sons, reconnaissables.** Pas de tintement, de carillon ni de nappe pour souligner une idée. Le calme se prépare : le souffle de la bougie est seul, le septième jour n'a que l'eau et un pinson.
- **Même geste pour les deux textes** : mêmes sons pour les deux manuscrits, même signal au début des deux énigmes, même ponctuation, à gauche puis à droite, pour les deux paroles.
- Contrôle obligatoire avant le rendu : `python3 moteur/film/controle_son.py DOSSIER --oreille` (niveaux, mots couverts, et ce qu'un modèle d'écoute reconnaît). Il a montré qu'un « vent » sonnait
  comme un synthétiseur, des roseaux et un feuillage comme de la pluie, un bol chantant comme un bip.

`MUSIQUE` : sections `(début, fin, accords, genre, niveau[, options])`, accords de 3 à 5 s. Accords : Dm D Dsus Bb Bb7 F C Gm G Bm A7 Em Am B7. Genres : tension, elan, ample, calme, corde ; avec l'orchestre aussi
**`refrain`** (un petit air de flûte et de harpe qui revient : dans `ep01`, il ponctue la fin de chaque jour et il manque le septième, quand la voix le fait remarquer), `question` (arpège qui ne se résout pas :
le signal des énigmes) et `signal`. `dict(fin=.5)` : la musique s'arrête net. Mêmes harmonies pour les deux textes, et de vrais trous : le noir, le septième jour.
Changer `BANDE_SON`, `MIXAGE` ou `MUSIQUE` ne fait pas refaire les images : `fabriquer.py son DOSSIER` refait la bande-son de la vidéo déjà fabriquée et tous les contrôles (≈ 5 min).

Bruitages de synthèse (`son.py`, `BRUITS`), pour les autres séries : cuisine : bouillon, sous_eau, plouf, gresille, pschit, embrase, tic, couteau, coupe, grains, butee, presse, morceau, chute, vapeur, brume, larme, frigo, nerf ; pour tous : ouverture,
nuit, vent, mer_nuit, lac (contient des oiseaux), savane, jardin (grillons), pluie, tonnerre, feu, fumee, terre, effondrement, vide, montee, lumiere, accord, accord_doux, impact_doux, souffle, souffle_doux, pages, parchemin, calame, goutte, fil, trace,
perle, pierre, medaillon, lampes, etoile, etoiles, carillon, cloche, porte, arcs, elevation, passage, fracture, roue, mecanique, pousse, pas_lourds, pas_sable, marteau, trompe, serpent. Sans `BANDE_SON`, `sons()` de chaque plan s'applique.

## Contrôles (bloquants)

`valider` : repères, bruitages, musique, durée, plans trop longs, docstrings. `apercu` puis `tout` refusent : plus de 25 % d'écran quasi noir en moyenne, moins de 18 %
de l'écran en mouvement, plus de 6 s par plan en moyenne, plus de 1,6 s presque immobile, un texte hors zone ou superposé, une voix couverte. Un seuil atteint de
justesse n'est pas un but : l'épisode 1 fait 10 % de noir et 31 % de mouvement. Regarde toujours `sortie/planche.jpg` puis 6 à 8 images en grand (`images`), avec ces questions :
comprend-on la phrase **sans le son** ? le sujet est-il lisible en une demi-seconde ? un bord carré, un objet coupé, une forme qui évoque une personne ? deux plans se ressemblent-ils ?

## Documentaire long : « un voyage dans les livres » (série « textes », depuis le 29/12/2026)

Nathan, sur la version de 90 s : « beaucoup trop rapide et pas assez dans le détail, je veux […] une vidéo documentaire, comme un voyage à travers les livres, une expérience
vivante et d'aventure ». Mesuré : la voix n'était pas rapide (4,7 syllabes/s), c'est la **densité** qui l'était (22 plans de 4 s, 13 % de silence, titre + compteur + référence + sous-titre
en même temps, 3 jours sur 7 sautés). Donc :

- **4 à 5 min, 36 à 46 plans de 5 à 11 s** (12,5 s au plus, 9 s en moyenne au plus), ≈ 25 à 30 % de silence. Seuils propres à la série dans `config.json` → `textes`
  (`duree_min_s`, `duree_max_s`, `plan_long_s`, `plan_moyen_max_s`, `immobile_max_s`, `mots_par_minute`), appliqués par `valider` et `tout`.
- **Le spectateur est le voyageur** : la caméra entre (grotte, encre d'un parchemin, porte qui s'ouvre), plonge, lève les yeux, se retourne. On ne montre jamais qui tient la lanterne.
- **Chaque silence a son événement** : la lumière jaillit après la parole, les montagnes se posent, la fumée s'enroule. Rien d'important ne se passe seulement pendant la voix.
- **Peu de texte** : titre d'étape 4 s (`Jour.annonce` dans `ep01/film.py`), puis image libre ; `Y.legende(img, t, t0, t1, "Fragment 4Q7 (évocation)", "Copié entre …")` pour un lieu, un objet
  daté ou un auteur (y 960 à 1040). Un objet réel redessiné s'annonce « (évocation) ».
- Réglages en tête du `film.py` : `LANTERNE = (repère où elle s'éteint, repère où elle se rallume)` remplace l'en-tête par le **carnet de voyage** (chemin en pointillé, une escale par chapitre) ;
  `QUEUE = 2.0` secondes d'image après le dernier mot ; `GRAIN = .62` (moins de grain : plus de débit pour les détails) ; `FIN_CHAPITRES` après l'outro. `MUSIQUE` peut laisser des trous : le noir, le septième jour.
- Encodage : plans intermédiaires presque sans perte, puis **un** encodage final en deux passes au débit calculé pour rester sous 95 Mio (limite de GitHub).

Accessoires de `voyage.py` : `Lanterne` (allumée, soufflée, rallumée), `fumee_filet`, `eclairer` (lumière qui sculpte une image sombre), `relief_monde` + `Relief3D` (petit monde qui se dresse sur un `T.Livre`),
`anneau_roche` (parois de grotte en strates ; en les empilant à des `z` croissants, on y entre), `jarre`, `rouleau`, `fragment` (parchemin et vrai texte hébreu, relu), `mur_etude`, `tableau(jour)` (scène dans une arche d'or),
`MerPlafond`, `Gouttes`, `corail`, `GrandPoisson`, `Banc`, `Lezard`, `OiseauHaut` (oiseaux vus d'en bas, à préférer à `F.Vol`), `strates` et `Tourbillon` (matière informe en feuilles de papier),
`feuille_parchemin` (grande feuille claire), `mur_etude(…, brise=True)` (fenêtre en arc brisé à treillis étoilé : pendant de la fenêtre en plein cintre), `recadrer(img, z, cx, cy)` (approche ou recul de caméra),
et **`PorteMonde`** : une porte étoilée porte le numéro d'une sourate, s'éclaire quand la voix le dit, s'ouvre, et la caméra entre dans `monde(t)`. Dans `ep01/film.py`, à reprendre : `RoueDesJours` (refrain
« un soir, un matin »), `MondeFumee` (terre, montagnes qu'on pose, ciel de fumée), `SeptCieux`, `Lampes` (un compte de jours qu'on voit), `feuillet` (page ancienne, traits abstraits), `CheminCoran` (une scène qui gagne un détail par passage),
**`CarteVoyage`** (la carte de l'épisode à l'encre : chaque étape a son dessin et son nom, une petite lanterne trace le chemin pendant que la voix pose la question ; à refaire à chaque épisode avec ses propres étapes, puis
on entre dans la première), `LampeBasile` et `EtudeDamas` (la table de travail d'un commentateur : même place, même lumière des deux côtés, aucun personnage).

### Des scènes pleines de vie (`vie.py`, depuis le 31/12/2026)

Nathan, sur la version à la voix « amie » : « j'aimerais même encore plus de détail dans la vidéo, plus d'animation ». Donc, dans **chaque** plan :

1. **Un premier plan qui bouge** : `Touffes` (herbe ou roseaux, le vent passe en vagues), `Palmes`, `Algues`, `roche`, `Parterre` de `Fleurs`, vagues de papier (`B.Vagues`), nuages flous qu'on frôle.
2. **De l'air** : `Rubans` (le vent dessiné, une boucle au bout), `Graines`, `Plumes`, pétales (`B.Meteo`), `Lambeaux` (matière informe ; `volutes_papier` pour la fumée), `envol` (grains de lumière qui montent).
3. **Deux ou trois gestes calés sur les mots** : une fleur qui s'ouvre, une cascade qui naît (`cascade`), une gerbe (`Jaillissement`), des ronds sur l'eau (`ronds_eau`), une comète qui porte son motif à chaque ciel (`trainee`),
   une onde dans un treillis (`onde_reseau`), des oiseaux qui quittent une fenêtre. Repères de `self.v(…)`, jamais des secondes écrites à la main.
4. **Une lumière qui vit** : `ombres_lanterne` (les montants balaient les murs), `lueur_mouvante` (caustiques), `ombres_nuages`, `lueurs` (beaucoup de petits halos d'un coup ; `halo` coûte 20 ms pièce).
5. **Des habitants, quand le texte le permet** : `Papillons`, `Meduses`, `Nageur` (tortue, raie), `Tortue`, `Nenuphars`, `Lampions` (lampes sur l'eau), `Tenture`, `LampeVerre`, `Filantes`, `Constellations`.

`python3` d'une planche d'essai : dessiner chaque objet une fois, regarder, puis seulement l'employer. Coût : 5 à 60 ms par image et par plan.

Règles qui passent avant la richesse (relues plan par plan le 31/12/2026) :
- **rien avant son heure** : pas de goutte ni de pluie au deuxième jour (Genèse 2, 5) ; aucun animal avant le cinquième jour, même un papillon ; dans la sourate 41, ni étincelle ni gerbe brillante avant les lampes du
  ciel le plus proche (`gerbe = False` sur la porte) : volutes et feuilles de papier à la place ;
- **rien ne tombe, ne brûle ni ne s'effrite près d'un livre ou d'un manuscrit** : ni sable, ni miettes, ni taches ; des livres montent des `Ornements` (feuillages d'or pour la Bible, étoiles pour le Coran), jamais des pages arrachées ;
- « une masse compacte » reste entière jusqu'au mot « séparés » ;
- **même nombre, même taille, même vol des deux côtés** (`Ornements` et `lampes_communes()` sont faits en miroir) ;
- `Lambeaux.poser` et `Graines.poser` reçoivent le temps **du plan**, pas du film : sinon le vent les a déjà emportés hors de l'image ;
- sur un ciel clair, une lumière ajoutée ne se voit pas : `plein=True` (`Rubans`, `Jaillissement`, `envol`) pose de la matière opaque au lieu de lumière ;
- **rien ne surgit en une image** : un astre se lève derrière la dune, une clarté monte en quelques images (`min(w * 7, 1)`). Le ciel en accéléré du `Desert` passe un jour en 1,2 s au plus vite : plus rapide, il clignote.
  Après chaque fabrication, `a_coups` (dans `fabrication.py`) écrit « À REGARDER : saut d'une image à … » : ouvrir l'image, garder si c'est voulu (flamme soufflée, lampe qu'on allume), corriger sinon ;
- ne pas nommer un attribut `self.to`, `self.tn`, `self.p` dans une `PorteMonde` : la classe mère s'en sert.

Pièges constatés : un voile de sous-titres assombrit un seul des deux livres posés côte à côte (`force_st = .40`, ou les livres sous y = 1250) ; un nuage ou une étoile de décor avant son heure ; deux plans
voisins bleu nuit ; une texture dont l'ombre est coupée (marges de 60 px au moins) ; un attribut `self.ta` écrasé par la classe mère ; un élément qui n'est dessiné qu'à partir d'un certain moment de l'approche
(regarder aussi les premières images de chaque plan, pas seulement son milieu). Temps de calcul : ≈ 0,45 s par image, soit ≈ 35 min pour 8 000 images sur 2 cœurs.

### Ce que la contre-vérification des images a corrigé (ép. 1, 29/12/2026) : à relire avant de dessiner un épisode

- **Une lumière sans soleil** ne doit pas ressembler à un lever de soleil : ni foyer à l'horizon, ni rayons, ni traînée sur l'eau, ni ciel orange. Elle emplit toute l'ouverture (`JourUn`, `D.vignette(1)`).
  Même règle pour les jours 2 et 3, avant le soleil du quatrième : `N.eau(…, reflet=.22, largeur=1500)`, aucun `halo` au centre ; et pour « les cieux et la terre » du verset 1, pas de dégradé clair à l'horizon.
- **Pas d'étoile à six branches** dans un décor : on y lit l'étoile de David. Huit branches pour la géométrie islamique ; et aucune étoile décorative là où le texte place des lampes (`SeptCieux`).
- **Deux textes côte à côte, jamais l'un au-dessus de l'autre**, et les sous-titres sur un sol commun et neutre : sinon une phrase sur la Bible s'écrit sur la moitié Coran, ou l'inverse (`moitie()` dans `ep01/film.py`).
- **La parole d'origine des deux côtés** (« יהי אור », « كُن »), à la même taille : montrer l'hébreu et jamais l'arabe est un déséquilibre. Seulement des mots exacts, relus ; jamais de faux texte.
- **Une réponse porte son auteur à l'écran** pendant toute la démonstration (« LA RÉPONSE DE BASILE », « LA RÉPONSE D'IBN KATHIR »), jamais comme un fait.
- **Une absence se montre par un effacement**, pas par un arrêt sur le contraire : l'anneau « soir, matin » du septième jour pâlit, il ne s'arrête pas sur « matin ».
- **« Là-haut »** : ne pas monter vers une lumière quand on parle du Trône ; clarté égale, sans direction.
- Montagnes : plusieurs sommets et des cols (`pic()`), sinon on lit des pyramides ; pas de pluie ni de gouttes que le texte ne dit pas ; un sable strié et brillant se lit comme une mer.
- Une information utile au raisonnement reste au moins 2 s : la rosette « 6 » accompagne toute la phrase, la première porte revient dans la seconde énigme avec son « 6 jours ».
- Même lumière pour les deux textes : `python3 series/textes/fabriquer.py clarte DOSSIER S1 S2` (écart accepté : moins de 1,5 fois).
- **Le calme n'est pas l'immobilité.** Un plan long où seule la voix avance paraît figé : le contrôle a refusé le lac du septième jour (3 % de l'écran en mouvement), les fenêtres de la Genèse (0 %) et la fin
  des deux énigmes (0 à 2 %). Remèdes, sans rien ajouter que le texte ne dise pas : des roseaux qui plient et un cerf qui relève la tête au mot « écoute », une caméra qui recule du détail jusqu'à l'ensemble, une
  lueur qui court de fenêtre en fenêtre ou de lampe en lampe (l'œil compte avec elle), un sol d'eau qui ride les reflets, des ondes égales des deux côtés, la lumière de la lanterne qui passe sur les colonnes.
  Viser au moins 5 % presque partout ; seul le noir voulu (lanterne soufflée) reste en dessous, 3 s au plus.

## Cuisine (série « LA SCIENCE DANS L'ASSIETTE », depuis le 28/12/2026)

Demande de Nathan, le jour où l'épisode du steak est sorti : « refais les animations […] du style que tu as fait sur le dernier documentaire religion,
je trouve ça pas ouf ». Même moteur, mêmes seuils, même exigence ; la matière change : cuivre, bois, feu, eau, chair, molécules de papier.

`from film.plans_cuisine import *` (reprend `film.plans`, ajoute le plan de travail et les effets) et `from film import cuisine as C` (les objets).

**Volumes** (repère : x à droite, y vers le haut, z vers le spectateur ; une poêle ou un oignon a un rayon de 1) : une caméra `Cam3D(position, cible, focale, cx, cy, roulis)`,
un tampon `zb = profondeurs()` par image, puis chaque objet `.rendre(img, cam, zb, base, …)`. `cam.proj(points)` donne la place à l'écran, pour y poser un halo, une vapeur, un titre.

| Objet | Ce qu'il sait faire |
|---|---|
| `C.Cuisine("chaud", etagere_y=800)` | mur de carreaux, étagère, ustensiles, en profondeur ; nuances chaud, froid, nuit, matin ; `.poser(img, Camera(…), t)` |
| `C.Poele()`, `C.Casserole()`, `C.fourneau(y)`, `C.Flammes(larg, haut, langues)` | métal qui rougeoie (`chaleur`), eau qui bout (`.eau`), feu de papier animé, plaque de cuisson |
| `C.Viande(("cru", "saisi"))` | steak en volume dont la couleur passe d'un état à l'autre ; états cru, bouilli, saisi ; `C.Brunissement` : front de réaction |
| `C.Oignon()`, `C.Rondelle()` | entier, ou en deux moitiés (`moities`, `ecart`, `incl`, `ouvre`) avec ses anneaux |
| `C.Frigo()` | porte qui pivote (`ouv`), clayettes, lumière froide, `contenu(zb)` |
| `C.Oeil()` | œil plein cadre : `ouvert`, `regard`, `rouge`, `eau`, `nerfs`, `larmes` |
| `C.couteau(L)`, `coin_acier(larg, haut)` | couteau de profil ; lame vue en coupe, aiguisée ou émoussée |
| `C.DansLEau(…)`, `C.Bulles`, `C.couronne`, `C.vapeur`, `C.bouffee`, `C.Eclats`, `Brouillard` | sous l'eau, éclaboussure, vapeur, gouttelettes |
| `C.Thermometre(h, vmin, vmax)` | `.poser(…)` renvoie la fonction valeur → y : une graduation affichée est une affirmation |
| `C.molecule(atomes, liens, r)`, `C.sucre`, `C.acide_amine`, `C.compose_soufre`, `C.enzyme`, `C.cellule` | schémas : l'écrire (`ref="schéma simplifié"`), et vérifier chaque composition |
| `C.miche`, `C.cornet`, `C.tasse`, `C.grain_cafe`, `C.ballon`, `C.Sablier`, `C.essuie_tout`, `C.lunettes`, `C.feuille_menthe`, `C.flocon`, `C.seigaiha` | objets à poser |

`PlanDeTravail` (base de plan) : `self.table(img, cam)` puis `y0 = self.planche(img, cam, zb)` ; `ombre_sol` sous tout objet posé ; `socle` : estrade ; `Couche` : cellules sous la lame.
`etiquette(img, t, "alliinase", x, y, repère, teinte="violet")`, dans `textes()` : le nom d'un objet du schéma, sombre sur papier clair, lisible sur tout fond.

Règles propres à la cuisine :
- **une couleur par rôle, tenue tout l'épisode**, annoncée dans la docstring de `film.py` (ép. 1 : bleu = l'eau à 100 °C, braise = la réaction ; ép. 2 : violet = l'enzyme,
  jaune = les composés soufrés, vert acide = l'irritant, bleu = les larmes). Couleurs fidèles : viande crue rouge, bouillie grise, saisie brune ;
- **alterner les échelles** : la cuisine, l'objet en gros plan, le microscope, la molécule. Au moins trois échelles par épisode, jamais deux schémas de molécules à la suite sans décor (`Tissu` de l'ép. 2) ;
- **montrer la cause avant l'effet** : la lame enfonce la peau, *puis* le brouillard jaillit ;
- depuis le 01/01/2027, **la cuisine a des personnages** (le marmiton, des savants, des enzymes à qui l'on prête des yeux) : voir « La cuisine vivante » ; jamais une personne réelle, jamais un personnage connu, jamais d'animal
  cuisinier (personnage protégé) ni de chat près d'un oignon (toxique pour lui) ;
- `encre` et ses bords froids pour l'eau et le froid ; `lumiere` pour une réaction ; `traversee` pour changer d'échelle.

## La cuisine vivante (depuis le 01/01/2027, modèle : `series/assiette/ep02/film.py`)

Un dessin animé de papier qui explique une vraie science. `from film.troupe import *` donne la troupe ; `from film import marmiton as MM` les classes `Marmiton` et `CuisineVivante`.

| Outil | Ce qu'il sait faire |
|---|---|
| `marmiton()`, `grand_marmiton()` | le jeune cuisinier, en buste : `.poser(img, x, y, t, ech, ouvert, regard, rouge, eau, sourcil, bouche, lunettes, rot, toque)` renvoie `en(x, y)`, la place d'un point du visage à l'écran ; bouches sourire, rire, o, grimace, pleurs, moue, applique ; `.bras(img, épaule, main, ech, sens, objet=…)` tient n'importe quoi |
| `PlanCuisine` | base d'un plan dans la cuisine (`nuance` matin, soir, nuit) : `self.cu`, `self.pb`, `self.ma` et une **ardoise** où s'écrit `ecrit = ((début, fin, ["Pourquoi l'oignon", "te fait *pleurer* ?"], 78),)` |
| `Savant(k, longs, cravate)` | chercheuse ou chercheur en blouse, mêmes gestes que le marmiton |
| `Enzyme`, `Vilain`, `membrane`, `superellipse`, `Tapis`, `engrenage` | le monde des molécules : une enzyme a une poche, des paupières, une bouche ; le « coupable » fait la grimace |
| `loupe`, `Manometre`, `microscope`, `Frigo`, `voiture`, `vagues`, `escargot`, `papillon`, `fontaine`, `perle`, `gerbe`, `etoile_choc`, `tenue_hiver` | accessoires animés ; `volume(rendu)` photographie un objet 3D de `cuisine.py` pour l'animer comme un papier |
| `mot(img, t, a, b, "l'alliinase", x, y)`, `schema(img, t, a, b)` | un mot le temps que la voix le dise ; la mention « schéma simplifié » |

Un objet nouveau qui resservira va dans `troupe.py` ; un monde propre à l'épisode reste dans son `film.py`.

**Ce qui fait la différence** (à cocher avant d'écrire la première ligne de code) :
1. **Une histoire, pas un exposé** : quelqu'un veut quelque chose. Épisode 2 : une enquête (« qui attaque tes yeux ? »), un interrogatoire sous la lampe, un coupable photographié, une parade. Autres fils : un procès, une course,
   un sauvetage, un voyage dans le corps, une recette qui rate. Le fil se voit à la première image et se dénoue à la fin.
2. **24 à 30 plans pour 72 s**, de 1,1 à 4,5 s ; quatre mondes au moins (ép. 2 : cuisine, cellule, autoroute, Japon, laboratoire, intérieur du frigo).
3. **Chaque proposition de la voix a son image, et l'image se comprend sans le son.** Un chiffre devient une situation : 40 m/s, ce sont des gouttelettes qui doublent une voiture roulant à 130, au compteur.
4. **Une émotion par gros plan** : tranquille, étonné, en larmes, soupçonneux, soulagé. Ses yeux suivent toujours quelque chose.
5. **Un gag par monde**, qui dit vrai : l'escargot qui traverse la planche quand la coupe est lente, l'oignon en bonnet qui grelotte, la toque qui s'envole. Jamais un gag qui contredit la science ou se moque des gens.
6. **Une idée reçue reste une idée** : ce que « on dit » va dans une bulle de pensée ; ce que l'étude a vu se montre pour de vrai.
7. **La cause avant l'effet**, sur le mot : la lame casse la paroi, le sac éclate, alors seulement ils se rencontrent.
8. **Presque aucun texte** (`TEXTE_FIXE = False`) : ce qui est écrit appartient à l'image (ardoise, pancarte, cadran, fanion) ou dure le temps d'un mot. Un texte **gravé dans un objet** se dessine dans `image()`, avec l'objet
   (il suit la caméra et les transitions) ; `textes()` ne le répète que pour l'audit : `if Y.A_SEC[0]: self.gravure(img, t)`.

Pièges rencontrés le 01/01/2027 : une ombre coupée net (marge de 60 à 100 px autour de tout objet posé sur un mur clair) ; un bras qui cache le visage ou l'objet dont on parle (changer `sens`, ou passer le bras derrière et ne poser que la
main devant) ; une lame vue de profil ne sépare pas un oignon en moitié gauche et moitié droite : elle passe dans le plan de l'image, et la moitié de devant tourne comme une page ; des gouttelettes trop vertes et trop pointues se lisent
comme des feuilles (`perle()` : translucides, rondes, étirées par la vitesse) ; un éclair blanc qui cache le geste (force de `halo` ≤ .5) ; un fond vide sous la table (descendre la scène, ou meubler) ; jaune translucide sur violet = marron
(opacité ≥ .9) ; une couche lointaine dessinée petite devient floue quand on s'en approche (la dessiner grande, `ech` < 1).

### Sons et musique de la cuisine

Chaque geste a son bruit vrai (`BANDE_SON`, clés dans `sons/fiches.json`) : `tchac`, `oignon_coupe`, `hachage`, `affute`, `lame_air`, `pose`, `croque`, `gloup`, `splat`, `vitre`, `pschitt`, `extincteur` (jet), `cocotte` (pression), `mijote`,
`poele`, `evier`, `fontaine`, `couic` (canard), `elastique` et `elastique2` (rebonds), `caoutchouc`, `ballon`, `ronfle`, `frigo_ouvre`, `frigo_ferme`, `frigo_ronron`, `hochet` (dents qui claquent), `flash`, `polaroid`, `machine`, `engrenages`, `arc`
(petites décharges), `voiture`, `rire_mechant`, `gloussement`, `hourra`, `tissu`, `glace_craque`, `gel`… Un son qui manque : une ligne dans `sons/preparer.py` (clip CC0 de FSD50K), puis `python preparer.py clé`.
Une fonction écrit les sons qui se répètent à partir des **mêmes formules que l'image** (`_chocs_sac`, `_tours` dans `ep02/film.py`) : ils tombent juste, même si la voix change.

Musique (`ORCHESTRE = True`) : `malice`, `enquete`, `usine`, `galop`, `japon`, `berceuse`, `larmes`, `revelation`, `montee`, `vrai`, `faux`, `ample`. Une couleur par scène, 1,5 à 4 s, et des trous au moment des chocs. `larmes` et `revelation` sont puissants :
niveau .5 à .6 sous la voix. `controle_son.py` dit quel passage couvre la voix : au pire −3 dB, en médiane 15 dB au moins au-dessus.

## Quiz (série « Vrai ou faux ? », depuis le 01/01/2027, modèle : `episodes/024-chaudfroid/film.py`)

`from film import quiz as Q`. Le jeu est toujours le même, les mondes changent à chaque épisode.

- **`Q.Vitrine`** ouvre, relie et ferme l'épisode : une vitrine où quatre mondes miniatures attendent (boules à neige en janvier). `scenes` : les quatre classes de question ; `vers` : la boule où l'on entre ; `depuis` : celle
  qu'on quitte, sous laquelle l'étiquette du verdict se pose ; `verdicts` : ceux déjà donnés. Chaque épisode **change l'objet et la saison** (bocaux d'apothicaire, hublots, théâtre de papier, vieilles télévisions, tableaux d'un musée…) : hériter de `Vitrine` et redessiner le contenant, pas seulement le décor.
- **`Q.Question`** : `bloc`, `numero`, `lignes` (l'énoncé, mot à mot avec la voix), `verdict`, `cadre` (centre de la scène dans sa boule), `voile` (couleur et force sous le texte) ; écrire `monter()` et `decor(t)`. Le `Jeu` fait le reste : deux pancartes sur une
  corde, 3, 2, 1, la mauvaise tombe, la bonne vole vers l'écran, et reste en petit pendant l'explication.
- **`Q.Reponse`** : `verdict`, `titre` court (`["Le métal *emporte*", "ta chaleur"]`), `monter()` et `decor(t)`. Deux plans de réponse par idée au moins : **l'un montre ce qu'on croit, l'autre ce qui se passe vraiment**, à une autre échelle.
- **`from film.menagerie import *`** : manchot, lézard, baleine, phoque, crocodile, dinosaure, ancêtre, glace et roche en facettes, neige sur les arêtes, thermomètre, ascenseur, afficheur de gare… (liste en tête du fichier). Un dessin repris
  d'un épisode passé se transforme ; **chaque monde a au moins un animal ou un personnage à lui, dessiné pour l'épisode**, qui réagit à ce qui se passe.
- 18 à 22 plans, 75 à 92 s. Textes : l'énoncé, le verdict, un titre court par réponse, les nombres clés, les sources à la fin (`Q.sources`). Rien d'autre.
- Musique : `malice` (réponses), `malice_douce` (énoncé), `compte` (compte à rebours), `vrai` ou `faux` (verdict), `fenetre` (retour à la vitrine), `tension`, `calme`, `ample`. Sons : `p.jeu.sons()` pour le jeu, puis ceux de la scène ; les coups tombent **dans les silences** de la voix.
- Une scène de question ne doit **pas donner la réponse** avant le verdict, et une réponse ne montre que ce que dit la source (positions, couleurs, niveaux de thermomètre compris).
