// FlexDemoState — état du formulaire FlexDemo et logique PURE (aucune commande de formulaire).
//
// C'est l'objet passé à DIALOG("FlexDemo"; cs.FlexDemoState.new()) : Form est donc une instance de cette
// classe, et les contrôles du formulaire sont liés à ses propriétés (Form.gap, Form.mDirection…).
//   - les curseurs, cases à cocher et menus modifient directement ces propriétés ;
//   - change($nomObjet) applique la règle propre à chaque contrôle (bornes, charger / enregistrer l'item
//     sélectionné, exemples prédéfinis, ajout / retrait d'item) ;
//   - containerStyle() et layoutItems() fabriquent ce qui est donné à cs.flex.FlexLayout.new() ;
//   - annotations() et labels() calculent les annotations (axes, gap, padding) et les textes affichés.
// Les commandes de formulaire (OBJECT SET VISIBLE, OBJECT SET COORDINATES…) sont dans la méthode FlexDemo_refresh.
// Les mêmes calculs sont exécutés hors 4D par tests/run_flexdemo_tests.py (mini4d).

property maxItems : Integer
property nestFrom : Integer
property nestTo : Integer
property items : Collection
property mDirection : Object
property mWrap : Object
property mJustify : Object
property mAlignItems : Object
property mAlignContent : Object
property mMarginAuto : Object
property mAlignSelf : Object
property mNestDir : Object
property mPreset : Object
property mLang : Object
property gap : Real
property rowGap : Real
property columnGap : Real
property padding : Real
property splitGaps : Boolean
property padAsym : Boolean
property padPct : Boolean
property count : Real
property sel : Real
property nested : Boolean
property nestGrow : Boolean
property annot : Boolean
property sWidth : Real
property sHeight : Real
property sGrow : Real
property sShrink : Real
property sBasis : Real
property sBasisOn : Boolean
property sBasisPct : Boolean
property sMinW : Real
property sMinAuto : Boolean
property sMaxW : Real
property sMinH : Real
property sMaxH : Real
property sWidthPct : Boolean
property sHeightPct : Boolean
property sMargin : Real
property sOrder : Real
property sHidden : Boolean
property lbl : Object
property flex : Object

Class constructor()
	This.maxItems:=12
	This.nestFrom:=4
	This.nestTo:=6
	This.lbl:={}
	// langue de l'interface : choix proposé dans le formulaire (valeurs affichées / codes de langue)
	This.mLang:=This._menuK(["auto"; "fr"; "it"; "en"; "de"; "es"]; [This._t("fd_lang_auto"); "Français"; "Italiano"; "English"; "Deutsch"; "Español"]; "auto")
	This.reset()
	
	// ------------------------------------------------------------------------------------------------
	// Valeurs initiales
	// ------------------------------------------------------------------------------------------------
Function reset()
	var $w : Collection:=[60; 90; 70; 110; 50; 80; 100; 65; 85; 75; 95; 55]
	var $h : Collection:=[30; 40; 30; 50; 30; 36; 44; 30; 38; 30; 46; 34]
	var $i : Integer
	This.items:=[]
	For ($i; 0; This.maxItems-1)
		This.items.push({width: $w[$i]; height: $h[$i]; grow: 0; shrink: 1; basisOn: False; basis: 100; basisPct: False; minW: 0; minAuto: False; maxW: 0; minH: 0; maxH: 0; widthPct: False; heightPct: False; margin: 0; marginAuto: "none"; order: 0; alignSelf: "auto"; hidden: False})
	End for 
	This.mDirection:=This._menu(["row"; "row-reverse"; "column"; "column-reverse"]; "row")
	This.mWrap:=This._menu(["nowrap"; "wrap"; "wrap-reverse"]; "wrap")
	This.mJustify:=This._menu(["flex-start"; "flex-end"; "center"; "space-between"; "space-around"; "space-evenly"]; "flex-start")
	This.mAlignItems:=This._menu(["stretch"; "flex-start"; "flex-end"; "center"; "baseline"]; "flex-start")
	This.mAlignContent:=This._menu(["stretch"; "flex-start"; "flex-end"; "center"; "space-between"; "space-around"; "space-evenly"]; "flex-start")
	// côtés de margin auto : les valeurs techniques (keys) sont données au moteur, les textes affichés (values) sont traduits
	This.mMarginAuto:=This._menuK(["none"; "left"; "right"; "top"; "bottom"; "left+right"; "top+bottom"]; This._tAll(["fd_mar_none"; "fd_mar_left"; "fd_mar_right"; "fd_mar_top"; "fd_mar_bottom"; "fd_mar_leftright"; "fd_mar_topbottom"]); "none")
	This.mAlignSelf:=This._menu(["auto"; "stretch"; "flex-start"; "flex-end"; "center"; "baseline"]; "auto")
	This.mNestDir:=This._menu(["row"; "row-reverse"; "column"; "column-reverse"]; "column")
	This.mPreset:=This._menu(This._tAll(["fd_pre_toolbar"; "fd_pre_grid"; "fd_pre_column"; "fd_pre_ratio"; "fd_pre_shrink"; "fd_pre_order"; "fd_pre_percent"; "fd_pre_nested"; "fd_pre_limits"]); "")
	This.mPreset.index:=-1
	This.gap:=8
	This.rowGap:=8
	This.columnGap:=16
	This.padding:=10
	This.splitGaps:=False
	This.padAsym:=False
	This.padPct:=False
	This.count:=7
	This.sel:=1
	This.nested:=False
	This.nestGrow:=False
	This.annot:=True
	This.load()
	
	// Menu pour une liste déroulante basée sur un objet : {values; index}
