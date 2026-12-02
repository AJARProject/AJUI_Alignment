//%attributes = {"shared":true}
// FlexDemo — ouvre le formulaire de démonstration interactive FlexDemo (AJUI_flex via cs.flex.FlexLayout).
// Même schéma que launch_flexboxFormTest : sans paramètre, la méthode se relance dans un nouveau process ;
// dans ce process, elle ouvre une fenêtre et affiche le formulaire (DIALOG).
// L'objet passé à DIALOG est une instance de cs.FlexDemoState : c'est lui que Form renvoie dans le formulaire.
#DECLARE($inProcess : Boolean)

If (Count parameters=0)
	var $pid : Integer:=New process(Current method name; 0; Current method name; True)
	SHOW PROCESS($pid)
	BRING TO FRONT($pid)
Else 
	var $win : Integer:=Open form window("FlexDemo"; Plain form window)
	DIALOG("FlexDemo"; cs.FlexDemoState.new())
	CLOSE WINDOW($win)
End if 
