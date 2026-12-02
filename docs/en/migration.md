# Migration guide: original AJUI_Alignment → 1.0.0 (rewrite on AJUI_flex)

[← README](../../README.md) · [Français](../fr/migration.md)

## What stays the same

- The public entry point: the shared method `AJUI_Flexbox_apply($flexbox : Object)`, called on `On Resize`.
- The definition format (`4D_Flex_Alignment_PROTO.json`, `Resources/test1.json`): `id`, `display`, `direction`,
  `wrap`, `justifyContent`, `padding*`, `items` (recursive) with `width`, `height`, `min*`, `max*`, `margin*`,
  `order`.
- `display` other than `"flex"`: nothing happens.
- The `itemsReady` flag: `False` (or missing) = measure the objects again.
- The historical defaults (see the README): min = best size, max = suggested size, equal grow/shrink,
  no grow/shrink when wrapping, `order` rule, cross axis not stretched.
- The test form `flexboxFormTest` and `launch_flexboxFormTest`.

## What changes (breaking)

| # | Change | What to do |
|---|---|---|
| 1 | **Requires 4D v21 and the AJUI_flex component.** The original was a 4D 18.x project (`compatibilityVersion` 1840). | Install AJUI_flex, declare both in `dependencies.json`. |
| 2 | **The definition is no longer enriched with computed values.** The original wrote into your object: `coord`, `paddingLeft/Top/Right/Bottom`, `maxLineWidth`, `maxLineHeight`, `totalWidth`, `totalHeight`, `itemsMinimumWidth/Height`, `itemsMaximumWidth/Height`, `wrapIsActive`, and on each item `x`, `y`, `right`, `bottom`, `suggestedWidth/Height`, `bestWidth/Height`, `line`, default `min*`/`max*`/`margin*`. Only `itemsReady` and `_alignment` are written now. | If you read those values, use the rects returned by `cs.alignment.Alignment.apply()` (`id`, `left`, `top`, `width`, `height`; parents before children). |
| 3 | **Errors are no longer silenced.** The original called `ON ERR CALL("error_handler")` (an empty method) in the calling process, which also hid the host's own errors afterwards. | Nothing, unless you relied on it. |
| 4 | **Invisible objects are skipped** (like CSS `display: none`); an invisible nested container hides its whole subtree. The original laid them out. | Make them visible, or accept the gap closing. |
| 5 | **Edges are rounded to the pixel** (not sizes) when applied; computations stay real. | None. |
| 6 | **`alignItems` and `alignContent` now work** (the original read them nowhere in the shared path). Default stays `flex-start`, not CSS `stretch`. A definition that already contained these keys (the PROTO file lists them) now changes. | Remove or adjust them. |
| 7 | **Wrapped lines with different `marginLeft` and `marginRight`** are placed correctly. The original advanced the next item by `marginLeft` instead of `marginRight` after a wrap (see `tests/legacy_ref.py`). With equal margins results are identical. | None. |
| 8 | **Nested containers**: an item is a nested container if `display` is `"flex"` and `items` is not empty (same rule as before). Its own size comes from `width`/`height`/`min*`/`max*`/best size like any item, but its cross size is never below its suggested size, and its content is laid out in the same pass instead of by a recursive `AJUI_Flexbox_apply` call. | None. |
| 9 | **No `container id` = whole window** (not supported by the original). | None. |
| 10 | **Removed internal methods** (never shared, so not callable from a host): `AJUI_Flexbox_prepareItems`, `_direction`, `_orderItems`, `_setItemRightBottom`, all `fb_*`, `flexbox_draw` (already marked deprecated), `error_handler`, `zz_test`, `zz_template_newMethod`, `_NOTES` (moved to `docs/legacy-notes.md`). | None. |
| 11 | **Typos fixed in `4D_Flex_Alignment_PROTO.json`** (`heigh`, `maxHeigh`, `minHeigh`). The code never read the misspelled keys. | Use `height`, `maxHeight`, `minHeight`. |

## New

`cs.alignment.Alignment` (`new`, `apply`, `refresh`, `item`), and the optional properties `gap`, `rowGap`,
`columnGap`, `alignItems`, `alignContent`, `distribution` (container) and `grow`, `shrink`, `basis`,
`alignSelf`, `margin: "auto"` / `{top; right; bottom; left}` (item). `margin: "auto"` pushes an object to the
other side of the free space; when `margin` is an object or `"auto"`, `marginLeft/Top/Right/Bottom` are ignored
for that item.

## What was verified, and what was not

Verified (outside 4D, `tests/run_tests.py`, against a transcription of the original code): default values,
ordering, `nowrap` grow/shrink (row and column), `wrap` in row, 400 random cases each.

**Not verified:** anything in 4D itself; `justifyContent` values, `*-reverse` directions, `wrap-reverse`,
`alignItems`/`alignContent`/gap (covered by AJUI_flex's Chrome-measured fixture, not by a comparison with the
original); nested containers against the original; overflow cases (items wider than the container with
`center` / `flex-end`), where CSS lets items overflow on both sides and the original has its own guards.
