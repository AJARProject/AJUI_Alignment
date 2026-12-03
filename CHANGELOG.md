# Changelog

## 1.0.0 — 2026-12-02 (proposed version number)

Rewrite on top of [AJUI_flex](https://github.com/minzirillo/AJUI_flex). See
[the migration guide](docs/en/migration.md) for the breaking changes.

Added
- Réglage de la structure : option « Exécuter la méthode Sur événement base hôte des composants » activée (`execute_host_database_event`), pour la barre 4DPop avec l'icône XLIFF Pro.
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
- FlexDemo is translated into French (reference), English, Italian, German and Spanish: 104 strings in `Resources/<lang>.lproj/FlexDemo.xlf` (XLIFF as written by 4D / XLIFF Pro, `xliff version="1.0"`). Form texts, help tips, window title and the "Démo" menu titles use `:xliff:key` references; strings built by the code (axis / gap / padding legends, slider labels, the 9 preset names, `margin auto` values) use `Localized string` through `FlexDemoState._t`. CSS property names / values and engine values are not translated. New "Langue" menu (`FlexDemo_language`: `SET DATABASE LOCALIZATION(code; *)` then reopens FlexDemo).
- `tools/flexdemo_strings.py` (catalogue), `tools/gen_xlf.py`, `tools/check_xlf.py` (keys, empty targets, placeholders, 31-character window title, length estimate per language), `tools/check_xliffpro.py` (static compatibility with the 4DPop XLIFF Pro parser). `tests/run_flexdemo_tests.py` emulates `Localized string` on the real `.xlf` and checks the 5 languages.
- `dependencies.json`: development dependency `4DPop XLIFF Pro` (`vdelachaux/4DPop-XLIFF-Pro`, version 21.0.1, MIT) to open and edit the `.xlf`; remove it before shipping the component. Not loaded or tested in 4D.
- FlexDemo layout: the three buttons under "ITEMS" and the "Affichage" checkbox are wider (longer German / Italian / Spanish texts); one more control (language menu) in the left column, all controls still fit in the minimum window height (660).
- FlexDemo can open the 4DPop XLIFF Pro editor: menu Démo > « Ouvrir XLIFF Pro », and a safe startup hook `FlexDemo_xliffPro(True)` in `onStartup` (no-op unless `$autoOpenAtStartup` is set to True in that method; no-op if the component is missing or if AJUI_Alignment is loaded as a component). The host calls the component's only shared method `_4DPopXliff`, then `.call(Null; "editor")` — the same entry 4DPop uses. Automatic opening of the editor is off by default so it does not compete with the FlexDemo window.

Changed
- `AJUI_Flexbox_apply` keeps its signature and definition format; it is now a thin wrapper.
- Project converted to 4D v21 (`compatibilityVersion` 2000), typed `#DECLARE` / `var` / classes instead of
  `C_OBJECT` / `$1`.

Removed
- The hand-written engine and its helper methods; `ON ERR CALL` in the caller process; computed values written
  into the definition.

Fixed
- FlexDemo could still not shrink in width after the opening-size fix (1250 × 720, min 900 × 660): visible demo-zone objects (`lbl_ax*`, `hlp_legend`, `fd_axMainLine`, `fd_arrMain`, `fd_padRect`) had a right edge at 1230–1240 with `sizingX` fixed or omitted, and `rightMargin` / `bottomMargin` made 4D compute form limits from all objects (Automatic Size + margins = 1250, the opening width). Height already worked (`lbl_*Json` are `move` vertically; left-column objects end at 658, under `windowMinHeight` 660). Demo-zone objects now use `grow` / `move`; margins are omitted (Set Size only). Encoded in `tools/check_flexdemo_form.py` and `tests/run_flexdemo_tests.py` (section 9). Real window resize not run in 4D.
- Wrapped lines with different left and right margins (the original advanced by `marginLeft` twice).
- Typos in `4D_Flex_Alignment_PROTO.json` (`heigh`, `maxHeigh`, `minHeigh`).

Not verified
- Nothing has been run in 4D (neither this component nor AJUI_flex 0.2.0).

## Before 1.0.0

Development version by AJAR (not versioned): `justifyContent`, `wrap`, `direction`, margins, padding, min/max
sizes, nesting. `alignItems`, `alignContent` and `display: absolute` were not implemented.
