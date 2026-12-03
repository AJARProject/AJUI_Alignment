# Réduire l'empreinte du composant AJUI_Alignment

[← README](../../README.fr.md) · [English](../en/footprint-reduction.md)

Ce guide recense les moyens de réduire la taille du composant AJUI_Alignment une fois compilé et généré, pour ceux que cela intéresse. **Aucune de ces options n'est mise en œuvre dans ce dépôt** : le projet reste tel quel (démo, formulaires et ressources comprises). Les gains annoncés sont des **estimations** calculées à partir de la taille des fichiers, **pas des mesures faites dans 4D** ; la section 4 explique comment mesurer.

## 1. Ce qui compose AJUI_Alignment

| Bloc | Contenu | Taille |
|---|---|---|
| Runtime minimal | classes `Alignment` (4 022 o) et `AlignmentModel` (7 864 o), méthode partagée `AJUI_Flexbox_apply` (1 545 o) | **13 431 o, 325 l.** |
| Fichiers de projet | `AJUI_Alignment.4DProject`, `catalog.4DCatalog`, `settings.4DSettings` (namespace `alignment`), `folders.json`, `dependencies.json` | environ 1,6 ko |
| Démo et tests | classes `FlexDemoState` (31 400 o) et `FlexGuideState` (21 880 o) ; formulaires `FlexDemo` (44 702 o), `FlexGuide` (10 344 o), `flexboxFormTest` (82 fichiers, 48 742 o), `zz_test` ; `menus.json` ; `DatabaseMethods/onStartup` ; une vingtaine de méthodes (`FlexDemo*`, `FlexGuide*`, `AlignmentTests_*`, `launch_flexboxFormTest`…) | **189 061 o, 6 964 l.** (112 fichiers) |
| `Resources/` | 5 × `FlexDemo.xlf` (112 523 o), 5 × `FlexGuide.xlf` (96 903 o), `test1.json` (1 318 o) | **210 744 o** |
| Hors projet (jamais dans un build) | `tools/` 139 760 o, `tests/` 100 507 o, `docs/` 70 080 o, `tests_html/` | — |

Total de `AJUI_Alignment/Project/` : 120 fichiers, 204 055 o, 7 347 lignes.

