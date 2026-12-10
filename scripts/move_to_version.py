"""Step 9 (new field): move the project to the latest published Interface version, with matching params.

  python scripts/move_to_version.py step9/params.json
Run it from the folder where you ran `label-studio-sdk interface sync --publish` (the CLI writes Screen.jsx.ls-interface.json there)."""
import json
import sys

from lsclient import ROOT, client, project_id, save_state

params_path = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "params.json")
sidecar = json.loads((ROOT / "Screen.jsx.ls-interface.json").read_text())
entry = next(iter(sidecar.values()))
client().projects.update(id=project_id(), source_interface_id=entry["interface_id"],
                         source_interface_version=entry["source_version"],
                         custom_interface_params=json.loads(params_path.read_text()))
save_state(interface_id=entry["interface_id"], interface_version=entry["source_version"])
print("project now on Interface", entry["interface_id"], "version", entry["source_version"])
