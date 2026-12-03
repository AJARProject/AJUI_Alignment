# Reducing the footprint of the AJUI_Alignment component

[← README](../../README.md) · [Français](../fr/reduire-empreinte.md)

This guide lists ways to reduce the size of the AJUI_Alignment component once it is compiled and built, for those who are interested. **None of these options is implemented in this repository**: the project stays as it is (demo, forms and resources included). The gains quoted are **estimates** computed from file sizes, **not measurements made in 4D**; section 4 explains how to measure.

## 1. What AJUI_Alignment is made of

| Block | Content | Size |
|---|---|---|
| Minimal runtime | classes `Alignment` (4,022 B) and `AlignmentModel` (7,864 B), shared method `AJUI_Flexbox_apply` (1,545 B) | **13,431 B, 325 l.** |
| Project files | `AJUI_Alignment.4DProject`, `catalog.4DCatalog`, `settings.4DSettings` (namespace `alignment`), `folders.json`, `dependencies.json` | about 1.6 KB |
| Demo and tests | classes `FlexDemoState` (31,400 B) and `FlexGuideState` (21,880 B); forms `FlexDemo` (44,702 B), `FlexGuide` (10,344 B), `flexboxFormTest` (82 files, 48,742 B), `zz_test`; `menus.json`; `DatabaseMethods/onStartup`; about twenty methods (`FlexDemo*`, `FlexGuide*`, `AlignmentTests_*`, `launch_flexboxFormTest`…) | **189,061 B, 6,964 l.** (112 files) |
| `Resources/` | 5 × `FlexDemo.xlf` (112,523 B), 5 × `FlexGuide.xlf` (96,903 B), `test1.json` (1,318 B) | **210,744 B** |
| Outside the project (never in a build) | `tools/` 139,760 B, `tests/` 100,507 B, `docs/` 70,080 B, `tests_html/` | — |

`AJUI_Alignment/Project/` total: 120 files, 204,055 B, 7,347 lines.

Shared methods: `AJUI_Flexbox_apply` (the historical API, to keep), `AlignmentTests_run`, `FlexDemo`, `FlexDemo_menuBar`,
`FlexGuide`. The real API is `AJUI_Flexbox_apply` and `cs.alignment.Alignment` (namespace `alignment`).
The runtime calls `cs.flex.FlexLayout`: AJUI_flex is a **dependency** (`dependencies.json`) and is not included in
this component (see section 2). `onStartup` starts the demo; 4D does not run it when the project is loaded as a component
(`docs/Extensions/develop-components.md`: only On Web Connection, On Web Authentication and On Host Database Event can be used).

"Minimal runtime" means what a host needs to use the component; "demo" means what is only useful to show or test it.

## 2. What the 4D v21 documentation says (and what it does not)

Paths refer to the 4D v21 documentation available in the working environment (`docs/` folder).

**What it says**

- **Content of a compiled component** (`docs/Desktop/building.md`, § "Build component"): the folder `<destination>/Components/<Name>.4dbase/Contents/` holds the `.4DZ` (the compiled structure), a `Resources` folder ("any associated Resources are automatically copied into this folder") and an `Info.plist`. § "Build compiled structure" describes the `.4DZ` as "essentially a zipped (packed) version of the project folder".
- **What the host sees** (`docs/Extensions/develop-components.md`, § "Protection of components: compilation"): for a compiled component, only the shared methods, classes and functions are visible; "the other project methods of the matrix project will never appear". They are hidden, but the doc does not say they are removed from the `.4DZ`.
- **Sharing methods** (§ "Sharing of project methods"): a method can only be called by the host if "Shared by components and host project" is checked (`shared` attribute).
- **Sharing classes** (§ "Sharing of classes"): classes are only exposed if a namespace is declared. A class or function prefixed with `_` is "hidden": it no longer shows in code completion but can still be used by name. It is therefore not a way to reduce size.
- **Forms** (§ "Use of forms"): only project forms can be used; "inside a component, referencing a host project form using `DIALOG` or `Open form window` will throw an error": a form called by the component must belong to the component. Conversely, a host opens its own forms without difficulty, and they can use the component's classes.
- **No sub-components.** "a component cannot use "sub-components" itself" (`docs/Extensions/develop-components.md`, § Basics) and, at build time, "Any other components and/or plugins folders are not copied (a component cannot use plug-ins or other components)" (`docs/Desktop/building.md`, § Build component). **A compiled AJUI_Alignment therefore cannot embed AJUI_flex**: the host project must declare both components in its own `dependencies.json`. AJUI_Alignment's `dependencies.json` only takes effect when AJUI_Alignment is opened as a project (development).
- **Dependencies** (`docs/Project/components.md`): a local component declared in `dependencies.json` is looked up at the same level as the project folder (§ "Local components"); elsewhere, `environment4d.json` gives a relative path (relative to that file) or an absolute one (§ "Customizing component paths", "Relative paths vs absolute paths"). For GitHub, the release is a ZIP archive that the maintainer assembles (§ "Configuring the GitHub repository"): its content is entirely under your control.
- **Component / host detection**: `Structure file` compared with `Structure file(*)` (`docs/commands-legacy/structure-file.md`, example 2: "True if method is called from a component"); `COMPONENT LIST` (`docs/commands-legacy/component-list.md`); `Is compiled mode` (`docs/commands-legacy/is-compiled-mode.md`) only tells compiled from interpreted.
- **Code completion file**: with the option "Generate syntax file for code completion when compiled" (`docs/settings/general.md`) and a declared namespace, a JSON file is created in `Resources/en.lproj` (`docs/Extensions/develop-components.md`, § "Code completion for compiled components"). It is therefore added to the component's Resources.

