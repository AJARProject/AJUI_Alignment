//%attributes = {"invisible":true}
// Applique l'état de Form (cs.FlexDemoState) au formulaire FlexDemo :
//   1. visibilité des items ; 2. mise en page avec cs.flex.FlexLayout ; 3. cadre de sélection ;
//   4. annotations (axes, bandes de gap, cadre de padding, limites minHeight / maxHeight) ; 5. textes affichés.
// Appelée sur On Load, On Resize et après chaque contrôle (FlexDemo_onControl).
var $i; $k; $n : Integer
var $rects : Collection
var $r; $c; $a : Object
var $name : Text
var $show; $inFrame : Boolean
var $lim : Object

// 1. visibilité : un objet masqué est ignoré par FlexLayout (comme display: none)
For ($i; 1; Form.maxItems)
	OBJECT SET VISIBLE(*; Form.itemName($i); Form.isVisible($i))
End for 
OBJECT SET VISIBLE(*; "fd_nested"; Form.nestedVisible())

// 2. mise en page : le descripteur est reconstruit à chaque fois (les objets sont remesurés ; width/height des
//    descripteurs priment sur la mesure)
Form.flex:=cs.flex.FlexLayout.new("fd_container"; Form.layoutItems(); Form.containerStyle())
If (Form.hasVisibleItems())
	$rects:=Form.flex.apply()
Else 
	$rects:=[]  // rien à placer (FlexEngine ne gère pas une collection vide avec alignContent "space-around" en wrap)
End if 
$c:=Form.flex.bounds()

// 3. cadre de sélection autour de l'item choisi
$name:=Form.itemName(Round(Num(Form.sel); 0))
$inFrame:=False
OBJECT SET VISIBLE(*; "fd_limMin"; False)  // réaffichés ci-dessous si la limite est définie
OBJECT SET VISIBLE(*; "fd_limMax"; False)
For each ($r; $rects)
	If ($r.id=$name)
		FlexDemo_place("fd_selFrame"; {left: $r.left-2; top: $r.top-2; right: $r.left+$r.width+2; bottom: $r.top+$r.height+2}; True)
		$inFrame:=True
		If (Form.annot)
			$lim:=Form.limitLines($r; Round(Num(Form.sel); 0))  // traits minHeight / maxHeight de l'item sélectionné
			If ($lim.min#Null)
				FlexDemo_place("fd_limMin"; $lim.min; True)
			End if 
			If ($lim.max#Null)
				FlexDemo_place("fd_limMax"; $lim.max; True)
			End if 
		End if 
	End if 
End for each 
If (Not($inFrame))
	OBJECT SET VISIBLE(*; "fd_selFrame"; False)
End if 

// 4. annotations
$a:=Form.annotations($c; $rects)
$show:=Form.annot
FlexDemo_place("fd_axMainLine"; $a.axisMain.line; $show)
FlexDemo_place("fd_axCrossLine"; $a.axisCross.line; $show)
FlexDemo_place("fd_arrMain"; $a.axisMain.arrow; $show)
FlexDemo_place("fd_arrCross"; $a.axisCross.arrow; $show)
FlexDemo_place("fd_padRect"; $a.padding; $show)
$n:=$a.gapsMain.length
For ($k; 1; 11)
	If ($show & ($k<=$n))
		FlexDemo_place("fd_gapM_"+String($k); $a.gapsMain[$k-1]; True)
	Else 
		OBJECT SET VISIBLE(*; "fd_gapM_"+String($k); False)
	End if 
End for 
$n:=$a.gapsCross.length
For ($k; 1; 11)
	If ($show & ($k<=$n))
		FlexDemo_place("fd_gapC_"+String($k); $a.gapsCross[$k-1]; True)
	Else 
		OBJECT SET VISIBLE(*; "fd_gapC_"+String($k); False)
	End if 
End for 

// 5. textes (libellés des curseurs, légende, valeurs données à AJUI_flex)
Form.lbl:=Form.labels($rects; $c)
