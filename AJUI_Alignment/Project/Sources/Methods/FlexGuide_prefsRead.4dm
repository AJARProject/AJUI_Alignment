//%attributes = {"invisible":true}
// Lit la préférence mémorisée : renvoie l'objet JSON du fichier (ex. {language: "de"}), ou Null si le fichier est absent,
// illisible ou n'est pas du JSON valide (aucune erreur affichée : Try, docs/Concepts/error-handling.md). La validation
// de la valeur est faite par cs.FlexGuideState.resolveLanguage (pur, testé).
#DECLARE() : Variant

var $file : 4D.File:=FlexGuide_prefsFile()
var $text : Text

If ($file#Null)
	If ($file.exists)
		$text:=Try($file.getText())
		If ($text#"")
			return Try(JSON Parse($text))
		End if 
	End if 
End if 
return Null
