"""Génère AJUI_Alignment/Project/Sources/Forms/FlexDemo/form.4DForm (JSON 4D v21, BOM UTF-8, tabulations).
Le formulaire est décrit ici pour pouvoir être régénéré et vérifié (voir tools/check_flexdemo_form.py).
Usage : python3 tools/gen_flexdemo_form.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "AJUI_Alignment", "Project", "Sources", "Forms", "FlexDemo", "form.4DForm")
H = "FlexDemo_onControl"          # méthode projet commune à tous les contrôles
objs = {}

def add(name, **kw):
    assert name not in objs, name
    objs[name] = kw

def label(name, text, x, y, w, h=18, color="#333333", bold=False, size=12):
    d = dict(type="text", text=text, left=x, top=y, width=w, height=h, stroke=color, fontSize=size,
             sizingX="fixed", sizingY="fixed")
    if bold: d["fontWeight"] = "bold"
    add(name, **d)

def dyn(name, source, x, y, w, h=18, color="#333333", bold=False, size=12, align="left", multiline=False, sizingX="fixed", sizingY="fixed"):
    """Zone d'affichage liée à une expression (non saisissable)."""
    d = dict(type="input", dataSource=source, dataSourceTypeHint="text", left=x, top=y, width=w, height=h,
             enterable=False, focusable=False, borderStyle="none", fill="transparent", stroke=color,
             fontSize=size, textAlign=align, sizingX=sizingX, sizingY=sizingY)
    if bold: d["fontWeight"] = "bold"
    if multiline: d["multiline"] = "yes"
    add(name, **d)

def ruler(name, prop, lbl, x, y, lo, hi, tip):
    dyn("lbl_" + name[3:], "Form.lbl." + lbl, x, y + 2, 118, 18, size=11)
    add(name, type="ruler", dataSource="Form." + prop, dataSourceTypeHint="number", min=lo, max=hi, step=1,
        left=x + 120, top=y, width=160, height=22, continuousExecution=True, method=H,
        events=["onDataChange", "onClick"], tooltip=tip, sizingX="fixed", sizingY="fixed")

def menu(name, prop, caption, x, y, tip, wlabel=100, wmenu=180):
    label("cap_" + name[3:], caption, x, y + 3, wlabel, size=11)
    add(name, type="dropdown", dataSource="Form." + prop, dataSourceTypeHint="object", left=x + wlabel + 2, top=y,
        width=wmenu, height=22, method=H, events=["onDataChange"], tooltip=tip, sizingX="fixed", sizingY="fixed")

def check(name, prop, text, x, y, w, tip):
    add(name, type="checkbox", text=text, dataSource="Form." + prop, dataSourceTypeHint="boolean", left=x, top=y,
        width=w, height=20, method=H, events=["onClick"], focusable=False, tooltip=tip, sizingX="fixed", sizingY="fixed")

def button(name, text, x, y, w, tip):
    add(name, type="button", text=text, left=x, top=y, width=w, height=24, method=H, events=["onClick"],
        focusable=False, tooltip=tip, sizingX="fixed", sizingY="fixed")

A, B = 10, 312          # colonnes de contrôles
CL, CT, CW, CH = 640, 100, 600, 480   # conteneur flex (taille à l'ouverture ; il grandit / rétrécit avec la fenêtre)
FORM_W, FORM_H = CL + CW + 10, 720      # taille du formulaire = taille d'ouverture de la fenêtre (1250 × 720)
MIN_W, MIN_H = 900, 660                 # taille minimale de la fenêtre (colonnes de contrôles + 250 px de zone de démo)

