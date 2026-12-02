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
# démarrage automatique et menu « Démo »
st = os.path.join(ROOT, "DatabaseMethods", "onStartup.4dm")
if not os.path.exists(st): err("DatabaseMethods/onStartup.4dm absent")
else:
    body = [l.strip() for l in open(st, encoding="utf-8").read().splitlines() if l.strip() and not l.strip().startswith("//")]
    if body != ["FlexDemo_menuBar", "FlexDemo"]: err("onStartup : contenu inattendu %r" % body)
mb = "\n".join(l for l in open(os.path.join(ROOT, "Methods", "FlexDemo_menuBar.4dm"), encoding="utf-8").read().splitlines() if not l.strip().startswith("//"))
for m in re.findall(r'SET MENU ITEM METHOD\(\$demo; -1; "(\w+)"\)', mb):
    if m not in methods: err("menu : méthode %s introuvable" % m)
if 'APPEND MENU ITEM($bar; "Démo"; $demo)' not in mb or mb.count("SET MENU ITEM METHOD") != 2: err("menu Démo")
json.load(open(os.path.join(ROOT, "menus.json"), encoding="utf-8-sig"))   # menus.json (inchangé) reste du JSON valide
print("%d objets, %d propriétés déclarées, %d fonctions" % (len(objs), len(props), len(funcs)))
if errors:
    print("\n".join("ERREUR: " + e for e in errors)); sys.exit(1)
print("form.4DForm cohérent avec le code (hors 4D)")
