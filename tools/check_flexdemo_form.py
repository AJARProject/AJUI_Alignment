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
for n in sorted(x for x in set(re.findall(r"\"(fd_\w+)\"", code)) if not x.endswith("_")):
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
    if body != ["FlexDemo_menuBar", "FlexDemo"]: err("onStartup : contenu inattendu %r" % body)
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
if titles.get(32004) != "Démo": err("menus.json : menu Démo absent")
for m in mj["menus"]:
    for it in m["items"]:
        if set(it) - ATTESTED: err("menus.json : clé non attestée %s" % (set(it) - ATTESTED))
        if "method" in it and it["method"] not in methods: err("menus.json : méthode %s introuvable" % it["method"])
demo = [it for m in mj["menus"] if m["link"] == 32004 for it in m["items"]]
if [(it["title"], it["method"]) for it in demo] != [("FlexDemo", "FlexDemo"), ("Formulaire de test", "launch_flexboxFormTest")]: err("menus.json : entrées du menu Démo %r" % demo)
std = {m["link"]: m for m in mj["menus"] if m["link"] in (32002, 32003)}
if [it["action"] for it in std[32003]["items"]] != ["design"] or len(std[32002]["items"]) != 9: err("menus.json : menus Édition / Mode modifiés")
if [it.get("action") for it in [m for m in mj["menus"] if m["link"] == 32001][0]["items"]][-1] != "quit": err("menus.json : Quitter n'est plus la dernière entrée de Fichier")
print("%d objets, %d propriétés déclarées, %d fonctions" % (len(objs), len(props), len(funcs)))
if errors:
    print("\n".join("ERREUR: " + e for e in errors)); sys.exit(1)
print("form.4DForm cohérent avec le code (hors 4D)")