# ---- colonne A : conteneur --------------------------------------------------------------------------
label("sec_container", "CONTENEUR (style)", A, 8, 280, bold=True, color="#1565C0")
menu("fd_direction", "mDirection", "direction", A, 30, "flex-direction : axe principal")
menu("fd_wrap", "mWrap", "wrap", A, 56, "flex-wrap : retour à la ligne (wrap-reverse inverse l'axe transversal)")
menu("fd_justify", "mJustify", "justifyContent", A, 82, "justify-content : répartition sur l'axe principal")
menu("fd_alignItems", "mAlignItems", "alignItems", A, 108, "align-items : alignement sur l'axe transversal (baseline se comporte comme flex-start)")
menu("fd_alignContent", "mAlignContent", "alignContent", A, 134, "align-content : répartition des lignes (n'a d'effet qu'avec wrap)")
ruler("fd_gap", "gap", "gap", A, 164, 0, 60, "gap : espace entre les items (lignes et colonnes)")
check("fd_splitGaps", "splitGaps", "rowGap / columnGap séparés", A, 190, 280, "Remplace gap par rowGap (entre lignes) et columnGap (entre colonnes)")
ruler("fd_rowGap", "rowGap", "rowGap", A, 214, 0, 60, "rowGap : espace entre les lignes (prime sur gap)")
ruler("fd_columnGap", "columnGap", "columnGap", A, 240, 0, 60, "columnGap : espace entre les colonnes (prime sur gap)")
ruler("fd_padding", "padding", "padding", A, 270, 0, 60, "padding du conteneur (px, ou % de la largeur du conteneur si la case ci-dessous est cochée)")
check("fd_padAsym", "padAsym", "padding gauche × 3 (objet {top; right; bottom; left})", A, 296, 290, "Donne padding sous forme d'objet : left = 3 × padding")

check("fd_padPct", "padPct", "padding en % de la largeur du conteneur", A, 322, 290, "padding: \"NN%\" : chaque côté (haut et bas aussi) est un % de la LARGEUR du conteneur")

# ---- colonne A : items, exemples, affichage ---------------------------------------------------------
label("sec_items", "ITEMS", A, 356, 280, bold=True, color="#1565C0")
ruler("fd_count", "count", "count", A, 378, 1, 12, "Nombre d'items visibles (les autres sont masqués, donc ignorés)")
ruler("fd_sel", "sel", "sel", A, 404, 1, 12, "Item dont les propriétés sont modifiées dans la colonne de droite")
button("fd_add", "+ item", A, 434, 90, "Affiche un item de plus (jusqu'à 12)")
button("fd_remove", "− item", A + 96, 434, 90, "Masque le dernier item")
button("fd_reset", "Réinitialiser", A + 192, 434, 98, "Revient à toutes les valeurs initiales")
label("sec_preset", "EXEMPLES PRÉDÉFINIS", A, 472, 280, bold=True, color="#1565C0")
add("fd_preset", type="dropdown", dataSource="Form.mPreset", dataSourceTypeHint="object", left=A, top=494, width=288,
    height=22, method=H, events=["onDataChange"], tooltip="Charge un exemple (remplace tous les réglages)", sizingX="fixed", sizingY="fixed")
label("sec_display", "AFFICHAGE", A, 532, 280, bold=True, color="#1565C0")
check("fd_annot", "annot", "Annotations (axes, gap, padding, limites)", A, 554, 280, "Affiche ou masque les axes, les bandes de gap, le cadre de padding et les traits minHeight / maxHeight")
label("hlp_1", "Redimensionne la fenêtre : la mise en page est recalculée (On Resize).", A, 586, 290, 30, size=11, color="#666666")

button("fd_relaunch", "Ouvrir une autre fenêtre FlexDemo", A, 626, 288, "Relance FlexDemo dans un nouveau process (aussi : menu Démo > FlexDemo, Cmd/Ctrl+N dans ce formulaire)")
objs["fd_relaunch"].update(shortcutAccel=True, shortcutKey="n")

