// AlignmentModel — traduction PURE (aucune commande de formulaire) d'une définition AJUI_Alignment
// (format historique, voir 4D_Flex_Alignment_PROTO.json) vers les descripteurs de AJUI_flex (cs.flex).
//
// Les valeurs par défaut de l'ancien moteur (AJUI_Flexbox_prepareItems) sont conservées :
//   - minWidth / minHeight  = taille idéale de l'objet (OBJECT GET BEST SIZE) si non définies
//   - taille suggérée       = width / height, sinon le minimum ; bornée par [min ; max]
//   - maxWidth / maxHeight  = taille suggérée si non définies (donc l'objet ne grandit pas)
//   - margin, padding       = 0 ; paddingX / marginX prennent le pas sur padding / margin
//   - direction row, wrap nowrap, justifyContent flex-start
//   - alignItems / alignContent : flex-start (l'ancien moteur n'alignait pas l'axe transversal ;
//     AJUI_flex a stretch par défaut, d'où le choix explicite ici)
//   - répartition : les objets grandissent / rétrécissent d'une QUANTITÉ ÉGALE (pas proportionnelle à
//     leur taille), entre leur min et leur max ; en mode wrap, ni grow ni shrink (l'ancien moteur
//     ne coupait les lignes que sur la taille suggérée)
//   - order : ordre historique (order*10-1 contre (position+1)*10), converti en rang
//
// Propriétés optionnelles nouvelles (absentes de l'ancien format, ignorées si absentes) :
//   conteneur : gap, rowGap, columnGap, alignItems, alignContent, distribution ("equal" | "css")
//   item      : grow, shrink, basis, alignSelf ; margin peut valoir "auto" ou un objet {top; right; bottom; left}

Class constructor()
	
	// Style du conteneur pour FlexEngine
