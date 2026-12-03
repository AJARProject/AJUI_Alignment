//%attributes = {"invisible":true}
// FlexGuide_language ( code ) — change la langue de l'interface puis rouvre le formulaire FlexGuide dans cette langue.
//   $1 = "auto" : langue choisie par 4D au démarrage (Get database localization(Default localization)) ;
//   sinon : code de langue d'un dossier Resources/<code>.lproj (fr, it, en, de, es).
// SET DATABASE LOCALIZATION ne modifie pas un formulaire déjà chargé (docs/commands-legacy/set-database-localization.md) :
// on ouvre donc une nouvelle fenêtre FlexGuide (nouveau process), puis on ferme celle-ci (CANCEL). Le paramètre *
// limite le changement à la base qui appelle ; même schéma que FlexDemo_language.
#DECLARE($code : Text)

If ($code="auto")
	SET DATABASE LOCALIZATION(Get database localization(Default localization); *)
Else 
	SET DATABASE LOCALIZATION($code; *)
End if 
If (OK=1)
	FlexGuide_prefsWrite($code)  // mémorise le choix ("auto" et les codes inconnus ne sont pas écrits) ; lu par FlexGuide dans le nouveau process
	FlexGuide  // nouveau process : la fenêtre et son formulaire sont chargés avec la nouvelle langue
	CANCEL  // ferme le dialogue courant (l'ancienne fenêtre)
End if 
