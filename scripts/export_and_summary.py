"""Step 8: export accepted annotations as JSON to exports/, then write a one-page weekly summary across the
projects in your contracts workspace.

Notes: the export API can filter to reviewed tasks but not to accepted annotations, so this script keeps only
annotations whose latest review accepted them. Right after a batch of reviews, wait a minute before exporting:
the task-level "reviewed" flag updates shortly after."""
import datetime as dt
import json
import os
import time

from lsclient import ROOT, client, project_id

ls = client()
pid = project_id()
today = dt.date.today()

exp = ls.projects.exports.create(id=pid, title=f"Accepted {today}", task_filter_options={"reviewed": "only"})
for _ in range(60):
    cur = ls.projects.exports.get(id=pid, export_pk=exp.id)
    if cur.status in ("completed", "failed"):
        break
    time.sleep(2)
tasks = json.loads(b"".join(ls.projects.exports.download(id=pid, export_pk=exp.id, export_type="JSON")))
latest = {}
for r in sorted(ls.annotation_reviews.list(annotation_task_project=pid), key=lambda r: str(r.created_at)):
    latest[r.annotation] = r.accepted
for t in tasks:
    t["annotations"] = [a for a in t.get("annotations", []) if latest.get(a["id"])]
tasks = [t for t in tasks if t["annotations"]]
out = ROOT / "exports" / f"contract_extraction_accepted_{today:%Y%m%d}.json"
out.write_text(json.dumps(tasks, indent=2))
print(f"exported {len(tasks)} tasks with accepted annotations -> {out.relative_to(ROOT)}")

title = os.environ.get("WORKSPACE_TITLE", "Contracts")
ws = next(w for w in ls.workspaces.list() if w.title == title)
projects = list(ls.projects.list(workspaces=ws.id))
ids = ",".join(str(p.id) for p in projects)
start = dt.datetime.combine(today - dt.timedelta(days=7), dt.time.min)
end = dt.datetime.combine(today + dt.timedelta(days=1), dt.time.min)
rows = []
for kpi in ["total_tasks", "annotated_tasks", "submitted_annotations", "reviewed_annotations",
            "accepted_only_annotations", "rejected_annotations"]:
    try:
        v = ls.analytics.kpis.get(kpi, tz="UTC", projects=ids, start=start, end=end).dict()
        v = v.get("total", v.get("value", v))
        rows.append((kpi.replace("_", " "), v.get("value") if isinstance(v, dict) else v))
    except Exception as e:  # a KPI your plan or version doesn't expose
        rows.append((kpi.replace("_", " "), f"n/a ({getattr(e, 'status_code', '')})"))
lines = [f"# Contract projects: week ending {today:%Y-%m-%d}", "", f"Projects: {', '.join(p.title for p in projects)}", "",
         "| Metric | Value |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rows]
summ = ROOT / "exports" / f"weekly_summary_{today:%Y%m%d}.md"
summ.write_text("\n".join(lines) + "\n")
print("\n".join(lines))
