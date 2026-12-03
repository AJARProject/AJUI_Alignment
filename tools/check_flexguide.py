"""Vérifie le formulaire FlexGuide et ses traductions, sans 4D :
  FORMULAIRE (Forms/FlexGuide/form.4DForm, généré par tools/gen_flexguide_form.py)
   - JSON valide ; fenêtre redimensionnable (sizing variable, min <= ouverture <= max) ;
   - RÈGLE DE LARGEUR / HAUTEUR (leçon de FlexDemo, docs/fr/flexdemo.md « Taille de la fenêtre ») : pas de rightMargin /
     bottomMargin / formSizeAnchor (limites calculées sur les objets, docs/FormEditor/formEditor.md, properties_FormSize.md) ;
     tout objet visible dont le bord dépasse windowMinWidth / windowMinHeight a sizingX / sizingY grow ou move
     (docs/FormObjects/properties_ResizingOptions.md) ; le conteneur est grow / grow ; textes du bas grow / move ;
   - colonne de gauche en largeur et position fixes, qui tient dans la hauteur minimale ;
   - tout objet lié existe : Form.<propriété> est déclarée dans FlexGuideState, Form.lbl.<clé> est produite par labels(),
     les objets cités par FlexGuide_refresh existent, la méthode des contrôles existe.
  TRADUCTIONS (Resources/<langue>.lproj/FlexGuide.xlf, catalogue tools/flexguide_strings.py)
   - fichiers à jour par rapport au catalogue (python3 tools/gen_xlf.py), mêmes clés / id / ordre dans les 5 langues ;
   - clés utilisées (formulaire, menus.json, code, clés construites fg_x_<id> / fg_name_<id> / fg_grp_* / fg_status_*) toutes
     présentes, aucune clé inutilisée ; cibles non vides ; paramètres %1… identiques ; titre de fenêtre <= 31 caractères ;
     explication <= 700 caractères (place de l'objet lbl_explain).
Usage : python3 tools/check_flexguide.py"""
import json, os, re, sys, glob
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexguide_strings as S
import gen_xlf
ROOT = os.path.join(HERE, "..", "AJUI_Alignment")
SRC = os.path.join(ROOT, "Project", "Sources")
RES = os.path.join(ROOT, "Resources")
errors = []
def err(m): errors.append(m)

form = json.loads(open(os.path.join(SRC, "Forms", "FlexGuide", "form.4DForm"), encoding="utf-8-sig").read())
objs = form["pages"][1]["objects"]
cls = open(os.path.join(SRC, "Classes", "FlexGuideState.4dm"), encoding="utf-8").read()

# ---- 1. fenêtre -------------------------------------------------------------------------------------
for k in ("windowSizingX", "windowSizingY"):
    if form.get(k) != "variable": err("%s doit valoir \"variable\"" % k)
fw, fh = form.get("width"), form.get("height")
mnw, mnh, mxw, mxh = (form.get(k) for k in ("windowMinWidth", "windowMinHeight", "windowMaxWidth", "windowMaxHeight"))
if None in (fw, fh, mnw, mnh, mxw, mxh): err("width / height / windowMin* / windowMax* doivent tous être définis"); sys.exit("\n".join(errors))
if not (0 < mnw <= 900 and 0 < mnh <= 660): err("taille minimale déraisonnable : %s × %s (attendu <= 900 × 660)" % (mnw, mnh))
if not (mnw < fw <= 1280 and mnh < fh <= 800): err("taille d'ouverture %s × %s : doit être > minimum et tenir sur un écran 1280 × 800" % (fw, fh))
if not (fw <= mxw and fh <= mxh): err("taille d'ouverture > windowMax*")
for k in ("rightMargin", "bottomMargin", "formSizeAnchor"):
    if k in form: err("%s présent : les limites du formulaire seraient calculées sur les objets, la fenêtre ne pourrait plus être réduite" % k)
if not str(form.get("windowTitle", "")).startswith(":xliff:"): err("windowTitle doit être une référence :xliff:")
if form.get("method") != "method.4dm" or not os.path.isfile(os.path.join(SRC, "Forms", "FlexGuide", "method.4dm")): err("méthode du formulaire absente")
if sorted(form.get("events", [])) != ["onLoad", "onResize"]: err("événements du formulaire : onLoad et onResize attendus")

