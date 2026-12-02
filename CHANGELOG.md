# Changelog

## 1.0.0 — 2026-12-02 (proposed version number)

Rewrite on top of [AJUI_flex](https://github.com/minzirillo/AJUI_flex). See
[the migration guide](docs/en/migration.md) for the breaking changes.

Added
- `cs.alignment.Alignment` (`new`, `apply`, `refresh`, `item`) and `cs.AlignmentModel` (pure translation).
- Optional properties: `gap`, `rowGap`, `columnGap`, `alignItems`, `alignContent`, `distribution` (container);
  `grow`, `shrink`, `basis`, `alignSelf`, `margin: "auto"` or object (item).
- Missing features of the original table now work through AJUI_flex: `alignItems`, `alignContent`,
  `row-reverse` / `column-reverse` / `wrap-reverse` handled by the engine.
- `dependencies.json` (AJUI_flex), class store namespace `alignment`.
- `tests/run_tests.py` (mini4d, vs a transcription of the original engine), `AlignmentTests_run` (4D, not yet run).
- Hardened `.gitignore`.
- `FlexDemo`: interactive demo form (auto-started by the On Startup database method, menu "Démo" declared in `menus.json` (Menu Bar #1, visible in Application mode / Test Application) + entry in "Fichier", `FlexDemo_menuBar` = `SET MENU BAR(1)` also on form On Load, "Ouvrir une autre fenêtre FlexDemo" button with shortcut) for AJUI_flex (`Forms/FlexDemo`, shared method `FlexDemo`, class `cs.FlexDemoState`), docs in `docs/fr/flexdemo.md`, `tests/run_flexdemo_tests.py` (mini4d), `tools/gen_flexdemo_form.py`, `tools/check_flexdemo_form.py`. Not run in 4D yet.
- FlexDemo: `minHeight` / `maxHeight` (px), `width` / `height` as `"NN%"`, and `padding` as `"NN%"` (of the container width) — all supported by AJUI_flex (`FlexEngine` l. 21, 84, 216-220, 730) — with new controls (`minH`, `maxH`, `width en %`, `height en %`, `padding en %`), min/max annotation lines, pure functions `limits`, `clampHeight`, `limitLines`, `resolvePercent`, `effectivePadding($cw)`, preset 9, and tests (section 10, edge cases min > max, > 100 %, zero-size container). Unsupported properties are listed in `docs/fr/flexdemo.md`. Not run in 4D yet.
- FlexDemo window can now be reduced as well as enlarged: opening size 1250 × 720 (was 1410 × 790), `windowMinWidth`/`windowMinHeight` 900 × 660 (was 1050 × 700), explicit `windowMaxWidth`/`windowMaxHeight`, window opened centred at the top; control panels fixed, demo container grow/grow. Checked by `tools/check_flexdemo_form.py` and `tests/run_flexdemo_tests.py` (section 9); not run in 4D.

Changed
- `AJUI_Flexbox_apply` keeps its signature and definition format; it is now a thin wrapper.
- Project converted to 4D v21 (`compatibilityVersion` 2000), typed `#DECLARE` / `var` / classes instead of
  `C_OBJECT` / `$1`.

Removed
- The hand-written engine and its helper methods; `ON ERR CALL` in the caller process; computed values written
  into the definition.

Fixed
- Wrapped lines with different left and right margins (the original advanced by `marginLeft` twice).
- Typos in `4D_Flex_Alignment_PROTO.json` (`heigh`, `maxHeigh`, `minHeigh`).

Not verified
- Nothing has been run in 4D (neither this component nor AJUI_flex 0.2.0).

## Before 1.0.0

Development version by AJAR (not versioned): `justifyContent`, `wrap`, `direction`, margins, padding, min/max
sizes, nesting. `alignItems`, `alignContent` and `display: absolute` were not implemented.
