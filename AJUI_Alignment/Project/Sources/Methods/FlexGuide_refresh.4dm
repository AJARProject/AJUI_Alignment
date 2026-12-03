//%attributes = {"invisible":true}
// Applique l'état de Form (cs.FlexGuideState) au formulaire FlexGuide :
//   1. visibilité des items et du groupe imbriqué ; 2. mise en page avec cs.flex.FlexLayout ;
//   3. cadre autour de l'élément que la valeur choisie modifie ; 4. textes affichés (titre, explication, code AJUI_flex).
// Appelée sur On Load, On Resize et après chaque contrôle (FlexGuide_onControl) : la taille du conteneur est relue
// (OBJECT GET COORDINATES dans FlexLayout.bounds) à chaque appel, dans les deux sens (agrandir et réduire).
var $i : Integer
var $rects : Collection
var $r : Object
var $name : Text
var $inFrame : Boolean

// 1. visibilité : un objet masqué est ignoré par FlexLayout (comme display: none)
For ($i; 1; Form.maxItems)
	OBJECT SET VISIBLE(*; Form.itemName($i); Form.isVisible($i))
End for 
OBJECT SET VISIBLE(*; "fg_nested"; Form.nestedVisible())

// 2. mise en page : le descripteur est reconstruit à chaque fois (les objets sont remesurés ; width/height des
//    descripteurs priment sur la mesure)
Form.flex:=cs.flex.FlexLayout.new("fg_container"; Form.layoutItems(); Form.containerStyle())
$rects:=Form.flex.apply()

// 3. cadre autour de l'élément modifié (FlexDemo_place : OBJECT SET VISIBLE + OBJECT SET COORDINATES)
$name:=Form.targetName()
$inFrame:=False
If ($name#"")
	For each ($r; $rects)
		If ($r.id=$name)
			FlexDemo_place("fg_selFrame"; {left: $r.left-2; top: $r.top-2; right: $r.left+$r.width+2; bottom: $r.top+$r.height+2}; True)
			$inFrame:=True
		End if 
	End for each 
End if 
If (Not($inFrame))
	OBJECT SET VISIBLE(*; "fg_selFrame"; False)
End if 

// 4. textes (libellés, explication traduite, valeurs données à AJUI_flex)
Form.lbl:=Form.labels($rects)
