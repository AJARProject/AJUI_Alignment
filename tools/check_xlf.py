"""Vérifie les traductions de FlexDemo (Resources/<langue>.lproj/FlexDemo.xlf) :
  1. XML bien formé ; mêmes clés (resname), mêmes id, même ordre dans toutes les langues ; fichiers à jour par rapport à
     tools/flexdemo_strings.py (régénérables avec tools/gen_xlf.py) ;
  2. aucune clé utilisée par le formulaire (:xliff:clé dans form.4DForm), les menus (menus.json) ou le code (.4dm) n'est absente
     des .xlf ; aucune clé du .xlf n'est inutilisée ;
  3. aucune cible vide ; paramètres %1, %2… identiques dans toutes les langues (et sans trou) ; titre de fenêtre <= 31 caractères
     (limite 4D) ; aucun retour à la ligne ;
  4. estimation de longueur : largeur du texte (police de substitution Liberation Sans = métriques d'Arial, +10 % de marge pour les
     polices système) comparée à la place disponible de chaque objet du formulaire, pour chaque langue. Une estimation n'est pas un
     rendu 4D : un dépassement déjà présent en français n'est signalé qu'en note.
Usage : python3 tools/check_xlf.py [-v]     (code de sortie 0 si tout est conforme)"""
import os, sys, re, json, math, glob
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexdemo_strings as S
import gen_xlf
ROOT = os.path.join(HERE, "..", "AJUI_Alignment")
RES = os.path.join(ROOT, "Resources")
SRC = os.path.join(ROOT, "Project", "Sources")
VERBOSE = "-v" in sys.argv
errors, warns = [], []
def err(m): errors.append(m)
def warn(m): warns.append(m)
KEYRE = r"fd_(?:lbl|tip|sec|chk|btn|hlp|pre|mar|cap|lang|menu|win)_\w+"
WIN_TITLE_MAX = 31          # docs/FormEditor/properties_FormProperties.md : le titre de fenêtre est limité à 31 caractères

# ---- 1. fichiers ----------------------------------------------------------------------------------
tab = S.table()
tables = {}      # langue → {resname: (id, source, target)}
for lg in S.LANGS:
    p = os.path.join(RES, lg + ".lproj", "FlexDemo.xlf")
    if not os.path.isfile(p): err("fichier absent : %s" % p); continue
    try:
        root = ET.parse(p).getroot()
    except ET.ParseError as e:
        err("%s : XML mal formé : %s" % (p, e)); continue
    t, order = {}, []
    for tu in root.iter("trans-unit"):
        k = tu.get("resname")
        if k in t: err("%s : clé en double %s" % (lg, k))
        t[k] = (tu.get("id"), tu.findtext("source"), tu.findtext("target"))
        order.append(k)
    tables[lg] = t
    if open(p, encoding="utf-8").read() != gen_xlf.render(lg):
        err("%s : le fichier n'est pas à jour (python3 tools/gen_xlf.py)" % p)
ref = tables.get(S.REFERENCE)
expected_order = [k for g, units in gen_xlf.groups() for _, k in units]       # ordre du document : groupe par groupe
for lg, t in tables.items():
    if list(t) != expected_order: err("%s : clés ou ordre différents du catalogue (%d / %d)" % (lg, len(t), len(tab)))
    if ref and [v[0] for v in t.values()] != [v[0] for v in ref.values()]: err("%s : id différents de ceux du français" % lg)

# ---- 2. clés utilisées -----------------------------------------------------------------------------
used = {}
def use(key, where): used.setdefault(key, set()).add(where)
form = open(os.path.join(SRC, "Forms", "FlexDemo", "form.4DForm"), encoding="utf-8-sig").read()
for k in re.findall(r":xliff:(\w+)", form): use(k, "form.4DForm")
mj = open(os.path.join(SRC, "menus.json"), encoding="utf-8-sig").read()
builtin = set()
for k in re.findall(r":xliff:(\w+)", mj):
    if k.startswith("fd_"): use(k, "menus.json")
    elif k.startswith("fg_"): pass   # FlexGuide.xlf : vérifié par tools/check_flexguide.py
    else: builtin.add(k)             # CommonMenu* : clés intégrées de 4D, hors périmètre
