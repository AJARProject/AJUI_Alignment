//%attributes = {"invisible":true}
// Mémorise la langue choisie dans FlexGuide.json (voir FlexGuide_prefsFile). Le dossier parent est créé au besoin
// (FolderClass.create() crée la hiérarchie, docs/API/FolderClass.md ; File.setText crée le fichier, docs/API/FileClass.md).
// Toute erreur d'écriture est ignorée (Try) : la langue reste alors valable pour la session seulement.
#DECLARE($code : Text)

var $file : 4D.File:=FlexGuide_prefsFile()
var $text : Text:=cs.FlexGuideState.new().languagePreference($code)

If (($file#Null) & ($text#""))
	Try($file.parent.create())
	Try($file.setText($text))
End if 
