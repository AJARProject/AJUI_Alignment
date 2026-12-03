//%attributes = {"invisible":true}
// Méthode commune à tous les contrôles du formulaire FlexGuide : la règle propre à chaque contrôle est dans Form.change()
// (classe FlexGuideState, testée hors 4D) ; ici on relance la mise en page.
// Menus : On Data Change ; boutons Précédent / Suivant : On Clicked. Le menu fg_lang change la langue de l'interface et
// rouvre FlexGuide dans cette langue (FlexGuide_language).
Case of 
	: ((FORM Event.code=On Clicked) | (FORM Event.code=On Data Change))
		Case of 
			: (FORM Event.objectName="fg_lang")
				FlexGuide_language(Form.languageCode())  // menu de langue : événement On Data Change
			Else 
				Form.change(FORM Event.objectName)
				FlexGuide_refresh
		End case 
End case 