# ---- 2. règle de redimensionnement ------------------------------------------------------------------------
cont = objs["fg_container"]
if (cont.get("sizingX"), cont.get("sizingY")) != ("grow", "grow"): err("fg_container doit être grow / grow")
if mnw - cont["left"] - 10 < 200 or mnh - cont["top"] - 136 < 200: err("zone de démo trop petite à la taille minimale")
for n, o in objs.items():
    r, b = o["left"] + o["width"], o["top"] + o["height"]
    if r > fw or b > fh: err("%s dépasse la taille d'ouverture" % n)
    if o.get("visibility") == "hidden": continue
    if r > mnw and o.get("sizingX", "fixed") not in ("grow", "move"):
        err("%s : bord droit %d > windowMinWidth %d mais sizingX=%s (l'objet immobile bloque la réduction en largeur)" % (n, r, mnw, o.get("sizingX", "fixed")))
    if b > mnh and o.get("sizingY", "fixed") not in ("grow", "move"):
        err("%s : bord bas %d > windowMinHeight %d mais sizingY=%s (l'objet immobile bloque la réduction en hauteur)" % (n, b, mnh, o.get("sizingY", "fixed")))
    if r <= cont["left"] - 10 and (o.get("sizingX") not in (None, "fixed") or o.get("sizingY") not in (None, "fixed")):
        err("%s : colonne de gauche à position fixe attendue" % n)
    if r <= cont["left"] - 10 and b > mnh: err("%s : la colonne de gauche dépasse la hauteur minimale (%d > %d)" % (n, b, mnh))
for n in ("lbl_styleJson", "lbl_itemJson"):
    if (objs[n].get("sizingX"), objs[n].get("sizingY")) != ("grow", "move"): err("%s doit être grow / move" % n)
if objs["lbl_title"].get("sizingX") != "grow": err("lbl_title doit être sizingX grow")

# ---- 3. liaisons ------------------------------------------------------------------------------------------
props = set(re.findall(r"^property (\w+) :", cls, re.M))
lblkeys = set(re.findall(r"\$l\.(\w+):=", cls))
for n, o in objs.items():
    ds = o.get("dataSource")
    if not ds: continue
    mm = re.fullmatch(r"Form\.lbl\.(\w+)", ds)
    if mm:
        if mm.group(1) not in lblkeys: err("%s : %s n'est pas produit par FlexGuideState.labels()" % (n, ds))
    else:
        mm = re.fullmatch(r"Form\.(\w+)", ds)
        if not mm or mm.group(1) not in props: err("%s : %s n'est pas une propriété déclarée de FlexGuideState" % (n, ds))
for n, o in objs.items():
    if o.get("method") and not os.path.isfile(os.path.join(SRC, "Methods", o["method"] + ".4dm")): err("%s : méthode %s absente" % (n, o["method"]))
refresh = open(os.path.join(SRC, "Methods", "FlexGuide_refresh.4dm"), encoding="utf-8").read()
onctl = open(os.path.join(SRC, "Methods", "FlexGuide_onControl.4dm"), encoding="utf-8").read()
fmeth = open(os.path.join(SRC, "Forms", "FlexGuide", "method.4dm"), encoding="utf-8").read()
for n in set(re.findall(r'"(fg_\w+)"', refresh + onctl + fmeth + cls)):
    if n.endswith("_") or n in S.table(): continue      # préfixes de clés construites (fg_x_ + id…) et clés XLIFF
    if n not in objs: err("objet cité dans le code mais absent du formulaire : %s" % n)
for i in range(1, 9):
    if "fg_item_%d" % i not in objs: err("fg_item_%d absent" % i)
maxItems = int(re.search(r"This\.maxItems:=(\d+)", cls).group(1))
if maxItems != 8: err("maxItems (%d) ≠ 8 objets fg_item_n du formulaire" % maxItems)
for n, handler in (("fg_topic", "On Data Change"), ("fg_value", "On Data Change"), ("fg_lang", "On Data Change"), ("fg_prev", "On Clicked"), ("fg_next", "On Clicked")):
    ev = objs[n].get("events", [])
    if ("onDataChange" if "Data" in handler else "onClick") not in ev: err("%s : événement %s attendu" % (n, handler))
    if objs[n].get("method") != "FlexGuide_onControl": err("%s : méthode FlexGuide_onControl attendue" % n)
