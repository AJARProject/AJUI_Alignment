//%attributes = {"shared":true}
// FlexDemo_menuBar — installe pour le process courant la barre de menus « Menu Bar #1 » (numéro 1), qui contient
// le menu « Démo » défini dans menus.json (FlexDemo ; Formulaire de test) et une entrée FlexDemo dans « Fichier ».
// Un nouveau process n'a pas de barre de menus tant qu'on n'en installe pas une
// (docs/commands-legacy/new-process.md : « The call SET MENU BAR(1) adds a menu bar to the new process »), et
// SET MENU BAR ne vaut que pour le process courant (docs/commands-legacy/set-menu-bar.md) : on l'appelle donc dans
// On Startup, dans le process FlexDemo avant l'ouverture de la fenêtre, et sur On Load du formulaire.
// La barre n'est affichée que dans l'environnement Application (docs/Menus/bars.md, docs/Menus/creating.md :
// « Menu Bar #1 is called automatically when the Test Application command is chosen in the Run menu »).
SET MENU BAR(1)
