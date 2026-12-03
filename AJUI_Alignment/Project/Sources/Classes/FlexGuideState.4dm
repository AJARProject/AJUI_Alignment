// FlexGuideState — état du formulaire FlexGuide et logique PURE (aucune commande de formulaire).
//
// FlexGuide est un guide interactif des propriétés flexbox réellement implémentées par AJUI_flex (inventaire sourcé :
// docs/fr/flexguide.md). C'est l'objet passé à DIALOG("FlexGuide"; cs.FlexGuideState.new()) : Form est une instance de
// cette classe. Un « thème » (topics) = une propriété (ou un cas pratique) : un style de conteneur, des items colorés
// numérotés, la liste des valeurs proposées (menu fg_value), un texte explicatif (clé XLIFF fg_x_<id>) et le code AJUI_flex
// correspondant (styleJson / itemJson). Le thème choisit aussi quel élément la valeur modifie :
//   target "container" : la valeur est fusionnée dans le style du conteneur ;
//   target "item"      : elle est fusionnée dans le descripteur de l'item idx ;
//   target "nested"    : elle est fusionnée dans le style du groupe imbriqué fg_nested (items nested.from à nested.to).
// Les commandes de formulaire (OBJECT SET VISIBLE, OBJECT SET COORDINATES…) sont dans la méthode FlexGuide_refresh.
// Les mêmes calculs sont exécutés hors 4D par tests/run_flexguide_tests.py (mini4d).
// Seules des propriétés documentées dans AJUI_flex (docs/en/properties.md) sont utilisées : le test le vérifie.

property maxItems : Integer
property topics : Collection
property mTopic : Object
property mValue : Object
property mLang : Object
property lbl : Object
property flex : Object

Class constructor()
	var $t : Object
	var $keys; $names : Collection
	This.maxItems:=8
	This.lbl:={}
	This.topics:=[]
	This._build()
	// popup Langue du formulaire (fg_lang) : les 5 langues, nom dans sa propre langue. La valeur initiale est
	// "fr" ici ; On Load appelle setLanguage() avec Get database localization (Current localization), pour que le
	// menu reflète la langue réellement utilisée (docs/commands-legacy/get-database-localization.md).
	This.mLang:=This._menuK(["fr"; "en"; "it"; "de"; "es"]; ["Français"; "English"; "Italiano"; "Deutsch"; "Español"]; "fr")
	$keys:=[]
	$names:=[]
	For each ($t; This.topics)
		$keys.push($t.id)
		$names.push(($t.group="case") ? This._t("fg_name_"+$t.id) : $t.name)
	End for each 
	This.mTopic:=This._menuK($keys; $names; $keys[0])
	This._syncValues()
	
	// ------------------------------------------------------------------------------------------------
	// Menus : {values; index} (+ keys quand le texte affiché diffère de la valeur technique), comme FlexDemoState
	// ------------------------------------------------------------------------------------------------
Function _menu($values : Collection; $current : Text) : Object
	var $m : Object:={values: $values; index: 0}
	var $i : Integer
	For ($i; 0; $values.length-1)
		If ($values[$i]=$current)
			$m.index:=$i
		End if 
	End for 
	return $m
	
Function _menuK($keys : Collection; $labels : Collection; $current : Text) : Object
	var $m : Object:=This._menu($labels; "")
	$m.keys:=$keys
	This._menuSet($m; $current)
	return $m
	
