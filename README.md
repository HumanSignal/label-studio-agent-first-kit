# Agent-first Label Studio Enterprise: contract extraction kit

This kit goes with the guide **"Label Studio Enterprise, agent-first: zero to a running workflow."** The guide is the main path: you describe each step to your coding agent (Claude Code, Cursor or Codex) and it does the work through the Label Studio SDK. This folder is what that folder looks like once the agent has finished, so you can:

- compare your agent's output with a reference implementation,
- run the worked example end to end without writing anything yourself, or
- hand it to a technical team as a starting point for managed project setup.

Everything here is fictional sample data. The fields come from the public [CUAD](https://www.atticusprojectai.org/cuad) contract review dataset.

## What's inside

| Path | What it is | Guide step |
|---|---|---|
| `CLAUDE.md`, `AGENTS.md` | House rules your agent reads at the start of every session | Setup |
| `.env.example` | Copy to `.env` and fill in your Label Studio URL, token and model connection (`KEY=value`, no spaces or angle brackets) | Setup |
| `field_list.csv` | The field list: fields to extract and the allowed answers | 1 |
| `params.json` | Labels per choice field, generated from the field list | 1 |
| `Screen.jsx` | The labeling Interface: the contract on the left, the key-terms form on the right; labels come from each project's params | 2 |
| `samples/` | 12 fictional contract PDFs and `answer_key.json` for checking pre-labels | 3 |
| `prompts/v1.txt` | Prompt instructions: how to read each field, with no label lists | 5 |
| `team.example.json` | Copy to `team.json` and add your annotators and reviewers | 6 |
| `step9/` | `Screen.jsx` with the new Audit rights field, plus `params.json` with the new labels | 9 |
| `prompts/v2-audit-rights.txt` | Prompt version that covers the new field | 9 |
| `scripts/` | The scripts the agent wrote, one per step (below) | 1–9 |
| `screenshots/` | What each step looks like in Label Studio | — |

## Before you start

- Label Studio Enterprise (latest release, cloud or self-hosted) and a [personal access token](https://docs.humansignal.com/guide/access_tokens.html).
- Python 3.10+ and Node.js (the Interface CLI validates screens with Node).
- An admin-added model provider connection for Prompts (Organization settings). Put its provider, model and connection ID in `.env`.
- Annotator and reviewer accounts in your organization for step 6.
- **A Manager, Administrator or Owner role, and access to your workspace.** The scripts use the workspace named in `WORKSPACE_TITLE` (default `Contracts`) and create it if they can't find it. They only see workspaces you're a member of, so if your team already has one, ask an admin to add you before step 2. Otherwise you'll get a second workspace with the same name.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit .env yourself; never paste the token into a chat
```

## Running it step by step

The easiest way is to open this folder in your coding agent and follow the guide's prompts. The agent will reuse these scripts. To run them yourself:

| Step | Command |
|---|---|
| 1. Labels | `python scripts/make_params.py` |
| 2. Interface | `python scripts/ensure_workspace.py` (prints the workspace ID)<br>`label-studio-sdk interface validate .`<br>`label-studio-sdk interface sync Screen.jsx --title "Contract extraction" --workspace-title "Contracts" --publish` |
| 3. Project | `label-studio-sdk interface start . --params params.json --project-title "Contract extraction pilot" --workspace <id> --no-open`<br>Then copy the project ID it prints into `state.json` as `{"project_id": <id>}`, and run `python scripts/import_samples.py` |
| 4. Storage | Ask your DevOps team for the bucket, read credentials and a CORS rule, then connect it in **Settings > Cloud Storage**, or ask your agent to |
| 5. Prompts | `python scripts/list_model_connections.py` (fills in the `PROMPT_` settings for `.env`)<br>`python scripts/prompt.py create`, then `python scripts/prompt.py run Sample 10`<br>Optional: `python scripts/check_predictions.py` |
| 6. Team | `cp team.example.json team.json` (add real emails, or user IDs if your role can't list org members), then `python scripts/setup_team.py` |
| 7. Quality | After reviews: `python scripts/mark_ground_truth.py`, `python scripts/prompt.py run HasGT` and `python scripts/correction_report.py` |
| 8. Export | `python scripts/export_and_summary.py` |
| 9. Taxonomy | New labels: `python scripts/apply_params.py step9/params.json`<br>New field: copy `step9/Screen.jsx` over `Screen.jsx`, run `label-studio-sdk interface sync Screen.jsx --publish`, then `python scripts/move_to_version.py step9/params.json` and `python scripts/prompt.py version v2-audit-rights prompts/v2-audit-rights.txt`. Before you compare versions, have reviewers fill in the new field on the ground-truth tasks |

The `label-studio-sdk` CLI reads `LABEL_STUDIO_URL` and `LABEL_STUDIO_API_KEY` from your environment, not from `.env`. Load them first, for example with `set -a; source .env; set +a`. The Python scripts load `.env` themselves.

## Things to know

- **PDFs and Prompts.** Prompts can't read PDFs uploaded straight to Label Studio yet. That's why step 3 stores each contract's extracted text with its PDF, and why the Prompt reads both. Scanned PDFs have no text layer, so run them through your organization's approved OCR tool first.
- **Uploads are for trying it out; cloud storage is for real data.** `scripts/import_samples.py` uploads the sample PDFs and links each task to its uploaded file, using the same link format Label Studio writes when you upload a PDF in the app. That format isn't part of the documented API, so use it only for samples and pilots. For production documents, connect cloud storage (step 4), which is the supported path.
- **Labels live in params.json.** Change labels there and apply them; never copy label lists into prompts or scripts. Adding labels is always safe. To remove or rename a label that's already in use, update the existing annotations first.
- **Created IDs** go in `state.json`, so reruns update instead of duplicating. Don't share `.env`, because it holds your token.

## Sample data

`samples/` holds 12 generated contracts with invented parties and terms. `scripts/make_samples.py` regenerates them, and their answer key, if you want different ones.

## License

Apache License 2.0. See [LICENSE](LICENSE).
