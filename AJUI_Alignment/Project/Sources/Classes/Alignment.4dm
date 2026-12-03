// Alignment — adaptateur AJUI_Alignment : lit une définition historique (voir 4D_Flex_Alignment_PROTO.json),
// la traduit (AlignmentModel) et délègue le calcul et le placement à AJUI_flex (cs.flex.FlexLayout).
//
//   Form.align:=cs.alignment.Alignment.new(Form.flexbox_def)
//   Form.align.apply()        // à rappeler sur On Resize
//
// Cycle : le constructeur mesure les objets une fois (OBJECT GET BEST SIZE) ; apply() ne relit que la taille du
// conteneur. Après un changement de libellé : refresh(). Après un changement de définition : nouvelle instance.
// La définition n'est jamais modifiée (l'ancien moteur y écrivait ses valeurs de calcul).

property layout : Object
property model : cs.AlignmentModel
property container : Text
property display : Text
property distribution : Text
property _skeleton : Collection
property _style : Object
property _signature : Text

Class constructor($definition : Object)
	This.model:=cs.AlignmentModel.new()
	This.container:=($definition.id=Null) ? "" : $definition.id
	This.display:=($definition.display=Null) ? "" : $definition.display
	This.distribution:=($definition.distribution=Null) ? "equal" : $definition.distribution
	This.layout:=Null
	This._signature:=This.signature($definition)
	If (This.display="flex")
		This._style:=This.model.style($definition)
		This._skeleton:=($definition.items=Null) ? [] : This.model.skeleton($definition.items)
		This.refresh()
	End if 
	
	// (Re)crée l'adaptateur AJUI_flex à partir des descripteurs bruts conservés : remesure les objets
	// (libellés modifiés) et recalcule les valeurs par défaut. Les ajustements faits via item() sont perdus.
Function refresh() : cs.Alignment
	If (This.display="flex")
		This.layout:=cs.flex.FlexLayout.new(This.container; This._skeleton; This._style)
		This._resolve(This.layout.items; This._style)
	End if 
	return This
	
	// Empreinte de la définition (sans les clés de travail _alignment et itemsReady).
	// L'ancien moteur relisait la définition à chaque appel : le test d'un changement de direction, wrap,
	// justifyContent, grow… avant apply() doit donc continuer à fonctionner (AJUI_Flexbox_apply s'en sert).
Function signature($definition : Object) : Text
	var $copy : Object:={}
	var $key : Text
	For each ($key; OB Keys($definition))
		If (($key#"_alignment") && ($key#"itemsReady"))
			$copy[$key]:=$definition[$key]
		End if 
	End for each 
	return JSON Stringify($copy)
	
	// Vrai si la définition n'a pas changé depuis la construction de cette instance
Function isCurrent($definition : Object) : Boolean
	return (This._signature=This.signature($definition))
	
	// Calcule et applique la mise en page. Rend la liste à plat des rectangles (parents avant enfants).
	// display autre que "flex" : ne fait rien (comme l'ancien AJUI_Flexbox_apply) et rend une collection vide.
Function apply() : Collection
	If (This.layout=Null)
		return []
	End if 
	return This.layout.apply()
	
	// Descripteur d'un objet (recherche dans tout l'arbre) : permet d'ajuster grow, shrink, alignSelf… avant apply()
Function item($id : Text) : Object
	If (This.layout=Null)
		return Null
	End if 
	return This.layout.item($id)
	
	// Résolution récursive : mesure des conteneurs imbriqués, puis valeurs calculées de chaque item
Function _resolve($items : Collection; $parentStyle : Object)
	var $d : Object
	var $isNode : Boolean
	var $l; $t; $r; $b; $bw; $bh : Integer
	var $w; $h : Real
	For each ($d; $items)
		$isNode:=($d.children#Null)
		$w:=0
		$h:=0
		If ($d.name#"")
			If ($isNode)
				// FlexLayout ne mesure pas les conteneurs : taille idéale de l'objet, sinon taille actuelle
				OBJECT GET COORDINATES(*; $d.name; $l; $t; $r; $b)
				OBJECT GET BEST SIZE(*; $d.name; $bw; $bh)
				$w:=($bw>0) ? $bw : ($r-$l)
				$h:=($bh>0) ? $bh : ($b-$t)
			Else 
				$w:=$d._w
				$h:=$d._h
			End if 
		End if 
		This.model.resolve($d; $w; $h; $parentStyle; $isNode; This.distribution)
		If ($isNode)
			This._resolve($d.children; $d.style)
		End if 
	End for each 
