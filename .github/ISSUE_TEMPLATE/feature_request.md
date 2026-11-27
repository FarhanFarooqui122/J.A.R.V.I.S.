---
name: Feature request
about: Suggest a new capability or improvement
title: "[Feature]: "
labels: enhancement
assignees: ""
---

## What would you like J.A.R.V.I.S to do?

Describe the capability in one or two sentences, with an example command if possible:

```text
Hey Jarvis, ...
```

## Why is it useful?

Explain the problem it solves or the workflow it improves.

## How should it fit the action model?

Every capability is a JSON action in the `ACTIONS` whitelist plus a line in the `SYSTEM` prompt (`jarvis.py`). If you have an idea for the action name and payload, sketch it here:

```json
{"action": "example_action", "target": "<value>"}
```

## Alternatives considered

Any existing actions or workarounds you tried.

## Safety considerations

Does the feature touch the mouse, keyboard, windows, files, system power or the network? Confirm it can be implemented without a catch-all shell-execution action or bypassing `PROTECTED_TITLES`.

- [ ] I searched existing issues for duplicates
- [ ] This request does not require arbitrary shell execution
