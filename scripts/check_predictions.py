"""Optional: compare the latest predictions with the sample contracts' answer key (samples/answer_key.json),
and check that every choice is an allowed label. Only meaningful for the included sample contracts."""
import json

from lsclient import ROOT, client, project_id

key = json.loads((ROOT / "samples" / "answer_key.json").read_text())
allowed = json.loads((ROOT / "params.json").read_text())
right = total = off_list = 0
for t in client().tasks.list(project=project_id(), fields="all"):
    name = t.data["pdf"].rsplit("/", 1)[-1].split("-", 1)[-1]
    preds = sorted([p if isinstance(p, dict) else p.dict() for p in (t.predictions or [])], key=lambda p: str(p["created_at"]))
    if not preds or name not in key:
        continue
    got = {r["from_name"]: (r["value"].get("choices") or r["value"].get("text") or [None])[0] for r in preds[-1]["result"]}
    off_list += sum(1 for f, v in got.items() if f in allowed and v not in allowed[f])
    marks = []
    for f in ["governingLaw", "terminationForConvenience", "capOnLiability", "nonCompete", "expirationDate"]:
        total += 1
        ok = got.get(f) == key[name][f]
        right += ok
        marks.append("✓" if ok else f"✗ {got.get(f)} (expected {key[name][f]})")
    print(name[:26].ljust(26), " ".join(marks))
print(f"exact matches {right}/{total}; values outside the allowed labels: {off_list}")