**What it does not say**

- **No native mechanism to exclude forms, methods or files from `Resources/`** when building a component is described in the embedded documentation. `docs/Desktop/building.md` only offers "Build compiled structure", "Include related folders" (compiled structure) and "Build component".
- **No preprocessor**: the documentation describes no conditional compilation. The "compiler directives" it mentions (`docs/Concepts/interpreted.md`) are for variable typing.
- **Effect of compilation on size** of forms and Resources: not quantified. The only hint: Resources are copied as-is next to the `.4DZ`.
- **`buildApp.4DSettings`**: the embedded doc refers (`docs/Desktop/building.md`, § "buildApp.4DSettings"; `docs/commands-legacy/build-application.md`) to the external page "4D XML Keys BuildApplication" (doc.4d.com). **That page could not be consulted** for this guide, so it cannot be claimed that no exclusion key exists. Check it before concluding.
- **Build4D** (`https://github.com/4d-depot/Build4D`, mentioned in `docs/Desktop/building.md`): its page could not be read (empty content); its possible exclusion options are unknown.

## 3. Options

They can be combined (A then B, for example). All aim at the same goal: the built component should only contain aJUI_Alignment's minimal runtime (`Classes/Alignment.4dm`, `Classes/AlignmentModel.4dm`, `Methods/AJUI_Flexbox_apply.4dm`, plus `AJUI_Alignment.4DProject`, `catalog.4DCatalog`, `settings.4DSettings`, `dependencies.json`).

### Option A: no equivalent for AJUI_Alignment

There is no large isolated file in `Resources/`: the 210,744 B are `FlexDemo.xlf` and `FlexGuide.xlf` files referenced by the demo forms (`:xliff:`), plus `test1.json` (1,318 B). Taking them out alone would break the demo forms: that falls under option B. (In AJUI_flex, option A concerns a 4.47 MB fixture; see its "Reducing the footprint" guide.)

### Option B: a separate demo host project

- **Principle**: the component only contains the runtime; the demo, its forms, the `.xlf` files and the tests live in a **second 4D project** (a host) that depends on the component. The component then ships nothing of the demo, without any specific build key, and the demo stays complete when the host is launched on its own. The host's forms use the component's classes through its namespace (`docs/Extensions/develop-components.md`, § "Sharing of classes"; "Use of forms").
- **Audience**: maintainers who want a lasting separation without relying on a build feature.
- **Steps**
  1. Create a demo host 4D project, for example `AJUI_Alignment_demo/` (neighbouring repository or `demo/` folder).
  2. Move into it: the forms `FlexDemo`, `FlexGuide`, `flexboxFormTest`, `zz_test`; the classes `FlexDemoState` and `FlexGuideState`; `menus.json`; `DatabaseMethods/onStartup`; the methods `FlexDemo*`, `FlexGuide*`, `AlignmentTests_*`, `launch_flexboxFormTest`, `zz_testUpdateGUI_Info`; all `.xlf` files and `test1.json`; the style sheets if those forms use them.
  3. In the demo project, declare **both components** in `Project/Sources/dependencies.json`: `{"dependencies": {"AJUI_Alignment": {}, "AJUI_flex": {}}}` (and, to work on the translations, `4DPop XLIFF Pro` as today). They are looked up at the same level as the project (`docs/Project/components.md`, § "Local components") or through `environment4d.json` (relative paths). Since AJUI_Alignment cannot embed AJUI_flex (no sub-components), both are declared on the host side.
  4. In `AJUI_Alignment`, remove `4DPop XLIFF Pro` from `dependencies.json` (a development dependency already flagged in the CHANGELOG) and keep `AJUI_flex`.
  5. Update the paths in `tests/` and `tools/`: `run_flexdemo_tests.py`, `run_flexguide_tests.py`, `run_tests.py`, `check_*.py`, `gen_*.py` point to `AJUI_Alignment/Project/Sources/...` and `AJUI_Alignment/Resources/...`.
  6. Update `README*` and `docs/fr/flexdemo.md`, `docs/fr/flexguide.md`: `FlexDemo` and `FlexGuide` are no longer shared methods of the component.
