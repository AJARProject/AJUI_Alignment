"""Tests de la logique pure de FlexDemo hors 4D : exécute les VRAIS fichiers .4dm (FlexDemoState, FlexLayout,
FlexEngine) avec mini4d (AJUI_flex) et un faux formulaire. Prérequis : un clone de AJUI_flex (variable
AJUI_FLEX_DIR, par défaut ../AJUI_flex à côté du dépôt).
mini4d est un garde-fou, pas 4D : ces tests ne disent rien du formulaire (form.4DForm), des commandes
OBJECT SET ... ni du rendu réel dans 4D."""
import os, sys, json, random
HERE = os.path.dirname(os.path.abspath(__file__))
FLEX = os.environ.get("AJUI_FLEX_DIR") or os.path.abspath(os.path.join(HERE, "..", "..", "AJUI_flex"))
sys.path.insert(0, FLEX + "/tests")
import mini4d as m

SRC = HERE + "/../AJUI_Alignment/Project/Sources/Classes/"
FSRC = FLEX + "/Project/Sources/Classes/"
m.MULTIWORD.append("json stringify")
m.EXTFN["json stringify"] = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
# ---- émulation de Localized string (les fichiers .xlf sont lus pour de vrai : Resources/<langue>.lproj/FlexDemo.xlf)
import xml.etree.ElementTree as ET
RES = HERE + "/../AJUI_Alignment/Resources/"
LANG = {"code": "fr"}      # langue courante (SET DATABASE LOCALIZATION) : le français, langue de référence ; la section 11 teste les cinq
LOADED = {}                                                   # langue → {resname: target}
def xlf_table(lang):
    if lang not in LOADED:
        d = RES + lang + ".lproj/"
        t = {}
        for f in sorted(x for x in os.listdir(d) if x.endswith(".xlf")):   # 4D charge les .xlf par ordre alphabétique
            for tu in ET.parse(d + f).getroot().iter("trans-unit"):    # les .xlf de 4D n'ont pas d'espace de noms par défaut
                t[tu.get("resname")] = tu.findtext("target") or ""
        LOADED[lang] = t
    return LOADED[lang]
m.MULTIWORD += ["localized string", "replace string"]
m.EXTFN["localized string"] = lambda key: xlf_table(LANG["code"]).get(key, "")    # clé absente : "" (OK = 0)
m.EXTFN["replace string"] = lambda src, old, new: src.replace(old, new)
def load(path): return m.Interp(m.Klass(path))
eng = load(FSRC + "FlexEngine.4dm"); lay = load(FSRC + "FlexLayout.4dm"); st = load(SRC + "FlexDemoState.4dm")
m.CS["FlexEngine"] = m.ClassRef(eng); m.CS["FlexLayout"] = m.ClassRef(lay)
m.CS["flex"] = {"FlexEngine": m.ClassRef(eng), "FlexLayout": m.ClassRef(lay)}
m.CS["FlexDemoState"] = m.ClassRef(st)

# ---- faux formulaire : coordonnées et visibilité des objets
CONT = (640.0, 100.0, 1400.0, 640.0)   # left, top, right, bottom du conteneur
form = {}; vis = {}
def reset_form():
    form.clear(); vis.clear()
    form["fd_container"] = list(CONT); vis["fd_container"] = True
    for i in range(1, 13):
        form["fd_item_%d" % i] = [650.0, 110.0, 710.0, 140.0]; vis["fd_item_%d" % i] = True
    form["fd_nested"] = [660.0, 120.0, 780.0, 240.0]; vis["fd_nested"] = True
m.OUTCMDS["object get coordinates"] = lambda *a: form[a[1]]
m.OUTCMDS["object get best size"] = lambda *a: [(form[a[1]][2] - form[a[1]][0]), (form[a[1]][3] - form[a[1]][1])]
m.OUTCMDS["object get subform container size"] = lambda *a: [800, 600]
m.EXTFN["object get visible"] = lambda star, n: vis[n]
def setco(star, n, l, t, r, b): form[n] = [l, t, r, b]
m.EXTFN["object set coordinates"] = setco

fails = 0; checks = 0
def check(cond, msg):
    global fails, checks
    checks += 1
    if not cond:
        fails += 1; print("ÉCHEC:", msg)
def close(a, b, tol=1e-6): return abs(a - b) <= tol

def new_state(): return st.new()
def call(S, name, *args): return st.call(S, name.lower(), [float(a) if isinstance(a, (int, float)) and not isinstance(a, bool) else a for a in args])
def menu_set(S, prop, value): call(S, "_menuSet", S[prop], value)
def menu_val(S, prop): return call(S, "_menuValue", S[prop])
def sync_visibility(S):
    reset_form()
    for i in range(1, 13): vis["fd_item_%d" % i] = call(S, "isVisible", float(i))
    vis["fd_nested"] = call(S, "nestedVisible")
def do_layout(S):
    """Comme FlexDemo_refresh : visibilité, FlexLayout.new / apply. Rend (rects à plat, bounds)."""
    sync_visibility(S)
    fl = lay.new("fd_container", call(S, "layoutItems"), call(S, "containerStyle"))
    rects = lay.call(fl, "apply", []) if call(S, "hasVisibleItems") else []   # même garde que FlexDemo_refresh
    return rects, lay.call(fl, "bounds", [])
C = {"left": CONT[0], "top": CONT[1], "width": CONT[2] - CONT[0], "height": CONT[3] - CONT[1]}
def by_id(rects): return {r["id"]: r for r in rects}

# ============ 1. Valeurs initiales ============
S = new_state()
sty = call(S, "containerStyle")
check(sty == {"direction": "row", "wrap": "wrap", "justifyContent": "flex-start", "alignItems": "flex-start", "alignContent": "flex-start", "gap": 8.0, "padding": 10.0}, sty)
d1 = call(S, "itemDescriptor", 1.0)
check(d1 == {"name": "fd_item_1", "width": 60.0, "height": 30.0, "grow": 0.0, "shrink": 1.0}, d1)
check(S["count"] == 7.0 and S["sel"] == 1.0 and S["sWidth"] == 60.0, "valeurs initiales de la sélection")
check(S["mDirection"] == {"values": ["row", "row-reverse", "column", "column-reverse"], "index": 0.0}, S["mDirection"])
check(S["mPreset"]["index"] == -1.0, "aucun exemple choisi au départ")
names = call(S, "topNames")
check(len(names) == 12 and names[0] == "fd_item_1" and names[11] == "fd_item_12", names)
print("1. valeurs initiales")

# ============ 2. change() : bornes, charger / enregistrer ============
S = new_state()
S["sel"] = 5.0; call(S, "change", "fd_sel")
check(S["sWidth"] == 50.0 and S["sHeight"] == 30.0, "sel 5 charge l'item 5 (width 50)")
S["sWidth"] = 140.0; S["sGrow"] = 2.0; S["sBasisOn"] = True; S["sBasisPct"] = True; S["sBasis"] = 30.0
S["sMinAuto"] = True; S["sMaxW"] = 200.0; S["sMargin"] = 5.0; S["sOrder"] = -2.0; S["sHidden"] = False
menu_set(S, "mAlignSelf", "center"); menu_set(S, "mMarginAuto", "left+right")
call(S, "change", "fd_width")                       # n'importe quel contrôle d'item : enregistre
d5 = call(S, "itemDescriptor", 5.0)
want = {"name": "fd_item_5", "width": 140.0, "height": 30.0, "grow": 2.0, "shrink": 1.0, "basis": "30%", "minWidth": "auto", "maxWidth": 200.0,
        "margin": {"top": 5.0, "right": "auto", "bottom": 5.0, "left": "auto"}, "order": -2.0, "alignSelf": "center"}
