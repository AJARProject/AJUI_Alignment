"""Compatibilité STATIQUE des .xlf de Resources/ avec le composant 4DPop XLIFF Pro (Vincent de Lachaux, MIT) et avec le format
XLIFF de 4D. Rien n'est exécuté dans 4D ni dans le composant : ce script reproduit en Python ce que lisent
  - Project/Sources/Classes/Xliff.4dm, fonction parse() (XPath /xliff/file, /xliff/file/body, groupes, trans-unit, source,
    target, note ; attributs id / resname / translate ; datatype, source-language, target-language) ;
  - Project/Sources/Classes/XliffFolder.4dm : _discoverLangs (dossiers *.lproj), _familyForFilename (suffixe de langue en
    MAJUSCULES du nom du fichier), clé d'identité (resname, d4:includeIf), id synchronisés entre langues, renumberIds
    (id = 1..N dans l'ordre du document de la langue de référence) ;
  - Resources/template.xlf du composant (en-tête, espace de noms d4, version="1.0").
et ce que décrit la doc 4D (Appendix B : XLIFF architecture ; docs/commands-legacy/localized-string.md, set-database-localization.md).
Usage : python3 tools/check_xliffpro.py [chemin du dépôt 4DPop-XLIFF-Pro, facultatif : sert à vérifier template.xlf]
Sortie : code 0 si tout est conforme."""
import os, sys, re
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexdemo_strings as S
RES = os.environ.get("AJUI_RES_DIR") or os.path.join(HERE, "..", "AJUI_Alignment", "Resources")   # AJUI_RES_DIR : copie à tester
D4 = "http://www.4d.com/d4-ns"
errors, notes = [], []
def err(m): errors.append(m)
def note(m): notes.append(m)

def family_for_filename(stem, lang):
    """XliffFolder._familyForFilename : CommonEN → Common (suffixe = langue en majuscules), sinon le nom tel quel."""
    suf = lang.upper()
    return stem[:-len(suf)] if len(stem) > len(suf) and stem.endswith(suf) else stem

def parse(path, lang):
    """Port de Xliff.parse() : renvoie {datatype, source, target, groups:[{resname, units:[{id, resname, includeIf, source, target, note, noTranslate}]}]}."""
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        err("%s : XML mal formé (%s)" % (path, e)); return None
    if root.tag != "xliff":
        err("%s : la racine doit être <xliff> (XPATH /xliff)" % path); return None
    if root.get("version") != "1.0":
        err("%s : version=%r (template.xlf du composant et fichiers 4D : \"1.0\")" % (path, root.get("version")))
    files = root.findall("file")                                           # XPATH_FILE = /xliff/file
    if len(files) != 1:
        err("%s : un seul /xliff/file attendu (trouvé %d)" % (path, len(files))); return None
    f = files[0]
    r = {"datatype": f.get("datatype", ""), "source": f.get("source-language"), "target": f.get("target-language"), "groups": []}
    body = f.find("body")                                                  # XPATH_BODY = /xliff/file/body
    if body is None:
        err("%s : /xliff/file/body absent" % path); return None
    for g in list(body):                                                   # groupNodes() = find(body, "*")
        if g.tag != "group":
            err("%s : <%s> directement dans <body> : XLIFF Pro le traite comme un groupe (les trans-unit doivent être dans un <group resname=…>)" % (path, g.tag)); continue
        grp = {"resname": g.get("resname"), "units": []}
        if not grp["resname"]: err("%s : <group> sans resname" % path)
        for u in list(g):                                                  # groupUnitNodes() = find(group, "*"), les non trans-unit sont ignorés
            if u.tag != "trans-unit":
                continue
            tgt = u.find("target")
            unit = {"id": u.get("id"), "resname": u.get("resname"), "includeIf": u.get("{%s}includeIf" % D4, ""), "source": (u.findtext("source") or ""),
                    "target": None if tgt is None else (tgt.text or ""), "noTranslate": tgt is None}   # pas de <target> : XLIFF Pro pose translate="no"
            if u.find("source") is None: err("%s : unité %s sans <source>" % (path, u.get("resname")))
            grp["units"].append(unit)
        r["groups"].append(grp)
    return r

