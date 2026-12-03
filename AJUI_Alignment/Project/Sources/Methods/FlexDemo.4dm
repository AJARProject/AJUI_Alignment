//%attributes = {"shared":true}
// FlexDemo — ouvre le formulaire de démonstration interactive FlexDemo (AJUI_flex via cs.flex.FlexLayout).
// Même schéma que launch_flexboxFormTest : sans paramètre, la méthode se relance dans un nouveau process ;
// dans ce process, elle ouvre une fenêtre et affiche le formulaire (DIALOG).
// Lancement : méthode projet (menu « Démo » > FlexDemo, ou On Startup) — voir docs/fr/flexdemo.md.
// La fenêtre s'ouvre à la taille du formulaire (1250 × 720), centrée en haut de l'écran ; elle est redimensionnable
// (windowSizingX/Y variable) entre 900 × 660 et 32767 × 32767 (docs/FormEditor/properties_WindowSize.md).
// L'objet passé à DIALOG est une instance de cs.FlexDemoState : c'est lui que Form renvoie dans le formulaire.
#DECLARE($inProcess : Boolean)

If (Count parameters=0)
	var $pid : Integer:=New process(Current method name; 0; Current method name; True)
	SHOW PROCESS($pid)
	BRING TO FRONT($pid)
Else 
	FlexDemo_menuBar  // la barre de menus (avec le menu « Démo ») est propre à chaque process
	var $win : Integer:=Open form window("FlexDemo"; Plain form window; Horizontally centered; At the top)
	DIALOG("FlexDemo"; cs.FlexDemoState.new())
	CLOSE WINDOW($win)
End if 
