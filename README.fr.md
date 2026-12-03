# AJUI_Alignment

[English](README.md) · **Français**

Composant 4D qui aligne les objets d'un formulaire 4D comme le fait le flexbox CSS. On décrit un conteneur
et ses items dans un objet (`display`, `direction`, `wrap`, `justifyContent`, `padding`, `margin`, `width`,
`minWidth`, `maxWidth`, `items` imbriqués…) ; AJUI_Alignment déplace et redimensionne les objets du
formulaire, en général sur `On Resize`.

Depuis la version 1.0.0, le calcul de la mise en page est fait par
**[AJUI_flex](https://github.com/minzirillo/AJUI_flex)** (implémentation de l'algorithme CSS Flexible Box
du W3C en 4D pur). AJUI_Alignment conserve le format de définition d'origine et la méthode publique
`AJUI_Flexbox_apply`, et ajoute une petite API de classes.

> **État.** La couche de traduction est testée hors 4D (voir [Tests](#tests)). Elle n'a **pas encore été
> exécutée dans 4D**, pas plus qu'AJUI_flex 0.2.0 dont elle dépend. Voir [Compatibilité](#compatibilité).

## Prérequis

- 4D v21, mode projet.
- Le composant [AJUI_flex](https://github.com/minzirillo/AJUI_flex) (≥ 0.2.0).

## Installation

Le dépôt contient le composant dans le dossier `AJUI_Alignment/` (`Project/`, `Resources/`).

1. Placer le dossier du composant `AJUI_Alignment` et le dépôt `AJUI_flex` à côté du dossier du projet hôte :
   ```
   MonApp/
     Project/
   AJUI_Alignment/
     Project/
   AJUI_flex/
     Project/
   ```
2. Dans `Project/Sources/dependencies.json` de l'hôte :
   ```json
   { "dependencies": { "AJUI_Alignment": {}, "AJUI_flex": {} } }
   ```
   (Le `dependencies.json` du composant déclare aussi `AJUI_flex` ; le déclarer également dans l'hôte est
   le choix prudent avec des composants locaux.)
3. Redémarrer le projet hôte.

Quand AJUI_flex aura une release GitHub, on pourra le déclarer ainsi :
`"AJUI_flex": { "github": "minzirillo/AJUI_flex", "version": "^0.2.0" }`
(doc 4D, *Composants → Composants stockés sur GitHub*).

## Utilisation

### Méthode historique (signature inchangée)

```4d
// Méthode formulaire
Case of 
	: (Form event code=On Load)
		Form.flexbox:=JSON Parse(Document to text(Get 4D folder(Current resources folder; *)+"test1.json"; "UTF-8"))
		AJUI_Flexbox_apply(Form.flexbox)
	: (Form event code=On Resize)
		AJUI_Flexbox_apply(Form.flexbox)
End case 
```

Le premier appel mesure les objets et mémorise le calcul dans `Form.flexbox._alignment`. Les appels suivants
ne relisent que la taille du conteneur. Pour forcer une nouvelle mesure (libellé modifié) :
`Form.flexbox.itemsReady:=False`, comme avant.

### API de classes (nouveau)

```4d
Form.align:=cs.alignment.Alignment.new(Form.flexbox)   // mesure les objets
Form.align.apply()                                     // rend la liste à plat des rectangles
Form.align.item("item_3").grow:=1                      // ajuster un item (descripteur AJUI_flex)
Form.align.refresh()                                   // remesurer (annule les ajustements item())
```

## Format de définition

Voir `4D_Flex_Alignment_PROTO.json` et `AJUI_Alignment/Resources/test1.json`. `display` doit valoir `"flex"` ;
toute autre valeur (`"absolute"` compris) laisse les objets en place, comme avant.

| Conteneur | Valeurs | Défaut |
|---|---|---|
| `id` | nom de l'objet conteneur | (toute la fenêtre) |
| `display` | `flex` | aucun : rien ne se passe |
| `direction` | `row`, `row-reverse`, `column`, `column-reverse` | `row` |
| `wrap` | `nowrap`, `wrap`, `wrap-reverse` | `nowrap` |
| `justifyContent` | `flex-start`, `flex-end`, `center`, `space-between`, `space-around`, `space-evenly` | `flex-start` |
| `alignItems` *(nouveau)* | `flex-start`, `flex-end`, `center`, `stretch` | `flex-start` |
| `alignContent` *(nouveau)* | `flex-start`, `flex-end`, `center`, `stretch`, `space-between`, `space-around`, `space-evenly` | `flex-start` |
| `padding`, `paddingLeft/Top/Right/Bottom` | pixels | 0 |
| `gap`, `rowGap`, `columnGap` *(nouveau)* | pixels | 0 |
| `distribution` *(nouveau)* | `equal` (historique), `css` | `equal` |
| `items` | collection d'items (récursif) | |

| Item | Sens | Défaut |
|---|---|---|
| `id` | nom de l'objet | obligatoire |
| `width`, `height` | taille suggérée | `minWidth`/`minHeight` |
| `minWidth`, `minHeight` | | taille idéale de l'objet (`OBJECT GET BEST SIZE`), sinon sa taille actuelle |
| `maxWidth`, `maxHeight` | | la taille suggérée (l'objet ne grandit pas) |
| `margin`, `marginLeft/Top/Right/Bottom` | pixels | 0 |
| `order` | règle historique : `order*10-1` contre `(position+1)*10` | position |
| `display`, `direction`, `wrap`, … + `items` | conteneur imbriqué | |
| `grow`, `shrink`, `basis`, `alignSelf` *(nouveau)* | transmis à AJUI_flex | calculés (voir ci-dessous) |

Comment le comportement historique est conservé au-dessus du flexbox CSS :

- En `nowrap`, un objet grandit (jusqu'à `maxWidth`) et rétrécit (jusqu'à `minWidth`) de la **même quantité**
  que les autres, et non proportionnellement à sa taille (`distribution: "equal"`). `distribution: "css"`
  applique le rétrécissement proportionnel de CSS.
- En mode `wrap`, les objets ne grandissent ni ne rétrécissent : les lignes sont coupées sur les tailles
  suggérées seulement.
- L'axe transversal n'est ni étiré ni centré par défaut (`alignItems: "flex-start"`), contrairement à CSS
  (`stretch`).
- Les objets sans taille idéale (rectangles…) utilisent leur taille actuelle.

Voir le [guide de migration](docs/fr/migration.md) pour ce qui a changé.

Pour alléger le composant généré, voir [Réduire l'empreinte](docs/fr/reduire-empreinte.md) (guide seulement, rien d'implémenté).

## Tests

```sh
git clone https://github.com/minzirillo/AJUI_flex ../AJUI_flex     # ou définir AJUI_FLEX_DIR
python3 tests/run_tests.py
```

`tests/run_tests.py` exécute les vrais fichiers `AlignmentModel.4dm` et `Alignment.4dm`, au-dessus de
`FlexEngine.4dm` / `FlexLayout.4dm` d'AJUI_flex, avec *mini4d* (le petit interpréteur 4D d'AJUI_flex) et un
formulaire simulé. Il compare le résultat à `tests/legacy_ref.py`, transcription à la main de l'ancien moteur
(valeurs par défaut, tri, grow/shrink `nowrap` en ligne et en colonne, `wrap` en ligne) : 400 cas aléatoires
chacun. **mini4d est un garde-fou, pas 4D**, et `legacy_ref.py` est une transcription, pas le code d'origine.

Dans 4D : lancer la méthode partagée `AlignmentTests_run` (contrôles purs d'`AlignmentModel`, rend
`{total; failed; failures}`). Elle n'a **pas encore été exécutée dans 4D**. Pour un contrôle visuel :
`launch_flexboxFormTest`, puis redimensionner la fenêtre.

**FlexDemo** : formulaire de démonstration interactive de AJUI_flex (curseurs, menus, annotations des axes, du gap et du padding). Lancer la méthode partagée `FlexDemo` ; tests : `python3 tests/run_flexdemo_tests.py`. Pas encore exécuté dans 4D. Voir [FlexDemo](docs/fr/flexdemo.md).

## Compatibilité

- Cible : **4D v21**, mode projet (`compatibilityVersion` 2000, comme AJUI_flex ; 4D peut le réécrire à
  l'ouverture). Le composant d'origine était un projet 4D 18.x (`C_OBJECT`, commandes numérotées).
- Espace de noms de classes du composant : `alignment` (`cs.alignment.Alignment`).
- S'appuie sur `cs.flex` d'AJUI_flex (composant chargé par l'hôte). La visibilité de `cs.flex` depuis un
  composant lui-même chargé comme dépendance secondaire n'a **pas été vérifiée dans 4D**.

## Licence

[MIT](LICENSE) © 2020 AJAR SA
