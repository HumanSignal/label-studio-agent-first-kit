"""Shared helpers: the Label Studio client (from .env) and state.json for created IDs."""
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from label_studio_sdk import LabelStudio

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
STATE = ROOT / "state.json"


def client():
    missing = [k for k in ("LABEL_STUDIO_URL", "LABEL_STUDIO_API_KEY") if not os.environ.get(k)]
    if missing:
        raise SystemExit(f"Set {', '.join(missing)} in .env (see .env.example).")
    return LabelStudio(base_url=os.environ["LABEL_STUDIO_URL"], api_key=os.environ["LABEL_STUDIO_API_KEY"])


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save_state(**kv):
    s = load_state()
    s.update(kv)
    STATE.write_text(json.dumps(s, indent=2))
    return s


def project_id():
    s = load_state()
    if "project_id" not in s:
        raise SystemExit("No project_id in state.json yet. Run step 3 first (see README).")
    return s["project_id"]
