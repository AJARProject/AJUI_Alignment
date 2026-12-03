//%attributes = {"shared":true}
// FlexGuide — ouvre le guide interactif des propriétés flexbox d'AJUI_flex (formulaire FlexGuide, cs.flex.FlexLayout).
// Même schéma que FlexDemo : sans paramètre, la méthode se relance dans un nouveau process ; dans ce process, elle ouvre
// une fenêtre et affiche le formulaire (DIALOG).
// Lancement : méthode projet (menu « Démo » > Guide Flexbox) — voir docs/fr/flexguide.md.
// La fenêtre s'ouvre à la taille du formulaire (1100 × 640), centrée en haut de l'écran ; elle est redimensionnable
// (windowSizingX/Y variable) entre 900 × 600 et 32767 × 32767 (docs/FormEditor/properties_WindowSize.md).
// L'objet passé à DIALOG est une instance de cs.FlexGuideState : c'est lui que Form renvoie dans le formulaire.
#DECLARE($inProcess : Boolean)

var $state : cs.FlexGuideState
var $system; $code : Text

If (Count parameters=0)
	var $pid : Integer:=New process(Current method name; 0; Current method name; True)
	SHOW PROCESS($pid)
	BRING TO FRONT($pid)
Else 
	FlexDemo_menuBar  // la barre de menus (avec le menu « Démo ») est propre à chaque process
	$state:=cs.FlexGuideState.new()
	// langue mémorisée (FlexGuide_prefsRead) : appliquée AVANT l'ouverture pour que le formulaire se charge déjà traduit ;
	// fichier absent ou valeur invalide : langue de 4D (Get database localization), puis "fr" (resolveLanguage)
	$system:=Lowercase(Substring(Get database localization(Current localization); 1; 2))
	$code:=$state.resolveLanguage(FlexGuide_prefsRead(); $system)
	If ($code#$system)
		SET DATABASE LOCALIZATION($code; *)
	End if 
	var $win : Integer:=Open form window("FlexGuide"; Plain form window; Horizontally centered; At the top)
	DIALOG("FlexGuide"; $state)
	CLOSE WINDOW($win)
End if 