# popup Langue à côté des menus Thème / Valeur (même colonne, juste sous Valeur), pas en bas du panneau
if "fg_lang" not in objs or "cap_lang" not in objs: err("menu déroulant Langue (fg_lang) et son libellé (cap_lang) attendus")
else:
    if objs["fg_lang"].get("dataSource") != "Form.mLang": err("fg_lang doit être lié à Form.mLang")
    if not (objs["fg_value"]["top"] < objs["fg_lang"]["top"] <= objs["fg_value"]["top"] + 30):
        err("fg_lang doit être juste sous le menu Valeur (à côté des contrôles Thème / Valeur), trouvé top=%s après Valeur top=%s" % (objs["fg_lang"]["top"], objs["fg_value"]["top"]))
    if objs["fg_lang"]["left"] != objs["fg_value"]["left"] or objs["fg_lang"]["width"] != objs["fg_value"]["width"]:
        err("fg_lang doit être aligné sur fg_value (même left / width)")
    if objs["fg_lang"]["left"] + objs["fg_lang"]["width"] > mnw:
        err("fg_lang dépasse windowMinWidth %d (bloque la réduction)" % mnw)
# aucun chevauchement entre objets visibles de la colonne gauche (à gauche du conteneur)
left_col = [(n, o) for n, o in objs.items() if o.get("visibility") != "hidden" and o["left"] + o["width"] <= cont["left"] - 10]
for i, (n1, a) in enumerate(left_col):
    l1, t1, r1, b1 = a["left"], a["top"], a["left"] + a["width"], a["top"] + a["height"]
    for n2, b in left_col[i + 1:]:
        l2, t2, r2, b2 = b["left"], b["top"], b["left"] + b["width"], b["top"] + b["height"]
        if l1 < r2 and l2 < r1 and t1 < b2 and t2 < b1:
            err("%s chevauche %s ([%d,%d %d,%d] / [%d,%d %d,%d])" % (n1, n2, l1, t1, r1, b1, l2, t2, r2, b2))
for f in ("FlexGuide", "FlexGuide_prefsFile", "FlexGuide_prefsRead", "FlexGuide_prefsWrite", "FlexGuide_language", "FlexGuide_onControl", "FlexGuide_refresh"):
    if not os.path.isfile(os.path.join(SRC, "Methods", f + ".4dm")): err("méthode absente : " + f)
launcher = open(os.path.join(SRC, "Methods", "FlexGuide.4dm"), encoding="utf-8").read()
if '"shared":true' not in launcher.splitlines()[0]: err("FlexGuide doit être une méthode partagée (attributs : shared)")
if 'Open form window("FlexGuide"; Plain form window' not in launcher or 'DIALOG("FlexGuide"; $state)' not in launcher or 'cs.FlexGuideState.new()' not in launcher: err("FlexGuide : ouverture de la fenêtre / DIALOG attendus")
menus = json.loads(open(os.path.join(SRC, "menus.json"), encoding="utf-8-sig").read())
mi = [i for m in menus["menus"] for i in m["items"] if i.get("method") == "FlexGuide"]
if len(mi) != 1 or mi[0]["title"] != ":xliff:fg_menu_guide": err("menus.json : une entrée « Guide Flexbox » (:xliff:fg_menu_guide → méthode FlexGuide) attendue")

# ---- 4. traductions ---------------------------------------------------------------------------------------------
tab = S.table()
tables = {}
for lg in S.LANGS:
    p = os.path.join(RES, lg + ".lproj", "FlexGuide.xlf")
    if not os.path.isfile(p): err("fichier absent : " + p); continue
    try: root = ET.parse(p).getroot()
    except ET.ParseError as e: err("%s : XML mal formé : %s" % (p, e)); continue
    t = {}
    for tu in root.iter("trans-unit"):
        k = tu.get("resname")
        if k in t: err("%s : clé en double %s" % (lg, k))
        t[k] = (tu.get("id"), tu.findtext("source"), tu.findtext("target"))
    tables[lg] = t
    if open(p, encoding="utf-8").read() != gen_xlf.render(lg, S): err("%s : FlexGuide.xlf n'est pas à jour (python3 tools/gen_xlf.py)" % lg)
