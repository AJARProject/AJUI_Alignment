//%attributes = {}
// FlexDemo_xliffPro — ouvre l'éditeur 4DPop XLIFF Pro sur les fichiers Resources/<langue>.lproj/*.xlf de CE projet.
//
// Point d'entrée réel du composant (la seule méthode partagée avec l'hôte) :
//   _4DPopXliff  (Project/Sources/Methods/_4DPopXliff.4dm, attributs invisible + shared) :
//     #DECLARE() : 4D.Function
//     return Formula(Formula from string($1))
//   C'est le « handler » déclaré dans Resources/4DPop.json du composant (« handler": "_4DPopXliff" »,
//   « tools.method": "editor" »). 4DPop l'appelle ainsi (Classes/_strip.4dm, après lecture du manifeste) :
//     $widget.handler.call(Null; $method).call(Null; $widget)   avec $method = "editor"
//   « editor » (Methods/editor.4dm, NON partagée : #DECLARE($data : Object) puis EDITOR OPEN) lance
//   EDITOR OPEN, qui n'est pas non plus partagée. L'hôte ne peut donc pas appeler « editor » ni
//   « EDITOR OPEN » directement : il doit passer par le handler partagé, qui fabrique la formule
//   dans le contexte du composant (docs/Extensions/develop-components.md : méthodes partagées =
//   points d'entrée ; EXECUTE METHOD pour appeler une méthode partagée d'un composant).
//
// $1 ($atStartup) = True : appel depuis On Startup. Dans ce cas l'éditeur n'est ouvert que si
// $autoOpenAtStartup ci-dessous vaut True (False par défaut : FlexDemo s'ouvre déjà au démarrage, et
// l'éditeur peut afficher l'assistant au premier lancement — Methods/EDITOR OPEN.4dm). Mettre à True
// pour ouvrir XLIFF Pro à chaque ouverture du projet. Depuis le menu « Démo » (sans paramètre) l'éditeur
// s'ouvre toujours, si le composant est chargé.
//
// Sécurité : aucun effet si cette méthode s'exécute depuis AJUI_Alignment chargé comme composant
// (docs/commands-legacy/structure-file.md, exemple 2 : Structure file#Structure file(*)) ; 4D n'exécute
// de toute façon pas On Startup d'un composant (docs/Extensions/develop-components.md). Si le composant
// « 4DPop XLIFF Pro » n'est pas dans COMPONENT LIST (docs/commands-legacy/component-list.md), ou si
// l'appel échoue, le démarrage n'est pas interrompu (ON ERR CALL local, docs/commands-legacy/on-err-call.md).
#DECLARE($atStartup : Boolean)

var $autoOpenAtStartup : Boolean:=False  // True = ouvrir l'éditeur à chaque On Startup
var $handler : 4D.Function

If (Structure file#Structure file(*))  // appelée depuis un composant : ne pas ouvrir l'éditeur de l'hôte
	return 
End if 
If ($atStartup & Not($autoOpenAtStartup))
	return 
End if 

ARRAY TEXT($componentsArray; 0)
COMPONENT LIST($componentsArray)
If (Find in array($componentsArray; "4DPop XLIFF Pro")<=0)
	If (Not($atStartup))
		ALERT(Localized string("fd_lbl_xliffMissing"))
	End if 
	return 
End if 

ON ERR CALL("FlexDemo_xliffPro_onErr")  // portée locale = process courant (défaut)
EXECUTE METHOD("_4DPopXliff"; $handler)
If ((OK=1) && ($handler#Null))
	$handler.call(Null; "editor").call(Null; {})  // même schéma que 4DPop ; {} = objet reçu par editor
End if 
ON ERR CALL("")
