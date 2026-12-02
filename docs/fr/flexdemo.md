# FlexDemo — démonstration interactive de AJUI_flex

[← README](../../README.fr.md)

`FlexDemo` est un formulaire de test et de démonstration : un conteneur, jusqu'à 12 items colorés et numérotés, des
contrôles pour chaque fonction de [AJUI_flex](https://github.com/minzirillo/AJUI_flex) et des annotations visuelles
(axes, gap, padding). La mise en page est recalculée à chaque changement de contrôle et à `On Resize`, avec
`cs.flex.FlexLayout`.

> **État : non exécuté dans 4D.** Le code et le formulaire ont été écrits sans pouvoir ouvrir 4D. La logique pure
> est testée hors 4D (voir [Tests](#tests)) ; le formulaire (`form.4DForm`), les commandes `OBJECT SET …` et le rendu
> ne le sont pas. Voir [Risques connus](#risques-connus).

## Lancer

Dans 4D v21, avec AJUI_flex déclaré dans `dependencies.json` (c'est déjà le cas), trois façons :

1. **Automatiquement à l'ouverture** : la méthode base *On Startup*
   `AJUI_Alignment/Project/Sources/DatabaseMethods/onStartup.4dm` installe la barre de menus puis lance `FlexDemo`.
2. **Menu « Démo »** de la barre de menus (mode Application : *Exécution › Tester l'application*) ; entrée « FlexDemo » aussi dans « Fichier » :
   - **FlexDemo** → méthode projet `FlexDemo` ;
   - **Formulaire de test** → méthode projet `launch_flexboxFormTest`.
3. À la main : `FlexDemo` (méthode projet partagée : nouveau process, fenêtre, DIALOG), ou bouton « Ouvrir une autre fenêtre FlexDemo » (Cmd/Ctrl+N) du formulaire ouvert.

**Barre de menus (déclarative).** Le menu « Démo » est défini dans `AJUI_Alignment/Project/Sources/menus.json` :
menu `link` 32004 « Démo » (FlexDemo, raccourci Cmd/Ctrl+D ; Formulaire de test), inséré dans « Menu Bar #1 » entre
Édition et Mode ; Fichier, Édition et Mode sont intacts (Fichier reçoit en plus une entrée « FlexDemo » avant Quitter).
Les clés JSON utilisées (`link`, `title`, `items`, `method`, `shortcutAccel`, `shortcutKey`, `isSeparator`) sont celles
des `menus.json` générés par 4D dans d'autres projets de ce poste (la doc embarquée ne les décrit pas ; la clé
`startNewProcess` existe aussi mais n'est pas utilisée, `FlexDemo` crée déjà son process).
`Methods/FlexDemo_menuBar.4dm` ne fait plus que `SET MENU BAR(1)` ; elle est appelée par *On Startup*, par `FlexDemo`
(dans le nouveau process) et sur `On Load` du formulaire, car la barre ne vaut que pour le process courant.

**Pourquoi le menu n'apparaissait pas (version précédente).** Le menu était construit par code
(`Create menu`/`APPEND MENU ITEM`/`SET MENU BAR`) : syntaxe conforme à la doc, mais rien ne permettait de le voir hors
de l'environnement Application. La doc dit que « Menu Bar #1 is called automatically when the **Test Application**
command is chosen in the **Run** menu » (`docs/Menus/creating.md`) et que cette barre est celle de l'environnement
Application (`docs/Menus/bars.md`) ; un projet ouvert directement affiche la barre du mode Design (Fichier, Édition,
Structure, Exécution…), à laquelle on ne peut pas ajouter de menu. De plus un nouveau process n'a pas de barre tant qu'on
n'en installe pas une (`docs/commands-legacy/new-process.md`) et `SET MENU BAR` ne vaut que pour le process courant
(`docs/commands-legacy/set-menu-bar.md`). Cause non reproduite (4D indisponible ici) : voir « Barre de menus » dans les
risques connus. **Pour voir le menu : menu Exécution › Tester l'application** (mode Application) ; pour relancer sans menu :
bouton « Ouvrir une autre fenêtre FlexDemo » du formulaire (Cmd/Ctrl+N), ou appel de `FlexDemo` depuis l'éditeur de méthodes.

**Important : ce projet est un composant.** 4D n'exécute pas la méthode *On Startup* d'un composant chargé par un
projet hôte (`docs/Extensions/develop-components.md` : seules On Web Connection, On Web Authentication et
On Host Database Event sont utilisables dans un composant). Le démarrage automatique et la barre de menus
fonctionnent quand `AJUI_Alignment.4DProject` est **ouvert directement** (cas du test). Depuis un hôte, appeler
`FlexDemo` (méthode partagée) depuis la méthode base ou un menu de l'hôte.

| Fichier | Rôle |
|---|---|
| `DatabaseMethods/onStartup.4dm` | méthode base *On Startup* : `FlexDemo_menuBar` (`SET MENU BAR(1)`) puis `FlexDemo` |
| `Methods/FlexDemo_menuBar.4dm` | `SET MENU BAR(1)` : installe « Menu Bar #1 » (menu « Démo » défini dans `menus.json`) pour le process courant |
| `Methods/FlexDemo.4dm` | lance le formulaire (même schéma que `launch_flexboxFormTest`) |
| `Forms/FlexDemo/form.4DForm` + `method.4dm` | le formulaire ; la méthode formulaire appelle `FlexDemo_refresh` sur `On Load` et `On Resize` |
| `Methods/FlexDemo_onControl.4dm` | méthode commune des contrôles : `Form.change(nom)` puis `FlexDemo_refresh` |
| `Methods/FlexDemo_refresh.4dm` | visibilité, `FlexLayout.new` + `apply`, cadre de sélection, annotations, textes |
| `Methods/FlexDemo_place.4dm` | place ou masque un objet avec un rectangle `{left; top; right; bottom}` |
| `Classes/FlexDemoState.4dm` | **état du formulaire et logique pure** (aucune commande de formulaire) |
| `tools/gen_flexdemo_form.py` | génère `form.4DForm` (BOM UTF-8, tabulations) |
| `tools/check_flexdemo_form.py` | vérifie hors 4D la cohérence formulaire ↔ code |
| `tests/run_flexdemo_tests.py` | tests de la logique pure (mini4d) |

`DIALOG("FlexDemo"; cs.FlexDemoState.new())` : `Form` est donc une instance de `cs.FlexDemoState`. Les contrôles sont
liés à ses propriétés (`Form.gap`, `Form.mDirection`…), il n'y a aucune variable globale ni de process.

## Disposition

- **Colonne de gauche** : réglages du conteneur, nombre d'items, boutons, exemples, affichage.
- **Colonne du milieu** : réglages de l'item sélectionné (curseur `sel`), imbrication.
- **Zone de droite** : légende (axes, gap, padding), rectangle conteneur redimensionnable, items, puis deux zones
  de texte avec les valeurs réellement données à AJUI_flex (`style` du conteneur et descripteur de l'item sélectionné,
  avec son rect calculé).

Les menus déroulants sont des menus « objet » (`{values; index}`, voir `docs/FormObjects/dropdownList_Overview.md`) ;
les curseurs sont des objets `ruler` avec `continuousExecution` (la mise en page suit le curseur).

## Fonctionnalité → contrôle → propriété AJUI_flex

### Conteneur (`style`)

| Fonctionnalité | Contrôle | Propriété | Valeurs |
|---|---|---|---|
| Direction | menu `direction` | `direction` | `row`, `row-reverse`, `column`, `column-reverse` |
| Retour à la ligne | menu `wrap` | `wrap` | `nowrap`, `wrap`, `wrap-reverse` |
| Répartition axe principal | menu `justifyContent` | `justifyContent` | `flex-start`, `flex-end`, `center`, `space-between`, `space-around`, `space-evenly` |
| Alignement axe transversal | menu `alignItems` | `alignItems` | `stretch`, `flex-start`, `flex-end`, `center`, `baseline` (se comporte comme `flex-start`) |
| Répartition des lignes | menu `alignContent` | `alignContent` | `stretch`, `flex-start`, `flex-end`, `center`, `space-between`, `space-around`, `space-evenly` (utile avec `wrap`) |
| Espace entre items | curseur `gap` | `gap` | 0 à 60 px |
| Espaces séparés | case `rowGap / columnGap séparés` + curseurs `rowGap`, `columnGap` | `rowGap`, `columnGap` (priment sur `gap`) | 0 à 60 px |
| Padding | curseur `padding` | `padding` (nombre) | 0 à 60 px |
| Padding en objet | case `padding gauche × 3` | `padding: {top; right; bottom; left}` | `left` = 3 × padding |
| Padding en % | case `padding en % de la largeur du conteneur` (le curseur `padding` devient un %) | `padding: "NN%"` (ou, avec `padding gauche × 3`, `{top: "NN%"; …; left: "MM%"}`) | 0 à 60 % de la **largeur** du conteneur, sur les quatre côtés |

### Items (descripteur de l'item sélectionné)

Le curseur `sel` choisit l'item 1 à 12 (cadre rose). Les réglages sont enregistrés par item.

| Fonctionnalité | Contrôle | Propriété | Valeurs |
|---|---|---|---|
| Taille naturelle | curseurs `width`, `height` | `width`, `height` | 20 à 250 / 20 à 120 px |
| Largeur / hauteur en % | cases `width en %`, `height en %` (les curseurs `width` / `height` deviennent des %) | `width: "NN%"`, `height: "NN%"` | 20 à 250 % / 20 à 120 % de la taille **intérieure** du conteneur (taille définie, non étirée) |
| Hauteur minimale | curseur `minH` | `minHeight` (px) | 0 (non défini) à 300 |
| Hauteur maximale | curseur `maxH` | `maxHeight` (px) | 0 (aucun) à 300 ; si min > max, min l'emporte |
| Croissance | curseur `grow` | `grow` | 0 à 5 |
| Rétrécissement | curseur `shrink` | `shrink` | 0 à 5 |
| Base | case `basis défini`, curseur `basis`, case `basis en %` | `basis` | absent (= `auto`), nombre, ou `"NN%"` |
| Taille minimale | curseur `minW`, case `minWidth : auto` | `minWidth` | 0 (non défini) à 300, ou `"auto"` |
| Taille maximale | curseur `maxW` | `maxWidth` | 0 (aucun) à 400 |
| Marge | curseur `margin` | `margin` (nombre) | 0 à 40 px, quatre côtés |
| Marge auto | menu `margin auto` | `margin: {…: "auto"}` | `left`, `right`, `top`, `bottom`, `left+right`, `top+bottom` (les autres côtés gardent `margin`) |
| Ordre | curseur `order` | `order` | −3 à 3 |
| Alignement propre | menu `alignSelf` | `alignSelf` | `auto`, `stretch`, `flex-start`, `flex-end`, `center`, `baseline` |
| Objet masqué | case `masquer l'item` | `OBJECT SET VISIBLE` ; AJUI_flex ignore les objets invisibles | |
| Nombre d'items | curseur `count`, boutons `+ item` / `− item` | visibilité des items 1 à `count` | 1 à 12 |

### Imbrication

| Fonctionnalité | Contrôle | Propriété | Valeurs |
|---|---|---|---|
| Conteneur imbriqué | case `items 4 à 6 dans un sous-conteneur` | descripteur `{name: "fd_nested"; style; children}` ; le rectangle `fd_nested` reçoit le rect calculé | |
| Direction du sous-conteneur | menu `direction` (imbrication) | `style.direction` du sous-conteneur | (`gap` 4, `padding` 6, `alignItems: flex-start` fixes) |
| `grow` du sous-conteneur | case `sous-conteneur grow : 1` | `grow` | 0 ou 1 |

### Boutons et exemples

`+ item`, `− item` : nombre d'items. `Réinitialiser` : toutes les valeurs initiales. Menu **Exemples prédéfinis** (remplace
tous les réglages) : barre d'outils avec marge auto, grille avec retour à la ligne, colonne centrée, proportions 1:2:1
(`grow` + `basis: 0`), rétrécissement (`shrink`), `order`, pourcentages (`basis: "30%"` / `"70%"`), imbrication, **hauteur min / max et pourcentages** (width 20 % et 35 %, minHeight 150 sur l'item 3, maxHeight 30 sur l'item 4, height 40 % sur l'item 5, padding 3 %).

### Limites de hauteur et pourcentages : ce que le moteur supporte (sources)

Vérifié dans les sources d'AJUI_flex (`/workspace/AJUI_flex-repo-2026-11-29`, v0.2.0) avant d'ajouter les contrôles :

| Propriété | Supportée | Source AJUI_flex |
|---|---|---|
| `minHeight`, `maxHeight` (nombre ou `"NN%"`) | oui | `FlexEngine.4dm` l. 216-217 (`_len($d.minHeight; $ih; 0)` / `($d.maxHeight; $ih; INF)`) ; `docs/en/properties.md` l. 29-30 ; défaut min = 0, max = aucun |
| `width`, `height` en `"NN%"` | oui, % de la taille intérieure du conteneur ; taille définie, donc non étirée | `FlexEngine.4dm` l. 219-220 (`_isPct`, `_len($d.width; $iw; -1)`) ; `docs/en/properties.md` l. 25 et 46 (« `width`/`height` and min/max resolve against the container's inner size ») |
| `padding` en `"NN%"` (4 côtés) | oui, % de la **largeur** du conteneur | `FlexEngine.4dm` l. 21 (`cbW` = `$container.width`), l. 84 (`_box($s.padding; $cbW)`), l. 730-736 (`_box`) ; `docs/en/properties.md` l. 43 |
| `padding` par côté `{top; right; bottom; left}`, chaque côté en nombre ou `"NN%"` | oui | `FlexEngine.4dm` l. 730-733 ; déjà utilisé par la case `padding gauche × 3` |
| min > max | min l'emporte (comme CSS) | `FlexEngine.4dm` l. 770-781 (`_clamp` : max, puis min, puis ≥ 0) |
| largeur / hauteur en % d'un conteneur dont la taille dépend du contenu (sous-conteneur) | compté 0 | `docs/en/properties.md` l. 48-49 |

Pourcentage > 100 : accepté, l'item déborde (sans `shrink`) ou est ramené par `shrink` (cas testé : `width: "150%"` = 1110 px
sans shrink, 740 avec shrink dans un conteneur intérieur de 740). Conteneur de taille 0 : les pourcentages valent 0, aucune
erreur (testé).

**Non supporté par AJUI_flex (donc absent du formulaire, rien n'est simulé)** : `flex-basis: content`, mots-clés logiques
`start` / `end`, `writing-mode`, `aspect-ratio`, enfants `position: absolute`, `visibility: collapse`
(`docs/en/limitations.md`) ; `baseline` se comporte comme `flex-start` ; `minWidth` / `minHeight` valent 0 par défaut et
non `auto` ; le moteur ne connaît pas `maxHeight: "none"` (on omet la propriété : le curseur à 0 = aucun).
**Supporté par le moteur mais non exposé dans la démo** : `minWidth` / `maxWidth` / `minHeight` / `maxHeight` en `"NN%"`,
`minHeight: "auto"`, `margin` en %, `gap` en %, `basis` en % pour le sous-conteneur, `padding` en % du sous-conteneur
(fixe à 6 px). Les pourcentages de `height` d'un sous-conteneur ne sont pas non plus exposés (le sous-conteneur a une
hauteur issue de son contenu).

## Annotations (case `Annotations`)

Objets de formulaire standard, repositionnés par `OBJECT SET COORDINATES` / `OBJECT SET VISIBLE`
(`FlexDemo_refresh`, calculs dans `FlexDemoState.annotations()`) :

- **Axes** : deux lignes épaisses le long des bords du conteneur (bleu = axe principal, orange = axe transversal), avec
  une pointe de flèche (texte ► ◄ ▼ ▲) au bout, et deux libellés qui disent le sens (par exemple
  « Axe principal (column-reverse) : bas → haut »). Les axes suivent `direction` et `wrap-reverse`.
- **gap** : bandes rouges entre deux items consécutifs d'une même ligne (largeur = gap de l'axe principal), et entre
  deux lignes (gap transversal). Avec `justify-content: space-between`, la bande ne montre que le gap, pas l'espace
  ajouté par la répartition.
- **padding** : cadre vert en pointillé = zone intérieure du conteneur (conteneur moins padding). Avec `padding en %`, les
  quatre côtés valent N % de la **largeur** du conteneur (haut et bas aussi) ; le libellé donne la valeur en px. Si le padding
  dépasse le conteneur, le cadre est borné au conteneur et devient vide (le moteur borne la zone intérieure à 0).
- **minHeight / maxHeight** : deux traits horizontaux sur l'item sélectionné, à `top + minHeight` (turquoise) et
  `top + maxHeight` (violet), un peu plus larges que l'item ; absents si la limite vaut 0. Indicatifs : ils sont mesurés depuis
  le haut de l'item rendu.
- **Item sélectionné** : cadre rose.

Limites des annotations (approximation volontaire) :
- Seuls les éléments du premier niveau sont annotés (pas les enfants du sous-conteneur).
- Les marges (`margin`, `auto`) ne sont pas décomptées : un item à marge décale la bande.
- Les lignes sont reconstituées par recouvrement transversal. La bande **entre lignes** est mesurée entre les items,
  pas entre les cases de ligne : elle est exacte avec `alignContent: flex-start`, indicative sinon. Deux items
  d'une même ligne avec des `alignSelf` opposés qui ne se recouvrent plus peuvent être pris pour deux lignes.

## Tests

```
AJUI_FLEX_DIR=../AJUI_flex python3 tests/run_flexdemo_tests.py
python3 tools/check_flexdemo_form.py
```

`run_flexdemo_tests.py` exécute les **vrais fichiers** `FlexDemoState.4dm`, `FlexLayout.4dm` et `FlexEngine.4dm` avec
mini4d, sur un faux formulaire. Il couvre : valeurs initiales, `change()` (bornes, charger / enregistrer l'item,
+/−, réinitialiser), fabrication du style et des descripteurs (basis %, `auto`, marges auto, `order`, `alignSelf`,
imbrication), visibilité, positions calculées à la main (flex-start/end/center/space-between/stretch, grow 1:2:1,
marge auto, `order`, pourcentages, imbrication), annotations (8 combinaisons direction × `wrap-reverse` pour les
flèches, bandes de gap en ligne, en colonne, en wrap et avec `space-between`, padding), et 600 états aléatoires
(aucune bande de gap ne recouvre un item, tous les items visibles sont placés). La section 10 couvre `minHeight` /
`maxHeight` (dont min > max et l'axe principal vertical), `width` / `height` / `padding` en % (dont 150 % et un padding de
60 %), des conteneurs de taille 0, les fonctions pures `limits`, `clampHeight`, `limitLines`, `resolvePercent`,
`effectivePadding($cw)`, l'exemple 9 et 300 états aléatoires (aucune taille négative, min / max respectés).

**Non testé** : *On Startup* (exécution, ordre avec l'ouverture de l'application), la barre de menus et le menu « Démo » déclaré dans `menus.json` (lecture du fichier par 4D, `SET MENU BAR(1)`, appel des méthodes par les entrées, raccourci Cmd/Ctrl+D), le bouton `fd_relaunch` et son raccourci, le contenu et l'acceptation de `form.4DForm` par 4D, les commandes de formulaire (`OBJECT SET VISIBLE`,
`OBJECT SET COORDINATES`), la liaison des contrôles aux propriétés de `Form`, les événements réellement reçus
(`On Data Change` des curseurs et menus), le rendu (couleurs, polices, ordre des couches), `FlexDemo` (nouveau process).
`tools/check_flexdemo_form.py` ne vérifie que la cohérence formulaire ↔ code.
Les traits minHeight / maxHeight (lignes `fd_limMin`, `fd_limMax`), les nouvelles cases et curseurs, leur disposition
et la liaison `Form.sMinH` etc. ne sont pas non plus testés dans 4D.

## Taille de la fenêtre (agrandir ET réduire)

Retour de test : la fenêtre pouvait être agrandie mais pas réduite. Propriétés du formulaire utilisées
(`docs/FormEditor/properties_WindowSize.md`, `properties_FormSize.md`, `properties_JSONref.md`) :

| Propriété JSON | Valeur | Rôle |
|---|---|---|
| `width` / `height` | 1250 / 720 | taille du formulaire = taille d'ouverture (*Set Size*), avant : 1410 × 790 |
| `windowSizingX` / `windowSizingY` | `variable` | fenêtre redimensionnable (`fixed` la verrouillerait) |
| `windowMinWidth` / `windowMinHeight` | 900 / 660 | limites de réduction, avant : 1050 / 700 |
| `windowMaxWidth` / `windowMaxHeight` | 32767 / 32767 | explicites (comme dans les formulaires écrits par 4D) |
| `rightMargin` / `bottomMargin` | 10 / 10 | marges ajoutées seulement en taille automatique |

Dans `Methods/FlexDemo.4dm`, `Open form window("FlexDemo"; Plain form window; Horizontally centered; At the top)`
(constantes de `docs/commands-legacy/open-form-window.md`) : la doc précise que la fenêtre est redimensionnable si les
propriétés « Window Size » ne sont pas `fixed`.

**Cause (probable, non reproduite : 4D indisponible ici).** Le formulaire s'ouvrait en 1410 × 790 avec un minimum de
1050 × 700. Sur un écran plus petit que 1410 × 790 la fenêtre est ramenée à la taille de l'écran, très près du minimum
(ou en dessous pour la hauteur) : on pouvait agrandir, presque pas réduire. Le minimum était aussi trop haut pour un
portable. Aucun calcul de `FlexDemo_refresh` / `On Resize` ne refuse de réduire : la méthode relit la taille du
conteneur (`OBJECT GET COORDINATES`) à chaque appel.

**Disposition.** Panneaux de contrôles (colonnes à gauche, x < 640) : largeur et position fixes (`sizingX` / `sizingY`
`fixed`). Zone de démo : `fd_container` en `grow` / `grow` (600 × 480 à l'ouverture, ≥ 250 px de large au minimum) ;
textes JSON du bas en `grow` / `move` ; légendes empilées (largeur 600) pour tenir dans la fenêtre d'ouverture. Axes,
bandes de gap, cadre de padding et cadre de sélection sont replacés à chaque `On Resize`.
`tools/check_flexdemo_form.py` et `tests/run_flexdemo_tests.py` (section 9) vérifient ces propriétés et que la mise en
page se recalcule pour un conteneur plus petit.

## Risques connus

À vérifier en premier à l'ouverture dans 4D :
1. **Menus déroulants** (`type: dropdown`, `dataSourceTypeHint: object`) : la doc décrit le principe
   (`{values; index}`) mais ne donne pas d'exemple JSON complet ; une propriété de format (`textFormat`) pourrait
   être attendue. Si les menus sont vides ou refusés : les recréer dans l'éditeur de formulaire avec les mêmes liaisons
   (`Form.mDirection`…).
2. **Curseurs** (`type: ruler`, `dataSourceTypeHint: number`, `continuousExecution`) : si la mise en page ne suit pas
   le curseur en continu, elle suit au relâchement (`On Clicked` est aussi écouté).
3. **Ordre des couches** : le conteneur doit être sous les items ; le formulaire s'appuie sur l'ordre des objets dans le
   JSON. Si le conteneur masque les items, le remettre à l'arrière dans l'éditeur.
4. **Rafraîchissement des zones de texte** liées à `Form.lbl.*` après un clic (comme `zz_testUpdateGUI_Info`, qui n'était
   rafraîchi qu'au redimensionnement).
5. **Nom `FlexDemo`** : AJUI_flex contient déjà un formulaire `FlexDemo` (et la méthode `FlexLayout_demo`). Ici le
   formulaire et la méthode sont ceux du projet AJUI_Alignment ; en cas de collision de noms dans le projet hôte,
   renommer ceux-ci.
6. **Syntaxe 4D jamais compilée** : classes `FlexDemoState`, méthodes `FlexDemo*`.
7. **Barre de menus** : le menu « Démo » n'est visible qu'en mode Application (*Exécution › Tester l'application*), pas dans
   la barre du mode Design. Les clés de `menus.json` sont recopiées de fichiers générés par 4D (non validées ici par 4D) :
   si 4D refuse le fichier, recréer le menu « Démo » dans l'éditeur de menus (entrées → méthodes `FlexDemo`,
   `launch_flexboxFormTest`). La fenêtre FlexDemo lancée par *On Startup* peut apparaître derrière d'autres fenêtres
   (`SHOW PROCESS` / `BRING TO FRONT` sont appelés).
8. **Redimensionnement** : la réduction jusqu'à 900 × 660 n'est pas testée dans 4D ; à ce minimum la zone de démo
   est étroite, certains textes (légendes, JSON) sont tronqués ; si la fenêtre ne se réduit toujours pas, vérifier
   *Fixed Width / Fixed Height* et les valeurs *Minimum Width / Height* dans l'éditeur de formulaire.
9. **Pointes de flèche** : caractères Unicode (► ◄ ▼ ▲), rendu dépendant de la police.

## Constat sur AJUI_flex

`FlexEngine.layout()` appelé avec une collection d'items vide, `wrap: "wrap"` et `alignContent: "space-around"`
déclenche une division par zéro (reproduit avec mini4d). FlexDemo évite le cas (`FlexDemoState.hasVisibleItems()`,
pas d'`apply()` quand tous les items sont masqués). AJUI_flex n'a pas été modifié.
