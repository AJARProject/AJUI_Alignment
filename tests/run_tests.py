"""Tests AJUI_Alignment hors 4D : exécute les VRAIS fichiers .4dm (AlignmentModel, Alignment) avec mini4d (AJUI_flex),
au-dessus de FlexEngine / FlexLayout, avec un faux formulaire. Compare à la transcription de l'ancien moteur.
Prérequis : un clone de AJUI_flex (variable AJUI_FLEX_DIR, par défaut ../AJUI_flex à côté du dépôt).
mini4d est un garde-fou, pas 4D : ces tests ne prouvent rien sur le comportement dans 4D lui-même."""
import os, sys, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
FLEX = os.environ.get("AJUI_FLEX_DIR") or os.path.abspath(os.path.join(HERE, "..", "..", "AJUI_flex"))
sys.path.insert(0, FLEX + "/tests"); sys.path.insert(0, HERE)
import mini4d as m
import legacy_ref as L

SRC = HERE + "/../AJUI_Alignment/Project/Sources/Classes/"
FSRC = FLEX + "/Project/Sources/Classes/"
m.MULTIWORD.append("ob remove"); m.MULTIWORD.append("ob keys"); m.MULTIWORD.append("json stringify")
m.EXTFN["ob keys"] = lambda o: list(o.keys())
m.EXTFN["json stringify"] = lambda o: json.dumps(o, sort_keys=True)
m.EXTFN["ob remove"] = lambda o, k: o.pop(k, None) and None
def load(path):
    return m.Interp(m.Klass(path))
eng = load(FSRC + "FlexEngine.4dm"); lay = load(FSRC + "FlexLayout.4dm")
mod = load(SRC + "AlignmentModel.4dm"); ali = load(SRC + "Alignment.4dm")
m.CS["FlexEngine"] = m.ClassRef(eng); m.CS["FlexLayout"] = m.ClassRef(lay)
m.CS["flex"] = {"FlexEngine": m.ClassRef(eng), "FlexLayout": m.ClassRef(lay)}
m.CS["AlignmentModel"] = m.ClassRef(mod); m.CS["Alignment"] = m.ClassRef(ali)
m.CS["alignment"] = {"Alignment": m.ClassRef(ali), "AlignmentModel": m.ClassRef(mod)}

# ---- faux formulaire
form = {}; best = {}; vis = {}; setc = {}
def reset(): form.clear(); best.clear(); vis.clear(); setc.clear()
def add(name, bw, bh, rect=None, visible=True):
    best[name] = (bw, bh); vis[name] = visible; form[name] = list(rect) if rect else [0, 0, bw, bh]
m.OUTCMDS["object get coordinates"] = lambda *a: form[a[1]]
m.OUTCMDS["object get best size"] = lambda *a: list(best[a[1]])
m.OUTCMDS["object get subform container size"] = lambda *a: [800, 600]
m.EXTFN["object get visible"] = lambda star, n: vis[n]
def setco(star, n, l, t, r, b): form[n] = [l, t, r, b]; setc[n] = (l, t, r, b)
m.EXTFN["object set coordinates"] = setco
J = m.from_json

fails = 0; checks = 0
def check(cond, msg):
    global fails, checks
    checks += 1
    if not cond:
        fails += 1; print("ÉCHEC:", msg)

# ============ 1. Modèle : style, tri, valeurs par défaut ============
M = mod.new()
st = mod.call(M, "style", [J({"display": "flex", "padding": 5, "paddingLeft": 9})])
check(st["direction"] == "row" and st["wrap"] == "nowrap" and st["justifyContent"] == "flex-start", st)
check(st["alignItems"] == "flex-start" and st["alignContent"] == "flex-start", "défauts transversaux hérités de l'ancien moteur")
check(st["padding"] == {"top": 5, "right": 5, "bottom": 5, "left": 9}, st["padding"])

rnd = random.Random(2026)
for t in range(300):
    n = rnd.randint(1, 9)
    items = []
    for i in range(n):
        it = {"id": f"i{i}"}
        if rnd.random() < 0.5: it["order"] = float(rnd.randint(1, n + 2))
        items.append(it)
    got = [x["id"] for x in mod.call(M, "sortitems", [J(items)])]
    want = [x["id"] for x in L.order_ids(items)]
    check(got == want, f"tri historique {items}: {got} != {want}")
print("modèle : style + 300 tris vs ancien AJUI_Flexbox_orderItems")

for t in range(500):
    it = {}
    for k in ("width", "height", "minWidth", "minHeight", "maxWidth", "maxHeight", "margin", "marginLeft", "marginTop"):
        if rnd.random() < 0.35: it[k] = float(rnd.randint(0, 150))
    bw, bh = float(rnd.randint(5, 120)), float(rnd.randint(5, 60))
    d = J(it); d["name"] = "x"
    mod.call(M, "resolve", [d, bw, bh, st, False, "equal"])
    p = L.prepare(it, bw, bh)
    ok = (d["width"], d["height"], d["minWidth"], d["maxWidth"], d["minHeight"], d["maxHeight"]) == (p["sw"], p["sh"], p["minw"], p["maxw"], p["minh"], p["maxh"])
    ok = ok and d["margin"] == {"top": p["mt"], "right": p["mr"], "bottom": p["mb"], "left": p["ml"]}
    check(ok, f"valeurs par défaut {it} best=({bw},{bh}) -> {d} vs {p}")
