//%attributes = {"invisible":true}
// Méthode commune à tous les contrôles du formulaire FlexDemo : la règle propre à chaque contrôle est dans
// Form.change() (classe FlexDemoState, testée hors 4D) ; ici on se contente de relancer la mise en page.
// Curseurs et menus : On Data Change (et On Clicked) ; cases à cocher et boutons : On Clicked.
// Le bouton fd_relaunch ouvre une autre fenêtre FlexDemo (nouveau process).
Case of 
	: ((FORM Event.code=On Clicked) | (FORM Event.code=On Data Change))
		If (FORM Event.objectName="fd_relaunch")
			FlexDemo
		Else 
			Form.change(FORM Event.objectName)
			FlexDemo_refresh
		End if 
End case 
