"""Real RNA integration checks.

Run in each supported Blender series:
  blender --background --factory-startup --python-exit-code 1 --python tests/test_blender.py

Background mode cannot establish native hovered-button UI state or display a
popup. Explicit context/layout behavior is covered by test_mock.py; interactive
right-click and hover behavior still needs manual UI validation.
"""
import ast
import importlib.util
import json
import pathlib
import types

import bpy


path = pathlib.Path(__file__).parents[1] / "__init__.py"
source = path.read_text(encoding="utf-8")
spec = importlib.util.spec_from_file_location("blender_learning_guide_integration", path)
addon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(addon)


def verify_registered_rna():
    wm = bpy.context.window_manager
    assert wm.blguide_search == ""
    assert wm.blguide_category == "ALL"
    assert tuple(wm.blguide_expanded) == (False,) * len(addon.CATEGORIES)
    for icon in ("TRIA_DOWN", "TRIA_RIGHT", "INFO"):
        assert icon in bpy.types.UILayout.bl_rna.functions["label"].parameters["icon"].enum_items.keys(), icon
    category_rna = bpy.types.WindowManager.bl_rna.properties["blguide_category"]
    assert {item.identifier for item in category_rna.enum_items} == {item[0] for item in addon.CATEGORY_ITEMS}
    wm.blguide_search, wm.blguide_category = "镜像", "MODIFIERS"
    assert (wm.blguide_search, wm.blguide_category) == ("镜像", "MODIFIERS")
    wm.blguide_search, wm.blguide_category = "", "ALL"
    icons = bpy.types.UILayout.bl_rna.functions["label"].parameters["icon"].enum_items
    used_icons = {item[3] for item in addon.ITEMS}
    # Include fixed icons in search, empty-result, context and detail UI, as
    # well as the data-driven tutorial icons. Do not call any UI in background.
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.keyword) and node.arg == "icon":
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                used_icons.add(node.value.value)
    for icon in used_icons:
        assert icon in icons.keys(), (bpy.app.version_string, "invalid icon", icon)
    for item in addon.ITEMS:
        rna = getattr(bpy.ops.blguide, "help_" + item[0]).get_rna_type()
        assert rna.name == item[2], (item[0], rna.name)
        assert item[4] in rna.description, (item[0], rna.description)
    context_rna = bpy.ops.blguide.explain_context_button.get_rna_type()
    for name in addon.BLGUIDE_OT_explain_context_button.__annotations__:
        assert name in context_rna.properties.keys(), ("missing captured metadata", name)


def operator_rna(identifier):
    group, operator = identifier.split(".")
    try:
        return getattr(getattr(bpy.ops, group), operator).get_rna_type()
    except (AttributeError, KeyError, RuntimeError) as error:
        raise AssertionError((bpy.app.version_string, "missing mapped operator", identifier)) from error


def variant_parameters(identifier):
    return {name: rule[0] if isinstance(rule, tuple) else rule
            for name, rule in addon._OPERATOR_GUIDE_PARAMETERS.get(identifier, {}).items()}


def verify_all_native_rna_matches():
    # getattr(bpy.ops, ...) alone does not establish that an operator exists;
    # get_rna_type() must succeed for every exact identifier in the mapping.
    native_ids = set(addon._OPERATOR_SLUGS) | set(addon._OPERATOR_GUIDE_PARAMETERS)
    native_ids.add("object.modifier_add")
    versioned = {identifier for group in addon._VERSIONED_OPERATOR_GROUPS for identifier in group}
    native_rna = {}
    for identifier in sorted(native_ids):
        try:
            native_rna[identifier] = operator_rna(identifier)
        except AssertionError:
            if identifier not in versioned:
                raise
    for group in addon._VERSIONED_OPERATOR_GROUPS:
        assert any(identifier in native_rna for identifier in group), (bpy.app.version_string, "no operator of", group)
    for identifier, expected in addon._OPERATOR_SLUGS.items():
        if identifier not in native_rna:
            continue
        rna = native_rna[identifier]
        result = addon._resolve_context_help(
            rna.identifier, rna.name, rna.description, "", "VIEW_3D", kind="OPERATOR",
            parameters=json.dumps(variant_parameters(identifier)))
        assert result[0] == expected, (bpy.app.version_string, identifier, result[0], expected)

    modifier_rna = native_rna["object.modifier_add"]
    modifier_types = modifier_rna.properties["type"].enum_items.keys()
    for modifier_type, expected in addon._MODIFIER_SLUGS.items():
        assert modifier_type in modifier_types, ("missing modifier enum", modifier_type)
        result = addon._resolve_context_help(
            modifier_rna.identifier, modifier_rna.name, modifier_rna.description, "", "PROPERTIES",
            operator_type=modifier_type, kind="OPERATOR")
        assert result[0] == expected, (modifier_type, result[0], expected)

    for identifier, rules in addon._OPERATOR_GUIDE_PARAMETERS.items():
        if identifier not in native_rna:
            continue
        rna = native_rna[identifier]
        for name, rule in rules.items():
            if (identifier, name) in addon._OPTIONAL_OPERATOR_PARAMETERS and name not in rna.properties.keys():
                continue
            assert name in rna.properties.keys(), ("missing semantic parameter", identifier, name)
            prop = rna.properties[name]
            choices = rule if isinstance(rule, tuple) else (rule,)
            for choice in choices:
                if type(choice) is bool:
                    assert prop.type == "BOOLEAN", (identifier, name, prop.type)
                elif type(choice) is str:
                    assert prop.type == "ENUM", (identifier, name, prop.type)
                    assert choice in prop.enum_items.keys(), (identifier, name, "invalid enum", choice)
                else:
                    raise AssertionError((identifier, name, "unsupported rule type", type(choice).__name__))
                parameters = variant_parameters(identifier)
                parameters[name] = choice
                assert addon._supported_operator_variant(identifier, json.dumps(parameters)), parameters
        # The first allowed value is a compatibility fallback, not necessarily
        # Blender's own default (for example object.origin_set's type).

    for (owner, identifier), guidance in addon._PROPERTY_GUIDANCE.items():
        owner_type = getattr(bpy.types, owner, None)
        assert owner_type is not None, (bpy.app.version_string, "missing RNA owner", owner)
        properties = owner_type.bl_rna.properties
        assert identifier in properties.keys(), ("missing mapped property", owner, identifier)
        prop = properties[identifier]
        result = addon._resolve_context_help(
            prop.identifier, prop.name, prop.description, owner_type.bl_rna.identifier,
            "PROPERTIES", kind="PROPERTY")
        assert (result[0], result[2]) == ("context_property", guidance[0]), (owner, identifier, result)


