"""Check repository structure without running user notebooks."""
from pathlib import Path
import ast
import json
import re

root = Path(__file__).resolve().parents[1]
books = list(root.glob("notebooks/*/*.ipynb"))
assert len(books) == 8
ids = set()
for path in books:
    doc = json.loads(path.read_text(encoding="utf8"))
    cells = doc["cells"]
    assert len({c["id"] for c in cells}) == len(cells)
    assert "Dinesan Salimkumar" in "".join(cells[0]["source"])
    ids.add(path.name[:5].upper() + "_ID")
    if path.name.startswith(("nb_13", "nb_14")):
        assert "parameters" in cells[1]["metadata"]["tags"]
    for cell in cells:
        if cell["cell_type"] == "code":
            assert cell["outputs"] == [] and cell["execution_count"] is None
            if cell["metadata"]["microsoft"]["language"] == "python":
                ast.parse("".join(cell["source"]))
pipes = list(root.glob("pipelines/*.json"))
assert len(pipes) == 3
for path in pipes:
    steps = json.loads(path.read_text())["properties"]["activities"]
    assert len(steps) == (2 if "failure" in path.name else 4 if "v1" in path.name else 3)
    for i, step in enumerate(steps):
        props = step["typeProperties"]
        assert props["notebookId"] in ids and props["workspaceId"] == "WORKSPACE_ID"
        if i:
            link = step["dependsOn"][0]
            assert link["activity"] == steps[i-1]["name"]
            assert link["dependencyConditions"] == ["Succeeded"]
bi = root / "powerbi"
for p in bi.rglob("*"):
    if p.suffix in (".json", ".pbir", ".pbism") or p.name == ".platform":
        json.loads(p.read_text(encoding="utf8"))
report = next(bi.glob("*.Report/definition.pbir"))
model = report.parent / json.loads(report.read_text())["datasetReference"]["byPath"]["path"]
assert (model / "definition.pbism").exists()
assert len(list(bi.rglob("page.json"))) == 5
assert len(list(bi.rglob("visual.json"))) == 31
text = "\n".join(p.read_text(encoding="utf8") for p in model.rglob("*.tmdl"))
for label, total in [("measure", 10), ("relationship", 7), ("table", 6)]:
    assert len(re.findall(r"(?m)^\s*" + label + " ", text)) == total
print("Passed: 8 notebooks, 3 pipelines, 5 pages, 31 visuals, 6 tables, 10 measures, 7 relationships.")
