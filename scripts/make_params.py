"""Step 1: build params.json (one list of allowed labels per choice field) from field_list.csv."""
import csv
import json
import re

from lsclient import ROOT


def key(name):
    words = [w for w in re.split(r"[^A-Za-z0-9]+", name.strip()) if w]
    return words[0].lower() + "".join(w.capitalize() for w in words[1:])


params = {}
for row in csv.DictReader((ROOT / "field_list.csv").open()):
    if row["type"].strip() == "choice":
        params[key(row["field"])] = [a.strip() for a in row["allowed answers"].split(";") if a.strip()]
(ROOT / "params.json").write_text(json.dumps(params, indent=2) + "\n")
print(json.dumps(params, indent=2))
