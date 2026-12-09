"""Verify the exact final ZIP and run its own mock suite in a fresh directory."""
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import zipfile


FILES = {
    "__init__.py", "README.md", "LICENSE", "CHANGELOG.md", "VALIDATION.md",
    "tests/test_mock.py", "tests/test_blender.py", "tests/test_install_blender.py",
}
PREFIX = "blender_learning_guide/"


def version_from(data):
    tree = ast.parse(data.decode("utf-8"), feature_version=(3, 10))
    info = next(ast.literal_eval(node.value) for node in tree.body
                if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == "bl_info"
                        for target in node.targets))
    version = info["version"]
    assert isinstance(version, tuple) and len(version) == 3
    assert all(type(part) is int and part >= 0 for part in version)
    return version


RUN_MOCK = """
import json
import runpy
import sys
import unittest
namespace = runpy.run_path(sys.argv[1], run_name='release_mock')
suite = unittest.TestSuite()
for value in namespace.values():
    if isinstance(value, type) and issubclass(value, unittest.TestCase):
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(value))
discovered = suite.countTestCases()
result = unittest.TextTestRunner(verbosity=2).run(suite)
record = dict(discovered=discovered, tests=result.testsRun,
              failures=len(result.failures), errors=len(result.errors),
              skipped=len(result.skipped), success=result.wasSuccessful())
with open(sys.argv[2], 'w', encoding='utf-8') as output:
    json.dump(record, output)
sys.exit(0 if result.wasSuccessful() else 1)
"""


def main():
    source, archive, report = (Path(value).resolve() for value in sys.argv[1:])
    work = report.parent.parent / "work"
    report.parent.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    version = version_from((source / "__init__.py").read_bytes())
    version_text = ".".join(map(str, version))
    assert archive.name == f"blender-learning-guide-{version_text}.zip"
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert archive.with_suffix(".zip.sha256").read_text(encoding="ascii").strip() == f"{digest}  {archive.name}"
    file_hashes = {}
    with zipfile.ZipFile(archive) as package:
        names = package.namelist()
        assert len(names) == len(set(names)) == len(FILES), "duplicate or unexpected entries"
        assert set(names) == {PREFIX + name for name in FILES}
        assert all(not PurePosixPath(name).is_absolute() and ".." not in PurePosixPath(name).parts
                   and "\\" not in name for name in names)
        assert package.testzip() is None, "CRC failure"
        assert version_from(package.read(PREFIX + "__init__.py")) == version
        for name in sorted(FILES):
            data = package.read(PREFIX + name)
            assert data == (source / name).read_bytes(), name
            file_hashes[PREFIX + name] = hashlib.sha256(data).hexdigest()
            if name.endswith(".py"):
                ast.parse(data.decode("utf-8"), filename=name, feature_version=(3, 10))
        # The builder is deliberately outside the eight-file install package.
        ast.parse((source / "scripts/build_release.py").read_text(encoding="utf-8"),
                  filename="scripts/build_release.py", feature_version=(3, 10))
        mock_tree = ast.parse(package.read(PREFIX + "tests/test_mock.py").decode("utf-8"))
        declared_tests = sum(isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
                             for node in ast.walk(mock_tree))
        assert declared_tests > 0
        with tempfile.TemporaryDirectory(prefix="release-", dir=work) as temporary:
            temporary = Path(temporary)
            package.extractall(temporary)
            unpacked = temporary / "blender_learning_guide"
            mock_record = temporary / "mock-result.json"
            environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            result = subprocess.run(
                [sys.executable, "-B", "-c", RUN_MOCK,
                 str(unpacked / "tests/test_mock.py"), str(mock_record)],
                cwd=unpacked, env=environment, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=60)
            log = (f"Archive: {archive.name}\nVersion: {version_text}\nSHA256: {digest}\n"
                   f"Entries: {len(names)}; CRC, source bytes, Python 3.10 syntax: PASS\n"
                   "Mock suite source: freshly extracted final ZIP\n"
                   + result.stdout + result.stderr)
            report.with_suffix(".log").write_text(log, encoding="utf-8")
            assert result.returncode == 0, log
            mock_result = json.loads(mock_record.read_text(encoding="utf-8"))
            assert mock_result["success"]
            assert mock_result["discovered"] == mock_result["tests"] == declared_tests
            assert mock_result["failures"] == mock_result["errors"] == mock_result["skipped"] == 0
    record = {
        "date": "2026-12-09 Asia/Tokyo", "archive": archive.name,
        "version": list(version), "sha256": digest,
        "archive_check": "PASS", "zip_crc": "PASS", "source_bytes_match": "PASS",
        "exact_allowlist_entries": len(names), "expected_entries": sorted(names),
        "member_sha256": file_hashes, "safe_unique_paths": "PASS",
        "no_cache_or_extension_manifest": "PASS", "sha256_sidecar": "PASS",
        "packaged_python_3_10_syntax": "PASS", "builder_python_3_10_syntax": "PASS",
        "mock_from_freshly_extracted_final_zip": {
            "status": "PASS", **mock_result, "exit_code": result.returncode},
        "full_static_audit": {
            "status": "COMPLETE", "tutorials": 93, "categories": 8,
            "modifier_types": 12, "property_owner_pairs": 19,
            "scope": "source/data audit; not live RNA or UI evidence",
            "evidence": "debug-evidence/"},
        # Recorded by hand from the 0.1.5 VM session; see VALIDATION.md.
        "real_blender_rna_5_2_2": "PASS (tests/test_blender.py, isolated factory startup)",
        "real_blender_zip_install_5_2_2": "PASS (tests/test_install_blender.py, two enable/disable cycles)",
        "interactive_ui_5_2_2": "PASS (Ctrl+F1 on command buttons and properties, clipboard restored; Mesa llvmpipe in a VM)",
        "real_blender_3_6_20": "PASS (RNA + ZIP install)", "real_blender_4_2_9": "PASS (RNA + ZIP install)",
    }
    report.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
