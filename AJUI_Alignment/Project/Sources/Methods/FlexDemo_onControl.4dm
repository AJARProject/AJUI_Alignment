//%attributes = {"invisible":true}
// Méthode commune à tous les contrôles du formulaire FlexDemo : la règle propre à chaque contrôle est dans
// Form.change() (classe FlexDemoState, testée hors 4D) ; ici on se contente de relancer la mise en page.
// Curseurs et menus : On Data Change (et On Clicked) ; cases à cocher et boutons : On Clicked.
Case of 
	: ((FORM Event.code=On Clicked) | (FORM Event.code=On Data Change))
		Form.change(FORM Event.objectName)
		FlexDemo_refresh
End case 