ref = tables.get(S.REFERENCE)
expected = [k for g, units in gen_xlf.groups(S) for _, k in units]
for lg, t in tables.items():
    if list(t) != expected: err("%s : clés ou ordre différents du catalogue" % lg)
    if ref and [v[0] for v in t.values()] != [v[0] for v in ref.values()]: err("%s : id différents de ceux du français" % lg)
# clés de FlexDemo.xlf : aucune collision (4D charge tous les .xlf du dossier)
demo = {tu.get("resname") for tu in ET.parse(os.path.join(RES, "fr.lproj", "FlexDemo.xlf")).getroot().iter("trans-unit")}
for k in tab:
    if k in demo: err("clé déjà définie dans FlexDemo.xlf : %s" % k)
    if not re.fullmatch(r"fg_[A-Za-z0-9_]{1,40}", k): err("clé au format inattendu : %s" % k)

used = {}
def use(k, w): used.setdefault(k, set()).add(w)
for k in re.findall(r":xliff:(\w+)", json.dumps(form, ensure_ascii=False)): use(k, "form.4DForm")
for k in re.findall(r":xliff:(fg_\w+)", open(os.path.join(SRC, "menus.json"), encoding="utf-8-sig").read()): use(k, "menus.json")
code = "\n".join(l for l in cls.splitlines() if not l.strip().startswith("//"))
for k in re.findall(r'_t\("(fg_\w+)"', code):
    if not k.endswith("_"): use(k, "FlexGuideState")      # fg_x_ + id… : construites, vérifiées ci-dessous
topics = re.findall(r'This\._topic\("(\w+)"; "([^"]*)"; "(\w+)"; "(\w+)"\)', code)
if len(topics) != 20: err("20 thèmes attendus dans FlexGuideState._build (trouvés : %d)" % len(topics))
for tid, name, group, target in topics:
    use("fg_x_" + tid, "thème " + tid)
    if group == "case": use("fg_name_" + tid, "thème " + tid)
    use("fg_grp_" + group, "thème " + tid)
for st in ("ok", "partial"): use("fg_status_" + st, "FlexGuideState")
for k, w in sorted(used.items()):
    if k not in tab: err("clé utilisée mais absente du catalogue : %s (%s)" % (k, ", ".join(sorted(w))))
for k in tab:
    if k not in used: err("clé du catalogue utilisée nulle part : %s" % k)
if len({t[0] for t in topics}) != len(topics): err("identifiants de thème en double")
def params(s): return sorted(set(re.findall(r"%(\d+)", s)))
for lg, t in tables.items():
    for k, (i, src, tgt) in t.items():
        if tgt is None or tgt.strip() == "": err("%s : cible vide : %s" % (lg, k)); continue
        if "\n" in tgt or "\r" in tgt or tgt != tgt.strip() or "  " in tgt: err("%s : espaces ou retour à la ligne en trop dans %s" % (lg, k))
        if ref and params(tgt) != params(ref[k][2]): err("%s : paramètres %s ≠ français %s dans %s" % (lg, params(tgt), params(ref[k][2]), k))
        if k.startswith("fg_x_") and len(tgt) > 700: err("%s : explication trop longue (%d > 700) : %s" % (lg, len(tgt), k))
        if lg != S.REFERENCE and tgt == ref[k][2] and k not in S.SAME_OK and len(tgt) > 12: err("%s : %s identique au français" % (lg, k))
    if len(t["fg_win_title"][2]) > 31: err("%s : titre de fenêtre de %d caractères (> 31, limite 4D)" % (lg, len(t["fg_win_title"][2])))

if errors:
    print("%d ERREUR(S) :" % len(errors)); [print("  -", e) for e in errors]; sys.exit(1)
print("%d objets ; %d clés × %d langues ; %d thèmes. FlexGuide : formulaire et traductions cohérents avec le code (hors 4D)." % (len(objs), len(tab), len(S.LANGS), len(topics)))
