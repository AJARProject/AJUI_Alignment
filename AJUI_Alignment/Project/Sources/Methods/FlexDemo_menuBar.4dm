//%attributes = {"shared":true}
// FlexDemo_menuBar — installe pour le process courant une barre de menus = copie de « Menu Bar #1 » (menus.json,
// inchangé) + un menu « Démo » :
//   FlexDemo              → méthode projet FlexDemo
//   Formulaire de test    → méthode projet launch_flexboxFormTest
// Les deux méthodes lancent elles-mêmes un nouveau process quand elles sont appelées sans paramètre.
// Commandes : Create menu, APPEND MENU ITEM, SET MENU ITEM METHOD, SET MENU BAR, RELEASE MENU
// (docs/commands-legacy/create-menu.md, append-menu-item.md, set-menu-item-method.md, set-menu-bar.md, release-menu.md).
// Appelée par On Startup et par FlexDemo (chaque process a sa propre barre de menus).
var $bar; $demo : Text

$bar:=Create menu("Menu Bar #1")  // copie de la barre définie dans le projet ; si elle est introuvable : barre vide
$demo:=Create menu
APPEND MENU ITEM($demo; "FlexDemo")
SET MENU ITEM METHOD($demo; -1; "FlexDemo")
APPEND MENU ITEM($demo; "Formulaire de test")
SET MENU ITEM METHOD($demo; -1; "launch_flexboxFormTest")
APPEND MENU ITEM($bar; "Démo"; $demo)
RELEASE MENU($demo)  // le sous-menu reste utilisé par la barre
SET MENU BAR($bar)
RELEASE MENU($bar)  // la barre reste active tant qu'elle est utilisée