def verify_real_operator_metadata():
    # Exercise real OperatorProperties, then model its transient UI context.
    old_active = bpy.context.view_layer.objects.active
    old_selected = tuple(bpy.context.selected_objects)
    obj = mesh = None
    try:
        mesh = bpy.data.meshes.new("BLGuide RNA test mesh")
        obj = bpy.data.objects.new("BLGuide RNA test object", mesh)
        bpy.context.scene.collection.objects.link(obj)
        for selected in old_selected:
            selected.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_add(type="MIRROR")
        props = bpy.context.window_manager.operator_properties_last("object.modifier_add")
        # Blender 5.x no longer records script calls here; the object is still
        # real OperatorProperties, so set the value a menu button would carry.
        props.type = "MIRROR"
        assert props.type == "MIRROR", props.type
        captured = []

        class Layout:
            def separator(self):
                pass

            def operator(self, *args, **kwargs):
                op_props = types.SimpleNamespace(**{
                    name: "" for name in addon.BLGUIDE_OT_explain_context_button.__annotations__})
                captured.append(op_props)
                return op_props

        context = types.SimpleNamespace(button_operator=props, button_prop=None, button_pointer=None,
            area=types.SimpleNamespace(type="PROPERTIES"))
        addon._draw_button_context_menu(types.SimpleNamespace(layout=Layout()), context)
        assert len(captured) == 1
        popped = []

        class WindowManager:
            def popup_menu(self, draw, *, title, icon):
                popped.append(title)

        later_context = types.SimpleNamespace(window_manager=WindowManager(), button_operator=None,
            button_prop=None, button_pointer=None, area=None)
        addon.BLGUIDE_OT_explain_context_button.execute(captured[0], later_context)
        assert popped == ["镜像"], popped
    finally:
        if obj is not None:
            bpy.data.objects.remove(obj, do_unlink=True)
        if mesh is not None:
            bpy.data.meshes.remove(mesh)
        for selected in old_selected:
            selected.select_set(True)
        bpy.context.view_layer.objects.active = old_active


def verify_unregistered():
    assert "blguide_search" not in bpy.types.WindowManager.bl_rna.properties.keys()
    assert "blguide_category" not in bpy.types.WindowManager.bl_rna.properties.keys()
    assert "blguide_expanded" not in bpy.types.WindowManager.bl_rna.properties.keys()
    assert not addon._addon_keymaps
    for cls in addon._CLASSES:
        assert not cls.is_registered, cls.__name__


for cycle in range(2):
    addon.register()
    try:
        verify_registered_rna()
        if cycle == 0:
            verify_all_native_rna_matches()
            verify_real_operator_metadata()
    finally:
        addon.unregister()
    verify_unregistered()

print("BLGUIDE_REAL_BLENDER_OK", bpy.app.version_string, len(addon.ITEMS), "guides;",
      len(addon._OPERATOR_SLUGS), "native operator matches;", len(addon._MODIFIER_SLUGS),
      "modifier types;", len(addon._PROPERTY_GUIDANCE), "property pairs; two enable/disable cycles")