Function style($def : Object) : Object
	var $s : Object:={}
	$s.direction:=($def.direction=Null) ? "row" : $def.direction
	$s.wrap:=($def.wrap=Null) ? "nowrap" : $def.wrap
	$s.justifyContent:=($def.justifyContent=Null) ? "flex-start" : $def.justifyContent
	$s.alignItems:=($def.alignItems=Null) ? "flex-start" : $def.alignItems
	$s.alignContent:=($def.alignContent=Null) ? "flex-start" : $def.alignContent
	If ($def.gap#Null)
		$s.gap:=$def.gap
	End if 
	If ($def.rowGap#Null)
		$s.rowGap:=$def.rowGap
	End if 
	If ($def.columnGap#Null)
		$s.columnGap:=$def.columnGap
	End if 
	var $p : Variant:=($def.padding=Null) ? 0 : $def.padding
	$s.padding:={top: This._pick($def.paddingTop; $p); right: This._pick($def.paddingRight; $p); bottom: This._pick($def.paddingBottom; $p); left: This._pick($def.paddingLeft; $p)}
	return $s
	
	// Un item est un conteneur imbriqué si display = "flex" et s'il a des items (comme AJUI_Flexbox_apply)
Function isContainer($def : Object) : Boolean
	If ($def.display#"flex")
		return False
	End if 
	If (Value type($def.items)#Is collection)
		return False
	End if 
	return ($def.items.length>0)
	
	// Arbre de descripteurs pour FlexLayout (noms d'objets = id). Les valeurs brutes de l'item sont
	// conservées ; resolve() les remplace ensuite par les valeurs calculées (une fois les tailles mesurées).
Function skeleton($items : Collection) : Collection
	var $out : Collection:=[]
	var $it; $d : Object
	var $sorted : Collection:=This.sortItems($items)
	For each ($it; $sorted)
		$d:=OB Copy($it)
		$d.name:=($it.id=Null) ? "" : $it.id
		If (This.isContainer($it))
			$d.style:=This.style($it)
			$d.children:=This.skeleton($it.items)
			OB REMOVE($d; "items")
		End if 
		$out.push($d)
	End for each 
	return $out
	
	// Ordre historique : clé = order*10-1 si order est défini, sinon (position+1)*10 ; tri stable.
	// Le rang obtenu est écrit dans "order" (le moteur trie ensuite de façon stable sur ce rang).
Function sortItems($items : Collection) : Collection
	var $keyed : Collection:=[]
	var $i; $j : Integer
	For ($i; 0; $items.length-1)
		$keyed.push({key: ($items[$i].order=Null) ? (($i+1)*10) : (($items[$i].order*10)-1); item: $items[$i]})
	End for 
	// tri par insertion (stable)
	var $out : Collection:=[]
	var $placed : Boolean
	For ($i; 0; $keyed.length-1)
		$placed:=False
		For ($j; 0; $out.length-1)
			If ($keyed[$i].key<$out[$j].key)
				$out.insert($j; $keyed[$i])
				$placed:=True
				break
			End if 
		End for 
		If (Not($placed))
			$out.push($keyed[$i])
		End if 
	End for 
	var $result : Collection:=[]
	var $it : Object
	For ($i; 0; $out.length-1)
		$it:=OB Copy($out[$i].item)
		$it.order:=$i
		$result.push($it)
	End for 
	return $result
	
	// Valeurs calculées d'un item (équivalent de AJUI_Flexbox_prepareItems), écrites dans le descripteur $d.
	//   $bestW / $bestH : taille idéale mesurée de l'objet
	//   $parent         : style du conteneur parent (résultat de style())
	//   $isNode         : l'item est un conteneur imbriqué
	//   $distribution   : "equal" (historique) ou "css" (shrink pondéré par la taille, comme CSS)
Function resolve($d : Object; $bestW : Real; $bestH : Real; $parent : Object; $isNode : Boolean; $distribution : Text)
	// margin : nombre (cas historique) -> marginTop/Right/Bottom/Left le complètent ;
	// "auto" ou objet {top; right; bottom; left} (nouveau) -> passé tel quel à AJUI_flex
	var $rawMargin : Boolean:=((Value type($d.margin)=Is text) | (Value type($d.margin)=Is object))
	var $m : Real:=$rawMargin ? 0 : This._num($d.margin)
	var $mt : Real:=This._pick($d.marginTop; $m)
	var $mr : Real:=This._pick($d.marginRight; $m)
	var $mb : Real:=This._pick($d.marginBottom; $m)
	var $ml : Real:=This._pick($d.marginLeft; $m)
	
	var $minW : Real:=($d.minWidth=Null) ? $bestW : $d.minWidth
	var $minH : Real:=($d.minHeight=Null) ? $bestH : $d.minHeight
	var $w : Real:=($d.width=Null) ? $minW : $d.width
	var $h : Real:=($d.height=Null) ? $minH : $d.height
	If ($w<$minW)
		$w:=$minW
	End if 
	If ($h<$minH)
		$h:=$minH
	End if 
	var $maxW : Real:=($d.maxWidth=Null) ? $w : $d.maxWidth
	var $maxH : Real:=($d.maxHeight=Null) ? $h : $d.maxHeight
	If ($maxW<$minW)
		$maxW:=$minW
	End if 
	If ($maxH<$minH)
		$maxH:=$minH
	End if 
	If ($w>$maxW)
		$w:=$maxW
	End if 
	If ($h>$maxH)
		$h:=$maxH
	End if 
	
	var $isRow : Boolean:=(($parent.direction="row") | ($parent.direction="row-reverse"))
	// axe transversal : un conteneur imbriqué prend au moins sa taille suggérée (son contenu ne le fait pas rétrécir)
	var $minCrossW : Real:=($isNode & Not($isRow)) ? $w : $minW
	var $minCrossH : Real:=($isNode & $isRow) ? $h : $minH
	
	$d.width:=$w
	$d.height:=$h
	$d.minWidth:=$minCrossW
	$d.maxWidth:=$maxW
	$d.minHeight:=$minCrossH
	$d.maxHeight:=$maxH
	If (Not($rawMargin))
		$d.margin:={top: $mt; right: $mr; bottom: $mb; left: $ml}
	End if 
	
	// grow / shrink (valeurs explicites prioritaires).
	// Répartition "equal" (historique) : CSS pondère le retrait par shrink × taille de base ; avec shrink = C / taille
	// (C = 100000, bien au-dessus de toute taille de formulaire) chaque item flexible perd donc la MÊME quantité.
	// Le facteur reste >= 1 : sinon CSS (§9.7, somme des facteurs < 1) ne distribuerait qu'une fraction de l'espace.
	var $mainSize : Real:=$isRow ? $w : $h
	var $mainMin : Real:=$isRow ? $minW : $minH
	var $mainMax : Real:=$isRow ? $maxW : $maxH
	var $inner : Real:=$mainSize
	If ($isNode)
		var $np : Object:=$d.style.padding
		$inner:=$mainSize-($isRow ? (This._num($np.left)+This._num($np.right)) : (This._num($np.top)+This._num($np.bottom)))
	End if 
	If ($d.grow=Null)
		$d.grow:=(($parent.wrap="nowrap") & ($mainMax>$mainSize)) ? 1 : 0
	End if 
	If ($d.shrink=Null)
		If (($parent.wrap="nowrap") & ($mainMin<$mainSize))
			$d.shrink:=($distribution="css") ? 1 : (100000/This._max(1; $inner))
		Else 
			$d.shrink:=0
		End if 
	End if 
	
	// ----------------------------------------------------------------------------
Function _pick($specific : Variant; $general : Variant) : Variant
	return ($specific=Null) ? $general : $specific
	
Function _num($v : Variant) : Real
	return (Value type($v)=Is real) ? $v : 0
	
Function _max($a : Real; $b : Real) : Real
	return ($a>$b) ? $a : $b
