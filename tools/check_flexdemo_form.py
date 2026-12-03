"""Vérifie hors 4D la cohérence de Forms/FlexDemo/form.4DForm avec le code (ce que 4D ne dira qu'à l'ouverture) :
BOM UTF-8, JSON valide, types d'objets et événements connus, méthodes référencées existantes, propriétés Form.* liées
déclarées dans cs.FlexDemoState (ou fournies par labels()), noms d'objets utilisés par le code présents dans le formulaire.
Ne prouve pas que 4D accepte le formulaire. Usage : python3 tools/check_flexdemo_form.py"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AJUI_Alignment", "Project", "Sources")
FORM = os.path.join(ROOT, "Forms", "FlexDemo", "form.4DForm")
raw = open(FORM, "rb").read()
errors = []
def err(msg): errors.append(msg)
if not raw.startswith(b"\xef\xbb\xbf"): err("BOM UTF-8 absent")
form = json.loads(raw.decode("utf-8-sig"))
TYPES = {"button", "buttonGrid", "checkbox", "combo", "dropdown", "groupBox", "input", "line", "list", "listbox", "oval", "picture",
         "pictureButton", "picturePopup", "plugin", "progress", "radio", "rectangle", "ruler", "spinner", "splitter", "stepper",
         "subform", "tab", "text", "view", "webArea", "write"}   # docs/FormObjects/properties_Object.md
EVENTS = {"onLoad", "onUnload", "onClick", "onDataChange", "onResize", "onValidate", "onDoubleClick", "onTimer"}
objs = form["pages"][1]["objects"]
cls = open(os.path.join(ROOT, "Classes", "FlexDemoState.4dm"), encoding="utf-8").read()
props = set(re.findall(r"^property (\w+)", cls, re.M))
lblkeys = set(re.findall(r"\$l\.(\w+):=", cls))
methods = {f[:-4] for f in os.listdir(os.path.join(ROOT, "Methods"))}
for ev in form.get("events", []):
    if ev not in EVENTS: err("événement de formulaire inconnu " + ev)
if form["method"] != "method.4dm" or not os.path.exists(os.path.join(ROOT, "Forms", "FlexDemo", "method.4dm")): err("méthode formulaire")
for name, o in objs.items():
    if o["type"] not in TYPES: err("%s : type inconnu %s" % (name, o["type"]))
    for ev in o.get("events", []):
        if ev not in EVENTS: err("%s : événement inconnu %s" % (name, ev))
    if "method" in o and o["method"] not in methods: err("%s : méthode %s introuvable" % (name, o["method"]))
    for k in ("left", "top", "width", "height"):
        if not isinstance(o.get(k), (int, float)) or o[k] < 0: err("%s : %s invalide" % (name, k))
    ds = o.get("dataSource")
    if ds:
        mm = re.fullmatch(r"Form\.(\w+)(?:\.(\w+))?", ds)
        if not mm: err("%s : dataSource inattendu %s" % (name, ds))
        elif mm.group(1) == "lbl":
            if mm.group(2) not in lblkeys: err("%s : Form.lbl.%s n'est pas produit par labels()" % (name, mm.group(2)))
        elif mm.group(1) not in props: err("%s : Form.%s non déclaré dans FlexDemoState" % (name, mm.group(1)))
    if o["type"] == "ruler" and not ("min" in o and "max" in o and o["min"] < o["max"]): err(name + " : min/max")
    if o["type"] == "dropdown" and o.get("dataSourceTypeHint") != "object": err(name + " : dropdown sans dataSourceTypeHint object")
# noms d'objets cités dans le code
code = ""
for d in ("Methods",):
    for f in os.listdir(os.path.join(ROOT, d)):
        if f.startswith("FlexDemo"): code += open(os.path.join(ROOT, d, f), encoding="utf-8").read()
code += cls
XKEY = re.compile(r"fd_(?:lbl|tip|sec|chk|btn|hlp|pre|mar|cap|lang|menu|win)_\w+$")   # clés XLIFF (tools/flexdemo_strings.py), pas des objets
for n in sorted(x for x in set(re.findall(r"\"(fd_\w+)\"", code)) if not x.endswith("_") and not XKEY.match(x)):
    if n not in objs: err("objet cité dans le code mais absent du formulaire : " + n)
for n in ("fd_item_%d" % i for i in range(1, 13)):
    if n not in objs: err("absent : " + n)
for i in range(1, 12):
    for p in ("fd_gapM_", "fd_gapC_"):
        if p + str(i) not in objs: err("absent : " + p + str(i))
# les contrôles appelés par change() existent
for n in re.findall(r'\$name="(fd_\w+)"', cls):
    if n not in objs: err("change() : objet inconnu " + n)
# ordre des couches : le conteneur avant les items, le cadre de sélection en dernier des objets graphiques
order = list(objs)
if not (order.index("fd_container") < order.index("fd_nested") < order.index("fd_item_1") < order.index("fd_selFrame")): err("ordre des couches")
# chaque appel Form.xxx( du code existe comme fonction de la classe
funcs = set(re.findall(r"^Function (\w+)", cls, re.M))
for f in set(re.findall(r"Form\.(\w+)\(", code)):
    if f not in funcs: err("Form.%s() n'existe pas dans FlexDemoState" % f)
# limites de hauteur, pourcentages (width / height / padding) : contrôles liés aux bonnes propriétés de Form
for n, prop, typ in (("fd_minH", "sMinH", "ruler"), ("fd_maxH", "sMaxH", "ruler"), ("fd_widthPct", "sWidthPct", "checkbox"),
                     ("fd_heightPct", "sHeightPct", "checkbox"), ("fd_padPct", "padPct", "checkbox")):
    if n not in objs: err("absent : " + n)
    elif objs[n]["type"] != typ or objs[n]["dataSource"] != "Form." + prop: err("%s : type / liaison inattendus" % n)
for n in ("fd_limMin", "fd_limMax"):
    if n not in objs or objs[n]["type"] != "line" or order.index(n) > order.index("fd_selFrame"): err("%s : ligne attendue avant fd_selFrame" % n)
for n in ("fd_widthPct", "fd_heightPct", "fd_padPct"):
    if n not in re.findall(r'\$name="(fd_\w+)"', cls): err("change() ne traite pas " + n)
if objs["fd_minH"]["min"] != 0 or objs["fd_maxH"]["min"] != 0: err("minH / maxH : 0 = non défini")
# démarrage automatique et menu « Démo »
st = os.path.join(ROOT, "DatabaseMethods", "onStartup.4dm")
if not os.path.exists(st): err("DatabaseMethods/onStartup.4dm absent")
else:
    body = [l.strip() for l in open(st, encoding="utf-8").read().splitlines() if l.strip() and not l.strip().startswith("//")]
    if body != ["FlexDemo_menuBar", "FlexDemo_xliffPro(True)", "FlexDemo"]: err("onStartup : contenu inattendu %r" % body)
xp = os.path.join(ROOT, "Methods", "FlexDemo_xliffPro.4dm")
if not os.path.exists(xp): err("FlexDemo_xliffPro.4dm absent")
else:
    xt = open(xp, encoding="utf-8").read()
    code = "\n".join(l for l in xt.splitlines() if not l.strip().startswith("//"))
    for needle in ('COMPONENT LIST', '"4DPop XLIFF Pro"', 'EXECUTE METHOD("_4DPopXliff"', '.call(Null; "editor")',
                   "Structure file#Structure file(*)", "$autoOpenAtStartup", "ON ERR CALL"):
        if needle not in code: err("FlexDemo_xliffPro : il manque %r (point d'entrée documenté de XLIFF Pro / garde-fous)" % needle)
    if 'EDITOR OPEN' in code or 'DIALOG("EDITOR"' in code:
        err("FlexDemo_xliffPro : ne doit pas appeler EDITOR OPEN ni le formulaire EDITOR (méthodes non partagées)")
if not os.path.exists(os.path.join(ROOT, "Methods", "FlexDemo_xliffPro_onErr.4dm")): err("FlexDemo_xliffPro_onErr.4dm absent")
mb = "\n".join(l for l in open(os.path.join(ROOT, "Methods", "FlexDemo_menuBar.4dm"), encoding="utf-8").read().splitlines() if not l.strip().startswith("//"))
if mb.strip() != "SET MENU BAR(1)": err("FlexDemo_menuBar : contenu inattendu %r" % mb)
if "FlexDemo_menuBar" not in open(os.path.join(ROOT, "Forms", "FlexDemo", "method.4dm"), encoding="utf-8").read(): err("method.4dm n'appelle pas FlexDemo_menuBar sur On Load")
# menus.json : structure identique à celle des fichiers 4D (clés title, link, items, method, shortcutAccel, shortcutKey,
# isSeparator, action) ; barre 1 « Menu Bar #1 » ; menu « Démo » ; méthodes existantes
mraw = open(os.path.join(ROOT, "menus.json"), "rb").read()
if not mraw.startswith(b"\xef\xbb\xbf"): err("menus.json : BOM UTF-8 perdu")
mj = json.loads(mraw.decode("utf-8-sig"))
ATTESTED = {"title", "link", "items", "method", "shortcutAccel", "shortcutKey", "isSeparator", "action"}
links = [m["link"] for m in mj["menus"]]
if len(links) != len(set(links)): err("menus.json : liens en double")
bar = mj["bars"][0]
if bar["id"] != 1 or bar["name"] != "Menu Bar #1": err("menus.json : barre 1 modifiée")
if [i["link"] for i in bar["items"]] != [32001, 32002, 32004, 32003]: err("menus.json : barre %r" % bar["items"])
for i in bar["items"]:
    if i["link"] not in links: err("menus.json : lien %s sans menu" % i["link"])
titles = {m["link"]: m["title"] for m in mj["menus"]}
if titles.get(32004) != ":xliff:fd_menu_demo": err("menus.json : menu Démo absent (titre = référence XLIFF :xliff:fd_menu_demo)")
for m in mj["menus"]:
    for it in m["items"]:
        if set(it) - ATTESTED: err("menus.json : clé non attestée %s" % (set(it) - ATTESTED))
        if "method" in it and it["method"] not in methods: err("menus.json : méthode %s introuvable" % it["method"])
demo = [it for m in mj["menus"] if m["link"] == 32004 for it in m["items"]]
if [(it["title"], it["method"]) for it in demo] != [("FlexDemo", "FlexDemo"), (":xliff:fg_menu_guide", "FlexGuide"), (":xliff:fd_menu_testForm", "launch_flexboxFormTest"), (":xliff:fd_menu_xliffPro", "FlexDemo_xliffPro")]: err("menus.json : entrées du menu Démo %r" % demo)
std = {m["link"]: m for m in mj["menus"] if m["link"] in (32002, 32003)}
if [it["action"] for it in std[32003]["items"]] != ["design"] or len(std[32002]["items"]) != 9: err("menus.json : menus Édition / Mode modifiés")
if [it.get("action") for it in [m for m in mj["menus"] if m["link"] == 32001][0]["items"]][-1] != "quit": err("menus.json : Quitter n'est plus la dernière entrée de Fichier")
# redimensionnement de la fenêtre (docs/FormEditor/properties_WindowSize.md, properties_FormSize.md) : la fenêtre doit
# pouvoir être agrandie ET réduite : sizing variable, min <= taille d'ouverture <= max, min raisonnable, contenu dans la fenêtre
for k in ("windowSizingX", "windowSizingY"):
    if form.get(k) != "variable": err("%s doit valoir \"variable\" (fenêtre redimensionnable)" % k)
fw, fh = form.get("width"), form.get("height")
mnw, mnh, mxw, mxh = (form.get(k) for k in ("windowMinWidth", "windowMinHeight", "windowMaxWidth", "windowMaxHeight"))
if None in (fw, fh, mnw, mnh, mxw, mxh): err("width / height / windowMin* / windowMax* doivent tous être définis")
else:
    if not (0 < mnw <= 900 and 0 < mnh <= 660): err("taille minimale de fenêtre déraisonnable : %s × %s (attendu <= 900 × 660)" % (mnw, mnh))
    if not (mnw < fw <= 1280 and mnh < fh <= 800): err("taille d'ouverture %s × %s : doit être > minimum et tenir sur un écran 1280 × 800" % (fw, fh))
    if not (fw <= mxw and fh <= mxh): err("taille d'ouverture > windowMax*")
    for n, o in objs.items():
        if o["left"] + o["width"] > fw or o["top"] + o["height"] > fh:
            if o.get("visibility") != "hidden": err("%s dépasse la taille d'ouverture du formulaire" % n)
    # panneaux de contrôles à largeur fixe (à gauche du conteneur), zone de démo qui suit la fenêtre
    # colonnes de contrôles (à gauche du conteneur) : tout doit rester visible à la hauteur MINIMALE de la fenêtre
    for n, o in objs.items():
        if o["left"] < objs["fd_container"]["left"] - 20 and o.get("visibility") != "hidden" and o["top"] + o["height"] > mnh:
            err("%s dépasse la hauteur minimale de la fenêtre (%d > %d)" % (n, o["top"] + o["height"], mnh))
    # textes visibles : référence XLIFF « :xliff:clé » (sauf noms de propriétés CSS / AJUI_flex et nombres, qui ne se traduisent pas)
    if not str(form.get("windowTitle", "")).startswith(":xliff:"): err("windowTitle doit être une référence :xliff:")
    for n, o in objs.items():
        if o["type"] in ("button",) and not str(o.get("text", "")).startswith(":xliff:"): err("%s : titre de bouton non traduisible" % n)
        if o.get("tooltip") and not str(o["tooltip"]).startswith(":xliff:") and o["tooltip"] not in ("flex-grow",): err("%s : bulle d'aide non traduisible : %s" % (n, o["tooltip"]))
    cont = objs["fd_container"]
    if cont.get("sizingX") != "grow" or cont.get("sizingY") != "grow": err("fd_container doit être grow / grow")
    if mnw - cont["left"] - 10 < 200 or mnh - cont["top"] - 10 < 200: err("zone de démo trop petite à la taille minimale")
    for n, o in objs.items():
        # décorations d'axe (ligne / flèche transversale) sont dans la zone de démo, juste à gauche du conteneur
        if n in ("fd_axCrossLine", "fd_arrCross"):
            continue
        if o["left"] + o["width"] <= cont["left"] and (o.get("sizingX") not in (None, "fixed") or o.get("sizingY") not in (None, "fixed")):
            err("%s : panneau de contrôles à largeur fixe attendu (sizing fixed)" % n)
        if o["left"] + o["width"] > cont["left"] and n.startswith("lbl_") and n.endswith("Json") and (o.get("sizingX"), o.get("sizingY")) != ("grow", "move"):
            err("%s : doit être grow / move" % n)
    # Taille = Set Size (width/height), pas automatique : rightMargin/bottomMargin feraient calculer
    # les limites à partir de tous les objets (docs/FormEditor/formEditor.md, properties_FormSize.md).
    if "rightMargin" in form or "bottomMargin" in form:
        err("pas de rightMargin / bottomMargin (Set Size) : ces clés basent les limites du formulaire sur les objets et bloquent la réduction")
    if "formSizeAnchor" in form:
        err("pas de formSizeAnchor : la taille du formulaire est Set Size (width / height), pas un objet")
    # Un objet visible et stationnaire (sizingX/Y absent ou fixed, docs/FormObjects/properties_ResizingOptions.md)
    # dont le bord dépasse le minimum de fenêtre empêche de réduire jusqu'à ce minimum (légendes / flèche d'axe
    # à x=1240, ouverture 1250, min 900 : on pouvait agrandir, pas réduire en largeur).
    for n, o in objs.items():
        if o.get("visibility") == "hidden":
            continue
        right, bottom = o["left"] + o["width"], o["top"] + o["height"]
        if right > mnw and o.get("sizingX", "fixed") not in ("grow", "move"):
            err("%s : bord droit %d > windowMinWidth %d mais sizingX=%s (l'objet immobile bloque la réduction en largeur)" % (n, right, mnw, o.get("sizingX", "fixed")))
        if bottom > mnh and o.get("sizingY", "fixed") not in ("grow", "move"):
            err("%s : bord bas %d > windowMinHeight %d mais sizingY=%s (l'objet immobile bloque la réduction en hauteur)" % (n, bottom, mnh, o.get("sizingY", "fixed")))
    # zone de démo : même comportement horizontal que le conteneur (grow), flèches calées au bord (move)
    for n in ("lbl_axMain", "lbl_axCross", "lbl_axGap", "lbl_axPad", "hlp_legend", "fd_axMainLine"):
        if objs[n].get("sizingX") != "grow":
            err("%s : sizingX grow attendu (suit la largeur de la zone de démo)" % n)
    if objs["fd_arrMain"].get("sizingX") != "move":
        err("fd_arrMain : sizingX move attendu (reste au bord droit de la zone de démo)")
    if objs["fd_padRect"].get("sizingX") != "grow" or objs["fd_padRect"].get("sizingY") != "grow":
        err("fd_padRect : grow / grow attendu")
    if objs["fd_axCrossLine"].get("sizingY") != "grow":
        err("fd_axCrossLine : sizingY grow attendu")
    if objs["fd_arrCross"].get("sizingY") != "move":
        err("fd_arrCross : sizingY move attendu")
fd = open(os.path.join(ROOT, "Methods", "FlexDemo.4dm"), encoding="utf-8").read()
if "Fixed" in fd or "Open form window(\"FlexDemo\"; Plain form window" not in fd: err("FlexDemo : la fenêtre doit être de type Plain form window (redimensionnable)")
print("%d objets, %d propriétés déclarées, %d fonctions" % (len(objs), len(props), len(funcs)))
if errors:
    print("\n".join("ERREUR: " + e for e in errors)); sys.exit(1)
print("form.4DForm cohérent avec le code (hors 4D)")
