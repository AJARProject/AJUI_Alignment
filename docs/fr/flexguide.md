# FlexGuide — guide interactif des propriétés flexbox d'AJUI_flex

`FlexGuide` est un formulaire pédagogique (`Project/Sources/Forms/FlexGuide`) qui montre, une propriété à la fois, ce que
fait chaque propriété flexbox **réellement implémentée** par AJUI_flex. Il suit la structure du guide CSS-Tricks
« A Complete Guide to CSS Flexbox » (<https://css-tricks.com/snippets/css/a-guide-to-flexbox/>) : d'abord les propriétés du
**conteneur** (parent), puis celles des **items** (enfants), puis des **cas pratiques**. Les textes sont des reformulations
en français (puis en anglais, italien, allemand, espagnol) : aucun texte ni image du guide n'est repris.
Il complète `FlexDemo` (docs/fr/flexdemo.md), qui est un banc d'essai libre où tout se règle à la main.

## Lancer le guide

- Menu **Démo > Guide Flexbox** (mode Application : *Exécution › Tester l'application*), ou la méthode projet partagée
  `FlexGuide` (même schéma que `FlexDemo` : nouveau process, fenêtre redimensionnable 1100 × 640, minimum 900 × 600).
- Dans la fenêtre : le menu **Thème** (ou les boutons ◄ ► ) choisit la propriété ; le menu **Valeur** change la valeur et
  AJUI_flex recalcule la mise en page. Le menu **Langue** (juste sous Valeur) propose les cinq langues, chacune nommée
  dans sa langue (Français, English, Italiano, Deutsch, Español) ; la valeur initiale est la **dernière langue choisie** (voir « Langue mémorisée »), à défaut la langue courante
  (`Get database localization(Current localization)`, puis `Form.setLanguage`, docs/commands-legacy/get-database-localization.md).
  Choisir une autre langue appelle `FlexGuide_language` : `SET DATABASE LOCALIZATION(code; *)` (le `*` limite le changement
  à ce composant, docs/commands-legacy/set-database-localization.md), puis une nouvelle fenêtre FlexGuide s'ouvre et
  l'ancienne se ferme (`CANCEL`). La commande ne traduit pas un formulaire déjà chargé, d'où la réouverture. Le thème et
  la valeur en cours ne sont pas conservés (nouvelle instance de `cs.FlexGuideState` ; les conserver serait possible, non fait). Il n'y a pas d'entrée « Langue »
  dans la barre de menus (menu Démo uniquement) : le choix se fait dans le formulaire.
  À droite, le conteneur gris contient des blocs colorés numérotés ; sous lui, `style : {…}` est le style passé à
  `cs.flex.FlexLayout.new(…)` et la ligne suivante le descripteur de l'item modifié (cadre rose). À gauche : l'équivalent
  CSS, ce que la valeur modifie, l'explication et le statut dans AJUI_flex.
- La zone de démonstration suit la fenêtre dans les deux sens (agrandir **et** réduire) : redimensionnez pour voir wrap,
  grow, shrink, space-between… réagir.

### Langue mémorisée

Le choix du menu **Langue** est écrit dans un fichier JSON et réutilisé à la prochaine ouverture, y compris dans une
session 4D suivante.

- Fichier : `<dossier des préférences utilisateur>/AJUI_Alignment/FlexGuide.json`, contenu `{"language":"de"}`.
  `fk user preferences folder` = « 4D folder that stores user preference files within the user home folder »
  (docs/commands/folder.md). Selon la même page, depuis un composant la commande sans `*` renvoie toujours un objet Null et
  le `*` donne le dossier de la base hôte ; la doc ne dit rien du `*` quand le code s'exécute dans la base elle-même.
  `FlexGuide_prefsFile` essaie donc `Folder(fk user preferences folder)` d'abord, puis `Folder(fk user preferences folder; *)`
  si le résultat est Null : le même code fonctionne en projet ouvert directement et en composant. Le dossier parent est créé
  par `.create()` (docs/API/FolderClass.md), le fichier par `.setText()` (UTF-8 sans BOM, docs/API/FileClass.md).
- Lecture (`FlexGuide_prefsRead`) : `exists`, `getText()`, `JSON Parse`, sous `Try` (docs/Concepts/error-handling.md) : aucune
  boîte d'erreur ; fichier absent, illisible ou JSON invalide = `Null`.
- Validation (`FlexGuideState.resolveLanguage`, pure) : langue mémorisée si c'est fr / en / it / de / es (casse ignorée) ;
  sinon langue de 4D (`Get database localization(Current localization)`) si elle en fait partie ; sinon `fr`.
- Application (`FlexGuide`, dans le nouveau process) : avant `Open form window`, `SET DATABASE LOCALIZATION(code; *)` si le
  code retenu diffère de la langue courante, pour que le formulaire se charge déjà traduit. **Effet de bord** : cette
  commande vaut pour toute la base (tous les process), donc ouvrir FlexGuide ramène aussi FlexDemo à la langue mémorisée du
  guide ; FlexDemo ne mémorise rien.
- Écriture (`FlexGuide_language`) : à chaque changement dans le menu, avant la réouverture ; erreurs d'écriture ignorées
  (`Try`) : la langue vaut alors pour la session seulement. Pour oublier le choix : supprimer `FlexGuide.json`.

## 1. Inventaire des fonctionnalités d'AJUI_flex (par rapport au guide CSS-Tricks)

Sources : AJUI_flex 0.2.0, `Project/Sources/Classes/FlexEngine.4dm` (« E ») et `FlexLayout.4dm` (« L ») ; docs
`docs/en/properties.md` (« P ») et `docs/en/limitations.md` (« Lim »). Le moteur applique l'algorithme CSS Flexbox Level 1 ;
il est vérifié contre Google Chrome par 2342 cas (AJUI_flex `docs/en/testing.md`) avec *mini4d*, pas encore dans 4D même
(AJUI_flex README, « Status »).

| Propriété (guide CSS-Tricks) | Statut | Nom AJUI_flex / valeurs | Source (fichier:ligne) | Thème de FlexGuide |
|---|---|---|---|---|
| `display: flex` / `inline-flex` | **absent** (sans objet) | le conteneur est l'objet nommé passé à `FlexLayout.new` ; `style` + `children` = conteneur imbriqué | L 24–34, 37–62 ; P « Item » (`style`, `children`) | — (voir « imbrication ») |
| `flex-direction` | implémenté | `direction` : `row`, `row-reverse`, `column`, `column-reverse` | E 80–81, 51–53 ; P | direction |
| `flex-wrap` | implémenté | `wrap` : `nowrap`, `wrap`, `wrap-reverse` | E 82–83, 51 ; P | wrap |
| `flex-flow` (raccourci) | **absent** (se règle avec `direction` + `wrap`) | — | P (aucun raccourci) | — |
| `justify-content` | implémenté | `justifyContent` : `flex-start`, `flex-end`, `center`, `space-between`, `space-around`, `space-evenly` | E 133, 553–582, 652–682 ; P | justifyContent |
| `align-items` | **partiel** | `alignItems` : `stretch`, `flex-start`, `flex-end`, `center` ; `baseline` accepté mais traité comme `flex-start` | E 200–204, 583–615 (613 : « baseline (approximé en flex-start) ») ; P note ¹ ; Lim | alignItems (sans `baseline`) |
| `align-content` | implémenté | `alignContent` : `stretch` (défaut, = `normal`), `flex-start`, `flex-end`, `center`, `space-between`, `space-around`, `space-evenly` | E 172, 617–650, 693–695 ; P | alignContent |
| `gap`, `row-gap`, `column-gap` | implémenté | `gap`, `rowGap`, `columnGap` : px ou `"NN%"` (rowGap / columnGap prennent le pas sur gap) | E 86–92, 698–699 ; P | gap, rowGap / columnGap |
| `place-items`, `place-content`, `place-self` | **absent** | — | P (non listés) | — |
| `order` | implémenté | `order` : entier, tri stable | E 198, 754–768 ; P | order |
| `flex-grow` | implémenté | `grow` : nombre >= 0 (défaut 0) | E 198, 455–543 (§9.7) ; P | grow |
| `flex-shrink` | implémenté | `shrink` : nombre >= 0 (défaut 1), pondéré par la base | E 199, 455–543 ; P | shrink |
| `flex-basis` | implémenté | `basis` : px, `"NN%"`, `"auto"` (= width / height) ; `content` absent | E 307–318 ; P ; Lim | basis |
| `flex` (raccourci) | **absent** (se règle avec `grow` + `shrink` + `basis`) | — | P (aucun raccourci) | — |
| `align-self` | **partiel** | `alignSelf` : `auto`, `stretch`, `flex-start`, `flex-end`, `center` ; `baseline` traité comme `flex-start` | E 200–204 ; P note ¹ | alignSelf (sans `baseline`) |
| `margin` (dont `auto`) — « Flexbox tricks » du guide | implémenté | `margin` : px, `"NN%"`, `"auto"`, ou objet `{top; right; bottom; left}` ; marges auto des deux axes | E 213, 738–752, 583–615 ; P « Auto margins » | margin, cas barre d'outils |
| `min-width`, `max-width`, `min-height`, `max-height` | implémenté (défaut minWidth/minHeight = 0, pas `auto`) | `minWidth`, `maxWidth`, `minHeight`, `maxHeight` : px, `"NN%"` ; `"auto"` pour minWidth / minHeight | E 214–217, 233–260 ; P note ² ; Lim | min / max |
| `padding` (du conteneur) | implémenté | `padding` : px, `"NN%"` (de la largeur du conteneur), ou objet `{top; right; bottom; left}` | E 84, 700, 730–736 ; P « Percentages » | padding |
| `width` / `height` des items | implémenté | `width`, `height` : nombre (taille naturelle, étirable) ou `"NN%"` (définie) | E 704–722 ; L 130–131 ; P | (utilisés par tous les items) |
| Conteneurs imbriqués | implémenté | item avec `children` + `style` | E 37–63, 55 ; L 8–15, 37–62 ; P | cas « imbrication » |
| Direction « agnostique » (axe principal / transversal) | implémenté | repères et sens affichés dans les textes | E 80–92 | direction, alignItems |

Propriétés listées dans `docs/en/limitations.md` comme non prises en charge : `flex-basis: content`, mots-clés logiques
(`start` / `end`), `writing-mode`, `aspect-ratio`, enfants `position: absolute`, `visibility: collapse`. Ces points ne
figurent pas dans le guide interactif.

## 2. Thèmes de FlexGuide (un seul formulaire, 20 thèmes)

Un seul formulaire plutôt que plusieurs : le contenu change selon le thème (menu **Thème**), ce qui évite de dupliquer
la fenêtre, la barre d'outils et les règles de redimensionnement. Chaque thème a un style de conteneur, de 1 à 8 items
colorés, une liste de valeurs et un texte explicatif (clé XLIFF `fg_x_<id>`).

| # | Thème | Ce que montre la valeur choisie | Valeurs proposées |
|---|---|---|---|
| 1 | `direction` | sens de l'axe principal (items numérotés 1 à 5) | row, row-reverse, column, column-reverse |
| 2 | `wrap` | une ligne (items qui rétrécissent) ou plusieurs lignes ; wrap-reverse inverse les lignes | nowrap, wrap, wrap-reverse |
| 3 | `justifyContent` | répartition de l'espace libre sur l'axe principal | 6 valeurs |
| 4 | `alignItems` | placement sur l'axe transversal (hauteurs 40 / 80 / 60 / 110) | stretch, flex-start, flex-end, center |
| 5 | `alignContent` | répartition des lignes (wrap, 8 items) | 7 valeurs |
| 6 | `gap` | espace entre items et entre lignes | 0, 8, 20, 40 |
| 7 | `rowGap / columnGap` | espaces distincts | gap 20, rowGap 30, columnGap 30, rowGap 10 + columnGap 40 |
| 8 | `padding` | marge intérieure | 0, 10, 30, 5 %, objet par côté |
| 9 | `order` | position de l'item 1 | 0, 1, 3, -1 |
| 10 | `grow` | part d'espace libre de l'item 2 (items 1 et 3 à grow 1) | 0, 1, 2, 3 |
| 11 | `shrink` | rétrécissement de l'item 3 (5 items de 200 px) | 1, 0, 2, 4 |
| 12 | `basis` | taille de départ de l'item 2 | auto, 60, 200, 320, 40 % |
| 13 | `alignSelf` | placement de l'item 2 seul | auto, flex-start, flex-end, center, stretch |
| 14 | `margin` | marges de l'item 2 (dont auto : pousser, centrer) | 0, 20, left / right / top / left+right / top+bottom auto |
| 15 | `min / max` | bornes de taille de l'item 2 (4 items qui grandissent) | —, maxWidth 80 / 15 %, minWidth 260, maxHeight 60, minHeight 200 |
| 16 | Cas : centrage | `justifyContent` + `alignItems` à `center` | 4 combinaisons |
| 17 | Cas : barre d'outils | `margin-left: auto` pousse les items 4 et 5 à droite | —, margin-left auto, margin-left 40 |
| 18 | Cas : colonnes | barre latérale + contenu `grow 1` + colonne ; direction | row, column, row-reverse |
| 19 | Cas : grille de cartes | wrap + gap + padding, `justifyContent` | 4 valeurs ; redimensionner la fenêtre |
| 20 | Cas : imbrication | un groupe `fg_nested` (items 3 à 5) est lui-même un conteneur ; sa direction change | column, row, column-reverse |

Le test `tests/run_flexguide_tests.py` vérifie, avec le **vrai** `FlexEngine` / `FlexLayout`, que chacune des 89 valeurs
produit l'effet annoncé (positions, tailles, ordre) et que toutes restent dans le conteneur à trois tailles de fenêtre.

## 3. Non implémenté dans AJUI_flex (volontairement absent du guide interactif)

| Fonction CSS | État dans AJUI_flex | Contournement |
|---|---|---|
| `display: flex` / `inline-flex` | sans objet : le conteneur est un objet de formulaire | `FlexLayout.new("monConteneur"; …)` ; conteneur imbriqué : `style` + `children` |
| `flex-flow`, `flex` (raccourcis) | absents | `direction` + `wrap` ; `grow` + `shrink` + `basis` |
| `place-items`, `place-content`, `place-self` | absents | `alignItems` / `justifyContent` / `alignSelf` |
| `align-items` / `align-self: baseline` | accepté mais = `flex-start` (4D n'expose pas la ligne de base du texte) | `flex-start` |
| `flex-basis: content` | absent | `"auto"` ou une taille |
| mots-clés logiques `start` / `end`, `writing-mode` | absents | valeurs physiques |
| `aspect-ratio` | absent | calculer width / height |
| enfants `position: absolute`, `visibility: collapse` | absents | masquer l'objet (`OBJECT SET VISIBLE`) : un objet invisible est ignoré, comme `display: none` |
| `minWidth` / `minHeight` par défaut `auto` | le défaut d'AJUI_flex est **0** (compatibilité 0.1.0) ; `"auto"` est possible par item | `minWidth: "auto"` ou `shrink: 0` |

Autres limites d'AJUI_flex qui concernent ce guide (docs/en/limitations.md) : la mise en page est recalculée à l'appel
d'`apply()` (ici : *On Load*, *On Resize* et après chaque contrôle), pas en continu ; la taille naturelle d'un item est sa
*best size* 4D (le guide fixe `width` / `height` dans chaque descripteur) ; les bords sont arrondis au pixel.

## 4. Fichiers

| Fichier | Rôle |
|---|---|
| `Forms/FlexGuide/form.4DForm` (généré par `tools/gen_flexguide_form.py`) | 29 objets : colonne de gauche à position fixe, `fg_container` (grow / grow), 8 items, `fg_nested`, cadre `fg_selFrame`, textes JSON (grow / move) |
| `Forms/FlexGuide/method.4dm` | On Load / On Resize → `FlexGuide_refresh` |
| `Classes/FlexGuideState.4dm` | état et logique pure : thèmes, valeurs, `containerStyle()`, `layoutItems()`, `labels()` |
| `Methods/FlexGuide.4dm` (partagée), `FlexGuide_refresh`, `FlexGuide_onControl`, `FlexGuide_language`, `FlexGuide_prefsFile`, `FlexGuide_prefsRead`, `FlexGuide_prefsWrite` | lancement, mise en page, contrôles, changement de langue |
| `Resources/<fr,en,it,de,es>.lproj/FlexGuide.xlf` | 51 chaînes × 5 langues (catalogue `tools/flexguide_strings.py`, généré par `tools/gen_xlf.py`) |
| `tools/check_flexguide.py`, `tests/run_flexguide_tests.py` | vérificateur statique (formulaire, liaisons, traductions) et tests mini4d |

Redimensionnement : mêmes règles que FlexDemo après la correction du bug de largeur (docs/fr/flexdemo.md, « Taille de la
fenêtre ») : *Set Size* uniquement (`width` / `height`, pas de `rightMargin` / `bottomMargin`), tout objet visible dont le
bord dépasse `windowMinWidth` / `windowMinHeight` est `grow` ou `move`. `tools/check_flexguide.py` encode la règle.

## 5. Vérifications

```sh
python3 tools/gen_flexguide_form.py && python3 tools/gen_xlf.py     # régénérer
python3 tools/check_flexguide.py                                    # formulaire, liaisons, traductions
export AJUI_FLEX_DIR=/chemin/vers/AJUI_flex PYTHONPATH=$AJUI_FLEX_DIR/tests
python3 tests/run_flexguide_tests.py                                # 1923 contrôles (mini4d, vrai FlexEngine)
python3 tests/run_flexdemo_tests.py && python3 tests/run_tests.py   # inchangés : 2771 contrôles ; 822/822
```

**Non testé dans 4D** : le chargement de `form.4DForm` (propriétés JSON, liaisons des menus déroulants à des objets
`{values; index}`, rendu des blocs et des textes multilignes), le rendu réel et le redimensionnement, la barre de menus et
l'entrée « Guide Flexbox », `FlexGuide` (nouveau process, `DIALOG`), la résolution des `:xliff:` et de `Localized string`
dans les cinq langues, `FlexGuide_language` (`SET DATABASE LOCALIZATION`, `CANCEL`), le remplacement du contenu du menu
des valeurs lors d'un changement de thème, les **E/S de la langue mémorisée** (`Folder`, `getText`, `setText`, `Try`, `JSON Parse` ; seule la validation pure est testée), l'emplacement réel du fichier, le comportement de `Folder(fk user preferences folder)` sans `*` dans la base et avec `*` en composant, et `OB Keys` (commande 4D documentée, `docs/commands-legacy/ob-keys.md`,
ajoutée à mini4d par le test). Ni AJUI_flex 0.2.0 ni ce composant n'ont été exécutés dans 4D.

### Test manuel (dans 4D)

1. Ouvrir `AJUI_Alignment.4DProject`, lancer *Exécution › Tester l'application*, menu **Démo > Guide Flexbox**.
2. Vérifier : fenêtre « AJUI_Alignment — FlexGuide » (1100 × 640), thème `direction`, valeur `row` : cinq blocs 1 à 5 en ligne
   dans le conteneur gris ; sous le conteneur : `style : {…}` et `fg_item_1 : {…}`.
3. Menu **Valeur** : `column`, `row-reverse`… les blocs se replacent. Menu **Thème** puis ► : thèmes 2 à 20, valeur de départ
   et explication qui changent ; le cadre rose entoure l'item modifié (grow, margin…) ; ◄ depuis le thème 1 mène au 20.
4. Thème `wrap` + `wrap`, puis **réduire** la fenêtre en largeur jusqu'à 900 px (pas plus bas) et la **réagrandir** : le
   conteneur et les blocs suivent dans les deux sens, plus de lignes quand la fenêtre est étroite. Même chose en hauteur
   (minimum 600).
5. Thème `justifyContent` : parcourir les 6 valeurs ; `space-between` colle le premier et le dernier bloc aux bords.
6. Langue mémorisée : choisir Deutsch, fermer le guide, **quitter 4D**, relancer, rouvrir le guide : il s'ouvre directement en
   allemand, le menu affiche Deutsch. Ouvrir `FlexGuide.json` (dossier des préférences utilisateur, sous-dossier
   `AJUI_Alignment`) : `{"language":"de"}`. Remplacer le contenu par `pas du json`, puis `{"language":"xx"}`, puis supprimer le
   fichier : à chaque fois le guide s'ouvre dans la langue de 4D (ou en français), sans erreur. Signaler le chemin réel.
7. Dans le formulaire, le menu **Langue** est juste sous **Valeur** (pas en bas du panneau). Il affiche la langue
   courante. Choisir English, puis Italiano, Deutsch, Español : la fenêtre se rouvre traduite (titres, boutons,
   explications) ; le JSON et les noms de propriétés restent inchangés ; le guide revient au thème 1 (l'état n'est pas
   conservé). Signaler tout texte tronqué, toute clé `fg_…` affichée, ou un chevauchement avec Thème / Valeur.
