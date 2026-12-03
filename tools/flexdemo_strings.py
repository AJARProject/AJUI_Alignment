"""Catalogue des chaînes visibles de FlexDemo : UNE clé stable par chaîne, cinq langues (fr = langue source / référence).
Source de vérité des fichiers Resources/<langue>.lproj/FlexDemo.xlf (générés par tools/gen_xlf.py et vérifiés par
tools/check_xlf.py). Les clés sont des resname XLIFF : la référence dans un formulaire ou un menu est « :xliff:<clé> »,
dans le code Localized string("<clé>") (via FlexDemoState._t). %1, %2… sont des paramètres remplacés par le code.
Ne sont PAS traduits : les noms de propriétés AJUI_flex / CSS (gap, padding, grow, minWidth…), les valeurs CSS des menus
(row, wrap, flex-start…), les noms d'objets et de méthodes, les valeurs envoyées au moteur.
Champs : (clé, groupe, fr, en, it, de, es). Un texte identique dans toutes les langues est volontaire (nom propre,
symbole) : voir SAME_OK."""

LANGS = ["fr", "en", "it", "de", "es"]
REFERENCE = "fr"

# clés dont le texte est volontairement identique dans toutes les langues (nom de produit, symbole)
SAME_OK = {"fd_win_title"}

