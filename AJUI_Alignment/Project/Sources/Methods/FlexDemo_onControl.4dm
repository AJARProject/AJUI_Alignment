//%attributes = {"invisible":true}
// Méthode commune à tous les contrôles du formulaire FlexDemo : la règle propre à chaque contrôle est dans
// Form.change() (classe FlexDemoState, testée hors 4D) ; ici on se contente de relancer la mise en page.
// Curseurs et menus : On Data Change (et On Clicked) ; cases à cocher et boutons : On Clicked.
// Le bouton fd_relaunch ouvre une autre fenêtre FlexDemo (nouveau process) ; le menu fd_lang change la langue de
// l'interface et rouvre FlexDemo dans cette langue (FlexDemo_language).
Case of 
	: ((FORM Event.code=On Clicked) | (FORM Event.code=On Data Change))
		Case of 
			: (FORM Event.objectName="fd_relaunch")
				FlexDemo
			: (FORM Event.objectName="fd_lang")
				FlexDemo_language(Form.languageCode())  // menu de langue : événement On Data Change
			Else 
				Form.change(FORM Event.objectName)
				FlexDemo_refresh
		End case 
End case 
