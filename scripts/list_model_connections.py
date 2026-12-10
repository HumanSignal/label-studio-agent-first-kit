"""Step 5 helper: list the organization's model provider connections, so you can fill in
PROMPT_PROVIDER, PROMPT_MODEL and PROMPT_CONNECTION_ID in .env.

  python scripts/list_model_connections.py            # all connections
  python scripts/list_model_connections.py Anthropic  # only one provider

The model list a connection reports can be empty or out of date: confirm the model with your admin.
"""
import re
import sys

from lsclient import client

# Prompts needs a text/chat model, so hide image, audio and embedding models.
NON_CHAT = re.compile(r"dall-e|tts|whisper|embedding|moderation|image|audio|realtime|transcribe|search", re.I)

want = sys.argv[1].lower() if len(sys.argv) > 1 else None
rows = []
for c in client().model_providers.list():
    if want and (c.provider or "").lower() != want:
        continue
    models = [m for m in (getattr(c, "cached_available_models", "") or "").split(",")
              if m and not NON_CHAT.search(m)]
    rows.append((c.id, c.provider, getattr(c, "deployment_name", None) or "", models))

if not rows:
    raise SystemExit("No model connections found. Ask an admin to add one in Organization settings.")

for cid, provider, deployment, models in rows:
    print(f"\n#{cid}  {provider}" + (f"  (deployment: {deployment})" if deployment else ""))
    if models:
        print("   models:", ", ".join(models[:12]) + (" …" if len(models) > 12 else ""))
    else:
        print("   models: not listed; use the model or deployment name your admin configured")

# Suggest a named provider over a Custom endpoint; pass a provider name to choose explicitly.
cid, provider, deployment, models = next((r for r in rows if r[1] != "Custom"), rows[0])
print("\nPaste into .env (edit the model if needed):")
print(f"PROMPT_PROVIDER={provider}")
print(f"PROMPT_MODEL={deployment or (models[0] if models else '<model id>')}")
print(f"PROMPT_CONNECTION_ID={cid}")