Méthodes partagées : `AJUI_Flexbox_apply` (l'API historique, à conserver), `AlignmentTests_run`, `FlexDemo`, `FlexDemo_menuBar`,
`FlexGuide`. L'API réelle est constituée de `AJUI_Flexbox_apply` et de `cs.alignment.Alignment` (namespace `alignment`).
Le runtime appelle `cs.flex.FlexLayout` : AJUI_flex est une **dépendance** (`dependencies.json`), qui n'est pas incluse dans
ce composant (voir section 2). `onStartup` lance la démo ; 4D ne l'exécute pas quand le projet est chargé comme composant
(`docs/Extensions/develop-components.md` : seules On Web Connection, On Web Authentication et On Host Database Event sont utilisables).

« Runtime minimal » désigne ce dont un hôte a besoin pour utiliser le composant ; « démo » ce qui n'est utile que pour le montrer ou le tester.

## 2. Ce que dit la documentation 4D v21 (et ce qu'elle ne dit pas)

Les chemins sont ceux de la documentation 4D v21 embarquée dans l'environnement de travail (dossier `docs/`).

**Ce qu'elle dit**

- **Contenu d'un composant compilé** (`docs/Desktop/building.md`, § « Build component ») : le dossier `<destination>/Components/<Nom>.4dbase/Contents/` contient le `.4DZ` (la structure compilée), un dossier `Resources` (« any associated Resources are automatically copied into this folder ») et un `Info.plist`. Le `.4DZ` est décrit au § « Build compiled structure » comme « essentially a zipped (packed) version of the project folder ».
- **Ce que l'hôte voit** (`docs/Extensions/develop-components.md`, § « Protection of components: compilation ») : pour un composant compilé, seules les méthodes partagées, les classes et les fonctions sont visibles ; « the other project methods of the matrix project will never appear ». Elles sont masquées, mais la doc ne dit pas qu'elles sont retirées du `.4DZ`.
- **Partage des méthodes** (§ « Sharing of project methods ») : une méthode n'est appelable par l'hôte que si « Shared by components and host project » est coché (attribut `shared`).
- **Partage des classes** (§ « Sharing of classes ») : les classes ne sont exposées que si un namespace est déclaré. Une classe ou une fonction préfixée par `_` est « hidden » : elle n'apparaît plus dans la complétion, mais reste utilisable si on connaît son nom. Ce n'est donc pas un moyen de réduire la taille.
- **Formulaires** (§ « Use of forms ») : seuls les formulaires projet sont utilisables ; « inside a component, referencing a host project form using `DIALOG` or `Open form window` will throw an error » : un formulaire appelé par le composant doit appartenir au composant. À l'inverse, un hôte ouvre sans difficulté ses propres formulaires, qui s'appuient sur les classes du composant.
- **Pas de sous-composants.** « a component cannot use "sub-components" itself » (`docs/Extensions/develop-components.md`, § Basics) et, à la génération, « Any other components and/or plugins folders are not copied (a component cannot use plug-ins or other components) » (`docs/Desktop/building.md`, § Build component). **AJUI_Alignment compilé ne peut donc pas embarquer AJUI_flex** : le projet hôte doit déclarer lui-même les deux composants dans son `dependencies.json`. Le `dependencies.json` d'AJUI_Alignment n'a d'effet que quand AJUI_Alignment est ouvert comme projet (développement).
- **Dépendances** (`docs/Project/components.md`) : un composant local déclaré dans `dependencies.json` est cherché au même niveau que le dossier du projet (§ « Local components ») ; ailleurs, `environment4d.json` donne un chemin relatif (relatif à ce fichier) ou absolu (§ « Customizing component paths », « Relative paths vs absolute paths »). Pour GitHub, la release est une archive ZIP que le mainteneur compose (§ « Configuring the GitHub repository ») : son contenu est donc entièrement sous contrôle.
- **Détection composant / hôte** : `Structure file` comparé à `Structure file(*)` (`docs/commands-legacy/structure-file.md`, exemple 2 : « True if method is called from a component ») ; `COMPONENT LIST` (`docs/commands-legacy/component-list.md`) ; `Is compiled mode` (`docs/commands-legacy/is-compiled-mode.md`) ne donne que le mode compilé ou interprété.
- **Fichier d'aide à la complétion** : avec l'option « Generate syntax file for code completion when compiled » (`docs/settings/general.md`) et un namespace déclaré, un fichier JSON est créé dans `Resources/en.lproj` (`docs/Extensions/develop-components.md`, § « Code completion for compiled components »). Il s'ajoute donc aux Resources du composant.

**Ce qu'elle ne dit pas**

- **Aucun mécanisme natif pour exclure des formulaires, des méthodes ou des fichiers de `Resources/`** à la génération d'un composant n'est décrit dans la documentation embarquée. La page « Compiled structure » de `docs/Desktop/building.md` ne propose que « Build compiled structure », « Include related folders » (structure compilée) et « Build component ».
- **Pas de préprocesseur** : la documentation ne décrit pas de compilation conditionnelle. Les « compiler directives » qu'elle mentionne (`docs/Concepts/interpreted.md`) servent au typage des variables.
- **Effet de la compilation sur la taille** des formulaires et des Resources : non chiffré dans la doc. Seule indication : les Resources sont copiés tels quels à côté du `.4DZ`.
- **`buildApp.4DSettings`** : la doc embarquée y renvoie (`docs/Desktop/building.md`, § « buildApp.4DSettings » ; `docs/commands-legacy/build-application.md`) vers la page externe « 4D XML Keys BuildApplication » (doc.4d.com). **Cette page n'a pas pu être consultée** pour ce guide : on ne peut donc pas affirmer qu'aucune clé d'exclusion n'existe. À vérifier avant de conclure.
- **Build4D** (`https://github.com/4d-depot/Build4D`, cité en `docs/Desktop/building.md`) : sa page n'a pas pu être lue (contenu vide), ses options d'exclusion éventuelles sont inconnues.

## 3. Options

Elles se combinent (A puis B, par exemple). Toutes visent le même objectif : que le composant généré ne contienne que le runtime minimal d'AJUI_Alignment (`Classes/Alignment.4dm`, `Classes/AlignmentModel.4dm`, `Methods/AJUI_Flexbox_apply.4dm`, plus `AJUI_Alignment.4DProject`, `catalog.4DCatalog`, `settings.4DSettings`, `dependencies.json`).

### Option A : pas d'équivalent pour AJUI_Alignment

Il n'y a pas de fichier volumineux isolé dans `Resources/` : les 210 744 o sont des `FlexDemo.xlf` et `FlexGuide.xlf` référencés par les formulaires de démo (`:xliff:`), plus `test1.json` (1 318 o). Les sortir seuls casserait les formulaires de démo : cela relève de l'option B. (Dans AJUI_flex, l'option A porte sur une fixture de 4,47 Mo ; voir son guide « Réduire l'empreinte ».)

### Option B : un projet hôte de démo séparé

- **Principe** : le composant ne contient que le runtime ; la démo, les formulaires associés, les `.xlf` et les tests vivent dans un **second projet 4D** (hôte) qui dépend du composant. Le composant n'embarque alors rien de la démo, sans aucune clé de build spécifique, et la démo reste complète quand l'hôte est lancé seul. Les formulaires de l'hôte utilisent les classes du composant par son namespace (`docs/Extensions/develop-components.md`, § « Sharing of classes » ; « Use of forms »).
- **Public** : mainteneurs qui veulent une séparation durable, sans dépendre d'une fonction de génération.
- **Étapes**
  1. Créer un projet 4D hôte de démo, par exemple `AJUI_Alignment_demo/` (dépôt voisin ou dossier `demo/`).
  2. Y déplacer : les formulaires `FlexDemo`, `FlexGuide`, `flexboxFormTest`, `zz_test` ; les classes `FlexDemoState` et `FlexGuideState` ; `menus.json` ; `DatabaseMethods/onStartup` ; les méthodes `FlexDemo*`, `FlexGuide*`, `AlignmentTests_*`, `launch_flexboxFormTest`, `zz_testUpdateGUI_Info` ; tous les `.xlf` et `test1.json` ; les feuilles de style si utilisées par ces formulaires.
  3. Dans le projet de démo, déclarer **les deux composants** dans `Project/Sources/dependencies.json` : `{"dependencies": {"AJUI_Alignment": {}, "AJUI_flex": {}}}` (et, pour le développement des traductions, `4DPop XLIFF Pro` comme aujourd'hui). Ils sont cherchés au même niveau que le projet (`docs/Project/components.md`, § « Local components ») ou via `environment4d.json` (chemins relatifs). AJUI_Alignment ne pouvant pas embarquer AJUI_flex (pas de sous-composants), les deux sont déclarés côté hôte.
  4. Dans `AJUI_Alignment`, retirer `4DPop XLIFF Pro` de `dependencies.json` (dépendance de développement déjà signalée dans le CHANGELOG) et garder `AJUI_flex`.
  5. Mettre à jour les chemins de `tests/` et `tools/` : `run_flexdemo_tests.py`, `run_flexguide_tests.py`, `run_tests.py`, `check_*.py`, `gen_*.py` visent `AJUI_Alignment/Project/Sources/...` et `AJUI_Alignment/Resources/...`.
  6. Mettre à jour `README*` et `docs/fr/flexdemo.md`, `docs/fr/flexguide.md` : `FlexDemo` et `FlexGuide` ne sont plus des méthodes partagées du composant.
- **Gain estimé** (somme de tailles de fichiers, **estimation, pas une mesure 4D**) : `AJUI_Alignment/Project/` de 204 055 o à environ 15 ko (−93 %) ; `Resources/` de 210 744 o à 0 (−100 %).
- **Risques** : `FlexDemo`, `FlexDemo_menuBar`, `FlexGuide` et `AlignmentTests_run` cessent d'être partagées par le composant (changement d'API, à signaler). `AJUI_Flexbox_apply` et `cs.alignment.Alignment` doivent rester dans le composant. Les chemins des outils et des tests sont à réécrire. Les préférences de langue (`AJUI_Alignment/FlexGuide.json`) et `SET DATABASE LOCALIZATION` s'appliquent alors à la base hôte de démo.
- **Testable hors 4D** : les suites mini4d et les vérificateurs après correction des chemins. **Pas testable sans 4D** : le chargement du composant par le projet de démo (`dependencies.json` / `environment4d.json`), l'ouverture des formulaires déplacés, `Localized string` dans l'hôte.

### Option C : script de build à liste blanche

- **Principe** : comme la doc embarquée ne décrit aucune exclusion à la génération, un petit script (par exemple `tools/build_lean.py`, à écrire) recopie dans un dossier de sortie **uniquement** les fichiers listés ; ce dossier est ensuite ouvert dans 4D, compilé (`docs/Desktop/building.md`, § « Build component ») ou compressé en ZIP pour une release GitHub (`docs/Project/components.md`, § « Configuring the GitHub repository »). Le dépôt garde son arborescence actuelle.
- **Public** : mainteneurs qui veulent garder un seul projet source, ou qui publient par release GitHub.
- **Étapes**
  1. Écrire le script : Liste blanche : `AJUI_Alignment/Project/AJUI_Alignment.4DProject`, `catalog.4DCatalog`, `settings.4DSettings`, `Classes/Alignment.4dm`, `Classes/AlignmentModel.4dm`, `Methods/AJUI_Flexbox_apply.4dm`, et un `dependencies.json` réduit à `AJUI_flex` (sans `4DPop XLIFF Pro`). Ni `menus.json` ni `onStartup`.
  2. Y ajouter une vérification : un test Python qui vérifie qu'aucune référence à `FlexDemo`, `FlexGuide`, `AlignmentTests` ou `menus` ne subsiste dans les fichiers copiés.
  3. Exécuter le script, ouvrir le dossier produit dans 4D, compiler et générer le composant (section 4 ci-dessous), ou zipper le dossier pour la release.
  4. Documenter la commande dans le README (étape de publication).
- **Gain estimé** (**estimation, pas une mesure 4D**) : même effet sur le composant livré que l'option B (`Project/` d'environ 15 ko, `Resources/` vide).
- **Risques** : le projet livré est une copie dérivée : elle doit être régénérée à chaque modification ; elle n'est pas exécutée par les tests mini4d, qui travaillent sur le projet complet ; si la liste blanche oublie un fichier (par exemple `FlexLayout_formObjects` pour AJUI_flex), le composant ne compile pas ou échoue à l'exécution.
- **Testable hors 4D** : la liste de fichiers copiés et l'absence de références à la démo. **Pas testable sans 4D** : la compilation et le chargement du composant généré.
- Variante : si la page externe « 4D XML Keys BuildApplication » ou Build4D offrent une exclusion (voir section 2, non vérifié), elle remplacerait le script.