ROWS = [
    # ---- fenêtre et menus -------------------------------------------------------------------------
    ("fd_win_title", "Form", "AJUI_Alignment — FlexDemo", "AJUI_Alignment — FlexDemo", "AJUI_Alignment — FlexDemo", "AJUI_Alignment — FlexDemo", "AJUI_Alignment — FlexDemo"),
    ("fd_menu_demo", "Menus", "Démo", "Demo", "Demo", "Demo", "Demo"),
    ("fd_menu_testForm", "Menus", "Formulaire de test", "Test form", "Modulo di prova", "Testformular", "Formulario de prueba"),
    ("fd_menu_xliffPro", "Menus", "Ouvrir XLIFF Pro", "Open XLIFF Pro", "Apri XLIFF Pro", "XLIFF Pro öffnen", "Abrir XLIFF Pro"),
    ("fd_lbl_xliffMissing", "Messages", "Le composant « 4DPop XLIFF Pro » n'est pas chargé. Vérifiez dependencies.json et relancez le projet.", "The “4DPop XLIFF Pro” component is not loaded. Check dependencies.json and reopen the project.", "Il componente “4DPop XLIFF Pro” non è caricato. Controllare dependencies.json e riaprire il progetto.", "Die Komponente „4DPop XLIFF Pro“ ist nicht geladen. Prüfen Sie dependencies.json und öffnen Sie das Projekt erneut.", "El componente «4DPop XLIFF Pro» no está cargado. Compruebe dependencies.json y vuelva a abrir el proyecto."),

    # ---- titres de section ------------------------------------------------------------------------
    ("fd_sec_container", "Form", "CONTENEUR (style)", "CONTAINER (style)", "CONTENITORE (style)", "CONTAINER (style)", "CONTENEDOR (style)"),
    ("fd_sec_items", "Form", "ITEMS", "ITEMS", "ELEMENTI", "ELEMENTE", "ELEMENTOS"),
    ("fd_sec_preset", "Form", "EXEMPLES PRÉDÉFINIS", "PRESET EXAMPLES", "ESEMPI PREDEFINITI", "VORGEGEBENE BEISPIELE", "EJEMPLOS PREDEFINIDOS"),
    ("fd_sec_display", "Form", "AFFICHAGE", "DISPLAY", "VISUALIZZAZIONE", "ANZEIGE", "VISUALIZACIÓN"),
    ("fd_sec_nest", "Form", "IMBRICATION", "NESTING", "ANNIDAMENTO", "VERSCHACHTELUNG", "ANIDAMIENTO"),
    ("fd_sec_lim", "Form", "HAUTEUR MIN / MAX ET POURCENTAGES", "MIN / MAX HEIGHT AND PERCENTAGES", "ALTEZZA MIN / MAX E PERCENTUALI", "MIN-/MAX-HÖHE UND PROZENTWERTE", "ALTURA MÍN. / MÁX. Y PORCENTAJES"),

    # ---- légendes de champs -----------------------------------------------------------------------
    ("fd_cap_lang", "Form", "Langue", "Language", "Lingua", "Sprache", "Idioma"),
    ("fd_lang_auto", "Form", "Automatique", "Automatic", "Automatica", "Automatisch", "Automático"),

    # ---- cases à cocher ---------------------------------------------------------------------------
    ("fd_chk_splitGaps", "Form", "rowGap / columnGap séparés", "separate rowGap / columnGap", "rowGap / columnGap separati", "rowGap / columnGap getrennt", "rowGap / columnGap por separado"),
    ("fd_chk_padAsym", "Form", "padding gauche × 3 (en objet)", "left padding × 3 (as object)", "padding sinistro × 3 (come oggetto)", "Padding links × 3 (als Objekt)", "padding izquierdo × 3 (como objeto)"),
    ("fd_chk_padPct", "Form", "padding en % de la largeur du conteneur", "padding in % of the container width", "padding in % della larghezza del contenitore", "Padding in % der Container-Breite", "padding en % del ancho del contenedor"),
    ("fd_chk_annot", "Form", "Annotations (axes, gap, padding, limites)", "Annotations (axes, gap, padding, limits)", "Annotazioni (assi, gap, padding, limiti)", "Hilfslinien (Achsen, gap, padding, Grenzen)", "Anotaciones (ejes, gap, padding, límites)"),
    ("fd_chk_basisOn", "Form", "basis défini", "basis set", "basis impostato", "basis gesetzt", "basis definido"),
    ("fd_chk_basisPct", "Form", "basis en %", "basis in %", "basis in %", "basis in %", "basis en %"),
    ("fd_chk_hidden", "Form", "masquer l'item (ignoré, comme display: none)", "hide the item (ignored, like display: none)", "nascondi elemento (come display: none)", "Element ausblenden (wie display: none)", "ocultar elemento (como display: none)"),
    ("fd_chk_nestedOn", "Form", "items 4 à 6 dans un sous-conteneur", "items 4 to 6 in a nested container", "elementi da 4 a 6 in un contenitore annidato", "Elemente 4–6 in einem Unter-Container", "elementos 4 a 6 en un contenedor anidado"),
    ("fd_chk_nestGrow", "Form", "sous-conteneur grow : 1", "nested container grow: 1", "contenitore annidato grow: 1", "Unter-Container grow: 1", "contenedor anidado grow: 1"),
    ("fd_chk_widthPct", "Form", "width en %", "width in %", "width in %", "width in %", "width en %"),
    ("fd_chk_heightPct", "Form", "height en %", "height in %", "height in %", "height in %", "height en %"),

    # ---- boutons ----------------------------------------------------------------------------------
    ("fd_btn_add", "Form", "+ item", "+ item", "+ elemento", "+ Element", "+ elemento"),
    ("fd_btn_remove", "Form", "− item", "− item", "− elemento", "− Element", "− elemento"),
    ("fd_btn_reset", "Form", "Réinitialiser", "Reset", "Ripristina", "Zurücksetzen", "Restablecer"),
    ("fd_btn_relaunch", "Form", "Ouvrir une autre fenêtre FlexDemo", "Open another FlexDemo window", "Apri un'altra finestra FlexDemo", "Weiteres FlexDemo-Fenster öffnen", "Abrir otra ventana de FlexDemo"),

    # ---- textes d'aide fixes ----------------------------------------------------------------------
    ("fd_hlp_resize", "Form", "Redimensionne la fenêtre : la mise en page est recalculée (On Resize).", "Resize the window: the layout is recalculated (On Resize).", "Ridimensiona la finestra: il layout viene ricalcolato (On Resize).", "Fenstergröße ändern: Das Layout wird neu berechnet (On Resize).", "Cambia el tamaño de la ventana: el diseño se recalcula (On Resize)."),
    ("fd_hlp_legend", "Form", "Bandes rouges = gap · cadre vert pointillé = zone intérieure (après padding) · cadre rose = item sélectionné · traits turquoise / violet = minHeight / maxHeight de l'item",
        "Red bands = gap · dotted green frame = inner area (after padding) · pink frame = selected item · teal / purple lines = minHeight / maxHeight of the item",
        "Bande rosse = gap · cornice verde tratteggiata = area interna (dopo il padding) · cornice rosa = elemento selezionato · linee turchese / viola = minHeight / maxHeight dell'elemento",
        "Rote Bänder = gap · grün gepunkteter Rahmen = Innenbereich (nach padding) · rosa Rahmen = gewähltes Element · türkise / violette Linien = minHeight / maxHeight des Elements",
        "Bandas rojas = gap · marco verde punteado = área interior (tras el padding) · marco rosa = elemento seleccionado · líneas turquesa / violeta = minHeight / maxHeight del elemento"),

    # ---- exemples prédéfinis ----------------------------------------------------------------------
    ("fd_pre_toolbar", "Presets", "Barre d'outils (marge auto)", "Toolbar (auto margin)", "Barra degli strumenti (margine auto)", "Symbolleiste (automatischer Rand)", "Barra de herramientas (margen auto)"),
    ("fd_pre_grid", "Presets", "Grille avec retour à la ligne", "Grid with wrapping", "Griglia con a capo automatico", "Raster mit Zeilenumbruch", "Cuadrícula con salto de línea"),
    ("fd_pre_column", "Presets", "Colonne centrée", "Centered column", "Colonna centrata", "Zentrierte Spalte", "Columna centrada"),
    ("fd_pre_ratio", "Presets", "Proportions 1:2:1 (grow)", "1:2:1 proportions (grow)", "Proporzioni 1:2:1 (grow)", "Proportionen 1:2:1 (grow)", "Proporciones 1:2:1 (grow)"),
    ("fd_pre_shrink", "Presets", "Rétrécissement (shrink)", "Shrinking (shrink)", "Riduzione (shrink)", "Schrumpfen (shrink)", "Reducción (shrink)"),
    ("fd_pre_order", "Presets", "Ordre (order)", "Order (order)", "Ordine (order)", "Reihenfolge (order)", "Orden (order)"),
    ("fd_pre_percent", "Presets", "Pourcentages (basis)", "Percentages (basis)", "Percentuali (basis)", "Prozentwerte (basis)", "Porcentajes (basis)"),
    ("fd_pre_nested", "Presets", "Imbrication (sous-conteneur)", "Nesting (nested container)", "Annidamento (contenitore annidato)", "Verschachtelung (Unter-Container)", "Anidamiento (contenedor anidado)"),
    ("fd_pre_limits", "Presets", "Hauteur min / max et pourcentages", "Min / max height and percentages", "Altezza min / max e percentuali", "Min-/Max-Höhe und Prozentwerte", "Altura mín. / máx. y porcentajes"),

    # ---- valeurs du menu « margin auto » ----------------------------------------------------------
    ("fd_mar_none", "Menus", "aucune", "none", "nessuna", "keine", "ninguna"),
    ("fd_mar_left", "Menus", "gauche", "left", "sinistra", "links", "izquierda"),
    ("fd_mar_right", "Menus", "droite", "right", "destra", "rechts", "derecha"),
    ("fd_mar_top", "Menus", "haut", "top", "alto", "oben", "arriba"),
    ("fd_mar_bottom", "Menus", "bas", "bottom", "basso", "unten", "abajo"),
    ("fd_mar_leftright", "Menus", "gauche + droite", "left + right", "sinistra + destra", "links + rechts", "izquierda + derecha"),
    ("fd_mar_topbottom", "Menus", "haut + bas", "top + bottom", "alto + basso", "oben + unten", "arriba + abajo"),

    # ---- bulles d'aide (help tips) ----------------------------------------------------------------
    ("fd_tip_direction", "Tooltips", "flex-direction : axe principal", "flex-direction: main axis", "flex-direction: asse principale", "flex-direction: Hauptachse", "flex-direction: eje principal"),
    ("fd_tip_wrap", "Tooltips", "flex-wrap : retour à la ligne (wrap-reverse inverse l'axe transversal)", "flex-wrap: line wrapping (wrap-reverse reverses the cross axis)", "flex-wrap: a capo automatico (wrap-reverse inverte l'asse trasversale)", "flex-wrap: Zeilenumbruch (wrap-reverse kehrt die Querachse um)", "flex-wrap: salto de línea (wrap-reverse invierte el eje transversal)"),
    ("fd_tip_justify", "Tooltips", "justify-content : répartition sur l'axe principal", "justify-content: distribution along the main axis", "justify-content: distribuzione sull'asse principale", "justify-content: Verteilung auf der Hauptachse", "justify-content: distribución en el eje principal"),
    ("fd_tip_alignItems", "Tooltips", "align-items : alignement sur l'axe transversal (baseline se comporte comme flex-start)", "align-items: alignment on the cross axis (baseline behaves like flex-start)", "align-items: allineamento sull'asse trasversale (baseline si comporta come flex-start)", "align-items: Ausrichtung auf der Querachse (baseline verhält sich wie flex-start)", "align-items: alineación en el eje transversal (baseline se comporta como flex-start)"),
    ("fd_tip_alignContent", "Tooltips", "align-content : répartition des lignes (n'a d'effet qu'avec wrap)", "align-content: distribution of the lines (only has an effect with wrap)", "align-content: distribuzione delle righe (ha effetto solo con wrap)", "align-content: Verteilung der Zeilen (wirkt nur mit wrap)", "align-content: distribución de las líneas (solo tiene efecto con wrap)"),
    ("fd_tip_gap", "Tooltips", "gap : espace entre les items (lignes et colonnes)", "gap: space between items (rows and columns)", "gap: spazio tra gli elementi (righe e colonne)", "gap: Abstand zwischen den Elementen (Zeilen und Spalten)", "gap: espacio entre elementos (filas y columnas)"),
    ("fd_tip_splitGaps", "Tooltips", "Remplace gap par rowGap (entre lignes) et columnGap (entre colonnes)", "Replaces gap with rowGap (between rows) and columnGap (between columns)", "Sostituisce gap con rowGap (tra le righe) e columnGap (tra le colonne)", "Ersetzt gap durch rowGap (zwischen Zeilen) und columnGap (zwischen Spalten)", "Sustituye gap por rowGap (entre filas) y columnGap (entre columnas)"),
    ("fd_tip_rowGap", "Tooltips", "rowGap : espace entre les lignes (prime sur gap)", "rowGap: space between rows (overrides gap)", "rowGap: spazio tra le righe (ha la precedenza su gap)", "rowGap: Abstand zwischen den Zeilen (hat Vorrang vor gap)", "rowGap: espacio entre filas (prevalece sobre gap)"),
    ("fd_tip_columnGap", "Tooltips", "columnGap : espace entre les colonnes (prime sur gap)", "columnGap: space between columns (overrides gap)", "columnGap: spazio tra le colonne (ha la precedenza su gap)", "columnGap: Abstand zwischen den Spalten (hat Vorrang vor gap)", "columnGap: espacio entre columnas (prevalece sobre gap)"),
    ("fd_tip_padding", "Tooltips", "padding du conteneur (px, ou % de la largeur du conteneur si la case ci-dessous est cochée)", "Container padding (px, or % of the container width if the box below is checked)", "padding del contenitore (px, oppure % della larghezza del contenitore se la casella sotto è selezionata)", "Padding des Containers (px oder % der Container-Breite, wenn das Kästchen darunter aktiviert ist)", "padding del contenedor (px, o % del ancho del contenedor si la casilla de abajo está marcada)"),
    ("fd_tip_padAsym", "Tooltips", "Donne padding sous forme d'objet : left = 3 × padding", "Gives padding as an object: left = 3 × padding", "Fornisce padding come oggetto: left = 3 × padding", "Übergibt padding als Objekt: left = 3 × padding", "Da padding como objeto: left = 3 × padding"),
    ("fd_tip_padPct", "Tooltips", "padding: \"NN%\" : chaque côté (haut et bas aussi) est un % de la LARGEUR du conteneur", "padding: \"NN%\": each side (top and bottom too) is a % of the container WIDTH", "padding: \"NN%\": ogni lato (anche alto e basso) è una % della LARGHEZZA del contenitore", "padding: \"NN%\": Jede Seite (auch oben und unten) ist ein % der Container-BREITE", "padding: \"NN%\": cada lado (también arriba y abajo) es un % del ANCHO del contenedor"),
    ("fd_tip_count", "Tooltips", "Nombre d'items visibles (les autres sont masqués, donc ignorés)", "Number of visible items (the others are hidden, hence ignored)", "Numero di elementi visibili (gli altri sono nascosti, quindi ignorati)", "Anzahl sichtbarer Elemente (die übrigen sind ausgeblendet und werden daher ignoriert)", "Número de elementos visibles (los demás están ocultos, por tanto se ignoran)"),
    ("fd_tip_sel", "Tooltips", "Item dont les propriétés sont modifiées dans la colonne du milieu", "Item whose properties are edited in the middle column", "Elemento le cui proprietà vengono modificate nella colonna centrale", "Element, dessen Eigenschaften in der mittleren Spalte bearbeitet werden", "Elemento cuyas propiedades se modifican en la columna central"),
    ("fd_tip_add", "Tooltips", "Affiche un item de plus (jusqu'à 12)", "Shows one more item (up to 12)", "Mostra un elemento in più (fino a 12)", "Zeigt ein weiteres Element an (bis zu 12)", "Muestra un elemento más (hasta 12)"),
    ("fd_tip_remove", "Tooltips", "Masque le dernier item", "Hides the last item", "Nasconde l'ultimo elemento", "Blendet das letzte Element aus", "Oculta el último elemento"),
    ("fd_tip_reset", "Tooltips", "Revient à toutes les valeurs initiales", "Restores all initial values", "Ripristina tutti i valori iniziali", "Stellt alle Anfangswerte wieder her", "Restablece todos los valores iniciales"),
    ("fd_tip_preset", "Tooltips", "Charge un exemple (remplace tous les réglages)", "Loads an example (replaces all settings)", "Carica un esempio (sostituisce tutte le impostazioni)", "Lädt ein Beispiel (ersetzt alle Einstellungen)", "Carga un ejemplo (sustituye todos los ajustes)"),
    ("fd_tip_annot", "Tooltips", "Affiche ou masque les axes, les bandes de gap, le cadre de padding et les traits minHeight / maxHeight", "Shows or hides the axes, the gap bands, the padding frame and the minHeight / maxHeight lines", "Mostra o nasconde gli assi, le bande di gap, la cornice del padding e le linee minHeight / maxHeight", "Blendet die Achsen, die gap-Bänder, den padding-Rahmen und die minHeight-/maxHeight-Linien ein oder aus", "Muestra u oculta los ejes, las bandas de gap, el marco del padding y las líneas minHeight / maxHeight"),
    ("fd_tip_lang", "Tooltips", "Langue de l'interface : rouvre FlexDemo dans la langue choisie (SET DATABASE LOCALIZATION)", "Interface language: reopens FlexDemo in the chosen language (SET DATABASE LOCALIZATION)", "Lingua dell'interfaccia: riapre FlexDemo nella lingua scelta (SET DATABASE LOCALIZATION)", "Oberflächensprache: öffnet FlexDemo in der gewählten Sprache neu (SET DATABASE LOCALIZATION)", "Idioma de la interfaz: reabre FlexDemo en el idioma elegido (SET DATABASE LOCALIZATION)"),
    ("fd_tip_relaunch", "Tooltips", "Relance FlexDemo dans un nouveau process (aussi : menu Démo > FlexDemo, Cmd/Ctrl+N dans ce formulaire)", "Starts FlexDemo again in a new process (also: Demo menu > FlexDemo, Cmd/Ctrl+N in this form)", "Rilancia FlexDemo in un nuovo processo (anche: menu Demo > FlexDemo, Cmd/Ctrl+N in questo modulo)", "Startet FlexDemo in einem neuen Prozess erneut (auch: Menü Demo > FlexDemo, Cmd/Strg+N in diesem Formular)", "Vuelve a lanzar FlexDemo en un proceso nuevo (también: menú Demo > FlexDemo, Cmd/Ctrl+N en este formulario)"),
    ("fd_tip_width", "Tooltips", "width de l'item sélectionné (taille naturelle, étirable)", "width of the selected item (natural size, stretchable)", "width dell'elemento selezionato (dimensione naturale, estendibile)", "width des gewählten Elements (natürliche Größe, dehnbar)", "width del elemento seleccionado (tamaño natural, estirable)"),
    ("fd_tip_height", "Tooltips", "height de l'item sélectionné", "height of the selected item", "height dell'elemento selezionato", "height des gewählten Elements", "height del elemento seleccionado"),
    ("fd_tip_shrink", "Tooltips", "flex-shrink (0 : ne rétrécit pas)", "flex-shrink (0: does not shrink)", "flex-shrink (0: non si riduce)", "flex-shrink (0: schrumpft nicht)", "flex-shrink (0: no se reduce)"),
    ("fd_tip_basis", "Tooltips", "flex-basis en px, ou en % si la case est cochée", "flex-basis in px, or in % if the box is checked", "flex-basis in px, oppure in % se la casella è selezionata", "flex-basis in px oder in %, wenn das Kästchen aktiviert ist", "flex-basis en px, o en % si la casilla está marcada"),
    ("fd_tip_basisOn", "Tooltips", "Sinon basis = auto (la largeur)", "Otherwise basis = auto (the width)", "Altrimenti basis = auto (la larghezza)", "Sonst basis = auto (die Breite)", "En caso contrario basis = auto (el ancho)"),
    ("fd_tip_basisPct", "Tooltips", "basis exprimé en pourcentage de la taille principale", "basis expressed as a percentage of the main size", "basis espresso in percentuale della dimensione principale", "basis als Prozentwert der Hauptgröße", "basis expresado como porcentaje del tamaño principal"),
    ("fd_tip_minW", "Tooltips", "minWidth (0 : non défini)", "minWidth (0: not set)", "minWidth (0: non impostato)", "minWidth (0: nicht gesetzt)", "minWidth (0: sin definir)"),
    ("fd_tip_minAuto", "Tooltips", "minWidth: \"auto\" : minimum du contenu", "minWidth: \"auto\": minimum size of the content", "minWidth: \"auto\": dimensione minima del contenuto", "minWidth: \"auto\": Mindestgröße des Inhalts", "minWidth: \"auto\": tamaño mínimo del contenido"),
    ("fd_tip_maxW", "Tooltips", "maxWidth (0 : aucun)", "maxWidth (0: none)", "maxWidth (0: nessun limite)", "maxWidth (0: kein Limit)", "maxWidth (0: sin límite)"),
    ("fd_tip_margin", "Tooltips", "margin fixe (px) sur les quatre côtés", "Fixed margin (px) on all four sides", "margin fisso (px) sui quattro lati", "Fester margin (px) auf allen vier Seiten", "margin fijo (px) en los cuatro lados"),
    ("fd_tip_marginAuto", "Tooltips", "Côtés dont la marge vaut \"auto\" : pousse l'item", "Sides whose margin is \"auto\": pushes the item", "Lati il cui margine vale \"auto\": spinge l'elemento", "Seiten, deren margin \"auto\" ist: schiebt das Element", "Lados cuyo margen es \"auto\": empuja el elemento"),
    ("fd_tip_order", "Tooltips", "order : ordre d'affichage (tri stable)", "order: display order (stable sort)", "order: ordine di visualizzazione (ordinamento stabile)", "order: Anzeigereihenfolge (stabile Sortierung)", "order: orden de visualización (ordenación estable)"),
    ("fd_tip_alignSelf", "Tooltips", "align-self : alignement transversal propre à cet item", "align-self: cross-axis alignment specific to this item", "align-self: allineamento trasversale specifico di questo elemento", "align-self: Querachsen-Ausrichtung nur für dieses Element", "align-self: alineación transversal propia de este elemento"),
    ("fd_tip_hidden", "Tooltips", "Un objet masqué est ignoré par FlexLayout", "A hidden object is ignored by FlexLayout", "Un oggetto nascosto viene ignorato da FlexLayout", "Ein ausgeblendetes Objekt wird von FlexLayout ignoriert", "FlexLayout ignora un objeto oculto"),
    ("fd_tip_nestedOn", "Tooltips", "Un item avec children est lui-même un conteneur flex", "An item with children is itself a flex container", "Un elemento con children è a sua volta un contenitore flex", "Ein Element mit children ist selbst ein Flex-Container", "Un elemento con children es a su vez un contenedor flex"),
    ("fd_tip_nestDir", "Tooltips", "direction du sous-conteneur (gap 4, padding 6)", "direction of the nested container (gap 4, padding 6)", "direction del contenitore annidato (gap 4, padding 6)", "direction des Unter-Containers (gap 4, padding 6)", "direction del contenedor anidado (gap 4, padding 6)"),
    ("fd_tip_nestGrow", "Tooltips", "grow du sous-conteneur dans le conteneur principal", "grow of the nested container inside the main container", "grow del contenitore annidato nel contenitore principale", "grow des Unter-Containers im Hauptcontainer", "grow del contenedor anidado en el contenedor principal"),
    ("fd_tip_minH", "Tooltips", "minHeight en px (0 : non défini). Trait turquoise sur le formulaire", "minHeight in px (0: not set). Teal line on the form", "minHeight in px (0: non impostato). Linea turchese nel modulo", "minHeight in px (0: nicht gesetzt). Türkise Linie im Formular", "minHeight en px (0: sin definir). Línea turquesa en el formulario"),
    ("fd_tip_maxH", "Tooltips", "maxHeight en px (0 : aucun). Trait violet sur le formulaire. Si min > max, min l'emporte", "maxHeight in px (0: none). Purple line on the form. If min > max, min wins", "maxHeight in px (0: nessun limite). Linea viola nel modulo. Se min > max, prevale min", "maxHeight in px (0: kein Limit). Violette Linie im Formular. Bei min > max gilt min", "maxHeight en px (0: sin límite). Línea violeta en el formulario. Si min > max, prevalece min"),
    ("fd_tip_widthPct", "Tooltips", "width: \"NN%\" : % de la largeur intérieure du conteneur (taille définie, non étirée). Au-delà de 100 % l'item déborde ou rétrécit", "width: \"NN%\": % of the container's inner width (definite size, not stretched). Above 100 % the item overflows or shrinks", "width: \"NN%\": % della larghezza interna del contenitore (dimensione definita, non estesa). Oltre il 100 % l'elemento trabocca o si riduce", "width: \"NN%\": % der Innenbreite des Containers (feste Größe, nicht gedehnt). Über 100 % läuft das Element über oder schrumpft", "width: \"NN%\": % del ancho interior del contenedor (tamaño definido, sin estirar). Por encima del 100 % el elemento se desborda o se reduce"),
    ("fd_tip_heightPct", "Tooltips", "height: \"NN%\" : % de la hauteur intérieure du conteneur", "height: \"NN%\": % of the container's inner height", "height: \"NN%\": % dell'altezza interna del contenitore", "height: \"NN%\": % der Innenhöhe des Containers", "height: \"NN%\": % del alto interior del contenedor"),

    # ---- textes calculés par le code (libellés dynamiques) ----------------------------------------
    ("fd_lbl_count", "Messages", "items visibles : %1 / %2", "visible items: %1 / %2", "visibili: %1 / %2", "sichtbar: %1 / %2", "visibles: %1 / %2"),
    ("fd_lbl_sel", "Messages", "item sélectionné : %1", "selected item: %1", "selezione: %1", "Auswahl: %1", "selección: %1"),
    ("fd_lbl_selTitle", "Messages", "ITEM SÉLECTIONNÉ : %1", "SELECTED ITEM: %1", "ELEMENTO SELEZIONATO: %1", "GEWÄHLTES ELEMENT: %1", "ELEMENTO SELECCIONADO: %1"),
    ("fd_lbl_none", "Messages", "aucun", "none", "nessuno", "ohne", "ninguno"),
    ("fd_lbl_pctInner", "Messages", "(du conteneur intérieur)", "(of the inner container)", "(del contenitore interno)", "(des inneren Containers)", "(del contenedor interior)"),
    ("fd_lbl_minWins", "Messages", "(min > max : min l'emporte)", "(min > max: min wins)", "(min > max: prevale min)", "(min > max: min gilt)", "(min > max: prevalece min)"),
    ("fd_lbl_axMain", "Messages", "Axe principal (%1) : %2", "Main axis (%1): %2", "Asse principale (%1): %2", "Hauptachse (%1): %2", "Eje principal (%1): %2"),
    ("fd_lbl_axCross", "Messages", "Axe transversal : %1", "Cross axis: %1", "Asse trasversale: %1", "Querachse: %1", "Eje transversal: %1"),
    ("fd_lbl_ltr", "Messages", "gauche → droite", "left → right", "sinistra → destra", "links → rechts", "izquierda → derecha"),
    ("fd_lbl_rtl", "Messages", "droite → gauche", "right → left", "destra → sinistra", "rechts → links", "derecha → izquierda"),
    ("fd_lbl_ttb", "Messages", "haut → bas", "top → bottom", "alto → basso", "oben → unten", "arriba → abajo"),
    ("fd_lbl_btt", "Messages", "bas → haut", "bottom → top", "basso → alto", "unten → oben", "abajo → arriba"),
    ("fd_lbl_axGap", "Messages", "gap : lignes %1 px / colonnes %2 px", "gap: rows %1 px / columns %2 px", "gap: righe %1 px / colonne %2 px", "gap: Zeilen %1 px / Spalten %2 px", "gap: filas %1 px / columnas %2 px"),
    ("fd_lbl_axPad", "Messages", "padding : haut %1 droite %2 bas %3 gauche %4", "padding: top %1 right %2 bottom %3 left %4", "padding: alto %1 destra %2 basso %3 sinistra %4", "padding: oben %1 rechts %2 unten %3 links %4", "padding: arriba %1 derecha %2 abajo %3 izquierda %4"),
    ("fd_lbl_axPadPct", "Messages", "(% de la largeur)", "(% of the width)", "(% della larghezza)", "(% der Breite)", "(% del ancho)"),
    ("fd_lbl_rect", "Messages", "→ rect calculé : left %1, top %2, %3 × %4 px", "→ computed rect: left %1, top %2, %3 × %4 px", "→ rect calcolato: left %1, top %2, %3 × %4 px", "→ berechnetes rect: left %1, top %2, %3 × %4 px", "→ rect calculado: left %1, top %2, %3 × %4 px"),
    ("fd_lbl_hiddenItem", "Messages", "→ item masqué (ignoré par la mise en page)", "→ item hidden (ignored by the layout)", "→ elemento nascosto (ignorato dal layout)", "→ Element ausgeblendet (vom Layout ignoriert)", "→ elemento oculto (ignorado por el diseño)"),
    ("fd_lbl_beyond", "Messages", "→ item hors du nombre d'items visibles", "→ item beyond the number of visible items", "→ elemento oltre il numero di elementi visibili", "→ Element außerhalb der Anzahl sichtbarer Elemente", "→ elemento fuera del número de elementos visibles"),
]

COLS = {l: i + 2 for i, l in enumerate(LANGS)}   # indice de la colonne de chaque langue dans ROWS

def table():
    """{clé: {"group": g, "fr": …, "en": …, …}} dans l'ordre du catalogue."""
    out = {}
    for r in ROWS:
        assert len(r) == 7, r[0]
        assert r[0] not in out, "clé en double " + r[0]
        out[r[0]] = {"group": r[1], **{l: r[COLS[l]] for l in LANGS}}
    return out
