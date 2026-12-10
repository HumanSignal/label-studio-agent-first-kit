# Label Studio house rules
- Connect with LABEL_STUDIO_URL and LABEL_STUDIO_API_KEY from .env, and load them before running label-studio-sdk commands. If .env has no token yet, open it in an editor so I can add my URL and personal access token myself, then check the connection. Never print the token or ask for it in chat.
- Use the label-studio-sdk Python client and CLI. At the start of each session, run pip install --upgrade label-studio-sdk and tell me if the version changed. Before writing SDK code, check the current API at https://api.labelstud.io/llms.txt instead of relying on memory of older versions.
- Before anything that creates, changes or deletes data, show me the plan first (use --dry-run where the CLI has it).
- Save every script you write under scripts/ and keep created IDs in state.json, so reruns update instead of duplicating.
- Each project's labels live in its params.json. Change labels there and apply them to the project. Never copy label lists into prompts or scripts.
