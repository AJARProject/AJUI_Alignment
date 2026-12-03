//%attributes = {"invisible":true,"shared":true}
// AJUI_Flexbox_apply ( $flexbox : Object )
//
// API historique de AJUI_Alignment, conservée : applique la définition (voir 4D_Flex_Alignment_PROTO.json)
// aux objets du formulaire courant. À appeler sur On Resize.
//
// Réécriture : le calcul est fait par AJUI_flex (cs.flex), via cs.alignment.Alignment.
//   - la première fois (ou si $flexbox.itemsReady n'est pas True) les objets sont mesurés et l'instance
//     est mémorisée dans $flexbox._alignment ; ensuite seule la taille du conteneur est relue ;
//   - pour forcer une remesure (libellé modifié) : $flexbox.itemsReady:=False, comme avant ;
//   - la définition n'est plus enrichie des valeurs de calcul (coord, suggestedWidth, line, totalWidth…) ;
//   - aucun ON ERR CALL n'est posé : l'ancienne version installait "error_handler" dans le process appelant.
// display autre que "flex" : ne fait rien, comme avant.

#DECLARE($flexbox : Object)

If ($flexbox=Null)
	return 
End if 
If ($flexbox.display#"flex")
	return 
End if 

// Comme l'ancien moteur, la définition est relue à chaque appel : si elle a changé (direction, wrap,
// justifyContent, items…), l'instance est reconstruite (les objets sont remesurés).
var $rebuild : Boolean:=(Not(Bool($flexbox.itemsReady))) || ($flexbox._alignment=Null)
If (Not($rebuild))
	$rebuild:=Not($flexbox._alignment.isCurrent($flexbox))
End if 
If ($rebuild)
	$flexbox._alignment:=cs.Alignment.new($flexbox)
	$flexbox.itemsReady:=True
End if 
$flexbox._alignment.apply()
