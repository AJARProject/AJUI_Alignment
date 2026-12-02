// Formulaire FlexDemo : démonstration interactive de AJUI_flex (voir docs/fr/flexdemo.md).
// Form est une instance de cs.FlexDemoState (passée par la méthode FlexDemo). On Load et On Resize recalculent
// la mise en page ; les contrôles appellent FlexDemo_onControl.
Case of 
	: (FORM Event.code=On Load)
		FlexDemo_menuBar  // barre de menus du process du dialogue (SET MENU BAR ne vaut que pour le process courant)
		// le menu « Langue » affiche la langue réellement utilisée par le composant (code ISO639-1 : "fr", "de"…)
		Form.setLanguage(Lowercase(Substring(Get database localization(Current localization); 1; 2)))
		FlexDemo_refresh
	: (FORM Event.code=On Resize)
		FlexDemo_refresh
End case 
