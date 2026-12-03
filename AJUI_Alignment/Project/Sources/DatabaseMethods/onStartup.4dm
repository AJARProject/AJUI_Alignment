// On Startup database method — à l'ouverture du projet : barre de menus avec le menu « Démo », puis lancement
// automatique du formulaire FlexDemo (docs/commands-legacy/on-startup-database-method.md : « Start processes
// automatically when a database is opened »).
// Attention : ce projet est un composant. 4D n'exécute pas la méthode On Startup d'un composant chargé par un
// projet hôte (docs/Extensions/develop-components.md : seules On Web Connection, On Web Authentication et
// On Host Database Event sont utilisables). Elle s'exécute quand AJUI_Alignment.4DProject est ouvert directement.
//
// FlexDemo_xliffPro(True) : point d'appel de 4DPop XLIFF Pro au démarrage. Par défaut il ne fait rien (l'éditeur
// s'ouvre depuis le menu Démo). Pour l'ouvrir aussi à chaque démarrage, passer $autoOpenAtStartup à True dans
// FlexDemo_xliffPro. L'appel est sans effet si le composant n'est pas chargé ou si ce projet est lui-même un composant.
FlexDemo_menuBar
FlexDemo_xliffPro(True)
FlexDemo
