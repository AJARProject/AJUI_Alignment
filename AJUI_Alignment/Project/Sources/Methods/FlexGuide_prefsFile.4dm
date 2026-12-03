//%attributes = {"invisible":true}
// Fichier de préférences du guide : <dossier des préférences utilisateur>/AJUI_Alignment/FlexGuide.json.
// Folder(fk user preferences folder) : « 4D folder that stores user preference files within the user home folder ».
// Exécuté dans la base (projet ouvert directement), la commande s'utilise sans *. Exécuté comme composant, sans * elle
// renvoie toujours un objet Null et il faut passer * pour obtenir le dossier de la base hôte (docs/commands/folder.md) :
// on essaie donc d'abord sans *, puis avec * si le résultat est Null. Résultat : un 4D.File (qui peut ne pas exister
// encore), ou Null si aucun dossier n'est disponible.
var $folder : 4D.Folder:=Folder(fk user preferences folder)

If ($folder=Null)
	$folder:=Folder(fk user preferences folder; *)
End if 
If ($folder=Null)
	return Null
End if 
return $folder.file("AJUI_Alignment/FlexGuide.json")