check(d5 == want, d5)
S["sel"] = 1.0; call(S, "change", "fd_sel")
check(S["sWidth"] == 60.0 and S["sGrow"] == 0.0 and S["sMinAuto"] is False, "retour sur l'item 1 : valeurs intactes")
S["sel"] = 5.0; call(S, "change", "fd_sel")
check(S["sWidth"] == 140.0 and S["sBasisPct"] is True and menu_val(S, "mAlignSelf") == "center" and menu_val(S, "mMarginAuto") == "left+right", "item 5 rechargé")
S["sel"] = 99.0; call(S, "change", "fd_sel"); check(S["sel"] == 12.0, "sel borné à 12")
S["sel"] = -4.0; call(S, "change", "fd_sel"); check(S["sel"] == 1.0, "sel borné à 1")
S["count"] = 3.0; S["sel"] = 9.0; call(S, "change", "fd_sel"); S["count"] = 3.0; call(S, "change", "fd_count")
check(S["sel"] == 3.0, "réduire count ramène sel dans les items visibles")
for _ in range(20): call(S, "change", "fd_add")
check(S["count"] == 12.0, "+ item borné à 12")
for _ in range(20): call(S, "change", "fd_remove")
check(S["count"] == 1.0 and S["sel"] == 1.0, "− item borné à 1")
S["count"] = 0.4; call(S, "change", "fd_count"); check(S["count"] == 1.0, "count arrondi et borné")
S["gap"] = 33.0; S["nested"] = True; call(S, "change", "fd_reset")
check(S["gap"] == 8.0 and S["nested"] is False and S["count"] == 7.0 and S["mPreset"]["index"] == -1.0, "réinitialiser")
check(call(S, "itemDescriptor", 5.0) == {"name": "fd_item_5", "width": 50.0, "height": 30.0, "grow": 0.0, "shrink": 1.0}, "réinitialiser efface aussi les items")
print("2. change(), bornes, charger / enregistrer, réinitialiser")

# ============ 3. Descripteurs et style ============
S = new_state()
S["splitGaps"] = True; S["rowGap"] = 3.0; S["columnGap"] = 20.0; S["padAsym"] = True; S["padding"] = 4.0
sty = call(S, "containerStyle")
check("gap" not in sty and sty["rowGap"] == 3.0 and sty["columnGap"] == 20.0, sty)
check(sty["padding"] == {"top": 4.0, "right": 4.0, "bottom": 4.0, "left": 12.0}, sty["padding"])
g = call(S, "effectiveGaps"); check(g == {"row": 3.0, "column": 20.0}, g)
S["splitGaps"] = False; check(call(S, "effectiveGaps") == {"row": 8.0, "column": 8.0}, "gap unique")
for opt, left_auto in (("left", ("left",)), ("right", ("right",)), ("top", ("top",)), ("bottom", ("bottom",)), ("top+bottom", ("top", "bottom"))):
    S["items"][0]["marginAuto"] = opt
    mg = call(S, "itemDescriptor", 1.0)["margin"]
    check({k for k, v in mg.items() if v == "auto"} == set(left_auto) and all(v in ("auto", 0.0) for v in mg.values()), (opt, mg))
S["items"][0]["marginAuto"] = "none"; S["items"][0]["margin"] = 7.0
check(call(S, "itemDescriptor", 1.0)["margin"] == 7.0, "margin fixe : nombre")
S["items"][0]["minW"] = 40.0; check(call(S, "itemDescriptor", 1.0)["minWidth"] == 40.0, "minWidth")
S["items"][0]["basisOn"] = True; S["items"][0]["basisPct"] = False; S["items"][0]["basis"] = 90.0
check(call(S, "itemDescriptor", 1.0)["basis"] == 90.0, "basis px")
# imbrication
S = new_state(); S["nested"] = True; S["nestGrow"] = True; menu_set(S, "mNestDir", "row")
tree = call(S, "layoutItems"); names = call(S, "topNames")
check(len(tree) == 10 and len(names) == 10, (len(tree), len(names)))
nd = tree[3]
check(nd["name"] == "fd_nested" and [c["name"] for c in nd["children"]] == ["fd_item_4", "fd_item_5", "fd_item_6"], nd)
check(nd["style"]["direction"] == "row" and nd["grow"] == 1.0 and names[3] == "fd_nested" and names[4] == "fd_item_7", (nd["style"], names))
S["nestGrow"] = False; check("grow" not in call(S, "layoutItems")[3], "nestGrow décoché")
print("3. style, descripteurs, marges auto, imbrication")

# ============ 4. Visibilité ============
S = new_state(); S["count"] = 5.0; S["items"][1]["hidden"] = True
check([call(S, "isVisible", float(i)) for i in range(1, 8)] == [True, False, True, True, True, False, False], "visibilité")
S["nested"] = True; check(call(S, "nestedVisible") is True, "sous-conteneur visible (item 4 et 5)")
S["count"] = 3.0; check(call(S, "nestedVisible") is False, "sous-conteneur vide : masqué")
S = new_state(); S["count"] = 1.0; S["items"][0]["hidden"] = True
check(call(S, "hasVisibleItems") is False, "aucun item visible : pas d'apply")
S["nested"] = True; S["count"] = 6.0
for i in range(12): S["items"][i]["hidden"] = True
S["items"][4]["hidden"] = False
check(call(S, "hasVisibleItems") is True and call(S, "nestedVisible") is True, "seul un enfant du sous-conteneur est visible")
S["items"][4]["hidden"] = True; check(call(S, "hasVisibleItems") is False, "plus rien de visible")
# constat sur AJUI_flex : moteur appelé avec une collection vide, wrap + alignContent space-around
try:
    eng.call(eng.new(), "layout", [m.from_json({"left": 0, "top": 0, "width": 500, "height": 300}), m.from_json({"wrap": "wrap", "alignContent": "space-around"}), []])
    check(False, "constat attendu : division par zéro avec FlexEngine et une collection vide")
except m.FourDError:
    pass
print("4. visibilité (+ garde contre la collection vide)")

# ============ 5. Mise en page via FlexLayout (valeurs attendues calculées à la main) ============
S = new_state(); S["count"] = 4.0; S["gap"] = 8.0; S["padding"] = 10.0
menu_set(S, "mWrap", "nowrap")
rects, b = do_layout(S); R = by_id(rects)
check(b == C, b)
x = C["left"] + 10
ok = True
for i, w in zip(range(1, 5), (60, 90, 70, 110)):
    r = R["fd_item_%d" % i]; ok = ok and close(r["left"], x) and close(r["width"], w) and close(r["top"], C["top"] + 10)
    x += w + 8
