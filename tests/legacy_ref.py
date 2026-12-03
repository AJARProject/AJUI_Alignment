"""Transcription Python de l'ancien moteur AJUI_Alignment (commit 17cddf5), limitée à ce qui est comparable :
résolution des valeurs par défaut (AJUI_Flexbox_prepareItems), tri (AJUI_Flexbox_orderItems), répartition
grow/shrink sans wrap (AJUI_Flexbox_direction + fb_wrap_nowrap) et coupure de lignes (fb_wrap_wrap, direction row).
C'est une TRANSCRIPTION lue à la main, pas l'exécution du code 4D d'origine : elle sert de référence de
comparaison, pas de preuve. Les écarts constatés sont décrits dans docs/*/migration.md."""

def prepare(item, best_w, best_h):
    """AJUI_Flexbox_prepareItems, une ligne par ligne du 4D (hors marges, traitées par l'appelant)."""
    g = item.get
    min_w = g("minWidth", best_w); min_h = g("minHeight", best_h)
    sw = g("width", min_w); sh = g("height", min_h)
    if sw < min_w: sw = min_w
    if sh < min_h: sh = min_h
    max_w = g("maxWidth", sw); max_h = g("maxHeight", sh)
    if max_w < min_w: max_w = min_w
    if max_h < min_h: max_h = min_h
    if sw > max_w: sw = max_w
    if sh > max_h: sh = max_h
    m = g("margin", 0)
    return dict(sw=sw, sh=sh, minw=min_w, minh=min_h, maxw=max_w, maxh=max_h,
                ml=g("marginLeft", m), mr=g("marginRight", m), mt=g("marginTop", m), mb=g("marginBottom", m))

def order_ids(items):
    """AJUI_Flexbox_orderItems : clé = order*10-1 si order défini, sinon (position+1)*10 ; tri stable."""
    keyed = [((it["order"] * 10 - 1) if "order" in it else (i + 1) * 10, i, it) for i, it in enumerate(items)]
    keyed.sort(key=lambda k: (k[0], k[1]))
    return [k[2] for k in keyed]

def nowrap(box, direction, items):
    """box = (x, y, w, h) intérieur (padding retiré). items : dicts de prepare(). Rend [(left, top, width, height)].
    direction : "row" ou "column" (les variantes reverse ne sont pas transcrites)."""
    x0, y0, W, H = box
    row = direction == "row"
    sz = "sw" if row else "sh"; mn = "minw" if row else "minh"; mx = "maxw" if row else "maxh"
    m1 = "ml" if row else "mt"; m2 = "mr" if row else "mb"
    main = W if row else H
    n = len(items)
    total = sum(i[sz] + i[m1] + i[m2] for i in items)
    imin = sum(i[mn] + i[m1] + i[m2] for i in items)
    imax = sum(i[mx] + i[m1] + i[m2] for i in items)
    orig = [i[sz] for i in items]
    done = [None] * n
    to_remove = total - main
    left_ct = n
    sizes = [0.0] * n; pos = [0.0] * n
    while True:
        per = to_remove / left_ct
        delta = x0 if row else y0
        recalc = False
        for k, it in enumerate(items):
            if main < imin: new = it[mn]
            elif main > imax: new = it[mx]
            else:
                new = orig[k] - per
                if new < it[mn] or new > it[mx]:
                    if done[k] is None:
                        new = it[mn] if new < it[mn] else it[mx]
                        done[k] = (new, orig[k] - new); recalc = True
                    else:
                        new = done[k][0]
            sizes[k] = new
            pos[k] = delta + it[m1]
            delta += new + it[m1] + it[m2]
        to_remove = total - main - sum(d[1] for d in done if d)
        left_ct = sum(1 for d in done if d is None)
        if not recalc or left_ct == 0: break
    out = []
    for k, it in enumerate(items):
        if row: out.append((pos[k], y0 + it["mt"], sizes[k], it["sh"]))
        else: out.append((x0 + it["ml"], pos[k], it["sw"], sizes[k]))
    return out

def wrap_row(box, items):
    """fb_wrap_wrap, branche direction=row par défaut, après le placement séquentiel de AJUI_Flexbox_direction."""
    x0, y0, W, H = box
    right_lim = x0 + W
    # placement initial (AJUI_Flexbox_direction, row)
    c = []; d = x0
    for it in items:
        d += it["ml"]
        c.append(dict(x=d, y=y0 + it["mt"], sw=it["sw"], sh=it["sh"], ml=it["ml"], mr=it["mr"], mt=it["mt"], mb=it["mb"]))
        d += it["sw"] + it["mr"]
    for k in c: k["right"] = k["x"] + k["sw"]; k["bottom"] = k["y"] + k["sh"]
    if not c: return []
    dtw = c[0]["sw"] + c[0]["mr"] + c[0]["ml"]
    dth = c[0]["sh"] + c[0]["mt"] + c[0]["mb"]
    dx = dy = dw = dh = 0
    at_least = False
    for k in c[1:]:
        if at_least:
            k["x"] = dx + k["ml"]; k["y"] = dy + k["mt"]
            k["right"] = k["x"] + k["sw"]; k["bottom"] = k["y"] + k["sh"]
            dx = k["x"] + k["sw"] + k["ml"]          # sic : marginLeft (et non marginRight) dans l'original
        wrap = (k["right"] + k["mr"]) > right_lim
        if wrap:
            k["x"] = x0 + k["ml"]; k["y"] = y0 + k["mt"] + dth
            k["right"] = k["x"] + k["sw"]; k["bottom"] = k["y"] + k["sh"]
            dx = k["right"] + k["mr"]; dy = y0 + dth
            dw += k["sw"] + k["mr"] + k["ml"]; dh = dth
            dth += k["sh"] + k["mt"] + k["mb"]
            at_least = True
        else:
            if (k["sh"] + k["mt"] + k["mb"]) + dh > dth: dth = (k["sh"] + k["mt"] + k["mb"]) + dh
        k["right"] = k["x"] + k["sw"]; k["bottom"] = k["y"] + k["sh"]
    return [(k["x"], k["y"], k["sw"], k["sh"]) for k in c]
