"""Steps 2-3: find the workspace named in WORKSPACE_TITLE (default "Contracts"), creating it if missing. Prints its id."""
import os
from lsclient import client, save_state

title = os.environ.get("WORKSPACE_TITLE", "Contracts")
ls = client()
ws = next((w for w in ls.workspaces.list() if w.title == title), None)
if ws is None:
    ws = ls.workspaces.create(title=title)
    print(f"created workspace '{title}'. If your team already has a workspace with this name, you aren't a member of it: "
          "ask an admin to add you, then delete this one and rerun.")
save_state(workspace_id=ws.id)
print(ws.id)