check(ok, "row nowrap flex-start : items côte à côte séparés de 8 px")
check("fd_item_5" not in R and "fd_item_12" not in R, "les items masqués ne sont pas placés")
menu_set(S, "mJustify", "flex-end"); rects, _ = do_layout(S); R = by_id(rects)
check(close(R["fd_item_4"]["left"] + R["fd_item_4"]["width"], C["left"] + C["width"] - 10), "flex-end : dernier item collé au padding droit")
menu_set(S, "mJustify", "center"); menu_set(S, "mAlignItems", "center"); rects, _ = do_layout(S); R = by_id(rects)
tot = 60 + 90 + 70 + 110 + 3 * 8
check(close(R["fd_item_1"]["left"], C["left"] + 10 + (C["width"] - 20 - tot) / 2), "center : groupe centré")
check(close(R["fd_item_1"]["top"] + 15, C["top"] + C["height"] / 2), "alignItems center : centré verticalement")
menu_set(S, "mJustify", "space-between"); menu_set(S, "mAlignItems", "stretch"); rects, _ = do_layout(S); R = by_id(rects)
check(close(R["fd_item_1"]["left"], C["left"] + 10) and close(R["fd_item_4"]["left"] + 110, C["left"] + C["width"] - 10), "space-between : extrémités")
check(close(R["fd_item_2"]["height"], C["height"] - 20), "stretch : hauteur du conteneur moins padding")
# grow 1:2:1, basis 0
S = new_state(); call(S, "preset", 3.0); rects, _ = do_layout(S); R = by_id(rects)
inner = C["width"] - 20 - 16
check(close(R["fd_item_1"]["width"], inner / 4) and close(R["fd_item_2"]["width"], inner / 2) and close(R["fd_item_3"]["width"], inner / 4), "exemple 1:2:1")
# margin auto
S = new_state(); call(S, "preset", 0.0); rects, _ = do_layout(S); R = by_id(rects)
check(close(R["fd_item_5"]["left"] + R["fd_item_5"]["width"], C["left"] + C["width"] - 6), "marge auto à gauche : le dernier item est poussé à droite")
# order
S = new_state(); call(S, "preset", 5.0); rects, _ = do_layout(S); R = by_id(rects)
check(R["fd_item_7"]["left"] < R["fd_item_6"]["left"] < R["fd_item_5"]["left"] < R["fd_item_1"]["left"], "order négatif : 7, 6, 5 puis les autres")
# pourcentages
S = new_state(); call(S, "preset", 6.0); rects, _ = do_layout(S); R = by_id(rects)
inner = C["width"] - 20 - 10
check(close(R["fd_item_1"]["width"], inner * 0.3) and close(R["fd_item_2"]["width"], inner * 0.7), "basis 30 % / 70 %")
# imbrication : le sous-conteneur reçoit son rect, les enfants sont dedans
S = new_state(); call(S, "preset", 7.0); rects, _ = do_layout(S); R = by_id(rects)
n = R["fd_nested"]
inside = all(n["left"] - 1e-6 <= R["fd_item_%d" % i]["left"] and R["fd_item_%d" % i]["left"] + R["fd_item_%d" % i]["width"] <= n["left"] + n["width"] + 1e-6 for i in (4, 5, 6))
check(inside and form["fd_nested"][0] == round(n["left"]), "imbrication : enfants dans le sous-conteneur, rect appliqué à fd_nested")
check(R["fd_item_4"]["top"] < R["fd_item_5"]["top"] < R["fd_item_6"]["top"], "sous-conteneur en colonne")
print("5. mise en page FlexLayout (valeurs attendues à la main)")

# ============ 6. Annotations ============
def band_ok(bd, r): return r["left"] < bd["right"] and bd["left"] < r["left"] + r["width"] and r["top"] < bd["bottom"] and bd["top"] < r["top"] + r["height"]
S = new_state(); S["count"] = 4.0; menu_set(S, "mWrap", "nowrap"); S["gap"] = 12.0
rects, b = do_layout(S); A = call(S, "annotations", b, rects); R = by_id(rects)
gm = A["gapsMain"]
check(len(gm) == 3 and all(close(g["right"] - g["left"], 12.0) for g in gm), gm)
check(all(close(gm[k]["left"], R["fd_item_%d" % (k + 1)]["left"] + R["fd_item_%d" % (k + 1)]["width"]) for k in range(3)), "bandes de gap collées à la fin de chaque item")
check(A["gapsCross"] == [], "nowrap : pas de bande entre lignes")
menu_set(S, "mJustify", "space-between"); rects, b = do_layout(S); A = call(S, "annotations", b, rects); R = by_id(rects)
check(R["fd_item_2"]["left"] - (R["fd_item_1"]["left"] + R["fd_item_1"]["width"]) > 100, "space-between : espace réel largement supérieur au gap")
check(len(A["gapsMain"]) == 3 and all(close(g["right"] - g["left"], 12.0) for g in A["gapsMain"]), "la bande ne montre que le gap, pas l'espace de justifyContent")
menu_set(S, "mJustify", "flex-start"); rects, b = do_layout(S); A = call(S, "annotations", b, rects)
check(A["padding"] == {"left": 650.0, "top": 110.0, "right": 1390.0, "bottom": 630.0}, A["padding"])
check(A["axisMain"]["line"] == {"left": 640.0, "top": 92.0, "right": 1400.0, "bottom": 92.0}, A["axisMain"])
check(A["axisCross"]["line"] == {"left": 632.0, "top": 100.0, "right": 632.0, "bottom": 640.0}, A["axisCross"])
# axes et flèches pour les 8 combinaisons direction × wrap-reverse
glyph = {("row", False): ("►", "▼"), ("row-reverse", False): ("◄", "▼"), ("column", False): ("▼", "►"), ("column-reverse", False): ("▲", "►"),
         ("row", True): ("►", "▲"), ("row-reverse", True): ("◄", "▲"), ("column", True): ("▼", "◄"), ("column-reverse", True): ("▲", "◄")}
for (d, wr), (gm_, gc_) in glyph.items():
    S = new_state(); menu_set(S, "mDirection", d); menu_set(S, "mWrap", "wrap-reverse" if wr else "wrap")
    rects, b = do_layout(S); A = call(S, "annotations", b, rects); L = call(S, "labels", rects)
    check(A["axisMain"]["arrow"]["text"] == gm_ and A["axisCross"]["arrow"]["text"] == gc_, (d, wr, A["axisMain"]["arrow"]["text"], A["axisCross"]["arrow"]["text"]))
    check(L["arrMain"] == gm_ and L["arrCross"] == gc_, "libellés des flèches")
    horiz = d.startswith("row")
    ml = A["axisMain"]["line"]; cl = A["axisCross"]["line"]
    check((ml["top"] == ml["bottom"]) == horiz and (cl["left"] == cl["right"]) == horiz, "axe principal horizontal ssi row")
