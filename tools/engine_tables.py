"""What one engine holds, for comparing two versions: every value in its tables, and a mark and the numbers of every function.
Run by engine_versions.py inside the engine it describes:  python3 tools/engine_tables.py <engine's folder> <out.json>"""
import ast
import hashlib
import importlib
import json
import sys
from pathlib import Path

PACKAGES = ("engine", "wild")


def flat(at, x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            flat(f"{at}.{k}", v, out)
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            flat(f"{at}[{i}]", v, out)
    elif isinstance(x, (set, frozenset)):
        out[at] = sorted(map(str, x))
    elif x is None or isinstance(x, (bool, int, float, str)):
        out[at] = x


def functions(tree, at, out):
    def walk(node, name):
        for c in ast.iter_child_nodes(node):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                n = [*name, c.name]
                if not isinstance(c, ast.ClassDef):
                    body = c.body[1:] if ast.get_docstring(c) is not None else c.body
                    out[f"{at}:{'.'.join(n)}"] = {
                        "mark": hashlib.sha256((ast.dump(c.args) + "".join(map(ast.dump, body))).encode()).hexdigest()[:12],
                        "numbers": sorted(repr(q.value) for b in body for q in ast.walk(b)
                                          if isinstance(q, ast.Constant) and type(q.value) in (int, float))}
                walk(c, n)
            else:
                walk(c, name)
    walk(tree, [])


def main(root, dest):
    sys.path.insert(0, str(root))
    tables, funcs, seen, failed = {}, {}, set(), []
    for pack in PACKAGES:
        for f in sorted((root / "cybertron2" / pack).glob("*.py")):
            tree, at = ast.parse(f.read_text()), f"{pack}/{f.stem}"
            functions(tree, at, funcs)
            if f.stem.startswith("__"):
                continue
            try:
                m = importlib.import_module(f"cybertron2.{pack}.{f.stem}")
            except Exception as e:                      # said, never passed over: a table not read is a change not seen
                failed.append(f"{at}: {e!r}")
                continue
            for n in tree.body:
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []):
                    x = getattr(m, t.id, None) if isinstance(t, ast.Name) and t.id.isupper() else None
                    if x is None or isinstance(x, (dict, list)) and id(x) in seen:   # the same table under a second name
                        continue
                    seen.add(id(x))
                    flat(f"{at}.{t.id}", x, tables)
    Path(dest).write_text(json.dumps({"tables": tables, "functions": funcs, "failed": failed}))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