for f in glob.glob(os.path.join(SRC, "Classes", "*.4dm")) + glob.glob(os.path.join(SRC, "Methods", "*.4dm")):
    code = "\n".join(l for l in open(f, encoding="utf-8-sig").read().splitlines() if not l.strip().startswith("//"))
    for k in re.findall(r'"(%s)"' % KEYRE, code): use(k, os.path.basename(f))
for k, where in sorted(used.items()):
    if k not in tab: err("clé utilisée mais absente du catalogue / des .xlf : %s (%s)" % (k, ", ".join(sorted(where))))
for k in tab:
    if k not in used: err("clé du .xlf utilisée nulle part : %s" % k)
for k in tab:
    if not re.fullmatch(r"[A-Za-z0-9_]{1,40}", k): err("clé au format inattendu : %s" % k)

# ---- 3. cibles --------------------------------------------------------------------------------------
def params(s): return sorted(set(re.findall(r"%(\d+)", s)))
for lg, t in tables.items():
    for k, (i, src, tgt) in t.items():
        if tgt is None or tgt.strip() == "": err("%s : cible vide : %s" % (lg, k)); continue
        if "\n" in tgt or "\r" in tgt: err("%s : retour à la ligne dans %s" % (lg, k))
        if tgt != tgt.strip() or "  " in tgt: err("%s : espaces en trop dans %s" % (lg, k))
        pr = params(tgt)
        if ref and pr != params(ref[k][2]): err("%s : paramètres %s ≠ français %s dans %s" % (lg, pr, params(ref[k][2]), k))
        if pr and pr != [str(n) for n in range(1, len(pr) + 1)]: err("%s : paramètres non contigus %s dans %s" % (lg, pr, k))
        if lg != S.REFERENCE and tgt == ref[k][2] and k not in S.SAME_OK and len(tgt) > 12:
            warn("%s : %s identique au français (« %s »)" % (lg, k, tgt))
    if len(t["fd_win_title"][2]) > WIN_TITLE_MAX: err("%s : titre de fenêtre de %d caractères (> %d)" % (lg, len(t["fd_win_title"][2]), WIN_TITLE_MAX))

# ---- 4. longueurs -----------------------------------------------------------------------------------
try:
    from PIL import ImageFont
    def _font(bold, size):
        for d, n in (("liberation", "LiberationSans-%s.ttf" % ("Bold" if bold else "Regular")), ("dejavu", "DejaVuSans%s.ttf" % ("-Bold" if bold else ""))):
            p = "/usr/share/fonts/truetype/%s/%s" % (d, n)
            if os.path.isfile(p): return ImageFont.truetype(p, size)
        return None
    _cache = {}
    def px(text, size, bold=False):
        f = _cache.get((size, bold)) or _cache.setdefault((size, bold), _font(bold, size))
        return (f.getlength(text) if f else len(text) * size * 0.56) * 1.10
except ImportError:
    def px(text, size, bold=False): return len(text) * size * (0.60 if bold else 0.56) * 1.10
LINE = 1.2
def lines_needed(text, avail, size, bold):
    words, cur, n = text.split(" "), "", 1
    for w in words:
        c = (cur + " " + w).strip()
        if px(c, size, bold) <= avail or not cur: cur = c
        else: n += 1; cur = w
    return n

fobjs = json.loads(form)["pages"][1]["objects"]
rows = []     # (objet, clé, disponible, {langue: besoin})
def tr(key, lg, *p):
    t = tables[lg][key][2]
    for i, v in enumerate(p, 1): t = t.replace("%%%d" % i, str(v))
    return t
for name, o in fobjs.items():
    txt = o.get("text", "")
    if not txt.startswith(":xliff:"): continue
    key = txt[7:]; size = o.get("fontSize", 12); bold = o.get("fontWeight") == "bold"
    if o["type"] == "checkbox": avail, mode = o["width"] - 22, "1"
    elif o["type"] == "button": avail, mode = o["width"] - 20, "1"
    else: avail, mode = o["width"], "N"
    rows.append((name, key, avail, mode, size, bold, o["height"]))