# libellés des axes
S = new_state(); menu_set(S, "mDirection", "column-reverse"); menu_set(S, "mWrap", "wrap-reverse")
L = call(S, "labels", []); check(L["axMain"] == "Axe principal (column-reverse) : bas → haut" and L["axCross"] == "Axe transversal : droite → gauche", (L["axMain"], L["axCross"]))
# wrap : plusieurs lignes, bandes de gap entre lignes
S = new_state(); S["count"] = 12.0; S["splitGaps"] = True; S["rowGap"] = 14.0; S["columnGap"] = 6.0
for i in range(12): S["items"][i]["width"] = 150.0
rects, b = do_layout(S); R = by_id(rects); A = call(S, "annotations", b, rects)
tops = sorted({round(R["fd_item_%d" % i]["top"], 3) for i in range(1, 13)})
check(len(tops) >= 3, ("lignes", tops))
check(len(A["gapsCross"]) == len(tops) - 1 and all(close(g["bottom"] - g["top"], 14.0) for g in A["gapsCross"]), A["gapsCross"])
check(all(close(g["right"] - g["left"], 6.0) for g in A["gapsMain"]), "bandes de colonnes = columnGap")
nb_per_line = [sum(1 for i in range(1, 13) if round(R["fd_item_%d" % i]["top"], 3) == t) for t in tops]
check(len(A["gapsMain"]) == sum(n - 1 for n in nb_per_line), (len(A["gapsMain"]), nb_per_line))
# column : rowGap sépare les items sur l'axe principal
S = new_state(); S["count"] = 3.0; menu_set(S, "mDirection", "column"); menu_set(S, "mWrap", "nowrap"); S["splitGaps"] = True; S["rowGap"] = 9.0; S["columnGap"] = 30.0
rects, b = do_layout(S); A = call(S, "annotations", b, rects)
check(len(A["gapsMain"]) == 2 and all(close(g["bottom"] - g["top"], 9.0) for g in A["gapsMain"]), A["gapsMain"])
# aucun gap : aucune bande ; padding asymétrique
S = new_state(); S["gap"] = 0.0; S["padAsym"] = True; S["padding"] = 5.0; menu_set(S, "mWrap", "nowrap")
rects, b = do_layout(S); A = call(S, "annotations", b, rects)
check(A["gapsMain"] == [] and A["padding"]["left"] == 640.0 + 15 and A["padding"]["right"] == 1400.0 - 5, "gap 0 : pas de bande ; padding gauche × 3")
print("6. annotations (axes, flèches, bandes de gap, padding)")

# ============ 7. Exemples prédéfinis et état aléatoire : invariants ============
for n in range(9):
    S = new_state(); call(S, "preset", float(n)); rects, b = do_layout(S); A = call(S, "annotations", b, rects)
    check(len(rects) >= 1 and S["mPreset"]["index"] == -1.0, "preset %d se calcule" % n)
rnd = random.Random(1202)
MENUS = {"mDirection": 4, "mWrap": 3, "mJustify": 6, "mAlignItems": 5, "mAlignContent": 7, "mNestDir": 4}
overlaps = 0; N = 600
for t in range(N):
    S = new_state()
    for k, nv in MENUS.items(): S[k]["index"] = float(rnd.randrange(nv))
    S["count"] = float(rnd.randint(1, 12)); S["gap"] = float(rnd.randint(0, 30)); S["splitGaps"] = rnd.random() < 0.5
    S["rowGap"] = float(rnd.randint(0, 30)); S["columnGap"] = float(rnd.randint(0, 30)); S["padding"] = float(rnd.randint(0, 25))
    S["padAsym"] = rnd.random() < 0.3; S["nested"] = rnd.random() < 0.4; S["nestGrow"] = rnd.random() < 0.5
    for i in range(12):
        it = S["items"][i]
        it["width"] = float(rnd.randint(20, 220)); it["height"] = float(rnd.randint(20, 100))
        it["grow"] = float(rnd.choice([0, 0, 1, 2])); it["shrink"] = float(rnd.choice([0, 1, 1, 2]))
        it["basisOn"] = rnd.random() < 0.2; it["basis"] = float(rnd.randint(0, 200))
        it["minW"] = float(rnd.choice([0, 0, 30])); it["maxW"] = float(rnd.choice([0, 0, 150, 250]))
        it["margin"] = float(rnd.choice([0, 0, 4, 10])); it["order"] = float(rnd.choice([0, 0, 0, -1, 1]))
        it["hidden"] = rnd.random() < 0.1
        it["alignSelf"] = rnd.choice(["auto", "auto", "stretch", "flex-start", "flex-end", "center"])
        it["marginAuto"] = rnd.choice(["none", "none", "none", "left", "right", "top", "bottom"])
    try:
        rects, b = do_layout(S); A = call(S, "annotations", b, rects); L = call(S, "labels", rects)
    except m.FourDError as e:
        import json as _j
        print("état en cause :", _j.dumps({k: S[k] for k in ("count","gap","rowGap","columnGap","padding","splitGaps","padAsym","nested","nestGrow","mDirection","mWrap","mJustify","mAlignItems","mAlignContent","mNestDir")}, ensure_ascii=False))
        print("items :", _j.dumps(S["items"][:int(S["count"])]))
        check(False, "état aléatoire %d : erreur mini4d %s" % (t, e)); continue
    R = by_id(rects); topn = call(S, "topNames")
    tops_r = [R[n] for n in topn if n in R]
    check(len(A["gapsMain"]) <= 11 and len(A["gapsCross"]) <= 11, "pool d'objets suffisant (%d, %d)" % (len(A["gapsMain"]), len(A["gapsCross"])))
    for bd in A["gapsMain"]:
        if any(band_ok(bd, r) for r in tops_r):
            overlaps += 1
    visible_leaf = [i for i in range(1, 13) if call(S, "isVisible", float(i))]
    check(all(("fd_item_%d" % i) in R for i in visible_leaf), "tous les items visibles sont placés")
    check(all(("fd_item_%d" % i) not in R for i in range(1, 13) if i not in visible_leaf), "aucun item masqué n'est placé")
    check(isinstance(L["styleJson"], str) and L["itemJson"].startswith("fd_item_1 :"), "textes d'information")
print("7. 9 exemples + %d états aléatoires : bandes de gap sur un item = %d" % (N, overlaps))
check(overlaps == 0, "des bandes de gap recouvrent un item (%d)" % overlaps)

# 8. menus.json (menu « Démo » déclaratif) et filet de sécurité du formulaire -----------------------------
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "AJUI_Alignment", "Project", "Sources")
raw = open(os.path.join(ROOT, "menus.json"), "rb").read()
check(raw.startswith(b"\xef\xbb\xbf"), "menus.json garde son BOM")
mj = json.loads(raw.decode("utf-8-sig"))
byl = {mm["link"]: mm for mm in mj["menus"]}
check([i["link"] for i in mj["bars"][0]["items"]] == [32001, 32002, 32004, 32003], "barre : Fichier, Édition, Démo, Mode")
check(byl[32004]["title"] == ":xliff:fd_menu_demo" and [(i["title"], i["method"]) for i in byl[32004]["items"]] ==
      [("FlexDemo", "FlexDemo"), (":xliff:fg_menu_guide", "FlexGuide"), (":xliff:fd_menu_testForm", "launch_flexboxFormTest"), (":xliff:fd_menu_xliffPro", "FlexDemo_xliffPro")], "menu Démo : entrées (références XLIFF) et méthodes")
