"""Tests de FlexGuide hors 4D : exécute les VRAIS fichiers .4dm (FlexGuideState, FlexLayout, FlexEngine) avec mini4d
(AJUI_flex) et un faux formulaire. Prérequis : un clone de AJUI_flex (variable AJUI_FLEX_DIR, par défaut ../AJUI_flex).
mini4d est un garde-fou, pas 4D : ces tests ne disent rien du formulaire (form.4DForm), des commandes OBJECT SET ... ni du
rendu réel dans 4D. Ils vérifient que chaque valeur proposée donne bien l'effet que le texte du guide annonce (géométrie
calculée par le vrai FlexEngine), que seules des propriétés documentées d'AJUI_flex sont utilisées, et les cinq langues."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
FLEX = os.environ.get("AJUI_FLEX_DIR") or os.path.abspath(os.path.join(HERE, "..", "..", "AJUI_flex"))
sys.path.insert(0, FLEX + "/tests")
import mini4d as m

SRC = HERE + "/../AJUI_Alignment/Project/Sources/"
FSRC = FLEX + "/Project/Sources/Classes/"
m.MULTIWORD.append("json stringify")
m.EXTFN["json stringify"] = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
# OB Keys (docs/commands-legacy/ob-keys.md) : commande 4D, absente de mini4d
m.MULTIWORD.append("ob keys")
m.EXTFN["ob keys"] = lambda o: list(o.keys())
import xml.etree.ElementTree as ET
RES = HERE + "/../AJUI_Alignment/Resources/"
LANG = {"code": "fr"}
LOADED = {}
def xlf_table(lang):                      # 4D charge tous les .xlf du dossier .lproj (ordre alphabétique) : FlexDemo.xlf + FlexGuide.xlf
    if lang not in LOADED:
        d = RES + lang + ".lproj/"; t = {}
        for f in sorted(x for x in os.listdir(d) if x.endswith(".xlf")):
            for tu in ET.parse(d + f).getroot().iter("trans-unit"):
                t[tu.get("resname")] = tu.findtext("target") or ""
        LOADED[lang] = t
    return LOADED[lang]
m.MULTIWORD += ["localized string", "replace string"]
m.EXTFN["lowercase"] = lambda t: t.lower()   # Lowercase (docs/commands-legacy/lowercase.md), absent de mini4d
m.EXTFN["localized string"] = lambda key: xlf_table(LANG["code"]).get(key, "")
m.EXTFN["replace string"] = lambda src, old, new: src.replace(old, new)
def load(path): return m.Interp(m.Klass(path))
eng = load(FSRC + "FlexEngine.4dm"); lay = load(FSRC + "FlexLayout.4dm"); st = load(SRC + "Classes/FlexGuideState.4dm")
m.CS["FlexEngine"] = m.ClassRef(eng); m.CS["FlexLayout"] = m.ClassRef(lay)
m.CS["flex"] = {"FlexEngine": m.ClassRef(eng), "FlexLayout": m.ClassRef(lay)}
m.CS["FlexGuideState"] = m.ClassRef(st)

CONT = [340.0, 84.0, 1090.0, 504.0]       # left, top, right, bottom du conteneur à l'ouverture (750 × 420)
form = {}; vis = {}
def reset_form():
    form.clear(); vis.clear()
    form["fg_container"] = list(CONT); vis["fg_container"] = True
    for i in range(1, 9):
        form["fg_item_%d" % i] = [350.0, 94.0, 410.0, 124.0]; vis["fg_item_%d" % i] = True
    form["fg_nested"] = [360.0, 104.0, 480.0, 224.0]; vis["fg_nested"] = True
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
def close(a, b, tol=1.01): return abs(a - b) <= tol       # FlexLayout arrondit les bords au pixel

def new_state(): return st.new()
def call(S, name, *args): return st.call(S, name.lower(), [float(a) if isinstance(a, (int, float)) and not isinstance(a, bool) else a for a in args])
def tid(S): return call(S, "current")["id"]
def select(S, topic, label=None):
    keys = S["mTopic"]["keys"]; S["mTopic"]["index"] = float(keys.index(topic)); call(S, "change", "fg_topic")
    if label is not None:
        labels = S["mValue"]["values"]; S["mValue"]["index"] = float(labels.index(label))
    return S
def do_layout(S, W=750.0, H=420.0):
    """Comme FlexGuide_refresh : visibilité, FlexLayout.new / apply. Rend {id: rect}."""
    CONT[2] = CONT[0] + W; CONT[3] = CONT[1] + H
    reset_form()
    for i in range(1, 9): vis["fg_item_%d" % i] = call(S, "isVisible", float(i))
    vis["fg_nested"] = call(S, "nestedVisible")
    fl = lay.new("fg_container", call(S, "layoutItems"), call(S, "containerStyle"))
    rects = lay.call(fl, "apply", [])
    return {r["id"]: r for r in rects}
def run(topic, label, W=750.0, H=420.0):
    S = select(new_state(), topic, label)
    return S, do_layout(S, W, H)
def _r(R, i): return R["fg_item_%d" % i]
def L(R, i): return _r(R, i)["left"]
def Rt(R, i): return _r(R, i)["left"] + _r(R, i)["width"]
def T(R, i): return _r(R, i)["top"]
def Bm(R, i): return _r(R, i)["top"] + _r(R, i)["height"]
def Wd(R, i): return _r(R, i)["width"]
def Ht(R, i): return _r(R, i)["height"]
CX0, CY0 = 340.0, 84.0

# ============ 1. catalogue des thèmes ============
S = new_state()
topics = S["topics"]; ids = [t["id"] for t in topics]
check(ids == ["direction", "wrap", "justifyContent", "alignItems", "alignContent", "gap", "rowColGap", "padding", "order", "grow",
              "shrink", "basis", "alignSelf", "margin", "minmax", "center", "toolbar", "columns", "cards", "nested"], ids)
check([t["group"] for t in topics] == ["container"] * 8 + ["item"] * 7 + ["case"] * 5, "groupes")
for t in topics:
    labels = [o["label"] for o in t["options"]]
    check(len(labels) >= 3 and len(set(labels)) == len(labels), "%s : valeurs distinctes (%r)" % (t["id"], labels))
    check(0 <= t["start"] < len(labels) and 1 <= len(t["items"]) <= S["maxItems"], "%s : start / nombre d'items" % t["id"])
    check(t["target"] in ("container", "item", "nested") and (t["target"] != "item" or 1 <= t["idx"] <= len(t["items"])), "%s : cible" % t["id"])
    check(t["status"] in ("ok", "partial"), t["id"])
check(S["mTopic"]["values"][0] == "direction" and S["mTopic"]["values"][15] == "Cas : centrage", S["mTopic"]["values"])
print("1. catalogue des thèmes : %d thèmes, %d valeurs proposées" % (len(topics), sum(len(t["options"]) for t in topics)))

# ============ 2. seules des propriétés implémentées par AJUI_flex (docs/en/properties.md) ============
doc = open(FLEX + "/docs/en/properties.md", encoding="utf-8").read()
def table(section):
    body = doc.split("## " + section)[1].split("\n## ")[0]; rows = {}
    for line in body.splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 3 and c[0].startswith("`"):
            for name in re.findall(r"`([A-Za-z]+)`", c[0]): rows[name] = re.findall(r"`([^`]+)`", c[2])
    return rows
CPROPS = table("Container"); IPROPS = table("Item")
check({"direction", "wrap", "justifyContent", "alignItems", "alignContent", "gap", "rowGap", "columnGap", "padding"} <= set(CPROPS), sorted(CPROPS))
check({"width", "height", "grow", "shrink", "basis", "minWidth", "maxWidth", "minHeight", "maxHeight", "margin", "order", "alignSelf"} <= set(IPROPS), sorted(IPROPS))
ENUM = {k: v for k, v in list(CPROPS.items()) + list(IPROPS.items()) if k in ("direction", "wrap", "justifyContent", "alignItems", "alignContent", "alignSelf")}
used = set()
def check_props(props, allowed, where):
    for k, v in props.items():
        used.add(k)
        check(k in allowed, "%s : propriété non documentée par AJUI_flex : %s" % (where, k))
        if k in ENUM and isinstance(v, str):
            check(v in ENUM[k] and v != "baseline", "%s : valeur %s=%r absente de la doc ou baseline (partiel)" % (where, k, v))
for t in topics:
    check_props(t["style"], CPROPS, t["id"] + " style")
    for it in t["items"]: check_props({k: v for k, v in it.items()}, set(IPROPS), t["id"] + " item")
    for o in t["options"]:
        check_props(o["props"], set(CPROPS) if t["target"] in ("container", "nested") else set(IPROPS), "%s / %s" % (t["id"], o["label"]))
    if t["nested"]: check_props(t["nested"]["style"], CPROPS, t["id"] + " nested")
check({"direction", "wrap", "justifyContent", "alignItems", "alignContent", "gap", "rowGap", "columnGap", "padding", "grow", "shrink", "basis",
       "minWidth", "maxWidth", "minHeight", "maxHeight", "margin", "order", "alignSelf"} <= used, "toutes les propriétés implémentées sont démontrées : manque %r" % sorted({"direction", "wrap", "justifyContent", "alignItems", "alignContent", "gap", "rowGap", "columnGap", "padding", "grow", "shrink", "basis", "minWidth", "maxWidth", "minHeight", "maxHeight", "margin", "order", "alignSelf"} - used))
print("2. propriétés utilisées (%d), toutes documentées dans AJUI_flex docs/en/properties.md : %s" % (len(used), ", ".join(sorted(used))))

# ============ 3. chaque valeur de chaque thème : mise en page valide, à l'ouverture et à la taille minimale ============
bad = 0
for t in topics:
    for o in t["options"]:
        for (W, H) in ((750.0, 420.0), (550.0, 380.0), (1200.0, 500.0)):
            S = select(new_state(), t["id"], o["label"]); R = do_layout(S, W, H)
            n = len(t["items"])
            for i in range(1, n + 1):
                r = R.get("fg_item_%d" % i)
                if r is None: bad += 1; print("item absent", t["id"], o["label"], i); continue
                if r["width"] < -1e-6 or r["height"] < -1e-6: bad += 1; print("taille négative", t["id"], o["label"], i)
                if r["left"] < CX0 - 1.01 or r["top"] < CY0 - 1.01 or r["left"] + r["width"] > CX0 + W + 1.01 or r["top"] + r["height"] > CY0 + H + 1.01:
                    bad += 1; print("hors conteneur", t["id"], o["label"], W, H, i, [round(r[k]) for k in ("left", "top", "width", "height")])
check(bad == 0, "mises en page invalides : %d" % bad)
print("3. %d valeurs × 3 tailles de conteneur : items dans le conteneur, tailles >= 0 : violations = %d" % (sum(len(t["options"]) for t in topics), bad))

# ============ 4. effet annoncé, thème par thème ============
# -- direction
def lefts(R, n): return [L(R, i) for i in range(1, n + 1)]
def tops(R, n): return [T(R, i) for i in range(1, n + 1)]
S, R = run("direction", "row"); a = lefts(R, 5); check(a == sorted(a) and len(set(tops(R, 5))) == 1, "direction row")
S, R = run("direction", "row-reverse"); a = lefts(R, 5); check(a == sorted(a, reverse=True) and close(Rt(R, 1), CX0 + 750 - 8), "direction row-reverse : item 1 à droite")
S, R = run("direction", "column"); a = tops(R, 5); check(a == sorted(a) and len(set(lefts(R, 5))) == 1, "direction column")
S, R = run("direction", "column-reverse"); a = tops(R, 5); check(a == sorted(a, reverse=True) and close(Bm(R, 1), CY0 + 420 - 8), "direction column-reverse : item 1 en bas")
# -- wrap
S, R = run("wrap", "nowrap"); check(len(set(tops(R, 8))) == 1 and all(Wd(R, i) < 130 for i in range(1, 9)), "nowrap : une ligne, items rétrécis (shrink 1)")
S, R = run("wrap", "wrap"); check(len(set(tops(R, 8))) > 1 and all(close(Wd(R, i), 130) for i in range(1, 9)) and T(R, 1) < T(R, 8), "wrap : plusieurs lignes, largeur conservée")
S, R = run("wrap", "wrap-reverse"); check(T(R, 1) > T(R, 8) and close(Bm(R, 1), CY0 + 420 - 8), "wrap-reverse : première ligne en bas")
S, R2 = run("wrap", "wrap", 550.0, 380.0); check(len(set(tops(R2, 8))) >= len(set(tops(R, 8))), "wrap : fenêtre réduite = autant de lignes ou plus")
# -- justifyContent (4 items 90/70/110/80, gap 8, padding 8 ; largeur intérieure 734)
IN = 750 - 16.0
S, R = run("justifyContent", "flex-start"); check(close(L(R, 1), CX0 + 8) and close(L(R, 2), Rt(R, 1) + 8), "justify flex-start")
S, R = run("justifyContent", "flex-end"); check(close(Rt(R, 4), CX0 + 750 - 8), "justify flex-end")
S, R = run("justifyContent", "center"); check(close(L(R, 1) - (CX0 + 8), (CX0 + 750 - 8) - Rt(R, 4)), "justify center : marges égales")
S, R = run("justifyContent", "space-between"); g = [L(R, i + 1) - Rt(R, i) for i in (1, 2, 3)]
check(close(L(R, 1), CX0 + 8) and close(Rt(R, 4), CX0 + 742) and max(g) - min(g) <= 1.01 and g[0] > 8, "justify space-between : bords collés, écarts égaux %r" % g)
S, R = run("justifyContent", "space-around"); g = [L(R, i + 1) - Rt(R, i) for i in (1, 2, 3)]; e = L(R, 1) - (CX0 + 8)
check(max(g) - min(g) <= 1.01 and close(e * 2, g[0] - 8, 1.5), "justify space-around : demi-espace au bord (%r / %r)" % (e, g))
S, R = run("justifyContent", "space-evenly"); g = [L(R, i + 1) - Rt(R, i) for i in (1, 2, 3)]; e = L(R, 1) - (CX0 + 8)
check(max(g) - min(g) <= 1.01 and close(e, g[0] - 8, 1.5) and close(e, (CX0 + 742) - Rt(R, 4), 1.5), "justify space-evenly : espaces égaux, bords compris")
# -- alignItems (hauteurs 40/80/60/110, intérieur 404 de haut)
S, R = run("alignItems", "stretch"); check(all(close(Ht(R, i), 404) and close(T(R, i), CY0 + 8) for i in range(1, 5)), "alignItems stretch : hauteur = ligne")
S, R = run("alignItems", "flex-start"); check(len(set(tops(R, 4))) == 1 and close(T(R, 1), CY0 + 8) and close(Ht(R, 2), 80), "alignItems flex-start")
S, R = run("alignItems", "flex-end"); check(len(set(round(Bm(R, i)) for i in range(1, 5))) == 1 and close(Bm(R, 1), CY0 + 420 - 8), "alignItems flex-end")
S, R = run("alignItems", "center"); cy = [(T(R, i) + Bm(R, i)) / 2 for i in range(1, 5)]; check(max(cy) - min(cy) <= 1.01, "alignItems center : centres alignés")
# -- alignContent (8 items 150×50 wrap, alignItems flex-start)
def line_tops(R, n): return sorted(set(round(T(R, i)) for i in range(1, n + 1)))
S, R = run("alignContent", "flex-start"); lt = line_tops(R, 8); check(len(lt) >= 2 and close(lt[0], CY0 + 8) and close(lt[1] - lt[0], 58), "alignContent flex-start : lignes jointes (gap 8) en haut %r" % lt)
S, R = run("alignContent", "flex-end"); check(close(max(Bm(R, i) for i in range(1, 9)), CY0 + 420 - 8), "alignContent flex-end : dernière ligne en bas")
S, R = run("alignContent", "center"); top = min(T(R, i) for i in range(1, 9)); bot = max(Bm(R, i) for i in range(1, 9)); check(close(top - (CY0 + 8), (CY0 + 412) - bot, 1.5), "alignContent center : marges égales")
S, R = run("alignContent", "space-between"); lt = line_tops(R, 8); check(close(lt[0], CY0 + 8) and close(max(Bm(R, i) for i in range(1, 9)), CY0 + 412) and lt[1] - lt[0] > 58, "alignContent space-between")
S, R = run("alignContent", "space-around"); lt = line_tops(R, 8); check(lt[0] > CY0 + 8 and lt[1] - lt[0] > 58, "alignContent space-around")
S, R = run("alignContent", "space-evenly"); lt = line_tops(R, 8); check(lt[0] > CY0 + 8 and lt[1] - lt[0] > 58, "alignContent space-evenly")
S, R = run("alignContent", "stretch"); lt = line_tops(R, 8); check(close(lt[0], CY0 + 8) and lt[1] - lt[0] > 58, "alignContent stretch : lignes plus hautes")
# -- gap
for gv in (0, 8, 20, 40):
    S, R = run("gap", str(gv)); check(close(L(R, 2) - Rt(R, 1), gv), "gap %d : écart entre items" % gv)
    rows = line_tops(R, 8); check(len(rows) < 2 or close(rows[1] - rows[0], 50 + gv), "gap %d : écart entre lignes %r" % (gv, rows))
# -- rowGap / columnGap
S, R = run("rowColGap", "gap 20"); rows = line_tops(R, 8); check(close(L(R, 2) - Rt(R, 1), 20) and close(rows[1] - rows[0], 70), "gap 20")
S, R = run("rowColGap", "rowGap 30"); rows = line_tops(R, 8); check(close(L(R, 2) - Rt(R, 1), 0) and close(rows[1] - rows[0], 80), "rowGap 30 seul")
S, R = run("rowColGap", "columnGap 30"); rows = line_tops(R, 8); check(close(L(R, 2) - Rt(R, 1), 30) and close(rows[1] - rows[0], 50), "columnGap 30 seul")
S, R = run("rowColGap", "rowGap 10 + columnGap 40"); rows = line_tops(R, 8); check(close(L(R, 2) - Rt(R, 1), 40) and close(rows[1] - rows[0], 60), "rowGap 10 + columnGap 40")
# -- padding
for lab, (pl, pt) in {"0": (0, 0), "10": (10, 10), "30": (30, 30), "5%": (37.5, 37.5), "top 10, left 60": (60, 10)}.items():
    S, R = run("padding", lab); check(close(L(R, 1), CX0 + pl) and close(T(R, 1), CY0 + pt), "padding %s : premier item en (%s, %s) -> (%s, %s)" % (lab, pl, pt, L(R, 1) - CX0, T(R, 1) - CY0))
# -- order
S, R = run("order", "0"); check(lefts(R, 5) == sorted(lefts(R, 5)), "order 0 : ordre d'origine")
for v in ("1", "3"):
    S, R = run("order", v); check(L(R, 1) == max(lefts(R, 5)) and [L(R, i) for i in (2, 3, 4, 5)] == sorted(L(R, i) for i in (2, 3, 4, 5)), "order %s : item 1 passe en dernier" % v)
S, R = run("order", "-1"); check(L(R, 1) == min(lefts(R, 5)) and close(L(R, 1), CX0 + 8), "order -1 : item 1 en premier")
# -- grow (items 1 et 3 à grow 1, item 2 à v)
S, R = run("grow", "0"); check(close(Wd(R, 2), 90) and close(Wd(R, 1), Wd(R, 3)) and Wd(R, 1) > 90 and close(Wd(R, 4), 90), "grow 0 : item 2 garde sa taille")
for v in (1, 2, 3):
    S, R = run("grow", str(v)); ex2, ex1 = Wd(R, 2) - 90, Wd(R, 1) - 90
    check(close(ex2, v * ex1, 2.5) and close(Wd(R, 1), Wd(R, 3)), "grow %d : part de l'item 2 = %d × celle de l'item 1 (%.1f / %.1f)" % (v, v, ex2, ex1))
# -- shrink (5 items 200, item 3 à v)
S, R = run("shrink", "0"); check(close(Wd(R, 3), 200) and all(Wd(R, i) < 200 for i in (1, 2, 4, 5)), "shrink 0 : item 3 ne rétrécit pas")
S, R = run("shrink", "1"); check(close(Wd(R, 3), Wd(R, 1)) and Wd(R, 1) < 200, "shrink 1 : tous égaux")
for v in ("2", "4"):
    S, R = run("shrink", v); check(Wd(R, 3) < Wd(R, 1) < 200, "shrink %s : item 3 rétrécit plus que les autres" % v)
S, Rb = run("shrink", "4"); S, Rc = run("shrink", "2"); check(Wd(Rb, 3) < Wd(Rc, 3), "shrink 4 < shrink 2")
# -- basis (4 items 100, item 2)
innerW = 750 - 16
S, R = run("basis", "auto"); check(close(Wd(R, 2), 100), "basis auto = width")
for lab, w in (("60", 60), ("200", 200), ("320", 320)):
    S, R = run("basis", lab); check(close(Wd(R, 2), w), "basis %s" % lab)
S, R = run("basis", "40%"); check(close(Wd(R, 2), 0.4 * innerW, 1.5), "basis 40 %% de la largeur intérieure (%.1f)" % Wd(R, 2))
# -- alignSelf (alignItems center ; item 2)
S, R = run("alignSelf", "auto"); check(close((T(R, 2) + Bm(R, 2)) / 2, (T(R, 1) + Bm(R, 1)) / 2), "alignSelf auto : suit alignItems (center)")
S, R = run("alignSelf", "flex-start"); check(close(T(R, 2), CY0 + 8), "alignSelf flex-start")
S, R = run("alignSelf", "flex-end"); check(close(Bm(R, 2), CY0 + 412), "alignSelf flex-end")
S, R = run("alignSelf", "center"); check(close((T(R, 2) + Bm(R, 2)) / 2, (T(R, 1) + Bm(R, 1)) / 2), "alignSelf center")
S, R = run("alignSelf", "stretch"); check(close(Ht(R, 2), 404) and close(Ht(R, 1), 50), "alignSelf stretch : seul l'item 2 est étiré")
# -- margin (item 2)
S, R = run("margin", "0"); check(close(L(R, 2) - Rt(R, 1), 8), "margin 0")
S, R = run("margin", "20"); check(close(L(R, 2) - Rt(R, 1), 28) and close(T(R, 2), CY0 + 8 + 20), "margin 20 : 8 (gap) + 20, et décalage vertical")
S, R = run("margin", "left: auto"); check(close(Rt(R, 4), CX0 + 742) and L(R, 2) - Rt(R, 1) > 100, "margin left auto : les items 2 à 4 sont poussés à droite")
S, R = run("margin", "right: auto"); check(close(L(R, 2) - Rt(R, 1), 8) and close(Rt(R, 4), CX0 + 742) and L(R, 3) - Rt(R, 2) > 100, "margin right auto : items 3 et 4 poussés à droite")
S, R = run("margin", "left + right: auto"); check(abs((L(R, 2) - Rt(R, 1)) - (L(R, 3) - Rt(R, 2))) <= 1.01 and L(R, 2) - Rt(R, 1) > 100, "margin left + right auto : l'item 2 est centré entre 1 et 3")
S, R = run("margin", "top: auto"); check(close(Bm(R, 2), CY0 + 412), "margin top auto : item 2 en bas")
S, R = run("margin", "top + bottom: auto"); check(close((T(R, 2) + Bm(R, 2)) / 2, CY0 + 210, 1.5), "margin top + bottom auto : item 2 centré verticalement")
# -- min / max (4 items grow 1, alignItems stretch, item 2)
S, R = run("minmax", "—"); check(all(close(Wd(R, i), Wd(R, 1)) for i in range(1, 5)) and close(Ht(R, 2), 404), "min/max : aucune borne, items égaux")
S, R = run("minmax", "maxWidth 80"); check(close(Wd(R, 2), 80) and Wd(R, 1) > 80, "maxWidth 80")
S, R = run("minmax", "maxWidth 15%"); check(close(Wd(R, 2), 0.15 * innerW, 1.5), "maxWidth 15 %%")
S, R = run("minmax", "minWidth 260"); check(Wd(R, 2) >= 259 and Wd(R, 2) > Wd(R, 1), "minWidth 260")
S, R = run("minmax", "maxHeight 60"); check(close(Ht(R, 2), 60) and close(Ht(R, 1), 404), "maxHeight 60")
S, R = run("minmax", "minHeight 200"); check(Ht(R, 2) >= 199, "minHeight 200")
S, R2 = run("minmax", "minWidth 260", 550.0, 380.0); check(Wd(R2, 2) >= 259, "minWidth 260 tient à la largeur minimale de la fenêtre")
# -- cas : centrage
S, R = run("center", "justify + align : center"); check(close((L(R, 1) + Rt(R, 1)) / 2, CX0 + 375, 1.5) and close((T(R, 1) + Bm(R, 1)) / 2, CY0 + 210, 1.5), "centrage horizontal et vertical")
S, R = run("center", "justify : center"); check(close((L(R, 1) + Rt(R, 1)) / 2, CX0 + 375, 1.5) and close(T(R, 1), CY0 + 8), "centrage horizontal seul")
S, R = run("center", "align : center"); check(close(L(R, 1), CX0 + 8) and close((T(R, 1) + Bm(R, 1)) / 2, CY0 + 210, 1.5), "centrage vertical seul")
S, R = run("center", "justify + align : flex-end"); check(close(Rt(R, 1), CX0 + 742) and close(Bm(R, 1), CY0 + 412), "coin bas droit")
# -- cas : barre d'outils
S, R = run("toolbar", "—"); check(close(Rt(R, 5), 8 + 90 * 4 + 140 + 8 * 4 + CX0), "toolbar : items à gauche")
S, R = run("toolbar", "margin-left: auto"); check(close(Rt(R, 5), CX0 + 742) and close(L(R, 4) - Rt(R, 3), 8 + (742 - 8 - (90 * 4 + 140 + 8 * 4)), 1.5) and close(L(R, 5), Rt(R, 4) + 8), "toolbar : items 4 et 5 à droite")
S, R = run("toolbar", "margin-left: 40"); check(close(L(R, 4) - Rt(R, 3), 48), "toolbar : marge de 40 px")
# -- cas : colonnes
S, R = run("columns", "row"); check(close(Wd(R, 1), 180) and close(Wd(R, 3), 160) and close(Wd(R, 2), 734 - 340 - 16, 1.5) and close(Ht(R, 1), 404), "colonnes : contenu au centre qui prend la place")
S, R = run("columns", "column"); check(T(R, 1) < T(R, 2) < T(R, 3) and close(Ht(R, 1), 100) and close(Ht(R, 3), 100) and close(Ht(R, 2), 404 - 200 - 16, 1.5), "colonnes en column : item 2 grandit en hauteur")
S, R = run("columns", "row-reverse"); check(L(R, 3) < L(R, 2) < L(R, 1), "colonnes row-reverse")
# -- cas : cartes
S, R = run("cards", "flex-start"); rows = line_tops(R, 8); check(len(rows) >= 2 and close(L(R, 1), CX0 + 10) and close(L(R, 2) - Rt(R, 1), 10), "cartes : grille qui passe à la ligne")
S, R = run("cards", "space-between"); check(close(Rt(R, 4), CX0 + 740) or close(Rt(R, 4), CX0 + 740, 1.5), "cartes space-between : première ligne jusqu'au bord droit")
S, R = run("cards", "center"); check(close(L(R, 1) - (CX0 + 10), (CX0 + 740) - Rt(R, 4), 1.5), "cartes center : marges égales")
S, R = run("cards", "space-evenly"); g = [L(R, i + 1) - Rt(R, i) for i in (1, 2, 3)]; check(max(g) - min(g) <= 1.01 and g[0] > 10, "cartes space-evenly")
S, R2 = run("cards", "flex-start", 550.0, 380.0); S, R3 = run("cards", "flex-start", 1200.0, 500.0)
check(len(line_tops(R2, 8)) > len(line_tops(R3, 8)), "cartes : fenêtre plus étroite = plus de lignes (%d > %d)" % (len(line_tops(R2, 8)), len(line_tops(R3, 8))))
# -- cas : imbrication
S, R = run("nested", "column"); N = R["fg_nested"]
check(N["left"] > L(R, 2) and all(N["left"] <= L(R, i) and Rt(R, i) <= N["left"] + N["width"] + 1.01 and N["top"] <= T(R, i) and Bm(R, i) <= N["top"] + N["height"] + 1.01 for i in (3, 4, 5)), "imbrication : items 3 à 5 dans fg_nested")
check(T(R, 3) < T(R, 4) < T(R, 5) and L(R, 3) == L(R, 4), "imbrication en column : items 3 à 5 empilés")
check(L(R, 6) >= N["left"] + N["width"] - 1.01 and close(L(R, 6) - (N["left"] + N["width"]), 8), "imbrication : l'item 6 suit le groupe")
S, R = run("nested", "row"); check(L(R, 3) < L(R, 4) < L(R, 5) and T(R, 3) == T(R, 4), "imbrication en row : items 3 à 5 côte à côte")
S, R = run("nested", "column-reverse"); check(T(R, 3) > T(R, 4) > T(R, 5), "imbrication en column-reverse")
check(not call(S, "isVisible", 7.0) and call(S, "isVisible", 6.0) and call(S, "nestedVisible"), "imbrication : 6 items et groupe visible")
print("4. effet annoncé de chaque valeur (géométrie du vrai FlexEngine) : OK" if not fails else "4. ECHEC")

# ============ 5. contrôles : change(), JSON affiché, taille de la fenêtre ============
S = new_state()
check(call(S, "current")["id"] == "direction" and S["mValue"]["index"] == 0.0 and S["mValue"]["values"] == ["row", "row-reverse", "column", "column-reverse"], "thème de départ")
call(S, "change", "fg_prev"); check(tid(S) == "nested", "précédent depuis le premier : le dernier")
call(S, "change", "fg_next"); check(tid(S) == "direction", "suivant depuis le dernier : le premier")
for _ in range(20): call(S, "change", "fg_next")
check(tid(S) == "direction", "20 fois suivant = retour au départ")
call(S, "change", "fg_next"); check(tid(S) == "wrap" and S["mValue"]["index"] == 1.0 and S["mValue"]["values"] == ["nowrap", "wrap", "wrap-reverse"], "suivant : valeurs du nouveau thème, valeur de départ")
S["mValue"]["index"] = 2.0; call(S, "change", "fg_value"); check(call(S, "containerStyle")["wrap"] == "wrap-reverse", "fg_value change le style")
S["mTopic"]["index"] = 8.0; call(S, "change", "fg_topic"); check(tid(S) == "order" and S["mValue"]["index"] == 1.0, "menu des thèmes : nouvelles valeurs")
S["mValue"]["index"] = 99.0; check(call(S, "currentOption")["label"] == "0", "index de valeur hors limites : première valeur")
S["mTopic"]["index"] = 99.0; check(tid(S) == "direction", "index de thème hors limites : premier thème")
for t in topics:
    S = select(new_state(), t["id"]); lb = call(S, "labels", [])
    check(json.loads(lb["styleJson"][len("style : "):]) == call(S, "containerStyle"), t["id"] + " : styleJson = style donné à AJUI_flex")
    nm = call(S, "targetName")
    check((t["target"] == "container" and nm == "") or (t["target"] == "item" and nm == "fg_item_%d" % t["idx"]) or (t["target"] == "nested" and nm == "fg_nested"), t["id"] + " : élément modifié")
    if t["target"] == "item": check(lb["itemJson"].startswith(nm + " : ") and json.loads(lb["itemJson"].split(" : ", 1)[1]) == call(S, "itemDescriptor", float(t["idx"])), t["id"] + " : itemJson")
    check(lb["css"].startswith("Équivalent CSS : "), t["id"] + " : équivalent CSS")
S = select(new_state(), "grow", "2"); lb = call(S, "labels", [])
check(json.loads(lb["itemJson"].split(" : ", 1)[1]) == {"grow": 2, "height": 50, "name": "fg_item_2", "width": 90} and lb["itemJson"].startswith("fg_item_2 : ") and lb["css"] == "Équivalent CSS : flex-grow: 2" and lb["target"] == "La valeur choisie modifie l'item fg_item_2 (cadre rose).", lb)
S = select(new_state(), "justifyContent", "space-between"); lb = call(S, "labels", [])
check(json.loads(lb["styleJson"][8:]) == {"alignItems": "flex-start", "direction": "row", "gap": 8, "justifyContent": "space-between", "padding": 8, "wrap": "nowrap"} and lb["css"] == "Équivalent CSS : justify-content: space-between", lb)
check(lb["title"] == "Propriété du conteneur — justifyContent" and lb["index"] == "Thème 3 sur 20" and lb["status"].endswith("implémenté."), lb)
S = select(new_state(), "alignItems"); check(call(S, "labels", [])["status"].find("partiel") > 0, "alignItems : statut partiel")
# la fenêtre est redimensionnable dans les deux sens : la mise en page suit la largeur ET la hauteur réelles du conteneur
sizes = [(750.0, 420.0), (550.0, 380.0), (1200.0, 520.0), (640.0, 400.0), (750.0, 420.0)]
for t in topics:
    first = None
    for (W, H) in sizes:
        S = select(new_state(), t["id"]); R = do_layout(S, W, H); sig = json.dumps(R, sort_keys=True)
        check(close(form["fg_container"][2] - form["fg_container"][0], W) and all(r["left"] + r["width"] <= CX0 + W + 1.01 for r in R.values()), "%s : %s × %s : items dans le conteneur" % (t["id"], W, H))
        if first is None: first = sig
    check(sig == first, t["id"] + " : retour à la taille initiale = même mise en page (calcul pur, pas d'état résiduel)")
S = select(new_state(), "justifyContent", "flex-end"); Ra = do_layout(S, 750.0, 420.0); Rb = do_layout(S, 550.0, 380.0)
check(close(Rt(Ra, 4), CX0 + 742) and close(Rt(Rb, 4), CX0 + 542), "flex-end suit la largeur réelle dans les deux sens (agrandir puis réduire)")
print("5. contrôles, JSON affiché, relecture de la taille du conteneur (5 tailles × %d thèmes) : OK" % len(topics) if not fails else "5. ECHEC")

# ============ 6. langues : mêmes thèmes, aucune clé visible, aucun %n ============
LANGS = sorted(d[:-6] for d in os.listdir(RES) if d.endswith(".lproj"))
check(LANGS == ["de", "en", "es", "fr", "it"], LANGS)
names = {}
for lg in ["fr"] + [x for x in LANGS if x != "fr"]:
    LANG["code"] = lg; S = new_state()
    names[lg] = S["mTopic"]["values"]
    check(len(S["mTopic"]["values"]) == 20 and len(set(S["mTopic"]["values"])) == 20, "%s : 20 thèmes distincts" % lg)
    check(S["mLang"]["keys"] == ["fr", "en", "it", "de", "es"] and S["mLang"]["values"] == ["Français", "English", "Italiano", "Deutsch", "Español"], "%s : popup Langue, 5 langues" % lg)
    call(S, "setLanguage", lg)
    check(call(S, "languageCode") == lg, "%s : setLanguage(%s) sélectionne cette langue (index initial selon la langue courante)" % (lg, lg))
    for t in topics:
        S = select(new_state(), t["id"]); lb = call(S, "labels", [])
        for k, v in lb.items():
            check("fg_" not in v.replace("fg_item_", "").replace("fg_nested", "") and "%1" not in v and "%2" not in v, "%s / %s / %s : clé ou paramètre visible : %s" % (lg, t["id"], k, v[:60]))
        check(30 <= len(lb["explain"]) <= 700, "%s / %s : longueur de l'explication %d" % (lg, t["id"], len(lb["explain"])))
    check(call(select(new_state(), "grow", "2"), "labels", [])["itemJson"].startswith("fg_item_2 : {"), "%s : le JSON n'est pas traduit" % lg)
LANG["code"] = "fr"
check(len({names[lg][15] for lg in LANGS}) == 5, "nom du premier cas pratique différent dans les cinq langues")
exp = {}
for lg in LANGS:
    LANG["code"] = lg
    exp[lg] = [call(select(new_state(), t["id"]), "labels", [])["explain"] for t in topics]
check(all(len({exp[lg][i] for lg in LANGS}) == 5 for i in range(20)), "chaque explication est différente dans les cinq langues")
LANG["code"] = "fr"
print("6. cinq langues : OK" if not fails else "6. ECHEC")

# ============ 7. formulaire : popup Langue à côté de Thème / Valeur, 5 valeurs, pas de chevauchement ============
frm = json.loads(open(SRC + "Forms/FlexGuide/form.4DForm", encoding="utf-8-sig").read())
_o = frm["pages"][1]["objects"]
mnw, mnh = frm["windowMinWidth"], frm["windowMinHeight"]
check("fg_lang" in _o and "cap_lang" in _o, "popup Langue (fg_lang) et libellé cap_lang présents")
check(_o["fg_lang"]["dataSource"] == "Form.mLang" and _o["fg_lang"].get("method") == "FlexGuide_onControl" and "onDataChange" in _o["fg_lang"].get("events", []), "fg_lang : lié à Form.mLang, On Data Change → FlexGuide_onControl")
check(_o["fg_value"]["top"] < _o["fg_lang"]["top"] <= _o["fg_value"]["top"] + 30, "fg_lang juste sous le menu Valeur (à côté de Thème / Valeur)")
check(_o["fg_lang"]["left"] == _o["fg_value"]["left"] and _o["fg_lang"]["width"] == _o["fg_value"]["width"], "fg_lang aligné sur fg_value")
check(_o["fg_lang"]["left"] + _o["fg_lang"]["width"] <= mnw, "fg_lang tient dans windowMinWidth %d" % mnw)
check(_o["fg_lang"]["top"] + _o["fg_lang"]["height"] <= mnh, "fg_lang tient dans windowMinHeight %d" % mnh)
# 5 langues, noms dans leur propre langue, index initial = langue courante (setLanguage, comme On Load)
S = new_state()
check(S["mLang"]["keys"] == ["fr", "en", "it", "de", "es"], S["mLang"]["keys"])
check(S["mLang"]["values"] == ["Français", "English", "Italiano", "Deutsch", "Español"], S["mLang"]["values"])
check(call(S, "languageCode") == "fr", "valeur par défaut du constructeur : fr (avant On Load)")
for i, lg in enumerate(["fr", "en", "it", "de", "es"]):
    call(S, "setLanguage", lg)
    check(call(S, "languageCode") == lg and S["mLang"]["index"] == float(i), "index initial selon la langue : %s → %d" % (lg, i))
call(S, "setLanguage", "xx")
check(call(S, "languageCode") == "es", "code inconnu : la sélection précédente est conservée")
# aucun chevauchement dans la colonne gauche ; rien ne dépasse le minimum de fenêtre en fixed
_left = [(n, o) for n, o in _o.items() if o.get("visibility") != "hidden" and o["left"] + o["width"] <= _o["fg_container"]["left"] - 10]
_overlap = []
for i, (n1, a) in enumerate(_left):
    l1, t1, r1, b1 = a["left"], a["top"], a["left"] + a["width"], a["top"] + a["height"]
    for n2, b in _left[i + 1:]:
        l2, t2, r2, b2 = b["left"], b["top"], b["left"] + b["width"], b["top"] + b["height"]
        if l1 < r2 and l2 < r1 and t1 < b2 and t2 < b1:
            _overlap.append((n1, n2))
check(not _overlap, "aucun chevauchement dans la colonne gauche : %r" % _overlap)
_block = [n for n, o in _o.items() if o.get("visibility") != "hidden" and o["left"] + o["width"] > mnw and o.get("sizingX", "fixed") not in ("grow", "move")]
check(not _block, "aucun objet fixe au-delà de windowMinWidth : %r" % _block)
print("7. popup Langue (formulaire, 5 langues, placement, pas de chevauchement) : OK" if not fails else "7. ECHEC")


# ============ 8. langue mémorisée : lecture, écriture, repli, valeur invalide (logique pure ; E/S fichier : voir docs) ============
S = new_state()
R = lambda stored, system: call(S, "resolveLanguage", stored, system)
for lg in ["fr", "en", "it", "de", "es"]:
    check(R({"language": lg}, "fr") == lg, "langue mémorisée %s utilisée (même si le système dit fr)" % lg)
    check(R({"language": lg}, "xx") == lg, "langue mémorisée %s utilisée (système inconnu)" % lg)
check(R({"language": "DE"}, "en") == "de", "code mémorisé en majuscules accepté")
# repli : fichier absent / illisible (Null), puis langue de 4D, puis fr
check(R(None, "it") == "it", "fichier absent : langue de Get database localization")
check(R(None, "ES") == "es", "fichier absent : code système en majuscules")
check(R(None, "ja") == "fr", "fichier absent, système non géré : fr")
check(R(None, "") == "fr", "fichier absent, système vide : fr")
# valeurs invalides : mêmes replis
for bad in [{"language": "xx"}, {"language": ""}, {"language": 5.0}, {"language": None}, {"language": ["de"]}, {"lang": "de"}, {}, "de", 3.0, [], ["de"], True]:
    check(R(bad, "en") == "en", "valeur invalide %r : repli sur la langue du système" % (bad,))
    check(R(bad, "ja") == "fr", "valeur invalide %r : repli sur fr" % (bad,))
# écriture : texte JSON ; aller-retour écriture -> lecture (json.loads joue le rôle de JSON Parse)
for lg in ["fr", "en", "it", "de", "es"]:
    txt = call(S, "languagePreference", lg)
    check(json.loads(txt) == {"language": lg}, "texte écrit pour %s : %r" % (lg, txt))
    check(R(json.loads(txt), "fr") == lg, "aller-retour %s" % lg)
check(json.loads(call(S, "languagePreference", "FR")) == {"language": "fr"}, "code FR : écrit en minuscules")
for bad in ["auto", "xx", "", "fra"]:
    check(call(S, "languagePreference", bad) == "", "code %r : rien n'est écrit" % bad)
# fichier corrompu (texte non JSON) : FlexGuide_prefsRead renvoie Null (Try) -> repli
for corrupt in ["", "{", "pas du json", "[1,2"]:
    try: val = json.loads(corrupt)
    except ValueError: val = None
    check(R(val, "de") == "de", "fichier corrompu %r : repli sur la langue du système" % corrupt)
# sources des méthodes d'E/S (non exécutables dans mini4d) : commandes documentées, Try, erreurs ignorées
_m = lambda n: open(SRC + "Methods/" + n + ".4dm", encoding="utf-8").read()
pf = _m("FlexGuide_prefsFile"); pr = _m("FlexGuide_prefsRead"); pw = _m("FlexGuide_prefsWrite"); lg_ = _m("FlexGuide_language"); gd = _m("FlexGuide")
check("Folder(fk user preferences folder)" in pf and "Folder(fk user preferences folder; *)" in pf and ".file(\"AJUI_Alignment/FlexGuide.json\")" in pf and pf.index("Folder(fk user preferences folder)") < pf.index("Folder(fk user preferences folder; *)"), "prefsFile : Folder(fk user preferences folder) d'abord, avec * en repli si Null (composant)")
check("Try($file.getText())" in pr and "Try(JSON Parse($text))" in pr and "$file.exists" in pr, "prefsRead : exists, getText et JSON Parse sous Try")
check("$file.parent.create()" in pw and "Try($file.setText($text))" in pw and "languagePreference($code)" in pw, "prefsWrite : parent.create, setText sous Try, texte validé")
check("FlexGuide_prefsWrite($code)" in lg_ and lg_.index("\tFlexGuide_prefsWrite") < lg_.index("\tFlexGuide  //") < lg_.index("\tCANCEL"), "FlexGuide_language écrit la préférence avant de relancer FlexGuide puis CANCEL")
check("resolveLanguage(FlexGuide_prefsRead(); $system)" in gd and "SET DATABASE LOCALIZATION($code; *)" in gd and gd.index("SET DATABASE LOCALIZATION") < gd.index("Open form window"), "FlexGuide applique la langue mémorisée avant d'ouvrir la fenêtre")
print("8. langue mémorisée (lecture, écriture, repli, valeurs invalides) : OK" if not fails else "8. ECHEC")

print("\n%d contrôles, %d échec(s)" % (checks, fails))
sys.exit(1 if fails else 0)