# ---- colonne B : item sélectionné -------------------------------------------------------------------
dyn("lbl_selTitle", "Form.lbl.selTitle", B, 8, 290, 18, bold=True, color="#C2185B")
ruler("fd_width", "sWidth", "width", B, 30, 20, 250, "width de l'item sélectionné (taille naturelle, étirable)")
ruler("fd_height", "sHeight", "height", B, 56, 20, 120, "height de l'item sélectionné")
ruler("fd_grow", "sGrow", "grow", B, 82, 0, 5, "flex-grow")
ruler("fd_shrink", "sShrink", "shrink", B, 108, 0, 5, "flex-shrink (0 : ne rétrécit pas)")
ruler("fd_basis", "sBasis", "basis", B, 134, 0, 400, "flex-basis en px, ou en % si la case est cochée")
check("fd_basisOn", "sBasisOn", "basis défini", B, 160, 130, "Sinon basis = auto (la largeur)")
check("fd_basisPct", "sBasisPct", "basis en %", B + 140, 160, 130, "basis exprimé en pourcentage de la taille principale")
ruler("fd_minW", "sMinW", "minW", B, 186, 0, 300, "minWidth (0 : non défini)")
check("fd_minAuto", "sMinAuto", "minWidth : auto", B, 212, 200, "minWidth: \"auto\" : minimum du contenu")
ruler("fd_maxW", "sMaxW", "maxW", B, 238, 0, 400, "maxWidth (0 : aucun)")
ruler("fd_margin", "sMargin", "margin", B, 264, 0, 40, "margin fixe (px) sur les quatre côtés")
menu("fd_marginAuto", "mMarginAuto", "margin auto", B, 292, "Côtés dont la marge vaut \"auto\" : pousse l'item", wlabel=90, wmenu=190)
ruler("fd_order", "sOrder", "order", B, 320, -3, 3, "order : ordre d'affichage (tri stable)")
menu("fd_alignSelf", "mAlignSelf", "alignSelf", B, 348, "align-self : alignement transversal propre à cet item", wlabel=90, wmenu=190)
check("fd_hidden", "sHidden", "masquer l'item (ignoré, comme display: none)", B, 376, 290, "Un objet masqué est ignoré par FlexLayout")

label("sec_nest", "IMBRICATION", B, 414, 290, bold=True, color="#1565C0")
check("fd_nestedOn", "nested", "items 4 à 6 dans un sous-conteneur", B, 436, 290, "Un item avec children est lui-même un conteneur flex")
menu("fd_nestDir", "mNestDir", "direction", B, 462, "direction du sous-conteneur (gap 4, padding 6)", wlabel=90, wmenu=190)
check("fd_nestGrow", "nestGrow", "sous-conteneur grow : 1", B, 490, 290, "grow du sous-conteneur dans le conteneur principal")

label("sec_lim", "HAUTEUR MIN / MAX ET POURCENTAGES", B, 528, 290, bold=True, color="#1565C0")
ruler("fd_minH", "sMinH", "minH", B, 550, 0, 300, "minHeight en px (0 : non défini). Trait turquoise sur le formulaire")
ruler("fd_maxH", "sMaxH", "maxH", B, 576, 0, 300, "maxHeight en px (0 : aucun). Trait violet sur le formulaire. Si min > max, min l'emporte")
check("fd_widthPct", "sWidthPct", "width en %", B, 604, 130, "width: \"NN%\" : % de la largeur intérieure du conteneur (taille définie, non étirée). Au-delà de 100 % l'item déborde ou rétrécit")
check("fd_heightPct", "sHeightPct", "height en %", B + 140, 604, 130, "height: \"NN%\" : % de la hauteur intérieure du conteneur")

# ---- zone de droite : légende, conteneur, annotations, items ----------------------------------------
# légendes empilées (largeur 600 au plus : elles restent dans la fenêtre à la taille d'ouverture)
dyn("lbl_axMain", "Form.lbl.axMain", CL, 2, CW, 17, color="#1565C0", bold=True)
dyn("lbl_axCross", "Form.lbl.axCross", CL, 19, CW, 17, color="#E65100", bold=True)
dyn("lbl_axGap", "Form.lbl.axGap", CL, 36, CW, 17, color="#C62828", size=11)
dyn("lbl_axPad", "Form.lbl.axPad", CL, 53, CW, 17, color="#2E7D32", size=11)
label("hlp_legend", "Bandes rouges = gap · cadre vert pointillé = zone intérieure (après padding) · cadre rose = item sélectionné · traits turquoise / violet = minHeight / maxHeight de l'item", CL, 72, CW, 26, size=11, color="#666666")

