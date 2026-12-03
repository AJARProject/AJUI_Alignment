// Formulaire FlexGuide : guide interactif des propriétés flexbox d'AJUI_flex (voir docs/fr/flexguide.md).
// Form est une instance de cs.FlexGuideState (passée par la méthode FlexGuide). On Load et On Resize recalculent
// la mise en page ; les contrôles appellent FlexGuide_onControl.
Case of 
	: (FORM Event.code=On Load)
		FlexDemo_menuBar  // barre de menus du process du dialogue (SET MENU BAR ne vaut que pour le process courant)
		// le menu « Langue » affiche la langue réellement utilisée par le composant (code ISO639-1 : "fr", "de"…)
		Form.setLanguage(Lowercase(Substring(Get database localization(Current localization); 1; 2)))
		FlexGuide_refresh
	: (FORM Event.code=On Resize)
		FlexGuide_refresh
End case 