print("modèle : 500 résolutions vs ancien AJUI_Flexbox_prepareItems")

# ============ 2. Intégration : Alignment + FlexLayout + FlexEngine vs ancien moteur ============
def build(def_items, extra, W, H, pad):
    reset()
    add("box", W, H, rect=(0, 0, W, H))
    for it in def_items: add(it["id"], it["_bw"], it["_bh"])
    items = [{k: v for k, v in it.items() if not k.startswith("_")} for it in def_items]
    d = {"id": "box", "display": "flex", "padding": float(pad), "items": items}; d.update(extra)
    a = ali.new(J(d))
    rects = {r["id"]: r for r in ali.call(a, "apply", [])}
    return a, rects

def rand_items(n, with_margins, equal_margins):
    items = []
    for i in range(n):
        it = {"id": f"it{i}", "_bw": float(rnd.randint(20, 110)), "_bh": float(rnd.randint(15, 50))}
        for k in ("width", "height", "minWidth", "minHeight", "maxWidth", "maxHeight"):
            if rnd.random() < 0.3: it[k] = float(rnd.randint(10, 200))
        if with_margins:
            if equal_margins: it["margin"] = float(rnd.randint(0, 8))
            else:
                it["marginLeft"] = float(rnd.randint(0, 8)); it["marginRight"] = float(rnd.randint(0, 8))
                it["marginTop"] = float(rnd.randint(0, 8)); it["marginBottom"] = float(rnd.randint(0, 8))
        items.append(it)
    return items

def compare(rects, ids, ref, tag, tol=1e-6):
    worst = 0.0
    for id_, (x, y, w, h) in zip(ids, ref):
        r = rects[id_]
        for got, want in ((r["left"], x), (r["top"], y), (r["width"], w), (r["height"], h)):
            worst = max(worst, abs(got - want))
    return worst

for direction in ("row", "column"):
    worst = 0.0; nbad = 0; N = 400
    for t in range(N):
        W, H, pad = float(rnd.randint(60, 900)), float(rnd.randint(60, 700)), float(rnd.randint(0, 10))
        items = rand_items(rnd.randint(1, 7), True, False)
        a, rects = build(items, {"direction": direction}, W, H, pad)
        prep = []
        for it in items:
            src = {k: v for k, v in it.items() if not k.startswith("_")}
            prep.append(L.prepare(src, it["_bw"], it["_bh"]))
        ref = L.nowrap((pad, pad, W - 2 * pad, H - 2 * pad), direction, prep)
        w = compare(rects, [i["id"] for i in items], ref, direction)
        worst = max(worst, w)
        if w > 1e-6:
            nbad += 1
            if nbad <= 3: print("  écart", direction, "W", W, "H", H, "pad", pad, [{k: v for k, v in i.items()} for i in items], "ancien", ref, "nouveau", [(rects[i["id"]]["left"], rects[i["id"]]["top"], rects[i["id"]]["width"], rects[i["id"]]["height"]) for i in items])
    print(f"nowrap {direction}: {N - nbad}/{N} cas identiques à l'ancien moteur (écart max {worst:.6f}px)")
    check(nbad == 0, f"nowrap {direction}: {nbad} cas différents de l'ancien moteur")

# wrap row : marges égales gauche/droite (l'original a un défaut marginLeft/marginRight, voir migration.md)
for equal in (True, False):
    nbad = 0; N = 400; worst = 0.0
    for t in range(N):
        W, H, pad = float(rnd.randint(80, 700)), float(rnd.randint(200, 700)), float(rnd.randint(0, 10))
        items = rand_items(rnd.randint(2, 9), True, equal)
        a, rects = build(items, {"direction": "row", "wrap": "wrap"}, W, H, pad)
        prep = [L.prepare({k: v for k, v in it.items() if not k.startswith("_")}, it["_bw"], it["_bh"]) for it in items]
        ref = L.wrap_row((pad, pad, W - 2 * pad, H - 2 * pad), prep)
        w = compare(rects, [i["id"] for i in items], ref, "wrap")
        worst = max(worst, w)
        if w > 1e-6: nbad += 1
    label = "marges gauche = droite" if equal else "marges quelconques"
    print(f"wrap row ({label}): {N - nbad}/{N} cas identiques à l'ancien moteur (écart max {worst:.2f}px)")
    if equal: check(nbad == 0, f"wrap row: {nbad} cas différents")

