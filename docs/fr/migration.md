# Guide de migration : AJUI_Alignment d'origine → 1.0.0 (réécriture sur AJUI_flex)

[← README](../../README.fr.md) · [English](../en/migration.md)

## Ce qui ne change pas

- Le point d'entrée public : la méthode partagée `AJUI_Flexbox_apply($flexbox : Object)`, appelée sur `On Resize`.
- Le format de définition (`4D_Flex_Alignment_PROTO.json`, `Resources/test1.json`) : `id`, `display`,
  `direction`, `wrap`, `justifyContent`, `padding*`, `items` (récursif) avec `width`, `height`, `min*`, `max*`,
  `margin*`, `order`.
- `display` différent de `"flex"` : rien ne se passe.
- Le drapeau `itemsReady` : `False` (ou absent) = remesurer les objets.
- Les valeurs par défaut historiques (voir le README) : min = taille idéale, max = taille suggérée,
  grow/shrink équitables, ni grow ni shrink en wrap, règle de `order`, axe transversal non étiré.
- Le formulaire de test `flexboxFormTest` et `launch_flexboxFormTest`.

## Ce qui change (ruptures)

| # | Changement | À faire |
|---|---|---|
| 1 | **Nécessite 4D v21 et le composant AJUI_flex.** L'original était un projet 4D 18.x (`compatibilityVersion` 1840). | Installer AJUI_flex, déclarer les deux dans `dependencies.json`. |
| 2 | **La définition n'est plus enrichie des valeurs de calcul.** L'original écrivait dans votre objet : `coord`, `paddingLeft/Top/Right/Bottom`, `maxLineWidth`, `maxLineHeight`, `totalWidth`, `totalHeight`, `itemsMinimumWidth/Height`, `itemsMaximumWidth/Height`, `wrapIsActive`, et sur chaque item `x`, `y`, `right`, `bottom`, `suggestedWidth/Height`, `bestWidth/Height`, `line`, les `min*`/`max*`/`margin*` par défaut. Seuls `itemsReady` et `_alignment` sont écrits maintenant. | Si vous lisiez ces valeurs, utilisez les rectangles rendus par `cs.alignment.Alignment.apply()` (`id`, `left`, `top`, `width`, `height` ; parents avant enfants). |
| 3 | **Les erreurs ne sont plus masquées.** L'original appelait `ON ERR CALL("error_handler")` (méthode vide) dans le process appelant, ce qui masquait aussi les erreurs de l'hôte ensuite. | Rien, sauf si vous en dépendiez. |
| 4 | **Les objets invisibles sont ignorés** (comme `display: none` en CSS) ; un conteneur imbriqué invisible masque tout son sous-arbre. L'original les plaçait quand même. | Les rendre visibles, ou accepter que le vide se referme. |
| 5 | **Les bords sont arrondis au pixel** (pas les tailles) à l'application ; les calculs restent réels. | Rien. |
| 6 | **`alignItems` et `alignContent` fonctionnent maintenant** (l'original ne les lisait nulle part dans le chemin partagé). Le défaut reste `flex-start`, et non `stretch` comme en CSS. Une définition qui contenait déjà ces clés (le fichier PROTO les liste) change de comportement. | Les retirer ou les ajuster. |
| 7 | **Lignes coupées avec `marginLeft` ≠ `marginRight`** : placement corrigé. Après une coupure, l'original avançait l'item suivant de `marginLeft` au lieu de `marginRight` (voir `tests/legacy_ref.py`). À marges égales, résultats identiques. | Rien. |
| 8 | **Conteneurs imbriqués** : un item est un conteneur imbriqué si `display` vaut `"flex"` et si `items` n'est pas vide (même règle qu'avant). Sa taille vient de `width`/`height`/`min*`/`max*`/taille idéale comme tout item, mais sa taille transversale ne descend jamais sous sa taille suggérée, et son contenu est placé dans la même passe, sans appel récursif à `AJUI_Flexbox_apply`. | Rien. |
| 9 | **Sans `id` de conteneur = toute la fenêtre** (non géré par l'original). | Rien. |
| 10 | **Méthodes internes supprimées** (jamais partagées, donc inappelables depuis un hôte) : `AJUI_Flexbox_prepareItems`, `_direction`, `_orderItems`, `_setItemRightBottom`, tous les `fb_*`, `flexbox_draw` (déjà marquée obsolète), `error_handler`, `zz_test`, `zz_template_newMethod`, `_NOTES` (déplacée dans `docs/legacy-notes.md`). | Rien. |
| 11 | **Fautes corrigées dans `4D_Flex_Alignment_PROTO.json`** (`heigh`, `maxHeigh`, `minHeigh`). Le code ne lisait jamais les clés mal orthographiées. | Utiliser `height`, `maxHeight`, `minHeight`. |

## Nouveau

`cs.alignment.Alignment` (`new`, `apply`, `refresh`, `item`), et les propriétés optionnelles `gap`, `rowGap`,
`columnGap`, `alignItems`, `alignContent`, `distribution` (conteneur) et `grow`, `shrink`, `basis`,
`alignSelf`, `margin: "auto"` / `{top; right; bottom; left}` (item). `margin: "auto"` repousse un objet de
l'autre côté de l'espace libre ; quand `margin` est un objet ou `"auto"`, `marginLeft/Top/Right/Bottom` sont
ignorées pour cet item.

## Ce qui a été vérifié, et ce qui ne l'a pas été

Vérifié (hors 4D, `tests/run_tests.py`, contre une transcription du code d'origine) : valeurs par défaut,
tri, grow/shrink `nowrap` (ligne et colonne), `wrap` en ligne, 400 cas aléatoires chacun.

**Non vérifié :** tout ce qui se passe dans 4D lui-même ; les valeurs de `justifyContent`, les directions
`*-reverse`, `wrap-reverse`, `alignItems`/`alignContent`/gap (couverts par la fixture d'AJUI_flex mesurée dans
Chrome, pas par une comparaison avec l'original) ; les conteneurs imbriqués contre l'original ; les cas de
débordement (objets plus larges que le conteneur avec `center` / `flex-end`), où CSS laisse déborder des deux
côtés alors que l'original a ses propres garde-fous.
