"""Step 3: upload the PDFs in samples/ and import one task per contract with its PDF and extracted text.

Prompts can't read uploaded PDFs yet, so each task also carries the text. Scanned PDFs have no text layer:
run them through your organization's approved OCR tool first.

Each task links to its uploaded file with the same link format Label Studio writes for PDFs uploaded in the app.
That format isn't part of the documented API: use this script for samples and pilots, and connect cloud storage
(step 4) for production documents.
"""
import os

import requests
from pypdf import PdfReader
from lsclient import ROOT, client, project_id

pid = project_id()
base, key = os.environ["LABEL_STUDIO_URL"].rstrip("/"), os.environ["LABEL_STUDIO_API_KEY"]
H = client().get_auth_headers()  # works with personal access tokens and legacy tokens
files = sorted((ROOT / "samples").glob("*.pdf"))


def uploaded():
    # all=true is required: without it the endpoint lists nothing for uploads not yet turned into tasks
    ups = requests.get(f"{base}/api/projects/{pid}/file-uploads", params={"all": "true"}, headers=H, timeout=60).json()
    return {u["file"].rsplit("/", 1)[-1].split("-", 1)[1]: u["file"] for u in ups}


by_name = uploaded()
todo = [p for p in files if p.name not in by_name]
if todo:
    # One multipart field per file: repeating the same field name keeps only the last file.
    r = requests.post(f"{base}/api/projects/{pid}/import", params={"commit_to_project": "false"}, headers=H,
                      files={f"file{i}": (p.name, p.open("rb"), "application/pdf") for i, p in enumerate(todo)},
                      timeout=300)
    r.raise_for_status()
    by_name = uploaded()

tasks = []
for p in files:
    text = "\n".join(page.extract_text() or "" for page in PdfReader(p).pages)
    tasks.append({"pdf": f"/storage-data/uploaded/?filepath={by_name[p.name]}", "text": text})
client().projects.import_tasks(id=pid, request=tasks)
print(f"imported {len(tasks)} tasks (PDF + text)")
