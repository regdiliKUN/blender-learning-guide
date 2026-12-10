[简体中文](README.md) | **English** | [日本語](README.ja.md)

# Blender Learning Guide

An add-on that helps Chinese-speaking users learn Blender's common features. The current knowledge base has 93 entries covering basic operations, mesh editing, sculpting, modifiers, objects and data, view and selection, materials and rendering, animation and rigging.

> **Note:** the knowledge base and panel are written in **Chinese** — this add-on is aimed at Chinese-speaking learners. Search also accepts English UI names (e.g. "loop cut", "Subdivision Surface").

The project borrows the idea of Chinese feature explanations from the ZBrush Learning Guide and re-implements it for Blender's UI and Python API. Version **0.1.5**; minimum target **Blender 3.6**. 0.1.5 passed real RNA tests and two enable/disable rounds of ZIP installation in Blender 3.6.20, 4.2.9 LTS and 5.2.2 LTS; the UI (sidebar panel, search, hover, pop-ups, Ctrl+F1, right-click explanation) was tested in 5.2.2. See [VALIDATION.md](VALIDATION.md) for detailed evidence and scope.

## Usage

1. Open Blender's **3D Viewport**, press `N` to open the right sidebar and switch to the **学习指南** (Learning Guide) tab.
2. Hover over **a feature button inside the Learning Guide panel** to see a summary; click it to open a detailed explanation with purpose, steps and caveats. Hover tooltips require tooltips to be enabled in Blender's Preferences.
3. Type keywords from the name, summary or steps in the search box, e.g. "倒角" (bevel), "遮罩" (mask), "关键帧" (keyframe); English UI names such as "loop cut" or "Subdivision Surface" work too. When not searching, categories are collapsed by default; click a category title to expand it, or filter with the "Category" drop-down.
4. Right-click a native Blender button or property that supports the context menu and choose **说明此控件** (Explain this control). The add-on matches the knowledge base first; if there is no match it shows the control's built-in description plus general tips. The language of built-in descriptions depends on Blender's own translation settings.

The hover tooltips only apply to this add-on's panel buttons. Native Blender controls can be looked up in two ways:

- **Properties and command buttons** (number fields, checkboxes, drop-downs, and buttons in panels and headers, such as zoom, play, or the shape key "+"): point at it and press **Ctrl+F1** to pop up the explanation directly. The add-on borrows Blender's own "Copy Python Command" to read which operator the button runs, then immediately restores the clipboard text; the operator is not executed.
- **Commands in drop-down menus** (such as Shade Smooth in the Object menu): while a menu is open Blender doesn't pass Ctrl+F1 to the add-on, so right-click the menu item and choose **说明此控件**.

The add-on does not replace Blender's native tooltips.

Shortcut examples in the knowledge base refer to Blender's default keymap; the Industry Compatible keymap, custom keymaps, modes, editors and Blender versions may change keys and available features — check against your current UI. The add-on only registers Ctrl+F1 in the "User Interface" keymap (unused in the default keymap) and it does not work in the 3D Viewport main region; you can change or disable it in **Preferences > Keymap** by searching for "说明鼠标下的控件" (Explain control under mouse).

## Installation

Download **[`blender-learning-guide-0.1.5.zip`](https://github.com/regdiliKUN/blender-learning-guide/releases/download/v0.1.5/blender-learning-guide-0.1.5.zip)** from the [v0.1.5 release page](https://github.com/regdiliKUN/blender-learning-guide/releases/tag/v0.1.5). It is a legacy add-on package: the ZIP's top level is `blender_learning_guide/`, with its `__init__.py` as the entry point; there is no `blender_manifest.toml`, so it is not an Extensions-platform package. No extra Python or install script is needed.

Please use the released add-on ZIP. The **Source code (zip)** that GitHub generates automatically is a source snapshot whose folder layout may not be suitable for direct installation.

### Blender 3.6–4.1

1. Open **Edit > Preferences > Add-ons** and click **Install…**.
2. Choose `blender-learning-guide-0.1.5.zip`.
3. Tick **Blender Learning Guide（中文学习指南）** to enable it.
4. Back in the 3D Viewport, press `N` and open the "学习指南" tab.

### Blender 4.2 and later

Open **Edit > Preferences > Add-ons**, choose **Install from Disk** from the menu, select the same ZIP, then enable the add-on. Exact menu location and wording may vary between versions.

Official instructions: [Blender Manual — Installing Legacy Add-ons](https://docs.blender.org/manual/en/latest/editors/preferences/addons.html#installing-legacy-add-ons).

### Update and uninstall

Before updating, disable and remove the old version in Preferences, then install the new ZIP; restart Blender if the UI still shows old content. To uninstall, find the add-on in the list, disable it and remove it.

## FAQ and scope

- **Can't see the panel**: make sure the add-on is enabled and the current editor is the 3D Viewport; put the mouse in that view and press `N`.
- **No hover tooltips**: check the tooltip options in Preferences and hover over the feature buttons in the Learning Guide panel.
- **No "说明此控件"**: not every UI element offers a button context menu. The add-on only registers this entry when Blender provides `UI_MT_button_context_menu`; you can still search in the sidebar.
- **No dedicated explanation**: the 93 entries only cover some features. Controls not in the knowledge base show the built-in description, which does not mean a full tutorial is provided.
- **Move, rotate or scale shows the built-in description**: those tutorials only match Object Mode and mesh Edit Mode in the 3D Viewport; other modes, or cases where the control's parameters can't be read, use the built-in description.
- **Clicking a button doesn't perform a modelling operation**: panel buttons open the learning explanation; follow it and use the corresponding Blender tool.

## Development

- Main file: `__init__.py`; the knowledge base is the `ITEMS` data inside it.
- Mock tests: `tests/test_mock.py`, covering knowledge-base structure, context matching and register/unregister; run `python tests/test_mock.py` from the repository root.
- Real RNA tests: `blender --background --factory-startup --python-exit-code 1 --python tests/test_blender.py`, verifying all mapped operators, semantic parameters, modifier types, 14 property pairs, icons, menu metadata and two enable/disable rounds. The script creates/removes test objects and meshes in an isolated factory scene and restores the selection; set a temporary user folder first, see the validation record.
- Final ZIP install test: `tests/test_install_blender.py` reads the version from the ZIP, forces a separate background factory process, three isolated user folders and no existing installation, then installs and runs two enable/disable rounds. This script has not yet been run for real; see [VALIDATION.md](VALIDATION.md) for the command and isolation requirements.
- Runtime dependencies: only Blender's bundled Python API; no network requests or third-party runtime libraries.
- Packaging: `python scripts/build_release.py --output-dir <output folder>`. Builds the legacy add-on ZIP and SHA256 checksum from an 8-file whitelist and checks that the archive matches the source; caches and extension manifests are never packed in recursively.
- Final package check: `python scripts/verify_release.py . <final ZIP path> <report folder>/release-check.json`. Checks the final package and runs the in-package mock regression in a fresh folder; the report and test logs are published with the Release.
- Mock tests do not verify real Blender icons, RNA, layout, installation or mouse interaction. Before release, check installation, enabling, the panel, search and categories, explanation pop-ups and disable/re-enable in the target Blender versions.

See [CHANGELOG.md](CHANGELOG.md) for version changes. Project code is licensed under the [GNU AGPL-3.0 License](LICENSE). Blender is a trademark of the Blender Foundation; this project is not affiliated with the Blender Foundation.
