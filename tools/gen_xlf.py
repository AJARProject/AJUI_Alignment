"""Génère AJUI_Alignment/Resources/<langue>.lproj/FlexDemo.xlf (catalogue tools/flexdemo_strings.py) et FlexGuide.xlf (catalogue
tools/flexguide_strings.py) pour chaque langue. Les fonctions groups() / render() prennent le catalogue en paramètre (FlexDemo par défaut).
Format : celui que lit/écrit 4D et le composant 4DPop XLIFF Pro (XLIFF « 1.0 » avec l'espace de noms d4, <file datatype="x-STR#">,
<body> > <group resname> > <trans-unit id resname> > <source>/<target>). Le français est la langue de référence : son fichier a
target-language = source-language et target = source. Les id sont numériques (1..N dans l'ordre du document), uniques dans le fichier et IDENTIQUES dans toutes les
langues. Usage : python3 tools/gen_xlf.py   (puis python3 tools/check_xlf.py)"""
import os, sys
from xml.sax.saxutils import escape
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flexdemo_strings as S
import flexguide_strings as G
CATALOGS = [("FlexDemo.xlf", S), ("FlexGuide.xlf", G)]   # (fichier, catalogue)

RES = os.path.join(HERE, "..", "AJUI_Alignment", "Resources")

def groups(S=S):
    """[(nom du groupe, [(id, clé)])] : un groupe réunit ses unités ; les id sont 1..N dans l'ORDRE DU DOCUMENT, comme le
    fait XliffFolder.renumberIds() de XLIFF Pro (donc une maintenance par le composant ne change rien aux id)."""
    tab = S.table()
    order, keys = [], {}
    for key in tab:
        g = tab[key]["group"]
        if g not in keys:
            keys[g] = []
            order.append(g)
        keys[g].append(key)
    out, n = [], 0
    for g in order:
        units = []
        for key in keys[g]:
            n += 1
            units.append((n, key))
        out.append((g, units))
    return out

def render(lang, S=S):
    tab = S.table()
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
           '<xliff xmlns:d4="http://www.4d.com/d4-ns" version="1.0">',
           '  <file datatype="x-STR#" original="Undefined" source-language="%s" target-language="%s">' % (S.REFERENCE, lang),
           '    <header>',
           '      <prop-group name="AJUI_Alignment tools/gen_xlf.py">',
           '        <prop prop-type="version">1.0</prop>',
           '      </prop-group>',
           '    </header>',
           '    <body>']
    for g, units in groups(S):
        out.append('      <group resname="%s">' % escape(g))
        for n, key in units:
            out.append('        <trans-unit id="%d" resname="%s">' % (n, escape(key)))
            out.append('          <source>%s</source>' % escape(tab[key][S.REFERENCE]))
            out.append('          <target>%s</target>' % escape(tab[key][lang]))
            out.append('        </trans-unit>')
        out.append('      </group>')
    out += ['    </body>', '  </file>', '</xliff>', '']
    return "\n".join(out)

def main():
    for FILE, C in CATALOGS:
        for lang in C.LANGS:
            d = os.path.join(RES, lang + ".lproj")
            os.makedirs(d, exist_ok=True)
            p = os.path.join(d, FILE)
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(render(lang, C))
            print("écrit", os.path.relpath(p, os.path.join(HERE, "..")))

if __name__ == "__main__":
    main()
