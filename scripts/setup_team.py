"""Step 6: add the people in team.json, split tasks evenly among annotators (manual assignment), one annotation
per task, send every annotated task to review, require a comment on reject, and publish the project.

team.json entries can be emails or numeric user IDs. Emails are looked up in your organization's member list,
which needs permission to list org users (Owner or Administrator). If that list isn't available to you, ask an
admin for the user IDs (Organization page) and put them in team.json instead of emails.
Everyone must already have an account in your organization."""
import json

from lsclient import ROOT, client, project_id

team_file = ROOT / "team.json"
if not team_file.exists():
    raise SystemExit("Copy team.example.json to team.json and put your annotators' and reviewers' emails or user IDs in it.")
team = json.loads(team_file.read_text())
ls = client()
pid = project_id()

people = team["annotators"] + team["reviewers"]
emails = [p for p in people if isinstance(p, str) and not p.strip().isdigit()]
by_email = {}
if emails:
    try:
        by_email = {u.email: u.id for u in ls.users.list()}
    except Exception as e:  # no permission to list org users
        raise SystemExit(
            f"Couldn't read your organization's member list ({getattr(e, 'status_code', e)}). "
            "Ask an admin for these people's user IDs and use the IDs in team.json instead of emails: " + ", ".join(emails))
    missing = [e for e in emails if e not in by_email]
    if missing:
        raise SystemExit(
            f"Not found in the member list: {missing}. Either they aren't in your organization yet (ask an admin to "
            "invite them), or your role can't see the full list; in that case use their user IDs in team.json.")


def user_id(p):
    return int(p) if not isinstance(p, str) or p.strip().isdigit() else by_email[p]


for p in people:
    ls.projects.members.add(id=pid, user=user_id(p))

ls.projects.update(
    id=pid,
    is_published=True,  # new projects start unpublished, and annotators can't see them until they're published
    maximum_annotations=1,
    show_collab_predictions=True,  # annotators start from the Prompt's answers
    assignment_settings={"label_stream_task_distribution": "assigned_only"},
    review_settings={"review_criteria": "all", "only_finished_tasks": True, "require_comment_on_reject": True,
                     "requeue_rejected_tasks_mode": "requeue"},
)
tasks = sorted(t.id for t in ls.tasks.list(project=pid))
annotators = [user_id(p) for p in team["annotators"]]
for i, uid in enumerate(annotators):
    ls.projects.assignments.bulk_assign(id=pid, type="AN", users=[uid],
                                        selected_items={"all": False, "included": tasks[i::len(annotators)]})
ls.projects.assignments.bulk_assign(id=pid, type="RE", users=[user_id(p) for p in team["reviewers"]],
                                    selected_items={"all": True, "excluded": []})
print(f"{len(annotators)} annotators and {len(team['reviewers'])} reviewers set up; project published")