add("fd_container", type="rectangle", left=CL, top=CT, width=CW, height=CH, sizingX="grow", sizingY="grow",
    fill="#F4F6F8", stroke="#90A4AE", strokeWidth=1)
add("fd_nested", type="rectangle", left=CL + 20, top=CT + 20, width=120, height=120, fill="#FFF8E1", stroke="#FF8F00",
    strokeWidth=1, strokeDashArray="4 3", visibility="hidden")
add("fd_padRect", type="rectangle", left=CL + 10, top=CT + 10, width=CW - 20, height=CH - 20, fill="transparent",
    stroke="#2E7D32", strokeWidth=1, strokeDashArray="4 3")
for k in range(1, 12):
    add("fd_gapM_%d" % k, type="rectangle", left=CL, top=CT, width=8, height=20, fill="#FFB3B3", stroke="#E57373", strokeWidth=1, visibility="hidden")
for k in range(1, 12):
    add("fd_gapC_%d" % k, type="rectangle", left=CL, top=CT, width=40, height=8, fill="#FFCDD2", stroke="#E57373", strokeWidth=1, visibility="hidden")
COLORS = ["#90CAF9", "#A5D6A7", "#FFCC80", "#CE93D8", "#EF9A9A", "#80DEEA", "#E6EE9C", "#F48FB1", "#B0BEC5", "#BCAAA4", "#9FA8DA", "#FFE082"]
for i in range(1, 13):
    add("fd_item_%d" % i, type="text", text=str(i), textAlign="center", fontSize=13, fontWeight="bold", stroke="#212121",
        fill=COLORS[i - 1], left=CL + 10, top=CT + 10 + (i - 1) * 4, width=60, height=30, sizingX="fixed", sizingY="fixed")
add("fd_axMainLine", type="line", left=CL, top=CT - 8, width=CW, height=1, stroke="#1565C0", strokeWidth=3, sizingX="fixed", sizingY="fixed")
add("fd_axCrossLine", type="line", left=CL - 8, top=CT, width=1, height=CH, stroke="#E65100", strokeWidth=3, sizingX="fixed", sizingY="fixed")
dyn("fd_arrMain", "Form.lbl.arrMain", CL + CW - 14, CT - 15, 14, 14, color="#1565C0", size=11, align="center")
dyn("fd_arrCross", "Form.lbl.arrCross", CL - 15, CT + CH - 14, 14, 14, color="#E65100", size=11, align="center")
add("fd_limMin", type="line", left=CL, top=CT, width=40, height=1, stroke="#00897B", strokeWidth=3, sizingX="fixed", sizingY="fixed", visibility="hidden")
add("fd_limMax", type="line", left=CL, top=CT, width=40, height=1, stroke="#6A1B9A", strokeWidth=3, sizingX="fixed", sizingY="fixed", visibility="hidden")
add("fd_selFrame", type="rectangle", left=CL + 8, top=CT + 8, width=64, height=34, fill="transparent", stroke="#D81B60", strokeWidth=3)

dyn("lbl_styleJson", "Form.lbl.styleJson", CL, CT + CH + 10, CW, 56, size=11, multiline=True, sizingX="grow", sizingY="move")
dyn("lbl_itemJson", "Form.lbl.itemJson", CL, CT + CH + 70, CW, 56, size=11, multiline=True, sizingX="grow", sizingY="move")

form = {
    "destination": "detailScreen",
    "windowTitle": "AJUI_Alignment — FlexDemo",
    "width": FORM_W,
    "height": FORM_H,
    "windowSizingX": "variable",
    "windowSizingY": "variable",
    "windowMinWidth": MIN_W,
    "windowMinHeight": MIN_H,
    "windowMaxWidth": 32767,
    "windowMaxHeight": 32767,
    "rightMargin": 10,
    "bottomMargin": 10,
    "events": ["onLoad", "onResize"],
    "method": "method.4dm",
    "pageFormat": {"paperName": "A4", "paperWidth": "842pt", "paperHeight": "595pt"},
    "pages": [None, {"objects": objs}],
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\ufeff" + json.dumps(form, indent="\t", ensure_ascii=False))
print("écrit", os.path.normpath(OUT), len(objs), "objets")