Function _menuValue($m : Object) : Text
	var $i : Integer:=Num($m.index)
	If (($i<0) | ($i>=$m.values.length))
		$i:=0
	End if 
	If ($m.keys#Null)
		return $m.keys[$i]
	End if 
	return $m.values[$i]
	
Function _menuSet($m : Object; $value : Text)
	var $list : Collection:=($m.keys#Null) ? $m.keys : $m.values
	var $i : Integer
	For ($i; 0; $list.length-1)
		If ($list[$i]=$value)
			$m.index:=$i
		End if 
	End for 
	
	// ------------------------------------------------------------------------------------------------
	// Textes traduits : Localized string lit Resources/<langue>.lproj/FlexGuide.xlf (clés : tools/flexguide_strings.py)
	// ------------------------------------------------------------------------------------------------
Function _t($key : Text; $params : Collection) : Text
	var $t : Text:=Localized string($key)
	var $i : Integer
	If (Length($t)=0)
		return $key  // clé absente de tous les .xlf : on affiche la clé pour que l'oubli se voie
	End if 
	If ($params#Null)
		For ($i; 1; $params.length)
			$t:=Replace string($t; "%"+String($i); String($params[$i-1]))
		End for 
	End if 
	return $t
	
Function setLanguage($code : Text)
	This._menuSet(This.mLang; $code)
	
Function languageCode() : Text
	return This._menuValue(This.mLang)
	
	// Langue mémorisée (voir FlexGuide_prefsRead / FlexGuide_prefsWrite) : logique pure, testée hors 4D.
	// resolveLanguage($stored; $system) : $stored = contenu lu dans le fichier de préférences ({language: "de"}, ou
	// Null / autre chose si le fichier est absent ou illisible) ; $system = code à deux lettres de
	// Get database localization(Current localization). Ordre : langue mémorisée si c'est l'une des 5 langues du menu,
	// sinon langue du système si elle en fait partie, sinon "fr".
Function resolveLanguage($stored : Variant; $system : Text) : Text
	var $code : Text
	If (Value type($stored)=Is object)
		If (Value type($stored.language)=Is text)
			$code:=Lowercase($stored.language)
			If (This._isLanguage($code))
				return $code
			End if 
		End if 
	End if 
	$code:=Lowercase($system)
	If (This._isLanguage($code))
		return $code
	End if 
	return "fr"
	
	// Vrai si $code est l'un des 5 codes du menu Langue (fr, en, it, de, es)
Function _isLanguage($code : Text) : Boolean
	var $k : Text
	For each ($k; This.mLang.keys)
		If ($k=$code)
			return True
		End if 
	End for each 
	return False
	
	// Texte JSON écrit dans le fichier de préférences pour la langue $code ("" si $code n'est pas l'une des 5 langues ; casse normalisée en minuscules).
Function languagePreference($code : Text) : Text
	var $c : Text:=Lowercase($code)  // les comparaisons 4D ignorent la casse : on écrit toujours le code en minuscules
	If (Not(This._isLanguage($c)))
		return ""
	End if 
	return JSON Stringify({language: $c})
	
	// ------------------------------------------------------------------------------------------------
	// Construction des thèmes
	// ------------------------------------------------------------------------------------------------
	// Nouveau thème (ajouté à la liste) : id (clé XLIFF fg_x_<id>), nom affiché, groupe (container / item / case),
	// cible de la valeur (container / item / nested). Les autres champs sont renseignés par _build.
Function _topic($id : Text; $name : Text; $group : Text; $target : Text) : Object
	var $t : Object:={id: $id; name: $name; group: $group; target: $target; idx: 0; start: 0; status: "ok"; nested: Null}
	This.topics.push($t)
	return $t
	
	// Style de départ commun : ligne, une seule ligne, items en haut
Function _base($gap : Real) : Object
	return {direction: "row"; wrap: "nowrap"; gap: $gap; padding: 8; alignItems: "flex-start"}
	
	// Items {width; height} à partir de deux collections de même longueur
Function _sizes($w : Collection; $h : Collection) : Collection
	var $out : Collection:=[]
	var $i : Integer
	For ($i; 0; $w.length-1)
		$out.push({width: $w[$i]; height: $h[$i]})
	End for 
	return $out
	
Function _same($n : Integer; $w : Real; $h : Real) : Collection
	var $out : Collection:=[]
	var $i : Integer
	For ($i; 1; $n)
		$out.push({width: $w; height: $h})
	End for 
	return $out
	
	// Une valeur proposée : texte affiché, propriétés fusionnées dans la cible, équivalent CSS ("" = aucun)
Function _o($label : Text; $props : Object; $css : Text) : Object
	return {label: $label; props: $props; css: $css}
	
	// Valeurs simples d'une même propriété : le texte affiché est la valeur ; $unit s'ajoute aux nombres dans l'équivalent CSS
Function _opts($prop : Text; $values : Collection; $css : Text; $unit : Text) : Collection
	var $out : Collection:=[]
	var $v : Variant
	var $p : Object
	var $label : Text
	For each ($v; $values)
		$p:={}
		$p[$prop]:=$v
		If (Value type($v)=Is text)
			$label:=$v
			$out.push({label: $label; props: $p; css: $css+": "+$label})
		Else 
			$label:=String($v)
			$out.push({label: $label; props: $p; css: $css+": "+$label+$unit})
		End if 
	End for each 
	return $out
	
Function _build()
	var $t; $s : Object
	var $o : Collection
	// ---- propriétés du conteneur --------------------------------------------------------------------
	$t:=This._topic("direction"; "direction"; "container"; "container")
	$t.style:=This._base(8)
	$t.items:=This._sizes([90; 70; 110; 80; 100]; [50; 50; 50; 50; 50])
	$t.options:=This._opts("direction"; ["row"; "row-reverse"; "column"; "column-reverse"]; "flex-direction"; "")
	$t:=This._topic("wrap"; "wrap"; "container"; "container")
	$s:=This._base(8)
	$s.alignContent:="flex-start"  // sans cela, alignContent « stretch » (défaut) étire les lignes sur toute la hauteur
	$t.style:=$s
	$t.items:=This._same(8; 130; 50)
	$t.options:=This._opts("wrap"; ["nowrap"; "wrap"; "wrap-reverse"]; "flex-wrap"; "")
	$t.start:=1
	$t:=This._topic("justifyContent"; "justifyContent"; "container"; "container")
	$t.style:=This._base(8)
	$t.items:=This._sizes([90; 70; 110; 80]; [50; 50; 50; 50])
	$t.options:=This._opts("justifyContent"; ["flex-start"; "flex-end"; "center"; "space-between"; "space-around"; "space-evenly"]; "justify-content"; "")
	$t.start:=3
	$t:=This._topic("alignItems"; "alignItems"; "container"; "container")
	$t.style:=This._base(8)
	$t.items:=This._sizes([80; 80; 80; 80]; [40; 80; 60; 110])
	$t.options:=This._opts("alignItems"; ["stretch"; "flex-start"; "flex-end"; "center"]; "align-items"; "")
	$t.start:=3
	$t.status:="partial"  // baseline : traité comme flex-start par AJUI_flex, donc non proposé
	$t:=This._topic("alignContent"; "alignContent"; "container"; "container")
	$s:=This._base(8)
	$s.wrap:="wrap"
	$t.style:=$s
	$t.items:=This._same(8; 150; 50)
	$t.options:=This._opts("alignContent"; ["stretch"; "flex-start"; "flex-end"; "center"; "space-between"; "space-around"; "space-evenly"]; "align-content"; "")
	$t.start:=3
	$t:=This._topic("gap"; "gap"; "container"; "container")
	$s:=This._base(8)
	$s.wrap:="wrap"
	$s.alignContent:="flex-start"
	$t.style:=$s
	$t.items:=This._same(8; 100; 50)
	$t.options:=This._opts("gap"; [0; 8; 20; 40]; "gap"; "px")
	$t.start:=2
	$t:=This._topic("rowColGap"; "rowGap / columnGap"; "container"; "container")
	$s:={direction: "row"; wrap: "wrap"; padding: 8; alignItems: "flex-start"; alignContent: "flex-start"}  // sans gap : rowGap / columnGap le remplacent
	$t.style:=$s
	$t.items:=This._same(8; 100; 50)
	$o:=[]
	$o.push(This._o("gap 20"; {gap: 20}; "gap: 20px"))
	$o.push(This._o("rowGap 30"; {rowGap: 30}; "row-gap: 30px"))
	$o.push(This._o("columnGap 30"; {columnGap: 30}; "column-gap: 30px"))
	$o.push(This._o("rowGap 10 + columnGap 40"; {rowGap: 10; columnGap: 40}; "gap: 10px 40px"))
	$t.options:=$o
	$t.start:=3
	$t:=This._topic("padding"; "padding"; "container"; "container")
	$s:=This._base(8)
	$s.wrap:="wrap"
	$s.alignContent:="flex-start"
	$t.style:=$s
	$t.items:=This._same(6; 100; 50)
	$o:=This._opts("padding"; [0; 10; 30]; "padding"; "px")
	$o.push(This._o("5%"; {padding: "5%"}; "padding: 5%"))
	$o.push(This._o("top 10, left 60"; {padding: {top: 10; right: 10; bottom: 10; left: 60}}; "padding: 10px 10px 10px 60px"))
	$t.options:=$o
	$t.start:=2
	// ---- propriétés d'un item -------------------------------------------------------------------------
	$t:=This._topic("order"; "order"; "item"; "item")
	$t.style:=This._base(8)
	$t.items:=This._same(5; 90; 50)
	$t.idx:=1
	$t.options:=This._opts("order"; [0; 1; 3; -1]; "order"; "")
	$t.start:=1
	$t:=This._topic("grow"; "grow"; "item"; "item")
	$t.style:=This._base(8)
	$t.items:=This._same(4; 90; 50)
	$t.items[0].grow:=1
	$t.items[2].grow:=1
	$t.idx:=2
	$t.options:=This._opts("grow"; [0; 1; 2; 3]; "flex-grow"; "")
	$t.start:=2
	$t:=This._topic("shrink"; "shrink"; "item"; "item")
	$t.style:=This._base(8)
	$t.items:=This._same(5; 200; 50)
	$t.idx:=3
	$t.options:=This._opts("shrink"; [1; 0; 2; 4]; "flex-shrink"; "")
	$t.start:=1
	$t:=This._topic("basis"; "basis"; "item"; "item")
	$t.style:=This._base(8)
	$t.items:=This._same(4; 100; 50)
	$t.idx:=2
	$t.options:=This._opts("basis"; ["auto"; 60; 200; 320; "40%"]; "flex-basis"; "px")
	$t.start:=2
	$t:=This._topic("alignSelf"; "alignSelf"; "item"; "item")
	$s:=This._base(8)
	$s.alignItems:="center"
	$t.style:=$s
	$t.items:=This._same(4; 80; 50)
	$t.idx:=2
	$t.options:=This._opts("alignSelf"; ["auto"; "flex-start"; "flex-end"; "center"; "stretch"]; "align-self"; "")
	$t.start:=1
	$t.status:="partial"  // baseline : traité comme flex-start par AJUI_flex, donc non proposé
	$t:=This._topic("margin"; "margin"; "item"; "item")
	$t.style:=This._base(8)
	$t.items:=This._same(4; 90; 50)
	$t.idx:=2
	$o:=This._opts("margin"; [0; 20]; "margin"; "px")
	$o.push(This._o("left: auto"; {margin: {top: 0; right: 0; bottom: 0; left: "auto"}}; "margin-left: auto"))
	$o.push(This._o("right: auto"; {margin: {top: 0; right: "auto"; bottom: 0; left: 0}}; "margin-right: auto"))
	$o.push(This._o("left + right: auto"; {margin: {top: 0; right: "auto"; bottom: 0; left: "auto"}}; "margin: 0 auto"))
	$o.push(This._o("top: auto"; {margin: {top: "auto"; right: 0; bottom: 0; left: 0}}; "margin-top: auto"))
	$o.push(This._o("top + bottom: auto"; {margin: {top: "auto"; right: 0; bottom: "auto"; left: 0}}; "margin: auto 0"))
	$t.options:=$o
	$t.start:=2
	$t:=This._topic("minmax"; "min / max"; "item"; "item")
	$s:=This._base(8)
	$s.alignItems:="stretch"
	$t.style:=$s
	$t.items:=This._same(4; 100; 60)
	$t.items[0].grow:=1
	$t.items[1].grow:=1
	$t.items[2].grow:=1
	$t.items[3].grow:=1
	$t.idx:=2
	$o:=[]
	$o.push(This._o("—"; {}; ""))
	$o.push(This._o("maxWidth 80"; {maxWidth: 80}; "max-width: 80px"))
	$o.push(This._o("maxWidth 15%"; {maxWidth: "15%"}; "max-width: 15%"))
	$o.push(This._o("minWidth 260"; {minWidth: 260}; "min-width: 260px"))
	$o.push(This._o("maxHeight 60"; {maxHeight: 60}; "max-height: 60px"))
	$o.push(This._o("minHeight 200"; {minHeight: 200}; "min-height: 200px"))
	$t.options:=$o
	$t.start:=1
	// ---- cas pratiques --------------------------------------------------------------------------------------
	$t:=This._topic("center"; "center"; "case"; "container")
	$s:=This._base(8)
	$s.justifyContent:="center"
	$t.style:=$s
	$t.items:=This._same(1; 140; 90)
	$o:=[]
	$o.push(This._o("justify + align : center"; {justifyContent: "center"; alignItems: "center"}; "justify-content: center; align-items: center"))
	$o.push(This._o("justify : center"; {justifyContent: "center"; alignItems: "flex-start"}; "justify-content: center"))
	$o.push(This._o("align : center"; {justifyContent: "flex-start"; alignItems: "center"}; "align-items: center"))
	$o.push(This._o("justify + align : flex-end"; {justifyContent: "flex-end"; alignItems: "flex-end"}; "justify-content: flex-end; align-items: flex-end"))
	$t.options:=$o
	$t:=This._topic("toolbar"; "toolbar"; "case"; "item")
	$t.style:=This._base(8)
	$t.items:=This._sizes([90; 90; 90; 90; 140]; [34; 34; 34; 34; 34])
	$t.idx:=4
	$o:=[]
	$o.push(This._o("—"; {}; ""))
	$o.push(This._o("margin-left: auto"; {margin: {top: 0; right: 0; bottom: 0; left: "auto"}}; "margin-left: auto"))
	$o.push(This._o("margin-left: 40"; {margin: {top: 0; right: 0; bottom: 0; left: 40}}; "margin-left: 40px"))
	$t.options:=$o
	$t.start:=1
	$t:=This._topic("columns"; "columns"; "case"; "container")
	$s:=This._base(8)
	$s.alignItems:="stretch"
	$t.style:=$s
	$t.items:=This._sizes([180; 100; 160]; [100; 100; 100])
	$t.items[1].grow:=1
	$t.options:=This._opts("direction"; ["row"; "column"; "row-reverse"]; "flex-direction"; "")
	$t:=This._topic("cards"; "cards"; "case"; "container")
	$s:=This._base(10)
	$s.padding:=10
	$s.wrap:="wrap"
	$s.alignContent:="flex-start"
	$t.style:=$s
	$t.items:=This._same(8; 150; 90)
	$t.options:=This._opts("justifyContent"; ["flex-start"; "space-between"; "center"; "space-evenly"]; "justify-content"; "")
	$t:=This._topic("nested"; "nested"; "case"; "nested")
	$t.style:=This._base(8)
	$t.items:=This._sizes([100; 100; 70; 70; 70; 100]; [60; 60; 40; 40; 40; 60])
	$t.nested:={from: 3; to: 5; style: {direction: "column"; gap: 4; padding: 6; alignItems: "flex-start"}}
	$t.options:=This._opts("direction"; ["column"; "row"; "column-reverse"]; "flex-direction"; "")
	
	// ------------------------------------------------------------------------------------------------
	// Thème courant, valeurs proposées
	// ------------------------------------------------------------------------------------------------
Function current() : Object
	var $i : Integer:=Num(This.mTopic.index)
	If (($i<0) | ($i>=This.topics.length))
		$i:=0
	End if 
	return This.topics[$i]
	
Function currentOption() : Object
	var $t : Object:=This.current()
	var $i : Integer:=Num(This.mValue.index)
	If (($i<0) | ($i>=$t.options.length))
		$i:=0
	End if 
	return $t.options[$i]
	
	// Menu des valeurs du thème courant (le texte affiché est unique dans un thème)
Function _syncValues()
	var $t : Object:=This.current()
	var $labels : Collection:=[]
	var $o : Object
	For each ($o; $t.options)
		$labels.push($o.label)
	End for each 
	If (This.mValue=Null)
		This.mValue:=This._menu($labels; $labels[$t.start])
	Else 
		// même objet que celui lié au menu fg_value : on remplace son contenu
		This.mValue.values:=$labels
		This.mValue.index:=$t.start
	End if 
	
Function _gotoTopic($i : Integer)
	var $n : Integer:=This.topics.length
	var $k : Integer:=$i
	If ($k<0)
		$k:=$n-1
	End if 
	If ($k>=$n)
		$k:=0
	End if 
	This.mTopic.index:=$k
	This._syncValues()
	
	// Règle propre à chaque contrôle : menu des thèmes (nouvelles valeurs), boutons précédent / suivant ; le menu des
	// valeurs (fg_value) n'a rien à faire d'autre que relancer la mise en page.
Function change($name : Text)
	Case of 
		: ($name="fg_topic")
			This._syncValues()
		: ($name="fg_prev")
			This._gotoTopic(Num(This.mTopic.index)-1)
		: ($name="fg_next")
			This._gotoTopic(Num(This.mTopic.index)+1)
	End case 
	
	// ------------------------------------------------------------------------------------------------
	// Ce qui est donné à cs.flex.FlexLayout.new("fg_container"; layoutItems(); containerStyle())
	// ------------------------------------------------------------------------------------------------
	// Fusionne les propriétés $props dans une copie de $base (OB Keys : docs/commands-legacy/ob-keys.md)
Function _merge($base : Object; $props : Object) : Object
	var $o : Object:=OB Copy($base)
	var $k : Text
	For each ($k; OB Keys($props))
		$o[$k]:=$props[$k]
	End for each 
	return $o
	
Function containerStyle() : Object
	var $t : Object:=This.current()
	If ($t.target="container")
		return This._merge($t.style; This.currentOption().props)
	End if 
	return OB Copy($t.style)
	
Function nestedStyle() : Object
	var $t : Object:=This.current()
	If ($t.nested=Null)
		return {}
	End if 
	If ($t.target="nested")
		return This._merge($t.nested.style; This.currentOption().props)
	End if 
	return OB Copy($t.nested.style)
	
Function itemName($i : Integer) : Text
	return "fg_item_"+String($i)
	
Function itemCount() : Integer
	return This.current().items.length
	
Function isVisible($i : Integer) : Boolean
	return ($i<=This.itemCount())
	
Function nestedVisible() : Boolean
	return (This.current().nested#Null)
	
Function _inNested($i : Integer) : Boolean
	var $t : Object:=This.current()
	If ($t.nested=Null)
		return False
	End if 
	return (($i>=$t.nested.from) & ($i<=$t.nested.to))
	
Function itemDescriptor($i : Integer) : Object
	var $t : Object:=This.current()
	var $d : Object:=OB Copy($t.items[$i-1])
	$d.name:=This.itemName($i)
	If (($t.target="item") & ($t.idx=$i))
		$d:=This._merge($d; This.currentOption().props)
	End if 
	return $d
	
	// Arbre des descripteurs : les items à plat, ou les items nested.from..nested.to regroupés dans "fg_nested"
Function layoutItems() : Collection
	var $out; $kids : Collection
	var $t; $nd : Object
	var $i; $k : Integer
	$t:=This.current()
	$out:=[]
	For ($i; 1; This.itemCount())
		If (This._inNested($i))
			If ($i=$t.nested.from)
				$kids:=[]
				For ($k; $t.nested.from; $t.nested.to)
					$kids.push(This.itemDescriptor($k))
				End for 
				$nd:={name: "fg_nested"; shrink: 0; style: This.nestedStyle(); children: $kids}
				$out.push($nd)
			End if 
		Else 
			$out.push(This.itemDescriptor($i))
		End if 
	End for 
	return $out
	
	// Nom de l'objet que la valeur choisie modifie ("" : le conteneur lui-même) : entouré par FlexGuide_refresh
Function targetName() : Text
	var $t : Object:=This.current()
	Case of 
		: ($t.target="item")
			return This.itemName($t.idx)
		: ($t.target="nested")
			return "fg_nested"
	End case 
	return ""
	
	// ------------------------------------------------------------------------------------------------
	// Textes affichés (traduits) et code AJUI_flex correspondant
	// ------------------------------------------------------------------------------------------------
Function labels($rects : Collection) : Object
	var $l : Object:={}
	var $t : Object:=This.current()
	var $o : Object:=This.currentOption()
	var $name : Text:=($t.group="case") ? This._t("fg_name_"+$t.id) : $t.name
	var $tn : Text:=This.targetName()
	$l.title:=This._t("fg_grp_"+$t.group)+" — "+$name
	$l.index:=This._t("fg_lbl_index"; [Num(This.mTopic.index)+1; This.topics.length])
	$l.explain:=This._t("fg_x_"+$t.id)
	$l.status:=This._t("fg_status_"+$t.status)
	If ($o.css="")
		$l.css:=This._t("fg_lbl_cssNone")
	Else 
		$l.css:=This._t("fg_lbl_css"; [$o.css])
	End if 
	Case of 
		: ($t.target="item")
			$l.target:=This._t("fg_lbl_targetItem"; [$tn])
			$l.itemJson:=$tn+" : "+JSON Stringify(This.itemDescriptor($t.idx))
		: ($t.target="nested")
			$l.target:=This._t("fg_lbl_targetNested"; [$tn])
			$l.itemJson:=$tn+" : "+JSON Stringify({style: This.nestedStyle()})
		Else 
			$l.target:=This._t("fg_lbl_targetContainer")
			$l.itemJson:=This.itemName(1)+" : "+JSON Stringify(This.itemDescriptor(1))
	End case 
	$l.styleJson:="style : "+JSON Stringify(This.containerStyle())
	return $l