_xr = lambda ref: xlf_table("fr")[ref[len(":xliff:"):]]
check(_xr(byl[32004]["title"]) == "Démo" and _xr(byl[32004]["items"][1]["title"]) == "Guide Flexbox" and _xr(byl[32004]["items"][2]["title"]) == "Formulaire de test" and _xr(byl[32004]["items"][3]["title"]) == "Ouvrir XLIFF Pro", "menu Démo : les références XLIFF se résolvent en français comme avant")
# FlexDemo_xliffPro : la méthode existe, On Startup l'appelle, le lancement réel n'est pas exécutable hors 4D
_xp = os.path.join(ROOT, "Methods", "FlexDemo_xliffPro.4dm")
check(os.path.isfile(_xp) and 'EXECUTE METHOD("_4DPopXliff"' in open(_xp, encoding="utf-8").read() and os.path.isfile(os.path.join(ROOT, "Methods", "FlexDemo_xliffPro_onErr.4dm")), "FlexDemo_xliffPro + gestionnaire d'erreur")
_st = [l.strip() for l in open(os.path.join(ROOT, "DatabaseMethods", "onStartup.4dm"), encoding="utf-8") if l.strip() and not l.strip().startswith("//")]
check(_st == ["FlexDemo_menuBar", "FlexDemo_xliffPro(True)", "FlexDemo"], "onStartup appelle FlexDemo_xliffPro(True) avant FlexDemo : %r" % _st)
check(byl[32001]["items"][0] == {"title": "FlexDemo", "method": "FlexDemo"} and byl[32001]["items"][-1].get("action") == "quit", "Fichier : FlexDemo ajouté, Quitter conservé")
check([i.get("action") for i in byl[32003]["items"]] == ["design"] and len(byl[32002]["items"]) == 9, "Édition et Mode intacts")
frm = json.load(open(os.path.join(ROOT, "Forms", "FlexDemo", "form.4DForm"), encoding="utf-8-sig"))
def _find(o, k):
    if isinstance(o, dict):
        if k in o: return o[k]
        for v in o.values():
            r = _find(v, k)
            if r is not None: return r
    elif isinstance(o, list):
        for v in o:
            r = _find(v, k)
            if r is not None: return r
rl = _find(frm, "fd_relaunch")
check(rl is not None and rl["type"] == "button" and rl["method"] == "FlexDemo_onControl" and rl["shortcutAccel"] is True, "bouton fd_relaunch + raccourci")
check('objectName="fd_relaunch"' in open(os.path.join(ROOT, "Methods", "FlexDemo_onControl.4dm"), encoding="utf-8").read(), "FlexDemo_onControl traite fd_relaunch")
print("8. menus.json et bouton de relance : OK" if not fails else "8. ECHEC")

# ============ 10. minHeight / maxHeight, width / height en %, padding en % =====
# Moteur (AJUI_flex FlexEngine._item, _len, _box) : minHeight / maxHeight en px ; "NN%" de la taille INTÉRIEURE du conteneur
# pour width / height ; padding "NN%" = % de la LARGEUR du conteneur sur les quatre côtés ; min l'emporte sur max (_clamp).
def one(prop_setter, wrap="nowrap"):
    S = new_state(); S["count"] = 1.0; menu_set(S, "mWrap", wrap); prop_setter(S["items"][0], S)
    rects, b = do_layout(S); return S, by_id(rects)["fd_item_1"], rects, b
def setit(**kw):
    def f(it, S): it.update({k: (float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v) for k, v in kw.items()})
    return f
