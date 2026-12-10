"""Step 7: mark annotations whose latest review accepted them as ground truth."""
from lsclient import client, project_id

ls = client()
latest = {}
for r in sorted(ls.annotation_reviews.list(annotation_task_project=project_id()), key=lambda r: str(r.created_at)):
    latest[r.annotation] = r.accepted
accepted = [a for a, ok in latest.items() if ok]
for aid in accepted:
    ls.annotations.update(id=aid, ground_truth=True)
print(f"{len(accepted)} accepted annotations marked as ground truth ({len(latest) - len(accepted)} rejected skipped)")