- **Estimated gain** (sum of file sizes, **an estimate, not a 4D measurement**): `AJUI_Alignment/Project/` from 204,055 B to about 15 KB (−93 %); `Resources/` from 210,744 B to 0 (−100 %).
- **Risks**: `FlexDemo`, `FlexDemo_menuBar`, `FlexGuide` and `AlignmentTests_run` stop being shared by the component (API change, to flag). `AJUI_Flexbox_apply` and `cs.alignment.Alignment` must stay in the component. Tool and test paths need rewriting. The language preference (`AJUI_Alignment/FlexGuide.json`) and `SET DATABASE LOCALIZATION` then apply to the demo host database.
- **Testable outside 4D**: the mini4d suites and the checkers once paths are fixed. **Not testable without 4D**: loading the component from the demo project (`dependencies.json` / `environment4d.json`), opening the moved forms, `Localized string` in the host.

### Option C: whitelist build script

- **Principle**: since the embedded documentation describes no exclusion at build time, a small script (for example `tools/build_lean.py`, to be written) copies **only** the listed files into an output folder; that folder is then opened in 4D and compiled (`docs/Desktop/building.md`, § "Build component") or zipped for a GitHub release (`docs/Project/components.md`, § "Configuring the GitHub repository"). The repository keeps its current layout.
- **Audience**: maintainers who want to keep a single source project, or who publish through GitHub releases.
- **Steps**
  1. Write the script: Whitelist: `AJUI_Alignment/Project/AJUI_Alignment.4DProject`, `catalog.4DCatalog`, `settings.4DSettings`, `Classes/Alignment.4dm`, `Classes/AlignmentModel.4dm`, `Methods/AJUI_Flexbox_apply.4dm`, and a `dependencies.json` reduced to `AJUI_flex` (without `4DPop XLIFF Pro`). Neither `menus.json` nor `onStartup`.
  2. Add a check to it: a Python test that checks no reference to `FlexDemo`, `FlexGuide`, `AlignmentTests` or `menus` remains in the copied files.
  3. Run the script, open the produced folder in 4D, compile and build the component (section 4 below), or zip the folder for the release.
  4. Document the command in the README (publishing step).
- **Estimated gain** (**an estimate, not a 4D measurement**): same effect on the shipped component as option B (`Project/` of about 15 KB, empty `Resources/`).
- **Risks**: the shipped project is a derived copy: it must be regenerated after every change; the mini4d tests do not run it, they work on the full project; if the whitelist forgets a file (for example `FlexLayout_formObjects` for AJUI_flex), the component fails to compile or to run.
- **Testable outside 4D**: the list of copied files and the absence of demo references. **Not testable without 4D**: compiling and loading the generated component.
- Variant: if the external page "4D XML Keys BuildApplication" or Build4D offers an exclusion (see section 2, unverified), it would replace the script.

### Option D: runtime guards (complement)

- **Principle**: do not start the demo when the code runs as a component, with `Structure file#Structure file(*)` (`docs/commands-legacy/structure-file.md`, example 2) or by testing for the component with `COMPONENT LIST` (`docs/commands-legacy/component-list.md`).
- **Audience**: those who keep the demo inside the component and only want to avoid side effects (automatic start, menus).
- **Steps**: at the top of the start-up methods, return immediately if `Structure file#Structure file(*)` is true.
- **Estimated gain**: **none** on size (the code stays in the `.4DZ`).
- **Risks**: a false sense of optimisation. In AJUI_Alignment, `onStartup` is not run inside a component anyway (see section 1).
- **Testable outside 4D**: no (structure commands are not emulated by mini4d). **Not testable without 4D**: the result of `Structure file` in a host and in a component.

## 4. Measuring the real size

The figures above are sums of source file sizes. To get the real size of a variant:

1. In 4D, open the component project (or the copy produced by option C) and compile it (`docs/Project/compiler.md`).
2. In the application builder (`docs/Desktop/building.md`), "Compiled structure" tab: check **Build component**, name the component, pick the destination folder. The `BUILD APPLICATION` command (`docs/commands-legacy/build-application.md`) can do it by code with a `buildApp.4DSettings` file.
3. In `<destination>/Components/AJUI_Alignment.4dbase/Contents/`, note the size of the **`AJUI_Alignment.4DZ`** file, of the **`Resources/`** folder (including the code completion file, if any, in `Resources/en.lproj`, section 2), and of `Info.plist`.
4. Repeat for each variant (current state, option A, B, C) and compare the `.4DZ` + `Resources/` total.
5. Write the measured values here, replacing the estimates.

Measured values depend on the 4D version, on the `.4dz` compression mode (`UseStandardZipFormat`, `docs/Desktop/building.md`) and on the platform: record them with the 4D version used.

## 5. Sources and limits

- Figures: sizes and line counts of the repository files at the time of writing (branch `feat/flexguide-language-memory`), without compilation.
- Embedded 4D v21 documentation: paths cited section by section above.
- Not consulted: the external page **"4D XML Keys BuildApplication"** (doc.4d.com) and the content of **Build4D**. A file exclusion key may exist there.
- Nothing in this guide was run in 4D. None of the options is implemented in this repository.