# -- descripteurs
S = new_state(); S["items"][0].update(widthPct=True, width=25.0, heightPct=True, height=40.0, minH=20.0, maxH=90.0)
check(call(S, "itemDescriptor", 1.0) == {"name": "fd_item_1", "width": "25%", "height": "40%", "grow": 0.0, "shrink": 1.0, "minHeight": 20.0, "maxHeight": 90.0}, call(S, "itemDescriptor", 1.0))
check(call(S, "itemDescriptor", 2.0) == {"name": "fd_item_2", "width": 90.0, "height": 40.0, "grow": 0.0, "shrink": 1.0}, "item 2 inchangé (0 = non défini)")
S = new_state(); S["padPct"] = True; S["padding"] = 5.0
check(call(S, "containerStyle")["padding"] == "5%", call(S, "containerStyle"))
S["padAsym"] = True
check(call(S, "containerStyle")["padding"] == {"top": "5%", "right": "5%", "bottom": "5%", "left": "15%"}, call(S, "containerStyle"))
# -- sélection : charger / enregistrer les nouvelles propriétés
S = new_state(); S["sel"] = 3.0; call(S, "change", "fd_sel")
S["sMinH"] = 55.0; S["sMaxH"] = 77.0; S["sWidthPct"] = True; S["sHeightPct"] = True; call(S, "change", "fd_minH")
check(S["items"][2]["minH"] == 55.0 and S["items"][2]["maxH"] == 77.0 and S["items"][2]["widthPct"] is True and S["items"][2]["heightPct"] is True, "store() enregistre minH / maxH / %")
S["sel"] = 1.0; call(S, "change", "fd_sel"); check(S["sMinH"] == 0.0 and S["sWidthPct"] is False, "l'item 1 n'est pas modifié")
S["sel"] = 3.0; call(S, "change", "fd_sel"); check(S["sMinH"] == 55.0 and S["sMaxH"] == 77.0 and S["sWidthPct"] is True, "load() recharge minH / maxH / %")
S["sWidthPct"] = False; call(S, "change", "fd_widthPct"); check(S["sWidth"] == 80.0 and S["items"][2]["widthPct"] is False, "bascule % -> px")
S["sWidthPct"] = True; call(S, "change", "fd_widthPct"); check(S["sWidth"] == 25.0 and S["items"][2]["width"] == 25.0, "bascule px -> %")
S["sHeightPct"] = False; call(S, "change", "fd_heightPct"); check(S["sHeight"] == 40.0, "bascule height % -> px")
S["padPct"] = True; call(S, "change", "fd_padPct"); check(S["padding"] == 3.0, "padding en % : 3 par défaut")
S["padPct"] = False; call(S, "change", "fd_padPct"); check(S["padding"] == 10.0, "padding en px : 10 par défaut")
# -- logique pure
S = new_state(); S["items"][0].update(minH=100.0, maxH=40.0)
check(call(S, "limits", 1.0) == {"minH": 100.0, "maxH": 40.0, "conflict": True}, "min > max détecté")
check(call(S, "clampHeight", 10.0, 1.0) == 100.0 and call(S, "clampHeight", 500.0, 1.0) == 100.0, "min l'emporte sur max")
S["items"][0].update(minH=0.0, maxH=50.0)
check(call(S, "limits", 1.0)["conflict"] is False and call(S, "clampHeight", 80.0, 1.0) == 50.0 and call(S, "clampHeight", 30.0, 1.0) == 30.0, "maxHeight seul")
S["items"][0].update(minH=0.0, maxH=0.0); check(call(S, "clampHeight", 80.0, 1.0) == 80.0, "0 = non défini")
check(call(S, "resolvePercent", 25.0, 740.0) == 185.0 and call(S, "resolvePercent", 150.0, 740.0) == 1110.0 and call(S, "resolvePercent", 50.0, 0.0) == 0.0, "resolvePercent")
S = new_state(); S["padPct"] = True; S["padding"] = 5.0
check(call(S, "effectivePadding", 760.0) == {"top": 38.0, "right": 38.0, "bottom": 38.0, "left": 38.0}, call(S, "effectivePadding", 760.0))
S["padAsym"] = True; check(call(S, "effectivePadding", 760.0)["left"] == 114.0, "padding gauche × 3 en %")
check(call(S, "effectivePadding", 0.0) == {"top": 0.0, "right": 0.0, "bottom": 0.0, "left": 0.0}, "conteneur de largeur 0")
S = new_state(); check(call(S, "effectivePadding", 999.0) == {"top": 10.0, "right": 10.0, "bottom": 10.0, "left": 10.0}, "px : la largeur est ignorée")
# -- le moteur AJUI_flex applique ces valeurs (chiffres calculés à la main)
S, r, _, b = one(setit(widthPct=True, width=25)); check(close(r["width"], 185.0) and close(r["height"], 30.0), "width 25 %% de la largeur intérieure (760 - 2 × 10 = 740) = 185 : %r" % r)
S, r, _, b = one(setit(widthPct=True, width=150, shrink=0)); check(close(r["width"], 1110.0), "width 150 %% (> 100) sans shrink : 1110, l'item déborde : %r" % r["width"])
S, r, _, b = one(setit(widthPct=True, width=150)); check(close(r["width"], 740.0), "width 150 %% avec shrink 1 : ramené à la largeur intérieure 740 : %r" % r["width"])
S, r, _, b = one(setit(heightPct=True, height=50)); check(close(r["height"], 260.0), "height 50 %% de la hauteur intérieure (540 - 20 = 520) = 260 : %r" % r["height"])
S, r, _, b = one(setit(minH=100)); check(close(r["height"], 100.0) and close(r["width"], 60.0), "minHeight 100 relève la hauteur 30 : %r" % r["height"])
S, r, _, b = one(setit(maxH=20)); check(close(r["height"], 20.0), "maxHeight 20 plafonne la hauteur 30 : %r" % r["height"])
S, r, _, b = one(setit(minH=80, maxH=40)); check(close(r["height"], 80.0), "min 80 > max 40 : min l'emporte (80) : %r" % r["height"])
S, r, _, b = one(setit(minH=10, maxH=200)); check(close(r["height"], 30.0), "hauteur 30 dans [10 ; 200] : inchangée")
def col(it, S): it.update(minH=150.0, grow=1.0); menu_set(S, "mDirection", "column")
S, r, _, b = one(col); check(close(r["height"], 150.0) or r["height"] > 150.0, "axe principal vertical : minHeight 150 respecté malgré grow/shrink : %r" % r["height"])
def colmax(it, S): it.update(maxH=100.0, grow=1.0); menu_set(S, "mDirection", "column")
S, r, _, b = one(colmax); check(close(r["height"], 100.0), "axe principal vertical : grow plafonné par maxHeight 100 : %r" % r["height"])
# padding en %
S = new_state(); S["count"] = 1.0; S["padPct"] = True; S["padding"] = 5.0; rects, b = do_layout(S); r = by_id(rects)["fd_item_1"]
check(close(r["left"], 640 + 38.0) and close(r["top"], 100 + 38.0), "padding 5 %% = 38 px de la LARGEUR (haut aussi) : %r" % ((r["left"], r["top"]),))
A = call(S, "annotations", b, rects); check(close(A["padding"]["left"], 678.0) and close(A["padding"]["top"], 138.0) and close(A["padding"]["right"], 1362.0) and close(A["padding"]["bottom"], 602.0), A["padding"])
S["padAsym"] = True; rects, b = do_layout(S); r = by_id(rects)["fd_item_1"]; check(close(r["left"], 640 + 114.0), "padding gauche 15 %% = 114 : %r" % r["left"])
# cas limites : padding > conteneur
S = new_state(); S["count"] = 3.0; S["padPct"] = True; S["padding"] = 60.0; rects, b = do_layout(S); A = call(S, "annotations", b, rects); L = call(S, "labels", rects, b)
check(all(r["width"] >= 0 and r["height"] >= 0 for r in rects), "padding 60 % : aucune taille négative")
P = A["padding"]; check(P["right"] >= P["left"] and P["bottom"] >= P["top"] and P["left"] <= C["left"] + C["width"] and P["top"] <= C["top"] + C["height"], "cadre de padding borné au conteneur : %r" % P)
check("60 % (= 456" in L["padding"], L["padding"])
# cas limites : conteneur de taille 0
_save = CONT
for _dims in ((0.0, 0.0), (0.0, 300.0), (300.0, 0.0)):
    CONT = (640.0, 100.0, 640.0 + _dims[0], 100.0 + _dims[1])
    for _cfg in ("px", "pct", "limits"):
        S = new_state(); S["count"] = 4.0
        if _cfg == "pct":
            S["padPct"] = True; S["padding"] = 5.0
            for _k in range(3): S["items"][_k].update(widthPct=True, width=50.0, heightPct=True, height=50.0)
        if _cfg == "limits":
            S["items"][0].update(minH=40.0, maxH=20.0); S["items"][1].update(minH=500.0)
        try:
            rects, b = do_layout(S); A = call(S, "annotations", b, rects); L = call(S, "labels", rects, b); ok = True
        except m.FourDError as e:
            ok = False; print("erreur conteneur", _dims, _cfg, e)
        check(ok and all(r["width"] >= 0 and r["height"] >= 0 for r in rects), "conteneur %s × %s (%s) : pas d'erreur, tailles >= 0" % (_dims + (_cfg,)))
        if ok and _cfg == "limits" and _dims == (0.0, 0.0): check(close(by_id(rects)["fd_item_1"]["height"], 40.0), "min 40 l'emporte même dans un conteneur de hauteur 0")
        if ok and _cfg == "pct" and _dims[0] == 0.0: check(all(close(by_id(rects)["fd_item_%d" % k]["width"], 0.0) for k in (1, 2, 3)), "width % d'un conteneur de largeur 0 = 0")
