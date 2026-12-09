"""Behavioral checks without Blender. Run: python tests/test_mock.py.

Real RNA registration is checked separately by test_blender.py.
"""
import importlib.util
import json
import pathlib
import sys
import types
import unittest
from unittest import mock


class PropertyDefinition:
    def __init__(self, kind, **kwargs):
        self.kind, self.kwargs = kind, kwargs
        self.default = kwargs.get("default", "")


class LayoutRecorder:
    """The relevant UI calls, including Blender 3.6's prop signature."""
    def __init__(self, calls=None, module=None):
        self.calls = calls if calls is not None else []
        self.module = module

    def label(self, *, text="", icon="NONE"):
        self.calls.append(("label", text, icon))

    def prop(self, data, property, *, text="", icon="NONE", index=-1, emboss=True):
        getattr(data, property)
        self.calls.append(("prop", property, text, icon) if index < 0 else ("prop", property, text, icon, index))

    def separator(self):
        self.calls.append(("separator",))

    def box(self):
        self.calls.append(("box",))
        return LayoutRecorder(self.calls, self.module)

    def column(self, *, align=False):
        self.calls.append(("column", align))
        return LayoutRecorder(self.calls, self.module)

    def operator(self, operator, *, text="", icon="NONE"):
        props = types.SimpleNamespace()
        if self.module:
            for cls in self.module._CLASSES:
                if getattr(cls, "bl_idname", None) == operator:
                    for name, definition in getattr(cls, "__annotations__", {}).items():
                        if isinstance(definition, PropertyDefinition):
                            setattr(props, name, definition.default)
                    break
        self.calls.append(("operator", operator, text, icon, props))
        return props


class PopupWindowManager:
    def __init__(self, module):
        self.module, self.popups = module, []

    def popup_menu(self, draw, *, title, icon):
        layout = LayoutRecorder(module=self.module)
        draw(types.SimpleNamespace(layout=layout), types.SimpleNamespace())
        self.popups.append((title, icon, layout.calls))