### Option D : garde-fous à l'exécution (complément)

- **Principe** : ne pas démarrer la démo quand le code s'exécute comme composant, avec `Structure file#Structure file(*)` (`docs/commands-legacy/structure-file.md`, exemple 2) ou en testant la présence du composant avec `COMPONENT LIST` (`docs/commands-legacy/component-list.md`).
- **Public** : ceux qui gardent la démo dans le composant et veulent seulement éviter les effets de bord (démarrage automatique, menus).
- **Étapes** : en tête des méthodes de démarrage, retourner immédiatement si `Structure file#Structure file(*)` est vrai.
- **Gain estimé** : **aucun** sur la taille (le code reste dans le `.4DZ`).
- **Risques** : faux sentiment d'optimisation. Dans AJUI_Alignment, `onStartup` n'est de toute façon pas exécutée dans un composant (voir section 1).
- **Testable hors 4D** : non (commandes de structure non émulées par mini4d). **Pas testable sans 4D** : le résultat de `Structure file` dans un hôte et dans un composant.

## 4. Mesurer la taille réelle

Les chiffres ci-dessus sont des sommes de tailles de fichiers sources. Pour obtenir la taille réelle d'une variante :

1. Dans 4D, ouvrir le projet du composant (ou la copie produite par l'option C) et le compiler (`docs/Project/compiler.md`).
2. Menu de génération d'application (`docs/Desktop/building.md`), onglet « Compiled structure » : cocher **Build component**, nommer le composant, choisir le dossier de destination. La commande `BUILD APPLICATION` (`docs/commands-legacy/build-application.md`) permet de le faire par programme avec un fichier `buildApp.4DSettings`.
3. Relever, dans `<destination>/Components/AJUI_Alignment.4dbase/Contents/` : la taille du fichier **`AJUI_Alignment.4DZ`**, celle du dossier **`Resources/`** (voir aussi le fichier d'aide à la complétion éventuel dans `Resources/en.lproj`, section 2), et celle de l'`Info.plist`.
4. Refaire la mesure pour chaque variante (état actuel, option A, B, C) et comparer le total `.4DZ` + `Resources/`.
5. Inscrire les valeurs mesurées ici, en remplaçant les estimations.

Les chiffres mesurés dépendent de la version de 4D, du mode de compression du `.4dz` (`UseStandardZipFormat`, `docs/Desktop/building.md`) et de la plate-forme : les noter avec la version de 4D utilisée.

## 5. Sources et limites

- Chiffres : tailles et nombres de lignes des fichiers du dépôt à la date de rédaction (branche `feat/flexguide-language-memory`), sans compilation.
- Documentation 4D v21 embarquée : chemins cités section par section ci-dessus.
- Non consulté : la page externe **« 4D XML Keys BuildApplication »** (doc.4d.com) et le contenu de **Build4D**. Une clé d'exclusion de fichiers pourrait y exister.
- Rien de ce guide n'a été exécuté dans 4D. Aucune des options n'est implémentée dans ce dépôt.
