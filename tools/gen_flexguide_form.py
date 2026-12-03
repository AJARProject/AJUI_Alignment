"""Génère AJUI_Alignment/Project/Sources/Forms/FlexGuide/form.4DForm (JSON 4D v21, BOM UTF-8, tabulations).
Même approche que tools/gen_flexdemo_form.py ; le formulaire est vérifié par tools/check_flexguide.py.
Règles tirées du bug de largeur de FlexDemo (docs/fr/flexdemo.md, « Taille de la fenêtre ») :
  - Set Size seulement (width / height + windowMin*), JAMAIS rightMargin / bottomMargin (limites calculées sur les objets) ;
  - tout objet visible dont le bord dépasse windowMinWidth / windowMinHeight a sizing grow ou move (jamais fixed ou absent).
Usage : python3 tools/gen_flexguide_form.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexguide_strings as STRINGS
OUT = os.path.join(HERE, "..", "AJUI_Alignment", "Project", "Sources", "Forms", "FlexGuide", "form.4DForm")
H = "FlexGuide_onControl"        # méthode projet commune à tous les contrôles
objs = {}
USED_KEYS = []

def T(key):
    """Référence XLIFF « :xliff:clé » (Resources/<langue>.lproj/FlexGuide.xlf) ; la clé doit exister dans le catalogue."""
    assert key in STRINGS.table(), "clé inconnue : " + key
    if key not in USED_KEYS: USED_KEYS.append(key)
    return ":xliff:" + key

def add(name, **kw):
    assert name not in objs, name
    objs[name] = kw

def label(name, text, x, y, w, h=18, color="#333333", bold=False, size=12, sizingX="fixed", sizingY="fixed"):
    d = dict(type="text", text=text, left=x, top=y, width=w, height=h, stroke=color, fontSize=size, sizingX=sizingX, sizingY=sizingY)
    if bold: d["fontWeight"] = "bold"
    add(name, **d)

def dyn(name, source, x, y, w, h=18, color="#333333", bold=False, size=12, multiline=False, sizingX="fixed", sizingY="fixed"):
    """Zone d'affichage liée à une expression (non saisissable)."""
    d = dict(type="input", dataSource=source, dataSourceTypeHint="text", left=x, top=y, width=w, height=h, enterable=False,
             focusable=False, borderStyle="none", fill="transparent", stroke=color, fontSize=size, textAlign="left",
             sizingX=sizingX, sizingY=sizingY)
    if bold: d["fontWeight"] = "bold"
    if multiline: d["multiline"] = "yes"
    add(name, **d)

def menu(name, prop, x, y, w, tip):
    add(name, type="dropdown", dataSource="Form." + prop, dataSourceTypeHint="object", left=x, top=y, width=w, height=22,
        method=H, events=["onDataChange"], tooltip=tip, sizingX="fixed", sizingY="fixed")

def button(name, text, x, y, w, tip):
    add(name, type="button", text=text, left=x, top=y, width=w, height=24, method=H, events=["onClick"], focusable=False,
        tooltip=tip, sizingX="fixed", sizingY="fixed")

A, PW = 10, 316                       # colonne de gauche (largeur fixe) : x 10 .. 326
CL, CT, CW, CH = 340, 84, 750, 420    # conteneur flex (taille à l'ouverture ; il grandit / rétrécit avec la fenêtre)
FORM_W, FORM_H = CL + CW + 10, 640    # 1100 × 640 : taille d'ouverture
MIN_W, MIN_H = 900, 600               # minimum : colonne de gauche + 550 px de zone de démo ; conteneur >= 380 px de haut

