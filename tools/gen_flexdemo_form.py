"""Génère AJUI_Alignment/Project/Sources/Forms/FlexDemo/form.4DForm (JSON 4D v21, BOM UTF-8, tabulations).
Le formulaire est décrit ici pour pouvoir être régénéré et vérifié (voir tools/check_flexdemo_form.py).
Usage : python3 tools/gen_flexdemo_form.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexdemo_strings as STRINGS      # catalogue des chaînes (clés XLIFF) : voir tools/flexdemo_strings.py
OUT = os.path.join(HERE, "..", "AJUI_Alignment", "Project", "Sources", "Forms", "FlexDemo", "form.4DForm")
H = "FlexDemo_onControl"          # méthode projet commune à tous les contrôles
objs = {}
USED_KEYS = []                   # clés XLIFF écrites dans le formulaire (vérifiées par tools/check_xlf.py)

def T(key):
    """Référence XLIFF « :xliff:clé » : 4D la remplace par le texte de la langue courante (Resources/<langue>.lproj/*.xlf).
    La clé doit exister dans tools/flexdemo_strings.py."""
    assert key in STRINGS.table(), "clé inconnue : " + key
    if key not in USED_KEYS: USED_KEYS.append(key)
    return ":xliff:" + key

def add(name, **kw):
    assert name not in objs, name
    objs[name] = kw

def label(name, text, x, y, w, h=18, color="#333333", bold=False, size=12, sizingX="fixed", sizingY="fixed"):
    d = dict(type="text", text=text, left=x, top=y, width=w, height=h, stroke=color, fontSize=size,
             sizingX=sizingX, sizingY=sizingY)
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
label("sec_container", T("fd_sec_container"), A, 8, 280, bold=True, color="#1565C0")
menu("fd_direction", "mDirection", "direction", A, 30, T("fd_tip_direction"))
menu("fd_wrap", "mWrap", "wrap", A, 56, T("fd_tip_wrap"))
menu("fd_justify", "mJustify", "justifyContent", A, 82, T("fd_tip_justify"))
menu("fd_alignItems", "mAlignItems", "alignItems", A, 108, T("fd_tip_alignItems"))
menu("fd_alignContent", "mAlignContent", "alignContent", A, 134, T("fd_tip_alignContent"))
ruler("fd_gap", "gap", "gap", A, 164, 0, 60, T("fd_tip_gap"))
check("fd_splitGaps", "splitGaps", T("fd_chk_splitGaps"), A, 190, 280, T("fd_tip_splitGaps"))
ruler("fd_rowGap", "rowGap", "rowGap", A, 214, 0, 60, T("fd_tip_rowGap"))
ruler("fd_columnGap", "columnGap", "columnGap", A, 240, 0, 60, T("fd_tip_columnGap"))
ruler("fd_padding", "padding", "padding", A, 270, 0, 60, T("fd_tip_padding"))
check("fd_padAsym", "padAsym", T("fd_chk_padAsym"), A, 296, 290, T("fd_tip_padAsym"))

check("fd_padPct", "padPct", T("fd_chk_padPct"), A, 322, 290, T("fd_tip_padPct"))

# ---- colonne A : items, exemples, affichage ---------------------------------------------------------
label("sec_items", T("fd_sec_items"), A, 356, 280, bold=True, color="#1565C0")
ruler("fd_count", "count", "count", A, 378, 1, 12, T("fd_tip_count"))
ruler("fd_sel", "sel", "sel", A, 404, 1, 12, T("fd_tip_sel"))
button("fd_add", T("fd_btn_add"), A, 434, 88, T("fd_tip_add"))
button("fd_remove", T("fd_btn_remove"), A + 92, 434, 88, T("fd_tip_remove"))
button("fd_reset", T("fd_btn_reset"), A + 184, 434, 104, T("fd_tip_reset"))
label("sec_preset", T("fd_sec_preset"), A, 472, 280, bold=True, color="#1565C0")
add("fd_preset", type="dropdown", dataSource="Form.mPreset", dataSourceTypeHint="object", left=A, top=494, width=288,
    height=22, method=H, events=["onDataChange"], tooltip=T("fd_tip_preset"), sizingX="fixed", sizingY="fixed")
label("sec_display", T("fd_sec_display"), A, 532, 280, bold=True, color="#1565C0")
check("fd_annot", "annot", T("fd_chk_annot"), A, 554, 290, T("fd_tip_annot"))
menu("fd_lang", "mLang", T("fd_cap_lang"), A, 578, T("fd_tip_lang"), wlabel=70, wmenu=190)
label("hlp_1", T("fd_hlp_resize"), A, 604, 290, 28, size=11, color="#666666")

button("fd_relaunch", T("fd_btn_relaunch"), A, 634, 288, T("fd_tip_relaunch"))
objs["fd_relaunch"].update(shortcutAccel=True, shortcutKey="n")

# ---- colonne B : item sélectionné -------------------------------------------------------------------
dyn("lbl_selTitle", "Form.lbl.selTitle", B, 8, 290, 18, bold=True, color="#C2185B")
ruler("fd_width", "sWidth", "width", B, 30, 20, 250, T("fd_tip_width"))
ruler("fd_height", "sHeight", "height", B, 56, 20, 120, T("fd_tip_height"))
ruler("fd_grow", "sGrow", "grow", B, 82, 0, 5, "flex-grow")
ruler("fd_shrink", "sShrink", "shrink", B, 108, 0, 5, T("fd_tip_shrink"))
ruler("fd_basis", "sBasis", "basis", B, 134, 0, 400, T("fd_tip_basis"))
check("fd_basisOn", "sBasisOn", T("fd_chk_basisOn"), B, 160, 130, T("fd_tip_basisOn"))
check("fd_basisPct", "sBasisPct", T("fd_chk_basisPct"), B + 140, 160, 130, T("fd_tip_basisPct"))
ruler("fd_minW", "sMinW", "minW", B, 186, 0, 300, T("fd_tip_minW"))
check("fd_minAuto", "sMinAuto", "minWidth : auto", B, 212, 200, T("fd_tip_minAuto"))
ruler("fd_maxW", "sMaxW", "maxW", B, 238, 0, 400, T("fd_tip_maxW"))
ruler("fd_margin", "sMargin", "margin", B, 264, 0, 40, T("fd_tip_margin"))
menu("fd_marginAuto", "mMarginAuto", "margin auto", B, 292, T("fd_tip_marginAuto"), wlabel=90, wmenu=190)
ruler("fd_order", "sOrder", "order", B, 320, -3, 3, T("fd_tip_order"))
menu("fd_alignSelf", "mAlignSelf", "alignSelf", B, 348, T("fd_tip_alignSelf"), wlabel=90, wmenu=190)
check("fd_hidden", "sHidden", T("fd_chk_hidden"), B, 376, 290, T("fd_tip_hidden"))

label("sec_nest", T("fd_sec_nest"), B, 414, 290, bold=True, color="#1565C0")
check("fd_nestedOn", "nested", T("fd_chk_nestedOn"), B, 436, 290, T("fd_tip_nestedOn"))
menu("fd_nestDir", "mNestDir", "direction", B, 462, T("fd_tip_nestDir"), wlabel=90, wmenu=190)
check("fd_nestGrow", "nestGrow", T("fd_chk_nestGrow"), B, 490, 290, T("fd_tip_nestGrow"))

label("sec_lim", T("fd_sec_lim"), B, 528, 290, bold=True, color="#1565C0")
ruler("fd_minH", "sMinH", "minH", B, 550, 0, 300, T("fd_tip_minH"))
ruler("fd_maxH", "sMaxH", "maxH", B, 576, 0, 300, T("fd_tip_maxH"))
check("fd_widthPct", "sWidthPct", T("fd_chk_widthPct"), B, 604, 130, T("fd_tip_widthPct"))
check("fd_heightPct", "sHeightPct", T("fd_chk_heightPct"), B + 140, 604, 130, T("fd_tip_heightPct"))

# ---- zone de droite : légende, conteneur, annotations, items ----------------------------------------
# légendes empilées, même largeur que le conteneur : sizingX grow pour qu'elles se réduisent avec la fenêtre
# (sinon sizingX fixed + bord droit à 1240, près de la largeur d'ouverture 1250, bloque la réduction en largeur)
dyn("lbl_axMain", "Form.lbl.axMain", CL, 2, CW, 17, color="#1565C0", bold=True, sizingX="grow")
dyn("lbl_axCross", "Form.lbl.axCross", CL, 19, CW, 17, color="#E65100", bold=True, sizingX="grow")
dyn("lbl_axGap", "Form.lbl.axGap", CL, 36, CW, 17, color="#C62828", size=11, sizingX="grow")
dyn("lbl_axPad", "Form.lbl.axPad", CL, 53, CW, 17, color="#2E7D32", size=11, sizingX="grow")
label("hlp_legend", T("fd_hlp_legend"), CL, 72, CW, 26, size=11, color="#666666", sizingX="grow")

add("fd_container", type="rectangle", left=CL, top=CT, width=CW, height=CH, sizingX="grow", sizingY="grow",
    fill="#F4F6F8", stroke="#90A4AE", strokeWidth=1)
add("fd_nested", type="rectangle", left=CL + 20, top=CT + 20, width=120, height=120, fill="#FFF8E1", stroke="#FF8F00",
    strokeWidth=1, strokeDashArray="4 3", visibility="hidden")
add("fd_padRect", type="rectangle", left=CL + 10, top=CT + 10, width=CW - 20, height=CH - 20, fill="transparent",
    stroke="#2E7D32", strokeWidth=1, strokeDashArray="4 3", sizingX="grow", sizingY="grow")
for k in range(1, 12):
    add("fd_gapM_%d" % k, type="rectangle", left=CL, top=CT, width=8, height=20, fill="#FFB3B3", stroke="#E57373", strokeWidth=1, visibility="hidden")
for k in range(1, 12):
    add("fd_gapC_%d" % k, type="rectangle", left=CL, top=CT, width=40, height=8, fill="#FFCDD2", stroke="#E57373", strokeWidth=1, visibility="hidden")
COLORS = ["#90CAF9", "#A5D6A7", "#FFCC80", "#CE93D8", "#EF9A9A", "#80DEEA", "#E6EE9C", "#F48FB1", "#B0BEC5", "#BCAAA4", "#9FA8DA", "#FFE082"]
for i in range(1, 13):
    add("fd_item_%d" % i, type="text", text=str(i), textAlign="center", fontSize=13, fontWeight="bold", stroke="#212121",
        fill=COLORS[i - 1], left=CL + 10, top=CT + 10 + (i - 1) * 4, width=60, height=30, sizingX="fixed", sizingY="fixed")
add("fd_axMainLine", type="line", left=CL, top=CT - 8, width=CW, height=1, stroke="#1565C0", strokeWidth=3, sizingX="grow", sizingY="fixed")
add("fd_axCrossLine", type="line", left=CL - 8, top=CT, width=1, height=CH, stroke="#E65100", strokeWidth=3, sizingX="fixed", sizingY="grow")
dyn("fd_arrMain", "Form.lbl.arrMain", CL + CW - 14, CT - 15, 14, 14, color="#1565C0", size=11, align="center", sizingX="move")
dyn("fd_arrCross", "Form.lbl.arrCross", CL - 15, CT + CH - 14, 14, 14, color="#E65100", size=11, align="center", sizingY="move")
add("fd_limMin", type="line", left=CL, top=CT, width=40, height=1, stroke="#00897B", strokeWidth=3, sizingX="fixed", sizingY="fixed", visibility="hidden")
add("fd_limMax", type="line", left=CL, top=CT, width=40, height=1, stroke="#6A1B9A", strokeWidth=3, sizingX="fixed", sizingY="fixed", visibility="hidden")
add("fd_selFrame", type="rectangle", left=CL + 8, top=CT + 8, width=64, height=34, fill="transparent", stroke="#D81B60", strokeWidth=3)

dyn("lbl_styleJson", "Form.lbl.styleJson", CL, CT + CH + 10, CW, 56, size=11, multiline=True, sizingX="grow", sizingY="move")
dyn("lbl_itemJson", "Form.lbl.itemJson", CL, CT + CH + 70, CW, 56, size=11, multiline=True, sizingX="grow", sizingY="move")

form = {
    "destination": "detailScreen",
    "windowTitle": T("fd_win_title"),
    "width": FORM_W,
    "height": FORM_H,
    "windowSizingX": "variable",
    "windowSizingY": "variable",
    "windowMinWidth": MIN_W,
    "windowMinHeight": MIN_H,
    "windowMaxWidth": 32767,
    "windowMaxHeight": 32767,
    # Pas de rightMargin / bottomMargin : avec ces clés, 4D calcule les limites du formulaire
    # à partir de tous les objets + marges (taille automatique, docs/FormEditor/formEditor.md,
    # docs/FormEditor/properties_FormSize.md). Des objets fixes au bord droit bloquent alors
    # la réduction en largeur. Ici : Set Size (width / height) + windowMin*.
    "events": ["onLoad", "onResize"],
    "method": "method.4dm",
    "pageFormat": {"paperName": "A4", "paperWidth": "842pt", "paperHeight": "595pt"},
    "pages": [None, {"objects": objs}],
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\ufeff" + json.dumps(form, indent="\t", ensure_ascii=False))
print("écrit", os.path.normpath(OUT), len(objs), "objets")
