"""Step 5 (and step 9): create the Prompt, add versions and run them.

  python scripts/prompt.py create                      # Prompt + version "v1" from prompts/v1.txt
  python scripts/prompt.py run Sample 10               # run the current version on 10 sample tasks
  python scripts/prompt.py run HasGT                   # score the current version against ground truth (step 7)
  python scripts/prompt.py version v2-audit-rights prompts/v2-audit-rights.txt   # step 9

The instructions explain each field but never list labels: Prompts takes the allowed labels from the
project's params through the Interface's outputSchema. Model settings come from .env.
"""
import os
import sys
import time

from lsclient import ROOT, client, load_state, project_id, save_state

missing = [k for k in ("PROMPT_PROVIDER", "PROMPT_MODEL", "PROMPT_CONNECTION_ID") if not os.environ.get(k)]
if missing:
    raise SystemExit(f"Set {', '.join(missing)} in .env (see .env.example).")
PROVIDER = os.environ["PROMPT_PROVIDER"]
MODEL = os.environ["PROMPT_MODEL"]
CONNECTION = int(os.environ["PROMPT_CONNECTION_ID"])
FIELDS = ["governingLaw", "terminationForConvenience", "capOnLiability", "nonCompete", "expirationDate", "renewalTerm"]

ls = client()
st = load_state()
cmd = sys.argv[1] if len(sys.argv) > 1 else ""

if cmd == "create":
    if "prompt_id" not in st:
        p = ls.prompts.create(title="Contract extraction", associated_projects=[project_id()],
                              input_fields=["pdf", "text"], output_classes=FIELDS)
        st = save_state(prompt_id=p.id)
    v = ls.prompts.versions.create(st["prompt_id"], title="v1", prompt=(ROOT / "prompts" / "v1.txt").read_text(),
                                   provider=PROVIDER, provider_model_id=MODEL, model_provider_connection=CONNECTION)
    save_state(prompt_version_id=v.id)
    print("prompt", st["prompt_id"], "version v1", v.id)

elif cmd == "version":
    title, path = sys.argv[2], sys.argv[3]
    text = (ROOT / path).read_text()
    if "auditRights" in text:  # step 9: the Prompt now also outputs the new field
        ls.prompts.update(id=st["prompt_id"], output_classes=FIELDS[:4] + ["auditRights"] + FIELDS[4:])
    v = ls.prompts.versions.create(st["prompt_id"], title=title, prompt=text, provider=PROVIDER,
                                   provider_model_id=MODEL, model_provider_connection=CONNECTION)
    save_state(prompt_version_id=v.id)
    print("version", title, v.id)

elif cmd == "run":
    subset = sys.argv[2] if len(sys.argv) > 2 else "Sample"
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    vid = st["prompt_version_id"]
    kw = {"sample_subset_size": n} if subset == "Sample" else {}
    run = ls.prompts.runs.create(st["prompt_id"], vid, project=project_id(), project_subset=subset, **kw)
    cur = None
    for _ in range(180):
        time.sleep(5)
        cur = next((r for r in ls.prompts.runs.list(st["prompt_id"], vid, project=project_id()) if r.id == run.id), None)
        if getattr(cur, "status", None) in ("Completed", "Failed", "Canceled"):
            break
    out = {"run": run.id, "status": getattr(cur, "status", None), "predictions": getattr(cur, "total_predictions", None)}
    # Indicators are keyed by the inference run, not the Prompt.
    out["cost"] = ls.prompts.indicators.get(id=run.id, indicator_key="inference_cost").dict()["values"].get("total_cost")
    if subset == "HasGT":
        out["accuracy"] = ls.prompts.indicators.get(id=run.id, indicator_key="mean_score").dict()["values"].get("mean_score")
    print(out)

else:
    print(__doc__)
