"""Build one legacy add-on ZIP from an explicit file list; no Blender needed."""
import argparse
import ast
import hashlib
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "__init__.py", "README.md", "LICENSE", "CHANGELOG.md", "VALIDATION.md",
    "tests/test_mock.py", "tests/test_blender.py", "tests/test_install_blender.py",
)


def build(output):
    tree = ast.parse((ROOT / "__init__.py").read_text(encoding="utf-8"))
    info = next(ast.literal_eval(node.value) for node in tree.body
                if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == "bl_info"
                        for target in node.targets))
    version = ".".join(map(str, info["version"]))
    payload = {"blender_learning_guide/" + name: (ROOT / name).read_bytes()
               for name in FILES}
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"blender-learning-guide-{version}.zip"
    # Build beside the final name so an interrupted write cannot replace it.
    temporary = archive.with_suffix(".zip.tmp")
    with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as package:
        for name, data in payload.items():
            package.writestr(name, data)
    with zipfile.ZipFile(temporary) as package:
        assert set(package.namelist()) == set(payload)
        assert package.testzip() is None
        assert all(package.read(name) == data for name, data in payload.items())
    temporary.replace(archive)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(
        f"{digest}  {archive.name}\n", encoding="ascii")
    print(f"Built {archive}\nSHA256 {digest}\n{len(payload)} verified files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT.parent.parent / "outputs")
    build(parser.parse_args().output_dir.resolve())
