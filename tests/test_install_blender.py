"""Install an exact legacy ZIP only in an explicitly isolated Blender process.

Create an empty temporary root with separate config/, scripts/ and datafiles/
directories. Set BLENDER_USER_CONFIG, BLENDER_USER_SCRIPTS and
BLENDER_USER_DATAFILES to those absolute paths before starting Blender:

  blender --background --factory-startup --python-exit-code 1 \
    --python tests/test_install_blender.py -- FINAL_ZIP ISOLATION_ROOT

This checks installation and two enable/disable cycles. It never saves user
preferences or a scene; it leaves the installed test files in the temporary
root. Background installation cannot verify mouse interaction or UI layout.
"""
import ast
import os
import pathlib
import sys
import zipfile

import addon_utils
import bpy


MODULE = "blender_learning_guide"
PREFIX = MODULE + "/"


def isolated_paths():
    assert bpy.app.background, "Run in a separate background Blender process"
    assert "--factory-startup" in sys.argv, "--factory-startup is required"
    assert "--python-exit-code" in sys.argv, "--python-exit-code 1 is required"
    exit_code_index = sys.argv.index("--python-exit-code")
    assert sys.argv[exit_code_index + 1] == "1", "--python-exit-code 1 is required"
    assert "--" in sys.argv, "Pass FINAL_ZIP and ISOLATION_ROOT after --"
    arguments = sys.argv[sys.argv.index("--") + 1:]
    assert len(arguments) == 2, "Expected FINAL_ZIP ISOLATION_ROOT"
    archive, root = (pathlib.Path(value) for value in arguments)
    assert archive.is_absolute() and root.is_absolute(), "Use absolute paths"
    archive = archive.resolve(strict=True)
    root = root.resolve(strict=True)
    assert archive.is_file() and root.is_dir(), (archive, root)
    paths = {}
    for variable, resource in (("BLENDER_USER_CONFIG", "CONFIG"),
                               ("BLENDER_USER_SCRIPTS", "SCRIPTS"),
                               ("BLENDER_USER_DATAFILES", "DATAFILES")):
        value = os.environ.get(variable, "")
        assert value and pathlib.Path(value).is_absolute(), ("set an absolute path", variable)
        path = pathlib.Path(value).resolve()
        assert path != root and root in path.parents, ("path must lie inside isolation root", variable, path)
        assert not path.exists() or (path.is_dir() and not any(path.iterdir())), (
            "isolated user directories must start empty", variable, path)
        actual = pathlib.Path(bpy.utils.user_resource(resource)).resolve()
        assert actual == path, ("Blender is not using the isolated path", variable, actual, path)
        paths[variable] = path
    assert len(set(paths.values())) == len(paths), "Use separate config/scripts/datafiles directories"
    for path in paths.values():
        assert not any(path in other.parents for other in paths.values() if other != path), (
            "isolated directories must not contain each other", path)
    assert MODULE not in sys.modules, "Test module is already imported"
    assert not any(module.__name__ == MODULE for module in addon_utils.modules()), (
        "An installation already exists outside this clean test; refusing to replace it")
    verify_disabled()
    return archive, paths["BLENDER_USER_SCRIPTS"]


def package_version(archive):
    with zipfile.ZipFile(archive) as package:
        names = package.namelist()
        assert len(names) == len(set(names)), "ZIP contains duplicate paths"
        assert names and all(name.startswith(PREFIX) and "\\" not in name
                             and ".." not in pathlib.PurePosixPath(name).parts for name in names), (
            "Expected one safe legacy add-on package directory")
        assert PREFIX + "__init__.py" in names, "Missing package entry point"
        assert not any(name.endswith("blender_manifest.toml") for name in names), "Expected a legacy add-on ZIP"
        assert package.testzip() is None, "ZIP CRC failure"
        tree = ast.parse(package.read(PREFIX + "__init__.py").decode("utf-8"))
    info = next(ast.literal_eval(node.value) for node in tree.body
                if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == "bl_info" for target in node.targets))
    version = info["version"]
    assert isinstance(version, tuple) and version and all(type(part) is int for part in version), version
    return version


def verify_disabled(module=None):
    assert "blguide_search" not in bpy.types.WindowManager.bl_rna.properties.keys()
    assert "blguide_category" not in bpy.types.WindowManager.bl_rna.properties.keys()
    if module is not None:
        assert not module._is_registered
        assert not module._registered_classes and not module._registered_properties
        assert module._button_context_menu is None
        assert all(not cls.is_registered for cls in module._CLASSES)


archive, scripts = isolated_paths()
expected_version = package_version(archive)
result = bpy.ops.preferences.addon_install(filepath=str(archive), target="DEFAULT", overwrite=False)
assert result == {"FINISHED"}, result
addon_utils.modules_refresh()
installed_entry = (scripts / "addons" / MODULE / "__init__.py").resolve()
assert installed_entry.is_file(), installed_entry
for cycle in range(2):
    module = None
    try:
        # default_set=False leaves even the in-memory preference enable list
        # untouched. No call to save_userpref/save_mainfile is made anywhere.
        module = addon_utils.enable(MODULE, default_set=False)
        assert module is not None, "Enable failed"
        assert pathlib.Path(module.__file__).resolve() == installed_entry, module.__file__
        assert module.bl_info["version"] == expected_version, module.bl_info
        assert module._is_registered
        assert len(module.ITEMS) == 93
        assert bpy.context.window_manager.blguide_category == "ALL"
        assert all(cls.is_registered for cls in module._CLASSES)
    finally:
        addon_utils.disable(MODULE, default_set=False)
    verify_disabled(module)
assert MODULE not in bpy.context.preferences.addons, "The preference enable list changed"
print("BLGUIDE_ZIP_INSTALL_OK", bpy.app.version_string, archive.name,
      expected_version, "two isolated enable/disable cycles", scripts)
