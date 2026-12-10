"""Step 7: weekly report of how often annotators corrected the Prompt's answer, field by field.
Compares each submitted annotation with the prediction it started from."""
import datetime as dt
from collections import defaultdict

from lsclient import ROOT, client, project_id


def values(result):
    return {r["from_name"]: (r["value"].get("choices") or r["value"].get("text") or [""])[0] for r in result}


ls = client()
pid = project_id()
kept, seen = defaultdict(int), defaultdict(int)
preds = {p.id: values(p.result) for p in ls.predictions.list(project=pid)}
for t in ls.tasks.list(project=pid):
    for a in ls.annotations.list(id=t.id):
        if a.was_cancelled or a.parent_prediction not in preds:
            continue
        got, start = values(a.result), preds[a.parent_prediction]
        for f, v in start.items():
            seen[f] += 1
            kept[f] += got.get(f) == v
lines = [f"# Prompt corrections, week of {dt.date.today():%Y-%m-%d}", "", "| Field | Corrected | Rate |", "|---|---|---|"]
lines += [f"| {f} | {seen[f] - kept[f]}/{seen[f]} | {(seen[f] - kept[f]) / seen[f]:.0%} |" for f in sorted(seen)]
out = ROOT / "exports" / f"corrections_{dt.date.today():%Y%m%d}.md"
out.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
print("saved", out.relative_to(ROOT))
