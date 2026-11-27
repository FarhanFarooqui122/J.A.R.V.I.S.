# Adding a new ability

J.A.R.V.I.S never lets the language model call Python directly. The model can only emit a JSON action, and `run_command()` (`jarvis.py`) dispatches that action by looking the name up in the `ACTIONS` dictionary. Adding an ability is therefore three deliberate edits plus verification.

## 1. Write the handler

Add a function near the related actions in `jarvis.py`. Every handler receives the whole action dictionary:

```python
def next_slide(a):
    """Advance a presentation by sending the Right Arrow key."""
    pyautogui.press("right")
```

Guidelines:

- Read only the fields you need, for example `a.get("text", "")`.
- Keep the default behaviour safe when a field is missing.
- Prefer existing helpers (`pyautogui`, `pygetwindow`, `subprocess`, `webbrowser`) over new dependencies.
- Never execute a free-form shell command derived from model output.

## 2. Register it in `ACTIONS`

Add the name to the dictionary so `run_command()` can resolve it:

```python
ACTIONS = {
    # ...
    "next_slide": next_slide,
}
```

The name in `ACTIONS` is the exact `"action"` string the model must produce.

## 3. Describe it in the `SYSTEM` prompt

The model only knows about actions listed in the `SYSTEM` string. Add one line in the same style as the others:

```text
{"action": "next_slide"}
```

If the action takes fields, document them:

```text
{"action": "next_slide", "direction": "next|previous"}
```

Keep the spoken reply short: `say` is limited to roughly twelve words in the prompt.

## 4. Update the documentation

If the ability is user-facing, add it to the relevant table in `README.md` (`Supported actions` and, when it has a payload, `Action payloads`).

## 5. Verify

There is no automated test suite, so check the change manually:

```powershell
python -m py_compile jarvis.py hud.py
.\run.ps1 --text
```

Type a command that should trigger the new action and confirm the console prints the action and the behaviour happens. The HUD receives an `action` event automatically from `run_command()`, so no HUD changes are required.

## Reserved names

`exit` is handled directly by `run_command()` (it returns `False` to shut down) and is intentionally **not** an entry in `ACTIONS`. Do not reuse that name.

## Safety rules

- No catch-all shell execution. Actions must be explicit and narrowly scoped.
- Respect `PROTECTED_TITLES` for anything that closes or focuses windows.
- Destructive or power actions must remain opt-in through an explicit spoken command.
- Keep the panic switch (`pyautogui.FAILSAFE`) intact.