extra = [   # textes calculés par le code : (objet, fonction de texte par langue, largeur, taille, gras, hauteur, mode)
    ("lbl_count", lambda lg: tr("fd_lbl_count", lg, 12, 12), 118, 11, False, 18),
    ("lbl_sel", lambda lg: tr("fd_lbl_sel", lg, 12), 118, 11, False, 18),
    ("lbl_selTitle", lambda lg: tr("fd_lbl_selTitle", lg, "fd_item_12"), 290, 12, True, 18),
    ("lbl_axMain", lambda lg: max((tr("fd_lbl_axMain", lg, "column-reverse", tr(k, lg)) for k in ("fd_lbl_ltr", "fd_lbl_rtl", "fd_lbl_ttb", "fd_lbl_btt")), key=lambda s: px(s, 12, True)), 600, 12, True, 17),
    ("lbl_axCross", lambda lg: max((tr("fd_lbl_axCross", lg, tr(k, lg)) for k in ("fd_lbl_ltr", "fd_lbl_rtl", "fd_lbl_ttb", "fd_lbl_btt")), key=lambda s: px(s, 12, True)), 600, 12, True, 17),
    ("lbl_axGap", lambda lg: tr("fd_lbl_axGap", lg, 60, 60), 600, 11, False, 17),
    ("lbl_axPad", lambda lg: tr("fd_lbl_axPad", lg, 99.9, 99.9, 99.9, 99.9) + " " + tr("fd_lbl_axPadPct", lg), 600, 11, False, 17),
    ("lbl_width (width en %)", lambda lg: "width : 100 % " + tr("fd_lbl_pctInner", lg), 118, 11, False, 18),
    ("lbl_maxH (min > max)", lambda lg: "maxHeight : 300 px " + tr("fd_lbl_minWins", lg), 118, 11, False, 18),
    ("lbl_maxW", lambda lg: "maxWidth : " + tr("fd_lbl_none", lg), 118, 11, False, 18),
]
menus = [("fd_preset", [k for k in tab if k.startswith("fd_pre_")], 288 - 30), ("fd_marginAuto", [k for k in tab if k.startswith("fd_mar_")], 190 - 30), ("fd_lang", ["fd_lang_auto"], 190 - 30)]
report = {lg: [] for lg in S.LANGS}      # langue → [(marge px, objet)]
def judge(label, need, avail, lines_ok=None):
    pass
tight = {}
def record(obj, lg, need, avail, fr_need):
    ratio = need / avail
    tight.setdefault(lg, []).append((ratio, obj, need, avail, fr_need > avail))   # dernier champ : dépassement déjà présent en français
    if need > avail:
        if fr_need <= avail: err("%s : « %s » dépasse la place estimée (%.0f px pour %.0f disponibles) alors que le français tient (%.0f px)" % (lg, obj, need, avail, fr_need))
        elif lg == S.REFERENCE: warn("fr : « %s » dépasse déjà la place estimée dans la version d'origine (%.0f px pour %.0f)" % (obj, need, avail))
        elif need > fr_need * 1.0 + 0.5: warn("%s : « %s » dépasse la place estimée (%.0f px / %.0f) ; le français aussi (%.0f px)" % (lg, obj, need, avail, fr_need))
for (name, key, avail, mode, size, bold, h) in rows:
    needs = {lg: px(tables[lg][key][2], size, bold) for lg in S.LANGS}
    for lg in S.LANGS:
        if mode == "1": record("%s (%s)" % (name, key), lg, needs[lg], avail, needs[S.REFERENCE])
        else:
            cap = max(1, int(h / (size * LINE) + 0.5))
            n = lines_needed(tables[lg][key][2], avail, size, bold); n_fr = lines_needed(tables[S.REFERENCE][key][2], avail, size, bold)
            tight.setdefault(lg, []).append((n / cap, "%s (%s)" % (name, key), n, cap, True))   # lignes : pas dans le « plus serré »
            if n > cap:
                if n_fr <= cap: err("%s : « %s » : %d lignes estimées pour %d possibles (hauteur %d), le français tient sur %d" % (lg, name, n, cap, h, n_fr))
                else: warn("%s : « %s » : %d lignes pour %d possibles (le français : %d)" % (lg, name, n, cap, n_fr))
