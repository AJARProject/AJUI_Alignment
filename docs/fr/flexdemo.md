# FlexDemo — démonstration interactive de AJUI_flex

[← README](../../README.fr.md)

`FlexDemo` est un formulaire de test et de démonstration : un conteneur, jusqu'à 12 items colorés et numérotés, des
contrôles pour chaque fonction de [AJUI_flex](https://github.com/minzirillo/AJUI_flex) et des annotations visuelles
(axes, gap, padding). La mise en page est recalculée à chaque changement de contrôle et à `On Resize`, avec
`cs.flex.FlexLayout`.

> **État : non exécuté dans 4D.** Le code et le formulaire ont été écrits sans pouvoir ouvrir 4D. La logique pure
> est testée hors 4D (voir [Tests](#tests)) ; le formulaire (`form.4DForm`), les commandes `OBJECT SET …` et le rendu
> ne le sont pas. Voir [Risques connus](#risques-connus).

Pour découvrir les propriétés une par une, avec explications et valeurs prédéfinies, voir [FlexGuide](flexguide.md)
(menu Démo > Guide Flexbox).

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

- **Colonne de gauche** : réglages du conteneur, nombre d'items, boutons, exemples, affichage, **langue** (menu `fd_lang`, voir [Langues](#langues)).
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

`+ item`, `− item` : nombre d'items. (Les textes de ces contrôles sont traduits, voir [Langues](#langues) ; ceux de ce document sont les textes français.) `Réinitialiser` : toutes les valeurs initiales. Menu **Exemples prédéfinis** (remplace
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

## Langues

FlexDemo est livré en **cinq langues** : français (langue de référence), anglais, italien, allemand, espagnol.
Les 104 textes visibles sont dans `AJUI_Alignment/Resources/<langue>.lproj/FlexDemo.xlf` (`fr`, `en`, `it`, `de`, `es`).

> **État : non testé dans 4D.** Les fichiers, les références du formulaire et le code ont été vérifiés hors 4D
> (voir [Vérifier les traductions](#vérifier-les-traductions)) ; le choix réel de la langue par 4D, le rendu des
> textes (en particulier allemand et espagnol, plus longs) et la traduction des menus n'ont pas été vus dans 4D.

### Comment 4D choisit la langue

- Les fichiers `.xlf` se trouvent dans `Resources/<langue>.lproj/` ; leur nom est libre (extension `.xlf`), plusieurs fichiers
  d'un même dossier sont chargés dans l'ordre alphabétique. Le dossier doit respecter le code de langue (`fr`, `en`,
  `fr-ca`…) et l'attribut `target-language` du fichier doit lui correspondre (*Appendix B: XLIFF architecture*,
  « Installing customized XLIFF files », « .lproj folder name »). Pour une variante régionale, l'annexe B (v20) écrit
  `fr-ca.lproj` alors que la note de `SET DATABASE LOCALIZATION` (v21) écrit `fr_ca.lproj` : sans objet ici (codes à deux
  lettres), à vérifier si une variante est ajoutée.
- 4D charge le dossier de la langue courante de la base. Il la détermine, dans l'ordre : 1. la langue du système (sous
  macOS, la liste des langues préférées), 2. la langue de l'application 4D, 3. l'anglais, 4. sinon le premier dossier trouvé
  dans `Resources` (`docs/commands-legacy/get-database-localization.md`). Si une variante régionale n'existe pas (`fr-ch`),
  la langue la plus proche est utilisée (`fr`).
- `Get database localization(Current localization)` donne la langue courante, `Get database localization(Default localization)`
  celle choisie automatiquement au démarrage ; `SET DATABASE LOCALIZATION("de")` change la langue courante pour la session
  (`docs/commands-legacy/set-database-localization.md`). La commande **ne modifie pas un formulaire déjà chargé** :
  seuls les éléments affichés ensuite en tiennent compte.
- **Composant et hôte** : « each component as well as the host projects has its own "resources string" »
  (`docs/Extensions/develop-components.md`) : les `.xlf` de `AJUI_Alignment/Resources` sont chargés par AJUI_Alignment, jamais
  par un projet hôte, et inversement. `SET DATABASE LOCALIZATION(code; *)` limite le changement à la base qui appelle (donc au
  composant seul) ; sans `*` il s'applique à toutes les bases et composants ouverts. `Get database localization(…; *)`
  appelé depuis un composant renvoie la langue de l'hôte, sans `*` celle du composant. FlexDemo n'utilise que la forme avec `*`.

### Comment FlexDemo est traduit

| Où | Mécanisme |
|---|---|
| Titres, cases à cocher, boutons, textes fixes, bulles d'aide, titre de fenêtre du formulaire | référence **`:xliff:clé`** au début du texte (`form.4DForm`, écrite par `tools/gen_flexdemo_form.py`) : *Static text, including titles of buttons, checkboxes*, *Window Title*, *Help Tips* (`Appendix B`, « Location of references » ; la référence doit être au début du texte ; titre de fenêtre limité à 31 caractères, `docs/FormEditor/properties_FormProperties.md`) |
| Titres du menu « Démo » (`menus.json`) | `:xliff:fd_menu_demo`, `:xliff:fd_menu_testForm` (`docs/Menus/properties.md` : « An XLIFF resource reference of the type :xliff:MyLabel ») ; l'entrée « FlexDemo » (nom de produit) reste littérale |
| Textes calculés par le code : légendes, libellés des curseurs, noms des 9 exemples, valeurs du menu `margin auto` | `Localized string(clé)` (`docs/commands-legacy/localized-string.md`), via `FlexDemoState._t(clé; paramètres)` : les paramètres `%1`, `%2`… sont remplacés par `Replace string` ; une clé introuvable (`Localized string` renvoie `""` et `OK = 0`) affiche la clé elle-même |

À noter : *« the XLIFF standard is case sensitive »* (les clés aussi) ; 4D parle de `Get localized string` dans l'annexe B
(version 20), la commande s'appelle **`Localized string`** dans la doc v21 intégrée, c'est ce nom qui est utilisé.

**Non traduits, volontairement** : noms de propriétés AJUI_flex / CSS (`gap`, `padding`, `grow`, `shrink`, `basis`,
`minWidth`, `justifyContent`…), valeurs CSS des menus (`row`, `wrap`, `flex-start`, `space-between`…), noms d'objets
et de méthodes, valeurs envoyées au moteur (`marginAuto` reste `"left+right"` quelle que soit la langue : le menu a
des textes affichés `values` et des valeurs techniques `keys`). Le formulaire `flexboxFormTest` (branche `ux/test-form`)
n'est pas traité : extension possible avec le même catalogue.

### Choisir la langue

1. **Automatique** : la langue du système (puis de l'application 4D, puis l'anglais…), voir ci-dessus.
2. **Dans FlexDemo** : le menu **Langue** (colonne de gauche) appelle `FlexDemo_language(code)` : `SET DATABASE LOCALIZATION(code; *)`
   (ou, pour *Automatique*, la langue `Default localization`), puis rouvre FlexDemo dans un nouveau process et ferme la fenêtre
   courante (`CANCEL`) — il faut rouvrir le formulaire pour que la langue s'applique. Les noms des langues (Français, Italiano,
   English, Deutsch, Español) ne sont pas traduits.
3. **Par code** : `SET DATABASE LOCALIZATION("it"; *)` puis `FlexDemo`.

### Ajouter ou modifier une langue

1. Les textes sont décrits dans `tools/flexdemo_strings.py` (une ligne par clé : groupe, français, en, it, de, es).
   Ajouter le code dans `LANGS` et une colonne par ligne ; modifier un texte = modifier la ligne.
2. `python3 tools/gen_xlf.py` écrit les `.xlf` (un dossier `<code>.lproj` par langue) ; `python3 tools/check_xlf.py` les valide.
3. Ajouter une langue au menu du formulaire : `This.mLang` dans `FlexDemoState` (liste `keys`) puis `tools/check_xlf.py`.
   (Les `.xlf` peuvent aussi être édités à la main ou avec XLIFF Pro ; dans ce cas, reporter les changements dans
   `flexdemo_strings.py` ou ne plus utiliser `gen_xlf.py`, qui réécrit les fichiers.)

Format des fichiers (celui de 4D et de XLIFF Pro) : `<xliff version="1.0" xmlns:d4="http://www.4d.com/d4-ns">`, un
`<file datatype="x-STR#" source-language="fr" target-language="<langue>">`, `<body>` > `<group resname="…">` >
`<trans-unit id="N" resname="clé"><source>…</source><target>…</target></trans-unit>`. Le fichier français (référence) a
`target-language="fr"` et des `target` identiques aux `source` ; les `id` sont les mêmes dans toutes les langues.
Le format est celui de XLIFF 1.1 (la spécification citée par la doc 4D) ; la version `1.0` de l'attribut `version` est celle
que 4D et XLIFF Pro écrivent eux-mêmes (`Resources/template.xlf` du composant).

### Vérifier les traductions

```
python3 tools/gen_xlf.py                  # régénère les .xlf depuis tools/flexdemo_strings.py
python3 tools/check_xlf.py [-v]           # clés, cibles, paramètres, titre de fenêtre, longueurs estimées
python3 tools/check_xliffpro.py ../4DPop-XLIFF-Pro      # compatibilité avec le format lu par XLIFF Pro
```

`check_xlf.py` contrôle : XML bien formé ; mêmes clés, mêmes `id`, même ordre dans les 5 langues (et fichiers à jour par
rapport au catalogue) ; aucune clé utilisée par le formulaire (`:xliff:`), `menus.json` ou le code (`.4dm`) absente des `.xlf`,
aucune clé inutilisée ; aucune cible vide ; mêmes paramètres `%n` dans toutes les langues ; titre de fenêtre ≤ 31 caractères ;
**estimation de longueur** par langue et par objet (police de substitution aux métriques d'Arial + 10 %, comparée à la
largeur de chaque champ, case, bouton ou menu ; nombre de lignes pour les textes fixes sur plusieurs lignes). C'est une
estimation, pas un rendu 4D. Les libellés de curseur `width : NN % (du conteneur intérieur)`, `maxHeight : … (min > max …)`
et `items visibles` dépassaient déjà les 118 px disponibles **en français avant la traduction** (ils sont tronqués) ;
le contrôle ne les signale qu'en note.

### XLIFF Pro (composant de développement)

[4DPop XLIFF Pro](https://github.com/vdelachaux/4DPop-XLIFF-Pro) (Vincent de Lachaux, licence MIT, release `21.0.1`) est déclaré
dans `Project/Sources/dependencies.json` pour pouvoir ouvrir, éditer et tester les `.xlf` :

```json
"4DPop XLIFF Pro": {
	"github": "vdelachaux/4DPop-XLIFF-Pro",
	"version": "21.0.1"
}
```

(syntaxe `github` + `version` de `docs/Project/components.md`, « Components stored on GitHub » et « Tags and versions » ;
la release doit contenir une archive nommée comme le dépôt, ici `4DPop-XLIFF-Pro.zip`, ce que montre la page de la release ; 4D
résout ensuite seul les dépendances du composant, `4DPop` et `UI with Classes`, « Automatic dependency resolution »).
La version est figée à `21.0.1` pour un test reproductible ; `"^21.0.1"` accepterait les correctifs 21.x suivants.
**C'est un outil de développement** : le retirer de `dependencies.json` avant de livrer AJUI_Alignment comme composant,
pour ne pas imposer 4DPop et XLIFF Pro aux projets hôtes.

D'après son README (« 4DPop XLIFF Pro makes it clean and simple to edit XLIFF files and so localize your project »), le composant :
gère plusieurs langues (langue de référence, dossiers et fichiers créés / mis à jour, codes ISO639-1, régionaux et noms
historiques) ; garde tous les fichiers synchronisés (une chaîne non traduite reprend la source) ; met à jour l'attribut `state`
des `target` ; détecte les `resname` en double ; gère notes et plateformes ; filtre la langue de travail ; ajoute des `id`
automatiques ; sauvegarde en temps réel ; importe des fichiers d'un autre projet ; et permet de glisser une chaîne dans
l'éditeur de méthodes (code de chargement) ou dans l'éditeur de formulaires (référence). Il lit le dossier
`Resources/<langue>.lproj/` du projet : après chargement, il doit donc lister `fr`, `en`, `it`, `de`, `es` et la famille
`FlexDemo`. Le README ne décrit pas comment lancer l'éditeur et ne documente aucune API : **FlexDemo n'appelle donc pas le
composant dans son code**. Si les `.xlf` sont modifiés avec XLIFF Pro, il réécrit l'en-tête (`Xliff.updateHeader`) et peut changer la mise en forme ; relancer alors
`check_xlf.py` (qui signale un fichier différent du catalogue) et reporter les changements dans `flexdemo_strings.py`.

`tools/check_xliffpro.py` reproduit en Python ce que lit le composant (`Xliff.parse()`, `XliffFolder`) et vérifie les 5 fichiers ;
c'est une validation **statique** : ni 4D ni le composant n'ont été exécutés (chargement du composant, résolution GitHub par 4D,
ouverture des fichiers dans l'éditeur : non testés).

#### Lancer l'éditeur depuis AJUI_Alignment

La seule méthode du composant **partagée avec l'hôte** est `_4DPopXliff` (`Project/Sources/Methods/_4DPopXliff.4dm`,
attributs `invisible` + `shared`). Elle est le `handler` du manifeste `Resources/4DPop.json` (`tools.method` = `editor`).
Son code est exactement celui que demande le README de 4DPop pour un outil compatible :

```4d
#DECLARE() : 4D.Function
return Formula(Formula from string($1))
```

`editor` et `EDITOR OPEN` **ne sont pas partagées** : l'hôte ne peut pas les appeler par leur nom. 4DPop ouvre l'éditeur
ainsi (`Classes/_strip.4dm`) : `$widget.handler.call(Null; $method).call(Null; $widget)` avec `$method` = `"editor"`.
`editor` (`#DECLARE($data : Object)`) se contente d'appeler `EDITOR OPEN`, qui lance le worker `$4DPop XLIFF Pro`
(éventuellement l'assistant au premier lancement).

AJUI_Alignment expose le même appel dans **`FlexDemo_xliffPro`** :

1. **Menu Démo > Ouvrir XLIFF Pro** (`:xliff:fd_menu_xliffPro`) — ouvre l'éditeur si le composant est chargé.
2. **On Startup** appelle `FlexDemo_xliffPro(True)`. Par défaut **l'éditeur ne s'ouvre pas tout seul** (`$autoOpenAtStartup:=False`
   dans la méthode) : FlexDemo a déjà une fenêtre au démarrage, et XLIFF Pro peut afficher un assistant la première fois.
   Pour l'ouvrir à chaque lancement du projet, passer `$autoOpenAtStartup` à `True`.
3. Si le composant « 4DPop XLIFF Pro » n'est pas dans `COMPONENT LIST` (`docs/commands-legacy/component-list.md` ; le nom est
   celui du manifeste / de `dependencies.json` et du `CFBundleName`), l'appel est ignoré au démarrage, et le menu affiche un
   message (`fd_lbl_xliffMissing`). Une erreur pendant l'appel est absorbée (`ON ERR CALL` local, `FlexDemo_xliffPro_onErr`)
   pour ne pas bloquer le démarrage. Si AJUI_Alignment est lui-même chargé comme composant, la méthode ne fait rien
   (`Structure file#Structure file(*)`, `docs/commands-legacy/structure-file.md`) ; 4D n'exécute de toute façon pas le
   On Startup d'un composant (`docs/Extensions/develop-components.md`).

La barre d'outils 4DPop (icône « Xliff Pro ») est un autre chemin, indépendant : elle apparaît si le composant 4DPop est
chargé **et** si l'option *Exécuter la méthode « Sur événement base hôte » des composants* est cochée dans les propriétés
de la structure, page Sécurité (`docs/settings/security.md` ; désactivée par défaut). XLIFF Pro n'a pas lui-même de méthode
base *On Host Database Event* : cette option sert à afficher la barre 4DPop, pas à ouvrir l'éditeur. Cette option est activée dans
`Project/Sources/settings.4DSettings` (`<general execute_host_database_event="true"/>`, clé relevée dans le projet
4DPop XLIFF Pro migré ; non documentée dans la doc 4D v21), donc elle est cochée d'office dans cette branche.

Aucun de ces lancements (menu, On Startup, barre 4DPop, `EXECUTE METHOD("_4DPopXliff")`, enchaînement `.call`) n'a été exécuté
dans 4D.

## Tests

```
AJUI_FLEX_DIR=../AJUI_flex python3 tests/run_flexdemo_tests.py
python3 tools/check_flexdemo_form.py
python3 tools/check_xlf.py          # traductions (voir Langues)
python3 tools/check_xliffpro.py     # compatibilité XLIFF Pro (statique)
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
`effectivePadding($cw)`, l'exemple 9 et 300 états aléatoires (aucune taille négative, min / max respectés). La section 11 émule `Localized string` en lisant
les **vrais** `.xlf` (`Resources/<langue>.lproj/FlexDemo.xlf`) et vérifie, dans les 5 langues : mêmes valeurs données au moteur
et mêmes rects, aucune clé ni `%n` visible dans les textes, valeurs techniques de `margin auto` conservées, noms des 9 exemples
distincts, menu de langue, clé absente (la clé s'affiche). Ces tests ne valent rien pour le comportement réel de `Localized string`
ni des références `:xliff:` dans 4D.

**Non testé** : *On Startup* (exécution, ordre avec l'ouverture de l'application), la barre de menus et le menu « Démo » déclaré dans `menus.json` (lecture du fichier par 4D, `SET MENU BAR(1)`, appel des méthodes par les entrées, raccourci Cmd/Ctrl+D), le bouton `fd_relaunch` et son raccourci, le contenu et l'acceptation de `form.4DForm` par 4D, les commandes de formulaire (`OBJECT SET VISIBLE`,
`OBJECT SET COORDINATES`), la liaison des contrôles aux propriétés de `Form`, les événements réellement reçus
(`On Data Change` des curseurs et menus), le rendu (couleurs, polices, ordre des couches), `FlexDemo` (nouveau process).
`tools/check_flexdemo_form.py` ne vérifie que la cohérence formulaire ↔ code.
Les traits minHeight / maxHeight (lignes `fd_limMin`, `fd_limMax`), les nouvelles cases et curseurs, leur disposition
et la liaison `Form.sMinH` etc. ne sont pas non plus testés dans 4D.

## Taille de la fenêtre (agrandir ET réduire)

Retour de test : la fenêtre pouvait être agrandie mais pas réduite en largeur (la hauteur était déjà correcte).
Un premier correctif a baissé la taille d'ouverture (1250 × 720) et le minimum (900 × 660) ; le symptôme en largeur
demeurait. Propriétés du formulaire (`docs/FormEditor/properties_WindowSize.md`, `properties_FormSize.md`,
`properties_JSONref.md`, `docs/FormObjects/properties_ResizingOptions.md`, `docs/FormEditor/formEditor.md`) :

| Propriété JSON | Valeur | Rôle |
|---|---|---|
| `width` / `height` | 1250 / 720 | taille du formulaire = taille d'ouverture (*Set Size*) |
| `windowSizingX` / `windowSizingY` | `variable` | fenêtre redimensionnable (`fixed` la verrouillerait) |
| `windowMinWidth` / `windowMinHeight` | 900 / 660 | limites de réduction |
| `windowMaxWidth` / `windowMaxHeight` | 32767 / 32767 | explicites (comme dans les formulaires écrits par 4D) |
| `rightMargin` / `bottomMargin` | absents | pas de *Hor / Vert margin* : ces clés font calculer les limites à partir des objets |

Dans `Methods/FlexDemo.4dm`, `Open form window("FlexDemo"; Plain form window; Horizontally centered; At the top)`
(constantes de `docs/commands-legacy/open-form-window.md`) : la doc précise que la fenêtre est redimensionnable si les
propriétés « Window Size » ne sont pas `fixed`.

**Cause (identifiée dans les sources ; le redimensionnement réel n'est pas exécutable ici).** Plusieurs objets de la
zone de démo avaient le bord droit à 1230–1240 (largeur d'ouverture 1250) avec `sizingX` `fixed` ou omis (équivalent
à *None* / stationnaire, `docs/FormObjects/properties_ResizingOptions.md`) : légendes `lbl_axMain` / `axCross` /
`axGap` / `axPad`, `hlp_legend`, ligne d'axe `fd_axMainLine`, flèche `fd_arrMain`, cadre `fd_padRect`. Un objet
immobile dont le bord droit dépasse `windowMinWidth` empêche de réduire la fenêtre jusqu'à ce minimum. La hauteur
fonctionnait déjà : les textes JSON du bas ont `sizingY: "move"`, et les objets fixes de la colonne gauche s'arrêtent
à 658, juste sous `windowMinHeight` 660. En plus, `rightMargin` / `bottomMargin` (10) étaient présents. La doc
(*formEditor.md*, options d'affichage / limites) : *Size Based on*, *Hor margin* et *Vert margin* « affect the form's
limits. When using these settings, the limits are based on the objects in the form. » *Automatic Size*
(`properties_FormSize.md`) = boîte englobante des objets + marges. Objets fixes à 1240 + marge 10 = 1250, soit la
largeur d'ouverture : on pouvait agrandir (max 32767), pas réduire, malgré `windowMinWidth` 900.

**Correctif.** *Set Size* uniquement (`width` / `height`, sans marges ni `formSizeAnchor`). Zone de démo : légendes,
ligne d'axe principale et `fd_padRect` en `sizingX: "grow"` ; flèche d'axe principale en `sizingX: "move"` ;
`fd_padRect` et ligne d'axe transversale en `sizingY: "grow"` ; flèche transversale en `sizingY: "move"`.
`fd_container` reste `grow` / `grow`. `FlexDemo_refresh` / `FlexDemo_place` relisent la taille actuelle du
conteneur (`OBJECT GET COORDINATES`) à chaque `On Resize`, dans les deux sens, et recalculent le layout et les
annotations. `tools/check_flexdemo_form.py` et `tests/run_flexdemo_tests.py` (section 9) encodent la règle : aucun
objet visible avec un bord au-delà du minimum de fenêtre ne doit rester `fixed`, et les marges sont absentes.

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
8. **Redimensionnement** : le comportement réel (agrandir puis réduire en largeur jusqu'à 900, et en hauteur jusqu'à
   660) n'est pas exécutable ici. À la taille minimale la zone de démo est étroite et certains textes (légendes, JSON)
   peuvent être tronqués. Si la fenêtre ne se réduit toujours pas en largeur, vérifier dans l'éditeur de formulaire
   l'absence de *Hor margin* / *Vert margin*, que *Size based on* n'est pas *Automatic size*, et qu'aucun objet
   visible à droite de 900 px n'est en *Fixed* horizontalement.
9. **Pointes de flèche** : caractères Unicode (► ◄ ▼ ▲), rendu dépendant de la police.
10. **Langues** : jamais exécutées dans 4D — résolution des `:xliff:clé` du formulaire, des bulles d'aide, du titre de fenêtre et
    des titres de menu, choix de la langue (système / `SET DATABASE LOCALIZATION(…; *)`), `FlexDemo_language` (`CANCEL` après
    avoir lancé un nouveau process), `Localized string` dans un composant, rendu des textes allemands et espagnols (plus longs ;
    le contrôle de longueur n'est qu'une estimation). Si les menus affichent `:xliff:fd_…`, 4D ne résout pas les références de
    `menus.json` dans ce contexte : remplacer ces titres par du texte littéral.
11. **XLIFF Pro** : l'appel `FlexDemo_xliffPro` (menu et On Startup), `COMPONENT LIST` / le nom exact « 4DPop XLIFF Pro »,
    `EXECUTE METHOD("_4DPopXliff")` sur une méthode partagée invisible, l'enchaînement `.call(Null; "editor").call(Null; {})`,
    et l'option *Sur événement base hôte* pour la barre 4DPop, n'ont pas été exécutés dans 4D.

## Constat sur AJUI_flex

`FlexEngine.layout()` appelé avec une collection d'items vide, `wrap: "wrap"` et `alignContent: "space-around"`
déclenche une division par zéro (reproduit avec mini4d). FlexDemo évite le cas (`FlexDemoState.hasVisibleItems()`,
pas d'`apply()` quand tous les items sont masqués). AJUI_flex n'a pas été modifié.
