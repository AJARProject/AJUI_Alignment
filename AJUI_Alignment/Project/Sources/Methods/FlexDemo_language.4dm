//%attributes = {"invisible":true}
// FlexDemo_language ( code ) — change la langue de l'interface de FlexDemo puis rouvre le formulaire dans cette langue.
//   $1 = "auto" : langue choisie par 4D au démarrage (Get database localization(Default localization) : langue du
//        système, sinon de l'application, sinon anglais, sinon premier dossier .lproj de Resources) ;
//   sinon : code de langue d'un dossier Resources/<code>.lproj (fr, it, en, de, es).
// SET DATABASE LOCALIZATION ne modifie pas un formulaire déjà chargé (docs/commands-legacy/set-database-localization.md) :
// on ouvre donc une nouvelle fenêtre FlexDemo (nouveau process), puis on ferme celle-ci (CANCEL).
// Le paramètre * limite le changement à la base qui appelle (ici le composant AJUI_Alignment) : la langue de l'hôte,
// s'il y en a un, n'est pas touchée.
#DECLARE($code : Text)

If ($code="auto")
	SET DATABASE LOCALIZATION(Get database localization(Default localization); *)
Else 
	SET DATABASE LOCALIZATION($code; *)
End if 
If (OK=1)
	FlexDemo  // nouveau process : la fenêtre et son formulaire sont chargés avec la nouvelle langue
	CANCEL  // ferme le dialogue courant (l'ancienne fenêtre)
End if 