for (name, f, avail, size, bold, h) in extra:
    fr_need = px(f(S.REFERENCE), size, bold)
    for lg in S.LANGS: record(name, lg, px(f(lg), size, bold), avail, fr_need)
for (name, keys, avail) in menus:
    for lg in S.LANGS:
        for k in keys: record("%s : %s" % (name, k), lg, px(tables[lg][k][2], 12), avail, px(tables[S.REFERENCE][k][2], 12))
# JSON + suffixe « rect calculé » : 4 lignes de 11 px dans 56 px de haut, 600 de large
for lg in S.LANGS:
    suf = "   " + tr("fd_lbl_rect", lg, 1234, 1234, 1234, 1234); worst = "fd_item_12 : " + '{"basis":"100%","grow":1,"height":"40%","margin":"left+right","maxHeight":300,"maxWidth":400,"minHeight":300,"minWidth":"auto","name":"fd_item_12","order":-3,"shrink":1,"width":"100%"}' + suf
    n, n_fr = lines_needed(worst, 600, 11, False), lines_needed("fd_item_12 : " + worst.split(" : ", 1)[1].rsplit("   ", 1)[0] + "   " + tr("fd_lbl_rect", S.REFERENCE, 1234, 1234, 1234, 1234), 600, 11, False)
    cap = int(56 / (11 * LINE) + 0.5)
    tight.setdefault(lg, []).append((n / cap, "lbl_itemJson (pire cas)", n, cap, True))
    if n > n_fr and n > cap: err("%s : lbl_itemJson : %d lignes (le français %d, capacité %d)" % (lg, n, n_fr, cap))

# ---- rapport ----------------------------------------------------------------------------------------
print("Langues : %s (référence : %s) · %d clés dans le catalogue · clés intégrées de 4D utilisées par menus.json (non vérifiées ici) : %s" % (", ".join(S.LANGS), S.REFERENCE, len(tab), ", ".join(sorted(builtin)) or "aucune"))
print("%-4s %8s %10s %14s   %s" % ("lang", "chaînes", "caractères", "plus long", "objet le plus serré, hors dépassements d'origine (estimation / place)"))
for lg in S.LANGS:
    t = tables.get(lg, {})
    chars = sum(len(v[2] or "") for v in t.values())
    longest = max(t.items(), key=lambda kv: len(kv[1][2] or ""))[0] if t else "-"
    r, o, a, b, _ = max([x for x in tight.get(lg, []) if not x[4]] or [(0, "-", 0, 1, False)], key=lambda x: x[0])
    print("%-4s %8d %10d %14s   %s : %.0f%%" % (lg, len(t), chars, "%s (%d)" % (longest[:10], len(t[longest][2])) if t else "-", o, r * 100))
if VERBOSE:
    for lg in S.LANGS:
        print("\n== %s : objets à plus de 85 %% de la place estimée" % lg)
        for r, o, a, b, pre in sorted(tight.get(lg, []), reverse=True):
            if r > 0.85: print("   %5.0f%%  %s  (%s / %s)%s" % (r * 100, o, round(a) if isinstance(a, float) else a, round(b) if isinstance(b, float) else b, "  [déjà trop long en français]" if pre and r > 1 else ""))
for w in warns: print("  note :", w)
if errors:
    print("%d ERREUR(S) :" % len(errors)); [print("  -", e) for e in errors]; sys.exit(1)
print("OK : %d clés × %d langues, aucune clé manquante ni inutilisée, aucune cible vide, paramètres cohérents, titre de fenêtre <= %d, longueurs estimées compatibles." % (len(tab), len(S.LANGS), WIN_TITLE_MAX))
