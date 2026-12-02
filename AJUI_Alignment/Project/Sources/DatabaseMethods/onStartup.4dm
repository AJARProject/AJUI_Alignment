// On Startup database method — à l'ouverture du projet : barre de menus avec le menu « Démo », puis lancement
// automatique du formulaire FlexDemo (docs/commands-legacy/on-startup-database-method.md : « Start processes
// automatically when a database is opened »).
// Attention : ce projet est un composant. 4D n'exécute pas la méthode On Startup d'un composant chargé par un
// projet hôte (docs/Extensions/develop-components.md : seules On Web Connection, On Web Authentication et
// On Host Database Event sont utilisables). Elle s'exécute quand AJUI_Alignment.4DProject est ouvert directement.
FlexDemo_menuBar
FlexDemo