# ============ 3. Cas écrits à la main ============
a, r = build([{"id": "a", "_bw": 100.0, "_bh": 20.0}, {"id": "b", "_bw": 100.0, "_bh": 20.0}], {"justifyContent": "center"}, 400.0, 100.0, 0)
check((r["a"]["left"], r["b"]["left"]) == (100, 200), "justifyContent center")
a, r = build([{"id": "a", "_bw": 100.0, "_bh": 20.0}, {"id": "b", "_bw": 100.0, "_bh": 20.0}], {"justifyContent": "space-between"}, 400.0, 100.0, 10)
check((r["a"]["left"], r["b"]["left"]) == (10, 290), (r["a"]["left"], r["b"]["left"]))
# l'objet ne grandit pas sans maxWidth (ancien comportement) ; avec maxWidth il grandit jusqu'au max
a, r = build([{"id": "a", "_bw": 100.0, "_bh": 20.0}], {}, 400.0, 100.0, 0)
check(r["a"]["width"] == 100, "pas de croissance sans maxWidth")
a, r = build([{"id": "a", "_bw": 100.0, "_bh": 20.0, "maxWidth": 300.0}], {}, 400.0, 100.0, 0)
check(r["a"]["width"] == 300, "croissance jusqu'à maxWidth")
# order historique : l'item order 1 en 3e position passe devant les non ordonnés de rang >= 1
a, r = build([{"id": "a", "_bw": 50.0, "_bh": 10.0}, {"id": "b", "_bw": 50.0, "_bh": 10.0}, {"id": "c", "_bw": 50.0, "_bh": 10.0, "order": 1.0}], {}, 400.0, 100.0, 0)
check(r["c"]["left"] < r["a"]["left"] < r["b"]["left"], "order historique")
# display absolute : rien ne bouge, apply() rend []
reset(); add("box", 400, 100, rect=(0, 0, 400, 100)); add("a", 50, 10)
a = ali.new(J({"id": "box", "display": "absolute", "items": [{"id": "a"}]}))
check(ali.call(a, "apply", []) == [] and not setc, "display absolute : sans effet")
# conteneur imbriqué : les enfants restent dans le rectangle du parent, qui garde sa taille suggérée
reset(); add("box", 400, 300, rect=(0, 0, 400, 300)); add("sub", 0, 0, rect=(0, 0, 200, 120)); add("c1", 40, 20); add("c2", 40, 20); add("a", 60, 20)
d = J({"id": "box", "display": "flex", "padding": 5.0, "items": [
    {"id": "a", "marginRight": 10.0},
    {"id": "sub", "display": "flex", "direction": "column", "padding": 4.0, "width": 200.0, "height": 120.0, "items": [{"id": "c1"}, {"id": "c2", "marginTop": 6.0}]}]})
a = ali.new(J(d)); rects = {x["id"]: x for x in ali.call(a, "apply", [])}
s = rects["sub"]
check((s["left"], s["top"], s["width"], s["height"]) == (75, 5, 200, 120), (s["left"], s["top"], s["width"], s["height"]))
check(rects["c1"]["left"] == s["left"] + 4 and rects["c1"]["top"] == s["top"] + 4, rects["c1"])
check(rects["c2"]["top"] == rects["c1"]["top"] + 20 + 6, rects["c2"])
# la définition n'est pas modifiée
d0 = json.dumps(d, sort_keys=True)
a2 = ali.new(d); ali.call(a2, "apply", [])
check(json.dumps(d, sort_keys=True) == d0, "la définition ne doit pas être modifiée")

# ============ 4. Régression : modification de la définition entre deux apply (boutons du formulaire de test) ============
reset(); add("box", 400.0, 300.0, rect=(0, 0, 400, 300)); add("p", 50.0, 20.0); add("q", 60.0, 30.0)
d = J({"id": "box", "display": "flex", "items": [{"id": "p"}, {"id": "q"}]})
a = ali.new(d); r1 = {x["id"]: x for x in ali.call(a, "apply", [])}
check(ali.call(a, "iscurrent", [d]) is True, "définition inchangée => isCurrent")
d["_alignment"] = object(); d["itemsReady"] = True
check(ali.call(a, "iscurrent", [d]) is True, "_alignment et itemsReady ignorés dans l'empreinte")
del d["_alignment"]
d["direction"] = "column"
check(ali.call(a, "iscurrent", [d]) is False, "direction modifiée => isCurrent faux (sinon le bouton ne fait rien)")
a = ali.new(d); r2 = {x["id"]: x for x in ali.call(a, "apply", [])}
check(r1["q"]["left"] > r1["p"]["left"] and r1["q"]["top"] == r1["p"]["top"], r1)
check(r2["q"]["top"] > r2["p"]["top"] and r2["q"]["left"] == r2["p"]["left"], r2)
d["items"][1]["width"] = 123.0
check(ali.call(a, "iscurrent", [d]) is False, "propriété d'un item modifiée => isCurrent faux")
print("régression : changement de définition entre deux apply détecté")

print(f"\n{checks - fails}/{checks} contrôles OK")
sys.exit(1 if fails else 0)
