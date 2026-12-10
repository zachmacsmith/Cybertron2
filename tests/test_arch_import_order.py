"""Every engine module imports first (WA-21): a cycle through the core can leave a module half-built when another is imported
before it, which a run that imports in one order never shows (CI's load check imports iface first; the stores' and the weather's
carves each broke one order). Each module is imported alone in a fresh process."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

SCRIPT = r"""
import importlib, pathlib, sys, traceback
bad = []
for name in sys.argv[1:]:
    for m in [m for m in sys.modules if m == "cybertron2" or m.startswith("cybertron2.")]:
        del sys.modules[m]
    try:
        importlib.import_module(name)
    except Exception as e:
        bad.append(f"{name}: {type(e).__name__}: {e}")
print("\n".join(bad))
"""


def _modules():
    eng = ROOT / "cybertron2" / "engine"
    for p in sorted(eng.rglob("*.py")):
        rel = p.relative_to(ROOT).with_suffix("")
        if p.name == "__main__.py" or "__pycache__" in rel.parts or "tests" in rel.parts:
            continue
        parts = rel.parts[:-1] if p.name == "__init__.py" else rel.parts
        yield ".".join(parts)


def test_every_engine_module_imports_first():
    out = subprocess.run([sys.executable, "-c", SCRIPT, *_modules()], cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert out.returncode == 0, out.stderr[-2000:]
    assert out.stdout.strip() == "", "modules that fail when imported first:\n" + out.stdout