CONT = _save
# annotations des limites + textes
S = new_state(); S["count"] = 1.0; S["items"][0].update(minH=60.0, maxH=45.0); call(S, "load"); rects, b = do_layout(S); r = by_id(rects)["fd_item_1"]
LL = call(S, "limitLines", r, 1.0)
check(close(LL["min"]["top"], r["top"] + 60.0) and close(LL["min"]["bottom"], r["top"] + 60.0) and close(LL["min"]["left"], r["left"] - 6) and close(LL["min"]["right"], r["left"] + r["width"] + 6), LL["min"])
check(close(LL["max"]["top"], r["top"] + 45.0), LL["max"])
L = call(S, "labels", rects, b); check(L["minH"] == "minHeight : 60 px" and "min > max" in L["maxH"], (L["minH"], L["maxH"]))
S = new_state(); LL = call(S, "limitLines", {"left": 0.0, "top": 0.0, "width": 10.0, "height": 10.0}, 1.0); check(LL["min"] is None and LL["max"] is None, "pas de trait si 0")
L = call(S, "labels", [], C); check(L["minH"] == "minHeight : aucun" and L["maxH"] == "maxHeight : aucun" and L["width"] == "width : 60 px" and L["padding"] == "padding : 10 px", L)
S["items"][0].update(widthPct=True, width=30.0); call(S, "load"); L = call(S, "labels", [], C); check(L["width"].startswith("width : 30 % "), L["width"])
# exemple 9 et état aléatoire sur les nouvelles propriétés
S = new_state(); call(S, "preset", 8.0); rects, b = do_layout(S); R = by_id(rects); inner = 760 - 2 * 22.8
check(close(R["fd_item_1"]["width"], inner * 0.20, 1e-3) and close(R["fd_item_2"]["width"], inner * 0.35, 1e-3), "exemple 9 : width 20 %% et 35 %% de %.1f" % inner)
check(close(R["fd_item_3"]["height"], 150.0) and close(R["fd_item_4"]["height"], 30.0), "exemple 9 : minHeight 150 (3), maxHeight 30 (4)")
check(close(R["fd_item_5"]["height"], (540 - 2 * 22.8) * 0.4, 1e-3), "exemple 9 : height 40 % de la hauteur intérieure")
rnd2 = random.Random(2026); bad = 0; N2 = 300
for _t in range(N2):
    S = new_state(); S["count"] = float(rnd2.randint(1, 12)); S["padPct"] = rnd2.random() < 0.5; S["padding"] = float(rnd2.choice([0, 3, 10, 40, 60]))
    S["padAsym"] = rnd2.random() < 0.3; menu_set(S, "mDirection", rnd2.choice(["row", "column", "row-reverse", "column-reverse"])); menu_set(S, "mWrap", rnd2.choice(["nowrap", "wrap", "wrap-reverse"]))
    menu_set(S, "mAlignItems", rnd2.choice(["stretch", "flex-start", "center"]))
    for it in S["items"]:
        it["minH"] = float(rnd2.choice([0, 0, 20, 60, 200])); it["maxH"] = float(rnd2.choice([0, 0, 25, 70, 100]))
        it["widthPct"] = rnd2.random() < 0.3; it["heightPct"] = rnd2.random() < 0.2
        if it["widthPct"]: it["width"] = float(rnd2.choice([10, 25, 50, 100, 150]))
        if it["heightPct"]: it["height"] = float(rnd2.choice([10, 30, 50, 100]))
        it["grow"] = float(rnd2.choice([0, 0, 1])); it["shrink"] = float(rnd2.choice([0, 1, 1]))
    try:
        rects, b = do_layout(S); R = by_id(rects); A = call(S, "annotations", b, rects); L = call(S, "labels", rects, b)
    except m.FourDError as e:
        bad += 1; print("état aléatoire en échec :", e); continue
    for _i in range(1, int(S["count"]) + 1):
        _it = S["items"][_i - 1]; _r = R.get("fd_item_%d" % _i)
        if _r is None: continue
        if _r["width"] < -1e-6 or _r["height"] < -1e-6: bad += 1
        if _it["minH"] > 0 and _r["height"] < _it["minH"] - 1e-6: bad += 1
        if _it["maxH"] > 0 and _it["minH"] <= _it["maxH"] and _r["height"] > _it["maxH"] + 1e-6: bad += 1
print("10. minHeight / maxHeight, %% en width / height / padding, cas limites, %d états aléatoires : violations = %d" % (N2, bad))
check(bad == 0, "des invariants min / max ou des tailles négatives sont violés (%d)" % bad)
# 9. fenêtre redimensionnable dans les deux sens (propriétés du formulaire ; le comportement réel n'est pas testable hors 4D)
check(frm["windowSizingX"] == "variable" and frm["windowSizingY"] == "variable", "fenêtre redimensionnable (sizing variable)")
check(0 < frm["windowMinWidth"] <= 900 and 0 < frm["windowMinHeight"] <= 660, "taille minimale <= 900 × 660")
check(frm["windowMinWidth"] < frm["width"] <= frm["windowMaxWidth"] and frm["windowMinHeight"] < frm["height"] <= frm["windowMaxHeight"], "min < taille d'ouverture <= max")
check(frm["width"] <= 1280 and frm["height"] <= 800, "taille d'ouverture compatible avec un écran 1280 × 800")
_o = frm["pages"][1]["objects"]
check(_o["fd_container"]["sizingX"] == "grow" and _o["fd_container"]["sizingY"] == "grow", "le conteneur suit la fenêtre")
check("rightMargin" not in frm and "bottomMargin" not in frm and "formSizeAnchor" not in frm, "Set Size (width/height), pas de limites calculées sur les objets")
check(frm["windowMinWidth"] - _o["fd_container"]["left"] - 10 >= 200, "zone de démo >= 200 px à la largeur minimale")
mnw, mnh = frm["windowMinWidth"], frm["windowMinHeight"]
_block = [(n, o) for n, o in _o.items() if o.get("visibility") != "hidden" and o["left"] + o["width"] > mnw and o.get("sizingX", "fixed") not in ("grow", "move")]
check(not _block, "aucun objet fixe ne dépasse windowMinWidth (bloque la réduction en largeur) : %r" % [(n, _o[n]["left"]+_o[n]["width"], _o[n].get("sizingX")) for n, o in _block])
_blockH = [(n, o) for n, o in _o.items() if o.get("visibility") != "hidden" and o["top"] + o["height"] > mnh and o.get("sizingY", "fixed") not in ("grow", "move")]
check(not _blockH, "aucun objet fixe ne dépasse windowMinHeight (bloque la réduction en hauteur) : %r" % [(n, _o[n]["top"]+_o[n]["height"], _o[n].get("sizingY")) for n, o in _blockH])
for _n in ("lbl_axMain", "lbl_axCross", "lbl_axGap", "lbl_axPad", "hlp_legend", "fd_axMainLine"):
    check(_o[_n].get("sizingX") == "grow", "%s : sizingX grow (largeur de la zone de démo)" % _n)
check(_o["fd_arrMain"].get("sizingX") == "move", "fd_arrMain : sizingX move (bord droit de la zone de démo)")
check(_o["fd_padRect"].get("sizingX") == "grow" and _o["fd_padRect"].get("sizingY") == "grow", "fd_padRect : grow / grow")
check(_o["fd_axCrossLine"].get("sizingY") == "grow", "fd_axCrossLine : sizingY grow")
check(_o["fd_arrCross"].get("sizingY") == "move", "fd_arrCross : sizingY move (bord bas de la zone de démo)")
check(all((o["left"] + o["width"]) <= frm["width"] and (o["top"] + o["height"]) <= frm["height"] for o in _o.values()), "tous les objets tiennent dans la fenêtre d'ouverture")
check('Open form window("FlexDemo"; Plain form window' in open(os.path.join(ROOT, "Methods", "FlexDemo.4dm"), encoding="utf-8").read(), "fenêtre Plain form window")
# On Resize : le calcul de mise en page lit la taille ACTUELLE du conteneur (un conteneur plus petit donne une mise en page plus petite)
_save = CONT; _pos = []
for _w, _h in ((760.0, 540.0), (300.0, 250.0), (900.0, 700.0)):
    CONT = (640.0, 100.0, 640.0 + _w, 100.0 + _h)
    S = new_state(); rects, b = do_layout(S); R = by_id(rects)
    check(close(b["width"], _w) and close(b["height"], _h), "bounds suit la taille du conteneur %s × %s" % (_w, _h))
    check(all(R["fd_item_%d" % i]["left"] + R["fd_item_%d" % i]["width"] <= 640.0 + _w + 1e-6 for i in range(1, 8)), "items dans le conteneur %s × %s" % (_w, _h))
    _pos.append((R["fd_item_7"]["left"], R["fd_item_7"]["top"]))
