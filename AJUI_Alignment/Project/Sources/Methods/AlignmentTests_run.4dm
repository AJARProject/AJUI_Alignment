//%attributes = {"shared":true}
// AlignmentTests_run() : Object
// Tests 4D de la traduction pure (cs.AlignmentModel) : ne touche à aucun formulaire.
// Rend {total; failed; failures}. Les mêmes contrôles sont exécutés hors 4D par tests/run_tests.py (mini4d) ;
// CETTE méthode, elle, n'a PAS été exécutée dans 4D au moment de son écriture.
#DECLARE() : Object

var $f : Collection:=[]
var $total : Integer:=0
var $model : cs.AlignmentModel:=cs.AlignmentModel.new()
var $style; $d; $parent : Object

// style : valeurs par défaut historiques et padding
$style:=$model.style({padding: 5; paddingLeft: 9})
AlignmentTests_check($f; (($style.direction="row") & ($style.wrap="nowrap") & ($style.justifyContent="flex-start")); "style: défauts")
AlignmentTests_check($f; (($style.alignItems="flex-start") & ($style.alignContent="flex-start")); "style: défauts transversaux")
AlignmentTests_check($f; (($style.padding.top=5) & ($style.padding.left=9) & ($style.padding.right=5)); "style: padding")
$total:=$total+3

// ordre historique : order=1 en 3e position passe devant les items sans order
var $sorted : Collection:=$model.sortItems([{id: "a"}; {id: "b"}; {id: "c"; order: 1}])
AlignmentTests_check($f; (($sorted[0].id="c") & ($sorted[1].id="a") & ($sorted[2].id="b")); "sortItems: ordre historique")
$total:=$total+1

// valeurs calculées (équivalent de AJUI_Flexbox_prepareItems)
$parent:=$model.style({})
$d:={name: "x"; width: 200; maxWidth: 300; margin: 3; marginLeft: 7}
$model.resolve($d; 50; 20; $parent; False; "equal")
AlignmentTests_check($f; (($d.width=200) & ($d.minWidth=50) & ($d.maxWidth=300) & ($d.height=20) & ($d.maxHeight=20)); "resolve: tailles")
AlignmentTests_check($f; (($d.margin.top=3) & ($d.margin.right=3) & ($d.margin.bottom=3) & ($d.margin.left=7)); "resolve: marges")
AlignmentTests_check($f; (($d.grow=1) & ($d.shrink=500)); "resolve: grow / shrink équitables")
$total:=$total+3

$d:={name: "y"}
$model.resolve($d; 50; 20; $parent; False; "equal")
AlignmentTests_check($f; (($d.width=50) & ($d.maxWidth=50) & ($d.grow=0) & ($d.shrink=0)); "resolve: objet rigide")
$total:=$total+1

$d:={name: "z"; width: 100; maxWidth: 200; minWidth: 20}
$model.resolve($d; 50; 20; $model.style({wrap: "wrap"}); False; "equal")
AlignmentTests_check($f; (($d.grow=0) & ($d.shrink=0)); "resolve: pas de grow/shrink en wrap")
$total:=$total+1

// conteneur imbriqué : display flex + items
AlignmentTests_check($f; $model.isContainer({display: "flex"; items: [{id: "a"}]}); "isContainer: oui")
AlignmentTests_check($f; Not($model.isContainer({display: "absolute"; items: [{id: "a"}]})); "isContainer: display absolute")
var $tree : Collection:=$model.skeleton([{id: "box"; display: "flex"; direction: "column"; items: [{id: "c1"}; {id: "c2"}]}])
AlignmentTests_check($f; (($tree[0].name="box") & ($tree[0].children.length=2) & ($tree[0].style.direction="column") & ($tree[0].items=Null)); "skeleton: arbre imbriqué")
$total:=$total+3

return {total: $total; failed: $f.length; failures: $f}
