# Film : le documentaire animé (moteur/film)

Demande de Nathan (26/12/2026) : « beaucoup plus visuel, de l'animation, du motion design, ressentir un documentaire », avant tout pour
la série sur les livres religieux. Avant : des pictogrammes posés sur du noir (69 % de l'écran vide, 1,5 % en mouvement). Depuis : un film
plein écran, en papier découpé éclairé de l'intérieur, dont chaque plan raconte la phrase qu'on entend.

**Modèle à lire en entier avant d'écrire : `series/textes/ep01/film.py`** (22 plans sur mesure) puis `moteur/film/plans.py` (modèles).

## Dépendances (à chaque nouvelle machine)

`pip install cairocffi --break-system-packages`. gcc, OpenCV, Pillow et ffmpeg sont présents. Le noyau C se compile au premier appel.

## Ce qui fait un documentaire (et pas un diaporama)

1. **Une phrase = une image qui la montre.** Lis la narration à voix haute, note pour chaque proposition ce qu'on *voit* : un lieu, un geste
   d'objet, une lumière qui change. « Le jour baisse » : l'heure change sur le mot. « Il oublie » : la flamme faiblit.
2. **14 à 24 plans** pour 80 à 90 s ; 2 à 7 s chacun, jamais plus de 9. Deux plans qui se suivent n'ont ni le même cadre ni la même couleur.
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

Pièges connus : laisser 40 à 90 px de marge dans une texture pour son ombre (sinon bord carré visible) ; hasard toujours avec graine ; aucune dérive
proportionnelle à `t` absolu (utiliser `t - self.t0`) ; épis ou troncs isolés en silhouette sombre : ils se lisent comme des jambes ; ≤ 0,8 s de calcul par image.

### Son

Bruitages (`son.py`, `BRUITS`) : ouverture, nuit, vent, mer_nuit, lac, savane, jardin, pluie, tonnerre, feu, fumee, terre, effondrement, vide, montee, lumiere, accord,
accord_doux, impact_doux, souffle, souffle_doux, pages, parchemin, calame, goutte, fil, trace, perle, pierre, medaillon, lampes, etoile, etoiles, carillon, cloche, porte, arcs,
elevation, passage, fracture, roue, mecanique, pousse, pas_lourds, pas_sable, marteau, trompe, serpent. Les modèles posent déjà les leurs.
`MUSIQUE` : suite de sections sans trou. Accords : Dm D Dsus Bb Bb7 F C Gm G Bm A7 Em Am. Genres : tension, elan, ample, calme, corde. Mêmes harmonies pour les deux textes.

## Contrôles (bloquants)

`valider` : repères, bruitages, musique, durée, plans trop longs, docstrings. `apercu` puis `tout` refusent : plus de 25 % d'écran quasi noir en moyenne, moins de 18 %
de l'écran en mouvement, plus de 6 s par plan en moyenne, plus de 1,6 s presque immobile, un texte hors zone ou superposé, une voix couverte. Un seuil atteint de
justesse n'est pas un but : l'épisode 1 fait 10 % de noir et 31 % de mouvement. Regarde toujours `sortie/planche.jpg` puis 6 à 8 images en grand (`images`), avec ces questions :
comprend-on la phrase **sans le son** ? le sujet est-il lisible en une demi-seconde ? un bord carré, un objet coupé, une forme qui évoque une personne ? deux plans se ressemblent-ils ?
