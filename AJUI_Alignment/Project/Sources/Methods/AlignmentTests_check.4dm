//%attributes = {}
// AlignmentTests_check ( $failures : Collection ; $ok : Boolean ; $label : Text )
// Aide de AlignmentTests_run : mémorise l'échec d'un contrôle.
#DECLARE($failures : Collection; $ok : Boolean; $label : Text)

If (Not($ok))
	$failures.push($label)
End if 