Function _menu($values : Collection; $current : Text) : Object
	var $m : Object:={values: $values; index: 0}
	var $i : Integer
	For ($i; 0; $values.length-1)
		If ($values[$i]=$current)
			$m.index:=$i
		End if 
	End for 
	return $m
	
	// Menu dont les textes affichés (values, traduits) sont distincts des valeurs techniques (keys) : {values; keys; index}
Function _menuK($keys : Collection; $labels : Collection; $current : Text) : Object
	var $m : Object:=This._menu($labels; "")
	$m.keys:=$keys
	This._menuSet($m; $current)
	return $m
	
	// Valeur sélectionnée d'un menu : valeur technique (keys) si elle existe, sinon texte affiché (index hors limites : premier)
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
	// Textes traduits : Localized string lit les fichiers Resources/<langue>.lproj/*.xlf du composant (clés : tools/flexdemo_strings.py)
	// ------------------------------------------------------------------------------------------------
	// Texte de la clé (resname XLIFF) dans la langue courante ; %1, %2… sont remplacés par $params. Clé absente de tous les
	// .xlf : Localized string renvoie "" (OK = 0) et on affiche alors la clé elle-même, pour que l'oubli se voie.
Function _t($key : Text; $params : Collection) : Text
	var $t : Text:=Localized string($key)
	var $i : Integer
	If (Length($t)=0)
		return $key
	End if 
	If ($params#Null)
		For ($i; 1; $params.length)
			$t:=Replace string($t; "%"+String($i); String($params[$i-1]))
		End for 
	End if 
	return $t
	
Function _tAll($keys : Collection) : Collection
	var $out : Collection:=[]
	var $k : Text
	For each ($k; $keys)
		$out.push(This._t($k))
	End for each 
	return $out
	
	// Langue de l'interface (code ISO639-1 de Resources/<code>.lproj, ou "auto") : sélectionne l'entrée du menu fd_lang
Function setLanguage($code : Text)
	This._menuSet(This.mLang; $code)
	
Function languageCode() : Text
	return This._menuValue(This.mLang)
	
	// ------------------------------------------------------------------------------------------------
	// Item sélectionné : charger dans les contrôles / enregistrer depuis les contrôles
	// ------------------------------------------------------------------------------------------------
Function itemName($i : Integer) : Text
	return "fd_item_"+String($i)
	
Function selectedItem() : Object
	return This.items[This._clampSel()-1]
	
Function _clampSel() : Integer
	var $s : Integer:=Round(Num(This.sel); 0)
	If ($s<1)
		$s:=1
	End if 
	If ($s>This.maxItems)
		$s:=This.maxItems
	End if 
	return $s
	
Function load()
	var $it : Object:=This.selectedItem()
	This.sWidth:=$it.width
	This.sHeight:=$it.height
	This.sGrow:=$it.grow
	This.sShrink:=$it.shrink
	This.sBasis:=$it.basis
	This.sBasisOn:=$it.basisOn
	This.sBasisPct:=$it.basisPct
	This.sMinW:=$it.minW
	This.sMinAuto:=$it.minAuto
	This.sMaxW:=$it.maxW
	This.sMinH:=$it.minH
	This.sMaxH:=$it.maxH
	This.sWidthPct:=$it.widthPct
	This.sHeightPct:=$it.heightPct
	This.sMargin:=$it.margin
	This.sOrder:=$it.order
	This.sHidden:=$it.hidden
	This._menuSet(This.mMarginAuto; $it.marginAuto)
	This._menuSet(This.mAlignSelf; $it.alignSelf)
	
Function store()
	var $it : Object:=This.selectedItem()
	$it.width:=Num(This.sWidth)
	$it.height:=Num(This.sHeight)
	$it.grow:=Num(This.sGrow)
	$it.shrink:=Num(This.sShrink)
	$it.basis:=Num(This.sBasis)
	$it.basisOn:=This.sBasisOn
	$it.basisPct:=This.sBasisPct
	$it.minW:=Num(This.sMinW)
	$it.minAuto:=This.sMinAuto
	$it.maxW:=Num(This.sMaxW)
	$it.minH:=Num(This.sMinH)
	$it.maxH:=Num(This.sMaxH)
	$it.widthPct:=This.sWidthPct
	$it.heightPct:=This.sHeightPct
	$it.margin:=Num(This.sMargin)
	$it.order:=Num(This.sOrder)
	$it.hidden:=This.sHidden
	$it.marginAuto:=This._menuValue(This.mMarginAuto)
	$it.alignSelf:=This._menuValue(This.mAlignSelf)
	
	// ------------------------------------------------------------------------------------------------
	// Réaction à un contrôle (nom de l'objet de formulaire)
	// ------------------------------------------------------------------------------------------------
Function change($name : Text)
	Case of 
		: ($name="fd_sel")
			This.sel:=This._clampSel()
			This.load()
		: ($name="fd_count")
			This._clampCount(Round(Num(This.count); 0))
		: ($name="fd_add")
			This._clampCount(Num(This.count)+1)
		: ($name="fd_remove")
			This._clampCount(Num(This.count)-1)
		: ($name="fd_reset")
			This.reset()
		: ($name="fd_widthPct")  // bascule px <-> % : valeur de départ raisonnable (25 % ou 80 px)
			This.sWidth:=This.sWidthPct ? 25 : 80
			This.store()
		: ($name="fd_heightPct")
			This.sHeight:=This.sHeightPct ? 30 : 40
			This.store()
		: ($name="fd_padPct")  // padding en % de la largeur du conteneur (3 %) ou en px (10)
			This.padding:=This.padPct ? 3 : 10
		: ($name="fd_preset")
			This.preset(Num(This.mPreset.index))
		Else 
			This.store()
	End case 
	
Function _clampCount($n : Real)
	var $c : Integer:=Round($n; 0)
	If ($c<1)
		$c:=1
	End if 
	If ($c>This.maxItems)
		$c:=This.maxItems
	End if 
	This.count:=$c
	If (This._clampSel()>$c)
		This.sel:=$c
		This.load()
	End if 
	
	// Exemples prédéfinis : repartent des valeurs initiales, puis règlent ce qui fait l'intérêt de l'exemple
Function preset($n : Integer)
	var $keep : Object:=This.mPreset
	var $i : Integer
	This.reset()
	This.mPreset:=$keep
	This.padding:=10
	Case of 
		: ($n=0)  // barre d'outils : le dernier bouton est poussé à droite par une marge auto
			This._menuSet(This.mWrap; "nowrap")
			This._menuSet(This.mAlignItems; "center")
			This.count:=5
			This.gap:=6
			This.padding:=6
			This.items[4].marginAuto:="left"
		: ($n=1)  // grille : tous les items grandissent jusqu'à 140
			This.count:=12
			This.gap:=10
			This._menuSet(This.mAlignContent; "flex-start")
			For ($i; 0; 11)
				This.items[$i].grow:=1
				This.items[$i].maxW:=140
			End for 
		: ($n=2)  // colonne centrée
			This._menuSet(This.mDirection; "column")
			This._menuSet(This.mWrap; "nowrap")
			This._menuSet(This.mJustify; "center")
			This._menuSet(This.mAlignItems; "center")
			This.count:=5
			This.gap:=8
		: ($n=3)  // proportions 1:2:1 avec basis 0
			This._menuSet(This.mWrap; "nowrap")
			This._menuSet(This.mAlignItems; "stretch")
			This.count:=3
			This.gap:=8
			This.items[0].grow:=1
			This.items[1].grow:=2
			This.items[2].grow:=1
			For ($i; 0; 2)
				This.items[$i].basisOn:=True
				This.items[$i].basis:=0
			End for 
		: ($n=4)  // rétrécissement : la somme des largeurs dépasse le conteneur ; l'item 2 ne rétrécit pas
			This._menuSet(This.mWrap; "nowrap")
			This.count:=8
			This.gap:=4
			For ($i; 0; 7)
				This.items[$i].width:=120
			End for 
			This.items[1].shrink:=0
			This.items[3].shrink:=3
		: ($n=5)  // order : les items 5, 6 et 7 passent devant
			This._menuSet(This.mWrap; "nowrap")
			This.count:=7
			This.gap:=6
			This.items[4].order:=-1
			This.items[5].order:=-2
			This.items[6].order:=-3
		: ($n=6)  // pourcentages : 30 % / 70 % moins le gap
			This._menuSet(This.mWrap; "nowrap")
			This.count:=2
			This.gap:=10
			This.items[0].basisOn:=True
			This.items[0].basisPct:=True
			This.items[0].basis:=30
			This.items[1].basisOn:=True
			This.items[1].basisPct:=True
			This.items[1].basis:=70
			This._menuSet(This.mAlignItems; "stretch")
		: ($n=8)  // hauteur min / max, width et height en %, padding en %
			This._menuSet(This.mWrap; "nowrap")
			This._menuSet(This.mAlignItems; "flex-start")
			This.count:=5
			This.gap:=8
			This.padPct:=True
			This.padding:=3
			This.items[0].widthPct:=True
			This.items[0].width:=20
			This.items[1].widthPct:=True
			This.items[1].width:=35
			This.items[2].minH:=150
			This.items[3].maxH:=30
			This.items[4].heightPct:=True
			This.items[4].height:=40
		: ($n=7)  // imbrication : les items 4 à 6 forment un sous-conteneur en colonne
			This._menuSet(This.mWrap; "nowrap")
			This.count:=8
			This.gap:=8
			This._menuSet(This.mAlignItems; "flex-start")
			This.nested:=True
			This.nestGrow:=True
	End case 
	This.sel:=1
	This.load()
	
	// ------------------------------------------------------------------------------------------------
	// Visibilité (objets masqués = ignorés par FlexLayout, comme display: none)
	// ------------------------------------------------------------------------------------------------
Function isVisible($i : Integer) : Boolean
	If ($i>Num(This.count))
		return False
	End if 
	return Not(This.items[$i-1].hidden)
	
Function nestedVisible() : Boolean
	var $i : Integer
	If (Not(This.nested))
		return False
	End if 
	For ($i; This.nestFrom; This.nestTo)
		If (This.isVisible($i))
			return True
		End if 
	End for 
	return False
	
	// Vrai s'il reste au moins un élément visible au premier niveau. Sinon, FlexDemo_refresh n'appelle pas
	// apply() : FlexEngine.layout() avec une collection vide, wrap et alignContent "space-around" fait une
	// division par zéro (constaté avec mini4d, voir docs/fr/flexdemo.md).
Function hasVisibleItems() : Boolean
	var $i : Integer
	For ($i; 1; This.maxItems)
		If (Not(This._inNested($i)))
			If (This.isVisible($i))
				return True
			End if 
		End if 
	End for 
	return This.nestedVisible()
	
	// ------------------------------------------------------------------------------------------------
	// Ce qui est donné à cs.flex.FlexLayout.new("fd_container"; layoutItems(); containerStyle())
	// ------------------------------------------------------------------------------------------------
Function containerStyle() : Object
	var $s : Object:={direction: This._menuValue(This.mDirection); wrap: This._menuValue(This.mWrap); justifyContent: This._menuValue(This.mJustify); alignItems: This._menuValue(This.mAlignItems); alignContent: This._menuValue(This.mAlignContent)}
	var $p : Real:=Num(This.padding)
	If (This.splitGaps)
		$s.rowGap:=Num(This.rowGap)
		$s.columnGap:=Num(This.columnGap)
	Else 
		$s.gap:=Num(This.gap)
	End if 
	If (This.padPct)
		// padding en % : chaque côté est un pourcentage de la LARGEUR du conteneur (FlexEngine._box ; docs/en/properties.md)
		If (This.padAsym)
			$s.padding:={top: String($p)+"%"; right: String($p)+"%"; bottom: String($p)+"%"; left: String($p*3)+"%"}
		Else 
			$s.padding:=String($p)+"%"
		End if 
	Else 
		If (This.padAsym)
			$s.padding:={top: $p; right: $p; bottom: $p; left: $p*3}
		Else 
			$s.padding:=$p
		End if 
	End if 
	return $s
	
Function _inNested($i : Integer) : Boolean
	return This.nested && ($i>=This.nestFrom) && ($i<=This.nestTo)
	
	// Descripteur AJUI_flex d'un item (n° 1..maxItems)
Function itemDescriptor($i : Integer) : Object
	var $it : Object:=This.items[$i-1]
	var $d : Object:={name: This.itemName($i); width: $it.width; height: $it.height; grow: $it.grow; shrink: $it.shrink}
	var $m : Real:=Num($it.margin)
	If ($it.basisOn)
		If ($it.basisPct)
			$d.basis:=String($it.basis)+"%"
		Else 
			$d.basis:=$it.basis
		End if 
	End if 
	If ($it.widthPct)
		$d.width:=String($it.width)+"%"
	End if 
	If ($it.heightPct)
		$d.height:=String($it.height)+"%"
	End if 
	If ($it.minH>0)
		$d.minHeight:=$it.minH
	End if 
	If ($it.maxH>0)
		$d.maxHeight:=$it.maxH
	End if 
	If ($it.minAuto)
		$d.minWidth:="auto"
	Else 
		If ($it.minW>0)
			$d.minWidth:=$it.minW
		End if 
	End if 
	If ($it.maxW>0)
		$d.maxWidth:=$it.maxW
	End if 
	If ($it.marginAuto#"none")
		$d.margin:={top: $m; right: $m; bottom: $m; left: $m}
		If (($it.marginAuto="left") | ($it.marginAuto="left+right"))
			$d.margin.left:="auto"
		End if 
		If (($it.marginAuto="right") | ($it.marginAuto="left+right"))
			$d.margin.right:="auto"
		End if 
		If (($it.marginAuto="top") | ($it.marginAuto="top+bottom"))
			$d.margin.top:="auto"
		End if 
		If (($it.marginAuto="bottom") | ($it.marginAuto="top+bottom"))
			$d.margin.bottom:="auto"
		End if 
	Else 
		If ($m>0)
			$d.margin:=$m
		End if 
	End if 
	If ($it.order#0)
		$d.order:=$it.order
	End if 
	If ($it.alignSelf#"auto")
		$d.alignSelf:=$it.alignSelf
	End if 
	return $d
	
	// Arbre des descripteurs : les items à plat, ou les items nestFrom..nestTo regroupés dans "fd_nested"
Function layoutItems() : Collection
	var $out : Collection:=[]
	var $kids : Collection
	var $nd : Object
	var $i; $k : Integer
	For ($i; 1; This.maxItems)
		If (This._inNested($i))
			If ($i=This.nestFrom)
				$kids:=[]
				For ($k; This.nestFrom; This.nestTo)
					$kids.push(This.itemDescriptor($k))
				End for 
				$nd:={name: "fd_nested"; shrink: 0; style: {direction: This._menuValue(This.mNestDir); gap: 4; padding: 6; alignItems: "flex-start"}; children: $kids}
				If (This.nestGrow)
					$nd.grow:=1
				End if 
				$out.push($nd)
			End if 
		Else 
			$out.push(This.itemDescriptor($i))
		End if 
	End for 
	return $out
	
	// Noms des éléments du premier niveau (items ou fd_nested)
Function topNames() : Collection
	var $out : Collection:=[]
	var $i : Integer
	For ($i; 1; This.maxItems)
		If (This._inNested($i))
			If ($i=This.nestFrom)
				$out.push("fd_nested")
			End if 
		Else 
			$out.push(This.itemName($i))
		End if 
	End for 
	return $out
	
	// ------------------------------------------------------------------------------------------------
	// Annotations : calculées à partir du rectangle du conteneur et des rects rendus par FlexLayout.apply()
	// ------------------------------------------------------------------------------------------------
Function _isRow() : Boolean
	var $d : Text:=This._menuValue(This.mDirection)
	return ($d="row") | ($d="row-reverse")
	
	// gaps effectifs {row; column} : rowGap sépare les lignes (axe vertical), columnGap les colonnes
Function effectiveGaps() : Object
	If (This.splitGaps)
		return {row: Num(This.rowGap); column: Num(This.columnGap)}
	End if 
	return {row: Num(This.gap); column: Num(This.gap)}
	
	// Pourcentage d'une référence : $v % de $ref (même formule que FlexEngine._len)
Function resolvePercent($v : Real; $ref : Real) : Real
	return ($v*$ref)/100
	
	// Padding effectif en px {top; right; bottom; left}. Avec padPct, la valeur est un % de la LARGEUR du conteneur
	// ($cw) sur les quatre côtés, y compris haut et bas (FlexEngine._box appelé avec cbW = largeur du conteneur).
Function effectivePadding($cw : Real) : Object
	var $p : Real:=Num(This.padding)
	If (This.padPct)
		$p:=This.resolvePercent($p; Num($cw))
	End if 
	return {top: $p; right: $p; bottom: $p; left: This.padAsym ? ($p*3) : $p}
	
Function _has($list : Collection; $value : Text) : Boolean
	var $v : Text
	For each ($v; $list)
		If ($v=$value)
			return True
		End if 
	End for each 
	return False
	
	// Tri stable croissant d'une collection d'objets sur une clé numérique
Function _sorted($list : Collection; $key : Text) : Collection
	var $out : Collection:=[]
	var $r : Object
	var $pos : Integer
	For each ($r; $list)
		$pos:=$out.length
		While (($pos>0) && ($out[$pos-1][$key]>$r[$key]))
			$pos:=$pos-1
		End while 
		$out.insert($pos; $r)
	End for each 
	return $out
	
	// Lignes visuelles : une seule en nowrap ; sinon regroupement par recouvrement sur l'axe transversal
Function _lines($tops : Collection; $isRow : Boolean) : Collection
	var $lines : Collection:=[]
	var $cur : Collection:=[]
	var $r : Object
	var $hi; $end : Real
	var $ck : Text:=$isRow ? "top" : "left"
	var $cs : Text:=$isRow ? "height" : "width"
	If ($tops.length=0)
		return $lines
	End if 
	If (This._menuValue(This.mWrap)="nowrap")
		$lines.push($tops)
		return $lines
	End if 
	For each ($r; This._sorted($tops; $ck))
		$end:=$r[$ck]+$r[$cs]
		If ($cur.length=0)
			$cur:=[$r]
			$hi:=$end
		Else 
			If ($r[$ck]<($hi-0.5))
				$cur.push($r)
				If ($end>$hi)
					$hi:=$end
				End if 
			Else 
				$lines.push($cur)
				$cur:=[$r]
				$hi:=$end
			End if 
		End if 
	End for each 
	$lines.push($cur)
	return $lines
	
	// Résultat : {axisMain; axisCross; padding; gapsMain; gapsCross; showGapsMain…}
	//   axisMain / axisCross : {line: {left; top; right; bottom}; arrow: {left; top; right; bottom; text}; forward}
	//   padding : rectangle intérieur (conteneur moins padding)
	//   gapsMain : bandes de gap entre items consécutifs d'une même ligne (au plus maxItems-1)
	//   gapsCross : bandes de gap entre lignes consécutives (indicatif : mesuré entre les items, pas entre les cases de ligne)
Function annotations($c : Object; $rects : Collection) : Object
	var $isRow : Boolean:=This._isRow()
	var $dir : Text:=This._menuValue(This.mDirection)
	var $mainForward : Boolean:=($dir="row") | ($dir="column")
	var $crossForward : Boolean:=(This._menuValue(This.mWrap)#"wrap-reverse")
	var $cr : Real:=$c.left+$c.width
	var $cb : Real:=$c.top+$c.height
	var $hLine : Object:={left: $c.left; top: $c.top-8; right: $cr; bottom: $c.top-8}
	var $vLine : Object:={left: $c.left-8; top: $c.top; right: $c.left-8; bottom: $cb}
	var $a : Object:={}
	$a.axisMain:=This._axis($isRow ? $hLine : $vLine; $isRow; $mainForward)
	$a.axisCross:=This._axis($isRow ? $vLine : $hLine; Not($isRow); $crossForward)
	var $pad : Object:=This.effectivePadding($c.width)
	$a.padding:={left: $c.left+$pad.left; top: $c.top+$pad.top; right: $cr-$pad.right; bottom: $cb-$pad.bottom}
	// padding plus grand que le conteneur (par exemple 60 % de la largeur) : le cadre reste dans le conteneur et
	// devient vide (FlexEngine borne la largeur / hauteur intérieure à 0)
	If ($a.padding.left>$cr)
		$a.padding.left:=$cr
	End if 
	If ($a.padding.top>$cb)
		$a.padding.top:=$cb
	End if 
	If ($a.padding.right<$a.padding.left)
		$a.padding.right:=$a.padding.left
	End if 
	If ($a.padding.bottom<$a.padding.top)
		$a.padding.bottom:=$a.padding.top
	End if 
	// bandes de gap
	var $names : Collection:=This.topNames()
	var $tops : Collection:=[]
	var $r : Object
	For each ($r; $rects)
		If (This._has($names; $r.id))
			$tops.push($r)
		End if 
	End for each 
	var $g : Object:=This.effectiveGaps()
	var $gm : Real:=$isRow ? $g.column : $g.row
	var $gc : Real:=$isRow ? $g.row : $g.column
	var $mk : Text:=$isRow ? "left" : "top"
	var $ms : Text:=$isRow ? "width" : "height"
	var $ck : Text:=$isRow ? "top" : "left"
	var $cs : Text:=$isRow ? "height" : "width"
	var $lines : Collection:=This._lines($tops; $isRow)
	var $line; $sorted : Collection
	var $x; $y : Object
	var $k : Integer
	var $aEnd; $space; $w; $lo; $hi : Real
	var $bands : Collection:=[]
	var $ext : Collection:=[]
	var $e : Object
	For each ($line; $lines)
		$sorted:=This._sorted($line; $mk)
		$e:={cLo: $sorted[0][$ck]; cHi: $sorted[0][$ck]+$sorted[0][$cs]; mLo: $sorted[0][$mk]; mHi: $sorted[0][$mk]+$sorted[0][$ms]}
		For ($k; 0; $sorted.length-2)
			$x:=$sorted[$k]
			$y:=$sorted[$k+1]
			$aEnd:=$x[$mk]+$x[$ms]
			$space:=$y[$mk]-$aEnd
			$w:=($gm<$space) ? $gm : $space
			If (($space>0.5) && ($w>0.5))
				$lo:=($x[$ck]<$y[$ck]) ? $x[$ck] : $y[$ck]
				$hi:=(($x[$ck]+$x[$cs])>($y[$ck]+$y[$cs])) ? ($x[$ck]+$x[$cs]) : ($y[$ck]+$y[$cs])
				If ($isRow)
					$bands.push({left: $aEnd; top: $lo; right: $aEnd+$w; bottom: $hi})
				Else 
					$bands.push({left: $lo; top: $aEnd; right: $hi; bottom: $aEnd+$w})
				End if 
			End if 
		End for 
		For each ($x; $sorted)
			If ($x[$ck]<$e.cLo)
				$e.cLo:=$x[$ck]
			End if 
			If (($x[$ck]+$x[$cs])>$e.cHi)
				$e.cHi:=$x[$ck]+$x[$cs]
			End if 
			If ($x[$mk]<$e.mLo)
				$e.mLo:=$x[$mk]
			End if 
			If (($x[$mk]+$x[$ms])>$e.mHi)
				$e.mHi:=$x[$mk]+$x[$ms]
			End if 
		End for each 
		$ext.push($e)
	End for each 
	$a.gapsMain:=$bands
	// bandes entre lignes
	var $cross : Collection:=[]
	var $e1; $e2 : Object
	For ($k; 0; $ext.length-2)
		$e1:=$ext[$k]
		$e2:=$ext[$k+1]
		$space:=$e2.cLo-$e1.cHi
		$w:=($gc<$space) ? $gc : $space
		If (($space>0.5) && ($w>0.5))
			$lo:=($e1.mLo<$e2.mLo) ? $e1.mLo : $e2.mLo
			$hi:=($e1.mHi>$e2.mHi) ? $e1.mHi : $e2.mHi
			If ($isRow)
				$cross.push({left: $lo; top: $e1.cHi; right: $hi; bottom: $e1.cHi+$w})
			Else 
				$cross.push({left: $e1.cHi; top: $lo; right: $e1.cHi+$w; bottom: $hi})
			End if 
		End if 
	End for 
	$a.gapsCross:=$cross
	return $a
	
	// minHeight / maxHeight de l'item $i (0 = non défini). Si min > max, min l'emporte : FlexEngine._clamp applique
	// d'abord le max puis le min (comme CSS).
Function limits($i : Integer) : Object
	var $it : Object:=This.items[$i-1]
	var $min : Real:=Num($it.minH)
	var $max : Real:=Num($it.maxH)
	return {minH: $min; maxH: $max; conflict: (($min>0) && ($max>0) && ($min>$max))}
	
	// Hauteur après application des limites (même règle que FlexEngine._clamp : max d'abord, puis min, jamais < 0)
Function clampHeight($h : Real; $i : Integer) : Real
	var $l : Object:=This.limits($i)
	var $r : Real:=$h
	If (($l.maxH>0) && ($r>$l.maxH))
		$r:=$l.maxH
	End if 
	If (($l.minH>0) && ($r<$l.minH))
		$r:=$l.minH
	End if 
	If ($r<0)
		$r:=0
	End if 
	return $r
	
	// Annotations des limites de hauteur de l'item $i dont le rect rendu est $r : un trait à top + minHeight
	// (min) et un trait à top + maxHeight (max), un peu plus larges que l'item. Null si la limite n'est pas définie.
Function limitLines($r : Object; $i : Integer) : Object
	var $l : Object:=This.limits($i)
	var $out : Object:={min: Null; max: Null}
	If ($l.minH>0)
		$out.min:={left: $r.left-6; top: $r.top+$l.minH; right: $r.left+$r.width+6; bottom: $r.top+$l.minH}
	End if 
	If ($l.maxH>0)
		$out.max:={left: $r.left-6; top: $r.top+$l.maxH; right: $r.left+$r.width+6; bottom: $r.top+$l.maxH}
	End if 
	return $out
	
	// Axe : ligne + pointe de flèche (texte). $horizontal : la ligne est horizontale ; $forward : sens gauche→droite / haut→bas
Function _axis($line : Object; $horizontal : Boolean; $forward : Boolean) : Object
	var $arrow : Object
	If ($horizontal)
		If ($forward)
			$arrow:={left: $line.right-14; top: $line.top-7; right: $line.right; bottom: $line.top+7; text: "►"}
		Else 
			$arrow:={left: $line.left; top: $line.top-7; right: $line.left+14; bottom: $line.top+7; text: "◄"}
		End if 
	Else 
		If ($forward)
			$arrow:={left: $line.left-7; top: $line.bottom-14; right: $line.left+7; bottom: $line.bottom; text: "▼"}
		Else 
			$arrow:={left: $line.left-7; top: $line.top; right: $line.left+7; bottom: $line.top+14; text: "▲"}
		End if 
	End if 
	return {line: $line; arrow: $arrow; forward: $forward}
	
	// ------------------------------------------------------------------------------------------------
	// Textes affichés (libellés des curseurs, légende des annotations, valeurs données à AJUI_flex)
	// ------------------------------------------------------------------------------------------------
Function _senseText($horizontal : Boolean; $forward : Boolean) : Text
	If ($horizontal)
		return This._t($forward ? "fd_lbl_ltr" : "fd_lbl_rtl")
	End if 
	return This._t($forward ? "fd_lbl_ttb" : "fd_lbl_btt")
	
Function labels($rects : Collection; $c : Object) : Object
	var $l : Object:={}
	var $it : Object:=This.selectedItem()
	var $isRow : Boolean:=This._isRow()
	var $dir : Text:=This._menuValue(This.mDirection)
	var $mainForward : Boolean:=($dir="row") | ($dir="column")
	var $crossForward : Boolean:=(This._menuValue(This.mWrap)#"wrap-reverse")
	var $g : Object:=This.effectiveGaps()
	var $cw : Real:=($c=Null) ? 0 : Num($c.width)
	var $pad : Object:=This.effectivePadding($cw)
	var $i : Integer:=This._clampSel()
	var $r : Object
	var $found : Text:=""
	$l.gap:="gap : "+String(Num(This.gap))+" px"
	$l.rowGap:="rowGap : "+String(Num(This.rowGap))+" px"
	$l.columnGap:="columnGap : "+String(Num(This.columnGap))+" px"
	If (This.padPct)
		$l.padding:="padding : "+String(Num(This.padding))+" % (= "+String(Round($pad.top; 1))+" px)"
	Else 
		$l.padding:="padding : "+String(Num(This.padding))+" px"
	End if 
	$l.count:=This._t("fd_lbl_count"; [Num(This.count); This.maxItems])
	$l.sel:=This._t("fd_lbl_sel"; [$i])
	$l.selTitle:=This._t("fd_lbl_selTitle"; [This.itemName($i)])
	$l.width:="width : "+String(Num(This.sWidth))+(This.sWidthPct ? (" % "+This._t("fd_lbl_pctInner")) : " px")
	$l.height:="height : "+String(Num(This.sHeight))+(This.sHeightPct ? (" % "+This._t("fd_lbl_pctInner")) : " px")
	$l.minH:=(Num(This.sMinH)>0) ? ("minHeight : "+String(Num(This.sMinH))+" px") : ("minHeight : "+This._t("fd_lbl_none"))
	$l.maxH:=(Num(This.sMaxH)>0) ? ("maxHeight : "+String(Num(This.sMaxH))+" px") : ("maxHeight : "+This._t("fd_lbl_none"))
	If ((Num(This.sMinH)>0) && (Num(This.sMaxH)>0) && (Num(This.sMinH)>Num(This.sMaxH)))
		$l.maxH:=$l.maxH+" "+This._t("fd_lbl_minWins")
	End if 
	$l.grow:="grow : "+String(Num(This.sGrow))
	$l.shrink:="shrink : "+String(Num(This.sShrink))
	If (This.sBasisOn)
		$l.basis:="basis : "+String(Num(This.sBasis))+(This.sBasisPct ? " %" : " px")
	Else 
		$l.basis:="basis : auto (= width)"
	End if 
	If (This.sMinAuto)
		$l.minW:="minWidth : auto"
	Else 
		$l.minW:="minWidth : "+String(Num(This.sMinW))+" px"
	End if 
	$l.maxW:=(Num(This.sMaxW)>0) ? ("maxWidth : "+String(Num(This.sMaxW))+" px") : ("maxWidth : "+This._t("fd_lbl_none"))
	$l.margin:="margin : "+String(Num(This.sMargin))+" px"
	$l.order:="order : "+String(Num(This.sOrder))
	// annotations
	$l.axMain:=This._t("fd_lbl_axMain"; [$dir; This._senseText($isRow; $mainForward)])
	$l.axCross:=This._t("fd_lbl_axCross"; [This._senseText(Not($isRow); $crossForward)])
	$l.axGap:=This._t("fd_lbl_axGap"; [$g.row; $g.column])
	$l.axPad:=This._t("fd_lbl_axPad"; [Round($pad.top; 1); Round($pad.right; 1); Round($pad.bottom; 1); Round($pad.left; 1)])+(This.padPct ? (" "+This._t("fd_lbl_axPadPct")) : "")
	If (This.annot)
		$l.arrMain:=This._axis({left: 0; top: 0; right: 0; bottom: 0}; $isRow; $mainForward).arrow.text
		$l.arrCross:=This._axis({left: 0; top: 0; right: 0; bottom: 0}; Not($isRow); $crossForward).arrow.text
	Else 
		$l.arrMain:=""
		$l.arrCross:=""
	End if 
	// valeurs données à AJUI_flex
	$l.styleJson:="style : "+JSON Stringify(This.containerStyle())
	For each ($r; $rects)
		If ($r.id=This.itemName($i))
			$found:="   "+This._t("fd_lbl_rect"; [Round($r.left; 0); Round($r.top; 0); Round($r.width; 0); Round($r.height; 0)])
		End if 
	End for each 
	If ($found="")
		$found:="   "+This._t("fd_lbl_hiddenItem")
		If ($i>Num(This.count))
			$found:="   "+This._t("fd_lbl_beyond")
		End if 
	End if 
	$l.itemJson:=This.itemName($i)+" : "+JSON Stringify(This.itemDescriptor($i))+$found
	return $l