class AddonTest(unittest.TestCase):
    def setUp(self):
        self.registered = []
        self.register_attempts = 0
        self.fail_register_at = None
        self.fail_menu_append = False
        self.fail_enum_property = False
        test = self

        class WindowManager:
            pass

        class ButtonMenu:
            callbacks = []

            @classmethod
            def append(cls, callback):
                cls.callbacks.append(callback)
                if test.fail_menu_append:
                    raise RuntimeError("injected menu-append failure")

            @classmethod
            def remove(cls, callback):
                cls.callbacks.remove(callback)

        def register_class(cls):
            self.register_attempts += 1
            if self.register_attempts == self.fail_register_at:
                raise RuntimeError("injected class-registration failure")
            if cls in self.registered:
                raise RuntimeError("class already registered")
            self.registered.append(cls)

        def unregister_class(cls):
            if cls not in self.registered:
                raise RuntimeError("class is not registered")
            self.registered.remove(cls)

        def enum_property(**kwargs):
            if self.fail_enum_property:
                raise RuntimeError("injected enum-property failure")
            items, default = kwargs["items"], kwargs.get("default")
            if callable(items) and isinstance(default, str):
                raise TypeError("Blender rejects a string default for dynamic enums")
            if not callable(items):
                self.assertIsInstance(items, tuple)
                self.assertIn(default, {item[0] for item in items})
            return PropertyDefinition("ENUM", **kwargs)

        self.bpy = types.ModuleType("bpy")
        self.bpy.types = types.SimpleNamespace(
            Operator=type("Operator", (), {}), Panel=type("Panel", (), {}),
            WindowManager=WindowManager, UI_MT_button_context_menu=ButtonMenu)
        self.bpy.props = types.ModuleType("bpy.props")
        self.bpy.props.StringProperty = lambda **kwargs: PropertyDefinition("STRING", **kwargs)
        self.bpy.props.EnumProperty = enum_property
        self.bpy.props.BoolVectorProperty = lambda **kwargs: PropertyDefinition("BOOLVECTOR", **kwargs)
        self.bpy.utils = types.SimpleNamespace(register_class=register_class, unregister_class=unregister_class)
        self.module_patch = mock.patch.dict(sys.modules, {"bpy": self.bpy, "bpy.props": self.bpy.props})
        self.module_patch.start()
        self.addCleanup(self.module_patch.stop)
        path = pathlib.Path(__file__).parents[1] / "__init__.py"
        spec = importlib.util.spec_from_file_location("blender_learning_guide_test", path)
        self.addon = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.addon)

    def assert_clean_registration(self):
        self.assertEqual(self.registered, [])
        self.assertEqual(self.bpy.types.UI_MT_button_context_menu.callbacks, [])
        for name in ("blguide_search", "blguide_category", "blguide_expanded"):
            self.assertFalse(hasattr(self.bpy.types.WindowManager, name), name)

    def menu_operator(self, context):
        layout = LayoutRecorder(module=self.addon)
        self.addon._draw_button_context_menu(types.SimpleNamespace(layout=layout), context)
        operators = [call for call in layout.calls if call[0] == "operator"]
        self.assertEqual(len(operators), 1)
        self.assertEqual(operators[0][1], "blguide.explain_context_button")
        return operators[0][-1]

    def popup_for_context(self, context):
        props = self.menu_operator(context)
        wm = PopupWindowManager(self.addon)
        # The selected menu entry is now active. Metadata must have been copied
        # before selecting it, not re-read from this later context.
        later_context = types.SimpleNamespace(window_manager=wm,
            button_operator=types.SimpleNamespace(bl_idname="blguide.explain_context_button"),
            button_prop=None, button_pointer=None, area=types.SimpleNamespace(type="CONSOLE"))
        result = self.addon.BLGUIDE_OT_explain_context_button.execute(props, later_context)
        self.assertEqual(result, {"FINISHED"})
        self.assertEqual(len(wm.popups), 1)
        return wm.popups[0]

    def operator_context(self, identifier, **properties):
        defaults = self.addon._OPERATOR_GUIDE_PARAMETERS.get(self.addon._operator_id(identifier), {})
        properties = {**{name: rule[0] if isinstance(rule, tuple) else rule
                         for name, rule in defaults.items()}, **properties}
        operator = types.SimpleNamespace(
            bl_rna=types.SimpleNamespace(identifier=identifier, name="原始按钮", description="原始说明"),
            **properties)
        return types.SimpleNamespace(button_operator=operator, button_prop=None,
            button_pointer=None, area=types.SimpleNamespace(type="VIEW_3D"), mode="OBJECT")

    def test_content_and_static_category_contract(self):
        items = self.addon.ITEMS
        self.assertGreaterEqual(len(items), 70)
        self.assertEqual(len({item[0] for item in items}), len(items))
        self.assertTrue(all(len(item) == 7 and all(str(field).strip() for field in item) for item in items))
        self.assertEqual(set(self.addon.CATEGORY_IDS.values()), set(self.addon.CATEGORIES))
        categories = self.addon.CATEGORY_ITEMS
        self.assertEqual(categories[0][0], "ALL")
        self.assertTrue(all(item[0].isascii() for item in categories))
        self.assertEqual(len({item[0] for item in categories}), len(categories))

    def test_operator_ids_use_python_and_rna_spelling(self):
        for key, expected in (("mesh.bevel", "bevel"), ("MESH_OT_bevel", "bevel"),
            ("TRANSFORM_OT_translate", "move"), ("MESH_OT_loopcut_slide", "loop_cut")):
            with self.subTest(key=key):
                self.assertEqual(self.addon._resolve_context_help(key, "", "", "", "VIEW_3D")[0], expected)

    def test_unrelated_text_does_not_select_a_transform_guide(self):
        examples = [
            ("texture_scale", "Texture Scale", "Controls the scale of the texture", "ShaderNodeTexNoise"),
            ("use_remove_disconnected", "Remove disconnected", "Remove isolated components", "RemeshModifier"),
            ("rotation_mode", "Rotation Mode", "Sets how rotations are represented", "Object"),
            ("unknown.operator", "Other Action", "Move to the next slot after writing", "WindowManager"),
        ]
        for key, label, description, owner in examples:
            with self.subTest(key=key):
                result = self.addon._resolve_context_help(key, label, description, owner, "PROPERTIES")
                self.assertEqual(result[0], "context_button")
                self.assertEqual(result[2], label)
                self.assertIn(description, result[4])

    def test_original_operator_metadata_survives_menu_selection(self):
        title, _, calls = self.popup_for_context(self.operator_context("MESH_OT_bevel"))
        self.assertEqual(title, "倒角")
        self.assertTrue(any(call[0] == "label" and "Ctrl+B" in call[1] for call in calls))

    def test_original_unknown_property_metadata_survives_menu_selection(self):
        context = types.SimpleNamespace(button_operator=None,
            button_prop=types.SimpleNamespace(identifier="unknown_setting", name="原始属性", description="原始属性说明"),
            button_pointer=types.SimpleNamespace(bl_rna=types.SimpleNamespace(identifier="OriginalOwner")),
            area=types.SimpleNamespace(type="NODE_EDITOR"))
        title, _, calls = self.popup_for_context(context)
        text = "\n".join(call[1] for call in calls if call[0] == "label")
        self.assertEqual(title, "原始属性")
        for original in ("原始属性说明", "OriginalOwner", "节点编辑器"):
            self.assertIn(original, text)
        self.assertNotIn("Python 控制台", text)

    def test_property_help_requires_its_actual_rna_owner(self):
        for owner in ("Object", "ShaderNodeMapping"):
            with self.subTest(owner=owner):
                context = types.SimpleNamespace(button_operator=None,
                    button_prop=types.SimpleNamespace(identifier="scale", name="Scale", description="Original scale description"),
                    button_pointer=types.SimpleNamespace(bl_rna=types.SimpleNamespace(identifier=owner)),
                    area=types.SimpleNamespace(type="PROPERTIES"))
                popup = self.popup_for_context(context)
                self.assertEqual(popup[0], "物体缩放" if owner == "Object" else "Scale")

    def test_missing_button_context_does_not_create_a_help_entry(self):
        layout = LayoutRecorder(module=self.addon)
        self.addon._draw_button_context_menu(types.SimpleNamespace(layout=layout),
            types.SimpleNamespace(area=types.SimpleNamespace(type="VIEW_3D")))
        self.assertFalse(any(call[0] == "operator" for call in layout.calls))

    def test_modifier_add_dispatches_on_actual_modifier_type(self):
        for modifier_type, title in (("SUBSURF", "细分曲面"), ("MIRROR", "镜像"),
            ("BEVEL", "倒角修改器"), ("BOOLEAN", "布尔"), ("SOLIDIFY", "实体化")):
            with self.subTest(modifier_type=modifier_type):
                popup = self.popup_for_context(self.operator_context("OBJECT_OT_modifier_add", type=modifier_type))
                self.assertEqual(popup[0], title)
        for modifier_type in ("ARRAY", None):
            with self.subTest(unsupported=modifier_type):
                properties = {} if modifier_type is None else {"type": modifier_type}
                popup = self.popup_for_context(self.operator_context("OBJECT_OT_modifier_add", **properties))
                self.assertNotEqual(popup[0], "细分曲面")

    def test_operator_name_parameter_does_not_replace_rna_label(self):
        popup = self.popup_for_context(self.operator_context("OBJECT_OT_unmapped", name="Internal parameter"))
        self.assertEqual(popup[0], "原始按钮")

    def test_semantic_operator_variants_keep_native_help_after_menu_selection(self):
        cases = (
            ("RENDER_OT_render", {"animation": True}, "单帧图像"),
            ("RENDER_OT_render", {"write_still": True}, "需保存图像"),
            ("MESH_OT_normals_make_consistent", {"inside": True}, "外侧法线"),
            ("OBJECT_OT_hide_view_set", {"unselected": True}, "隐藏所选"),
            ("MESH_OT_loop_multi_select", {"ring": True}, "Alt"),
            ("OBJECT_OT_origin_set", {"type": "GEOMETRY_ORIGIN"}, "移动物体的原点"),
        )
        for identifier, parameters, wrong_instruction in cases:
            with self.subTest(identifier=identifier, parameters=parameters):
                title, _, calls = self.popup_for_context(self.operator_context(identifier, **parameters))
                text = "\n".join(call[1] for call in calls if call[0] == "label")
                self.assertEqual(title, "原始按钮")
                self.assertIn("原始说明", text)
                self.assertNotIn(wrong_instruction, text)

    def test_default_operator_variants_still_use_known_guides(self):
        cases = (
            ("RENDER_OT_render", {"animation": False, "write_still": False}, "渲染图像"),
            ("MESH_OT_normals_make_consistent", {"inside": False}, "重新计算法线"),
            ("OBJECT_OT_hide_view_set", {"unselected": False}, "隐藏与显示"),
            ("MESH_OT_loop_multi_select", {"ring": False}, "循环选择"),
            ("OBJECT_OT_origin_set", {"type": "ORIGIN_GEOMETRY"}, "设置物体原点"),
        )
        for identifier, parameters, title in cases:
            with self.subTest(identifier=identifier):
                self.assertEqual(self.popup_for_context(self.operator_context(identifier, **parameters))[0], title)

    def test_mesh_select_all_action_survives_menu_selection(self):
        for action in ("SELECT", "DESELECT", "TOGGLE", "INVERT"):
            with self.subTest(action=action):
                context = self.operator_context("MESH_OT_select_all", action=action)
                props = self.menu_operator(context)
                self.assertEqual(json.loads(props.help_parameters), {"action": action})
                # The old button can change after the menu was drawn. Resolve
                # exclusively from the values captured for the selected entry.
                context.button_operator.action = "SELECT" if action == "INVERT" else "INVERT"
                wm = PopupWindowManager(self.addon)
                later_context = types.SimpleNamespace(window_manager=wm, button_operator=None,
                    button_prop=None, button_pointer=None, area=None)
                result = self.addon.BLGUIDE_OT_explain_context_button.execute(props, later_context)
                self.assertEqual(result, {"FINISHED"})
                self.assertEqual(len(wm.popups), 1)
                title, _, calls = wm.popups[0]
                self.assertEqual(title, "原始按钮" if action == "INVERT" else "全选 / 取消全选")
                text = "\n".join(call[1] for call in calls if call[0] == "label")
                self.assertIn("原始说明" if action == "INVERT" else "Alt+A", text)
                if action == "INVERT":
                    self.assertNotIn("Alt+A", text)

    def test_mesh_select_all_action_preserves_compatibility_and_strict_types(self):
        props = self.menu_operator(self.operator_context("MESH_OT_select_all"))
        self.assertEqual(json.loads(props.help_parameters), {"action": "TOGGLE"})
        for parameters in ("", "{}"):
            with self.subTest(legacy_parameters=parameters):
                result = self.addon._resolve_context_help("MESH_OT_select_all", "Native select", "Native description",
                    "", "VIEW_3D", parameters=parameters)
                self.assertEqual(result[0], "select_all")
        for action in (True, 0, None, ["SELECT"], "UNKNOWN"):
            with self.subTest(invalid_action=action):
                result = self.addon._resolve_context_help("MESH_OT_select_all", "Native select", "Native description",
                    "", "VIEW_3D", parameters=json.dumps({"action": action}))
                self.assertEqual(result[0], "context_button")

    def test_menu_captures_only_allowed_semantic_parameters(self):
        props = self.menu_operator(self.operator_context("RENDER_OT_render", animation=True,
            write_still=False, name="Unrelated name", filepath="Unrelated path"))
        self.assertEqual(json.loads(props.help_parameters), {"animation": True, "write_still": False})
        for malformed in ("not JSON", "[]", '{"animation": "False"}'):
            with self.subTest(malformed=malformed):
                result = self.addon._resolve_context_help("RENDER_OT_render", "Native render", "Native description",
                    "", "VIEW_3D", parameters=malformed)
                self.assertEqual(result[0], "context_button")

    def test_transform_guides_require_the_original_3d_view_context(self):
        for identifier, title in (("TRANSFORM_OT_translate", "移动"),
                                  ("TRANSFORM_OT_rotate", "旋转"),
                                  ("TRANSFORM_OT_resize", "缩放")):
            for area in ("VIEW_3D", "NODE_EDITOR", "IMAGE_EDITOR", ""):
                with self.subTest(identifier=identifier, area=area):
                    context = self.operator_context(identifier)
                    context.area.type = area
                    popup = self.popup_for_context(context)
                    self.assertEqual(popup[0], title if area == "VIEW_3D" else "原始按钮")

    def panel_calls(self, query="", category="ALL", expanded=True):
        layout = LayoutRecorder(module=self.addon)
        wm = types.SimpleNamespace(blguide_search=query, blguide_category=category,
                                   blguide_expanded=[expanded] * len(self.addon.CATEGORIES))
        self.addon.BLGUIDE_PT_learning_panel.draw(types.SimpleNamespace(layout=layout),
            types.SimpleNamespace(window_manager=wm))
        return layout.calls

    def test_panel_draws_all_entries_and_filters_by_category_and_search(self):
        calls = self.panel_calls()
        self.assertEqual([call[1] for call in calls if call[0] == "operator"],
            ["blguide.help_" + item[0] for item in self.addon.ITEMS])
        calls = self.panel_calls(query="  MODIFIER_MIRROR  ", category="MODIFIERS")
        self.assertEqual([call[1] for call in calls if call[0] == "operator"], ["blguide.help_modifier_mirror"])
        self.assertFalse(any(call[0] == "operator" for call in self.panel_calls(query="modifier_mirror", category="MESH")))
        calls = self.panel_calls(query="a keyword absent from all guides")
        self.assertFalse(any(call[0] == "operator" for call in calls))
        self.assertTrue(any(call[0] == "label" and "没有匹配项" in call[1] for call in calls))

    def test_unfiltered_panel_starts_folded_by_category(self):
        calls = self.panel_calls(expanded=False)
        self.assertFalse(any(call[0] == "operator" for call in calls))
        toggles = [call for call in calls if call[0] == "prop" and call[1] == "blguide_expanded"]
        self.assertEqual([call[4] for call in toggles], list(range(len(self.addon.CATEGORIES))))
        self.assertTrue(all(call[3] == "TRIA_RIGHT" for call in toggles))
        # A search ignores folding so matches are never hidden.
        calls = self.panel_calls(query="mirror", expanded=False)
        self.assertIn("blguide.help_modifier_mirror", [call[1] for call in calls if call[0] == "operator"])

    def test_english_interface_names_find_guides(self):
        for query, slug in (("loop cut", "loop_cut"), ("Subdivision Surface", "modifier_subdivision"),
                            ("x-ray", "xray"), ("insert keyframe", "keyframe")):
            with self.subTest(query=query):
                calls = self.panel_calls(query=query)
                self.assertIn("blguide.help_" + slug, [call[1] for call in calls if call[0] == "operator"])
        self.assertEqual(set(self.addon.ENGLISH_TERMS), {item[0] for item in self.addon.ITEMS})

    def test_tooltip_does_not_repeat_note_prefix(self):
        for cls in self.addon._HELP_CLASSES:
            with self.subTest(cls=cls.__name__):
                self.assertNotIn("注意：注意", cls.bl_description)

    def test_wrap_never_starts_a_line_with_closing_punctuation(self):
        text = "非均匀缩放可能影响厚度、倒角与物理模拟；需要时应用缩放。"
        for width in range(6, 60):
            lines = self.addon._wrapped(text, width)
            with self.subTest(width=width):
                self.assertEqual("".join(lines), text)
                self.assertTrue(all(line[0] not in self.addon._NO_LINE_START for line in lines if line))
                self.assertTrue(all(sum(self.addon._character_columns(c) for c in line) <= width for line in lines))

    def test_fallback_names_the_editor_in_chinese(self):
        item = self.addon._resolve_context_help("unknown.op", "Thing", "", "", "VIEW_3D", kind="OPERATOR")
        self.assertIn("3D 视图", item[5])
        self.assertNotIn("VIEW_3D", item[5])

    def test_loop_select_guides_cover_blender_4_and_5(self):
        for identifier in ("MESH_OT_loop_multi_select", "MESH_OT_select_edge_loop_multi", "MESH_OT_loop_select"):
            with self.subTest(identifier=identifier):
                popup = self.popup_for_context(self.operator_context(identifier))
                self.assertEqual(popup[0], "循环选择")
        # Blender 5 loop_select has no ring parameter: capture must not fail.
        operator = types.SimpleNamespace(bl_rna=types.SimpleNamespace(
            identifier="MESH_OT_loop_select", name="Loop Select", description="",
            properties=types.SimpleNamespace(keys=lambda: ["extend", "deselect"])))
        context = types.SimpleNamespace(button_operator=operator, button_prop=None, button_pointer=None,
            area=types.SimpleNamespace(type="VIEW_3D"), mode="EDIT_MESH")
        self.assertEqual(self.popup_for_context(context)[0], "循环选择")
        # A 4.x ring variant keeps native help.
        self.assertEqual(self.popup_for_context(self.operator_context("MESH_OT_loop_select", ring=True))[0], "原始按钮")

    def test_hovered_property_hotkey(self):
        class Struct:
            def __init__(self, identifier, props):
                self.bl_rna = types.SimpleNamespace(identifier=identifier, properties=props)

            def path_resolve(self, path):
                return modifier
        prop = types.SimpleNamespace(identifier="width", name="Width", description="Bevel width")
        modifier = Struct("BevelModifier", {"width": prop})
        obj = Struct("Object", {"scale": types.SimpleNamespace(identifier="scale", name="Scale", description="")})
        for value, title in (((obj, "scale", 0), "物体缩放"), ((obj, 'modifiers["Bevel"].width', -1), "倒角修改器宽度"),
                             (None, "这里没有可识别的控件")):
            with self.subTest(title=title):
                wm = PopupWindowManager(self.addon)
                context = types.SimpleNamespace(property=value, window_manager=wm,
                                                area=types.SimpleNamespace(type="PROPERTIES"))
                self.addon.BLGUIDE_OT_explain_hovered.execute(types.SimpleNamespace(), context)
                self.assertEqual(wm.popups[0][0], title)

    def install_fake_ops(self, command, poll=True, rna=None):
        """Fake bpy.ops with Blender's Copy Python Command writing the clipboard."""
        calls = []

        class Copy:
            @staticmethod
            def poll():
                return poll

            def __call__(self):
                calls.append(command)
                self.wm.clipboard = command

        copy = Copy()
        rna = rna or {}

        def operator(identifier):
            name, description, props = rna.get(identifier, ("原始按钮", "原始说明", {}))
            properties = {key: types.SimpleNamespace(default=value) for key, value in props.items()}
            return types.SimpleNamespace(get_rna_type=lambda: types.SimpleNamespace(
                name=name, description=description, properties=properties))

        class Group:
            def __init__(self, group):
                self.group = group

            def __getattr__(self, name):
                return operator(self.group + "." + name)

        class Ops:
            ui = types.SimpleNamespace(copy_python_command_button=copy)

            def __getattr__(self, group):
                return Group(group)

        self.bpy.ops = Ops()
        return copy, calls

    def hotkey_popup(self, command, mode="EDIT_MESH", area="VIEW_3D", **kwargs):
        copy, calls = self.install_fake_ops(command, **kwargs)
        wm = PopupWindowManager(self.addon)
        wm.clipboard = "用户原来的剪贴板"
        copy.wm = wm
        context = types.SimpleNamespace(property=None, window_manager=wm, mode=mode,
                                        area=types.SimpleNamespace(type=area))
        result = self.addon.BLGUIDE_OT_explain_hovered.execute(types.SimpleNamespace(), context)
        self.assertEqual(wm.clipboard, "用户原来的剪贴板")
        return result, wm.popups[0][0], calls

    def test_python_command_parser(self):
        parse = self.addon._parse_python_command
        self.assertEqual(parse("bpy.ops.mesh.bevel()"), ("mesh.bevel", {}))
        self.assertEqual(parse("bpy.ops.mesh.select_all(action='INVERT')"),
                         ("mesh.select_all", {"action": "INVERT"}))
        self.assertEqual(parse("bpy.ops.object.modifier_add(type='ARRAY')"),
                         ("object.modifier_add", {"type": "ARRAY"}))
        self.assertEqual(parse("bpy.ops.mesh.spin(axis=(0, 0, 1))"), ("mesh.spin", {"axis": (0, 0, 1)}))
        # Non-literal arguments keep native help instead of guessing a variant.
        self.assertEqual(parse("bpy.ops.mesh.select_all(action=x)"), ("mesh.select_all", None))
        for text in ("", "print(1)", "bpy.context.object", "bpy.ops.mesh.bevel", "import os"):
            self.assertIsNone(parse(text), text)

    def test_hotkey_identifies_command_buttons_and_restores_clipboard(self):
        self.assertEqual(self.hotkey_popup("bpy.ops.mesh.bevel()")[1], "倒角")
        self.assertEqual(self.hotkey_popup("bpy.ops.mesh.knife_tool()")[1], "切割工具")
        self.assertEqual(self.hotkey_popup("bpy.ops.object.modifier_add(type='ARRAY')",
                                           mode="OBJECT", area="PROPERTIES")[1], "阵列")
        # Variants without a matching guide fall back to Blender's own text.
        self.assertEqual(self.hotkey_popup("bpy.ops.mesh.select_all(action='INVERT')",
                                           rna={"mesh.select_all": ("(De)select All", "", {"action": "TOGGLE"})})[1],
                         "(De)select All")
        self.assertEqual(self.hotkey_popup("bpy.ops.mesh.mark_seam(clear=True)",
                                           rna={"mesh.mark_seam": ("Mark Seam", "", {"clear": False})})[1],
                         "Mark Seam")
        self.assertEqual(self.hotkey_popup("bpy.ops.mesh.mark_seam()",
                                           rna={"mesh.mark_seam": ("Mark Seam", "", {"clear": False})})[1],
                         "标记缝合边")
        # Omitted arguments use the operator's real default, not the guide's.
        self.assertEqual(self.hotkey_popup("bpy.ops.object.origin_set()", mode="OBJECT",
                                           rna={"object.origin_set": ("Set Origin", "", {"type": "GEOMETRY_ORIGIN"})})[1],
                         "Set Origin")
        self.assertEqual(self.hotkey_popup("bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY')", mode="OBJECT",
                                           rna={"object.origin_set": ("Set Origin", "", {"type": "GEOMETRY_ORIGIN"})})[1],
                         "设置物体原点")

    def test_hotkey_without_button_shows_hint(self):
        result, title, calls = self.hotkey_popup("bpy.ops.mesh.bevel()", poll=False)
        self.assertEqual((result, title, calls), ({"CANCELLED"}, "这里没有可识别的控件", []))
        result, title, _ = self.hotkey_popup("not a command")
        self.assertEqual((result, title), ({"CANCELLED"}, "这里没有可识别的控件"))

    def test_every_help_operator_draws_its_popup(self):
        for item, cls in zip(self.addon.ITEMS, self.addon._HELP_CLASSES):
            with self.subTest(slug=item[0]):
                wm = PopupWindowManager(self.addon)
                self.assertEqual(cls.execute(types.SimpleNamespace(), types.SimpleNamespace(window_manager=wm)), {"FINISHED"})
                title, icon, calls = wm.popups[0]
                self.assertEqual((title, icon), (item[2], item[3]))
                labels = [call[1] for call in calls if call[0] == "label"]
                self.assertIn("怎么使用", labels)
                self.assertIn("注意事项", labels)
                self.assertTrue(all(len(text) <= 54 for text in labels if text not in (item[1], "怎么使用", "注意事项")))

    def test_popup_wrap_counts_chinese_width_and_keeps_combining_marks(self):
        self.assertEqual(self.addon._wrapped("中文测试", 4), ["中文", "测试"])
        self.assertEqual(self.addon._wrapped("e\u0301e\u0301e\u0301", 2), ["e\u0301e\u0301", "e\u0301"])
        self.assertEqual(self.addon._wrapped("Blender guide 中文", 13), ["Blender guide", "中文"])
        self.assertEqual(self.addon._wrapped("第一行\n\n第二行", 54), ["第一行", "", "第二行"])
        for budget in (0, 1, -1):
            with self.subTest(budget=budget):
                self.assertEqual(self.addon._wrapped("中文", budget), ["中", "文"])

    def test_popup_wrap_adapts_to_window_width_and_ui_scale(self):
        def context(width, scale):
            return types.SimpleNamespace(window=types.SimpleNamespace(width=width),
                preferences=types.SimpleNamespace(system=types.SimpleNamespace(ui_scale=scale)))

        self.assertEqual(self.addon._detail_columns(types.SimpleNamespace()), 54)
        self.assertEqual(self.addon._detail_columns(context(1600, 1)), 54)
        narrow = self.addon._detail_columns(context(320, 1))
        scaled = self.addon._detail_columns(context(320, 2))
        self.assertLess(scaled, narrow)
        self.assertLess(narrow, 54)
        self.assertGreaterEqual(self.addon._detail_columns(context(40, 3)), 2)
        item = next(item for item in self.addon.ITEMS if item[0] == "sculpt_mask")
        wm = PopupWindowManager(self.addon)
        current = context(320, 2)
        current.window_manager = wm
        self.addon._show_detail(current, item)
        labels = [call[1] for call in wm.popups[0][2] if call[0] == "label"]
        body = [text for text in labels if text not in (item[1], "怎么使用", "注意事项")]
        self.assertTrue(all(sum(self.addon._character_columns(c) for c in line) <= scaled
                            for line in body))

    def test_register_unregister_and_repeat_enable(self):
        for _ in range(2):
            self.addon.register()
            self.assertEqual(self.registered, list(self.addon._CLASSES))
            self.assertEqual(self.bpy.types.UI_MT_button_context_menu.callbacks,
                [self.addon._draw_button_context_menu])
            self.assertTrue(hasattr(self.bpy.types.WindowManager, "blguide_search"))
            self.assertTrue(hasattr(self.bpy.types.WindowManager, "blguide_category"))
            self.addon.unregister()
            self.assert_clean_registration()

    def test_repeated_register_and_unregister_are_safe(self):
        self.addon.register()
        self.addon.register()
        self.assertEqual(self.registered, list(self.addon._CLASSES))
        self.assertEqual(len(self.bpy.types.UI_MT_button_context_menu.callbacks), 1)
        self.addon.unregister()
        self.addon.unregister()
        self.assert_clean_registration()

    def test_registration_failure_rolls_back_already_registered_classes(self):
        self.fail_register_at = 4
        with self.assertRaisesRegex(RuntimeError, "injected"):
            self.addon.register()
        self.assert_clean_registration()
        self.fail_register_at = None
        self.addon.register()
        self.addon.unregister()
        self.assert_clean_registration()

    def test_late_registration_failure_rolls_back_properties_and_hook(self):
        self.fail_menu_append = True
        with self.assertRaisesRegex(RuntimeError, "injected"):
            self.addon.register()
        self.assert_clean_registration()
        self.fail_menu_append = False
        self.addon.register()
        self.addon.unregister()
        self.assert_clean_registration()

    def test_property_registration_failure_rolls_back_first_property(self):
        self.fail_enum_property = True
        with self.assertRaisesRegex(RuntimeError, "injected"):
            self.addon.register()
        self.assert_clean_registration()
        self.fail_enum_property = False
        self.addon.register()
        self.addon.unregister()
        self.assert_clean_registration()

    def test_unreadable_semantic_parameters_keep_native_help(self):
        for error_type in (AttributeError, TypeError, RuntimeError, ReferenceError):
            with self.subTest(error=error_type.__name__):
                class StaleOperator:
                    bl_rna = types.SimpleNamespace(identifier="MESH_OT_normals_make_consistent",
                        name="Original normals", description="Original normal description")

                    @property
                    def inside(self):
                        raise error_type("stale RNA")

                context = self.operator_context("MESH_OT_normals_make_consistent")
                context.button_operator = StaleOperator()
                props = self.menu_operator(context)
                self.assertEqual(props.help_parameters, "null")
                self.assertEqual(self.popup_for_context(context)[0], "Original normals")

    def test_failed_menu_cleanup_retains_callback_and_retries(self):
        self.addon.register()
        menu = self.bpy.types.UI_MT_button_context_menu
        with mock.patch.object(menu, "remove", side_effect=RuntimeError("injected remove failure")):
            with self.assertRaisesRegex(RuntimeError, "cleanup incomplete"):
                self.addon.unregister()
        self.assertIs(self.addon._button_context_menu, menu)
        self.assertEqual(menu.callbacks, [self.addon._draw_button_context_menu])
        self.assertEqual(self.registered, [])
        self.assertEqual(self.addon._registered_properties, [])
        self.addon.unregister()
        self.assert_clean_registration()

    def test_failed_class_cleanup_retains_only_failed_class_and_retries_before_enable(self):
        self.addon.register()
        original = self.bpy.utils.unregister_class
        failed = self.addon._CLASSES[-1]

        def unregister(cls):
            if cls is failed:
                raise RuntimeError("injected unregister failure")
            original(cls)

        with mock.patch.object(self.bpy.utils, "unregister_class", side_effect=unregister):
            with self.assertRaisesRegex(RuntimeError, "cleanup incomplete"):
                self.addon.unregister()
            attempts = self.register_attempts
            with self.assertRaisesRegex(RuntimeError, "cleanup incomplete"):
                self.addon.register()
            self.assertEqual(self.register_attempts, attempts)
        self.assertEqual(self.addon._registered_classes, [failed])
        self.assertEqual(self.registered, [failed])
        self.addon.register()
        self.assertEqual(self.registered, list(self.addon._CLASSES))
        self.addon.unregister()
        self.assert_clean_registration()

    def test_failed_property_cleanup_keeps_tracking_and_continues_other_cleanup(self):
        class FailingDelete(type):
            fail = True

            def __delattr__(cls, name):
                if name == "blguide_category" and cls.fail:
                    raise RuntimeError("injected property deletion failure")
                super().__delattr__(name)

        self.bpy.types.WindowManager = FailingDelete("WindowManager", (), {})
        self.addon.register()
        with self.assertRaisesRegex(RuntimeError, "cleanup incomplete"):
            self.addon.unregister()
        self.assertEqual(self.addon._registered_properties, ["blguide_category"])
        self.assertEqual(self.registered, [])
        self.assertEqual(self.bpy.types.UI_MT_button_context_menu.callbacks, [])
        self.assertFalse(hasattr(self.bpy.types.WindowManager, "blguide_search"))
        self.bpy.types.WindowManager.fail = False
        self.addon.unregister()
        self.assert_clean_registration()

    def test_transform_mode_is_captured_before_menu_selection(self):
        for identifier in ("TRANSFORM_OT_translate", "TRANSFORM_OT_rotate", "TRANSFORM_OT_resize"):
            for mode in ("OBJECT", "EDIT_MESH", "EDIT_ARMATURE", "EDIT_CURVE", "POSE", "SCULPT_CURVES", "UNKNOWN"):
                with self.subTest(identifier=identifier, mode=mode):
                    context = self.operator_context(identifier)
                    context.mode = mode
                    props = self.menu_operator(context)
                    self.assertEqual(props.help_mode, mode)
                    popup = self.popup_for_context(context)
                    self.assertEqual(popup[0] == "原始按钮", mode not in {"OBJECT", "EDIT_MESH"})

    def test_stale_editor_context_uses_native_transform_help(self):
        operator = self.operator_context("TRANSFORM_OT_translate").button_operator

        class StaleContext:
            button_operator = operator
            button_prop = None
            button_pointer = None

            @property
            def area(self):
                raise ReferenceError("stale area")

        self.assertEqual(self.popup_for_context(StaleContext())[0], "原始按钮")

    def test_registration_error_preserved_when_rollback_also_fails(self):
        self.fail_register_at = 4
        with mock.patch.object(self.bpy.utils, "unregister_class", side_effect=RuntimeError("injected rollback failure")):
            with self.assertRaisesRegex(RuntimeError, "injected class-registration failure") as caught:
                self.addon.register()
        self.assertIsNotNone(caught.exception.__cause__)
        self.assertIn("cleanup incomplete", str(caught.exception.__cause__))
        self.assertEqual(len(self.addon._registered_classes), 3)
        self.addon.unregister()
        self.assert_clean_registration()


if __name__ == "__main__":
    unittest.main(verbosity=2)
