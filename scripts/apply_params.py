"""Step 9 (new labels): apply params.json to the project. No new Interface or Prompt version is needed."""
import json
import sys

from lsclient import ROOT, client, project_id

path = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "params.json")
params = json.loads(path.read_text())
ls = client()
before = ls.projects.get(id=project_id()).custom_interface_params or {}
for field, labels in params.items():
    added = [l for l in labels if l not in before.get(field, [])]
    removed = [l for l in before.get(field, []) if l not in labels]
    if added or removed:
        print(f"{field}: +{added} -{removed}")
ls.projects.update(id=project_id(), custom_interface_params=params)
print("applied", path.name)