CONT = _save
check(_pos[0] != _pos[1], "un conteneur plus petit donne une mise en page différente (On Resize) : %r" % (_pos,))
print("9. fenêtre redimensionnable (propriétés du formulaire) : OK" if not fails else "9. ECHEC")

# 11. langues : mêmes calculs dans les cinq langues, aucune clé ni %n visible, valeurs techniques intactes ---------------
import re
_code0 = LANG["code"]; _ref = {}
LANGS = sorted(d[:-6] for d in os.listdir(RES) if d.endswith(".lproj"))
check(LANGS == ["de", "en", "es", "fr", "it"], "cinq dossiers .lproj : %r" % (LANGS,))
for lg in ["fr"] + [x for x in LANGS if x != "fr"]:     # le français (référence) d'abord
    LANG["code"] = lg
    S = new_state()
    check(len(S["mPreset"]["values"]) == 9 and len(set(S["mPreset"]["values"])) == 9 and all(v and not v.startswith("fd_") for v in S["mPreset"]["values"]), "%s : 9 noms d'exemples distincts" % lg)
    check(len(S["mMarginAuto"]["values"]) == 7 and S["mMarginAuto"]["keys"] == ["none", "left", "right", "top", "bottom", "left+right", "top+bottom"], "%s : margin auto : valeurs techniques conservées" % lg)
    check(all(v and not v.startswith("fd_") for v in S["mMarginAuto"]["values"]), "%s : margin auto : textes traduits" % lg)
    menu_set(S, "mMarginAuto", "left+right"); check(menu_val(S, "mMarginAuto") == "left+right" and S["mMarginAuto"]["index"] == 5.0, "%s : sélection par valeur technique" % lg)
    S["items"][0]["marginAuto"] = "left+right"; call(S, "load"); _d = call(S, "itemDescriptor", 1.0); _ref.setdefault("desc", _d); check(_d == _ref["desc"] and _d["margin"] != "left+right", "%s : descripteur de margin auto identique dans toutes les langues : %r" % (lg, _d))
    # menus CSS : jamais traduits
    check(S["mDirection"]["values"] == ["row", "row-reverse", "column", "column-reverse"] and "keys" not in S["mDirection"], "%s : valeurs CSS inchangées" % lg)
    # langue du menu fd_lang
    check(S["mLang"]["keys"] == ["auto", "fr", "it", "en", "de", "es"] and S["mLang"]["values"][0] not in ("", "fd_lang_auto"), "%s : menu de langue" % lg)
    call(S, "setLanguage", "de"); check(call(S, "languageCode") == "de" and S["mLang"]["index"] == 4.0, "setLanguage(de)")
    call(S, "setLanguage", "zz"); check(call(S, "languageCode") == "de", "code inconnu : sélection inchangée")
    # le moteur reçoit exactement les mêmes valeurs dans toutes les langues
    for _n in range(9):
        S = new_state(); call(S, "preset", float(_n)); rects, b = do_layout(S)
        sig = json.dumps([call(S, "containerStyle"), call(S, "layoutItems"), sorted((r["id"], round(r["left"], 3), round(r["top"], 3), round(r["width"], 3), round(r["height"], 3)) for r in rects)], sort_keys=True)
        if lg == "fr": _ref[_n] = sig
        check(sig == _ref[_n], "%s : exemple %d : style, items et rects identiques à ceux du français" % (lg, _n + 1))
        L = call(S, "labels", rects, b)
        bad = [(k, v) for k, v in L.items() if isinstance(v, str) and (re.search(r"fd_(?:lbl|tip|sec|chk|btn|hlp|pre|mar|cap|lang|menu|win)_", v) or re.search(r"%\d", v))]
        check(not bad, "%s : exemple %d : aucune clé ni %%n dans les textes : %r" % (lg, _n + 1, bad))
    # états variés : tous les textes calculés sont renseignés (sans clé brute)
    for cfg in range(6):
        S = new_state(); S["count"] = float([1, 3, 12, 5, 7, 2][cfg]); S["padPct"] = cfg % 2 == 1; S["splitGaps"] = cfg % 3 == 0
        menu_set(S, "mDirection", ["row", "column", "row-reverse", "column-reverse", "row", "column"][cfg]); menu_set(S, "mWrap", ["wrap", "wrap-reverse", "nowrap", "wrap", "wrap", "wrap"][cfg])
        S["items"][0].update(minH=60.0, maxH=45.0, widthPct=bool(cfg % 2), width=30.0); call(S, "load")
        S["sel"] = float([1, 3, 12, 6, 7, 2][cfg]); call(S, "load")
        rects, b = do_layout(S); L = call(S, "labels", rects, b)
        check(all(isinstance(v, str) for v in L.values()) and not [k for k, v in L.items() if re.search(r"fd_(?:lbl|tip|sec|chk|btn|hlp|pre|mar|cap|lang|menu|win)_|%\d", v)], "%s : états variés %d : textes complets" % (lg, cfg))
# fr : textes identiques à ceux d'avant la traduction (exemples) ; en : un échantillon traduit
LANG["code"] = "fr"; S = new_state(); L = call(S, "labels", [], C)
check(L["count"] == "items visibles : 7 / 12" and L["sel"] == "item sélectionné : 1" and L["selTitle"] == "ITEM SÉLECTIONNÉ : fd_item_1", (L["count"], L["sel"], L["selTitle"]))
check(L["axMain"] == "Axe principal (row) : gauche → droite" and L["axGap"] == "gap : lignes 8 px / colonnes 8 px" and L["axPad"] == "padding : haut 10 droite 10 bas 10 gauche 10", (L["axMain"], L["axGap"], L["axPad"]))
LANG["code"] = "en"; S = new_state(); L = call(S, "labels", [], C)
check(L["count"] == "visible items: 7 / 12" and L["axMain"] == "Main axis (row): left → right" and L["axPad"] == "padding: top 10 right 10 bottom 10 left 10" and L["maxH"] == "maxHeight : none", (L["count"], L["axMain"], L["axPad"], L["maxH"]))
LANG["code"] = "de"; S = new_state(); L = call(S, "labels", [], C)
check(L["axCross"] == "Querachse: oben → unten" and S["mPreset"]["values"][1] == "Raster mit Zeilenumbruch", (L["axCross"], S["mPreset"]["values"][1]))
# clé absente de tous les .xlf : _t renvoie la clé (Localized string renvoie "" avec OK = 0)
LANG["code"] = "fr"; _saved = xlf_table("fr").pop("fd_lbl_none")
S = new_state(); L = call(S, "labels", [], C); check(L["minH"] == "minHeight : fd_lbl_none", "clé manquante : la clé s'affiche (%r)" % L["minH"])
xlf_table("fr")["fd_lbl_none"] = _saved
LANG["code"] = _code0
print("11. cinq langues : mêmes calculs, aucune clé ni %n visible, valeurs techniques intactes : OK" if not fails else "11. ECHEC")

print("\n%d contrôles, %d échec(s)" % (checks, fails))
sys.exit(1 if fails else 0)