# ---- colonne de gauche : choix du thème, explication --------------------------------------------------------
label("sec_guide", T("fg_sec_guide"), A, 8, PW, bold=True, color="#1565C0")
# menus Thème / Valeur / Langue alignés (libellé 70 px, menu à x=82) : le popup Langue est à côté des deux autres, pas en bas
label("cap_topic", T("fg_cap_topic"), A, 35, 70, size=11)
menu("fg_topic", "mTopic", A + 72, 32, PW - 72, T("fg_tip_topic"))
label("cap_value", T("fg_cap_value"), A, 61, 70, size=11)
menu("fg_value", "mValue", A + 72, 58, PW - 72, T("fg_tip_value"))
label("cap_lang", T("fg_cap_lang"), A, 87, 70, size=11)
menu("fg_lang", "mLang", A + 72, 84, PW - 72, T("fg_tip_lang"))
button("fg_prev", T("fg_btn_prev"), A, 114, 150, T("fg_tip_prev"))
button("fg_next", T("fg_btn_next"), A + 160, 114, 150, T("fg_tip_next"))
dyn("lbl_index", "Form.lbl.index", A, 144, PW, 18, size=11, color="#666666")
dyn("lbl_css", "Form.lbl.css", A, 168, PW, 34, size=11, color="#00695C", multiline=True)
dyn("lbl_target", "Form.lbl.target", A, 206, PW, 34, size=11, color="#C2185B", multiline=True)
dyn("lbl_explain", "Form.lbl.explain", A, 246, PW, 268, size=12, multiline=True)
dyn("lbl_status", "Form.lbl.status", A, 520, PW, 34, size=11, color="#2E7D32", bold=True, multiline=True)
label("hlp_resize", T("fg_hlp_resize"), A, 560, PW, 30, size=11, color="#666666")

# ---- zone de droite : titre, conteneur, items, code AJUI_flex ----------------------------------------------------
dyn("lbl_title", "Form.lbl.title", CL, 8, CW, 24, size=15, bold=True, color="#1565C0", sizingX="grow")
add("fg_container", type="rectangle", left=CL, top=CT, width=CW, height=CH, sizingX="grow", sizingY="grow",
    fill="#F4F6F8", stroke="#90A4AE", strokeWidth=1)
add("fg_nested", type="rectangle", left=CL + 20, top=CT + 20, width=120, height=120, fill="#FFF8E1", stroke="#FF8F00",
    strokeWidth=1, strokeDashArray="4 3", visibility="hidden")
COLORS = ["#90CAF9", "#A5D6A7", "#FFCC80", "#CE93D8", "#EF9A9A", "#80DEEA", "#E6EE9C", "#F48FB1"]
for i in range(1, 9):
    add("fg_item_%d" % i, type="text", text=str(i), textAlign="center", fontSize=13, fontWeight="bold", stroke="#212121",
        fill=COLORS[i - 1], left=CL + 10, top=CT + 10 + (i - 1) * 4, width=60, height=30, sizingX="fixed", sizingY="fixed")
add("fg_selFrame", type="rectangle", left=CL + 8, top=CT + 8, width=64, height=34, fill="transparent", stroke="#D81B60",
    strokeWidth=3, visibility="hidden")
dyn("lbl_styleJson", "Form.lbl.styleJson", CL, CT + CH + 10, CW, 56, size=11, multiline=True, sizingX="grow", sizingY="move")
dyn("lbl_itemJson", "Form.lbl.itemJson", CL, CT + CH + 70, CW, 56, size=11, multiline=True, sizingX="grow", sizingY="move")

form = {
    "destination": "detailScreen",
    "windowTitle": T("fg_win_title"),
    "width": FORM_W,
    "height": FORM_H,
    "windowSizingX": "variable",
    "windowSizingY": "variable",
    "windowMinWidth": MIN_W,
    "windowMinHeight": MIN_H,
    "windowMaxWidth": 32767,
    "windowMaxHeight": 32767,
    # pas de rightMargin / bottomMargin ni de formSizeAnchor : voir l'en-tête de ce fichier
    "events": ["onLoad", "onResize"],
    "method": "method.4dm",
    "pageFormat": {"paperName": "A4", "paperWidth": "842pt", "paperHeight": "595pt"},
    "pages": [None, {"objects": objs}],
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\ufeff" + json.dumps(form, indent="\t", ensure_ascii=False))
print("écrit", os.path.normpath(OUT), len(objs), "objets")