def main():
    comp = sys.argv[1] if len(sys.argv) > 1 else None
    langs = sorted(d[:-6] for d in os.listdir(RES) if d.endswith(".lproj"))                  # _discoverLangs
    if sorted(langs) != sorted(S.LANGS): err("langues trouvées %r ≠ catalogue %r" % (langs, S.LANGS))
    files = {}
    for lg in langs:
        for fn in os.listdir(os.path.join(RES, lg + ".lproj")):
            if fn.endswith(".xlf"):
                fam = family_for_filename(fn[:-4], lg)                                          # _discoverFamilies
                files.setdefault(fam, {})[lg] = os.path.join(RES, lg + ".lproj", fn)
    for fam, per in files.items():
        if set(per) != set(langs): err("famille %s : présente dans %r seulement (XliffFolder ne la synchronise pas : « partial »)" % (fam, sorted(per)))
    ref = "fr" if "fr" in langs else langs[0]
    total_units = 0
    for fam, per in sorted(files.items()):
        docs = {lg: parse(p, lg) for lg, p in per.items()}
        if any(d is None for d in docs.values()): continue
        refdoc = docs[ref]
        idmap = {}                                                                         # (resname, includeIf) → id, dans l'ordre du document de référence
        order = []
        for g in refdoc["groups"]:
            for u in g["units"]: order.append((u["resname"], u["includeIf"])); idmap.setdefault((u["resname"], u["includeIf"]), len(idmap) + 1)
        for lg, d in sorted(docs.items()):
            units = [(g["resname"], u) for g in d["groups"] for u in g["units"]]
            # attributs du /xliff/file
            if d["datatype"] != "x-STR#": err("%s/%s : datatype=%r (fichiers de chaînes 4D : x-STR#)" % (fam, lg, d["datatype"]))
            if d["source"] != ref: err("%s/%s : source-language=%r, attendu %r (langue de référence)" % (fam, lg, d["source"], ref))
            if d["target"] != lg:
                err("%s/%s : target-language=%r ≠ dossier %s.lproj (doc Appendix B : « a file located in the fr-ca.lproj folder that has a target-language=fr tag will be considered as a translation into fr »)" % (fam, lg, d["target"], lg))
            # identité (resname, includeIf) unique ; id uniques, numériques
            keys = [(u["resname"], u["includeIf"]) for _, u in units]
            if len(set(keys)) != len(keys): err("%s/%s : doublon de (resname, d4:includeIf)" % (fam, lg))
            ids = [u["id"] for _, u in units]
            if len(set(ids)) != len(ids): err("%s/%s : id en double (Xliff.duplicateID)" % (fam, lg))
            if not all(i and re.fullmatch(r"[0-9]+", i) for i in ids): err("%s/%s : id non numérique ou absent" % (fam, lg))
            if any(not u["resname"] for _, u in units): err("%s/%s : resname absent (XliffFolder._unitKey ignore l'unité)" % (fam, lg))
            # même clé = même id dans toutes les langues ; id = rang dans le document de référence (renumberIds ne change rien)
            for (_, u) in units:
                k = (u["resname"], u["includeIf"])
                if k not in idmap: err("%s/%s : %s absent de la langue de référence" % (fam, lg, u["resname"])); continue
                if u["id"] != str(idmap[k]): err("%s/%s : id de %s = %s, renumberIds() donnerait %d" % (fam, lg, u["resname"], u["id"], idmap[k]))
            if keys != order: err("%s/%s : ordre ou ensemble des unités différent de la référence" % (fam, lg))
            # source / target
            for _, u in units:
                if u["noTranslate"]: err("%s/%s : %s n'a pas de <target> (XLIFF Pro le marquerait translate=\"no\")" % (fam, lg, u["resname"]))
                elif u["target"] == "": err("%s/%s : %s : <target> vide" % (fam, lg, u["resname"]))
            if lg == ref:
                if d["target"] != d["source"]: err("%s/%s : le fichier de référence a target-language = source-language (fichiers 4D)" % (fam, lg))
                for _, u in units:
                    if u["target"] != u["source"]: err("%s/%s : référence : target ≠ source pour %s" % (fam, lg, u["resname"]))
            else:
                rs = {(u["resname"]): u["source"] for g in refdoc["groups"] for u in g["units"]}
                for _, u in units:
                    if u["source"] != rs.get(u["resname"]): err("%s/%s : <source> de %s ≠ celle de la langue de référence (XLIFF Pro compare les <source> pour détecter les changements)" % (fam, lg, u["resname"]))
            # groupes : resname présent, groupes identiques dans chaque langue
            if [g["resname"] for g in d["groups"]] != [g["resname"] for g in refdoc["groups"]]: err("%s/%s : groupes différents de la référence" % (fam, lg))
            total_units += len(units)
    # encodage, déclaration XML, BOM, fins de ligne
    for fam, per in files.items():
        for lg, p in per.items():
            b = open(p, "rb").read()
            if b.startswith(b"\xef\xbb\xbf"): note("%s : BOM UTF-8 présent (accepté, non requis)" % p)
            if not b.lstrip(b"\xef\xbb\xbf").startswith(b'<?xml version="1.0" encoding="UTF-8"'): err("%s : déclaration XML UTF-8 attendue" % p)
            try: b.decode("utf-8")
            except UnicodeDecodeError: err("%s : pas du UTF-8" % p)
            if b"\r" in b: err("%s : fins de ligne CR présentes" % p)
            if "xmlns:d4=\"%s\"" % D4 not in b.decode("utf-8"): err("%s : espace de noms xmlns:d4 absent (template.xlf)" % p)
    # template.xlf du composant : mêmes ingrédients (si le dépôt est donné)
    if comp:
        t = open(os.path.join(comp, "Resources", "template.xlf"), encoding="utf-8").read()
        for needle in ('version="1.0"', 'xmlns:d4="http://www.4d.com/d4-ns"', 'datatype="x-STR#"', 'original="Undefined"', "<header>", '<prop-group name="4DPop XLIFF Pro">', "<body>"):
            if needle not in t: err("template.xlf du composant : %r introuvable (le script ne reflète plus le composant)" % needle)
            else: note("template.xlf du composant contient %s" % needle)
    print("langues :", ", ".join(langs), "· référence :", ref, "· familles :", ", ".join(sorted(files)), "· unités lues :", total_units)
    for n in notes: print("  note :", n)
    if errors:
        print("%d ERREUR(S) :" % len(errors)); [print("  -", e) for e in errors]; sys.exit(1)
    print("Compatible avec le format lu par XLIFF Pro (validation statique : le composant n'est pas exécuté).")

if __name__ == "__main__":
    main()
